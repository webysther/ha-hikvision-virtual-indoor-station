"""The counters' long-term statistics, filled in from the logs for the hours before.

The recorder starts the statistics of a counter when it first sees it, at the value it
has then: what the visits and the motion counted before (a counter added by an update,
or the recorder set up later) never reaches a statistics graph. Their logs keep when
each came (HISTORY_DAYS), so once the recorder has a counter's first hour the hours
before it are imported from its log, and the sums of the hours it already has are
moved up by what came before them: the graph shows the days of the log, and the
recorder goes on from the sums it has.

Only a counter whose statistics begin after the first thing its log kept is filled in,
and only once: afterwards they begin before it.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from datetime import datetime, timedelta
import logging
from typing import Final

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import (
    StatisticsRow,
    async_import_statistics,
    statistics_during_period,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_RECORDER_HOURLY_STATISTICS_GENERATED
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

HOUR: Final = timedelta(hours=1)
"""The span of a long-term statistic."""

RECORDER: Final = "recorder"
"""The integration that keeps the statistics, and their source."""


def hour_of(moment: datetime) -> datetime:
    """Return the hour a moment falls in, in UTC: the start of its statistic."""
    return dt_util.as_utc(moment).replace(minute=0, second=0, microsecond=0)


def by_hour(counted: Iterable[tuple[datetime, int]]) -> Counter[datetime]:
    """Return what was counted at moments, added up by hour (UTC)."""
    hours: Counter[datetime] = Counter()
    for moment, count in counted:
        hours[hour_of(moment)] += count
    return hours


def hours_before(
    hours: Mapping[datetime, int], total: int, start: datetime, end: datetime
) -> list[StatisticData]:
    """Return the statistics of the hours from ``start`` to ``end`` (not included).

    The sum of an hour is what the log counted up to its end, from zero at ``start``:
    an hour before the first it counted, so that the first has its change. The state
    is the counter's value then: its total now, less what came later.
    """
    rows: list[StatisticData] = []
    hour = start
    while hour < end:
        counted = sum(count for at, count in hours.items() if at <= hour)
        later = sum(count for at, count in hours.items() if at > hour)
        rows.append(StatisticData(start=hour, state=total - later, sum=counted))
        hour += HOUR
    return rows


def metadata(statistic_id: str) -> StatisticMetaData:
    """Return the metadata of a counter's statistics, as the recorder writes them."""
    return StatisticMetaData(
        has_sum=True,
        mean_type=StatisticMeanType.NONE,
        name=None,
        source=RECORDER,
        statistic_id=statistic_id,
        unit_class=None,
        unit_of_measurement=None,
    )


def _first_row(
    hass: HomeAssistant, statistic_id: str, start: datetime
) -> tuple[StatisticsRow | None, bool]:
    """Return a counter's first statistic from ``start`` on, and whether one is older.

    Run in the recorder's executor: it reads its database.
    """
    rows = statistics_during_period(
        hass, start, None, {statistic_id}, "hour", None, {"sum"}
    ).get(statistic_id, [])
    if not rows or rows[0]["start"] <= start.timestamp():
        return (rows[0] if rows else None), False
    older = statistics_during_period(
        hass,
        dt_util.utc_from_timestamp(0),
        start,
        {statistic_id},
        "hour",
        None,
        {"sum"},
    )
    return rows[0], bool(older.get(statistic_id))


async def async_fill(
    hass: HomeAssistant, statistic_id: str, hours: Mapping[datetime, int], total: int
) -> bool:
    """Fill in a counter's statistics before its first hour, from what its log counted.

    Return False while the recorder has none of it yet: its first hour is needed,
    since the recorder goes on from the sums of its own; True when done or not needed.
    """
    if not hours:
        return True
    start = min(hours) - HOUR
    instance = get_instance(hass)
    first, older = await instance.async_add_executor_job(
        _first_row, hass, statistic_id, start
    )
    if first is None:
        return False
    first_hour = dt_util.utc_from_timestamp(first["start"])
    if first_hour <= start or older:
        return True
    rows = hours_before(hours, total, start, first_hour)
    async_import_statistics(hass, metadata(statistic_id), rows)
    before_its_end = sum(count for at, count in hours.items() if at <= first_hour)
    # The unit of the adjustment is the counters' (none), so that none is converted
    instance.async_adjust_statistics(
        statistic_id,
        first_hour,
        before_its_end - (first.get("sum") or 0),
        None,  # type: ignore[arg-type]  # typed str, but compared with theirs: None
    )
    _LOGGER.debug(
        "Filled in the statistics of %s from %s to %s", statistic_id, start, first_hour
    )
    return True


@callback
def async_fill_in(
    hass: HomeAssistant,
    entry: ConfigEntry,
    statistic_id: str,
    counted: Callable[[], tuple[Mapping[datetime, int], int]],
) -> CALLBACK_TYPE:
    """Fill in a counter's statistics, once the recorder has its first hour.

    ``counted`` returns what its log counted by hour and the counter's total, read
    together. Return what stops waiting for the recorder.
    """
    if RECORDER not in hass.config.components:
        return lambda: None
    waiting: CALLBACK_TYPE | None = None

    async def fill(_: Event | None = None) -> None:
        nonlocal waiting
        waiting = None
        if not await get_instance(hass).async_db_ready:
            return
        hours, total = counted()
        if not await async_fill(hass, statistic_id, hours, total):
            waiting = hass.bus.async_listen_once(
                EVENT_RECORDER_HOURLY_STATISTICS_GENERATED, fill
            )

    entry.async_create_background_task(hass, fill(), f"fill in {statistic_id}")

    @callback
    def stop() -> None:
        if waiting is not None:
            waiting()

    return stop
