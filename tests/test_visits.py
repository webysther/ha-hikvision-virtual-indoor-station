"""The visits: counted, kept across restarts, and drawn as charts."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any
from unittest.mock import MagicMock
import xml.etree.ElementTree as ET

from aiohikvision import EndReason
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.image import async_get_image
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.hikvision_virtual_indoor_station.charts import COLORS
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.visits import (
    HISTORY_DAYS,
    SAVE_DELAY,
    STORAGE_VERSION,
    Outcome,
    Visit,
    storage_key,
)

from .conftest import ALL_SHOWN, FakeCallServer

VISITS = "sensor.door_station_visits"
ANSWERED = "sensor.door_station_answered_visits"
VOICEMAIL = "sensor.door_station_visits_with_a_message"
MISSED = "sensor.door_station_missed_visits"
REJECTED = "sensor.door_station_rejected_visits"
THIS_HOUR = "sensor.door_station_visits_this_hour"
TODAY = "sensor.door_station_visits_today"
BY_HOUR = "image.door_station_visits_by_hour"


async def chart(hass_client: ClientSessionGenerator, entity_id: str) -> str:
    """Return the SVG of a chart, as a dashboard gets it."""
    client = await hass_client()
    response = await client.get(f"/api/image_proxy/{entity_id}")
    assert response.status == 200
    assert response.content_type == "image/svg+xml"
    return await response.text()


async def drawn(hass: HomeAssistant, entity_id: str) -> str:
    """Return the SVG of a chart from its entity (the clock may move: no session)."""
    image = await async_get_image(hass, entity_id)
    assert image.content_type == "image/svg+xml"
    return image.content.decode()


def drawn_in(svg: str, tag: str) -> set[str]:
    """Return the colours a chart draws its counts in: its slices, or its bars."""
    return {
        fill
        for node in ET.fromstring(svg).iter(f"{{http://www.w3.org/2000/svg}}{tag}")
        if (fill := node.get("fill"))
    }


async def visit(
    hass: HomeAssistant, server: FakeCallServer, call_id: str, outcome: Outcome
) -> None:
    """Have the door ring, and its call end in an outcome."""
    call = server.ring(call_id=call_id)
    if outcome is Outcome.ANSWERED:
        await server.answer(call_id)
        await server.hangup(call_id)
    elif outcome is Outcome.REJECTED:
        await server.reject(call_id)
    else:
        server.end(call, EndReason.CANCELLED)
    await hass.async_block_till_done()


async def saved(hass: HomeAssistant) -> None:
    """Let the visits be written: a while after a visit.

    The clock is not frozen here: a call keeps the monotonic clock it started with,
    which freezegun would move apart from the one of the station.
    """
    later = dt_util.utcnow() + timedelta(seconds=SAVE_DELAY + 1)
    async_fire_time_changed(hass, later)
    await hass.async_block_till_done()


def stored(hass_storage: dict[str, Any], entry: MockConfigEntry) -> dict[str, Any]:
    """Return what the storage of the visits of an entry holds."""
    data: dict[str, Any] = hass_storage[storage_key(entry.entry_id)]["data"]
    return data


async def test_each_visit_is_counted_and_drawn(
    hass: HomeAssistant,
    server: FakeCallServer,
    hass_client: ClientSessionGenerator,
) -> None:
    """A visit counts once its call is over, as answered, rejected or missed.

    The counter of each outcome too: stacked, they are all the visits.
    """
    assert hass.states.get(VISITS).state == "0"
    assert "<path" not in await chart(hass_client, BY_HOUR)

    await visit(hass, server, "call-1", Outcome.ANSWERED)
    await visit(hass, server, "call-2", Outcome.REJECTED)
    await visit(hass, server, "call-3", Outcome.MISSED)
    # A call told again once over is the same visit
    server.end(server.calls["call-3"], EndReason.CANCELLED)
    await hass.async_block_till_done()

    assert hass.states.get(VISITS).state == "3"
    for entity_id, count in ((ANSWERED, "1"), (MISSED, "1"), (REJECTED, "1")):
        state = hass.states.get(entity_id)
        assert state.state == count
        assert state.attributes["state_class"] == "total_increasing"
    assert hass.states.get(VOICEMAIL).state == "0"
    hours = await chart(hass_client, BY_HOUR)
    assert '<path d="' in hours
    for outcome in (Outcome.ANSWERED, Outcome.REJECTED, Outcome.MISSED):
        assert COLORS[outcome] in hours
    assert ">3</text>" in hours  # the number of visits, in the middle of the clock
    # Each outcome named as the doorbell names its events, in Home Assistant's language
    for name in ("Answered", "Message left", "Missed", "Rejected"):
        assert f">{name}</text>" in hours


async def test_the_visits_are_kept_across_restarts(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
    call_server: type[FakeCallServer],
) -> None:
    """The visits of the last weeks and the totals are read back; a new one is kept."""
    now = dt_util.utcnow()
    old = now - timedelta(days=HISTORY_DAYS + 1)
    hass_storage[storage_key(entry.entry_id)] = {
        "version": STORAGE_VERSION,
        "minor_version": 1,
        "key": storage_key(entry.entry_id),
        "data": {
            "visits": [
                {"at": (now - timedelta(days=1)).isoformat(), "outcome": "missed"},
                {"at": old.isoformat(), "outcome": "answered"},
                # Written by a later version: left out
                {"at": "yesterday", "outcome": "answered"},
                {"at": now.isoformat(), "outcome": "visited"},
            ],
            "totals": {"answered": 9, "missed": 5, "visited": 2},
        },
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(VISITS).state == "14"
    # Each outcome counted since the first visit, not since its counter came
    assert hass.states.get(ANSWERED).state == "9"
    assert hass.states.get(MISSED).state == "5"
    assert hass.states.get(REJECTED).state == "0"
    assert len(entry.runtime_data.visits.recent()) == 1

    await visit(hass, call_server.instances[-1], "call-1", Outcome.ANSWERED)
    await saved(hass)
    kept = stored(hass_storage, entry)
    assert [item["outcome"] for item in kept["visits"]] == ["missed", "answered"]
    assert kept["totals"] == {"answered": 10, "missed": 5}


async def test_the_charts_cover_the_days_of_the_options(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    entry: MockConfigEntry,
    door: MagicMock,
    call_server: type[FakeCallServer],
) -> None:
    """The last 4 weeks by default; a quarter once chosen, the clock as the bars."""
    now = dt_util.utcnow()
    hass_storage[storage_key(entry.entry_id)] = {
        "version": STORAGE_VERSION,
        "minor_version": 1,
        "key": storage_key(entry.entry_id),
        "data": {
            "visits": [
                {"at": (now - timedelta(days=40)).isoformat(), "outcome": "answered"},
                {"at": (now - timedelta(days=1)).isoformat(), "outcome": "missed"},
            ],
            "totals": {"answered": 1, "missed": 1},
        },
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    answered = COLORS[Outcome.ANSWERED]
    assert answered not in drawn_in(await drawn(hass, BY_HOUR), "path")
    drawn_at = hass.states.get(BY_HOUR).state

    hass.config_entries.async_update_entry(
        entry, options={**ALL_SHOWN, "chart_days": 84}
    )
    await hass.async_block_till_done()
    assert answered in drawn_in(await drawn(hass, BY_HOUR), "path")
    # A dashboard asks for it again
    assert hass.states.get(BY_HOUR).state != drawn_at


async def test_the_charts_move_on_at_midnight(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A chart is drawn when it is asked for: its first day leaves it at midnight."""
    zone = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 11, 27, 23, 59, 50, tzinfo=zone))
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        entry, options={**ALL_SHOWN, "chart_days": 7}
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    # The first day of the week the clock covers
    rang_at = datetime(2026, 11, 21, 10, 0, tzinfo=zone)
    entry.runtime_data.visits.add(Visit(rang_at, Outcome.ANSWERED))
    assert ">1</text>" in await drawn(hass, BY_HOUR)

    freezer.move_to(datetime(2026, 11, 28, 0, 0, 10, tzinfo=zone))
    assert ">0</text>" in await drawn(hass, BY_HOUR)


