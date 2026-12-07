"""The fixes of the repair issues.

- A phone that left Home Assistant: remove it from the door station.
- A door station that does not call Home Assistant: point its VoIP line here.
- A door station that rings its VoIP line after another target: ring it first.
- A door station that does not post its events to the webhook: point a notification
  host of it here.

Each fix shows what it changes in the door station and writes it only once confirmed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from aiohikvision import HikvisionError
from homeassistant.components.repairs import RepairsFlow, RepairsFlowResult
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
import probatio

from .station import choose_webhook_slot, is_free

if TYPE_CHECKING:
    from aiohikvision import AlarmServer
    from yarl import URL

    from .station import IndoorStation

# The issue whose fix points the door's VoIP line here (station.py's issue_id).
DOOR_UNHEARD = "door_unheard_"
# The issue whose fix rings the VoIP line first (station.py's priority_issue_id).
VOIP_NOT_FIRST = "voip_not_first_"
# The issue whose fix points a notification host here (station.py's webhook_issue_id).
WEBHOOK_NOT_POINTED = "webhook_not_pointed_"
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


class VoipNotFirstRepairFlow(RepairsFlow):
    """Have a door station ring its VoIP line with its first targets."""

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
        """Write the call priorities once confirmed; first check they still need it."""
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        if entry is None or entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")
        station: IndoorStation = entry.runtime_data
        placeholders = {"name": entry.title}
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await station.async_ring_voip_first()
            except HikvisionError:
                errors["base"] = "not_changed"
            else:
                return self.async_create_entry(data={})
        try:
            first = await station.door.read_voip_first()
        except HikvisionError:
            return self.async_abort(
                reason="cannot_connect", description_placeholders=placeholders
            )
        if first is None:
            return self.async_abort(
                reason="no_voip_priority", description_placeholders=placeholders
            )
        if first:
            return self.async_abort(
                reason="already_first", description_placeholders=placeholders
            )
        return self.async_show_form(
            step_id="confirm",
            data_schema=probatio.Schema({}),
            errors=errors,
            description_placeholders=placeholders,
        )


class WebhookNotPointedRepairFlow(RepairsFlow):
    """Have a door station post its events to the entry's webhook."""

    def __init__(self, entry_id: str) -> None:
        """Fix the issue of one door station."""
        self.entry_id = entry_id

    @staticmethod
    async def _slot(station: IndoorStation, url: URL) -> AlarmServer | str:
        """Return the notification host to point here, or why none is to be pointed."""
        if station.events is None:
            return "no_notification_host"
        try:
            servers = await station.events.events.alarm_servers()
        except HikvisionError:
            return "cannot_connect"
        if not servers:
            return "no_notification_host"
        if any(station.posts_to_webhook(server, url) for server in servers):
            return "already_pointed"
        return choose_webhook_slot(servers, url)

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Show what will change in the door station."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Point a notification host here once confirmed; first say which, and where to.

        Its notification hosts are read each time: the slot shown is the slot written.
        """
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        if entry is None or entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")
        station: IndoorStation = entry.runtime_data
        placeholders = {"name": entry.title}
        url = station.webhook_url()
        if url is None:
            return self.async_abort(
                reason="no_url", description_placeholders=placeholders
            )
        slot = await self._slot(station, url)
        if isinstance(slot, str):
            return self.async_abort(reason=slot, description_placeholders=placeholders)
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await station.async_point_webhook(slot, url)
            except HikvisionError:
                errors["base"] = "not_pointed"
            else:
                return self.async_create_entry(data={})
        now = (
            NO_SERVER
            if is_free(slot)
            else f"{slot.protocol}://{slot.host}:{slot.port}{slot.path}"
        )
        return self.async_show_form(
            step_id="confirm",
            data_schema=probatio.Schema({}),
            errors=errors,
            description_placeholders={
                **placeholders,
                "slot": str(slot.id),
                "now": now,
                "target": f"{url.scheme}://{url.host}:{url.port}",
            },
        )


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    """Return the fix of an issue: of a door station, or of a phone.

    Of a door station: its VoIP line, its call priority, or its notification hosts.
    """
    data = data or {}
    if issue_id.startswith(DOOR_UNHEARD):
        return DoorUnheardRepairFlow(str(data.get("entry_id")))
    if issue_id.startswith(VOIP_NOT_FIRST):
        return VoipNotFirstRepairFlow(str(data.get("entry_id")))
    if issue_id.startswith(WEBHOOK_NOT_POINTED):
        return WebhookNotPointedRepairFlow(str(data.get("entry_id")))
    return PhoneGoneRepairFlow(str(data.get("entry_id")), str(data.get("subentry_id")))
