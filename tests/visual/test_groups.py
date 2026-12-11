"""The pictures of the README: the entities of each group the options show or hide.

Not a comparison: ``pytest -m docs`` writes ``docs/images/groups/<group>.png`` again,
from the door station of the tests (never a real one), each group an entities card of
Home Assistant's frontend.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from datetime import timedelta
from io import BytesIO
import json
from pathlib import Path
from typing import Any, Final
from unittest.mock import MagicMock

from aiohikvision import Clock, EventState, Setting, SettingCapability, SettingValue
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import STORAGE_DIR
from homeassistant.util import dt as dt_util
from PIL import Image
from playwright.async_api import Browser
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station import __file__ as PACKAGE_INIT
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.groups import (
    ENTITY_GROUPS,
    group_of,
)
from custom_components.hikvision_virtual_indoor_station.motion import (
    STORAGE_VERSION as MOTION_VERSION,
    storage_key as motion_key,
)
from custom_components.hikvision_virtual_indoor_station.visits import (
    STORAGE_VERSION as VISITS_VERSION,
    storage_key as visits_key,
)
from tests.conftest import INFO, UNIQUE_ID
from tests.test_motion import VMD, FakeEvents
from tests.test_overview import OVERVIEW
from tests.test_screen import (
    LIMITS,
    MODULE,
    PICTURES,
    PROGRAM,
    SCREEN_SETTINGS,
    SCREEN_VALUES,
    TEXT,
)
from tests.test_settings import SETTINGS, VALUES
from tests.test_system import (
    SETTINGS as OVERLAYS,
    STREAM_SETTINGS,
    STREAM_VALUES,
    VALUES as OVERLAY_VALUES,
)
from tests.visual import opened

pytestmark = pytest.mark.docs

IMAGES: Final = Path(__file__).parents[2] / "docs" / "images" / "groups"
"""Where the README finds the pictures of the groups."""

NAMES: Final = json.loads(
    (Path(PACKAGE_INIT).parent / "strings.json").read_text(encoding="utf-8")
)["selector"]["entity_groups"]["options"]
"""The names of the groups, in English: the titles of their cards."""

CLOCK_AHEAD: Final = timedelta(seconds=2)
"""How far the door station's clock is ahead: NTP keeps it within seconds."""

VISITS: Final = (
    (timedelta(days=5, hours=3), "answered"),
    (timedelta(days=3, hours=1), "missed"),
    (timedelta(days=2, hours=6), "answered"),
    (timedelta(days=1, hours=2), "voicemail"),
    (timedelta(hours=4), "answered"),
    (timedelta(minutes=5), "answered"),
)
"""The visits of the last days: how long ago each rang, and how it ended."""

MOTION_QUARTERS: Final = (
    (timedelta(days=4, hours=2), 6),
    (timedelta(days=2, hours=5), 9),
    (timedelta(days=1), 4),
    (timedelta(hours=3), 7),
    (timedelta(0), 3),
)
"""The motion of the last days: how many quarters of an hour ago, and how much."""

INDOOR_STATION_CARD: Final = {"type": "custom:hikvision-indoor-station-card"}
"""The card the page waits for before it is drawn."""

WIDTH: Final = 500
"""The width of the window: one column of cards, as wide as a section."""

# The settings the other tests leave out, as a DS-KD8003 (V3.7.3) offers them
MORE_SETTINGS: Final = (
    Setting("day_night_sensitivity", "1", SettingCapability("x", minimum=0, maximum=7)),
    *(
        Setting(key, "1", SettingCapability("x", minimum=0, maximum=100))
        for key in ("contrast", "saturation", "sharpness", "wdr_level")
    ),
    Setting("wdr", "1", SettingCapability("x", options=("open", "close", "auto"))),
    Setting("blc", "1", SettingCapability("x")),
    Setting("blc_area", "1", SettingCapability("x", options=("up", "down", "center"))),
    Setting("input_volume", "1", SettingCapability("x", minimum=0, maximum=10)),
    Setting("talk_volume", "1", SettingCapability("x", minimum=0, maximum=10)),
    Setting("message_time", "1", SettingCapability("x", minimum=30, maximum=60)),
)
MORE_VALUES: Final = {
    ("day_night_sensitivity", "1"): SettingValue("x", "4"),
    ("contrast", "1"): SettingValue("x", "50"),
    ("saturation", "1"): SettingValue("x", "50"),
    ("sharpness", "1"): SettingValue("x", "50"),
    ("wdr", "1"): SettingValue("x", "close"),
    ("wdr_level", "1"): SettingValue("x", "50"),
    ("blc", "1"): SettingValue("x", "false"),
    ("blc_area", "1"): SettingValue("x", "center"),
    ("input_volume", "1"): SettingValue("x", "6"),
    ("talk_volume", "1"): SettingValue("x", "8"),
    ("message_time", "1"): SettingValue("x", "30"),
}


