"""A door station and its calls, as the entities, services and cards of an entry see it.

The call itself lives in the SIP server (aiohikvision's ``CallServer``); the station
keeps the latest call of its door, tells the entities and the cards when it changes, and
carries out the commands: answer, hang up, reject (each naming the call, so a late click
never touches the next call), and open a door. Its voicemail answers the rings nobody
answers, when its options want it (voicemail.py).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import replace
from datetime import datetime, timedelta
import hashlib
import logging
import re
import time
from typing import TYPE_CHECKING, Final, TypedDict, overload

from aiohikvision import (
    Call,
    CallError,
    CallState,
    DoorMode,
    DoorStation,
    DoorStationInfo,
    HikvisionError,
    LiveHub,
    LiveView,
    PictureRefused,
    ScreenLimits,
    ScreenPicture,
    Setting,
    SettingValue,
    StreamId,
    SubModule,
    VideoAnswer,
)
from homeassistant.const import CONF_HOST
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    CALL_ANSWERED,
    CALL_IDLE,
    CALL_RINGING,
    CALL_VOICEMAIL,
    CLOCK_TOLERANCE,
    CONF_CARD,
    DOMAIN,
    OPEN_DOOR,
    SIP_KEEPALIVE_TIMEOUT,
    SIP_UNHEARD_GRACE,
    sip_enabled,
)
from .groups import (
    CALL_KEYS,
    REMOVED,
    group_of,
    read_sub_modules,
    screen_module,
    shown_groups,
)
from .motion import MotionLog
from .screen import ScreenCopies
from .visits import VisitLog
from .voicemail import Voicemail

if TYPE_CHECKING:
    from aiohikvision import (
        Device,
        EventMonitor,
        EventSource,
        Registration,
        RingbackLimits,
        Stream,
        Streaming,
    )
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import AccessCoordinator, HealthCoordinator, SettingsCoordinator
    from .screen import ScreenCoordinator
    from .sip import SipServer

_LOGGER = logging.getLogger(__name__)

# A call is named outside Home Assistant by a digest of its SIP Call-ID: the phones'
# notifications cross Apple's and Google's push services, and a Call-ID can carry the
# door's address. 16 hex digits (64 bits) cannot be guessed while a call lasts.
TOKEN_LENGTH: Final = 16
# The page of a door station's web interface (DS-KD8003, V3.7.3) where its sub modules,
# the touch screen among them, are set
SUB_MODULES_PAGE: Final = "/doc/index.html#/config/door/subModuleConfig"
# aiohikvision's setting of how long the door station rings its VoIP line (seconds)
RING_TIME_SETTING: Final = "voip_ring_time"
# The names a door station gives its doors until someone changes them in its web page:
# "Door1" and "Door2" on a DS-KD8003 (aiohikvision's DoorStationInfo.door_names)
FACTORY_DOOR_NAME: Final = re.compile(r"door\s*\d+", re.IGNORECASE)
# aiohikvision's setting of a door's name: its channel is the door's number
DOOR_NAME_KEY: Final = "door_name"


def call_token(call_id: str) -> str:
    """Return the name of a call outside Home Assistant."""
    return hashlib.sha256(call_id.encode()).hexdigest()[:TOKEN_LENGTH]


@overload
def wall_clock(monotonic: float) -> datetime: ...
@overload
def wall_clock(monotonic: None) -> None: ...
@overload
def wall_clock(monotonic: float | None) -> datetime | None: ...
def wall_clock(monotonic: float | None) -> datetime | None:
    """When a moment of the monotonic clock was, in UTC."""
    if monotonic is None:
        return None
    return dt_util.utcnow() - timedelta(seconds=time.monotonic() - monotonic)


class DeviceFields(TypedDict):
    """The fields of a door station's device (those of DeviceInfo it sets)."""

    identifiers: set[tuple[str, str]]
    connections: set[tuple[str, str]]
    manufacturer: str
    model: str | None
    name: str | None
    serial_number: str | None
    sw_version: str
    hw_version: str | None
    configuration_url: str


