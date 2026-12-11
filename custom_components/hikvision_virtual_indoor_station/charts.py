"""The charts of the visits and of the motion of a door station, as SVG (pure: no I/O).

When the door rings, or its camera sees motion, as a 24-hour clock, and how often on
each of the last days. As the charts of ha-arpa-piemonte, they carry numbers, not
words, so they read the same in every language; only the outcomes of the visits are
named, in the words they are given (the doorbell's, in Home Assistant's language).
Their colours are those of the keys of the card (answered green, rejected red, active
blue) and of a missed call (amber), and read on a light or a dark background.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, timedelta, tzinfo
from html import escape
import math
from typing import Final
import unicodedata

from .visits import Outcome, Visit

WIDTH: Final = 640
"""Width of a drawing, in SVG units; it scales to the card."""
HEIGHT: Final = 240
"""Height of a drawing, in SVG units."""
FONT_SIZE: Final = 11

COLORS: Final = {
    Outcome.ANSWERED: "#43a047",
    Outcome.VOICEMAIL: "#039be5",
    Outcome.MISSED: "#ffa600",
    Outcome.REJECTED: "#db4437",
}
"""The colours of the outcomes: the defaults of Home Assistant's success, info, warning
and error colours, which the card uses for its keys and its chips."""
ORDER: Final = (Outcome.ANSWERED, Outcome.VOICEMAIL, Outcome.MISSED, Outcome.REJECTED)
"""How the outcomes stack: from the centre of the clock, from the bottom of a bar."""
LAYERS: Final = tuple(COLORS[outcome] for outcome in ORDER)
"""The layers of the charts of the visits: the colours of the outcomes, in order."""
MOTION_COLOR: Final = "#03a9f4"
"""The colour of the motion: the default of Home Assistant's primary colour, which
the card uses for an active key."""
SPAN: Final = "\N{EN DASH}"
"""Between the hours an hour of the clock goes from and to (an en dash)."""
HOURS_A_DAY: Final = 24

STYLE: Final = (
    "text{fill:#888}.grid{stroke:#888;stroke-opacity:.25;fill:none}"
    ".weekend{fill:#888;fill-opacity:.08}"
    "@media (prefers-color-scheme:light){text{fill:#555}}"
    "@media (prefers-color-scheme:dark){text{fill:#bbb}}"
)
"""Grey text, darker on a light background and lighter on a dark one when the viewer
says which (as ha-arpa-piemonte)."""

# The clock: midnight on top, the hours clockwise, as on a watch.
CLOCK_X: Final = 120
CLOCK_Y: Final = 120
CLOCK_HOLE: Final = 34
"""Radius of the hole in the middle, which holds the number of visits."""
CLOCK_RADIUS: Final = 100
"""Radius of the busiest hour."""
HOUR_GAP: Final = 1.5
"""Degrees between two hours."""
HOURS_BETWEEN_LABELS: Final = 3
TOTAL_FONT_SIZE: Final = 26
"""The size of the total in the middle, while it fits in the hole."""
TOTAL_ROOM: Final = 2 * CLOCK_HOLE - 12
"""The width the total may take in the hole, leaving a margin to the slices."""
DIGIT_WIDTH: Final = 0.62
"""The width of a digit of a sans-serif font, in ems (a little over most)."""

# The share of each outcome, on the right of the clock.
SHARE_LEFT: Final = 268
SHARE_WIDTH: Final = 344
SHARE_TOP: Final = 92
SHARE_HEIGHT: Final = 14
COUNT_FONT_SIZE: Final = 22
NAME_ROOM: Final = 66
"""The width an outcome's name may take under its count: its column, less the dot's
room and a gap to the next column. A longer name is pressed to fit."""
PERIOD_COLUMNS: Final = 4
"""At most this many periods of the motion side by side on the right of the clock, as
many as the outcomes of the visits: periods of 4 hours (six) take two rows of three."""
PERIOD_ROW_HEIGHT: Final = 60
"""From a row of periods to the next: a count, its span under it, and a gap."""
PERIOD_MIDDLE: Final = 8
"""How far under its dot the middle of a period's count and span is."""
COUNT_ROOM: Final = 18 + 8
"""The width of a column a count may not take: the dot's room before it and a gap to
the next column after it."""
GLYPH_WIDTH: Final = 0.56
"""The width of a letter of a sans-serif font, in ems (a little over most)."""
WIDE_GLYPH_WIDTH: Final = 1.0
"""The width of a wide (East Asian) character, in ems: a square."""