async def test_the_charts_of_the_days_leave_the_registry(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    entity_registry: er.EntityRegistry,
) -> None:
    """The images of the days (until 2026.12.9) are gone: the counters' statistics."""
    entry.add_to_hass(hass)
    for key in ("visits_by_day", "motion_by_day"):
        entity_registry.async_get_or_create(
            "image", DOMAIN, f"{entry.unique_id}_{key}", config_entry=entry
        )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    keys = {
        registered.unique_id.removeprefix(f"{entry.unique_id}_")
        for registered in er.async_entries_for_config_entry(
            entity_registry, entry.entry_id
        )
    }
    assert "visits_by_hour" in keys
    assert not keys & {"visits_by_day", "motion_by_day"}


async def test_the_visits_of_this_hour_and_of_today(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Counted since the hour, and the day, started in Home Assistant's time zone."""
    freezer.move_to(
        datetime(2026, 11, 27, 9, 30, tzinfo=dt_util.get_default_time_zone())
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    visits = entry.runtime_data.visits
    assert hass.states.get(THIS_HOUR).state == "0"
    assert hass.states.get(TODAY).state == "0"

    visits.add(Visit(dt_util.utcnow(), Outcome.ANSWERED))
    # One of yesterday, kept for the charts, counts for neither
    visits.add(Visit(dt_util.utcnow() - timedelta(days=1), Outcome.MISSED))
    await hass.async_block_till_done()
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
    visits.add(Visit(dt_util.utcnow(), Outcome.MISSED))
    await hass.async_block_till_done()
    assert hass.states.get(THIS_HOUR).state == "1"
    assert hass.states.get(TODAY).state == "2"

    # The next day starts: back to 0 for both
    tomorrow = dt_util.start_of_local_day() + timedelta(days=1)
    freezer.move_to(tomorrow)
    async_fire_time_changed(hass, tomorrow)
    await hass.async_block_till_done()
    assert hass.states.get(THIS_HOUR).state == "0"
    assert hass.states.get(TODAY).state == "0"
    assert hass.states.get(VISITS).state == "3"  # the counter goes on


async def test_a_reload_right_after_a_visit_keeps_it(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """The visits are written as the entry unloads, not SAVE_DELAY later."""
    await visit(hass, server, "call-1", Outcome.MISSED)
    assert await hass.config_entries.async_reload(loaded.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(VISITS).state == "1"


async def test_a_visit_is_kept_when_the_entry_unloads_during_its_call(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    loaded: MockConfigEntry,
    server: FakeCallServer,
) -> None:
    """The call the unloading ends is still a visit."""
    server.ring()
    assert await hass.config_entries.async_unload(loaded.entry_id)
    assert stored(hass_storage, loaded)["totals"] == {"rejected": 1}


async def test_old_visits_leave_the_charts_without_a_new_one(
    freezer: FrozenDateTimeFactory, hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """A quiet door station's visits grow older than HISTORY_DAYS and are left out."""
    visits = loaded.runtime_data.visits
    visits.add(Visit(dt_util.utcnow(), Outcome.MISSED))
    assert len(visits.recent()) == 1
    freezer.tick(timedelta(days=HISTORY_DAYS, seconds=1))
    assert visits.recent() == ()


async def test_a_removed_door_station_forgets_its_visits_at_once(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    loaded: MockConfigEntry,
    server: FakeCallServer,
) -> None:
    """Removing it right after a visit writes nothing afterwards."""
    await visit(hass, server, "call-1", Outcome.MISSED)
    await hass.config_entries.async_remove(loaded.entry_id)
    await saved(hass)
    assert storage_key(loaded.entry_id) not in hass_storage


async def test_a_removed_door_station_forgets_its_visits(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    loaded: MockConfigEntry,
    server: FakeCallServer,
) -> None:
    """Removing the door station removes its visits."""
    await visit(hass, server, "call-1", Outcome.MISSED)
    await saved(hass)
    assert storage_key(loaded.entry_id) in hass_storage

    await hass.config_entries.async_remove(loaded.entry_id)
    await hass.async_block_till_done()
    assert storage_key(loaded.entry_id) not in hass_storage
