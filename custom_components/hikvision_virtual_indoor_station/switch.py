"""Settings of the door station that are on or off, and its doors held open.

Its voice prompt, its BLC, its keypad tone, and whether its touch screen shows its text.
A door with a lock can be held open (its lock stays open until it is brought back),
when the door station's remote control does it; disabled by default.
"""

from __future__ import annotations

from typing import Any

from aiohikvision import DoorMode, SettingKind
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .entity import IndoorStationEntity, ScreenEntity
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
    if station.info.holds_doors_open:
        # Numbered among all the doors, as the doors' buttons are
        doors = station.info.doors
        async_add_entities(
            HoldOpenSwitch(station, door, numbered=len(doors) > 1)
            for door in station.info.locks
        )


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


class HoldOpenSwitch(IndoorStationEntity, SwitchEntity):
    """Hold a door open: its lock stays open until the switch is turned off."""

    # A door left open by mistake stays unlocked: turned on only when wanted
    _attr_entity_registry_enabled_default = False

    def __init__(self, station: IndoorStation, door: int, *, numbered: bool) -> None:
        """Create the switch of one door; with several doors, each is numbered."""
        super().__init__(station, f"hold_open_{door}")
        self.door = door
        if numbered:
            self._attr_translation_key = "hold_open_numbered"
            self._attr_translation_placeholders = {"door": str(door)}
        else:
            self._attr_translation_key = "hold_open"

    @property
    def available(self) -> bool:
        """Available while the door station answers and says how the door is."""
        settings = self.station.settings
        return (
            super().available
            and settings is not None
            and settings.last_update_success
            and self.door in settings.data.door_modes
        )

    @property
    def is_on(self) -> bool:
        """Whether the door is held open."""
        assert self.station.settings is not None  # created before the platforms
        mode = self.station.settings.data.door_modes.get(self.door)
        return mode is DoorMode.ALWAYS_OPEN

    async def async_added_to_hass(self) -> None:
        """Follow the doors' modes too (read with the settings)."""
        await super().async_added_to_hass()
        assert self.station.settings is not None
        self.async_on_remove(
            self.station.settings.async_add_listener(self.async_write_ha_state)
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Hold the door open."""
        await self.station.async_hold_door_open(self.door, held=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Bring the door back to normal: it follows its lock again."""
        await self.station.async_hold_door_open(self.door, held=False)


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
