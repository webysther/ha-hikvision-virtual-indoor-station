"""Fixtures: the door station mocked at the boundary of aiohikvision, as HA tests do.

The library's own tests run it against doubles of the measured devices; here the
DoorStation (ISAPI) is a mock, and the CallServer (SIP) a double whose calls the tests
ring, answer and end.
"""

from __future__ import annotations

from collections.abc import Generator
import time
from typing import Any, ClassVar
from unittest.mock import AsyncMock, MagicMock, create_autospec, patch

from aiohikvision import (
    AudioCodec,
    Call,
    CallError,
    CallState,
    DoorStation,
    DoorStationHealth,
    DoorStationInfo,
    EndReason,
    Firmware,
    Identity,
    Input,
    InputUse,
    Output,
    OutputUse,
    Overview,
    ReceiverStats,
    Screen,
    Stream,
    StreamId,
    Streaming,
    VideoAnswer,
    VideoCodec,
    VideoFormat,
)
from aiohikvision.services.intercom.talk import TalkChannel
from aiohikvision.sip.call_video import CallVideo
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.config_flow import (
    IndoorStationConfigFlow,
)
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.groups import ENTITY_GROUPS

# Documentation addresses (RFC 5737): no real network is described here
DOOR_IP = "192.0.2.10"
HA_IP = "192.0.2.20"
PACKAGE = "custom_components.hikvision_virtual_indoor_station"

