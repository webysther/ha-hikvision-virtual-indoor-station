"""The pictures of the README: the motion and the visits of the dashboard.

Not a comparison: ``pytest -m docs`` writes ``docs/images/motion.png`` and
``docs/images/visits.png`` again, the sections of the dashboard's view of the door
station of the tests (never a real one): its clocks, and the days of its counters from
Home Assistant's long-term statistics, over the last 4 weeks. The visits and the motion
are made up, the same each time, as a door of a street sees them.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
import random
from typing import Any, Final
from unittest.mock import MagicMock

from homeassistant.components.recorder import Recorder
from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from playwright.async_api import Browser
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

from custom_components.hikvision_virtual_indoor_station.const import (
    DEFAULT_CHART_DAYS,
    DOMAIN,
)
from custom_components.hikvision_virtual_indoor_station.motion import (
    STORAGE_VERSION as MOTION_VERSION,
    storage_key as motion_key,
)
from custom_components.hikvision_virtual_indoor_station.visits import (
    STORAGE_VERSION as VISITS_VERSION,
    Outcome,
    storage_key as visits_key,
)
from tests.conftest import UNIQUE_ID
from tests.test_motion import VMD, FakeEvents
from tests.test_overview import OVERVIEW
from tests.test_screen import screen  # noqa: F401  # the touch screen, beside the card
from tests.visual import LAPTOP, opened

pytestmark = pytest.mark.docs

IMAGES: Final = Path(__file__).parents[2] / "docs" / "images"
"""Where the README finds the pictures of the motion and the visits."""

ZONE: Final = "Europe/Rome"
"""The time zone of Home Assistant, as the browser's: the days end at its midnight."""

SEED: Final = 2026
"""The seed of the made-up history: the same pictures each time."""

DAYTIME: Final = (
    (0, 0.1),
    (6, 0.6),
    (8, 1.4),
    (11, 1.0),
    (13, 0.7),
    (15, 1.2),
    (19, 0.6),
    (22, 0.2),
)
"""How busy the street is from each hour on (a weight): quiet at night."""

OUTCOMES: Final = {
    Outcome.ANSWERED: 0.6,
    Outcome.VOICEMAIL: 0.1,
    Outcome.MISSED: 0.2,
    Outcome.REJECTED: 0.1,
}
"""How the visits end, as a household away part of the day answers them."""

VISITS_A_DAY: Final = 3.0
"""How many visits come on an ordinary day, on average."""

MOTION_AN_HOUR: Final = 9
"""How many times the camera sees motion start in a busy hour, at most."""


def busy(hour: int) -> float:
    """Return how busy the street is at an hour."""
    return next(weight for start, weight in reversed(DAYTIME) if hour >= start)


def hours_back(now: datetime, days: int) -> Iterator[datetime]:
    """Return the hours of the last ``days`` days (UTC), the oldest first, up to now."""
    start = (now - timedelta(days=days)).replace(minute=0, second=0, microsecond=0)
    hour = start
    while hour <= now:
        yield hour
        hour += timedelta(hours=1)


def made_up(
    now: datetime, days: int
) -> tuple[list[tuple[datetime, Outcome]], dict[datetime, int]]:
    """Return the visits (when, how they ended) and the motion (by quarter) of the days.

    Weekends are a little quieter; each hour as busy as the street then.
    """
    rolls = random.Random(SEED)
    zone = dt_util.get_default_time_zone()
    visits: list[tuple[datetime, Outcome]] = []
    quarters: dict[datetime, int] = {}
    outcomes, weights = zip(*OUTCOMES.items(), strict=True)
    for hour in hours_back(now, days):
        local = hour.astimezone(zone)
        weekend = 0.6 if local.weekday() >= 5 else 1.0
        weight = busy(local.hour) * weekend
        if rolls.random() < VISITS_A_DAY / 24 * weight:
            minute = rolls.randrange(60)
            rang_at = hour + timedelta(minutes=minute)
            if rang_at <= now:
                visits.append((rang_at, rolls.choices(outcomes, weights)[0]))
        for quarter in range(4):
            moment = hour + timedelta(minutes=15 * quarter)
            count = round(rolls.random() * MOTION_AN_HOUR * weight / 4)
            if count and moment <= now:
                quarters[moment] = count
    return visits, quarters


