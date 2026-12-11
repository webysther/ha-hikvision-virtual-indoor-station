"""The counters' statistics, filled in from the logs for the hours before them."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, Final
from unittest.mock import MagicMock, patch

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.recorder import Recorder
from homeassistant.components.recorder.models import StatisticData
from homeassistant.components.recorder.statistics import (
    async_import_statistics,
    statistics_during_period,
)
from homeassistant.const import EVENT_RECORDER_HOURLY_STATISTICS_GENERATED
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

from custom_components.hikvision_virtual_indoor_station.backfill import (
    by_hour,
    hours_before,
    metadata,
)
from custom_components.hikvision_virtual_indoor_station.visits import (
    STORAGE_VERSION,
    storage_key,
)
from tests.test_motion import VMD, FakeEvents

ANSWERED: Final = "sensor.door_station_answered_visits"
MOTION: Final = "sensor.door_station_motion_events"

NOW: Final = datetime(2026, 12, 11, 12, 40, tzinfo=UTC)
FIRST_HOUR: Final = datetime(2026, 12, 11, 11, tzinfo=UTC)
"""The first hour the recorder compiled of the counters: they came with an update."""

ANSWERED_AT: Final = (
    datetime(2026, 12, 8, 10, 20, tzinfo=UTC),
    datetime(2026, 12, 8, 10, 50, tzinfo=UTC),
    datetime(2026, 12, 10, 8, 5, tzinfo=UTC),
    datetime(2026, 12, 11, 11, 30, tzinfo=UTC),
)
"""The answered visits the log kept; two more came before it kept any."""

TOTAL: Final = len(ANSWERED_AT) + 2


@pytest.fixture
def mock_recorder_before_hass(async_test_recorder: Any) -> None:
    """Prepare the recorder's database before Home Assistant: it keeps statistics."""


@pytest.fixture
def kept(hass_storage: dict[str, Any], entry: MockConfigEntry, door: MagicMock) -> None:
    """Keep the answered visits in the log, and give the door station motion."""
    hass_storage[storage_key(entry.entry_id)] = {
        "version": STORAGE_VERSION,
        "minor_version": 1,
        "key": storage_key(entry.entry_id),
        "data": {
            "visits": [
                {"at": moment.isoformat(), "outcome": "answered"}
                for moment in ANSWERED_AT
            ],
            "totals": {"answered": TOTAL},
        },
    }
    events = FakeEvents((VMD,))
    events.connected = True
    door.hik.events = events


async def first_hour(hass: HomeAssistant, statistic_id: str, value: float) -> None:
    """Write the first hour of a counter, as the recorder compiles it: a sum of 0."""
    async_import_statistics(
        hass,
        metadata(statistic_id),
        [StatisticData(start=FIRST_HOUR, state=value, sum=0)],
    )
    await async_wait_recording_done(hass)


async def sums(hass: HomeAssistant, statistic_id: str) -> dict[datetime, float | None]:
    """Return the sums of a counter's statistics, by hour."""
    rows = await hass.async_add_executor_job(
        statistics_during_period,
        hass,
        datetime(2026, 11, 1, tzinfo=UTC),
        None,
        {statistic_id},
        "hour",
        None,
        {"sum"},
    )
    return {
        datetime.fromtimestamp(row["start"], UTC): row.get("sum")
        for row in rows.get(statistic_id, [])
    }


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Set the door station up, its counters waiting for their first hour."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    await async_wait_recording_done(hass)


async def compiled(hass: HomeAssistant) -> None:
    """Tell that the recorder compiled an hour, and wait for what it brought."""
    hass.bus.async_fire(EVENT_RECORDER_HOURLY_STATISTICS_GENERATED)
    await hass.async_block_till_done()
    await async_wait_recording_done(hass)


def test_the_hours_of_a_log() -> None:
    """The sums grow by what each hour counted, the state up to the total now."""
    hours = by_hour((moment, 1) for moment in ANSWERED_AT[:3])
    assert hours == {
        datetime(2026, 12, 8, 10, tzinfo=UTC): 2,
        datetime(2026, 12, 10, 8, tzinfo=UTC): 1,
    }
    start = datetime(2026, 12, 8, 9, tzinfo=UTC)
    rows = hours_before(hours, 5, start, start + timedelta(hours=3))
    assert [(row["start"], row["state"], row["sum"]) for row in rows] == [
        (start, 2, 0),
        (start + timedelta(hours=1), 4, 2),
        (start + timedelta(hours=2), 4, 2),
    ]


@pytest.mark.usefixtures("kept")
async def test_a_counter_of_an_update_shows_the_days_of_its_log(
    recorder_mock: Recorder,
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
) -> None:
    """Once the recorder has a new counter's first hour, the hours before it come."""
    freezer.move_to(NOW)
    await setup(hass, entry)
    assert hass.states.get(ANSWERED).state == str(TOTAL)
    # Nothing to go on from yet: the recorder would start its sums from 0 again
    assert await sums(hass, ANSWERED) == {}

    await first_hour(hass, ANSWERED, TOTAL)
    await compiled(hass)

    counted = await sums(hass, ANSWERED)
    start = datetime(2026, 12, 8, 9, tzinfo=UTC)
    assert min(counted) == start
    assert counted[start] == 0
    assert counted[datetime(2026, 12, 8, 10, tzinfo=UTC)] == 2
    assert counted[datetime(2026, 12, 10, 8, tzinfo=UTC)] == 3
    assert counted[FIRST_HOUR - timedelta(hours=1)] == 3
    # The recorder's own hours moved up by what came before them: it goes on from there
    assert counted[FIRST_HOUR] == len(ANSWERED_AT)

    # Once: the statistics now begin before the log
    await compiled(hass)
    assert await sums(hass, ANSWERED) == counted
    # The motion log kept nothing: its counter is left as the recorder has it
    assert await sums(hass, MOTION) == {}


@pytest.mark.usefixtures("kept")
async def test_a_counter_counted_before_its_log_is_left_alone(
    recorder_mock: Recorder,
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
) -> None:
    """Statistics older than the log, a gap after them, are the recorder's own."""
    freezer.move_to(NOW)
    await setup(hass, entry)
    async_import_statistics(
        hass,
        metadata(ANSWERED),
        [
            StatisticData(start=datetime(2026, 12, 1, tzinfo=UTC), state=2, sum=7),
            StatisticData(start=FIRST_HOUR, state=TOTAL, sum=7),
        ],
    )
    await async_wait_recording_done(hass)
    before = await sums(hass, ANSWERED)

    await compiled(hass)

    assert await sums(hass, ANSWERED) == before


@pytest.mark.usefixtures("kept")
async def test_waiting_stops_with_the_entry(
    recorder_mock: Recorder,
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
) -> None:
    """An entry unloaded before the recorder's first hour fills nothing in."""
    freezer.move_to(NOW)
    await setup(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()

    await first_hour(hass, ANSWERED, TOTAL)
    await compiled(hass)

    assert await sums(hass, ANSWERED) == {FIRST_HOUR: 0}


@pytest.mark.usefixtures("kept")
async def test_nothing_is_filled_in_without_the_database(
    recorder_mock: Recorder,
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
) -> None:
    """A recorder whose database never got ready is not asked for statistics."""
    freezer.move_to(NOW)
    recorder = MagicMock()
    recorder.async_db_ready = hass.loop.create_future()
    recorder.async_db_ready.set_result(False)
    with patch(
        "custom_components.hikvision_virtual_indoor_station.backfill.get_instance",
        return_value=recorder,
    ):
        await setup(hass, entry)

    recorder.async_add_executor_job.assert_not_called()
