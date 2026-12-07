"""The events the door station posts to the entry's webhook, and the issue that asks it.

Its alert stream serves one client at a time: posted to the webhook, its events reach
Home Assistant whoever holds the stream. The door is pointed there only by the fix of a
repair issue, once confirmed.
"""

from __future__ import annotations

from dataclasses import replace
from unittest.mock import MagicMock, patch

from aiohikvision import AlarmServer, EventSource
from aiohikvision.isapi.wire.faults import DeviceRejected, Unreachable, Unsupported
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_WEBHOOK_ID, STATE_OFF, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.core_config import async_process_ha_core_config
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.network import NoURLAvailableError
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator
from yarl import URL

from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SETTINGS_INTERVAL,
)
from custom_components.hikvision_virtual_indoor_station.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.hikvision_virtual_indoor_station.repairs import (
    WebhookNotPointedRepairFlow,
    async_create_fix_flow,
)
from custom_components.hikvision_virtual_indoor_station.station import (
    choose_webhook_slot,
)

from .conftest import ENTRY_DATA, HA_IP, PACKAGE, UNIQUE_ID, WEBHOOK_ID
from .test_motion import VMD, FakeEvents

MOTION = "binary_sensor.door_station_motion"
PATH = f"/api/webhook/{WEBHOOK_ID}"
# Home Assistant on the local network, as the door station reaches it
HA_URL = f"http://{HA_IP}:8123"
# A recorder that posts the door station's events to itself (documentation range)
RECORDER = AlarmServer(1, "192.0.2.30", 80, "/events", "http")
POINTED = AlarmServer(1, HA_IP, 8123, PATH, "http")
MULTIPART = "multipart/mixed; boundary=MIME_boundary"


@pytest.fixture
def events(door: MagicMock) -> FakeEvents:
    """Give the door station events with motion; its single host posts elsewhere."""
    fake = FakeEvents((EventSource("io", 1), VMD))
    fake.events.alarm_servers.return_value = (RECORDER,)
    door.hik.events = fake
    return fake


