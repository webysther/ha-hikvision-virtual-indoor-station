"""The fixes of the repair issues.

- A phone that left Home Assistant: remove it from the door station.
- A door station that does not call Home Assistant: point its VoIP line here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from aiohikvision import HikvisionError
from homeassistant.components.repairs import RepairsFlow, RepairsFlowResult
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
import probatio

if TYPE_CHECKING:
    from .station import IndoorStation

# The issue whose fix points the door's VoIP line here (station.py's issue_id).
DOOR_UNHEARD = "door_unheard_"
# How a line without a server is shown: no words to translate
NO_SERVER = "—"


class PhoneGoneRepairFlow(RepairsFlow):
    """Remove a phone, whose app left Home Assistant, from its door station."""

    def __init__(self, entry_id: str, subentry_id: str) -> None:
        """Fix the issue of one phone of a door station."""
        self.entry_id = entry_id
        self.subentry_id = subentry_id

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Ask to remove the phone."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Remove the phone once confirmed; it can be added again with its app."""
        if user_input is not None:
            entry = self.hass.config_entries.async_get_entry(self.entry_id)
            if entry is not None and self.subentry_id in entry.subentries:
                self.hass.config_entries.async_remove_subentry(entry, self.subentry_id)
            return self.async_create_entry(data={})
        issue = ir.async_get(self.hass).async_get_issue(self.handler, self.issue_id)
        return self.async_show_form(
            step_id="confirm",
            data_schema=probatio.Schema({}),
            description_placeholders=issue.translation_placeholders if issue else None,
        )


class DoorUnheardRepairFlow(RepairsFlow):
    """Point the VoIP line of a door station that does not call at Home Assistant."""

    def __init__(self, entry_id: str) -> None:
        """Fix the issue of one door station."""
        self.entry_id = entry_id

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Show what will change in the door station."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Write the VoIP line once confirmed; first say where it registers now."""
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        if entry is None or entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")
        station: IndoorStation = entry.runtime_data
        address, port = station.sip_contact
        placeholders = {"name": entry.title, "address": address, "port": str(port)}
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await station.async_point_voip_line()
            except HikvisionError:
                errors["base"] = "not_pointed"
            else:
                return self.async_create_entry(data={})
        try:
            line = await station.door.read_voip_line()
            p2p = await station.door.read_p2p()
        except HikvisionError:
            return self.async_abort(
                reason="cannot_connect", description_placeholders=placeholders
            )
        if line is None:
            return self.async_abort(
                reason="no_voip_line", description_placeholders=placeholders
            )
        if line.points_at(address, port) and not p2p:
            return self.async_abort(
                reason="already_pointed", description_placeholders=placeholders
            )
        now = f"{line.server}:{line.port}" if line.server else NO_SERVER
        return self.async_show_form(
            step_id="confirm",
            data_schema=probatio.Schema({}),
            errors=errors,
            description_placeholders={**placeholders, "now": now},
        )


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    """Return the fix of an issue: a door station that does not call, or a phone."""
    data = data or {}
    if issue_id.startswith(DOOR_UNHEARD):
        return DoorUnheardRepairFlow(str(data.get("entry_id")))
    return PhoneGoneRepairFlow(str(data.get("entry_id")), str(data.get("subentry_id")))
