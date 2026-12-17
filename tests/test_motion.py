"""The motion of the door station's camera, from its alert stream; how often, kept."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import MagicMock

from aiohikvision import EventSource, EventState
from aiohikvision.isapi.wire.faults import Unsupported
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.image import async_get_image
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.charts import MOTION_COLOR
from custom_components.hikvision_virtual_indoor_station.motion import (
    SAVE_DELAY,
    STORAGE_VERSION,
    storage_key,
)
from custom_components.hikvision_virtual_indoor_station.visits import HISTORY_DAYS

from .conftest import ALL_SHOWN

MOTION = "binary_sensor.door_station_motion"
CONNECTION = "binary_sensor.door_station_event_connection"
EVENTS = "sensor.door_station_motion_events"
BY_HOUR = "image.door_station_motion_by_hour"
THIS_HOUR = "sensor.door_station_motion_this_hour"
TODAY = "sensor.door_station_motion_today"
VMD = EventSource("vmd")
# A morning: the detections fall in the quarter from 9:00 UTC
MORNING = datetime(2026, 11, 27, 9, 7, tzinfo=UTC)


class FakeEvents:
    """The alert stream of a door station, as aiohikvision's EventMonitor has it."""

    def __init__(self, sources: tuple[EventSource, ...]) -> None:
        """Notify these events; closed until a test opens it."""
        self.sources = sources
        self.connected = False
        self.states: dict[EventSource, EventState] = {}
        self.callbacks: dict[EventSource | None, list[Callable[[], object]]] = {}
        self.running = asyncio.Event()
        self.stopped = False

    def state(self, source: EventSource) -> EventState:
        """How an event stands; off until told."""
        return self.states.get(source, EventState())

    def subscribe(
        self, callback: Callable[[], object], source: EventSource | None = None
    ) -> Callable[[], None]:
        """Call back when told; return the function that stops it."""
        self.callbacks.setdefault(source, []).append(callback)
        return lambda: self.callbacks[source].remove(callback)

    async def run(self) -> None:
        """Stay open until cancelled."""
        self.running.set()
        try:
            await asyncio.Event().wait()
        finally:
            self.stopped = True

    def tell(
        self,
        *,
        connected: bool | None = None,
        active: bool | None = None,
        changed: datetime | None = None,
    ) -> None:
        """Change what the stream says, and tell the subscribers."""
        if connected is not None:
            self.connected = connected
        if active is not None:
            self.states[VMD] = EventState(active=active, changed=changed)
        for callback in [*self.callbacks.get(VMD, ()), *self.callbacks.get(None, ())]:
            callback()


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_motion(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """On while the camera sees motion; unavailable while the stream is closed."""
    events = FakeEvents((EventSource("io", 1), VMD))
    door.hik.events = events
    await _set_up(hass, entry)
    await events.running.wait()
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    assert hass.states.get(CONNECTION).state == STATE_OFF
    events.tell(connected=True)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_OFF
    connection = hass.states.get(CONNECTION)
    assert connection.state == STATE_ON
    assert connection.attributes["device_class"] == "connectivity"
    events.tell(active=True)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_ON
    assert hass.states.get(MOTION).attributes["device_class"] == "motion"
    events.tell(connected=False)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    # The stream is closed: its sensor says so (it opens again by itself)
    assert hass.states.get(CONNECTION).state == STATE_OFF
    # The stream ends with the entry
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED
    assert events.stopped


class NoAlertStream(FakeEvents):
    """A door station that lists no events: the library's monitor has no stream.

    From aiohikvision 0.3 it is given an EventMonitor all the same, whose run() says
    it is not connected, with its fault, and returns at once.
    """

    def __init__(self, sources: tuple[EventSource, ...]) -> None:
        """Notify these events, never connected."""
        super().__init__(sources)
        self.fault: Exception | None = None

    async def run(self) -> None:
        """Tell the subscribers it has no alert stream, and end."""
        self.running.set()
        self.fault = Unsupported("no alert stream")
        self.tell(connected=False)
        self.stopped = True


async def test_a_door_station_without_an_alert_stream(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """Its monitor ends at once: set up all the same, motion unavailable."""
    events = NoAlertStream((VMD,))
    door.hik.events = events
    await _set_up(hass, entry)
    await events.running.wait()
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert events.stopped
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    assert hass.states.get(CONNECTION).state == STATE_OFF
    assert hass.states.get(EVENTS) is not None
    # The entry unloads with its monitor already ended
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


@pytest.mark.parametrize(
    "events", [None, FakeEvents((EventSource("io", 1),))], ids=["none", "no motion"]
)
async def test_no_motion_sensor(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    events: FakeEvents | None,
) -> None:
    """Without an alert stream, or one that tells no motion, there is no sensor."""
    door.hik.events = events
    await _set_up(hass, entry)
    assert hass.states.get(MOTION) is None
    assert hass.states.get(CONNECTION) is None
    assert entry.runtime_data.events is None
    # Nor its counter and charts
    for entity_id in (EVENTS, BY_HOUR):
        assert hass.states.get(entity_id) is None


async def drawn(hass: HomeAssistant, entity_id: str) -> str:
    """Return the SVG of a chart from its entity."""
    image = await async_get_image(hass, entity_id)
    assert image.content_type == "image/svg+xml"
    return image.content.decode()


async def detect(hass: HomeAssistant, events: FakeEvents, at: datetime) -> None:
    """Have the camera see motion start at a moment, and stop."""
    events.tell(active=True, changed=at)
    await hass.async_block_till_done()
    events.tell(active=False, changed=at + timedelta(seconds=5))
    await hass.async_block_till_done()


def stored(hass_storage: dict[str, Any], entry: MockConfigEntry) -> dict[str, Any]:
    """Return what the storage of the motion of an entry holds."""
    data: dict[str, Any] = hass_storage[storage_key(entry.entry_id)]["data"]
    return data


async def _with_motion(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> FakeEvents:
    """Set the entry up with an open stream that tells motion."""
    events = FakeEvents((VMD,))
    door.hik.events = events
    await _set_up(hass, entry)
    events.tell(connected=True)
    await hass.async_block_till_done()
    return events


async def test_each_detection_is_counted_drawn_and_kept(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Each time the motion turns on counts once, by the quarter it started in."""
    freezer.move_to(MORNING)
    events = await _with_motion(hass, entry, door)
    assert hass.states.get(EVENTS).state == "0"
    assert "<path" not in await drawn(hass, BY_HOUR)

    events.tell(active=True, changed=MORNING)
    await hass.async_block_till_done()
    # Told again while on, or across a reconnection: the same detection
    events.tell(active=True, changed=MORNING)
    events.tell(connected=False)
    events.tell(connected=True)
    await hass.async_block_till_done()
    assert hass.states.get(EVENTS).state == "1"
    events.tell(active=False)
    await hass.async_block_till_done()
    # Without the moment it started: now
    events.tell(active=True)
    await hass.async_block_till_done()
    assert hass.states.get(EVENTS).state == "2"
    assert hass.states.get(EVENTS).attributes["state_class"] == "total_increasing"

    hours = await drawn(hass, BY_HOUR)
    assert f'fill="{MOTION_COLOR}"' in hours
    assert ">2</text>" in hours  # the detections, in the middle of the clock
    assert hass.states.get(BY_HOUR).state == MORNING.isoformat()  # changed then

    freezer.tick(timedelta(seconds=SAVE_DELAY + 1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert stored(hass_storage, entry) == {
        "quarters": {"2026-11-27T09:00:00+00:00": 2},
        "total": 2,
    }


async def test_the_motion_of_this_hour_and_of_today(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Counted since the hour, and the day, started in Home Assistant's time zone."""
    freezer.move_to(MORNING)
    events = await _with_motion(hass, entry, door)
    assert hass.states.get(THIS_HOUR).state == "0"
    assert hass.states.get(TODAY).state == "0"

    await detect(hass, events, MORNING)
    assert hass.states.get(THIS_HOUR).state == "1"
    assert hass.states.get(TODAY).state == "1"

    # The next hour starts: back to 0 for the hour, not for the day
    next_hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    next_hour += timedelta(hours=1)
    freezer.move_to(next_hour)
    async_fire_time_changed(hass, next_hour)
    await hass.async_block_till_done()
    assert hass.states.get(THIS_HOUR).state == "0"
    assert hass.states.get(TODAY).state == "1"
    await detect(hass, events, dt_util.utcnow())
    assert hass.states.get(THIS_HOUR).state == "1"
    assert hass.states.get(TODAY).state == "2"

    # The next day starts: back to 0 for both
    tomorrow = dt_util.start_of_local_day() + timedelta(days=1)
    freezer.move_to(tomorrow)
    async_fire_time_changed(hass, tomorrow)
    await hass.async_block_till_done()
    assert hass.states.get(THIS_HOUR).state == "0"
    assert hass.states.get(TODAY).state == "0"
    assert hass.states.get(EVENTS).state == "2"  # the counter goes on


async def test_the_periods_follow_the_options(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Periods of 6 hours by default; the options change them, and the chart changes."""
    freezer.move_to(MORNING)
    events = await _with_motion(hass, entry, door)
    await detect(hass, events, MORNING)
    local = MORNING.astimezone(dt_util.get_default_time_zone())
    start = local.hour - local.hour % 6
    assert f">{start}\N{EN DASH}{start + 6}</text>" in await drawn(hass, BY_HOUR)

    freezer.tick(timedelta(minutes=1))
    hass.config_entries.async_update_entry(
        entry, options={**ALL_SHOWN, "motion_period": 12}
    )
    await hass.async_block_till_done()
    assert hass.states.get(BY_HOUR).state != MORNING.isoformat()  # drawn again
    chart = await drawn(hass, BY_HOUR)
    assert ">0\N{EN DASH}12</text>" in chart
    assert ">12\N{EN DASH}24</text>" in chart


async def test_the_motion_is_kept_across_restarts(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """The quarters of the last weeks and the total are read back."""
    freezer.move_to(MORNING)
    old = MORNING - timedelta(days=HISTORY_DAYS + 1)
    hass_storage[storage_key(entry.entry_id)] = {
        "version": STORAGE_VERSION,
        "minor_version": 1,
        "key": storage_key(entry.entry_id),
        "data": {
            "quarters": {
                "2026-11-26T18:15:00+00:00": 3,
                old.isoformat(): 7,
                # Written by a later version: left out
                "yesterday": 1,
                "2026-11-26T19:00:00+00:00": "many",
            },
            "total": 40,
        },
    }
    events = await _with_motion(hass, entry, door)
    assert hass.states.get(EVENTS).state == "40"
    log = entry.runtime_data.motion_log
    assert dict(log.recent()) == {datetime(2026, 11, 26, 18, 15, tzinfo=UTC): 3}

    # Written as the entry unloads, not SAVE_DELAY later
    await detect(hass, events, MORNING)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert stored(hass_storage, entry)["total"] == 41


async def test_a_door_station_without_detections_writes_none(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Unloading writes the motion only when some came."""
    await _with_motion(hass, entry, door)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert storage_key(entry.entry_id) not in hass_storage


async def test_old_motion_leaves_the_charts(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A quiet street's detections grow older than HISTORY_DAYS and are left out."""
    freezer.move_to(MORNING)
    events = await _with_motion(hass, entry, door)
    await detect(hass, events, MORNING)
    log = entry.runtime_data.motion_log
    assert log.latest() == MORNING.replace(minute=0)
    freezer.tick(timedelta(days=HISTORY_DAYS, minutes=15))
    assert not log.recent()
    assert log.latest() is None
    assert log.total == 1


async def test_a_removed_door_station_forgets_its_motion(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Removing the door station removes its motion, at once."""
    freezer.move_to(MORNING)
    events = await _with_motion(hass, entry, door)
    await detect(hass, events, MORNING)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    freezer.tick(timedelta(seconds=SAVE_DELAY + 1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert storage_key(entry.entry_id) not in hass_storage
