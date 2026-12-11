"""Whether the door station's VoIP line is registered here; whether it sees motion.

Whether its alert stream is open, which the motion comes from. And its network
status, as the home page of its web page shows it: its wired network and Hik-Connect.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Final

from aiohikvision import EventMonitor, EventSource, Overview
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import IndoorStationEntity, OverviewEntity
from .station import IndoorStation

PARALLEL_UPDATES = 0

# The network status of the home page of the door station's web page, by key.
NETWORK: Final[dict[str, Callable[[Overview], bool | None]]] = {
    "wired_network": lambda o: o.wired_network,
    "hik_connect": lambda o: o.hik_connect,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the registration sensor, and the motion sensor when it notifies motion.

    With the motion, the sensor of the alert stream it comes from.

    And a sensor of each network status its home page gives.
    """
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    sensors: list[BinarySensorEntity] = [RegisteredSensor(station)]
    if station.events is not None and station.motion is not None:
        sensors.append(MotionSensor(station, station.events, station.motion))
        sensors.append(EventConnectionSensor(station, station.events, station.motion))
    assert station.settings is not None  # created before the platforms
    # A home page it could not read at setup gives none
    overview = station.settings.data.overview or Overview()
    sensors.extend(
        NetworkSensor(station, key, value)
        for key, value in NETWORK.items()
        if value(overview) is not None
    )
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
    """On while its camera sees motion, as its alert stream says.

    Unavailable while the stream is closed: what it would have said is unknown.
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
        """Whether its alert stream is open."""
        return super().available and self._events.connected

    @property
    def is_on(self) -> bool:
        """Whether the camera sees motion now."""
        return self._events.state(self._source).active


class EventConnectionSensor(IndoorStationEntity, BinarySensorEntity):
    """On while the door station's alert stream is open: off, its motion is unknown.

    The stream is opened again by itself when it drops (aiohikvision's EventMonitor).
    """

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_translation_key = "event_connection"

    def __init__(
        self, station: IndoorStation, events: EventMonitor, source: EventSource
    ) -> None:
        """Create the sensor of the stream that brings the motion of a station."""
        super().__init__(station, "event_connection")
        self._events = events
        self._source = source

    async def async_added_to_hass(self) -> None:
        """Follow the stream: its subscribers hear when it connects or drops."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._events.subscribe(self.async_write_ha_state, self._source)
        )

    @property
    def is_on(self) -> bool:
        """Whether the alert stream is open."""
        return self._events.connected


class NetworkSensor(OverviewEntity, BinarySensorEntity):
    """Whether the door station is connected: its wired network, or Hik-Connect.

    As the home page of its web page says it; Hik-Connect is off while not enabled.
    """

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(
        self,
        station: IndoorStation,
        key: str,
        value: Callable[[Overview], bool | None],
    ) -> None:
        """Create the sensor of one network status."""
        super().__init__(station, key)
        self._value = value

    @property
    def is_on(self) -> bool | None:
        """Whether it is connected, as last read."""
        return self._value(self.overview)