DAYS_BETWEEN_LABELS: Final = 7
"""A label each week, counted back from today; each day in a chart of one week."""
LEFT: Final = 36
"""Room on the left of the plot, for the counts."""
RIGHT: Final = 8
TOP: Final = 14
BOTTOM: Final = 24
"""Room under the plot, for the days of the month."""
BAR_GAP: Final = 0.25
"""The share of a day left empty between two bars."""
COUNT_TICKS: Final = 4
"""At most this many steps on the axis of the counts."""
SATURDAY: Final = 5
"""``date.weekday()`` of Saturday; Sunday follows."""


def hours_chart(
    visits: Iterable[Visit], zone: tzinfo, names: Mapping[Outcome, str] | None = None
) -> str:
    """Return when the door rings: a 24-hour clock of the visits, and their outcomes.

    Each hour is a slice whose area grows with its visits, stacked by outcome; the
    middle holds the number of visits, the right their share by outcome, each named
    by ``names`` (colours alone without). The visits are those of the chart's days
    (``since``).
    """
    by_hour: Counter[tuple[int, str]] = Counter()
    totals: Counter[Outcome] = Counter()
    for visit in visits:
        by_hour[visit.rang_at.astimezone(zone).hour, COLORS[visit.outcome]] += 1
        totals[visit.outcome] += 1
    return _clock(by_hour, LAYERS, totals.total(), _shares(totals, names or {}))


def motion_hours_chart(
    quarters: Mapping[datetime, int], zone: tzinfo, period: int
) -> str:
    """Return when the camera sees motion: a 24-hour clock of its detections.

    Each hour is a slice whose area grows with its detections; the middle holds their
    number, the right the day split into periods of ``period`` hours (counted from
    midnight, a divisor of 24), each with its detections. The quarters are those of
    the chart's days (``quarters_since``), in UTC.
    """
    by_hour: Counter[tuple[int, str]] = Counter()
    for quarter, count in quarters.items():
        by_hour[quarter.astimezone(zone).hour, MOTION_COLOR] += count
    return _clock(
        by_hour,
        (MOTION_COLOR,),
        by_hour.total(),
        _periods(by_hour, MOTION_COLOR, period),
    )


def _clock(
    by_hour: Counter[tuple[int, str]],
    layers: Sequence[str],
    total: int,
    side: Sequence[str],
) -> str:
    """Draw a 24-hour clock: each hour a slice, stacked by layer.

    The total goes in the middle, and what is on its side on the right. ``by_hour``
    counts by hour and layer (the colour it is drawn in).
    """
    busiest = max(
        (sum(by_hour[hour, layer] for layer in layers) for hour in range(24)),
        default=0,
    )
    parts = [
        _open(),
        f'<circle class="grid" cx="{CLOCK_X}" cy="{CLOCK_Y}" r="{CLOCK_RADIUS}"/>',
        f'<circle class="grid" cx="{CLOCK_X}" cy="{CLOCK_Y}" r="{CLOCK_HOLE}"/>',
    ]
    for hour in range(24):
        if hour % HOURS_BETWEEN_LABELS == 0:
            x, y = _point(_angle(hour + 0.5), CLOCK_RADIUS + 12)
            parts.append(_text(x, y + FONT_SIZE / 3, str(hour), "middle"))
        reached = 0
        for layer in layers:
            count = by_hour[hour, layer]
            if not count:
                continue
            inner = _radius(reached, busiest)
            reached += count
            parts.append(_slice(hour, inner, _radius(reached, busiest), layer))
    written = str(total)
    size = min(TOTAL_FONT_SIZE, int(TOTAL_ROOM / (DIGIT_WIDTH * len(written))))
    parts.append(_text(CLOCK_X, CLOCK_Y + size / 3, written, "middle", size))
    parts.extend(side)
    parts.append("</svg>")
    return "".join(parts)


def first_day(today: date, days: int) -> date:
    """Return the first day of a chart of ``days`` days, today the last."""
    return today - timedelta(days=days - 1)


def since(visits: Iterable[Visit], first: date, zone: tzinfo) -> list[Visit]:
    """Return the visits that rang from a day on, in a time zone."""
    return [visit for visit in visits if visit.rang_at.astimezone(zone).date() >= first]


def quarters_since(
    quarters: Mapping[datetime, int], first: date, zone: tzinfo
) -> dict[datetime, int]:
    """Return the detections of the quarters from a day on, in a time zone."""
    return {
        quarter: count
        for quarter, count in quarters.items()
        if quarter.astimezone(zone).date() >= first
    }


def days_chart(visits: Iterable[Visit], today: date, zone: tzinfo, days: int) -> str:
    """Return the visits of each of the last ``days`` days, today the last, by outcome.

    The weekends are shaded; under the bars, the day of the month once a week.
    """
    by_day: Counter[tuple[date, str]] = Counter()
    for visit in visits:
        by_day[visit.rang_at.astimezone(zone).date(), COLORS[visit.outcome]] += 1
    return _bars(by_day, LAYERS, today, days)