@pytest.fixture
def without_push(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give the door station's events the monitor of aiohikvision before 0.2.5."""
    monkeypatch.delattr(FakeEvents, "push")


@pytest.fixture
async def internal_url(hass: HomeAssistant) -> None:
    """Give Home Assistant its address on the local network."""
    await async_process_ha_core_config(hass, {"internal_url": HA_URL})


async def set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Set the entry up."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def read_settings(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Let the settings, and the notification hosts with them, be read again."""
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def fix(
    hass: HomeAssistant, entry: MockConfigEntry
) -> WebhookNotPointedRepairFlow:
    """Open the fix of the door station's issue, as the repairs dashboard does."""
    issue_id = f"webhook_not_pointed_{entry.entry_id}"
    flow = await async_create_fix_flow(hass, issue_id, {"entry_id": entry.entry_id})
    assert isinstance(flow, WebhookNotPointedRepairFlow)
    flow.hass = hass
    flow.handler = DOMAIN
    flow.issue_id = issue_id
    return flow


async def test_posted_events_reach_the_event_monitor(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    """Each body goes to the event monitor as posted, and is answered 200."""
    await set_up(hass, entry)
    client = await hass_client_no_auth()
    body = (
        b"--MIME_boundary\r\nContent-Type: application/xml\r\n\r\n"
        b"<EventNotificationAlert/>\r\n--MIME_boundary--\r\n"
    )
    response = await client.post(PATH, data=body, headers={"Content-Type": MULTIPART})
    assert response.status == 200
    assert events.pushed == [(body, MULTIPART)]
    # Unloaded, the webhook is gone: what is posted reaches nothing
    assert await hass.config_entries.async_unload(entry.entry_id)
    response = await client.post(PATH, data=body, headers={"Content-Type": MULTIPART})
    assert response.status == 200
    assert len(events.pushed) == 1


async def test_only_posts_are_heard(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    """The door station posts: another method is refused."""
    await set_up(hass, entry)
    client = await hass_client_no_auth()
    response = await client.put(PATH, data=b"<EventNotificationAlert/>")
    assert response.status == 405
    assert events.pushed == []


async def test_a_body_too_large_is_refused(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    """A body past the cap is no notification; one at the cap is."""
    await set_up(hass, entry)
    client = await hass_client_no_auth()
    with patch(f"{PACKAGE}.WEBHOOK_MAX_BODY", 16):
        response = await client.post(PATH, data=b"x" * 17)
        assert response.status == 413
        assert events.pushed == []
        response = await client.post(
            PATH, data=b"x" * 16, headers={"Content-Type": "application/xml"}
        )
        assert response.status == 200
    assert events.pushed == [(b"x" * 16, "application/xml")]


@pytest.mark.usefixtures("internal_url")
@pytest.mark.usefixtures("without_push")
async def test_a_library_that_takes_no_posts(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    hass_client_no_auth: ClientSessionGenerator,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Before aiohikvision 0.2.5 a monitor has no push: posts left, nothing asked."""
    await set_up(hass, entry)
    client = await hass_client_no_auth()
    response = await client.post(PATH, data=b"<EventNotificationAlert/>")
    assert response.status == 200
    assert events.pushed == []
    station = entry.runtime_data
    assert not station.hears_webhook
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None


@pytest.mark.usefixtures("internal_url")
async def test_a_door_station_without_events(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Without events to follow, what is posted is answered and left; no issue."""
    client = await hass_client_no_auth()
    response = await client.post(PATH, data=b"<EventNotificationAlert/>")
    assert response.status == 200
    station = loaded.runtime_data
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None
    # Nor a fix to point at it
    flow = await fix(hass, loaded)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "no_notification_host"


@pytest.mark.usefixtures("internal_url")
async def test_pointing_the_door_station_at_the_webhook(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Its host posts elsewhere: an issue whose fix, once confirmed, points it here."""
    await set_up(hass, entry)
    station = entry.runtime_data
    issue = issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id)
    assert issue is not None
    assert issue.is_fixable
    assert issue.translation_key == "webhook_not_pointed"
    assert issue.translation_placeholders == {"name": "Door Station"}
    assert issue.data == {"entry_id": entry.entry_id}
    # The alert stream is closed, and the door posts elsewhere: nothing is heard
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE

    flow = await fix(hass, entry)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "confirm"
    # It says which host it takes, where it posts now, and where it will post
    assert result["description_placeholders"] == {
        "name": "Door Station",
        "slot": "1",
        "now": "http://192.0.2.30:80/events",
        "target": HA_URL,
    }
    events.events.set_alarm_server.assert_not_called()

    async def point(server: AlarmServer) -> None:
        events.events.alarm_servers.return_value = (server,)

    events.events.set_alarm_server.side_effect = point
    result = await flow.async_step_confirm({})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    events.events.set_alarm_server.assert_awaited_once_with(POINTED)
    # Read again at once: the issue goes, and the motion sensor hears the webhook
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None
    assert station.webhook_slot == POINTED
    assert hass.states.get(MOTION).state == STATE_OFF
    data = await async_get_config_entry_diagnostics(hass, entry)
    assert data["webhook"] == {"notification_hosts": 1, "posts_here": True, "slot": 1}

    # Pointed elsewhere again on its web page: the issue comes back
    events.events.alarm_servers.return_value = (RECORDER,)
    await read_settings(hass, freezer)
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id)
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    # And goes with the entry
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None


@pytest.mark.usefixtures("internal_url")
async def test_a_door_station_that_does_not_take_the_change(
    hass: HomeAssistant, entry: MockConfigEntry, events: FakeEvents
) -> None:
    """A write that fails, or does not read back, keeps the form with an error."""
    await set_up(hass, entry)
    events.events.set_alarm_server.side_effect = DeviceRejected("HTTP 400", 400)
    flow = await fix(hass, entry)
    result = await flow.async_step_confirm({})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "not_pointed"}


@pytest.mark.usefixtures("internal_url")
@pytest.mark.parametrize(
    ("servers", "reason"),
    [
        ((POINTED,), "already_pointed"),
        ((), "no_notification_host"),
        (Unreachable("timeout"), "cannot_connect"),
    ],
)
async def test_what_needs_no_fix_or_cannot_have_it(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    servers: tuple[AlarmServer, ...] | Exception,
    reason: str,
) -> None:
    """Already pointed, no notification host, or the door station is away."""
    await set_up(hass, entry)
    if isinstance(servers, Exception):
        events.events.alarm_servers.side_effect = servers
    else:
        events.events.alarm_servers.return_value = servers
    flow = await fix(hass, entry)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert result["description_placeholders"] == {"name": "Door Station"}
    events.events.set_alarm_server.assert_not_called()


async def test_without_an_address_of_home_assistant(
    hass: HomeAssistant, entry: MockConfigEntry, events: FakeEvents
) -> None:
    """No address to point at: the fix says so; the path alone tells a pointed host."""
    await set_up(hass, entry)
    station = entry.runtime_data
    with patch(f"{PACKAGE}.station.get_url", side_effect=NoURLAvailableError):
        assert station.webhook_url() is None
        flow = await fix(hass, entry)
        result = await flow.async_step_init()
        assert result["type"] is FlowResultType.ABORT
        assert result["reason"] == "no_url"
        assert station.posts_to_webhook(POINTED, None)
        assert not station.posts_to_webhook(RECORDER, None)


async def test_a_door_station_not_set_up(
    hass: HomeAssistant, entry: MockConfigEntry, events: FakeEvents
) -> None:
    """Unloaded, the fix stops."""
    await set_up(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    flow = await fix(hass, entry)
    result = await flow.async_step_init()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "not_loaded"


@pytest.mark.usefixtures("internal_url")
@pytest.mark.parametrize(
    "fault",
    [Unsupported("404"), DeviceRejected("HTTP 500", 500)],
    ids=["unsupported", "rejected"],
)
async def test_a_door_station_whose_hosts_cannot_be_read(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    fault: Exception,
) -> None:
    """Its hosts cannot be read: no issue, and its settings are still read."""
    issue_registry = ir.async_get(hass)
    events.events.alarm_servers.side_effect = fault
    await set_up(hass, entry)
    station = entry.runtime_data
    assert entry.state is ConfigEntryState.LOADED
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None
    await read_settings(hass, freezer)
    assert station.settings.last_update_success
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None


@pytest.mark.usefixtures("internal_url")
async def test_a_door_station_already_pointed(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    events: FakeEvents,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Pointed at setup: no issue, and motion heard while the stream is held."""
    events.events.alarm_servers.return_value = (RECORDER, replace(POINTED, id=2))
    await set_up(hass, entry)
    station = entry.runtime_data
    assert issue_registry.async_get_issue(DOMAIN, station.webhook_issue_id) is None
    assert station.webhook_slot is not None
    assert station.webhook_slot.id == 2
    assert hass.states.get(MOTION).state == STATE_OFF


def test_choosing_the_host_to_point() -> None:
    """Its own address first, then a free host, then the first."""
    url = URL(HA_URL)
    leftover = AlarmServer(3, HA_IP, 8123, "/api/webhook/gone", "http")
    free = AlarmServer(2, "0.0.0.0", 80, "/", "http")
    empty = AlarmServer(4, None, None, "/", "http")
    assert choose_webhook_slot((RECORDER, free, leftover), url) == leftover
    assert choose_webhook_slot((RECORDER, free), url) == free
    assert choose_webhook_slot((RECORDER, empty), url) == empty
    other = AlarmServer(5, "192.0.2.31", 80, "/", "http")
    assert choose_webhook_slot((other, RECORDER), url) == RECORDER
    # Another port of the same address is another server
    assert (
        choose_webhook_slot((RECORDER, AlarmServer(2, HA_IP, 80, "/", "http")), url)
        == RECORDER
    )


async def test_an_older_entry_gets_its_webhook(
    hass: HomeAssistant, door: MagicMock
) -> None:
    """An entry of 1.1 is given the id of its webhook, a secret of its own."""
    old_entry_data = {
        key: value for key, value in ENTRY_DATA.items() if key != CONF_WEBHOOK_ID
    }
    entry = MockConfigEntry(
        domain=DOMAIN, title="Door Station", unique_id=UNIQUE_ID, data=old_entry_data
    )
    await set_up(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert entry.minor_version == 2
    webhook_id = entry.data[CONF_WEBHOOK_ID]
    assert len(webhook_id) == 64
    assert webhook_id != WEBHOOK_ID
    assert {k: v for k, v in entry.data.items() if k != CONF_WEBHOOK_ID} == (
        old_entry_data
    )


async def test_an_entry_of_a_later_minor_version_is_read(
    hass: HomeAssistant, door: MagicMock
) -> None:
    """A later minor version reads as this one: it is left as it is."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        minor_version=3,
    )
    await set_up(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert entry.minor_version == 3
    assert entry.data[CONF_WEBHOOK_ID] == WEBHOOK_ID


async def test_an_entry_of_a_later_version_is_not_read(
    hass: HomeAssistant, door: MagicMock
) -> None:
    """An entry a later version of the integration wrote cannot be read back."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        version=2,
    )
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.MIGRATION_ERROR


async def test_removing_the_door_station_frees_its_host(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    events: FakeEvents,
) -> None:
    """Its host that posts to the webhook goes back to unused; the others stay."""
    pointed = AlarmServer(2, HA_IP, 8123, PATH, "http")
    events.events.alarm_servers.return_value = (RECORDER, pointed)
    await set_up(hass, entry)
    door.hik.close.reset_mock()
    await hass.config_entries.async_remove(entry.entry_id)
    events.events.set_alarm_server.assert_awaited_once_with(
        AlarmServer(2, "0.0.0.0", 80, "/", "http")
    )
    door.hik.close.assert_awaited_once()


async def test_a_door_station_unreachable_when_removed(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    events: FakeEvents,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Unreachable or refusing, it keeps its host: the removal goes on."""
    events.events.alarm_servers.return_value = (POINTED,)
    await set_up(hass, entry)
    events.events.set_alarm_server.side_effect = DeviceRejected("no", 400)
    await hass.config_entries.async_remove(entry.entry_id)
    assert "keeps a notification host posting to its webhook" in caplog.text
    door.hik.close.assert_awaited()
    caplog.clear()
    # Unreachable: nothing to close
    other = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        minor_version=2,
    )
    await set_up(hass, other)
    door.hik.close.reset_mock()
    door.read_info.side_effect = Unreachable("192.0.2.10")
    await hass.config_entries.async_remove(other.entry_id)
    assert "keeps a notification host posting to its webhook" in caplog.text
    door.hik.close.assert_not_awaited()
    assert hass.config_entries.async_entries(DOMAIN) == []


async def test_an_entry_without_a_webhook_is_removed(
    hass: HomeAssistant, door: MagicMock
) -> None:
    """An entry never brought to 1.2 has no webhook: the door station is not reached."""
    data = {key: value for key, value in ENTRY_DATA.items() if key != CONF_WEBHOOK_ID}
    old = MockConfigEntry(domain=DOMAIN, unique_id=UNIQUE_ID, data=data)
    old.add_to_hass(hass)
    await hass.config_entries.async_remove(old.entry_id)
    door.hik.close.assert_not_awaited()
