"""What the home page of the door station's web page shows, and what it is."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from unittest.mock import MagicMock

from aiohikvision import Capacity, Firmware, HikvisionError, LinkedDevices, Overview
from aiohikvision.isapi.wire.faults import BadCredentials
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SETTINGS_INTERVAL,
)

from .conftest import INFO

# A DS-KD8003 (V3.7.3): 3 persons of 2000, 2 cards of 6000, no fingerprint of 1000,
# 912 log entries of 1000; wired, not on Hik-Connect; one door station online
OVERVIEW = Overview(
    persons=Capacity(3, 2000),
    cards=Capacity(2, 6000),
    fingerprints=Capacity(0, 1000),
    events=Capacity(912, 1000),
    wired_network=True,
    hik_connect=False,
    door_stations=LinkedDevices(1, 0),
    indoor_stations=LinkedDevices(0, 2),
)
# What reads with the settings (its inputs), and what does not read them at all
INPUT = "sensor.door_station_input_2"
CAMERA = "camera.door_station_main_stream"
STATES = {
    "sensor.door_station_persons": "3",
    "sensor.door_station_person_capacity": "2000",
    "sensor.door_station_cards": "2",
    "sensor.door_station_card_capacity": "6000",
    "sensor.door_station_fingerprints": "0",
    "sensor.door_station_fingerprint_capacity": "1000",
    "sensor.door_station_access_log_entries": "912",
    "sensor.door_station_access_log_capacity": "1000",
    "sensor.door_station_linked_door_stations_online": "1",
    "sensor.door_station_linked_door_stations_offline": "0",
    "sensor.door_station_linked_indoor_stations_online": "0",
    "sensor.door_station_linked_indoor_stations_offline": "2",
    "binary_sensor.door_station_wired_network": STATE_ON,
    "binary_sensor.door_station_hik_connect": STATE_OFF,
}


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Set the entry up."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_the_home_page(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Each value of its home page is a diagnostic entity, read with its settings."""
    door.read_overview.return_value = OVERVIEW
    await _set_up(hass, entry)
    for entity_id, state in STATES.items():
        assert hass.states.get(entity_id).state == state, entity_id
        registered = entity_registry.async_get(entity_id)
        assert registered.entity_category is er.EntityCategory.DIAGNOSTIC
    persons = entity_registry.async_get("sensor.door_station_persons")
    assert persons.unique_id == f"{entry.unique_id}_persons"
    # A count has a history; a capacity, fixed by its model, has none
    assert hass.states.get("sensor.door_station_persons").attributes["state_class"] == (
        "measurement"
    )
    capacity = hass.states.get("sensor.door_station_person_capacity")
    assert "state_class" not in capacity.attributes

    door.read_overview.return_value = replace(
        OVERVIEW, persons=Capacity(4, 2000), hik_connect=True
    )
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.door_station_persons").state == "4"
    assert hass.states.get("binary_sensor.door_station_hik_connect").state == STATE_ON

    # While its home page cannot be read, it is unavailable; its settings are not
    door.read_overview.side_effect = HikvisionError("gone")
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    for entity_id in STATES:
        assert hass.states.get(entity_id).state == STATE_UNAVAILABLE, entity_id
    assert hass.states.get(INPUT).state != STATE_UNAVAILABLE

    # Read again, it is back
    door.read_overview.side_effect = None
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.door_station_persons").state == "4"

    # A refused account asks to sign in again, as every other read
    door.read_overview.side_effect = BadCredentials("refused")
    freezer.tick(SETTINGS_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]


async def test_a_home_page_it_cannot_read(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """A home page it cannot read at setup leaves the door station loaded.

    Only its diagnostic entities are missing: a door station that refuses one of the
    searches behind its home page still rings, streams and opens its doors.
    """
    door.read_overview.side_effect = HikvisionError("search failed")
    await _set_up(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    for entity_id in STATES:
        assert not hass.states.async_entity_ids(entity_id), entity_id
    assert hass.states.get(CAMERA).state != STATE_UNAVAILABLE
    assert hass.states.get(INPUT).state != STATE_UNAVAILABLE


async def test_a_home_page_that_says_nothing(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """What its home page does not say is no entity."""
    await _set_up(hass, entry)
    for entity_id in STATES:
        assert not hass.states.async_entity_ids(entity_id), entity_id


async def test_what_it_is(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Its model, serial number and firmware are entities, for a card to show."""
    await _set_up(hass, entry)
    assert hass.states.get("sensor.door_station_model").state == "DS-KD8003-IME1(B)"
    assert hass.states.get("sensor.door_station_serial_number").state == "TEST-SERIAL"
    firmware = "sensor.door_station_firmware"
    assert hass.states.get(firmware).state == "V3.7.3 build 260915"
    assert entity_registry.async_get(firmware).unique_id == (
        f"{entry.unique_id}_firmware"
    )


async def test_a_firmware_it_does_not_say(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """A firmware the door station does not say is no entity."""
    identity = replace(INFO.identity, firmware=Firmware.parse(None))
    door.read_info.return_value = replace(INFO, identity=identity)
    await _set_up(hass, entry)
    assert not hass.states.async_entity_ids("sensor.door_station_firmware")
    assert hass.states.get("sensor.door_station_model") is not None
