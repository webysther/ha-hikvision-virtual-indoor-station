"""The base of the entities of a door station, of its touch screen and of its phones.

And of what the home page of the door station's web page shows (OverviewEntity).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from aiohikvision import Overview
from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import HealthCoordinator
from .station import IndoorStation

if TYPE_CHECKING:
    from .screen import ScreenCoordinator


class IndoorStationEntity(CoordinatorEntity[HealthCoordinator]):
    """An entity of the door station's device.

    It is available while the door station answers (HealthCoordinator), and written
    again when its station changes (a call, the registration).
    """

    _attr_has_entity_name = True

    def __init__(self, station: IndoorStation, key: str) -> None:
        """Name the entity by its key, on the door station's device."""
        assert station.health is not None  # created before the platforms
        super().__init__(station.health)
        self.station = station
        self._attr_unique_id = f"{station.unique_id}_{key}"
        self._attr_device_info = station.device_info

    async def async_added_to_hass(self) -> None:
        """Follow the station."""
        await super().async_added_to_hass()
        self.async_on_remove(self.station.async_add_listener(self.async_write_ha_state))


class OverviewEntity(IndoorStationEntity):
    """What the home page of the door station's web page shows: one of its values.

    Its capacity, network status and linked devices, read with its settings every 5
    minutes (SettingsCoordinator); unavailable while they or the home page cannot be
    read. Only created for a value the door station gave at setup.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, station: IndoorStation, key: str) -> None:
        """Name the entity by its key, on the door station's device."""
        super().__init__(station, key)
        self._attr_translation_key = key

    @property
    def overview(self) -> Overview:
        """What the home page shows, as last read (nothing when it could not be)."""
        assert self.station.settings is not None  # created before the platforms
        return self.station.settings.data.overview or Overview()

    @property
    def available(self) -> bool:
        """Available while the door station answers and its home page is read."""
        settings = self.station.settings
        return (
            super().available
            and settings is not None
            and settings.last_update_success
            and settings.data.overview is not None
        )

    async def async_added_to_hass(self) -> None:
        """Follow the settings too, which the home page is read with."""
        await super().async_added_to_hass()
        assert self.station.settings is not None
        self.async_on_remove(
            self.station.settings.async_add_listener(self.async_write_ha_state)
        )


class ScreenEntity(IndoorStationEntity):
    """An entity of the door station's touch screen, on the screen's device.

    It follows the pictures and the text the screen keeps (ScreenCoordinator), and is
    unavailable while they cannot be read. Only created for a door station with a
    screen.
    """

    def __init__(self, station: IndoorStation, key: str) -> None:
        """Name the entity by its key, on the touch screen's device."""
        super().__init__(station, key)
        self._attr_translation_key = key
        self._attr_device_info = station.screen_device_info

    @property
    def screen(self) -> ScreenCoordinator:
        """What the screen keeps and shows, as last read."""
        assert self.station.screen is not None  # these entities exist only with it
        return self.station.screen

    @property
    def available(self) -> bool:
        """Available while the door station answers and the screen was read."""
        return super().available and self.screen.last_update_success

    async def async_added_to_hass(self) -> None:
        """Follow the screen too."""
        await super().async_added_to_hass()
        self.async_on_remove(self.screen.async_add_listener(self._screen_changed))

    @callback
    def _screen_changed(self) -> None:
        """Write the state again; an entity with more to do overrides this."""
        self.async_write_ha_state()


class PhoneEntity(Entity):
    """An entity of a phone of the door station, on the phone's device.

    What it shows is in the phone's subentry, kept by Home Assistant: it is always
    available, and written again when the subentry changes.
    """

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, station: IndoorStation, subentry_id: str, key: str) -> None:
        """Name the entity by its key, on the device of one phone."""
        self.station = station
        self.subentry_id = subentry_id
        self._attr_unique_id = f"{station.unique_id}_{subentry_id}_{key}"
        self._attr_device_info = station.phone_device_info(
            subentry_id, station.entry.subentries[subentry_id].title
        )

    @property
    def subentry(self) -> ConfigSubentry:
        """The phone's subentry, as it is now."""
        return self.station.entry.subentries[self.subentry_id]

    async def async_added_to_hass(self) -> None:
        """Follow the phone's subentry."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.station.entry.add_update_listener(self._entry_changed)
        )

    async def _entry_changed(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Write the state again, while the phone is still there."""
        if self.subentry_id in entry.subentries:
            self.async_write_ha_state()
