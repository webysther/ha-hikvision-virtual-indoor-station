"""A door station whose options keep its calls (SIP) off: doors and events, no call."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import MagicMock

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er, issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station import sip
from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SIP_UNHEARD_GRACE,
    SUBENTRY_EXTENSION,
)
from custom_components.hikvision_virtual_indoor_station.coordinator import (
    HealthCoordinator,
)
from custom_components.hikvision_virtual_indoor_station.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.hikvision_virtual_indoor_station.groups import (
    CALL_KEYS,
    ENTITY_GROUPS,
)
from custom_components.hikvision_virtual_indoor_station.repairs import (
    async_create_fix_flow,
)

from .conftest import ALL_SHOWN, UNIQUE_ID, FakeCallServer
from .test_options import AIORTC, DEFAULTS, options_step, schema_values

OFF = {**ALL_SHOWN, "sip": False}


@pytest.fixture
async def without_calls(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> MockConfigEntry:
    """Set the door station up with its calls off."""
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options=OFF)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def keys_of(registry: er.EntityRegistry, entry: MockConfigEntry) -> set[str]:
    """Return the keys of the entities a door station has in the registry."""
    return {
        registered.unique_id.removeprefix(f"{UNIQUE_ID}_")
        for registered in er.async_entries_for_config_entry(registry, entry.entry_id)
    }


async def turn_calls(hass: HomeAssistant, entry: MockConfigEntry, *, on: bool) -> None:
    """Turn the calls on or off in the options, as a person does."""
    result = await options_step(hass, entry, "calls")
    assert schema_values(result["data_schema"].schema) == {**DEFAULTS, "sip": not on}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**DEFAULTS, "sip": on}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()


async def test_no_sip_server_and_no_entity_of_a_call(
    hass: HomeAssistant,
    without_calls: MockConfigEntry,
    call_server: type[FakeCallServer],
    entity_registry: er.EntityRegistry,
) -> None:
    """Nothing listens for its calls; its doors, its access and its camera stay."""
    assert call_server.instances == []
    assert sip.DATA_SIP not in hass.data
    keys = keys_of(entity_registry, without_calls)
    assert keys.isdisjoint(CALL_KEYS)
    assert {"open_door_1", "open_door_2", "access", "camera", "model"} <= keys
    assert any("SIP off" in line for line in without_calls.runtime_data.summary())


async def test_the_sip_port_taken_is_no_matter(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    call_server: type[FakeCallServer],
) -> None:
    """Another SIP server may hold the port: the door station loads, and unloads."""
    call_server.fail_start = OSError("in use")
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options=OFF)
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_a_door_not_expected_to_call_has_no_issue(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Unheard, or its VoIP line not first, is nothing to repair; nor is aiortc."""
    door.read_voip_first.return_value = False
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options={**AIORTC, **OFF})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    health: HealthCoordinator = entry.runtime_data.health
    freezer.tick(SIP_UNHEARD_GRACE + timedelta(seconds=61))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert health.last_update_success
    assert not [issue for issue in issue_registry.issues if issue[0] == DOMAIN]


async def test_the_calls_turned_on_and_off(
    hass: HomeAssistant,
    without_calls: MockConfigEntry,
    call_server: type[FakeCallServer],
    entity_registry: er.EntityRegistry,
) -> None:
    """The door station reloads for the change: its calls' entities come and go."""
    await turn_calls(hass, without_calls, on=True)
    assert without_calls.options == {**ALL_SHOWN, **DEFAULTS}
    assert call_server.instances[-1].started
    assert keys_of(entity_registry, without_calls) >= CALL_KEYS
    assert hass.states.get("sensor.door_station_call") is not None

    await turn_calls(hass, without_calls, on=False)
    assert call_server.instances[-1].stopped
    assert sip.DATA_SIP not in hass.data
    assert keys_of(entity_registry, without_calls).isdisjoint(CALL_KEYS)
    assert hass.states.get("sensor.door_station_call") is None


async def test_the_options_without_calls(
    hass: HomeAssistant, without_calls: MockConfigEntry
) -> None:
    """The voicemail is left out; another option changes without a reload."""
    result = await hass.config_entries.options.async_init(without_calls.entry_id)
    assert result["menu_options"] == ["calls", "charts", "card", "entities"]
    station = without_calls.runtime_data
    told = MagicMock()
    station.async_add_listener(told)
    hass.config_entries.async_update_entry(
        without_calls, options={**OFF, "card": {"columns": 3}}
    )
    await hass.async_block_till_done()
    assert without_calls.runtime_data is station
    told.assert_called()


async def test_a_phone_needs_the_calls(
    hass: HomeAssistant, without_calls: MockConfigEntry
) -> None:
    """A phone that would never ring is refused, saying what to turn on."""
    result = await hass.config_entries.subentries.async_init(
        (without_calls.entry_id, SUBENTRY_EXTENSION), context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "sip_off"


async def test_a_fix_left_open(
    hass: HomeAssistant, without_calls: MockConfigEntry, door: MagicMock
) -> None:
    """The fix of a door unheard, open as the calls were turned off, changes nothing."""
    flow = await async_create_fix_flow(
        hass,
        f"door_unheard_{without_calls.entry_id}",
        {"entry_id": without_calls.entry_id},
    )
    flow.hass = hass
    result = await flow.async_step_confirm({})  # type: ignore[attr-defined]  # its fix
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "not_loaded"
    door.point_voip_line.assert_not_called()


async def test_what_the_cards_and_the_diagnostics_are_told(
    hass: HomeAssistant, without_calls: MockConfigEntry
) -> None:
    """The cards know its calls are off; the diagnostics have no SIP to tell."""
    snapshot = without_calls.runtime_data.snapshot()
    assert snapshot["sip"] is False
    assert snapshot["call"] is None
    diagnostics = await async_get_config_entry_diagnostics(hass, without_calls)
    assert diagnostics["sip"] is None
    assert diagnostics["options"]["sip"] is False


def test_the_keys_of_the_calls() -> None:
    """The visits are the calls': their whole group goes with them."""
    assert set(ENTITY_GROUPS["visits"]) < CALL_KEYS
