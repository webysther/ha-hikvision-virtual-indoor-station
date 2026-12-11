"""Voicemail: a ring nobody answers is answered, greeted, recorded and told."""

from __future__ import annotations

from collections.abc import Generator
from datetime import timedelta
import io
import os
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch
import wave

from aiohikvision import (
    Call,
    CallError,
    EndReason,
    Setting,
    SettingCapability,
    SettingValue,
)
from aiohikvision.media import g711
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.hikvision_virtual_indoor_station.audio import wav
from custom_components.hikvision_virtual_indoor_station.charts import COLORS
from custom_components.hikvision_virtual_indoor_station.config_flow import (
    IndoorStationConfigFlow,
)
from custom_components.hikvision_virtual_indoor_station.const import (
    CONF_RTP_PARSER,
    CONF_VOICEMAIL,
    CONF_VOICEMAIL_DELAY,
    CONF_VOICEMAIL_GREETING,
    CONF_VOICEMAIL_TTS,
    DOMAIN,
)
from custom_components.hikvision_virtual_indoor_station.visits import Outcome
from custom_components.hikvision_virtual_indoor_station.voicemail import (
    MESSAGE_SECONDS,
    answer_delay,
    delete_older,
)

from .conftest import (
    ALL_SHOWN,
    DOOR_IP,
    ENTRY_DATA,
    UNIQUE_ID,
    FakeCallServer,
    FakeTalkback,
)
from .test_options import options_step
from .test_phones import extension, phone
from .test_websocket import start_talk

VOICEMAIL = f"custom_components.{DOMAIN}.voicemail"
CALL = "sensor.door_station_call"
DOORBELL = "event.door_station_doorbell"
VOICE = "tts.voice"
GREETING = "Nobody can answer: leave a message after the tone."
OPTIONS = {
    CONF_VOICEMAIL: True,
    CONF_VOICEMAIL_DELAY: 30,
    CONF_VOICEMAIL_TTS: VOICE,
    CONF_VOICEMAIL_GREETING: GREETING,
}
# A greeting without a voice to say it
WITHOUT_VOICE = {
    key: value for key, value in OPTIONS.items() if key != CONF_VOICEMAIL_TTS
}
# 40 ms of the door's sound (G.711 µ-law), as the call hands it on
PAYLOAD = bytes([0x7F]) * 320
# The greeting the TTS entity says: 0.2 s at 16 kHz, made 8 kHz for the call
SPOKEN_SECONDS = 0.2
# The frames the call is sent: the greeting, a pause, then the tone (20 ms each)
PAUSE_AND_TONE_FRAMES = 40


@pytest.fixture
def options() -> dict[str, Any]:
    """Return the options of the door station: voicemail on."""
    return dict(OPTIONS)


@pytest.fixture
def entry(options: dict[str, Any]) -> MockConfigEntry:
    """Return the entry of the door station, with its voicemail."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        options={**ALL_SHOWN, **options},
        minor_version=IndoorStationConfigFlow.MINOR_VERSION,
    )


@pytest.fixture(autouse=True)
def media(hass: HomeAssistant, tmp_path: Path) -> Path:
    """Give Home Assistant a media folder of its own, out of the repository."""
    hass.config.media_dirs = {"local": str(tmp_path / "media")}
    return tmp_path / "media" / DOMAIN / "voicemail"


@pytest.fixture(autouse=True)
def no_pacing() -> Generator[None]:
    """Send the greeting at once: the tests do not wait for it to be spoken."""
    with patch(f"{VOICEMAIL}.PACKET_SECONDS", 0):
        yield


@pytest.fixture
def slow_greeting(no_pacing: None) -> Generator[None]:
    """Send the greeting a packet every 20 ms: some half a second to take it over."""
    with patch(f"{VOICEMAIL}.PACKET_SECONDS", 0.02):
        yield


@pytest.fixture(autouse=True)
def speech() -> Generator[MagicMock]:
    """Home Assistant's TTS at its boundary: the greeting, said at 16 kHz."""
    spoken = wav(bytes(round(SPOKEN_SECONDS * 16000) * 2), 16000)
    with (
        patch(
            "homeassistant.components.tts.generate_media_source_id",
            MagicMock(return_value="media-source://tts/tts.voice"),
        ) as generate,
        patch(
            "homeassistant.components.tts.async_get_media_source_audio",
            AsyncMock(return_value=("wav", spoken)),
        ),
    ):
        yield generate