def motion_days_chart(
    quarters: Mapping[datetime, int], today: date, zone: tzinfo, days: int
) -> str:
    """Return the detections of motion of each of the last ``days`` days, today last.

    The weekends are shaded; under the bars, the day of the month once a week.
    """
    by_day: Counter[tuple[date, str]] = Counter()
    for quarter, count in quarters.items():
        by_day[quarter.astimezone(zone).date(), MOTION_COLOR] += count
    return _bars(by_day, (MOTION_COLOR,), today, days)


def _bars(
    by_day: Counter[tuple[date, str]], layers: Sequence[str], today: date, length: int
) -> str:
    """Draw a bar for each of the last ``length`` days, stacked by layer.

    ``by_day`` counts by day and layer (the colour it is drawn in); the days before
    the chart are left out. A week names each of its days, longer charts one a week.
    """
    first = first_day(today, length)
    days = [first + timedelta(days=offset) for offset in range(length)]
    between = 1 if length <= DAYS_BETWEEN_LABELS else DAYS_BETWEEN_LABELS
    busiest = max(sum(by_day[day, layer] for layer in layers) for day in days)
    ticks = count_ticks(busiest)
    top = ticks[-1]
    plot_width = WIDTH - LEFT - RIGHT
    plot_height = HEIGHT - TOP - BOTTOM
    step = plot_width / length
    bottom = TOP + plot_height

    def y_of(count: float) -> float:
        return bottom - plot_height * count / top

    parts = [_open()]
    for index, day in enumerate(days):
        x = LEFT + index * step
        if day.weekday() >= SATURDAY:
            parts.append(
                f'<rect class="weekend" x="{x:.1f}" y="{TOP}" '
                f'width="{step:.1f}" height="{plot_height}"/>'
            )
    for tick in ticks:
        y = y_of(tick)
        parts.append(_line(LEFT, y, WIDTH - RIGHT, y))
        parts.append(_text(LEFT - 6, y + FONT_SIZE / 3, str(tick), "end"))
    for index, day in enumerate(days):
        x = LEFT + (index + BAR_GAP / 2) * step
        reached = 0
        for layer in layers:
            count = by_day[day, layer]
            if not count:
                continue
            low, high = y_of(reached), y_of(reached + count)
            reached += count
            parts.append(
                f'<rect x="{x:.1f}" y="{high:.1f}" width="{step * (1 - BAR_GAP):.1f}" '
                f'height="{low - high:.1f}" fill="{layer}"/>'
            )
        if (length - 1 - index) % between == 0:
            parts.append(
                _text(x + step * (1 - BAR_GAP) / 2, HEIGHT - 8, str(day.day), "middle")
            )
    parts.append("</svg>")
    return "".join(parts)


def count_ticks(busiest: int) -> list[int]:
    """Return the counts the axis marks: 0 to at least the busiest, in round steps."""
    step = 1
    while math.ceil(busiest / step) > COUNT_TICKS:
        step = _next_step(step)
    top = max(math.ceil(busiest / step), 1) * step
    return list(range(0, top + 1, step))


def _next_step(step: int) -> int:
    """Return the round step after a step: 1, 2, 5, 10, 20, 50, ..."""
    magnitude = 1
    while magnitude * 10 <= step:
        magnitude *= 10
    return next(lead * magnitude for lead in (2, 5, 10) if lead * magnitude > step)


def _shares(totals: Counter[Outcome], names: Mapping[Outcome, str]) -> Sequence[str]:
    """Draw the share of each outcome: a bar split by outcome, each count under it.

    Under each count, the outcome's name when ``names`` has it, then its share.
    """
    total = totals.total()
    parts = [
        f'<rect class="grid" x="{SHARE_LEFT}" y="{SHARE_TOP}" width="{SHARE_WIDTH}" '
        f'height="{SHARE_HEIGHT}" rx="3"/>'
    ]
    x = float(SHARE_LEFT)
    column = SHARE_WIDTH / len(ORDER)
    for index, outcome in enumerate(ORDER):
        count = totals[outcome]
        if total and count:
            width = SHARE_WIDTH * count / total
            parts.append(
                f'<rect x="{x:.1f}" y="{SHARE_TOP}" width="{width:.1f}" '
                f'height="{SHARE_HEIGHT}" fill="{COLORS[outcome]}"/>'
            )
            x += width
        left = SHARE_LEFT + index * column
        mark_y = SHARE_TOP + SHARE_HEIGHT + 22
        parts.append(
            f'<circle cx="{left + 6}" cy="{mark_y}" r="5" fill="{COLORS[outcome]}"/>'
        )
        parts.append(
            _text(
                left + 18,
                mark_y + COUNT_FONT_SIZE / 3,
                str(count),
                size=COUNT_FONT_SIZE,
            )
        )
        line_y = mark_y + 24
        if name := names.get(outcome):
            parts.append(_fitted_text(left + 18, line_y, name, NAME_ROOM))
            line_y += FONT_SIZE + 3
        if total:
            share = f"{round(100 * count / total)}%"
            parts.append(_text(left + 18, line_y, share))
    return parts