@pytest.fixture
def history(hass_storage: dict[str, Any], entry: MockConfigEntry) -> None:
    """Give the door station a few visits and some motion, the last ones this hour."""
    now = dt_util.utcnow()
    visits = [
        {"at": (now - ago).isoformat(), "outcome": outcome} for ago, outcome in VISITS
    ]
    hass_storage[visits_key(entry.entry_id)] = {
        "version": VISITS_VERSION,
        "minor_version": 1,
        "key": visits_key(entry.entry_id),
        "data": {
            "visits": visits,
            "totals": dict(Counter(outcome for _, outcome in VISITS)),
        },
    }
    quarter = now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    quarters = {(quarter - ago).isoformat(): count for ago, count in MOTION_QUARTERS}
    hass_storage[motion_key(entry.entry_id)] = {
        "version": MOTION_VERSION,
        "minor_version": 1,
        "key": motion_key(entry.entry_id),
        "data": {"quarters": quarters, "total": sum(quarters.values())},
    }


@pytest.fixture
def complete(door: MagicMock) -> MagicMock:
    """Mock a door station with every group: its settings, touch screen, home page."""
    door.read_info.return_value = replace(INFO, sub_modules=(MODULE,))
    door.read_settings.return_value = (
        *SETTINGS,
        *OVERLAYS,
        *STREAM_SETTINGS,
        *SCREEN_SETTINGS,
        *MORE_SETTINGS,
    )
    door.read_setting_values.return_value = {
        **VALUES,
        **OVERLAY_VALUES,
        **STREAM_VALUES,
        **SCREEN_VALUES,
        **MORE_VALUES,
    }
    door.read_overview.return_value = OVERVIEW
    # Its clock two seconds ahead of Home Assistant's, set by NTP
    door.read_clock.return_value = Clock("ntp", dt_util.utcnow() + CLOCK_AHEAD, None)
    door.screen.limits.return_value = LIMITS
    door.screen.pictures.return_value = PICTURES
    door.screen.program.return_value = PROGRAM
    door.screen.text.return_value = TEXT
    events = FakeEvents((VMD,))
    events.connected = True
    events.states[VMD] = EventState(active=False)
    door.hik.events = events
    return door


async def test_the_pictures_of_the_groups(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    complete: MagicMock,
    history: None,
    tmp_path: Path,
) -> None:
    """Write the entities card of each group, every entity enabled."""
    # The copy of the picture the touch screen shows, as Home Assistant added it
    hass.config.config_dir = str(tmp_path / "config")
    copies = Path(hass.config.path(STORAGE_DIR, DOMAIN, UNIQUE_ID))
    copies.mkdir(parents=True)
    jpeg = BytesIO()
    Image.new("RGB", (600, 1024), "#56606b").save(jpeg, "JPEG")
    (copies / f"{PROGRAM.pictures[0]}.jpg").write_bytes(jpeg.getvalue())
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    # Every entity enabled, the door station unloaded meanwhile (else the registry
    # would reload it later, while the pictures are taken)
    assert await hass.config_entries.async_unload(entry.entry_id)
    registry = er.async_get(hass)
    for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registered.disabled_by is not None:
            registry.async_update_entity(registered.entity_id, disabled_by=None)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    members: dict[str, list[tuple[int, str]]] = {group: [] for group in ENTITY_GROUPS}
    for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
        key = registered.unique_id.removeprefix(f"{UNIQUE_ID}_")
        if (group := group_of(key)) is not None:
            order = list(ENTITY_GROUPS[group]).index(_base(key))
            members[group].append((order, registered.entity_id))
    assert all(members.values()), [group for group, of in members.items() if not of]
    cards = [
        {
            "type": "entities",
            "title": NAMES[group],
            "show_header_toggle": False,
            "entities": [
                {"entity": entity_id, "name": _name(hass, entity_id)}
                for _, entity_id in sorted(of)
            ],
        }
        for group, of in members.items()
    ]
    # Saved as the dashboard's editor saves it, once the entities exist, in the
    # dashboard the frontend opens (Lovelace's, else the default one)
    dashboards = hass.data[LOVELACE_DATA].dashboards
    view = {"title": "Door", "path": "door", "cards": [*cards, INDOOR_STATION_CARD]}
    await (dashboards.get("lovelace") or dashboards[None]).async_save({"views": [view]})

    IMAGES.mkdir(parents=True, exist_ok=True)
    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, WIDTH
    ) as page:
        await page.screenshot(
            path="/tmp/claude-6661/s/125211835381/scratchpad/page.png", full_page=True
        )
        for index, group in enumerate(members):
            card = page.locator("hui-entities-card").nth(index)
            await card.scroll_into_view_if_needed()
            (IMAGES / f"{group}.png").write_bytes(
                await card.screenshot(animations="disabled", caret="hide")
            )


def _name(hass: HomeAssistant, entity_id: str) -> str:
    """Return an entity's name without its device's, as the device page shows it."""
    state = hass.states.get(entity_id)
    registered = er.async_get(hass).async_get(entity_id)
    assert state is not None, entity_id
    assert registered is not None, entity_id
    assert registered.device_id is not None, entity_id
    device = dr.async_get(hass).async_get(registered.device_id)
    assert device is not None, entity_id
    return str(state.name).removeprefix(f"{device.name} ")


def _base(key: str) -> str:
    """Return a key without its number (a door's, a stream's...)."""
    head, _, tail = key.rpartition("_")
    return head if tail.isdigit() else key
