"""Each phone's "do not disturb" as a switch, on a device of the phone."""

from __future__ import annotations

from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.const import (
    CONF_DO_NOT_DISTURB,
    DOMAIN,
)

from .test_phones import extension, phone


def _switch(hass: HomeAssistant, entry: MockConfigEntry) -> tuple[str, str]:
    """Return the only phone's subentry and the entity id of its switch."""
    (subentry_id,) = entry.subentries
    unique_id = f"{entry.unique_id}_{subentry_id}_do_not_disturb"
    entity_id = er.async_get(hass).async_get_entity_id("switch", DOMAIN, unique_id)
    assert entity_id is not None
    return subentry_id, entity_id


async def test_a_phone_keeps_quiet_from_its_switch(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """A phone added to a set-up door station gets its switch, kept in its subentry."""
    extension(hass, loaded, phone(hass, "Pixel"))
    await hass.async_block_till_done()
    subentry_id, entity_id = _switch(hass, loaded)
    assert hass.states.get(entity_id).state == STATE_OFF

    # On the phone's own device, through the door station's
    entity = er.async_get(hass).async_get(entity_id)
    assert entity.config_subentry_id == subentry_id
    devices = dr.async_get(hass)
    device = devices.async_get(entity.device_id)
    assert device.name == f"{loaded.subentries[subentry_id].title} at Door Station"
    station = dr.async_get_device_id_by_identifier(
        hass, (DOMAIN, str(loaded.unique_id)), config_entry_id=loaded.entry_id
    )
    assert device.via_device_id == station

    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": entity_id}, blocking=True
    )
    assert loaded.subentries[subentry_id].data[CONF_DO_NOT_DISTURB] is True
    assert hass.states.get(entity_id).state == STATE_ON
    # Not reloaded: the door station was read once
    assert loaded.runtime_data.door.read_info.call_count == 1

    # The phone's form changes it too
    subentry = loaded.subentries[subentry_id]
    hass.config_entries.async_update_subentry(
        loaded, subentry, data={**subentry.data, CONF_DO_NOT_DISTURB: False}
    )
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == STATE_OFF
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": entity_id}, blocking=True
    )
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": entity_id}, blocking=True
    )
    assert loaded.subentries[subentry_id].data[CONF_DO_NOT_DISTURB] is False

    # Removed with the phone
    hass.config_entries.async_remove_subentry(loaded, subentry_id)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id) is None
    assert er.async_get(hass).async_get(entity_id) is None


@pytest.mark.usefixtures("door")
async def test_a_phone_of_a_door_station_set_up_later(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """A phone already there when the door station is set up has its switch at once."""
    entry.add_to_hass(hass)
    extension(hass, entry, phone(hass, "Pixel"), do_not_disturb=True)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    _, entity_id = _switch(hass, entry)
    assert hass.states.get(entity_id).state == STATE_ON