async def later(hass: HomeAssistant, seconds: float) -> None:
    """Move Home Assistant's timers on by some seconds, and let everything run."""
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await hass.async_block_till_done(wait_background_tasks=True)


def last_event(hass: HomeAssistant) -> tuple[str, dict[str, Any]]:
    """Return the type and attributes of the doorbell's last event."""
    state = hass.states.get(DOORBELL)
    assert state is not None
    return state.attributes["event_type"], dict(state.attributes)


def messages(folder: Path) -> list[Path]:
    """Return the messages kept, by name."""
    return sorted(folder.glob("*.wav")) if folder.is_dir() else []


async def test_a_ring_nobody_answers_leaves_a_message(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    media: Path,
    speech: MagicMock,
) -> None:
    """After the delay: answered, greeted, recorded, hung up, and told."""
    pixel = async_mock_service(hass, "notify", "mobile_app_pixel")
    extension(hass, loaded, phone(hass, "Pixel"))
    call = server.ring()
    await hass.async_block_till_done()
    # The greeting is said while the door rings
    speech.assert_called_once_with(hass, GREETING, engine=VOICE)
    await later(hass, 29)
    assert hass.states.get(CALL).state == "ringing"

    await later(hass, 30)
    assert hass.states.get(CALL).state == "voicemail"
    # Voicemail answering is no one answering: the doorbell waits for the message
    assert last_event(hass)[0] == "ring"
    snapshot = loaded.runtime_data.snapshot()["call"]
    assert snapshot["state"] == "answered"
    assert snapshot["voicemail"] is True
    talkback = call.microphone
    assert isinstance(talkback, FakeTalkback)
    # The greeting, the pause and the tone, in 20 ms frames of µ-law
    spoken = round(SPOKEN_SECONDS * g711.RATE / g711.FRAME_SAMPLES)
    assert len(talkback.frames) == spoken + PAUSE_AND_TONE_FRAMES
    assert {len(frame) for frame in talkback.frames} == {g711.FRAME_SAMPLES}

    # The visitor speaks for 2 s, then the message is full
    for _ in range(50):
        server.sound(call, PAYLOAD)
    await later(hass, 30 + MESSAGE_SECONDS)
    assert call.end_reason is EndReason.HUNG_UP
    assert hass.states.get(CALL).state == "idle"

    (kept,) = messages(media)
    with wave.open(io.BytesIO(kept.read_bytes())) as message:
        assert (message.getframerate(), message.getnchannels()) == (8000, 1)
        assert message.getnframes() == 50 * len(PAYLOAD)
    kind, attributes = last_event(hass)
    assert kind == "voicemail"
    assert attributes["call_id"] == "call-1"
    assert attributes["end_reason"] == "hung_up"
    assert attributes["recording"] == (
        f"media-source://media_source/local/{DOMAIN}/voicemail/{kept.name}"
    )
    # The visit: a message left, drawn in its own colour
    visits = loaded.runtime_data.visits
    assert visits.total(Outcome.VOICEMAIL) == 1
    assert visits.total(Outcome.MISSED) == 0
    assert visits.recent()[-1].outcome is Outcome.VOICEMAIL
    assert COLORS[Outcome.VOICEMAIL]
    # The phone rang, was taken back, then told of the message
    ring, cleared, left = pixel
    assert ring.data["message"] == "Ringing"
    assert cleared.data["message"] == "clear_notification"
    assert left.data["message"] == "Message left"
    assert left.data["data"]["url"] == "/media-browser"

    # The next ring does not ask for the greeting again
    server.ring(call_id="call-2")
    await hass.async_block_till_done()
    speech.assert_called_once()


