"""Settings of the door station that are on or off.

Its voice prompt, its BLC, its keypad tone, and whether its touch screen shows its text.
"""

from __future__ import annotations

from typing import Any

from aiohikvision import SettingKind
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import ScreenEntity
from .setting import SettingEntity, settings_of
from .station import IndoorStation

# The station writes one setting at a time; each write is read back
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a switch for each on/off setting the door station offers."""
    station = entry.runtime_data
    async_add_entities(
        SettingSwitch(station, setting)
        for setting in settings_of(station, SettingKind.SWITCH)
    )
    if station.screen is not None:
        async_add_entities([ScreenTextSwitch(station)])


class SettingSwitch(SettingEntity, SwitchEntity):
    """An on/off setting of the door station."""

    @property
    def is_on(self) -> bool | None:
        """Whether it is on."""
        value = self.setting.read(self.current) if self.current is not None else None
        return value if isinstance(value, bool) else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn it on."""
        await self.async_change(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn it off."""
        await self.async_change(False)


class ScreenTextSwitch(ScreenEntity, SwitchEntity):
    """Whether the touch screen shows its text over the pictures (screen_text)."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, station: IndoorStation) -> None:
        """Create the switch of the screen's text."""
        super().__init__(station, "screen_text_shown")

    @property
    def is_on(self) -> bool | None:
        """Whether the text shows; None when the door station does not say."""
        text = self.screen.data.text
        return text.enabled if text is not None else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Show the text."""
        await self.station.async_set_screen_text(enabled=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Hide the text."""
        await self.station.async_set_screen_text(enabled=False)
