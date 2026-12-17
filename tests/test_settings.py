"""The settings of the door station as entities, its inputs, and how loaded it is."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from unittest.mock import MagicMock

from aiohikvision import (
    DoorStationHealth,
    Input,
    InputUse,
    Setting,
    SettingCapability,
    SettingValue,
)
from aiohikvision.isapi.wire.faults import BadCredentials, DeviceRejected, Unreachable
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.number import ATTR_VALUE, SERVICE_SET_VALUE
from homeassistant.components.select import ATTR_OPTION, SERVICE_SELECT_OPTION
from homeassistant.components.text import SERVICE_SET_VALUE as SERVICE_SET_TEXT
from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    HEALTH_INTERVAL,
    SETTINGS_INTERVAL,
)
from custom_components.hikvision_virtual_indoor_station.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import INFO


def _setting(key: str, channel: str = "1", **capability: object) -> Setting:
    return Setting(key, channel, SettingCapability(key, **capability))


# As a DS-KD8003 (V3.7.3) offers them, with one setting that is no entity
SETTINGS = (
    _setting("day_night", options=("day", "night", "auto", "schedule")),
    _setting("brightness", minimum=0, maximum=100),
    _setting("power_line_frequency", options=("50hz", "60hz")),
    _setting("output_volume", minimum=0, maximum=10),
    _setting("open_time", "1", minimum=1, maximum=255),
    _setting("open_time", "2", minimum=1, maximum=255),
    _setting("door_name", "1", minimum=1, maximum=32),
    _setting("door_name", "2", minimum=1, maximum=32),
    _setting("door_voice_prompt"),
    _setting("door_voice_prompt_type", options=("long", "short", "doorIsOpen")),
    _setting("talk_time", minimum=90, maximum=1800),
    _setting("max_ring_time", minimum=65, maximum=255),
    _setting("voip_ring_time", minimum=30, maximum=120),
    _setting("motion_detection"),
    _setting("motion_sensitivity", minimum=1, maximum=6),
    _setting("call_button_number", minimum=1, maximum=9999),
    _setting("button_backlight", options=("on", "off", "auto", "custom")),
    _setting("white_balance", options=("auto", "manual")),
)
VALUES = {
    ("day_night", "1"): SettingValue("IrcutFilterType", "auto"),
    ("brightness", "1"): SettingValue("brightnessLevel", "50"),
    ("power_line_frequency", "1"): SettingValue("powerLineFrequencyMode", "60hz"),
    ("output_volume", "1"): SettingValue(
        "AudioOutVolumelist/AudioOutVlome/volume", "7"
    ),
    ("open_time", "1"): SettingValue("openDuration", "1"),
    ("open_time", "2"): SettingValue("openDuration", "7"),
    # As the door station's information names them (conftest's INFO)
    ("door_name", "1"): SettingValue("doorName", "Door1"),
    ("door_name", "2"): SettingValue("doorName", "Door2"),
    ("door_voice_prompt", "1"): SettingValue("openDoorVoicePromptEnabled", "true"),
    ("door_voice_prompt_type", "1"): SettingValue(
        "openDoorVoicePromptType", "doorIsOpen"
    ),
    ("talk_time", "1"): SettingValue("talkTime", "600"),
    ("max_ring_time", "1"): SettingValue("maxRingTime", "65"),
    ("voip_ring_time", "1"): SettingValue("timeout", "60"),
    ("motion_detection", "1"): SettingValue("enabled", "true"),
    ("motion_sensitivity", "1"): SettingValue(
        "MotionDetectionLayout/sensitivityLevel", "2"
    ),
    ("call_button_number", "1"): SettingValue("callNumber", "1"),
    ("button_backlight", "1"): SettingValue("backlightMode", "auto"),
    ("white_balance", "1"): SettingValue("WhiteBalanceStyle", "auto"),
}
BRIGHTNESS = "number.door_station_brightness"
SPEAKER = "number.door_station_speaker_volume"
DOOR_1_OPEN = "number.door_station_door_1_open_time"
DAY_NIGHT = "select.door_station_day_night_mode"
PROMPT_TYPE = "select.door_station_door_voice_prompt"
PROMPT = "switch.door_station_voice_prompt_when_a_door_opens"
TALK_TIME = "number.door_station_maximum_call_duration"
DOOR_1_NAME = "text.door_station_door_1_name"
OPEN_DOOR_1 = "button.door_station_open_door_1"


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


async def test_the_settings_are_entities(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """Each setting it offers is a configuration entity, within its range or choices."""
    await _set_up(hass, entry)
    brightness = hass.states.get(BRIGHTNESS)
    assert brightness.state == "50.0"
    assert (brightness.attributes["min"], brightness.attributes["max"]) == (0, 100)
    # A level from 0 to 100 is a percentage; a volume from 0 to 10, steps
    assert brightness.attributes["unit_of_measurement"] == "%"
    assert hass.states.get(SPEAKER).state == "7.0"
    assert "unit_of_measurement" not in hass.states.get(SPEAKER).attributes
    door_1 = hass.states.get(DOOR_1_OPEN)
    assert door_1.state == "1.0"
    assert door_1.attributes["unit_of_measurement"] == "s"
    assert hass.states.get("number.door_station_door_2_open_time").state == "7.0"
    day_night = hass.states.get(DAY_NIGHT)
    assert day_night.state == "auto"
    assert day_night.attributes["options"] == ["day", "night", "auto", "schedule"]
    # The door station's options in lower case: they are the keys of their names
    assert hass.states.get(PROMPT_TYPE).state == "doorisopen"
    assert hass.states.get(PROMPT).state == STATE_ON
    # A setting this integration does not name is no entity
    assert not hass.states.async_entity_ids("select.door_station_white_balance")
    # The settings of the camera that are rarely changed start disabled
    frequency = entity_registry.async_get("select.door_station_power_line_frequency")
    assert frequency.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert entity_registry.async_get(BRIGHTNESS).entity_category == "config"
    # How long a call lasts: seconds, typed in a box, within the door station's range
    talk_time = hass.states.get(TALK_TIME)
    assert talk_time.state == "600.0"
    assert talk_time.attributes["unit_of_measurement"] == "s"
    assert (talk_time.attributes["min"], talk_time.attributes["max"]) == (90, 1800)
    assert talk_time.attributes["mode"] == "box"
    # The ring of an indoor station is not that of a SIP call: it starts disabled
    ring_time = entity_registry.async_get("number.door_station_maximum_ring_duration")
    assert ring_time.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    # How long it rings Home Assistant is: shown, within its call priority's range
    sip_ring = hass.states.get("number.door_station_sip_ring_duration")
    assert sip_ring.state == "60.0"
    assert (sip_ring.attributes["min"], sip_ring.attributes["max"]) == (30, 120)
    # Its motion detection: on, and how sensitive, on a slider
    assert hass.states.get("switch.door_station_motion_detection").state == STATE_ON
    sensitivity = hass.states.get("number.door_station_motion_sensitivity")
    assert sensitivity.state == "2.0"
    assert sensitivity.attributes["mode"] == "slider"
    # When its buttons light up
    backlight = hass.states.get("select.door_station_button_backlight")
    assert backlight.state == "auto"
    assert backlight.attributes["options"] == ["on", "off", "auto", "custom"]
    # The room its one button calls: off by default, not numbered
    button = entity_registry.async_get("number.door_station_call_button_number")
    assert button.unique_id.endswith("_call_button_number_1")
    assert button.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_only_the_settings_that_are_entities_are_read(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A setting the door station offers that is no entity costs no request."""
    await _set_up(hass, entry)
    (read,) = settings.read_setting_values.await_args.args
    assert [setting.key for setting in read] == [
        setting.key for setting in SETTINGS if setting.key != "white_balance"
    ]


