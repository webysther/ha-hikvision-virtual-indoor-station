"""The doorbell, and the access log.

The doorbell: an event at each step of a call (rang, answered, refused, ended...), and
the message a visitor left on voicemail, with its recording (a media source id). The
access: what the door station's access log tells, read every few seconds (how a door
opened, an alarm), with the door it names.
"""

from __future__ import annotations

from aiohikvision import AccessEvent, Call, CallState, EndReason
from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .const import (
    ACCESS_EVENT_TYPES,
    EVENT_ANSWERED,
    EVENT_ENDED,
    EVENT_MISSED,
    EVENT_REJECTED,
    EVENT_RING,
    EVENT_TYPES,
    EVENT_VOICEMAIL,
)
from .coordinator import AccessCoordinator
from .entity import IndoorStationEntity
from .station import IndoorStation
from .visits import Outcome

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the doorbell of the door station, and its access when it keeps a log."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    entities: list[EventEntity] = [DoorbellEvent(station)]
    if station.access is not None:
        entities.append(AccessLogEvent(station, station.access))
    async_add_entities(entities)


def event_type(call: Call) -> str:
    """Return what a change of a call tells."""
    if call.state is CallState.RINGING:
        return EVENT_RING
    if call.state is CallState.ANSWERED:
        return EVENT_ANSWERED
    if call.answered_at is not None:
        return EVENT_ENDED
    return EVENT_REJECTED if call.end_reason is EndReason.REJECTED else EVENT_MISSED


class DoorbellEvent(IndoorStationEntity, EventEntity):
    """The doorbell of the door station."""

    _attr_device_class = EventDeviceClass.DOORBELL
    _attr_event_types = EVENT_TYPES
    _attr_translation_key = "doorbell"

    def __init__(self, station: IndoorStation) -> None:
        """Create the doorbell of a station."""
        super().__init__(station, "doorbell")
        # The last event of a call: the door station tells a call again without a change
        # (a DS-KD8003 sends the MESSAGE of its lock right after ringing)
        self._last_event: tuple[str, str] | None = None

    async def async_added_to_hass(self) -> None:
        """Hear the calls and the messages; the state is written at each event."""
        self.async_on_remove(self.station.async_add_call_listener(self._call_changed))
        self.async_on_remove(
            self.station.voicemail.async_add_listener(self._message_left)
        )

    def _event_type(self, call: Call) -> str | None:
        """Return what a change of a call tells; None for a call voicemail holds.

        Voicemail answering is no one answering; its call tells "voicemail" once the
        message is kept, or "missed" when the visitor left none.
        """
        voicemail = self.station.voicemail
        if not voicemail.holds(call):
            return event_type(call)
        return EVENT_MISSED if voicemail.outcome(call) is Outcome.MISSED else None

    @callback
    def _call_changed(self, call: Call) -> None:
        kind = self._event_type(call)
        if kind is not None:
            self._tell(call, kind)

    @callback
    def _message_left(self, call: Call, recording: str | None) -> None:
        """Tell the message a visitor left; missed, when it could not be kept."""
        if recording is None:
            self._tell(call, EVENT_MISSED)
        else:
            self._tell(call, EVENT_VOICEMAIL, recording=recording)

    @callback
    def _tell(self, call: Call, kind: str, **more: str) -> None:
        event = (call.id, kind)
        if event == self._last_event:
            return
        self._last_event = event
        self._trigger_event(
            kind,
            {
                "call_id": call.id,
                "caller": call.caller,
                "callee": call.callee,
                "end_reason": call.end_reason.value if call.end_reason else None,
                **more,
            },
        )
        self.async_write_ha_state()


class AccessLogEvent(IndoorStationEntity, EventEntity):
    """What the door station's access log tells: how a door opened, or an alarm."""

    _attr_event_types = ACCESS_EVENT_TYPES
    _attr_translation_key = "access"

    def __init__(self, station: IndoorStation, access: AccessCoordinator) -> None:
        """Create the access event of a station, on the reads of its access log."""
        super().__init__(station, "access")
        self.access = access

    @property
    def available(self) -> bool:
        """Available while the door station answers and its log is read."""
        return super().available and self.access.last_update_success

    async def async_added_to_hass(self) -> None:
        """Hear each read of the access log."""
        await super().async_added_to_hass()
        self.async_on_remove(self.access.async_add_listener(self._read))

    @callback
    def _read(self) -> None:
        """Tell each new entry, in the order it happened."""
        for event in self.access.data:
            self._tell(event)
        self.async_write_ha_state()

    @callback
    def _tell(self, event: AccessEvent) -> None:
        if event.kind.value not in ACCESS_EVENT_TYPES:
            return
        self._trigger_event(event.kind.value, {"door": event.door})
        self.async_write_ha_state()
