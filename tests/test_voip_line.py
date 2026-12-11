"""The fix of a door station that does not call: point its VoIP line here."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any
from unittest.mock import MagicMock

from aiohikvision import VoipLine
from aiohikvision.isapi.wire.faults import Unreachable, Unsupported
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.repairs import (
    DoorUnheardRepairFlow,
    async_create_fix_flow,
)

from .conftest import DOOR_IP, HA_IP

# The first line of a door station that registers with another server
ELSEWHERE = VoipLine(1, True, False, "192.0.2.99", 5060, "100", "100", "Door", 60)
# Home Assistant, as the door station reaches it
HERE = {"name": "Door Station", "address": HA_IP, "port": "5060"}


async def unheard(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, minutes: int
) -> None:
    """Let the door station go unheard for a while."""
    for _ in range(minutes):
        freezer.tick(timedelta(seconds=61))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()


async def fix(
    hass: HomeAssistant, loaded: MockConfigEntry, issue: ir.IssueEntry | None = None
) -> DoorUnheardRepairFlow:
    """Open the fix of the door station's issue, as the repairs dashboard does."""
    issue_id = f"door_unheard_{loaded.entry_id}"
    data = issue.data if issue is not None else {"entry_id": loaded.entry_id}
    flow = await async_create_fix_flow(hass, issue_id, data)
    assert isinstance(flow, DoorUnheardRepairFlow)
    flow.hass = hass
    flow.handler = DOMAIN
    flow.issue_id = issue_id
    return flow


async def test_pointing_the_door_at_home_assistant(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    door: MagicMock,
    issue_registry: ir.IssueRegistry,
) -> None:
    """The issue's fix shows where the line registers, then points it here."""
    station = loaded.runtime_data
    await unheard(hass, freezer, 11)
    issue = issue_registry.async_get_issue(DOMAIN, station.issue_id)
    assert issue is not None
    assert issue.is_fixable
    assert issue.data == {"entry_id": loaded.entry_id}

    door.read_voip_line.return_value = ELSEWHERE
    door.read_p2p.return_value = False
    flow = await fix(hass, loaded, issue)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "confirm"
    assert result["errors"] == {}
    assert result["description_placeholders"] == {**HERE, "now": "192.0.2.99:5060"}
    door.point_voip_line.assert_not_called()

    result = await flow.async_step_confirm({})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    door.point_voip_line.assert_awaited_once_with(HA_IP, 5060)
    # The repairs dashboard removes the issue: it comes back only if the door
    # still is not heard once it had time to register
    ir.async_delete_issue(hass, DOMAIN, station.issue_id)
    await unheard(hass, freezer, 10)
    assert issue_registry.async_get_issue(DOMAIN, station.issue_id) is None
    await unheard(hass, freezer, 2)
    assert issue_registry.async_get_issue(DOMAIN, station.issue_id) is not None


async def test_a_door_that_does_not_take_the_change(
    hass: HomeAssistant, loaded: MockConfigEntry, door: MagicMock
) -> None:
    """A refused write shows the form again, with what the line still has."""
    door.read_voip_line.return_value = ELSEWHERE
    door.read_p2p.return_value = False
    door.point_voip_line.side_effect = Unsupported("no standard SIP")
    flow = await fix(hass, loaded)
    result = await flow.async_step_confirm({})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "not_pointed"}
    assert result["description_placeholders"]["now"] == "192.0.2.99:5060"


async def test_a_line_nobody_set_up(
    hass: HomeAssistant, loaded: MockConfigEntry, door: MagicMock
) -> None:
    """A line without a server shows none."""
    door.read_voip_line.return_value = VoipLine(
        1, False, False, "", 5060, "", "", "", 60
    )
    door.read_p2p.return_value = None
    result = await (await fix(hass, loaded)).async_step_init()
    assert result["type"] is FlowResultType.FORM
    assert result["description_placeholders"]["now"] == "—"


async def test_a_line_that_already_points_here(
    hass: HomeAssistant, loaded: MockConfigEntry, door: MagicMock
) -> None:
    """Nothing to change: the issue's cause is elsewhere. With P2P on, there is."""
    door.read_voip_line.return_value = VoipLine(
        1, True, False, HA_IP, 5060, "100", "100", "Door", 60
    )
    door.read_p2p.return_value = False
    result = await (await fix(hass, loaded)).async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_pointed"
    assert result["description_placeholders"] == HERE

    door.read_p2p.return_value = True
    result = await (await fix(hass, loaded)).async_step_init()
    assert result["type"] is FlowResultType.FORM
    assert result["description_placeholders"]["now"] == f"{HA_IP}:5060"


async def test_what_cannot_be_fixed(
    hass: HomeAssistant, loaded: MockConfigEntry, door: MagicMock
) -> None:
    """No VoIP line, no answer, or no door station loaded: the fix stops there."""
    aborted: list[dict[str, Any]] = []
    door.read_voip_line.return_value = None
    door.read_p2p.return_value = None
    aborted.append(await (await fix(hass, loaded)).async_step_init())
    door.read_voip_line.side_effect = Unreachable("192.0.2.10")
    aborted.append(await (await fix(hass, loaded)).async_step_init())
    assert [(result["type"], result["reason"]) for result in aborted] == [
        (FlowResultType.ABORT, "no_voip_line"),
        (FlowResultType.ABORT, "cannot_connect"),
    ]
    assert aborted[1]["description_placeholders"] == HERE

    flow = await fix(hass, loaded)
    assert await hass.config_entries.async_unload(loaded.entry_id)
    result = await flow.async_step_init()
    assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "not_loaded")
    flow = await async_create_fix_flow(hass, "door_unheard_gone", None)
    flow.hass = hass
    result = await flow.async_step_init()
    assert result["reason"] == "not_loaded"


async def test_sip_that_arrives_from_another_address(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """An unheard door, and SIP ignored from elsewhere meanwhile: a router's NAT."""
    station = loaded.runtime_data
    assert station.sip is not None
    # What the server ignored before the door went unheard is not counted
    station.sip.transport.dropped = 4
    await unheard(hass, freezer, 1)
    station.sip.transport.dropped += 6
    caplog.set_level(logging.WARNING)
    await unheard(hass, freezer, 11)
    issue = issue_registry.async_get_issue(DOMAIN, station.elsewhere_issue_id)
    assert issue is not None
    assert not issue.is_fixable
    assert issue.translation_key == "sip_elsewhere"
    assert issue.translation_placeholders == {
        "name": "Door Station",
        "count": "6",
        "door": DOOR_IP,
    }
    # Logged once, while the issue lasts; the line's own issue is there too
    await unheard(hass, freezer, 2)
    assert caplog.text.count("6 SIP datagrams came from addresses") == 1
    assert issue_registry.async_get_issue(DOMAIN, station.issue_id) is not None

    # Heard again: both go, and what was ignored until then is forgotten
    station.heard()
    assert issue_registry.async_get_issue(DOMAIN, station.elsewhere_issue_id) is None
    assert issue_registry.async_get_issue(DOMAIN, station.issue_id) is None


async def test_an_unheard_door_and_nothing_from_elsewhere(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Nothing ignored: only the line's issue, whose fix points it here."""
    station = loaded.runtime_data
    await unheard(hass, freezer, 12)
    assert issue_registry.async_get_issue(DOMAIN, station.issue_id) is not None
    assert issue_registry.async_get_issue(DOMAIN, station.elsewhere_issue_id) is None
    assert await hass.config_entries.async_unload(loaded.entry_id)