async def test_a_level_takes_the_steps_the_door_station_says(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A level whose numbers are 5 apart steps by 5; the others by 1."""
    settings.read_settings.return_value = tuple(
        _setting("brightness", minimum=0, maximum=100, step=5)
        if setting.key == "brightness"
        else setting
        for setting in SETTINGS
    )
    await _set_up(hass, entry)
    assert hass.states.get(BRIGHTNESS).attributes["step"] == 5
    assert hass.states.get(SPEAKER).attributes["step"] == 1


async def test_changing_the_settings(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A change goes to the door station, in its own words, and shows at once."""
    await _set_up(hass, entry)
    by_ref = {setting.ref: setting for setting in SETTINGS}

    await hass.services.async_call(
        "number",
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: BRIGHTNESS, ATTR_VALUE: 70},
        blocking=True,
    )
    settings.write_setting.assert_awaited_with(
        by_ref[("brightness", "1")], 70, current=VALUES[("brightness", "1")]
    )
    assert hass.states.get(BRIGHTNESS).state == "70.0"

    await hass.services.async_call(
        "number",
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: TALK_TIME, ATTR_VALUE: 300},
        blocking=True,
    )
    settings.write_setting.assert_awaited_with(
        by_ref[("talk_time", "1")], 300, current=VALUES[("talk_time", "1")]
    )
    assert hass.states.get(TALK_TIME).state == "300.0"

    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: PROMPT_TYPE, ATTR_OPTION: "short"},
        blocking=True,
    )
    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: PROMPT_TYPE, ATTR_OPTION: "doorisopen"},
        blocking=True,
    )
    # The door station takes its own spelling back
    settings.write_setting.assert_awaited_with(
        by_ref[("door_voice_prompt_type", "1")],
        "doorIsOpen",
        current=SettingValue("openDoorVoicePromptType", "short"),
    )

    await hass.services.async_call(
        "switch", SERVICE_TURN_OFF, {ATTR_ENTITY_ID: PROMPT}, blocking=True
    )
    assert hass.states.get(PROMPT).state == STATE_OFF
    await hass.services.async_call(
        "switch", SERVICE_TURN_ON, {ATTR_ENTITY_ID: PROMPT}, blocking=True
    )
    settings.write_setting.assert_awaited_with(
        by_ref[("door_voice_prompt", "1")],
        True,
        current=SettingValue("openDoorVoicePromptEnabled", "false"),
    )
    assert hass.states.get(PROMPT).state == STATE_ON


