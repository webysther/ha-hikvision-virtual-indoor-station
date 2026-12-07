"""Whether the door station's VoIP line is registered here; whether it sees motion."""

from __future__ import annotations

from aiohikvision import EventMonitor, EventSource
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import IndoorStationEntity
from .station import IndoorStation

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the registration sensor, and the motion sensor when it notifies motion."""
    station = entry.runtime_data
    sensors: list[BinarySensorEntity] = [RegisteredSensor(station)]
    if station.events is not None and station.motion is not None:
        sensors.append(MotionSensor(station, station.events, station.motion))
    async_add_entities(sensors)


class RegisteredSensor(IndoorStationEntity, BinarySensorEntity):
    """On while the door's VoIP line is registered; off, its button calls nobody."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_translation_key = "sip_registered"

    def __init__(self, station: IndoorStation) -> None:
        """Create the registration sensor of a station."""
        super().__init__(station, "sip_registered")

    @property
    def is_on(self) -> bool:
        """Whether the door is registered."""
        return self.station.registered


class MotionSensor(IndoorStationEntity, BinarySensorEntity):
    """On while its camera sees motion, as its alert stream or its webhook says.

    Unavailable while the stream is closed and the door station posts no events to the
    webhook: what they would have said is unknown.
    """

    _attr_device_class = BinarySensorDeviceClass.MOTION
    _attr_translation_key = "motion"

    def __init__(
        self, station: IndoorStation, events: EventMonitor, source: EventSource
    ) -> None:
        """Create the motion sensor of a station, on the event its camera notifies."""
        super().__init__(station, "motion")
        self._events = events
        self._source = source

    async def async_added_to_hass(self) -> None:
        """Follow the motion, and whether the stream is open."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._events.subscribe(self.async_write_ha_state, self._source)
        )

    @property
    def available(self) -> bool:
        """Whether its alert stream is open, or it posts its events to the webhook."""
        return super().available and (
            self._events.connected or self.station.webhook_slot is not None
        )

    @property
    def is_on(self) -> bool:
        """Whether the camera sees motion now."""
        return self._events.state(self._source).active