class IndoorStation:
    """The indoor station of one door station."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        door: DoorStation,
        info: DoorStationInfo,
        door_ip: str,
    ) -> None:
        """Build it; the SIP server is attached once it hears the door (if it does)."""
        self.hass = hass
        self.entry = entry
        self.door = door
        self.info = info
        self.door_ip = door_ip
        # Whether it calls Home Assistant (SIP): a change reloads the entry
        self.sip_enabled = sip_enabled(entry.options)
        # The groups of entities its options show: a change reloads the entry
        self.shown_groups = shown_groups(entry.options)
        # The sub modules its options read (their ids); the others are not read at all
        self.read_sub_modules = read_sub_modules(entry.options)
        self.sip: SipServer | None = None
        self.call: Call | None = None
        self.registration: Registration | None = None
        self.health: HealthCoordinator | None = None
        # The device over ISAPI (its report), and its streams, each a camera
        self.device: Device | None = None
        self.streaming: Streaming | None = None
        self.streams: tuple[Stream, ...] = ()
        # One hub shares a single RTSP session of each stream between all cards.  It is
        # deliberately separate from Home Assistant's camera player: that player cannot
        # hand its H.264 packets to a browser WebCodecs decoder.
        self.live: LiveHub | None = None
        self.settings: SettingsCoordinator | None = None
        # Every setting it offers, entities or not: the diagnostics list them, as what
        # a model offers that the integration does not use yet
        self.offered_settings: tuple[Setting, ...] = ()
        # Its access log, when it keeps one: how its doors opened, its alarms
        self.access: AccessCoordinator | None = None
        # Its events (the alert stream) and, of them, the motion of its camera
        self.events: EventMonitor | None = None
        self.motion: EventSource | None = None
        # Its touch screen: the module, and the pictures it shows (when it shows any)
        self.screen: ScreenCoordinator | None = None
        self.screen_copies = ScreenCopies(hass, info.identity.stable_id)
        self.visits = VisitLog(hass, entry.entry_id)
        # How often its camera saw motion (followed while it notifies motion)
        self.motion_log = MotionLog(hass, entry.entry_id)
        # Answers the rings nobody answers, when its options want it
        self.voicemail = Voicemail(hass, self)
        # When the door's last keepalive arrived, and since when it is unheard
        self.last_heard: float | None = None
        self._unheard_since = time.monotonic()
        # How many datagrams the SIP server had ignored when the door was last heard
        # (None until the station first checks it): more since, from other addresses,
        # while the door is unheard, and a router likely changes its address
        self._ignored_before: int | None = None
        self._was_registered = False
        self._listeners: list[Callable[[], None]] = []
        self._call_listeners: list[Callable[[Call], None]] = []
        self._audio_listeners: list[Callable[[Call, bytes], None]] = []

    @property
    def unique_id(self) -> str:
        """The serial of the door station, as identifiers take it."""
        return self.info.identity.stable_id

    def hides(self, unique_id: str | None) -> bool:
        """Whether an entity is in a group the options do not show.

        Or one only the calls bring, while the options keep the calls (SIP) off.
        """
        key = (unique_id or "").removeprefix(f"{self.unique_id}_")
        if key in CALL_KEYS and not self.sip_enabled:
            return True
        # <serial>_<key>: a key in no group (or no unique ID) is always shown
        group = group_of(key)
        return group is not None and group not in self.shown_groups

    def adding(
        self, add: AddConfigEntryEntitiesCallback
    ) -> AddConfigEntryEntitiesCallback:
        """Return a platform's way to add entities that leaves out the hidden ones."""

        def add_shown(
            new_entities: Iterable[Entity],
            update_before_add: bool = False,
            *,
            config_subentry_id: str | None = None,
        ) -> None:
            add(
                [entity for entity in new_entities if not self.hides(entity.unique_id)],
                update_before_add,
                config_subentry_id=config_subentry_id,
            )

        return add_shown

    @callback
    def async_remove_hidden(self) -> None:
        """Take what the options hide, and what is gone, out of the registries.

        The entities of the hidden groups, created before their group was hidden (the
        platforms create none), and the touch screen's device when they remove its sub
        module, which takes its entities with it; and the entities this integration no
        longer creates (groups.REMOVED).
        """
        registry = er.async_get(self.hass)
        removed = {f"{self.unique_id}_{key}" for key in REMOVED}
        for registered in er.async_entries_for_config_entry(
            registry, self.entry.entry_id
        ):
            if self.hides(registered.unique_id) or registered.unique_id in removed:
                registry.async_remove(registered.entity_id)
        devices = dr.async_get(self.hass)
        screen = f"{self.unique_id}_screen_"
        read = {f"{screen}{module}" for module in self.read_sub_modules}
        for device in dr.async_entries_for_config_entry(devices, self.entry.entry_id):
            if any(
                domain == DOMAIN
                and identifier.startswith(screen)
                and identifier not in read
                for domain, identifier in device.identifiers
            ):
                devices.async_remove_device(device.id)

    @property
    def device_info(self) -> DeviceInfo:
        """The door station as a device."""
        # DeviceFields sets some of DeviceInfo's optional keys, and mypy wants each
        # optional key of the target named in the expanded one
        return DeviceInfo(**self.device_fields)  # type: ignore[typeddict-item]

    @property
    def device_fields(self) -> DeviceFields:
        """The fields of the door station's device, for the device registry.

        Not a DeviceInfo: from Home Assistant 2026.12 that is a dataclass, which may no
        longer be unpacked into async_get_or_create.
        """
        identity = self.info.identity
        host = self.entry.data[CONF_HOST]
        return {
            "identifiers": {(DOMAIN, self.unique_id)},
            "connections": {(CONNECTION_NETWORK_MAC, identity.mac)}
            if identity.mac
            else set(),
            "manufacturer": "Hikvision",
            "model": identity.model,
            "name": identity.name,
            "serial_number": identity.serial or None,
            "sw_version": str(identity.firmware),
            "hw_version": identity.hardware,
            # Its web page over HTTPS, on the standard port whatever port ISAPI is
            # reached on: the account is typed into it
            "configuration_url": f"https://{host}",
        }

    @property
    def screen_configuration_url(self) -> str:
        """The door station's web page where its sub modules are set."""
        return f"https://{self.entry.data[CONF_HOST]}{SUB_MODULES_PAGE}"

    @property
    def screen_module(self) -> SubModule | None:
        """The touch screen plugged into the door station, if any.

        One the options keep: groups.py's screen_module.
        """
        return screen_module(
            self.info.sub_modules,
            self.settings.settings if self.settings else (),
            self.read_sub_modules,
        )

    @property
    def screen_device_info(self) -> DeviceInfo:
        """The touch screen as a device of its own, through the door station's.

        Without a sub module listed, its entities are the door station's.
        """
        module = self.screen_module
        if module is None:
            return self.device_info
        return DeviceInfo(
            identifiers={(DOMAIN, f"{self.unique_id}_screen_{module.id}")},
            manufacturer="Hikvision",
            model=module.type or None,
            sw_version=module.firmware,
            translation_key="touch_screen",
            translation_placeholders={"name": self.info.identity.name},
            configuration_url=self.screen_configuration_url,
            # The door station's device is registered at setup, before the platforms
            via_device_id=dr.async_get_device_id_by_identifier(
                self.hass, (DOMAIN, self.unique_id), config_entry_id=self.entry.entry_id
            ),
        )

    def phone_device_info(self, subentry_id: str, phone: str) -> DeviceInfo:
        """Return a phone as a device of its own, through the door station's."""
        return DeviceInfo(
            identifiers={(DOMAIN, f"{self.unique_id}_phone_{subentry_id}")},
            translation_key="phone",
            translation_placeholders={"phone": phone, "name": self.entry.title},
            via_device_id=dr.async_get_device_id_by_identifier(
                self.hass, (DOMAIN, self.unique_id), config_entry_id=self.entry.entry_id
            ),
        )

    # ------------------------------------------------------------ state

    @property
    def call_state(self) -> str:
        """idle, ringing, answered, or voicemail (answered by it)."""
        if self.call is None or self.call.state is CallState.ENDED:
            return CALL_IDLE
        if self.call.state is CallState.RINGING:
            return CALL_RINGING
        return CALL_VOICEMAIL if self.voicemail.holds(self.call) else CALL_ANSWERED

    @property
    def ring_time(self) -> int | None:
        """How long the door station rings Home Assistant (seconds); None unread.

        The door gives up a call it rang for that long (its VoIP line's ring duration).
        """
        settings = self.settings
        if settings is None:  # pragma: no cover (read before the door can ring)
            return None
        for setting in settings.settings:
            if setting.key == RING_TIME_SETTING:
                value = settings.data.values.get(setting.ref)
                read = setting.read(value) if value is not None else None
                return read if isinstance(read, int) else None
        return None

    @property
    def registered(self) -> bool:
        """Whether the door's VoIP line is registered here, or keeps alive with us.

        After a restart of Home Assistant the door only registers again when its
        registration runs out, but it keeps sending its keepalives: it still calls here.
        """
        if self.registration is not None:
            return True
        return (
            self.last_heard is not None
            and time.monotonic() - self.last_heard < SIP_KEEPALIVE_TIMEOUT
        )

    @property
    def issue_id(self) -> str:
        """The repair issue of a door that does not call Home Assistant."""
        return f"door_unheard_{self.entry.entry_id}"

    @property
    def elsewhere_issue_id(self) -> str:
        """The repair issue of a door whose SIP seems to arrive from another address."""
        return f"sip_elsewhere_{self.entry.entry_id}"

    @property
    def priority_issue_id(self) -> str:
        """The repair issue of a door station that rings its VoIP line late."""
        return f"voip_not_first_{self.entry.entry_id}"

    @property
    def clock_issue_id(self) -> str:
        """The repair issue of a door station whose clock is wrong."""
        return f"clock_off_{self.entry.entry_id}"

    @property
    def talk_codec(self) -> str | None:
        """The G.711 variant of the microphone during the answered call."""
        call = self.call
        if (
            call is None
            or call.state is not CallState.ANSWERED
            or call.microphone is None
        ):
            return None
        return call.microphone.codec

    def summary(self) -> list[str]:
        """Return what was set up for the door station, in a few lines for a debug log.

        With the library's record of how it recognised the device, it is what a fix
        needs: the doors and what opens them, the inputs and outputs, the speaker, the
        cameras, the settings offered, the SIP server and the phones.
        """
        info = self.info
        outputs = ", ".join(
            f"{item.name or item.number} {item.use}" for item in info.outputs
        )
        inputs = ", ".join(
            f"{item.name or item.number} {item.use}" for item in info.inputs
        )
        cameras = ", ".join(
            f"{stream.id.isapi} ({'main' if stream.id.index == 1 else 'off at first'})"
            for stream in self.streams
        )
        speaker = info.talk.codec if info.talk else "none"
        status = "read" if info.call_status else "not offered"
        read = len(self.settings.settings) if self.settings else 0
        settings = f"{len(self.offered_settings)} ({read} read)"
        sip = (
            "SIP server at {}:{}, hearing {}".format(*self.sip.contact, self.door_ip)
            if self.sip
            else "SIP off"
        )
        phones = len(self.entry.subentries)
        identity = info.identity
        return [
            f"Set up {identity.model} {identity.firmware} at {self.door_ip}",
            f"Doors {list(info.doors)}, opening {list(info.locks)}; "
            f"outputs: {outputs or 'not said'}; inputs: {inputs or 'not said'}",
            f"Speaker: {speaker}; call status: {status}; settings offered: {settings}",
            f"Cameras: {cameras or 'none listed'}",
            f"{sip}; phones: {phones}",
        ]

    def door_buttons(self) -> dict[int, str]:
        """Return the entity ID of each door's button, by door number."""
        registry = er.async_get(self.hass)
        buttons: dict[int, str] = {}
        for door in self.info.doors or (1,):
            unique_id = f"{self.unique_id}_{OPEN_DOOR}_{door}"
            if entity_id := registry.async_get_entity_id("button", DOMAIN, unique_id):
                buttons[door] = entity_id
        return buttons

    def door_station_names(self) -> dict[int, str]:
        """Return the names the door station gives its doors, by door ("Gate").

        Set in its web page; its factory names ("Door1", "Door2") are left out, as they
        say no more than the door's number. Read as the entry is set up.
        """
        return {
            door: name
            for door, name in self.info.door_names
            if not FACTORY_DOOR_NAME.fullmatch(name)
        }

    def door_names(self) -> dict[str, str]:
        """Return the names a person gave the doors' buttons ("Open gate"), by door.

        The cards and the phones' notifications name a door's key so; the others as
        the integration names its buttons, in the language of each person. Keys are
        strings, as JSON's.
        """
        registry = er.async_get(self.hass)
        return {
            str(door): entity.name
            for door, entity_id in self.door_buttons().items()
            if (entity := registry.async_get(entity_id)) is not None and entity.name
        }

    @callback
    def async_door_renamed(
        self, event: Event[er.EventEntityRegistryUpdatedData]
    ) -> None:
        """Tell the cards when a person renames a door's button."""
        if event.data["entity_id"] in self.door_buttons().values():
            self._notify()

    def snapshot(self) -> dict[str, object]:
        """Return the state the cards are given."""
        call = self.call
        return {
            # Off, the cards show no key of a call, nor that the door cannot call
            "sip": self.sip_enabled,
            "registered": self.registered,
            "doors": list(self.info.doors),
            "locks": list(self.info.locks),
            "speaker": self.info.talk is not None,
            "door_names": self.door_names(),
            "door_station_names": {
                str(door): name for door, name in self.door_station_names().items()
            },
            # The defaults of its cards (its options): a card's configuration overrides
            "card": dict(self.entry.options.get(CONF_CARD, {})),
            "call": None
            if call is None
            else {
                "id": call.id,
                # How the phones' notifications name it (the panel answers by it)
                "token": call_token(call.id),
                "state": call.state.value,
                "caller": call.caller,
                "callee": call.callee,
                "end_reason": call.end_reason.value if call.end_reason else None,
                # The door's video comes with the call (asked for on answering)
                "video": call.receives_video,
                # Voicemail answered it: answering it from a card takes it over
                "voicemail": self.voicemail.holds(call),
                "started_at": _iso(wall_clock(call.started_at)),
                "answered_at": _iso(wall_clock(call.answered_at)),
                "ended_at": _iso(wall_clock(call.ended_at)),
            },
        }

    def live_view(self, stream: StreamId, *, audio: bool = False) -> LiveView | None:
        """Return a shared WebCodecs view of a stream it has; None when it has none.

        With ``audio``, the view brings the stream's sound too (monitoring).
        """
        streaming = self.streaming
        if streaming is None:
            return None
        # Devices that do not list their streams still have their main stream
        if self.streams and stream not in {item.id for item in self.streams}:
            return None
        if self.live is None:
            self.live = LiveHub()
        # An account the RTSP refuses stops the link, as one ISAPI refuses does: no more
        # failed logins (the door station locks it after a few), and the next check of
        # the door station asks to sign in again
        return self.live.view(
            lambda: streaming.rtsp_url(stream),
            audio=audio,
            on_refused=streaming.rtsp_refused,
        )

    def call_video(self) -> LiveView | None:
        """Return a view of the answered call's video; None when it has none."""
        call = self.call
        if (
            call is None
            or call.state is not CallState.ANSWERED
            or not call.receives_video
        ):
            return None
        return call.watch()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Be told of every change; returns the way to stop."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def async_add_call_listener(
        self, listener: Callable[[Call], None]
    ) -> Callable[[], None]:
        """Be told of each change of a call; returns the way to stop."""
        self._call_listeners.append(listener)
        return lambda: self._call_listeners.remove(listener)

    @callback
    def async_add_audio_listener(
        self, listener: Callable[[Call, bytes], None]
    ) -> Callable[[], None]:
        """Hear the door's sound of the answered calls; return what stops it."""
        self._audio_listeners.append(listener)
        return lambda: self._audio_listeners.remove(listener)

    @callback
    def door_audio(self, call: Call, payload: bytes) -> None:
        """Hand on 40 ms of the door's sound of a call (G.711, as it came)."""
        for listener in list(self._audio_listeners):
            listener(call, payload)

    @callback
    def call_changed(self, call: Call) -> None:
        """Take a change of a call of this door: it rang, was answered or ended."""
        self.call = call
        self.voicemail.call_changed(call)
        self.visits.record(
            call, wall_clock(call.started_at), self.voicemail.outcome(call)
        )
        self._tell(call)

    @callback
    def take_over(self, call: Call) -> bool:
        """Take a call from voicemail: a person answers it; False if it holds none.

        The greeting or the recording stops, and the entities and the cards are told
        that the call is answered.
        """
        if not self.voicemail.take_over(call):
            return False
        self._tell(call)
        return True

    @callback
    def _tell(self, call: Call) -> None:
        for listener in list(self._call_listeners):
            listener(call)
        self._notify()

    @callback
    def outputs_changed(self) -> None:
        """Take the outputs, read again: a door may have gained or lost its lock.

        A door's button exists while it has its lock: the entry reloads to add or
        remove it.
        """
        health = self.health.data if self.health is not None else None
        if health is None or health.outputs == self.info.outputs:
            return
        locks = self.info.locks
        self.info = replace(self.info, outputs=health.outputs)
        self._notify()
        if self.info.locks != locks:
            self.hass.config_entries.async_schedule_reload(self.entry.entry_id)

    @callback
    def door_names_changed(self) -> None:
        """Take the doors' names, read again or just written.

        Its buttons, the cards and the phones' notifications name a door by it
        (door_station_names), whether it changed in Home Assistant or in the door
        station's web page; a button's name is fixed while it exists, so the entry
        reloads to name it again. A name left empty is not a name.
        """
        assert self.settings is not None  # a listener of the settings
        names = dict(self.info.door_names)
        read = {
            int(channel): name
            for (key, channel), value in self.settings.data.values.items()
            if key == DOOR_NAME_KEY and (name := value.value.strip())
        }
        if all(names.get(door) == name for door, name in read.items()):
            return
        self.info = replace(
            self.info, door_names=tuple(sorted({**names, **read}.items()))
        )
        self._notify()
        self.hass.config_entries.async_schedule_reload(self.entry.entry_id)

    @callback
    def inputs_changed(self) -> None:
        """Take the inputs, read again: its web page can change what each one reads."""
        settings = self.settings.data if self.settings is not None else None
        if settings is None or settings.inputs == self.info.inputs:
            return
        self.info = replace(self.info, inputs=settings.inputs)
        self._notify()

    @callback
    def async_check_clock(self) -> None:
        """Say when the door station's clock is minutes away from Home Assistant's.

        It stamps its access log, its snapshots and the date over its video with it.
        """
        settings = self.settings.data if self.settings is not None else None
        ahead = settings.clock_ahead if settings is not None else None
        if ahead is None or abs(ahead) <= CLOCK_TOLERANCE.total_seconds():
            ir.async_delete_issue(self.hass, DOMAIN, self.clock_issue_id)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self.clock_issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="clock_off",
            translation_placeholders={
                "name": self.entry.title,
                "minutes": str(round(abs(ahead) / 60)),
            },
            learn_more_url="https://github.com/webysther/ha-hikvision-virtual-indoor-station#troubleshooting",
        )

    @callback
    def async_check_priority(self) -> None:
        """Say when the door station rings its VoIP line after another target.

        Its button calls its targets by priority: Home Assistant rings only once the
        ones before it went unanswered for their timeout, while the visitor waits. With
        the calls (SIP) off, it rings others only.
        """
        settings = self.settings.data if self.settings is not None else None
        if not self.sip_enabled or settings is None or settings.voip_first is not False:
            ir.async_delete_issue(self.hass, DOMAIN, self.priority_issue_id)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self.priority_issue_id,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key="voip_not_first",
            translation_placeholders={"name": self.entry.title},
            data={"entry_id": self.entry.entry_id},
        )

    async def async_ring_voip_first(self) -> None:
        """Have the door station ring its VoIP line first; read its settings again."""
        await self.door.ring_voip_first()
        if self.settings is not None:  # pragma: no branch  # set up with the station
            await self.settings.async_request_refresh()

    @callback
    def registration_changed(self, registration: Registration | None) -> None:
        """Take a change of the registration of the door's VoIP line."""
        self.registration = registration
        self.async_check_presence()

    @callback
    def heard(self) -> None:
        """Take a keepalive of the door: it still calls here."""
        self.last_heard = time.monotonic()
        if not self._was_registered:
            self.async_check_presence()

    @callback
    def async_check_presence(self) -> None:
        """Tell the entities when the door starts or stops calling here.

        A door unheard for longer than a registration lasts has a repair issue: its
        VoIP line does not point at Home Assistant. When SIP came meanwhile from
        addresses that are no door station's, a second one says a router may change
        the door's address (NAT). With the calls (SIP) off, it is not expected to call.
        """
        if not self.sip_enabled:
            return
        registered = self.registered
        ignored = self.sip.ignored if self.sip is not None else 0
        if self._ignored_before is None:
            self._ignored_before = ignored
        if registered:
            self._unheard_since = time.monotonic()
            self._ignored_before = ignored
            ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
            ir.async_delete_issue(self.hass, DOMAIN, self.elsewhere_issue_id)
        elif time.monotonic() - self._unheard_since > SIP_UNHEARD_GRACE.total_seconds():
            self._report_elsewhere(ignored - self._ignored_before)
            address, port = ("", 0) if self.sip is None else self.sip.contact
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                self.issue_id,
                # Its fix points the door's VoIP line at Home Assistant (repairs.py)
                is_fixable=True,
                data={"entry_id": self.entry.entry_id},
                severity=ir.IssueSeverity.WARNING,
                translation_key="door_unheard",
                translation_placeholders={
                    "name": self.entry.title,
                    "address": address,
                    "port": str(port),
                },
                learn_more_url="https://github.com/webysther/ha-hikvision-virtual-indoor-station#troubleshooting",
            )
        if registered != self._was_registered:
            self._was_registered = registered
            self._notify()

    def _report_elsewhere(self, ignored: int) -> None:
        """Raise the issue of SIP that arrives from elsewhere, and log it once."""
        if not ignored:
            return
        issues = ir.async_get(self.hass)
        if issues.async_get_issue(DOMAIN, self.elsewhere_issue_id) is None:
            _LOGGER.warning(
                "%s is not heard on SIP, but %d SIP datagrams came from addresses that "
                "are no door station's and were ignored: a router between them may "
                "change its address (NAT). Debug logging shows their addresses",
                self.entry.title,
                ignored,
            )
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self.elsewhere_issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="sip_elsewhere",
            translation_placeholders={
                "name": self.entry.title,
                "count": str(ignored),
                "door": self.door_ip,
            },
            learn_more_url="https://github.com/webysther/ha-hikvision-virtual-indoor-station#troubleshooting",
        )

    @callback
    @callback
    def async_options_changed(self) -> None:
        """Tell the cards: the defaults of the cards may have changed."""
        self._notify()

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    # ------------------------------------------------------------ commands

    def _live_call(self, call_id: str | None, state: CallState, missing: str) -> Call:
        call = self.call
        if call is None or (call_id is None and call.state is not state):
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key=missing
            )
        if (call_id is not None and call.id != call_id) or call.state is not state:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="call_gone"
            )
        return call

    def _server(self) -> SipServer:
        if self.sip is None:  # pragma: no cover (attached before the entities exist)
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="no_sip"
            )
        return self.sip

    async def async_answer(
        self,
        call_id: str | None = None,
        *,
        video: bool = False,
        voicemail: bool = False,
    ) -> Call:
        """Answer the ringing call; the first who answers takes it.

        ``video`` asks for the door's video with the call (SIP), for a card that shows
        it; the call is answered without it when it cannot come. A person answering a
        call voicemail holds takes it over (it is already answered); ``voicemail`` is
        voicemail itself answering.
        """
        held = self.call
        if (
            not voicemail
            and held is not None
            and call_id in (None, held.id)
            and self.take_over(held)
        ):
            return held
        call = self._live_call(call_id, CallState.RINGING, "no_ringing_call")
        try:
            return await self._server().calls.answer(
                call.id, video=VideoAnswer.RECEIVE if video else None
            )
        except CallError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="answer_failed",
                translation_placeholders={"error": str(err)},
            ) from err

    async def async_reject(self, call_id: str | None = None) -> Call:
        """Refuse the ringing call: the door shows "busy"."""
        call = self._live_call(call_id, CallState.RINGING, "no_ringing_call")
        try:
            return await self._server().calls.reject(call.id)
        except CallError as err:  # pragma: no cover (it ended within the same tick)
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="call_gone"
            ) from err

    async def async_hangup(self, call_id: str | None = None) -> Call:
        """End the answered call."""
        call = self._live_call(call_id, CallState.ANSWERED, "no_answered_call")
        try:
            return await self._server().calls.hangup(call.id)
        except CallError as err:  # pragma: no cover (it ended within the same tick)
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="call_gone"
            ) from err

    async def async_open_door(self, door: int = 1) -> None:
        """Open a door through its lock relay; refuse one whose output has no lock."""
        output = self.info.output_of(door)
        if door not in self.info.locks and output is not None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_a_lock",
                translation_placeholders={"door": str(door), "use": output.use.value},
            )
        try:
            await self.door.open_door(door)
        except HikvisionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="open_door_failed",
                translation_placeholders={"door": str(door), "error": str(err)},
            ) from err

    @property
    def sip_contact(self) -> tuple[str, int]:
        """Where the door's VoIP line registers: our address as the door reaches it."""
        return self._server().contact

    async def async_point_voip_line(self) -> None:
        """Have the door's VoIP line register with Home Assistant (it is read back).

        The door registers again within moments: the repair issue comes back only if it
        still is not heard once a registration has had time to arrive.
        """
        address, port = self.sip_contact
        await self.door.point_voip_line(address, port)
        self._unheard_since = time.monotonic()

    async def async_hold_door_open(self, door: int, *, held: bool) -> None:
        """Hold a door open, or bring it back to normal; show it at once."""
        assert self.settings is not None  # created before the platforms
        try:
            await self.door.hold_door_open(door, held=held)
        except HikvisionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="hold_door_failed",
                translation_placeholders={"door": str(door), "error": str(err)},
            ) from err
        mode = DoorMode.ALWAYS_OPEN if held else DoorMode.NORMAL
        settings = self.settings.data
        self.settings.async_set_updated_data(
            replace(settings, door_modes={**settings.door_modes, door: mode})
        )

    async def async_restart(self) -> None:
        """Restart the door station: unreachable for a minute or two, then back.

        Its entities are unavailable meanwhile, and a call in progress ends.
        """
        assert self.device is not None  # set as the entry is set up
        try:
            await self.device.system.reboot()
        except HikvisionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="restart_failed",
                translation_placeholders={"error": str(err)},
            ) from err

    async def async_set_setting(
        self, setting: Setting, value: bool | int | str
    ) -> None:
        """Change a setting of the door station (it is read back); show it at once.

        A change may change other settings with it (an image feature switched off to
        make room for this one, as WDR does to BLC): they are read again at once
        rather than at the next poll.
        """
        assert self.settings is not None  # created before the platforms
        current = self.settings.data.values.get(setting.ref)
        try:
            others = await self.door.write_setting(setting, value, current=current)
        except HikvisionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="setting_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        field = current.field if current is not None else setting.spec.fields[0]
        values = {
            **self.settings.data.values,
            setting.ref: SettingValue(field, setting.written(value)),
        }
        self.settings.async_set_updated_data(replace(self.settings.data, values=values))
        if others:
            await self.settings.async_request_refresh()

    def require_screen(self) -> ScreenCoordinator:
        """Return the touch screen, for an action; one without a screen is refused."""
        if self.screen is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_screen",
                translation_placeholders={"name": self.entry.title},
            )
        return self.screen

    @property
    def screen_limits(self) -> ScreenLimits:
        """What the screen saver takes; only asked of a door station with a screen."""
        return self.require_screen().limits

    async def async_show_picture(self, picture: ScreenPicture) -> None:
        """Have the screen show one of its pictures at once (it is read back)."""
        assert self.screen is not None  # only the screen's entities and actions ask
        try:
            await self.door.screen.show([picture.id])
        except HikvisionError as err:
            raise self._screen_failed(err) from err
        await self.screen.async_refresh()

    async def async_add_picture(
        self, name: str, jpeg: bytes, *, show: bool
    ) -> ScreenPicture:
        """Add a picture to the screen and keep its copy; show it if asked."""
        screen = self.require_screen()
        limits = screen.limits
        if len(screen.data.pictures) >= limits.max_pictures:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="screen_full",
                translation_placeholders={"max": str(limits.max_pictures)},
            )
        try:
            added = await self.door.screen.add_picture(name, jpeg)
        except PictureRefused as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="picture_refused",
                translation_placeholders={"error": err.sub_status or str(err)},
            ) from err
        except HikvisionError as err:
            raise self._screen_failed(err) from err
        await self.screen_copies.async_save(added.id, jpeg)
        if show:
            await self.async_show_picture(added)
        else:
            await screen.async_refresh()
        return added

    async def async_remove_picture(self, picture: ScreenPicture) -> None:
        """Delete a picture of the screen, and its copy."""
        assert self.screen is not None
        try:
            await self.door.screen.remove_picture(picture.id)
        except HikvisionError as err:
            raise self._screen_failed(err) from err
        await self.screen.async_refresh()
        await self.screen_copies.async_keep(
            {kept.id for kept in self.screen.data.pictures}
        )

    async def async_set_screen_text(
        self, *, enabled: bool | None = None, content: str | None = None
    ) -> None:
        """Change the text over the pictures, or whether it shows (read back)."""
        assert self.screen is not None
        try:
            await self.door.screen.set_text(enabled=enabled, content=content)
        except HikvisionError as err:
            raise self._screen_failed(err) from err
        await self.screen.async_refresh()

    async def async_ringback_limits(self) -> RingbackLimits:
        """Return what the door takes as a ringback tone; refuse one taking none."""
        try:
            limits = await self.door.read_ringback_limits()
        except HikvisionError as err:
            raise self._ringback_failed(err) from err
        if limits is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_ringback",
                translation_placeholders={"name": self.entry.title},
            )
        return limits

    async def async_set_ringback(self, name: str, wav: bytes) -> None:
        """Make a WAV the ringback tone of the door station (it is read back)."""
        try:
            await self.door.set_ringback(name, wav)
        except HikvisionError as err:
            raise self._ringback_failed(err) from err

    async def async_remove_ringback(self) -> None:
        """Leave the door station without a ringback tone (it is read back)."""
        try:
            await self.door.remove_ringback()
        except HikvisionError as err:
            raise self._ringback_failed(err) from err

    @staticmethod
    def _ringback_failed(err: HikvisionError) -> HomeAssistantError:
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="ringback_failed",
            translation_placeholders={"error": str(err)},
        )

    @staticmethod
    def _screen_failed(err: HikvisionError) -> HomeAssistantError:
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="screen_failed",
            translation_placeholders={"error": str(err)},
        )

    async def async_close(self) -> None:
        """End the talk and the RTSP sessions, write the logs, drop the issues."""
        self.voicemail.async_stop()
        ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
        ir.async_delete_issue(self.hass, DOMAIN, self.elsewhere_issue_id)
        ir.async_delete_issue(self.hass, DOMAIN, self.clock_issue_id)
        ir.async_delete_issue(self.hass, DOMAIN, self.priority_issue_id)
        await self.visits.async_flush()
        await self.motion_log.async_flush()
        if self.live is not None:
            await self.live.close()
        await self.door.close()


def _iso(moment: datetime | None) -> str | None:
    return moment.isoformat() if moment is not None else None