async def test_a_change_that_changes_other_settings(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """The settings a change changed with it are read again at once."""
    await _set_up(hass, entry)
    reads = settings.read_setting_values.await_count

    async def write(*_: object, **__: object) -> tuple[str, ...]:
        settings.read_setting_values.return_value = VALUES | {
            ("day_night", "1"): SettingValue("IrcutFilterType", "day"),
        }
        return ("day_night",)

    settings.write_setting.side_effect = write
    await hass.services.async_call(
        "number",
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: BRIGHTNESS, ATTR_VALUE: 70},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert settings.read_setting_values.await_count == reads + 1
    assert hass.states.get(DAY_NIGHT).state == "day"


async def test_a_change_the_door_station_refuses(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """The error says why, and the value stays what the door station has."""
    await _set_up(hass, entry)
    settings.write_setting.side_effect = DeviceRejected("badParameters", 400)
    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(
            "number",
            SERVICE_SET_VALUE,
            {ATTR_ENTITY_ID: SPEAKER, ATTR_VALUE: 9},
            blocking=True,
        )
    assert raised.value.translation_key == "setting_failed"
    assert hass.states.get(SPEAKER).state == "7.0"


async def test_a_setting_without_a_value_yet(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A setting whose value was not read is written under its first element."""
    del settings.read_setting_values.return_value[("brightness", "1")]
    await _set_up(hass, entry)
    assert hass.states.get(BRIGHTNESS).state == STATE_UNAVAILABLE
    station = entry.runtime_data
    setting = next(s for s in SETTINGS if s.key == "brightness")
    await station.async_set_setting(setting, 60)
    settings.write_setting.assert_awaited_with(setting, 60, current=None)
    assert hass.states.get(BRIGHTNESS).state == "60.0"


async def test_values_the_entities_do_not_take(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A level that is no number, a choice it does not offer: their state is unknown."""
    settings.read_setting_values.return_value |= {
        ("brightness", "1"): SettingValue("brightnessLevel", "high"),
        ("day_night", "1"): SettingValue("IrcutFilterType", "eventTrigger"),
    }
    await _set_up(hass, entry)
    assert hass.states.get(BRIGHTNESS).state == STATE_UNKNOWN
    assert hass.states.get(DAY_NIGHT).state == STATE_UNKNOWN


async def test_the_settings_follow_the_door_station(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """Changed on its web page, read again; unavailable while they cannot be read."""
    await _set_up(hass, entry)
    settings.read_setting_values.return_value = {
        **VALUES,
        ("day_night", "1"): SettingValue("IrcutFilterType", "night"),
    }
    settings.read_inputs.return_value = (
        replace(INFO.inputs[1], use=InputUse.DOOR_CONTACT),
    )
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(DAY_NIGHT).state == "night"
    assert hass.states.get("sensor.door_station_input_2").state == "door_contact"
    # The same inputs again change nothing
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.door_station_input_2").state == "door_contact"

    settings.read_setting_values.side_effect = Unreachable("timeout")
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(DAY_NIGHT).state == STATE_UNAVAILABLE

    settings.read_setting_values.side_effect = BadCredentials("refused")
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]


async def test_a_single_door(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """With one door, its open time is not numbered."""
    one_door = replace(INFO, doors=(1,), outputs=INFO.outputs[:1])
    settings.read_info.return_value = one_door
    settings.read_settings.return_value = SETTINGS[:5]
    await _set_up(hass, entry)
    assert hass.states.get("number.door_station_door_open_time").state == "1.0"


async def test_two_call_buttons(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """With more than one call button, each one's number is named after it."""
    settings.read_info.return_value = replace(INFO, call_buttons=(1, 2))
    settings.read_settings.return_value = (
        _setting("call_button_number", "1", minimum=1, maximum=9999),
        _setting("call_button_number", "2", minimum=1, maximum=9999),
    )
    await _set_up(hass, entry)
    second = entity_registry.async_get("number.door_station_call_button_2_number")
    assert second.unique_id.endswith("_call_button_number_2")
    assert second.translation_key == "call_button_number_numbered"


async def test_the_inputs_and_the_load(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entity_registry: er.EntityRegistry,
    loaded: MockConfigEntry,
    door: MagicMock,
) -> None:
    """The inputs that can change have a sensor; the sessions too; the CPU is off."""
    assert hass.states.get("sensor.door_station_input_2").state == "disabled"
    assert hass.states.get("sensor.door_station_input_4").state == "disabled"
    # Inputs 1 and 3 read what they always read
    assert not hass.states.async_entity_ids("sensor.door_station_input_1")
    assert hass.states.get("sensor.door_station_video_sessions").state == "5"
    # Each read of the CPU is an entry in the door station's access log: not until asked
    cpu = entity_registry.async_get("sensor.door_station_cpu_usage")
    assert cpu.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get("sensor.door_station_cpu_usage") is None

    door.read_health.return_value = DoorStationHealth(None, 1)
    door.read_inputs.return_value = ()
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    door.read_health.assert_called_with(cpu=False)
    assert hass.states.get("sensor.door_station_video_sessions").state == "1"
    # An input it no longer lists has no state
    assert hass.states.get("sensor.door_station_input_2").state == STATE_UNKNOWN


async def test_the_cpu_is_read_while_its_sensor_is_enabled(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Enabled, the CPU sensor has the door station's CPU read; disabled, no longer."""
    entry.add_to_hass(hass)
    entity_registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{entry.unique_id}_cpu_usage",
        suggested_object_id="door_station_cpu_usage",
        config_entry=entry,
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.door_station_cpu_usage").state == "88"
    door.read_health.return_value = DoorStationHealth(40, 1)
    freezer.tick(HEALTH_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    door.read_health.assert_called_with(cpu=True)
    assert hass.states.get("sensor.door_station_cpu_usage").state == "40"

    entity_registry.async_update_entity(
        "sensor.door_station_cpu_usage", disabled_by=er.RegistryEntryDisabler.USER
    )
    await hass.async_block_till_done()
    freezer.tick(HEALTH_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    door.read_health.assert_called_with(cpu=False)


async def test_a_door_station_that_does_not_say_its_load(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """Without its CPU or its sessions, no sensor for them; unlisted inputs all show."""
    door.read_health.return_value = DoorStationHealth()
    door.read_info.return_value = replace(
        INFO, inputs=(Input(1, "AI1", InputUse.DOOR_CONTACT),)
    )
    await _set_up(hass, entry)
    assert not hass.states.async_entity_ids("sensor.door_station_cpu_usage")
    assert not hass.states.async_entity_ids("sensor.door_station_video_sessions")
    assert hass.states.get("sensor.door_station_input_1").state == "door_contact"


def _renamed(door: MagicMock, number: int, name: str) -> None:
    """Have the door station name a door so: in its information and in its settings."""
    names = dict(door.read_info.return_value.door_names) | {number: name}
    door.read_info.return_value = replace(
        door.read_info.return_value, door_names=tuple(sorted(names.items()))
    )
    door.read_setting_values.return_value = {
        **door.read_setting_values.return_value,
        ("door_name", str(number)): SettingValue("doorName", name),
    }


async def test_the_names_of_the_doors(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """Each door's name is a text; a new one names the button that opens it."""
    await _set_up(hass, entry)
    name = hass.states.get(DOOR_1_NAME)
    assert name.state == "Door1"
    assert (name.attributes["min"], name.attributes["max"]) == (1, 32)
    registered = entity_registry.async_get(DOOR_1_NAME)
    assert registered.unique_id.endswith("_door_name_1")
    assert registered.entity_category == "config"
    assert hass.states.get("text.door_station_door_2_name").state == "Door2"
    assert hass.states.get(OPEN_DOOR_1).name == "Door Station Open door 1"

    settings.write_setting.side_effect = lambda *_, **__: _renamed(settings, 1, "Gate")
    await hass.services.async_call(
        "text",
        SERVICE_SET_TEXT,
        {ATTR_ENTITY_ID: DOOR_1_NAME, ATTR_VALUE: "Gate"},
        blocking=True,
    )
    await hass.async_block_till_done()
    by_ref = {setting.ref: setting for setting in SETTINGS}
    settings.write_setting.assert_awaited_once_with(
        by_ref[("door_name", "1")], "Gate", current=VALUES[("door_name", "1")]
    )
    # The entry reloaded: the button says the new name, under the same entity ID
    assert hass.states.get(DOOR_1_NAME).state == "Gate"
    assert hass.states.get(OPEN_DOOR_1).name == "Door Station Open Gate"


async def test_the_diagnostics_hide_the_names_of_the_doors(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """A door's name can name someone: masked, the levels and choices shown."""
    await _set_up(hass, entry)
    data = await async_get_config_entry_diagnostics(hass, entry)
    assert data["settings"]["door_name/1"] == "**REDACTED**"
    assert data["settings"]["open_time/2"] == "7"
    # What it offers, entities or not, without values: white balance is no entity
    assert data["settings_offered"] == sorted(
        f"{setting.key}/{setting.channel}" for setting in SETTINGS
    )
    assert "white_balance/1" in data["settings_offered"]


async def test_a_name_of_spaces_alone(
    hass: HomeAssistant, entry: MockConfigEntry, settings: MagicMock
) -> None:
    """The door station keeps no such name: it is refused before it is sent."""
    await _set_up(hass, entry)
    with pytest.raises(ValueError, match="pattern"):
        await hass.services.async_call(
            "text",
            SERVICE_SET_TEXT,
            {ATTR_ENTITY_ID: DOOR_1_NAME, ATTR_VALUE: "   "},
            blocking=True,
        )
    settings.write_setting.assert_not_awaited()


async def test_a_door_renamed_in_its_web_page(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
    settings: MagicMock,
) -> None:
    """Read again with the settings, a new name reloads the entry once; none, never."""
    await _set_up(hass, entry)
    connects = settings.read_info.await_count

    # A name left empty is not a name: nothing reloads
    settings.read_setting_values.return_value = {
        **VALUES,
        ("door_name", "2"): SettingValue("doorName", ""),
    }
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert settings.read_info.await_count == connects
    assert hass.states.get("text.door_station_door_2_name").state == STATE_UNKNOWN

    _renamed(settings, 2, "Back gate")
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert settings.read_info.await_count == connects + 1
    assert (
        hass.states.get("button.door_station_open_door_2").name
        == "Door Station Open Back gate"
    )
    # The same names again change nothing
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert settings.read_info.await_count == connects + 1