def _periods(
    by_hour: Counter[tuple[int, str]], color: str, period: int
) -> Sequence[str]:
    """Draw the day split into periods of hours, in order: each its count and span.

    The periods start at midnight, ``period`` hours each, the last ending at 24; one
    without any detection says 0. They fill rows of at most PERIOD_COLUMNS, as even
    as they can be, centred on the clock; a count too wide for its column is smaller.
    """
    by_period: Counter[int] = Counter()
    for hour in range(HOURS_A_DAY):
        by_period[hour - hour % period] += by_hour[hour, color]
    starts = range(0, HOURS_A_DAY, period)
    rows = math.ceil(len(starts) / PERIOD_COLUMNS)
    columns = math.ceil(len(starts) / rows)
    column = SHARE_WIDTH / columns
    first_y = CLOCK_Y - PERIOD_MIDDLE - (rows - 1) * PERIOD_ROW_HEIGHT / 2
    parts: list[str] = []
    for index, start in enumerate(starts):
        row, place = divmod(index, columns)
        left = SHARE_LEFT + place * column
        mark_y = first_y + row * PERIOD_ROW_HEIGHT
        written = str(by_period[start])
        size = min(
            COUNT_FONT_SIZE, int((column - COUNT_ROOM) / (DIGIT_WIDTH * len(written)))
        )
        # The last period ends at 24, not 0: it reads as the end of the day
        end = start + period
        parts.append(f'<circle cx="{left + 6}" cy="{mark_y:g}" r="5" fill="{color}"/>')
        parts.append(_text(left + 18, mark_y + size / 3, written, size=size))
        parts.append(_text(left + 18, mark_y + 24, f"{start}{SPAN}{end}"))
    return parts


def _open() -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" font-family="sans-serif" '
        f'font-size="{FONT_SIZE}"><style>{STYLE}</style>'
    )


def _radius(count: float, busiest: int) -> float:
    """Return the radius that gives a slice an area that grows with its count."""
    share = count / busiest
    return math.sqrt(CLOCK_HOLE**2 + (CLOCK_RADIUS**2 - CLOCK_HOLE**2) * share)


def _angle(hour: float) -> float:
    """Return the angle of a moment of the day, in radians: midnight up, clockwise."""
    return math.radians(hour * 15 - 90)


def _point(angle: float, radius: float) -> tuple[float, float]:
    return CLOCK_X + radius * math.cos(angle), CLOCK_Y + radius * math.sin(angle)


def _slice(hour: int, inner: float, outer: float, color: str) -> str:
    """Draw a ring sector: the visits of an hour, between two radii."""
    gap = math.radians(HOUR_GAP / 2)
    start, end = _angle(hour) + gap, _angle(hour + 1) - gap
    x1, y1 = _point(start, outer)
    x2, y2 = _point(end, outer)
    x3, y3 = _point(end, inner)
    x4, y4 = _point(start, inner)
    return (
        f'<path d="M{x1:.1f},{y1:.1f}A{outer:.1f},{outer:.1f} 0 0 1 {x2:.1f},{y2:.1f}'
        f"L{x3:.1f},{y3:.1f}A{inner:.1f},{inner:.1f} 0 0 0 {x4:.1f},{y4:.1f}Z"
        f'" fill="{color}"/>'
    )


def _line(x1: float, y1: float, x2: float, y2: float) -> str:
    return (
        f'<line class="grid" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
    )


def _text(
    x: float, y: float, content: str, anchor: str = "start", size: int | None = None
) -> str:
    font = f' font-size="{size}"' if size else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{font}>'
        f"{escape(content)}</text>"
    )


def _fitted_text(x: float, y: float, content: str, room: float) -> str:
    """Write a text that takes at most ``room``: a longer one is pressed to fit."""
    if _width(content) <= room:
        return _text(x, y, content)
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" textLength="{room}" '
        f'lengthAdjust="spacingAndGlyphs">{escape(content)}</text>'
    )


def _width(content: str) -> float:
    """Return about how wide a text is at the font size of the charts."""
    ems = sum(
        WIDE_GLYPH_WIDTH
        if unicodedata.east_asian_width(character) in {"W", "F"}
        else GLYPH_WIDTH
        for character in content
    )
    return ems * FONT_SIZE
