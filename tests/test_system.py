"""The camera's overlays, the I-frame interval of its streams, and its clock."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

from aiohikvision import Clock, Setting, SettingCapability, SettingValue
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.number import ATTR_VALUE, SERVICE_SET_VALUE
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SETTINGS_INTERVAL,
)

# A DS-KD8003 (V3.7.3): the date and its name over its picture; both streams send a
# whole picture every 60 frames, of 1 to 400; a third stream it does not name
SETTINGS = (
    Setting("date_overlay", "1", SettingCapability("date_overlay")),
    Setting("name_overlay", "1", SettingCapability("name_overlay")),
    *(
        Setting(
            "keyframe_interval", stream, SettingCapability("x", minimum=1, maximum=400)
        )
        for stream in ("101", "102", "103")
    ),
)
VALUES = {
    ("date_overlay", "1"): SettingValue("DateTimeOverlay/enabled", "true"),
    ("name_overlay", "1"): SettingValue("channelNameOverlay/enabled", "true"),
    ("keyframe_interval", "101"): SettingValue("Video/GovLength", "60"),
    ("keyframe_interval", "102"): SettingValue("Video/GovLength", "60"),
}
DATE = "switch.door_station_date_on_video"
NAME = "switch.door_station_name_on_video"
MAIN = "number.door_station_main_stream_i_frame_interval"
SUB = "number.door_station_sub_stream_i_frame_interval"
CLOCK = "sensor.door_station_clock_offset"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _enable(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    *entity_ids: str,
) -> None:
    """Enable entities that start disabled, and load them."""
    for entity_id in entity_ids:
        entity_registry.async_update_entity(entity_id, disabled_by=None)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()


async def test_what_the_camera_writes_and_how_often_it_sends_a_picture(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Off by default; the streams' settings are named after their streams."""
    door.read_settings.return_value = SETTINGS
    door.read_setting_values.return_value = dict(VALUES)
    await _set_up(hass, entry)
    for entity_id, key in (
        (DATE, "date_overlay"),
        (NAME, "name_overlay"),
        (MAIN, "keyframe_interval_101"),
        (SUB, "keyframe_interval_102"),
    ):
        registered = entity_registry.async_get(entity_id)
        assert registered is not None
        assert registered.unique_id.endswith(f"_{key}")
        assert registered.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    # A stream this integration does not name is no entity
    assert not [
        found
        for found in er.async_entries_for_config_entry(entity_registry, entry.entry_id)
        if found.unique_id.endswith("_keyframe_interval_103")
    ]

    await _enable(hass, entity_registry, entry, DATE, NAME, MAIN)
    assert hass.states.get(DATE).state == STATE_ON
    assert hass.states.get(NAME).state == STATE_ON
    main = hass.states.get(MAIN)
    assert main.state == "60.0"
    assert main.attributes["unit_of_measurement"] == "frames"
    assert main.attributes["mode"] == "box"
    assert (main.attributes["min"], main.attributes["max"]) == (1, 400)

    await hass.services.async_call(
        "switch", SERVICE_TURN_OFF, {ATTR_ENTITY_ID: NAME}, blocking=True
    )
    written, value = door.write_setting.await_args.args
    assert (written.ref, value) == (("name_overlay", "1"), False)
    await hass.services.async_call(
        "number",
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: MAIN, ATTR_VALUE: 30},
        blocking=True,
    )
    written, value = door.write_setting.await_args.args
    assert (written.ref, value) == (("keyframe_interval", "101"), 30)


async def test_its_clock(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    issue_registry: ir.IssueRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """How far its clock is from Home Assistant's; minutes off is a repair issue."""
    freezer.move_to(NOW)
    door.read_clock.return_value = Clock("ntp", NOW + timedelta(seconds=2), None)
    await _set_up(hass, entry)
    entity_registry = er.async_get(hass)
    issue_id = f"clock_off_{entry.entry_id}"
    assert entity_registry.async_get(CLOCK).disabled_by is (
        er.RegistryEntryDisabler.INTEGRATION
    )
    await _enable(hass, entity_registry, entry, CLOCK)
    clock = hass.states.get(CLOCK)
    assert clock.state == "2"
    assert clock.attributes["unit_of_measurement"] == "s"
    assert issue_registry.async_get_issue(DOMAIN, issue_id) is None

    # Set by hand and left behind: twelve minutes, read with the settings
    behind = NOW + SETTINGS_INTERVAL - timedelta(minutes=12)
    door.read_clock.return_value = Clock("manual", behind, None)
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(CLOCK).state == "-720"
    issue = issue_registry.async_get_issue(DOMAIN, issue_id)
    assert issue is not None
    assert issue.translation_key == "clock_off"
    assert issue.translation_placeholders == {"name": "Door Station", "minutes": "12"}

    # Its time no longer told: unknown, and no issue
    door.read_clock.return_value = Clock("manual", None, None)
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(CLOCK).state == STATE_UNAVAILABLE
    assert issue_registry.async_get_issue(DOMAIN, issue_id) is None

    # Wrong again, then unloaded: the issue goes with the entry
    door.read_clock.return_value = Clock("manual", NOW, None)
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert issue_registry.async_get_issue(DOMAIN, issue_id) is not None
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert issue_registry.async_get_issue(DOMAIN, issue_id) is None


async def test_a_door_station_that_does_not_tell_its_time(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """No clock, no clock sensor."""
    await _set_up(hass, entry)
    assert hass.states.get(CLOCK) is None
    assert hass.states.get("sensor.door_station_video_sessions") is not None
    assert hass.states.get(DATE) is None
