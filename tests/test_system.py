"""The camera's overlays, the video and sound of its streams, its clock, a restart."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

from aiohikvision import Clock, HikvisionError, Setting, SettingCapability, SettingValue
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.button import DOMAIN as BUTTON_DOMAIN, SERVICE_PRESS
from homeassistant.components.number import ATTR_VALUE, SERVICE_SET_VALUE
from homeassistant.components.select import ATTR_OPTION, SERVICE_SELECT_OPTION
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er, issue_registry as ir
import pytest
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
# A DS-KD8003 (V3.7.3): its main stream in H.264, 1920x1080 at 30 pictures a second,
# a variable bitrate at the highest quality up to 4096 kbit/s, its sound in G.711 µ-law
STREAM_SETTINGS = (
    Setting("video_codec", "101", SettingCapability("x", ("H.264", "MJPEG", "H.265"))),
    Setting("resolution", "101", SettingCapability("x", ("1920x1080", "1280x720"))),
    Setting("frame_rate", "101", SettingCapability("x", ("15", "30"))),
    Setting("bitrate_control", "101", SettingCapability("x", ("VBR", "CBR"))),
    Setting(
        "video_quality",
        "101",
        SettingCapability("x", ("1", "20", "40", "60", "80", "100")),
    ),
    Setting("max_bitrate", "101", SettingCapability("x", minimum=2048, maximum=8192)),
    Setting("audio_codec", "101", SettingCapability("x", ("G.711ulaw", "G.711alaw"))),
)
STREAM_VALUES = {
    ("video_codec", "101"): SettingValue("Video/videoCodecType", "H.264"),
    ("resolution", "101"): SettingValue("Video/videoResolutionWidth", "1920x1080"),
    ("frame_rate", "101"): SettingValue("Video/maxFrameRate", "30"),
    ("bitrate_control", "101"): SettingValue("Video/videoQualityControlType", "VBR"),
    ("video_quality", "101"): SettingValue("Video/fixedQuality", "100"),
    ("max_bitrate", "101"): SettingValue("Video/vbrUpperCap", "4096"),
    ("audio_codec", "101"): SettingValue("Audio/audioCompressionType", "G.711ulaw"),
}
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


async def test_the_video_and_sound_of_its_streams(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Shown by default, named after their stream; the bitrate in kbit/s."""
    door.read_settings.return_value = STREAM_SETTINGS
    door.read_setting_values.return_value = dict(STREAM_VALUES)
    await _set_up(hass, entry)
    states = {
        entity_id: hass.states.get(f"select.door_station_main_stream_{entity_id}")
        for entity_id in (
            "video_codec",
            "resolution",
            "frame_rate",
            "bitrate_control",
            "video_quality",
            "audio_codec",
        )
    }
    assert {key: state.state for key, state in states.items()} == {
        "video_codec": "H.264",
        "resolution": "1920x1080",
        "frame_rate": "30",
        "bitrate_control": "vbr",
        "video_quality": "100",
        "audio_codec": "G.711ulaw",
    }
    assert states["bitrate_control"].attributes["options"] == ["vbr", "cbr"]
    registered = entity_registry.async_get("select.door_station_main_stream_resolution")
    assert registered is not None
    assert registered.unique_id.endswith("_resolution_101")
    bitrate = hass.states.get("number.door_station_main_stream_maximum_bitrate")
    assert bitrate.state == "4096.0"
    assert bitrate.attributes["unit_of_measurement"] == "kbit/s"
    assert bitrate.attributes["device_class"] == "data_rate"
    assert bitrate.attributes["mode"] == "box"
    assert (bitrate.attributes["min"], bitrate.attributes["max"]) == (2048, 8192)

    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {
            ATTR_ENTITY_ID: "select.door_station_main_stream_bitrate_control",
            ATTR_OPTION: "cbr",
        },
        blocking=True,
    )
    written, value = door.write_setting.await_args.args
    assert (written.ref, value) == (("bitrate_control", "101"), "CBR")
    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {
            ATTR_ENTITY_ID: "select.door_station_main_stream_resolution",
            ATTR_OPTION: "1280x720",
        },
        blocking=True,
    )
    written, value = door.write_setting.await_args.args
    assert (written.ref, value) == (("resolution", "101"), "1280x720")
    assert hass.states.get("select.door_station_main_stream_resolution").state == (
        "1280x720"
    )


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


RESTART = "button.door_station_restart"


async def test_restarting_the_door_station(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Restart is configuration, disabled by default; enabled, it restarts the door."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    registered = entity_registry.async_get(RESTART)
    assert registered is not None
    assert registered.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert registered.entity_category is er.EntityCategory.CONFIG

    entity_registry.async_update_entity(RESTART, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(RESTART).attributes["device_class"] == "restart"
    reboot = door.hik.device.system.reboot = AsyncMock()
    await hass.services.async_call(
        BUTTON_DOMAIN, SERVICE_PRESS, {ATTR_ENTITY_ID: RESTART}, blocking=True
    )
    reboot.assert_awaited_once()

    reboot.side_effect = HikvisionError("refused")
    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(
            BUTTON_DOMAIN, SERVICE_PRESS, {ATTR_ENTITY_ID: RESTART}, blocking=True
        )
    assert raised.value.translation_key == "restart_failed"
