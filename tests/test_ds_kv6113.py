"""A door station unlike the DS-KD8003 of the other tests: a DS-KV6113-WPE1(C).

Shaped as a user's diagnostics describe it (firmware V2.2.65 build 231221): its
capabilities show no video, so the library has no streaming of its own, yet it has a
1080p and a 640x480 stream; one door, which its remote control opens, holds open and
brings back; no CPU usage (it answers no /ISAPI/System/status); and its VoIP line
registers through a YATE SIP stack. What the diagnostics do not tell (its outputs, the
uses each input may take) is left as a door station that does not say.
"""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import replace
from unittest.mock import MagicMock, patch

from aiohikvision import (
    AudioCodec,
    DoorStationHealth,
    DoorStationInfo,
    Firmware,
    Input,
    InputUse,
    Registration,
    Stream,
    StreamId,
    VideoCodec,
    VideoFormat,
)
from aiohikvision.services.intercom.talk import TalkChannel
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station import sip
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import DOOR_IP, IDENTITY, PACKAGE, FakeCallServer
from .test_calls import CALL, last_event, press

KV6113 = replace(
    IDENTITY,
    model="DS-KV6113-WPE1(C)",
    firmware=Firmware.parse("V2.2.65", "build 231221"),
    # As its deviceInfo writes it, after a tab the library strips
    device_type="Vis",
    hardware="0x0",
)
KV6113_INFO = DoorStationInfo(
    identity=KV6113,
    doors=(1,),
    call_status=True,
    talk=TalkChannel("1", "G.711ulaw"),
    # The uses its inputs read; the others each may take are not in the diagnostics
    inputs=(
        Input(1, "AI1", InputUse.DOOR_CONTACT, (InputUse.DOOR_CONTACT,)),
        Input(2, "AI2", InputUse.DISABLED, (InputUse.DISABLED,)),
        Input(3, "AI3", InputUse.EXIT_BUTTON, (InputUse.EXIT_BUTTON,)),
        Input(4, "AI4", InputUse.DISABLED, (InputUse.DISABLED,)),
    ),
    door_commands=("open", "alwaysOpen", "resume"),
)
KV6113_STREAMS = (
    Stream(
        StreamId(1, 1),
        "REDACTED",
        VideoFormat(VideoCodec.H264, 1920, 1080, 25.0, 24, 2048),
        AudioCodec.G711_ULAW,
    ),
    Stream(
        StreamId(1, 2),
        "REDACTED",
        VideoFormat(VideoCodec.H264, 640, 480, 25.0, 50, 2048),
        AudioCodec.G711_ULAW,
    ),
)
# The SIP stack its VoIP line registers with (a DS-KD8003's is HKVS/2.0)
YATE = "YATE/5.5.0"


@pytest.fixture
def kv6113(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    streaming: MagicMock,
) -> Generator[MagicMock]:
    """Mock a DS-KV6113-WPE1(C): its streams asked for, its capabilities show none."""
    door.read_info.return_value = door.info = KV6113_INFO
    door.hik.model = KV6113.model
    door.hik.device.streaming = None
    door.hik.camera = None
    door.read_inputs.return_value = KV6113_INFO.inputs
    door.read_health.return_value = DoorStationHealth(None, 3)
    streaming.streams.return_value = KV6113_STREAMS
    with patch(f"{PACKAGE}.Streaming", return_value=streaming):
        yield door


@pytest.fixture
async def kv6113_loaded(
    hass: HomeAssistant, entry: MockConfigEntry, kv6113: MagicMock
) -> MockConfigEntry:
    """Set the DS-KV6113-WPE1(C) up."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_its_device_and_entities(
    hass: HomeAssistant, kv6113_loaded: MockConfigEntry
) -> None:
    """Its cameras, one door, and no CPU usage: what it has, and nothing else."""
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, KV6113.stable_id), kv6113_loaded.entry_id
    )
    assert device is not None
    assert device.model == "DS-KV6113-WPE1(C)"
    assert device.sw_version == "V2.2.65 build 231221"
    # A camera of each stream, though its capabilities show none
    assert hass.states.get("camera.door_station_main_stream") is not None
    assert er.async_get(hass).async_get("camera.door_station_sub_stream") is not None
    # One door: its button and switch are not numbered
    assert hass.states.get("button.door_station_open_door") is not None
    assert not hass.states.get("button.door_station_open_door_1")
    # Its remote control holds the door open (a switch off by default)
    assert er.async_get(hass).async_get("switch.door_station_hold_door_open")
    # No system status: no CPU usage, but the video sessions
    assert hass.states.get("sensor.door_station_cpu_usage") is None
    assert hass.states.get("sensor.door_station_video_sessions").state == "3"


async def test_a_call_rings_is_answered_and_refused(
    hass: HomeAssistant, kv6113_loaded: MockConfigEntry
) -> None:
    """Its button rings Home Assistant, which answers, hangs up and refuses."""
    server = FakeCallServer.instances[-1]
    server.ring()
    await hass.async_block_till_done()
    assert hass.states.get(CALL).state == "ringing"
    assert last_event(hass)[0] == "ring"
    await press(hass, "answer")
    assert hass.states.get(CALL).state == "answered"
    await press(hass, "hang_up")
    assert hass.states.get(CALL).state == "idle"
    server.ring(call_id="call-2")
    await hass.async_block_till_done()
    await press(hass, "reject")
    assert hass.states.get(CALL).state == "idle"
    assert last_event(hass)[0] == "rejected"


async def test_its_diagnostics(
    hass: HomeAssistant, kv6113_loaded: MockConfigEntry
) -> None:
    """The diagnostics read as the user's; a renewed registration is the one shown."""
    sip_server: sip.SipServer = hass.data[sip.DATA_SIP]
    registrar = sip_server.registrar
    first = Registration("100", DOOR_IP, 5060, "sip:100@door", 0, YATE)
    registrar._registrations[(DOOR_IP, "100")] = first
    sip_server._registered(first, True)
    # Renewed from the same contact: the registrar keeps it, without telling anyone
    registrar._registrations[(DOOR_IP, "100")] = replace(first, expires_at=1e12)
    data = await async_get_config_entry_diagnostics(hass, kv6113_loaded)
    assert data["device"] == {
        "model": "DS-KV6113-WPE1(C)",
        "firmware": "V2.2.65 build 231221",
        "hardware": "0x0",
        "device_type": "Vis",
    }
    assert data["doors"] == [1]
    assert data["speaker"] == "G.711ulaw"
    assert [stream["id"] for stream in data["streams"]] == ["101", "102"]
    assert data["streams"][1]["video"]["width"] == 640
    assert data["load"] == {"cpu_percent": None, "video_sessions": 3}
    assert data["inputs"] == ["door_contact", "disabled", "exit_button", "disabled"]
    assert data["sip"]["registered"]
    assert data["sip"]["user_agent"] == YATE
    # The renewal's end, not the first registration's, long gone
    assert data["sip"]["expires_in"] > 0
