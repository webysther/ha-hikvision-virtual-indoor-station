"""A door station that rings its VoIP line late: the issue and its fix."""

from __future__ import annotations

from unittest.mock import MagicMock

from aiohikvision.isapi.wire.faults import Unreachable
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SETTINGS_INTERVAL,
)
from custom_components.hikvision_virtual_indoor_station.repairs import (
    VoipNotFirstRepairFlow,
    async_create_fix_flow,
)

NAME = {"name": "Door Station"}


async def fix(hass: HomeAssistant, loaded: MockConfigEntry) -> VoipNotFirstRepairFlow:
    """Open the fix of the door station's issue, as the repairs dashboard does."""
    issue_id = f"voip_not_first_{loaded.entry_id}"
    flow = await async_create_fix_flow(hass, issue_id, {"entry_id": loaded.entry_id})
    assert isinstance(flow, VoipNotFirstRepairFlow)
    flow.hass = hass
    flow.handler = DOMAIN
    flow.issue_id = issue_id
    return flow


async def read_settings(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Let the settings be read again."""
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_ringing_home_assistant_first(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    door: MagicMock,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Behind another target, an issue whose fix rings the VoIP line first."""
    station = loaded.runtime_data
    assert issue_registry.async_get_issue(DOMAIN, station.priority_issue_id) is None

    door.read_voip_first.return_value = False
    await read_settings(hass, freezer)
    issue = issue_registry.async_get_issue(DOMAIN, station.priority_issue_id)
    assert issue is not None
    assert issue.is_fixable
    assert issue.translation_key == "voip_not_first"
    assert issue.translation_placeholders == NAME
    assert issue.data == {"entry_id": loaded.entry_id}

    flow = await fix(hass, loaded)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "confirm"
    assert result["description_placeholders"] == NAME
    door.ring_voip_first.assert_not_called()

    async def ring_first() -> None:
        door.read_voip_first.return_value = True

    door.ring_voip_first.side_effect = ring_first
    result = await flow.async_step_confirm({})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    door.ring_voip_first.assert_awaited_once()
    # The settings are read again at once: the issue goes
    assert issue_registry.async_get_issue(DOMAIN, station.priority_issue_id) is None


async def test_a_door_that_does_not_take_the_change(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A write that fails keeps the form, with an error."""
    door.read_voip_first.return_value = False
    await read_settings(hass, freezer)
    door.ring_voip_first.side_effect = Unreachable("refused")
    flow = await fix(hass, loaded)
    result = await flow.async_step_confirm({})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "not_changed"}


@pytest.mark.parametrize(
    ("first", "reason"),
    [
        (True, "already_first"),
        (None, "no_voip_priority"),
        (Unreachable("x"), "cannot_connect"),
    ],
)
async def test_what_needs_no_fix_or_cannot_have_it(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    door: MagicMock,
    first: bool | None | Exception,
    reason: str,
) -> None:
    """Already first, no priority calls the line, or the door station is away."""
    door.read_voip_first.side_effect = first if isinstance(first, Exception) else None
    door.read_voip_first.return_value = first
    flow = await fix(hass, loaded)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    door.ring_voip_first.assert_not_called()


async def test_a_door_station_not_set_up(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Unloaded, the fix stops."""
    assert await hass.config_entries.async_unload(loaded.entry_id)
    flow = await fix(hass, loaded)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "not_loaded"


async def test_the_issue_goes_with_the_door_station(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    door: MagicMock,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Unloading removes the issue; a door station that does not say has none."""
    station = loaded.runtime_data
    door.read_voip_first.return_value = False
    await read_settings(hass, freezer)
    assert issue_registry.async_get_issue(DOMAIN, station.priority_issue_id)
    door.read_voip_first.return_value = None
    await read_settings(hass, freezer)
    assert issue_registry.async_get_issue(DOMAIN, station.priority_issue_id) is None
    door.read_voip_first.return_value = False
    await read_settings(hass, freezer)
    assert await hass.config_entries.async_unload(loaded.entry_id)
    assert issue_registry.async_get_issue(DOMAIN, station.priority_issue_id) is None
