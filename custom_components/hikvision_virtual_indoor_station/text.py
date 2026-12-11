"""Texts of the door station: each door's name, and what its touch screen shows."""

from __future__ import annotations

from typing import Final

from aiohikvision import Setting, SettingKind
from homeassistant.components.text import TextEntity
from homeassistant.const import MAX_LENGTH_STATE_STATE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import ScreenEntity
from .screen import TEXT_LENGTH
from .setting import SettingEntity, settings_of
from .station import IndoorStation

# The station writes one setting at a time; each write is read back
PARALLEL_UPDATES = 1

# A name the door station keeps: something besides spaces, which it does not keep
NAME_PATTERN: Final = r"\s*\S"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the name of each door, and the text of a touch screen if it has one."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    entities: list[TextEntity] = [
        SettingText(station, setting)
        for setting in settings_of(station, SettingKind.TEXT)
    ]
    if station.screen is not None:
        entities.append(ScreenTextEntity(station))
    async_add_entities(entities)


class SettingText(SettingEntity, TextEntity):
    """A text of the door station, of the length it says: a door's name.

    The door's buttons take a new name once the entry reloads (station.py).
    """

    _attr_pattern = NAME_PATTERN

    def __init__(self, station: IndoorStation, setting: Setting) -> None:
        """Create the text of one setting."""
        super().__init__(station, setting)
        capability = setting.capability
        self._attr_native_min = capability.minimum or 0
        self._attr_native_max = capability.maximum or MAX_LENGTH_STATE_STATE

    @property
    def native_value(self) -> str | None:
        """The text now; None when the door station leaves it empty."""
        text = self.current.value.strip() if self.current is not None else ""
        return text or None

    async def async_set_value(self, value: str) -> None:
        """Change the text."""
        await self.async_change(value)


class ScreenTextEntity(ScreenEntity, TextEntity):
    """The text over the pictures; whether it shows is a switch (screen_text_shown)."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_max = TEXT_LENGTH

    def __init__(self, station: IndoorStation) -> None:
        """Create the text of the screen."""
        super().__init__(station, "screen_text")

    @property
    def native_value(self) -> str | None:
        """The text now; None when the door station does not say."""
        text = self.screen.data.text
        return text.content if text is not None else None

    async def async_set_value(self, value: str) -> None:
        """Change the text."""
        await self.station.async_set_screen_text(content=value)
