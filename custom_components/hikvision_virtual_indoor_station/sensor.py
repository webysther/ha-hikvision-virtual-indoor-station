"""The call of the door station, its visits and motion, outputs, inputs, load, clock.

And what the home page of its web page shows (its capacity and linked devices), and its
model, serial number and firmware.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Final, Protocol

from aiohikvision import DoorStationInfo, Input, InputUse, Output, OutputUse, Overview
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from . import IndoorStationConfigEntry
from .backfill import async_fill_in, by_hour
from .const import CALL_STATES
from .entity import IndoorStationEntity, OverviewEntity
from .station import IndoorStation
from .visits import Outcome

PARALLEL_UPDATES = 0

# The states of an output sensor: what an output can drive.
OUTPUT_USES: Final = [use.value for use in OutputUse]
# The states of an input sensor: what an input can read.
INPUT_USES: Final = [use.value for use in InputUse]

# What the home page of the door station's web page shows, by key: how many persons,
# cards, fingerprints and access log entries it holds, which change, and how many it
# can hold (its model's); the door stations and indoor stations linked to it.
COUNTS: Final[dict[str, Callable[[Overview], int | None]]] = {
    "persons": lambda o: o.persons.used if o.persons else None,
    "cards": lambda o: o.cards.used if o.cards else None,
    "fingerprints": lambda o: o.fingerprints.used if o.fingerprints else None,
    "access_log_entries": lambda o: o.events.used if o.events else None,
    "linked_door_stations_online": (
        lambda o: o.door_stations.online if o.door_stations else None
    ),
    "linked_door_stations_offline": (
        lambda o: o.door_stations.offline if o.door_stations else None
    ),
    "linked_indoor_stations_online": (
        lambda o: o.indoor_stations.online if o.indoor_stations else None
    ),
    "linked_indoor_stations_offline": (
        lambda o: o.indoor_stations.offline if o.indoor_stations else None
    ),
}
CAPACITIES: Final[dict[str, Callable[[Overview], int | None]]] = {
    "persons_capacity": lambda o: o.persons.total if o.persons else None,
    "cards_capacity": lambda o: o.cards.total if o.cards else None,
    "fingerprints_capacity": lambda o: o.fingerprints.total if o.fingerprints else None,
    "access_log_capacity": lambda o: o.events.total if o.events else None,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the call sensor, the counters, and the sensors of its parts and state.

    An output or input has a sensor when its use can change; the load and the clock,
    where the door station says them; the motion counter, where it notifies motion;
    each value of its home page it gives; and its model, serial number and firmware.
    """
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    assert station.health is not None  # created before the platforms
    load = station.health.data.load
    entities: list[SensorEntity] = [
        CallSensor(station),
        VisitsSensor(station, "visits", None),
        *(
            VisitsSensor(station, f"{outcome.value}_visits", outcome)
            for outcome in Outcome
        ),
        SinceSensor(station, "visits_this_hour", station.visits, start_of_hour),
        SinceSensor(
            station, "visits_today", station.visits, dt_util.start_of_local_day
        ),
        *(
            OutputSensor(station, output.number)
            for output in changeable_outputs(station.info)
        ),
        *(
            InputSensor(station, item.number)
            for item in changeable_inputs(station.info)
        ),
    ]
    if station.motion is not None:
        entities.extend(
            (
                MotionEventsSensor(station),
                SinceSensor(
                    station, "motion_this_hour", station.motion_log, start_of_hour
                ),
                SinceSensor(
                    station,
                    "motion_today",
                    station.motion_log,
                    dt_util.start_of_local_day,
                ),
            )
        )
    if load.cpu_percent is not None:
        entities.append(CpuSensor(station))
    if load.video_sessions is not None:
        entities.append(VideoSessionsSensor(station))
    assert station.settings is not None  # created before the platforms
    if station.settings.data.clock_ahead is not None:
        entities.append(ClockOffsetSensor(station))
    # A home page it could not read at setup gives none
    overview = station.settings.data.overview or Overview()
    entities.extend(
        OverviewSensor(station, key, value, counts=True)
        for key, value in COUNTS.items()
        if value(overview) is not None
    )
    entities.extend(
        OverviewSensor(station, key, value, counts=False)
        for key, value in CAPACITIES.items()
        if value(overview) is not None
    )
    identity = station.info.identity
    entities.extend(
        InfoSensor(station, key, value)
        for key, value in (
            ("model", identity.model),
            ("serial_number", identity.serial),
            ("firmware", identity.firmware.raw),
        )
        if value
    )
    async_add_entities(entities)


def changeable_outputs(info: DoorStationInfo) -> list[Output]:
    """Return the outputs whose use can change: those that offer several uses.

    When the door station does not say, those of its doors but the first: on a
    DS-KD8003 the first output always drives the lock of door 1.
    """
    return [
        output
        for output in info.outputs
        if len(output.options) > 1
        or (not output.options and output.number in info.doors and output.number > 1)
    ]


