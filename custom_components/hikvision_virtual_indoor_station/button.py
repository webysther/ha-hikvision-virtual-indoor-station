"""Buttons of the door station: open each door; answer, hang up or refuse its call.

And restart it (configuration, disabled by default, as Hikvision Bridge has it).

A door has its button while its output drives a lock: a door station's web page can
make an output ring a mechanical doorbell instead (COM2 of a DS-KD8003), and then the
door does not open. The station reloads the entry when a door gains or loses its lock.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import (
    ButtonDeviceClass,
    ButtonEntity,
    ButtonEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .const import DOMAIN, OPEN_DOOR
from .entity import IndoorStationEntity
from .station import IndoorStation

# The station orders its commands itself (one call, one door relay at a time)
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class CallButtonDescription(ButtonEntityDescription):
    """A button that acts on the current call."""

    press: Callable[[IndoorStation], Awaitable[object]]


CALL_BUTTONS = (
    CallButtonDescription(
        key="answer", translation_key="answer", press=lambda s: s.async_answer()
    ),
    CallButtonDescription(
        key="hang_up", translation_key="hang_up", press=lambda s: s.async_hangup()
    ),
    CallButtonDescription(
        key="reject", translation_key="reject", press=lambda s: s.async_reject()
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a button per door that opens, the call buttons, and the restart."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    doors = station.info.doors or (1,)
    # Without doors listed, door 1 is taken to open
    locks = station.info.locks if station.info.doors else doors
    # The button of a door that lost its lock goes: it would never open
    registry = er.async_get(hass)
    for door in set(doors) - set(locks):
        unique_id = f"{station.unique_id}_{OPEN_DOOR}_{door}"
        if entity_id := registry.async_get_entity_id("button", DOMAIN, unique_id):
            registry.async_remove(entity_id)
    # Numbered among all the doors, so that a door keeps its name and entity ID
    entities: list[ButtonEntity] = [
        OpenDoorButton(station, door, numbered=len(doors) > 1)
        for door in doors
        if door in locks
    ]
    entities.extend(CallButton(station, description) for description in CALL_BUTTONS)
    entities.append(RestartButton(station))
    async_add_entities(entities)


class OpenDoorButton(IndoorStationEntity, ButtonEntity):
    """Open a door through its lock relay."""

    def __init__(self, station: IndoorStation, door: int, *, numbered: bool) -> None:
        """Create the button of one door; with several doors, each is numbered."""
        super().__init__(station, f"{OPEN_DOOR}_{door}")
        self.door = door
        if (name := station.door_station_names().get(door)) is not None:
            # The name the door station gives it ("Open Gate"), read as it is set up
            self._attr_translation_key = "open_door_named"
            self._attr_translation_placeholders = {"name": name}
        elif numbered:
            self._attr_translation_key = "open_door_numbered"
            self._attr_translation_placeholders = {"door": str(door)}
        else:
            self._attr_translation_key = "open_door"

    async def async_press(self) -> None:
        """Open the door."""
        await self.station.async_open_door(self.door)


class CallButton(IndoorStationEntity, ButtonEntity):
    """Answer, hang up or refuse the current call."""

    entity_description: CallButtonDescription

    def __init__(
        self, station: IndoorStation, description: CallButtonDescription
    ) -> None:
        """Create a call button of a station."""
        super().__init__(station, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Act on the call."""
        await self.entity_description.press(self.station)


class RestartButton(IndoorStationEntity, ButtonEntity):
    """Restart the door station; named by its device class, in the user's language."""

    _attr_device_class = ButtonDeviceClass.RESTART
    _attr_entity_category = EntityCategory.CONFIG
    # A restart drops a call and the door station for a minute or two: asked for
    _attr_entity_registry_enabled_default = False

    def __init__(self, station: IndoorStation) -> None:
        """Create the restart button of a station."""
        super().__init__(station, "restart")

    async def async_press(self) -> None:
        """Restart the door station."""
        await self.station.async_restart()