def statistics(moments: Counter[datetime], now: datetime) -> list[StatisticData]:
    """Return the hourly statistics of a counter, of the hours before this one.

    Its sum (and state) grows by what each hour counted, as the recorder compiles a
    counter that is ``total_increasing``.
    """
    rows: list[StatisticData] = []
    total = 0
    this_hour = now.replace(minute=0, second=0, microsecond=0)
    for hour in hours_back(now, DEFAULT_CHART_DAYS + 1):
        if hour >= this_hour:
            break
        total += moments[hour]
        rows.append(StatisticData(start=hour, state=total, sum=total))
    return rows


def counter(statistic_id: str) -> StatisticMetaData:
    """Return the metadata of a counter's statistics, as the recorder writes them."""
    return StatisticMetaData(
        has_sum=True,
        mean_type=StatisticMeanType.NONE,
        name=None,
        source="recorder",
        statistic_id=statistic_id,
        unit_class=None,
        unit_of_measurement=None,
    )


def by_hour(moments: Counter[datetime]) -> Counter[datetime]:
    """Return what was counted by hour."""
    counted: Counter[datetime] = Counter()
    for moment, count in moments.items():
        counted[moment.replace(minute=0, second=0, microsecond=0)] += count
    return counted


@pytest.fixture
def mock_recorder_before_hass(async_test_recorder: Any) -> None:
    """Prepare the recorder's database before Home Assistant: it keeps statistics."""


@pytest.fixture
def dashboard() -> dict[str, Any]:
    """Return the dashboard of the integration: its strategy builds its views."""
    return {"strategy": {"type": "custom:hikvision-indoor-station"}}


async def test_the_pictures_of_the_history(
    recorder_mock: Recorder,
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
    screen: MagicMock,  # noqa: F811
) -> None:
    """Write the sections of the motion and the visits, as the dashboard shows them."""
    await hass.config.async_set_time_zone(ZONE)
    now = dt_util.utcnow()
    visits, quarters = made_up(now, DEFAULT_CHART_DAYS)
    totals = Counter(outcome for _, outcome in visits)
    hass_storage[visits_key(entry.entry_id)] = {
        "version": VISITS_VERSION,
        "minor_version": 1,
        "key": visits_key(entry.entry_id),
        "data": {
            "visits": [
                {"at": rang_at.isoformat(), "outcome": outcome.value}
                for rang_at, outcome in visits
            ],
            "totals": {outcome.value: count for outcome, count in totals.items()},
        },
    }
    hass_storage[motion_key(entry.entry_id)] = {
        "version": MOTION_VERSION,
        "minor_version": 1,
        "key": motion_key(entry.entry_id),
        "data": {
            "quarters": {moment.isoformat(): n for moment, n in quarters.items()},
            "total": sum(quarters.values()),
        },
    }
    events = FakeEvents((VMD,))
    events.connected = True
    door.hik.events = events
    door.read_overview.return_value = OVERVIEW

    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # The days come from the statistics the recorder kept of each counter
    registry = er.async_get(hass)
    for key, moments in (
        *(
            (
                f"{outcome.value}_visits",
                Counter(rang_at for rang_at, of in visits if of is outcome),
            )
            for outcome in Outcome
        ),
        ("motion_events", Counter(quarters)),
    ):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{UNIQUE_ID}_{key}")
        assert entity_id is not None, key
        async_import_statistics(
            hass, counter(entity_id), statistics(by_hour(moments), now)
        )
    await async_wait_recording_done(hass)
    # The statistics graphs ask the history for them
    assert await async_setup_component(hass, "history", {})

    async with opened(
        browser, frontend_url, "/lovelace/0", hass_access_token, LAPTOP
    ) as page:
        sections = page.locator("hui-grid-section")
        # The card, what the door station sees now beside it, its motion, its visits
        for index, name in ((2, "motion"), (3, "visits")):
            section = sections.nth(index)
            await section.scroll_into_view_if_needed()
            (IMAGES / f"{name}.png").write_bytes(
                await section.screenshot(animations="disabled", caret="hide")
            )