def changeable_inputs(info: DoorStationInfo) -> list[Input]:
    """Return the inputs whose use can change, or all when the door station is silent.

    An input set to read nothing on one door station reads a door contact or an exit
    button on another.
    """
    return [item for item in info.inputs if len(item.options) != 1]


class CallSensor(IndoorStationEntity, SensorEntity):
    """Whether the door station is calling, and whether someone answered."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = CALL_STATES
    _attr_translation_key = "call"

    def __init__(self, station: IndoorStation) -> None:
        """Create the call sensor of a station."""
        super().__init__(station, "call")

    @property
    def native_value(self) -> str:
        """The state of the call."""
        return self.station.call_state


class OutputSensor(IndoorStationEntity, SensorEntity):
    """What an output drives: the lock of its door, a doorbell, or nothing.

    A door whose output drives no lock cannot be opened; its button is unavailable.
    """

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_options = OUTPUT_USES
    _attr_translation_key = "output"

    def __init__(self, station: IndoorStation, number: int) -> None:
        """Create the sensor of one output."""
        super().__init__(station, f"output_{number}")
        self.number = number
        self._attr_translation_placeholders = {"output": str(number)}

    @property
    def native_value(self) -> str | None:
        """What the output drives, as last read."""
        output = self.station.info.output_of(self.number)
        return output.use.value if output is not None else None


class InputSensor(IndoorStationEntity, SensorEntity):
    """What an input reads: a door contact, an exit button, or nothing."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_options = INPUT_USES
    _attr_translation_key = "input"

    def __init__(self, station: IndoorStation, number: int) -> None:
        """Create the sensor of one input."""
        super().__init__(station, f"input_{number}")
        self.number = number
        self._attr_translation_placeholders = {"input": str(number)}

    @property
    def native_value(self) -> str | None:
        """What the input reads, as last read."""
        found = next(
            (item for item in self.station.info.inputs if item.number == self.number),
            None,
        )
        return found.use.value if found is not None else None


class CpuSensor(IndoorStationEntity, SensorEntity):
    """How busy the processor of the door station is.

    Disabled until a person enables it: each read of the CPU writes an entry to the door
    station's access log, which keeps only its latest entries.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "cpu_usage"

    def __init__(self, station: IndoorStation) -> None:
        """Create the CPU sensor of a station."""
        super().__init__(station, "cpu_usage")

    async def async_added_to_hass(self) -> None:
        """Have the door station's CPU read while this sensor is enabled."""
        await super().async_added_to_hass()
        self.coordinator.read_cpu = True

    async def async_will_remove_from_hass(self) -> None:
        """Stop reading the CPU: nothing shows it any more."""
        self.coordinator.read_cpu = False
        await super().async_will_remove_from_hass()

    @property
    def native_value(self) -> int | None:
        """The CPU usage, as last read."""
        return self.coordinator.data.load.cpu_percent


class VideoSessionsSensor(IndoorStationEntity, SensorEntity):
    """How many clients stream the door station's video (each one costs it CPU)."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "video_sessions"

    def __init__(self, station: IndoorStation) -> None:
        """Create the video sessions sensor of a station."""
        super().__init__(station, "video_sessions")

    @property
    def native_value(self) -> int | None:
        """The number of video sessions, as last read."""
        return self.coordinator.data.load.video_sessions


class VisitsSensor(IndoorStationEntity, SensorEntity):
    """How many visits ever came, or ended in an outcome: a counter for the statistics.

    Home Assistant's long-term statistics keep its change by hour, so a statistics
    graph shows the visits of each day, week or month; the counters of the outcomes
    (answered, voicemail, missed, rejected) add up to all of them, stacked by outcome.
    """

    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(
        self, station: IndoorStation, key: str, outcome: Outcome | None
    ) -> None:
        """Create the counter of the visits, or of those that ended in an outcome."""
        super().__init__(station, key)
        self._attr_translation_key = key
        self._outcome = outcome

    async def async_added_to_hass(self) -> None:
        """Count again with each visit; fill in the statistics of before."""
        await super().async_added_to_hass()
        self.async_on_remove(self.station.visits.async_add_listener(self._counted))
        self.async_on_remove(
            async_fill_in(self.hass, self.station.entry, self.entity_id, self._by_hour)
        )

    def _by_hour(self) -> tuple[Mapping[datetime, int], int]:
        """Return the visits the log kept by hour, and how many ever came."""
        visits = self.station.visits
        kept = (
            (visit.rang_at, 1)
            for visit in visits.recent()
            if self._outcome is None or visit.outcome is self._outcome
        )
        return by_hour(kept), visits.total(self._outcome)

    @callback
    def _counted(self) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self) -> int:
        """The number of visits so far."""
        return self.station.visits.total(self._outcome)


class MotionEventsSensor(IndoorStationEntity, SensorEntity):
    """How many times its camera ever saw motion start: a counter for the statistics.

    Home Assistant's long-term statistics keep its change by hour, so a statistics
    graph shows the motion of each day, week or month.
    """

    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_translation_key = "motion_events"

    def __init__(self, station: IndoorStation) -> None:
        """Create the counter of the motion."""
        super().__init__(station, "motion_events")

    async def async_added_to_hass(self) -> None:
        """Count again with each detection; fill in the statistics of before."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.station.motion_log.async_add_listener(self.async_write_ha_state)
        )
        self.async_on_remove(
            async_fill_in(self.hass, self.station.entry, self.entity_id, self._by_hour)
        )

    def _by_hour(self) -> tuple[Mapping[datetime, int], int]:
        """Return the detections the log kept by hour, and how many ever came."""
        log = self.station.motion_log
        return by_hour(log.recent().items()), log.total

    @property
    def native_value(self) -> int:
        """The number of detections so far."""
        return self.station.motion_log.total


