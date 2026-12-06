"""The text the touch screen of a door station shows over its pictures."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import ScreenEntity
from .screen import TEXT_LENGTH
from .station import IndoorStation

# The station writes one setting at a time; each write is read back
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the text of the touch screen, for a door station with one."""
    station = entry.runtime_data
    if station.screen is not None:
        async_add_entities([ScreenTextEntity(station)])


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