IDENTITY = Identity(
    serial="TEST-SERIAL",
    model="DS-KD8003-IME1(B)",
    name="Door Station",
    firmware=Firmware.parse("V3.7.3", "build 260915"),
    mac="00:00:5e:00:53:01",
    device_type="VIS",
    hardware="1-1-0",
)
INFO = DoorStationInfo(
    identity=IDENTITY,
    doors=(1, 2),
    call_status=True,
    talk=TalkChannel("1", "G.711ulaw"),
    outputs=(
        Output(1, "COM1", OutputUse.ELECTRIC_LOCK),
        Output(2, "COM2", OutputUse.ELECTRIC_LOCK),
    ),
    # As a DS-KD8003 (V3.7.3) answers: inputs 2 and 4 can change, 1 and 3 cannot
    inputs=(
        Input(1, "AI1", InputUse.DOOR_CONTACT, (InputUse.DOOR_CONTACT,)),
        Input(2, "AI2", InputUse.DISABLED, (InputUse.DISABLED, InputUse.DOOR_CONTACT)),
        Input(3, "AI3", InputUse.EXIT_BUTTON, (InputUse.EXIT_BUTTON,)),
        Input(4, "AI4", InputUse.DISABLED, (InputUse.DISABLED, InputUse.EXIT_BUTTON)),
    ),
    # As a DS-KD8003 names its doors until someone changes them in its web page
    door_names=((1, "Door1"), (2, "Door2")),
    call_buttons=(1,),
)
# The streams of a DS-KD8003 (V3.7.3): 1080p and 720p H.264, key frames 2 s apart
STREAMS = (
    Stream(
        StreamId(1, 1),
        "REDACTED",
        VideoFormat(VideoCodec.H264, 1920, 1080, 30.0, 60, 4096),
        AudioCodec.G711_ULAW,
    ),
    Stream(
        StreamId(1, 2),
        "REDACTED",
        VideoFormat(VideoCodec.H264, 1280, 720, 30.0, 60, 2048),
        AudioCodec.G711_ULAW,
    ),
)
UNIQUE_ID = IDENTITY.stable_id
# Its calls on (SIP), every group of entities shown, and the touch screen's sub module
# read (that of tests/test_screen.py; none are by default): the entities the tests check
ALL_SHOWN: dict[str, Any] = {
    "sip": True,
    "shown_groups": list(ENTITY_GROUPS),
    "read_sub_modules": ["1"],
}
ENTRY_DATA = {
    CONF_HOST: DOOR_IP,
    CONF_USERNAME: "admin",
    CONF_PASSWORD: "s3cret-pass",
    CONF_PORT: 80,
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Load the integration from custom_components."""


class FakeTalkback:
    """The microphone of an answered call: it keeps what it is given."""

    codec = "G.711ulaw"
    payload_type = 0

    def __init__(self) -> None:
        """Start empty."""
        self.frames: list[bytes] = []

    def push(self, frame: bytes) -> None:
        """Keep a frame."""
        self.frames.append(frame)


class FakeSound:
    """The received RTP sound of a call, with its packet counters."""

    def __init__(self) -> None:
        """Start with empty packet counters."""
        self.stats = ReceiverStats()


class FakeCallServer:
    """aiohikvision's CallServer at its boundary: the tests ring and end the calls."""

    instances: ClassVar[list[FakeCallServer]] = []
    fail_start: ClassVar[OSError | None] = None

    def __init__(self, transport: Any, *, on_change: Any, **kwargs: Any) -> None:
        """Keep what the integration gives it."""
        self.transport = transport
        self.options = kwargs
        self.advertise: str = kwargs["advertise"]
        self._on_change = on_change
        self._on_audio = kwargs.get("on_audio")
        self.calls: dict[str, Call] = {}
        self.rejected: list[tuple[str, int]] = []
        self.started = False
        self.stopped = False
        self.profiles: dict[str, Any] = {}
        self.answered_with: VideoAnswer | None = None
        FakeCallServer.instances.append(self)

    async def start(self) -> None:
        """Listen, or fail as a taken port does."""
        if FakeCallServer.fail_start is not None:
            raise FakeCallServer.fail_start
        self.started = True

    async def stop(self) -> None:
        """End every call."""
        self.stopped = True
        for call in list(self.calls.values()):
            if call.state is not CallState.ENDED:
                self.end(call, EndReason.STOPPED)

    def current(self, door: str) -> Call | None:
        """Return the call of a door that has not ended."""
        return next(
            (
                c
                for c in self.calls.values()
                if c.door == door and c.state is not CallState.ENDED
            ),
            None,
        )

    def ring(self, door: str = DOOR_IP, call_id: str = "call-1") -> Call:
        """Have the door station call."""
        call = Call(id=call_id, door=door, callee="REDACTED", caller="Door Station")
        self.calls[call_id] = call
        self._on_change(call)
        return call

    def tell(self, call: Call) -> None:
        """Tell a call again, unchanged: a DS-KD8003 sends its lock's MESSAGE."""
        self._on_change(call)

    def _live(self, call_id: str, state: CallState) -> Call:
        call = self.calls.get(call_id)
        if call is None or call.state is not state:
            raise CallError(f"Call {call_id} is not {state.value}")
        return call

    async def answer(self, call_id: str, *, video: VideoAnswer | None = None) -> Call:
        """Answer: the microphone is ready, and the door's video when asked for."""
        self.answered_with = video
        call = self._live(call_id, CallState.RINGING)
        if video is VideoAnswer.RECEIVE:
            # The library's own: the tests hand it the pictures the door would send
            call._video_feed = CallVideo(lambda: None)
        call.microphone = FakeTalkback()  # type: ignore[assignment]  # a double of AudioSender
        call.sound = FakeSound()  # type: ignore[assignment]  # a double of RtpReceiver
        call.state = CallState.ANSWERED
        call.answered_at = time.monotonic()
        self._on_change(call)
        return call

    async def reject(self, call_id: str, code: int = 486) -> Call:
        """Refuse a ringing call."""
        call = self._live(call_id, CallState.RINGING)
        self.rejected.append((call_id, code))
        self.end(call, EndReason.REJECTED)
        return call

    async def hangup(self, call_id: str) -> Call:
        """Hang up an answered call."""
        call = self._live(call_id, CallState.ANSWERED)
        self.end(call, EndReason.HUNG_UP)
        return call

    def sound(self, call: Call, payload: bytes) -> None:
        """Have the door send 40 ms of its sound in a call."""
        assert self._on_audio is not None  # the integration listens to the door
        self._on_audio(call, payload)

    def end(self, call: Call, reason: EndReason) -> None:
        """End the call (the door hung up, the visitor left...)."""
        call.state = CallState.ENDED
        call.end_reason = reason
        call.ended_at = time.monotonic()
        call.microphone = None
        call.sound = None
        if call._video_feed is not None:
            call._video_feed.end()
            call._video_feed = None
        self._on_change(call)


@pytest.fixture(autouse=True)
def call_server() -> Generator[type[FakeCallServer]]:
    """Replace the SIP side, without sockets."""
    FakeCallServer.instances = []
    FakeCallServer.fail_start = None
    with (
        patch(f"{PACKAGE}.sip.CallServer", FakeCallServer),
        patch(f"{PACKAGE}.sip.async_get_source_ip", AsyncMock(return_value=HA_IP)),
    ):
        yield FakeCallServer


def rtsp_url(stream: StreamId, *, credentials: bool = True) -> str:
    """Return the RTSP address of a stream, as the door station's Streaming does."""
    account = "admin:s3cret-pass@" if credentials else ""
    return f"rtsp://{account}{DOOR_IP}:554/Streaming/Channels/{stream.isapi}"


@pytest.fixture
def streaming() -> MagicMock:
    """Mock the streams of the door station (aiohikvision's Streaming)."""
    service = MagicMock(spec=Streaming)
    service.streams.return_value = STREAMS
    service.snapshot.return_value = b"\xff\xd8jpeg\xff\xd9"
    service.rtsp_url.side_effect = rtsp_url
    service.rtsp_port.return_value = 554
    return service


@pytest.fixture
def door(streaming: MagicMock) -> Generator[MagicMock]:
    """Mock what aiohikvision.connect gives: the door station, its device, its streams.

    Connecting reads the door station: what a test makes ``read_info`` raise or
    return, connecting raises or reads.
    """
    station = create_autospec(DoorStation, instance=True)
    device = MagicMock(streaming=streaming)
    # The report of the device, as aiohikvision makes it (anonymized), in short
    device.report = AsyncMock(
        return_value=MagicMock(as_dict=MagicMock(return_value={"library": "0.2.0"}))
    )
    hik = MagicMock(device=device, door_station=station, model=INFO.identity.model)
    hik.camera.streams = STREAMS
    # No alert stream: a test that wants motion gives one (tests/test_motion.py)
    hik.events = None

    async def connecting(*args: Any, **kwargs: Any) -> MagicMock:
        station.info = await station.read_info()
        return hik

    with (
        patch(f"{PACKAGE}.connect", AsyncMock(side_effect=connecting)),
        patch(f"{PACKAGE}.config_flow.connect", AsyncMock(side_effect=connecting)),
    ):
        station.read_info.return_value = INFO
        station.hik = hik  # what connecting gave, for the tests that change it
        station.link = MagicMock()
        station.info = INFO
        station.read_outputs.return_value = INFO.outputs
        station.read_inputs.return_value = INFO.inputs
        # The DS-KD8003 of the capture: five video clients, the CPU at 88%
        station.read_health.return_value = DoorStationHealth(88, 5)
        station.read_settings.return_value = ()
        station.read_setting_values.return_value = {}
        # A change that changes no other setting with it
        station.write_setting.return_value = ()
        # An access log with nothing new; the doors' modes, when it holds them open
        station.read_access_events.return_value = ()
        station.read_door_modes.return_value = {}
        # A door station that does not tell its time (test_system.py tells it)
        station.read_clock.return_value = None
        # Its VoIP line rings first, as on the DS-KD8003 of the capture
        station.read_voip_first.return_value = True
        # Its home page says nothing (tests/test_overview.py gives it one)
        station.read_overview.return_value = Overview()
        # No touch screen (an attribute of the instance, which autospec leaves out)
        station.screen = create_autospec(Screen, instance=True)
        station.screen.limits.return_value = None
        yield station


@pytest.fixture
def entry() -> MockConfigEntry:
    """Return the entry of the door station."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        options=ALL_SHOWN,
        minor_version=IndoorStationConfigFlow.MINOR_VERSION,
    )


@pytest.fixture
async def loaded(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> MockConfigEntry:
    """Set the entry up."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.fixture
def server(
    loaded: MockConfigEntry, call_server: type[FakeCallServer]
) -> FakeCallServer:
    """Return the call server of the loaded entry."""
    return call_server.instances[-1]