def start_of_hour() -> datetime:
    """Return when the current hour of Home Assistant's time zone started."""
    return dt_util.now().replace(minute=0, second=0, microsecond=0)


class CountedLog(Protocol):
    """A log the counters of this hour and of today read: the visits, or the motion."""

    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Hear each entry; return how to stop."""

    def since(self, start: datetime) -> int:
        """Return how many entries came from a time on."""


class SinceSensor(IndoorStationEntity, SensorEntity):
    """How many visits rang, or motions started, this hour or today.

    The value of the hour, or of the day, the charts draw: for a tile or an
    automation. Back to 0 as each hour starts, in Home Assistant's time zone (a day
    starts with an hour). A visit counts once its call is over, at the hour it rang.
    """

    def __init__(
        self,
        station: IndoorStation,
        key: str,
        log: CountedLog,
        since: Callable[[], datetime],
    ) -> None:
        """Count a log's entries from when ``since`` says the hour, or day, began."""
        super().__init__(station, key)
        self._attr_translation_key = key
        self._log = log
        self._since = since

    async def async_added_to_hass(self) -> None:
        """Count again with each entry, and as each hour starts."""
        await super().async_added_to_hass()
        self.async_on_remove(self._log.async_add_listener(self.async_write_ha_state))
        self.async_on_remove(
            async_track_time_change(self.hass, self._hour_started, minute=0, second=0)
        )

    @callback
    def _hour_started(self, _now: datetime) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self) -> int:
        """The entries since the hour, or the day, started."""
        return self._log.since(self._since())


class ClockOffsetSensor(IndoorStationEntity, SensorEntity):
    """How far the door station's clock is ahead of Home Assistant's (negative: behind).

    It stamps its access log, its snapshots and the date over its video with it. Read
    with the settings; a repair issue says when it is minutes off (CLOCK_TOLERANCE).
    """

    _attr_device_class = SensorDeviceClass.DURATION
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # Of use when its clock is wrong; the repair issue says so meanwhile
    _attr_entity_registry_enabled_default = False
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "clock_offset"

    def __init__(self, station: IndoorStation) -> None:
        """Create the clock sensor of a station."""
        super().__init__(station, "clock_offset")

    @property
    def available(self) -> bool:
        """Available while the door station answers and tells its time."""
        settings = self.station.settings
        return (
            super().available
            and settings is not None
            and settings.last_update_success
            and settings.data.clock_ahead is not None
        )

    @property
    def native_value(self) -> int | None:
        """The seconds its clock is ahead, as last read."""
        assert self.station.settings is not None
        return self.station.settings.data.clock_ahead

    async def async_added_to_hass(self) -> None:
        """Follow the clock too (read with the settings)."""
        await super().async_added_to_hass()
        assert self.station.settings is not None
        self.async_on_remove(
            self.station.settings.async_add_listener(self.async_write_ha_state)
        )


class OverviewSensor(OverviewEntity, SensorEntity):
    """A count the home page of the door station's web page shows, or a capacity.

    A count changes (persons, cards, fingerprints, access log entries, linked devices);
    a capacity is how many its model holds, the same every read.
    """

    def __init__(
        self,
        station: IndoorStation,
        key: str,
        value: Callable[[Overview], int | None],
        *,
        counts: bool,
    ) -> None:
        """Create the sensor of one value of the home page."""
        super().__init__(station, key)
        self._value = value
        if counts:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int | None:
        """The value, as last read."""
        return self._value(self.overview)


class InfoSensor(IndoorStationEntity, SensorEntity):
    """What the door station is: its model, serial number or firmware.

    The device page shows them too; as entities, a dashboard card shows them. Read
    when the door station is set up.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, station: IndoorStation, key: str, value: str) -> None:
        """Create the sensor of one part of what the door station is."""
        super().__init__(station, key)
        self._attr_translation_key = key
        self._attr_native_value = value
