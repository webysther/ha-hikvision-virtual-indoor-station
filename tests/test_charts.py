"""The charts of the visits and of the motion, drawn alone (pure)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta, timezone
import xml.etree.ElementTree as ET

import pytest

from custom_components.hikvision_virtual_indoor_station.charts import (
    COLORS,
    COUNT_FONT_SIZE,
    MOTION_COLOR,
    TOTAL_FONT_SIZE,
    count_ticks,
    days_chart,
    first_day,
    hours_chart,
    motion_days_chart,
    motion_hours_chart,
    quarters_since,
    since,
)
from custom_components.hikvision_virtual_indoor_station.const import (
    CHART_DAYS,
    DEFAULT_CHART_DAYS,
)
from custom_components.hikvision_virtual_indoor_station.visits import (
    HISTORY_DAYS,
    Outcome,
    Visit,
)

SVG = "{http://www.w3.org/2000/svg}"
# A zone one hour ahead of UTC, as Rome in winter
ROME = timezone(timedelta(hours=1))
TODAY = date(2026, 11, 27)  # a Friday
DAYS = DEFAULT_CHART_DAYS


def at(day: date, hour: int, outcome: Outcome = Outcome.ANSWERED) -> Visit:
    """Return a visit at an hour of a day in Rome."""
    moment = datetime(day.year, day.month, day.day, hour, 30, tzinfo=ROME)
    return Visit(moment.astimezone(UTC), outcome)


def texts(svg: str) -> list[str]:
    """Return the texts of a chart, in order."""
    return [node.text or "" for node in ET.fromstring(svg).iter(f"{SVG}text")]


def fills(svg: str, tag: str) -> list[str]:
    """Return the fill of each element of a kind, in order."""
    return [node.get("fill", "") for node in ET.fromstring(svg).iter(f"{SVG}{tag}")]


@pytest.mark.parametrize(
    ("busiest", "ticks"),
    [
        (0, [0, 1]),
        (3, [0, 1, 2, 3]),
        (5, [0, 2, 4, 6]),
        (9, [0, 5, 10]),
        (30, [0, 10, 20, 30]),
        (250, [0, 100, 200, 300]),
    ],
)
def test_the_counts_of_the_axis(busiest: int, ticks: list[int]) -> None:
    """The axis counts in round steps, from 0 to at least the busiest."""
    assert count_ticks(busiest) == ticks


def test_a_clock_without_visits() -> None:
    """No visit: the clock is empty, its middle says 0."""
    svg = hours_chart([], ROME)
    assert not fills(svg, "path")
    assert "0" in texts(svg)  # the number of visits
    assert "%" not in svg


def test_the_clock_of_the_visits() -> None:
    """Each hour a slice, stacked by outcome; the hours of Rome, not of UTC."""
    visits = [
        at(TODAY, 0),  # 23:30 UTC the day before: midnight in Rome
        at(TODAY, 9),
        at(TODAY, 9, Outcome.MISSED),
        at(TODAY - timedelta(days=1), 9, Outcome.REJECTED),
    ]
    svg = hours_chart(visits, ROME)
    assert fills(svg, "path") == [
        COLORS[Outcome.ANSWERED],  # midnight
        COLORS[Outcome.ANSWERED],  # 9, from the middle out
        COLORS[Outcome.MISSED],
        COLORS[Outcome.REJECTED],
    ]
    labels = texts(svg)
    assert labels[:8] == ["0", "3", "6", "9", "12", "15", "18", "21"]
    assert "4" in labels  # the number of visits
    # Answered, voicemail, missed, refused
    assert labels[-8:] == ["2", "50%", "0", "0%", "1", "25%", "1", "25%"]


def test_the_outcomes_named() -> None:
    """Each outcome named under its count, its share under it; a long name pressed."""
    names = {
        Outcome.ANSWERED: "Answered",
        Outcome.VOICEMAIL: "Message left by a visitor & more",
        Outcome.MISSED: "Missed",
        Outcome.REJECTED: "Rejected",
    }
    svg = hours_chart([at(TODAY, 9), at(TODAY, 10, Outcome.MISSED)], ROME, names)
    assert texts(svg)[-12:] == [
        "1",
        "Answered",
        "50%",
        "0",
        "Message left by a visitor & more",
        "0%",
        "1",
        "Missed",
        "50%",
        "0",
        "Rejected",
        "0%",
    ]
    pressed = [
        node
        for node in ET.fromstring(svg).iter(f"{SVG}text")
        if node.get("textLength") is not None
    ]
    assert [node.text for node in pressed] == ["Message left by a visitor & more"]
    # A wide script takes more room: four of its characters are pressed too
    wide = hours_chart([], ROME, {Outcome.ANSWERED: "接听接听接听接听"})
    assert 'textLength="66"' in wide


def test_the_days_of_the_visits() -> None:
    """The last 28 days, today the last; the weekends shaded, a label each week."""
    visits = [
        at(TODAY, 10),
        at(TODAY, 11, Outcome.MISSED),
        at(TODAY - timedelta(days=3), 10, Outcome.REJECTED),
        at(TODAY - timedelta(days=DAYS), 10),  # a day before the chart
    ]
    svg = days_chart(visits, TODAY, ROME, DAYS)
    root = ET.fromstring(svg)
    rects = list(root.iter(f"{SVG}rect"))
    assert sum(rect.get("class") == "weekend" for rect in rects) == 8
    assert [rect.get("fill") for rect in rects if rect.get("fill")] == [
        COLORS[Outcome.REJECTED],
        COLORS[Outcome.ANSWERED],
        COLORS[Outcome.MISSED],
    ]
    days = [text for text in texts(svg) if text not in {"0", "1", "2"}]
    assert days == ["6", "13", "20", "27"]


def quarter(day: date, hour: int) -> datetime:
    """Return the quarter from half past an hour of a day in Rome, in UTC."""
    return datetime(day.year, day.month, day.day, hour, 30, tzinfo=ROME).astimezone(UTC)


def test_a_clock_without_motion() -> None:
    """No detection: the clock is empty, its middle and each period say 0."""
    svg = motion_hours_chart({}, ROME, period=12)
    assert not fills(svg, "path")
    assert texts(svg)[8:] == ["0", "0", "0\N{EN DASH}12", "0", "12\N{EN DASH}24"]


def test_the_clock_of_the_motion() -> None:
    """Each hour a slice in the hours of Rome; the periods of the day on the right."""
    quarters = {
        quarter(TODAY, 0): 2,  # 23:30 UTC the day before: midnight in Rome
        quarter(TODAY, 9): 3,
        quarter(TODAY - timedelta(days=1), 9): 2,
        quarter(TODAY, 18): 5,
        quarter(TODAY, 13): 1,
    }
    svg = motion_hours_chart(quarters, ROME, period=6)
    assert set(fills(svg, "path")) == {MOTION_COLOR}
    assert len(fills(svg, "path")) == 4  # midnight, 9, 13 and 18
    labels = texts(svg)
    assert labels[:8] == ["0", "3", "6", "9", "12", "15", "18", "21"]
    assert labels[8] == "13"  # the detections
    # Every period, in the order of the day
    assert labels[9:] == [
        "2",
        "0\N{EN DASH}6",
        "5",
        "6\N{EN DASH}12",
        "1",
        "12\N{EN DASH}18",
        "5",
        "18\N{EN DASH}24",
    ]


def test_the_days_of_the_motion() -> None:
    """The detections of each of the last 28 days, in the days of Rome."""
    quarters = {
        quarter(TODAY, 10): 4,
        quarter(TODAY, 11): 3,
        quarter(TODAY - timedelta(days=3), 10): 2,
        quarter(TODAY - timedelta(days=DAYS), 10): 9,  # a day before the chart
    }
    svg = motion_days_chart(quarters, TODAY, ROME, DAYS)
    bars = [rect for rect in ET.fromstring(svg).iter(f"{SVG}rect") if rect.get("fill")]
    assert [rect.get("fill") for rect in bars] == [MOTION_COLOR, MOTION_COLOR]
    assert texts(svg)[:5] == ["0", "2", "4", "6", "8"]  # the axis: up to today's 7


def test_a_large_total_fits_in_the_middle() -> None:
    """A total of many digits is written smaller, to stay inside the hole."""
    root = ET.fromstring(motion_hours_chart({quarter(TODAY, 9): 26868}, ROME, period=6))
    total = next(node for node in root.iter(f"{SVG}text") if node.text == "26868")
    assert int(total.get("font-size", "0")) < TOTAL_FONT_SIZE


def test_the_periods_of_the_motion() -> None:
    """Periods of 6 hours from midnight, in order, each with its detections."""
    quarters = {
        quarter(TODAY, 1): 2,  # 0-6
        quarter(TODAY, 9): 3,  # 6-12
        quarter(TODAY, 11): 4,
        quarter(TODAY, 19): 1,  # 18-24
        quarter(TODAY, 23): 1,
    }
    svg = motion_hours_chart(quarters, ROME, period=6)
    labels = texts(svg)
    assert labels[8] == "11"
    assert labels[9:] == [
        "2",
        "0\N{EN DASH}6",
        "7",
        "6\N{EN DASH}12",
        "0",
        "12\N{EN DASH}18",
        "2",
        "18\N{EN DASH}24",
    ]


@pytest.mark.parametrize(
    ("period", "rows", "columns"),
    [(4, 2, 3), (6, 1, 4), (8, 1, 3), (12, 1, 2)],
)
def test_the_periods_fill_rows(period: int, rows: int, columns: int) -> None:
    """At most four periods side by side: those of 4 hours take two rows of three."""
    root = ET.fromstring(motion_hours_chart({}, ROME, period=period))
    dots = [
        (circle.get("cx"), circle.get("cy"))
        for circle in root.iter(f"{SVG}circle")
        if circle.get("fill") == MOTION_COLOR
    ]
    assert len(dots) == 24 // period
    assert len({y for _x, y in dots}) == rows
    assert len({x for x, _y in dots}) == columns


def test_a_large_count_fits_in_its_column() -> None:
    """A period's count of many digits is written smaller, to stay in its column."""
    root = ET.fromstring(
        motion_hours_chart({quarter(TODAY, 9): 268680}, ROME, period=6)
    )
    counts = [node for node in root.iter(f"{SVG}text") if node.text == "268680"]
    assert len(counts) == 2  # the total and its period
    assert int(counts[1].get("font-size", "0")) < COUNT_FONT_SIZE


