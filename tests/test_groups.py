"""Tests of the groups of entities, which the options show or hide."""

from __future__ import annotations

from unittest.mock import MagicMock

from aiohikvision.services.settings import BY_KEY
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.config_flow import (
    IndoorStationConfigFlow,
)
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.groups import (
    ALWAYS_SHOWN,
    ENTITY_GROUPS,
    group_of,
    shown_groups,
)
from custom_components.hikvision_virtual_indoor_station.setting import (
    SCREEN_SOURCE,
    SETTING_KEYS,
)

from .conftest import ALL_SHOWN, ENTRY_DATA, UNIQUE_ID
from .test_options import options_step, schema_values
from .test_settings import SETTINGS, VALUES

BRIGHTNESS = "number.door_station_brightness"
TALK_TIME = "number.door_station_maximum_call_duration"
CALL = "sensor.door_station_call"
VISITS_TODAY = "sensor.door_station_visits_today"
VISITS_THIS_HOUR = "sensor.door_station_visits_this_hour"
MODEL = "sensor.door_station_model"


@pytest.fixture
def settings(door: MagicMock) -> MagicMock:
    """Mock a door station with settings."""
    door.read_settings.return_value = SETTINGS
    door.read_setting_values.return_value = dict(VALUES)
    return door


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _show(hass: HomeAssistant, entry: MockConfigEntry, groups: list[str]) -> None:
    result = await options_step(hass, entry, "entities")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"groups": groups}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY


def test_every_setting_is_in_a_group() -> None:
    """A setting that is an entity is in a group: it can be hidden.

    But the touch screen's, which the options keep or remove with the screen.
    """
    ungrouped = {
        key
        for setting, key in SETTING_KEYS.items()
        if group_of(key) is None and BY_KEY[setting].source != SCREEN_SOURCE
    }
    assert ungrouped == set()


def test_a_key_is_in_one_group() -> None:
    """No key is in two groups, nor both in a group and always shown."""
    keys = [key for group in ENTITY_GROUPS.values() for key in group]
    assert len(keys) == len(set(keys))
    assert set(keys).isdisjoint(ALWAYS_SHOWN)


@pytest.mark.parametrize(
    ("key", "group"),
    [
        ("brightness", "image"),
        ("open_time_1", "doors"),
        ("hold_open_2", "doors"),
        ("max_bitrate_101", "video"),
        ("call_button_number_1", "call_buttons"),
        ("input_2", "system"),
        ("output_1", "system"),
        ("answered_visits", "visits"),
        ("visits_by_day", None),
        ("call", None),
        ("open_door_1", None),
        ("camera_102", None),
        ("unknown", None),
    ],
)
def test_the_group_of_a_key(key: str, group: str | None) -> None:
    """A numbered key is in its key's group; those always shown are in none."""
    assert group_of(key) == group


def test_only_the_groups_that_exist_are_shown() -> None:
    """The default ones until chosen; a group that no longer exists shows nothing."""
    assert shown_groups({}) == {"status", "system", "visits", "motion_history"}
    assert shown_groups({"shown_groups": []}) == frozenset()
    assert shown_groups({"shown_groups": ["image", "gone"]}) == {"image"}


async def test_every_entity_is_in_a_group_or_always_shown(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """Each entity of the door station is in a group, or is what it is for."""
    await _set_up(hass, entry)
    keys = {
        registered.unique_id.removeprefix(f"{UNIQUE_ID}_")
        for registered in er.async_entries_for_config_entry(
            entity_registry, entry.entry_id
        )
    }

    def always_shown(key: str) -> bool:
        return any(key == base or key.startswith(f"{base}_") for base in ALWAYS_SHOWN)

    assert {k for k in keys if group_of(k) is None and not always_shown(k)} == set()


async def test_the_options_choose_the_groups_shown(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """A group unchecked leaves, with its entities; checked again, they come back.

    The door station reloads for it: the platforms add the entities of the groups
    shown only.
    """
    await _set_up(hass, entry)
    result = await options_step(hass, entry, "entities")
    assert schema_values(result["data_schema"].schema) == {
        "groups": list(ENTITY_GROUPS)
    }
    assert hass.states.get(BRIGHTNESS) is not None

    shown = [group for group in ENTITY_GROUPS if group not in ("image", "status")]
    await _show(hass, entry, shown)

    assert entry.options == {**ALL_SHOWN, "shown_groups": shown}
    # Reloaded: connected again
    assert settings.read_info.call_count == 2
    assert entity_registry.async_get(BRIGHTNESS) is None
    assert hass.states.get(BRIGHTNESS) is None
    # The other groups, and what the door station is for, stay
    assert hass.states.get(TALK_TIME) is not None
    assert hass.states.get(CALL) is not None
    result = await options_step(hass, entry, "entities")
    assert schema_values(result["data_schema"].schema) == {"groups": shown}

    await _show(hass, entry, list(ENTITY_GROUPS))

    assert entry.options == ALL_SHOWN
    assert hass.states.get(BRIGHTNESS) is not None


async def test_the_other_options_do_not_reload(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """Saving the groups as they are, or another step, keeps the door station up."""
    await _set_up(hass, entry)

    await _show(hass, entry, list(ENTITY_GROUPS))

    assert entry.options == ALL_SHOWN
    assert settings.read_info.call_count == 1


async def test_the_default_groups_are_shown(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    settings: MagicMock,
) -> None:
    """A door station set up shows what it is for, its status and system, its history.

    What the dashboard shows beside the card; no setting. The options suggest them.
    """
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        options={"sip": True},
        minor_version=IndoorStationConfigFlow.MINOR_VERSION,
    )
    await _set_up(hass, entry)

    assert entity_registry.async_get(BRIGHTNESS) is None
    assert entity_registry.async_get(TALK_TIME) is None
    assert hass.states.get(CALL) is not None
    for shown in (VISITS_TODAY, VISITS_THIS_HOUR, MODEL):
        assert hass.states.get(shown) is not None, shown
    result = await options_step(hass, entry, "entities")
    assert schema_values(result["data_schema"].schema) == {
        "groups": ["status", "system", "visits", "motion_history"]
    }