async def test_a_message_as_long_as_it_may_be(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, media: Path
) -> None:
    """Once MESSAGE_SECONDS of sound came, voicemail hangs up without waiting."""
    call = server.ring()
    await later(hass, 30)
    # The sound of another call of the door is not this message
    other = Call(id="call-0", door=DOOR_IP, callee="REDACTED", caller="Door Station")
    server.sound(other, PAYLOAD)
    for _ in range(MESSAGE_SECONDS * 25 + 10):
        server.sound(call, PAYLOAD)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert call.end_reason is EndReason.HUNG_UP
    (kept,) = messages(media)
    with wave.open(io.BytesIO(kept.read_bytes())) as message:
        assert message.getnframes() == MESSAGE_SECONDS * g711.RATE


async def test_the_visitor_leaves_during_the_greeting(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, media: Path
) -> None:
    """No message: the doorbell tells a missed call, and nothing is kept."""
    call = server.ring()
    await hass.async_block_till_done(wait_background_tasks=True)
    # The greeting starts within the moment the delay ends
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=30))
    assert isinstance(call.microphone, FakeTalkback)
    sent = len(call.microphone.frames)
    server.end(call, EndReason.DOOR_HUNG_UP)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert sent < 10 + PAUSE_AND_TONE_FRAMES
    assert last_event(hass)[0] == "missed"
    assert loaded.runtime_data.visits.total(Outcome.MISSED) == 1
    assert messages(media) == []
    # Told again once over, it is the same visit
    server.tell(call)
    await hass.async_block_till_done()
    assert loaded.runtime_data.visits.total() == 1