@pytest.mark.parametrize(
    ("days", "labels", "weekends"),
    [
        # A week names each of its days
        (7, ["21", "22", "23", "24", "25", "26", "27"], 2),
        (14, ["20", "27"], 4),
        # A quarter of 12 weeks: a label a week, back from today (from September 11)
        (84, ["11", "18", "25", "2", "9", "16", "23", "30", "6", "13", "20", "27"], 24),
    ],
)
def test_the_days_a_chart_covers(days: int, labels: list[str], weekends: int) -> None:
    """The bars of the days chosen, today the last; whole weeks, so whole weekends."""
    svg = motion_days_chart({quarter(TODAY, 10): 1}, TODAY, ROME, days)
    rects = list(ET.fromstring(svg).iter(f"{SVG}rect"))
    assert sum(rect.get("class") == "weekend" for rect in rects) == weekends
    assert [text for text in texts(svg) if text not in {"0", "1"}] == labels


def test_the_clocks_count_the_days_of_the_charts() -> None:
    """The visits and the detections from the chart's first day on, in its zone."""
    first = first_day(TODAY, 7)
    assert first == TODAY - timedelta(days=6)
    visits = [at(first, 0), at(first - timedelta(days=1), 23), at(TODAY, 12)]
    assert since(visits, first, ROME) == [visits[0], visits[2]]
    quarters = {quarter(first, 0): 2, quarter(first - timedelta(days=1), 23): 5}
    # Half past midnight in Rome is the evening before in UTC: still the first day
    assert quarters_since(quarters, first, ROME) == {quarter(first, 0): 2}
    svg = hours_chart(since(visits, first, ROME), ROME)
    assert "2" in texts(svg)


def test_the_history_holds_the_longest_chart() -> None:
    """A quarter of visits and motion is kept: the longest the charts cover."""
    assert HISTORY_DAYS == max(CHART_DAYS) == 84
    assert all(days % 7 == 0 for days in CHART_DAYS)
    assert DEFAULT_CHART_DAYS in CHART_DAYS
