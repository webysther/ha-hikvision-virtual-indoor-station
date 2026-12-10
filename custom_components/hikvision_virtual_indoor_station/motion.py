"""The motion a door station's camera saw: how often it started, kept for the charts.

Each time its motion sensor turns on is a detection. A busy street brings hundreds a
day, so they are kept as counts by quarter of an hour (UTC), not one by one: every time
zone is a whole number of quarters away from UTC, so a quarter falls in one hour of
any of them. The quarters of the last HISTORY_DAYS are kept in the storage of Home
Assistant, with a count of every detection ever, which the counter reads.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from types import MappingProxyType
from typing import Final, TypedDict

from aiohikvision import EventMonitor, EventSource
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .visits import HISTORY_DAYS

STORAGE_VERSION: Final = 1
# Seconds before the detections are written: once for a burst of them.
SAVE_DELAY: Final = 60
QUARTER: Final = timedelta(minutes=15)
"""The span the detections are counted by: a divisor of every UTC offset."""


class StoredMotion(TypedDict):
    """What the storage of a door station's motion holds."""

    quarters: dict[str, int]
    total: int


def storage_key(entry_id: str) -> str:
    """Return the name of the storage of the motion of an entry."""
    return f"{DOMAIN}.{entry_id}.motion"


def quarter_of(moment: datetime) -> datetime:
    """Return the quarter of an hour a moment falls in, in UTC."""
    moment = dt_util.as_utc(moment)
    return moment.replace(
        minute=moment.minute - moment.minute % 15, second=0, microsecond=0
    )


def _oldest() -> datetime:
    """Return the oldest quarter kept."""
    return quarter_of(dt_util.utcnow() - timedelta(days=HISTORY_DAYS))


class MotionLog:
    """The detections of a door station's camera by quarter of an hour, and in all."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        """Create the log; async_load reads what was kept."""
        self._store: Store[StoredMotion] = Store(
            hass, STORAGE_VERSION, storage_key(entry_id), private=True
        )
        self._quarters: dict[datetime, int] = {}
        self._total = 0
        self._active = False
        self._unsaved = False
        self._listeners: list[Callable[[], None]] = []

    async def async_load(self) -> None:
        """Read the detections kept, dropping those older than HISTORY_DAYS."""
        stored = await self._store.async_load()
        if stored is None:
            return
        for written, count in stored.get("quarters", {}).items():
            moment = dt_util.parse_datetime(written)
            if moment is not None and isinstance(count, int):
                self._quarters[quarter_of(moment)] = count
        self._total = stored.get("total", 0)
        self._prune()

    def since(self, start: datetime) -> int:
        """Return how many detections came from a time on: an hour or a day began."""
        return sum(
            count for quarter, count in self.recent().items() if quarter >= start
        )

    def recent(self) -> Mapping[datetime, int]:
        """Return the detections of each quarter of the last HISTORY_DAYS (UTC).

        Those that grew older since the last detection are left out: a quiet street
        adds none for days.
        """
        oldest = _oldest()
        return MappingProxyType(
            {
                quarter: count
                for quarter, count in self._quarters.items()
                if quarter >= oldest
            }
        )

    def latest(self) -> datetime | None:
        """Return the quarter of the last detection kept; None without any."""
        return max(self.recent(), default=None)

    @property
    def total(self) -> int:
        """Return how many detections ever started."""
        return self._total

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call a listener when a detection is added; return what removes it."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def async_follow(
        self, events: EventMonitor, source: EventSource
    ) -> Callable[[], None]:
        """Add a detection each time the motion turns on; return what stops it.

        The stream calls back when it connects or drops too: only a change from off
        to on counts, so motion still on across a reconnection counts once.
        """
        self._active = events.state(source).active

        @callback
        def changed() -> None:
            state = events.state(source)
            if state.active and not self._active:
                self.add(state.changed or dt_util.utcnow())
            self._active = state.active

        return events.subscribe(changed, source)

    @callback
    def add(self, moment: datetime) -> None:
        """Add a detection at a moment, keep it, and tell the listeners."""
        quarter = quarter_of(moment)
        self._quarters[quarter] = self._quarters.get(quarter, 0) + 1
        self._total += 1
        self._prune()
        self._unsaved = True
        self._store.async_delay_save(self._stored, SAVE_DELAY)
        for listener in list(self._listeners):
            listener()

    async def async_flush(self) -> None:
        """Write the detections now, not SAVE_DELAY later: the entry unloads.

        Only when one came since they were read: a door station without motion keeps
        no storage.
        """
        if self._unsaved:
            self._unsaved = False
            await self._store.async_save(self._stored())

    async def async_remove(self) -> None:
        """Forget the detections: the door station is removed."""
        await self._store.async_remove()

    def _prune(self) -> None:
        oldest = _oldest()
        self._quarters = {
            quarter: count
            for quarter, count in sorted(self._quarters.items())
            if quarter >= oldest
        }

    def _stored(self) -> StoredMotion:
        return {
            "quarters": {
                quarter.isoformat(): count for quarter, count in self._quarters.items()
            },
            "total": self._total,
        }