@pytest.mark.usefixtures("slow_greeting")
async def test_answering_from_a_card_takes_the_call_over(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    media: Path,
) -> None:
    """Someone answers while the greeting plays: it stops, and nothing is recorded."""
    call = server.ring()
    await hass.async_block_till_done(wait_background_tasks=True)
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=30))
    assert hass.states.get(CALL).state == "voicemail"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": f"{DOMAIN}/call",
            "entry_id": loaded.entry_id,
            "call_id": call.id,
            "action": "answer",
            "video": True,
        }
    )
    reply = await client.receive_json()
    assert reply["success"], reply
    assert reply["result"]["voicemail"] is False
    await hass.async_block_till_done(wait_background_tasks=True)

    assert isinstance(call.microphone, FakeTalkback)
    assert len(call.microphone.frames) < 10 + PAUSE_AND_TONE_FRAMES
    assert hass.states.get(CALL).state == "answered"
    assert last_event(hass)[0] == "answered"
    server.sound(call, PAYLOAD)
    await server.hangup(call.id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert last_event(hass)[0] == "ended"
    assert loaded.runtime_data.visits.total(Outcome.ANSWERED) == 1
    assert messages(media) == []


async def test_talking_from_a_card_takes_the_call_over(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    media: Path,
) -> None:
    """Someone talks while the message is recorded: it stops, and is not kept."""
    call = server.ring()
    await later(hass, 30)
    server.sound(call, PAYLOAD)
    client = await hass_ws_client(hass)
    _, started = await start_talk(client, loaded.entry_id)
    assert started["target"] == "call"
    assert hass.states.get(CALL).state == "answered"
    server.sound(call, PAYLOAD)
    # Its limit no longer hangs up
    await later(hass, 30 + MESSAGE_SECONDS)
    assert call.end_reason is None
    server.end(call, EndReason.DOOR_HUNG_UP)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert last_event(hass)[0] == "ended"
    assert messages(media) == []
    # The answer button now finds no call that voicemail holds
    with pytest.raises(HomeAssistantError):
        await loaded.runtime_data.async_answer(call.id)


async def test_a_call_answered_or_over_before_the_delay(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """Answered by someone, refused or given up: voicemail does nothing."""
    answered = server.ring()
    # A DS-KD8003 tells a ringing call again (its lock's MESSAGE): one wait
    server.tell(answered)
    await server.answer(answered.id)
    await later(hass, 60)
    assert hass.states.get(CALL).state == "answered"
    assert loaded.runtime_data.snapshot()["call"]["voicemail"] is False
    await server.hangup(answered.id)

    refused = server.ring(call_id="call-2")
    await server.reject(refused.id)
    await later(hass, 60)
    assert refused.answered_at is None


async def test_voicemail_off(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """Off (the default), the door rings until it gives up."""
    hass.config_entries.async_update_entry(loaded, options=ALL_SHOWN)
    await hass.async_block_till_done()
    call = server.ring()
    await later(hass, 120)
    assert call.answered_at is None


@pytest.mark.parametrize(
    "options",
    [
        {CONF_VOICEMAIL: True, CONF_VOICEMAIL_DELAY: 30},
        {**OPTIONS, CONF_VOICEMAIL_TTS: ""},
    ],
)
async def test_without_a_greeting_the_tone_only(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    speech: MagicMock,
) -> None:
    """Without a greeting or a voice to say it, voicemail plays the tone."""
    call = server.ring()
    await later(hass, 30)
    speech.assert_not_called()
    assert isinstance(call.microphone, FakeTalkback)
    assert len(call.microphone.frames) == PAUSE_AND_TONE_FRAMES


async def test_a_greeting_that_cannot_be_said(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    speech: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A TTS that fails leaves the tone; it is asked again at the next ring."""
    speech.side_effect = HomeAssistantError("Invalid TTS provider selected")
    call = server.ring()
    await later(hass, 30)
    assert "could not be spoken" in caplog.text
    assert isinstance(call.microphone, FakeTalkback)
    assert len(call.microphone.frames) == PAUSE_AND_TONE_FRAMES
    server.end(call, EndReason.DOOR_HUNG_UP)

    server.ring(call_id="call-2")
    await hass.async_block_till_done(wait_background_tasks=True)
    assert speech.call_count == 2


async def test_the_door_gives_up_as_voicemail_answers(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """An answer the door no longer takes leaves the call alone."""
    call = server.ring()

    async def refuse(call_id: str, *, video: object = None) -> None:
        raise CallError("the door stopped ringing")

    with patch.object(server, "answer", refuse):
        await later(hass, 30)
    assert hass.states.get(CALL).state == "ringing"
    assert loaded.runtime_data.snapshot()["call"]["voicemail"] is False
    server.end(call, EndReason.CANCELLED)
    await hass.async_block_till_done()
    assert last_event(hass)[0] == "missed"


async def test_someone_answers_as_voicemail_does(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """A person answering while voicemail's answer is on its way takes the call."""
    call = server.ring()
    answer = server.answer

    async def meanwhile(call_id: str, *, video: object = None) -> object:
        await loaded.runtime_data.async_answer(call_id)
        return await answer(call_id)

    with patch.object(server, "answer", meanwhile):
        await later(hass, 30)
    assert hass.states.get(CALL).state == "answered"
    assert last_event(hass)[0] == "answered"
    assert isinstance(call.microphone, FakeTalkback)
    assert call.microphone.frames == []


async def test_the_door_hangs_up_as_the_message_is_full(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    media: Path,
) -> None:
    """A hang up the door beat keeps the message all the same."""
    call = server.ring()
    await later(hass, 30)
    server.sound(call, PAYLOAD)

    async def gone(call_id: str) -> None:
        server.end(call, EndReason.DOOR_HUNG_UP)
        raise CallError("the door hung up")

    with patch.object(server, "hangup", gone):
        await later(hass, 30 + MESSAGE_SECONDS)
    assert len(messages(media)) == 1
    assert last_event(hass)[0] == "voicemail"


@pytest.mark.usefixtures("door")
async def test_a_door_that_rings_less_than_the_delay(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    call_server: type[FakeCallServer],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Voicemail answers before the door gives up, and says so."""
    ring_time = Setting(
        "voip_ring_time", "1", SettingCapability("x", minimum=30, maximum=120)
    )
    # Among the settings of the door station
    talk_time = Setting("talk_time", "1", SettingCapability("x", minimum=90))
    door.read_settings.return_value = (talk_time, ring_time)
    door.read_setting_values.return_value = {
        ring_time.ref: SettingValue("timeout", "30")
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.ring_time == 30
    server = call_server.instances[-1]

    call = server.ring()
    await later(hass, 28)
    assert call.answered_at is not None
    assert "rings for 30 s: voicemail answers after 28 s, not 30 s" in caplog.text


@pytest.mark.usefixtures("door")
async def test_a_ring_time_the_door_does_not_say(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """A ring time the door station offers but did not say is not known."""
    ring_time = Setting(
        "voip_ring_time", "1", SettingCapability("x", minimum=30, maximum=120)
    )
    door.read_settings.return_value = (ring_time,)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.ring_time is None
    assert answer_delay(30, None) == 30
    assert answer_delay(30, 1) == 0


async def leave_a_message(hass: HomeAssistant, server: FakeCallServer) -> None:
    """Have the door ring, voicemail answer, the visitor speak, and the call end."""
    call = server.ring()
    await later(hass, 30)
    server.sound(call, PAYLOAD)
    await later(hass, 30 + MESSAGE_SECONDS)


async def test_another_media_folder(
    hass: HomeAssistant, server: FakeCallServer, tmp_path: Path
) -> None:
    """Without Home Assistant's own media folder, the first one configured."""
    hass.config.media_dirs = {"recordings": str(tmp_path / "recordings")}
    await leave_a_message(hass, server)
    kind, attributes = last_event(hass)
    assert kind == "voicemail"
    assert attributes["recording"].startswith(
        f"media-source://media_source/recordings/{DOMAIN}/voicemail/"
    )


async def test_no_media_folder(
    hass: HomeAssistant, server: FakeCallServer, caplog: pytest.LogCaptureFixture
) -> None:
    """Without any media folder, the message is lost: the call was missed."""
    hass.config.media_dirs = {}
    await leave_a_message(hass, server)
    assert last_event(hass)[0] == "missed"
    assert "No media folder" in caplog.text


async def test_two_messages_within_a_second(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, media: Path
) -> None:
    """Each message is a file of its own; one that cannot be written is lost."""
    for call_id in ("call-1", "call-2"):
        call = server.ring(call_id=call_id)
        await later(hass, 30)
        server.sound(call, PAYLOAD)
        with patch(f"{VOICEMAIL}.message_stem", return_value="2026-12-07_10-00-00"):
            await later(hass, 30 + MESSAGE_SECONDS)
    assert [path.name for path in messages(media)] == [
        "2026-12-07_10-00-00-2.wav",
        "2026-12-07_10-00-00.wav",
    ]

    call = server.ring(call_id="call-3")
    await later(hass, 30)
    server.sound(call, PAYLOAD)
    with patch(f"{VOICEMAIL}.write_message", side_effect=OSError("disk full")):
        await later(hass, 30 + MESSAGE_SECONDS)
    assert last_event(hass)[0] == "missed"


async def test_old_messages_are_deleted(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    media: Path,
) -> None:
    """Messages older than 8 weeks go at setup, then every day."""
    media.mkdir(parents=True)
    old, recent = media / "old.wav", media / "recent.wav"
    for path in (old, recent):
        path.write_bytes(b"RIFF")
    nine_weeks = (dt_util.utcnow() - timedelta(weeks=9)).timestamp()
    os.utime(old, (nine_weeks, nine_weeks))
    # Two days short of 8 weeks old
    almost = (dt_util.utcnow() - timedelta(weeks=8) + timedelta(days=1)).timestamp()
    os.utime(recent, (almost, almost))
    other = media / "notes.txt"
    other.write_bytes(b"")
    os.utime(other, (nine_weeks, nine_weeks))

    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert messages(media) == [recent]
    assert other.exists()

    freezer.tick(timedelta(days=1, minutes=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert messages(media) == []
    assert delete_older(media / "missing", 0) == 0


async def test_without_a_media_folder_nothing_is_deleted(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """A Home Assistant without media folders keeps no messages to delete."""
    hass.config.media_dirs = {}
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await later(hass, timedelta(days=1).total_seconds())


async def test_unloading_keeps_the_message(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, media: Path
) -> None:
    """The door station unloads while a visitor speaks: the message is kept."""
    call = server.ring()
    await later(hass, 30)
    server.sound(call, PAYLOAD)
    # And another door's call waits for its delay
    server.ring(call_id="call-2")
    assert await hass.config_entries.async_unload(loaded.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(messages(media)) == 1


# ------------------------------------------------------------------ the options


@pytest.mark.parametrize("options", [{}])
async def test_turning_voicemail_on(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The options refuse a greeting without a voice, then take the voicemail."""
    form = await options_step(hass, loaded, "voicemail")
    result = await hass.config_entries.options.async_configure(
        form["flow_id"], user_input=WITHOUT_VOICE
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_VOICEMAIL_TTS: "voicemail_needs_tts"}

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=OPTIONS
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {**ALL_SHOWN, **OPTIONS}
    # The form shows the voicemail as it is
    form = await options_step(hass, loaded, "voicemail")
    suggested = {
        str(key): key.description["suggested_value"]
        for key in form["data_schema"].schema
        if key.description is not None
    }
    assert suggested == OPTIONS


async def test_turning_voicemail_off(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Off, the voicemail is saved whatever its delay, with nothing else to check."""
    hass.config_entries.async_update_entry(loaded, options={**ALL_SHOWN, **OPTIONS})
    form = await options_step(hass, loaded, "voicemail")
    result = await hass.config_entries.options.async_configure(
        form["flow_id"], user_input={CONF_VOICEMAIL: False, CONF_VOICEMAIL_DELAY: 30}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {
        **ALL_SHOWN,
        CONF_VOICEMAIL: False,
        CONF_VOICEMAIL_DELAY: 30,
    }


async def test_a_voice_left_empty_is_unset(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The voice and the greeting a form leaves empty are no longer saved."""
    hass.config_entries.async_update_entry(
        loaded, options={**ALL_SHOWN, **OPTIONS, CONF_RTP_PARSER: "stdlib"}
    )
    form = await options_step(hass, loaded, "voicemail")
    result = await hass.config_entries.options.async_configure(
        form["flow_id"], user_input={CONF_VOICEMAIL: True, CONF_VOICEMAIL_DELAY: 20}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {
        **ALL_SHOWN,
        CONF_RTP_PARSER: "stdlib",
        CONF_VOICEMAIL: True,
        CONF_VOICEMAIL_DELAY: 20,
    }


async def test_a_delay_longer_than_the_ring(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """A voicemail the door would give up before is refused."""
    ring_time = Setting(
        "voip_ring_time", "1", SettingCapability("x", minimum=30, maximum=120)
    )
    door.read_settings.return_value = (ring_time,)
    door.read_setting_values.return_value = {
        ring_time.ref: SettingValue("timeout", "40")
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    form = await options_step(hass, entry, "voicemail")
    assert form["description_placeholders"] == {"ring_time": "40", "margin": "2"}
    result = await hass.config_entries.options.async_configure(
        form["flow_id"], user_input={**OPTIONS, CONF_VOICEMAIL_DELAY: 39}
    )
    assert result["errors"] == {CONF_VOICEMAIL_DELAY: "voicemail_delay_too_long"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**OPTIONS, CONF_VOICEMAIL_DELAY: 38}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_the_options_of_a_door_station_not_loaded(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """Without the door station, its ring time is unknown: any delay is taken."""
    entry.add_to_hass(hass)
    form = await options_step(hass, entry, "voicemail")
    assert form["description_placeholders"]["ring_time"] == "?"
    result = await hass.config_entries.options.async_configure(
        form["flow_id"], user_input={**OPTIONS, CONF_VOICEMAIL_DELAY: 118}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
