"""Choices of the door station: its settings, and the picture its screen shows.

The settings are day/night, WDR, the voice prompt, the screen's home page and theme...
"""

from __future__ import annotations

from aiohikvision import Setting, SettingKind
from aiohikvision.services.settings.image import option_key
from homeassistant.components.select import SelectEntity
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
    """Add a select for each choice the door station offers."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    async_add_entities(
        SettingSelect(station, setting)
        for setting in settings_of(station, SettingKind.SELECT)
    )
    if station.screen is not None:
        async_add_entities([ScreenPictureSelect(station)])


class SettingSelect(SettingEntity, SelectEntity):
    """A choice of the door station, among those it offers.

    Its options are the door station's, in lower case (they are the keys of their
    translations: ``doorIsOpen`` is ``doorisopen``).
    """

    def __init__(self, station: IndoorStation, setting: Setting) -> None:
        """Create the select of one setting."""
        super().__init__(station, setting)
        # Each option and the value the door station takes for it
        self._values = {
            option_key(value): value for value in setting.capability.options
        }
        self._attr_options = list(self._values)

    @property
    def current_option(self) -> str | None:
        """The choice now; None when the door station names one it does not offer."""
        value = self.setting.read(self.current) if self.current is not None else None
        option = option_key(value) if isinstance(value, str) else None
        return option if option in self._values else None

    async def async_select_option(self, option: str) -> None:
        """Change the choice."""
        await self.async_change(self._values[option])


class ScreenPictureSelect(ScreenEntity, SelectEntity):
    """The picture the touch screen shows, among those it keeps (by their names).

    The door station shows one picture at a time; its names are the door station's, so
    two pictures with one name are one option (the first is shown).
    """

    def __init__(self, station: IndoorStation) -> None:
        """Create the select of the picture shown."""
        super().__init__(station, "screen_picture")

    @property
    def options(self) -> list[str]:
        """The names of the pictures the screen keeps."""
        return list(
            dict.fromkeys(picture.name for picture in self.screen.data.pictures)
        )

    @property
    def current_option(self) -> str | None:
        """The picture shown; None when it shows none, or one it no longer keeps."""
        shown = self.screen.data.shown
        return shown.name if shown is not None else None

    async def async_select_option(self, option: str) -> None:
        """Show this picture."""
        picture = self.screen.data.named(option)
        assert picture is not None  # Home Assistant offers only the options
        await self.station.async_show_picture(picture)
