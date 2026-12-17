"""Settings of the door station that are a level: image, volumes, times, streams."""

from __future__ import annotations

from typing import Final

from aiohikvision import Setting, SettingKind
from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE, UnitOfDataRate, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import IndoorStationConfigEntry
from .setting import STREAM_SOURCE, SettingEntity, settings_of
from .station import IndoorStation

# The level of a stream that is a bitrate: aiohikvision's in kbit/s, as ISAPI writes it
BITRATE_KEY: Final = "max_bitrate"
# A level from 0 to 100 is a percentage (the image's brightness, contrast...); the
# others are steps (a DS-KD8003's volumes go from 0 to 10)
PERCENT_RANGE: Final = (0, 100)

# The station writes one setting at a time; each write is read back
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a number for each level the door station offers."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    async_add_entities(
        SettingNumber(station, setting)
        for setting in settings_of(station, SettingKind.NUMBER)
    )


class SettingNumber(SettingEntity, NumberEntity):
    """A level of the door station, within the range it says."""

    def __init__(self, station: IndoorStation, setting: Setting) -> None:
        """Create the number of one setting."""
        super().__init__(station, setting)
        # A level always has its range (aiohikvision offers no level without one), and
        # the step between the numbers it takes (1 unless it says another)
        capability = setting.capability
        self._attr_native_min_value = capability.minimum or 0
        self._attr_native_max_value = capability.maximum or 0
        self._attr_native_step = capability.step
        if setting.spec.seconds:
            # A time is typed: its range is wide (a door may stay open up to minutes)
            self._attr_device_class = NumberDeviceClass.DURATION
            self._attr_native_unit_of_measurement = UnitOfTime.SECONDS
            self._attr_mode = NumberMode.BOX
        elif setting.key == BITRATE_KEY:
            # Thousands of kbit/s: typed
            self._attr_device_class = NumberDeviceClass.DATA_RATE
            self._attr_native_unit_of_measurement = UnitOfDataRate.KILOBITS_PER_SECOND
            self._attr_mode = NumberMode.BOX
        elif setting.spec.source == STREAM_SOURCE:
            # Frames, up to hundreds: typed (its unit is in the texts)
            self._attr_mode = NumberMode.BOX
        else:
            self._attr_mode = NumberMode.SLIDER
            if (capability.minimum, capability.maximum) == PERCENT_RANGE:
                self._attr_native_unit_of_measurement = PERCENTAGE

    @property
    def native_value(self) -> float | None:
        """The level now; None when the door station says something else."""
        value = self.setting.read(self.current) if self.current is not None else None
        return float(value) if isinstance(value, int) else None

    async def async_set_native_value(self, value: float) -> None:
        """Change the level."""
        await self.async_change(round(value))
