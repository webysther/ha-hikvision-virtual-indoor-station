"""The doors held open, and what the door station's access log tells."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from unittest.mock import MagicMock

from aiohikvision import AccessEvent, AccessKind, DoorMode
from aiohikvision.isapi.wire.faults import Unreachable, Unsupported
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import (
    ATTR_ENTITY_ID,
    EVENT_STATE_CHANGED,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.hikvision_virtual_indoor_station.switch import HoldOpenSwitch

from .conftest import INFO

# A DS-KD8003 (V3.7.3): its remote control holds a door open and brings it back
HOLDS = replace(INFO, door_commands=("open", "close", "alwaysOpen", "resume"))
HOLD_1 = "switch.door_station_hold_door_1_open"
HOLD_2 = "switch.door_station_hold_door_2_open"
ACCESS = "event.door_station_access"


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _tick(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, seconds: int
) -> None:
    freezer.tick(timedelta(seconds=seconds))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def _switch(hass: HomeAssistant, service: str, entity_id: str) -> None:
    await hass.services.async_call(
        "switch", service, {ATTR_ENTITY_ID: entity_id}, blocking=True
    )


async def test_holding_a_door_open_starts_disabled(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A door left open by mistake stays unlocked: the switch is turned on by hand."""
    door.read_info.return_value = HOLDS
    await _set_up(hass, entry)
    hold = entity_registry.async_get(HOLD_1)
    assert hold is not None
    assert hold.unique_id.endswith("_hold_open_1")
    assert hold.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_holding_a_door_open(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A door is held open, and brought back; it shows at once."""
    monkeypatch.setattr(HoldOpenSwitch, "_attr_entity_registry_enabled_default", True)
    door.read_info.return_value = HOLDS
    door.read_door_modes.return_value = {1: DoorMode.NORMAL, 2: DoorMode.ALWAYS_OPEN}
    await _set_up(hass, entry)
    assert hass.states.get(HOLD_1).state == STATE_OFF
    assert hass.states.get(HOLD_2).state == STATE_ON

    await _switch(hass, "turn_on", HOLD_1)
    door.hold_door_open.assert_awaited_with(1, held=True)
    assert hass.states.get(HOLD_1).state == STATE_ON
    await _switch(hass, "turn_off", HOLD_2)
    door.hold_door_open.assert_awaited_with(2, held=False)
    assert hass.states.get(HOLD_2).state == STATE_OFF

    door.hold_door_open.side_effect = Unreachable("192.0.2.10")
    with pytest.raises(HomeAssistantError) as raised:
        await _switch(hass, "turn_off", HOLD_1)
    assert raised.value.translation_key == "hold_door_failed"
    assert hass.states.get(HOLD_1).state == STATE_ON
    # A door the working status no longer names: unknown, so unavailable
    door.read_door_modes.return_value = {1: DoorMode.NORMAL}
    await _tick(hass, freezer, 301)
    assert hass.states.get(HOLD_1).state == STATE_OFF
    assert hass.states.get(HOLD_2).state == STATE_UNAVAILABLE


async def test_one_door_held_open(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A door station with one door: its switch has no number."""
    monkeypatch.setattr(HoldOpenSwitch, "_attr_entity_registry_enabled_default", True)
    door.read_info.return_value = replace(HOLDS, doors=(1,))
    door.read_door_modes.return_value = {1: DoorMode.ALWAYS_OPEN}
    await _set_up(hass, entry)
    assert hass.states.get("switch.door_station_hold_door_open").state == STATE_ON


async def test_a_door_station_that_does_not_hold_doors(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """Without the commands, no switch, and the modes are not read."""
    await _set_up(hass, entry)
    assert hass.states.get(HOLD_1) is None
    door.read_door_modes.assert_not_called()


async def test_what_the_access_log_tells(
    freezer: FrozenDateTimeFactory,
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Each new entry is an event, in the order it happened, with its door."""
    await _set_up(hass, entry)
    assert hass.states.get(ACCESS).state == STATE_UNKNOWN
    told: list[tuple[str, int | None]] = []

    # In the event loop, in the order of the bus: a plain function would run in the
    # executor, one thread per event, and append them in any order
    @callback
    def heard(event: Event) -> None:
        state = event.data["new_state"]
        if event.data["entity_id"] == ACCESS and "event_type" in state.attributes:
            told.append((state.attributes["event_type"], state.attributes["door"]))

    hass.bus.async_listen(EVENT_STATE_CHANGED, heard)
    # A kind a newer aiohikvision adds is left out until this integration names it
    newer = MagicMock(kind=MagicMock(value="lock_picked"), door=1)
    door.read_access_events.return_value = (
        AccessEvent(AccessKind.CARD, 1, None),
        newer,
        AccessEvent(AccessKind.TAMPER, None, None),
    )
    await _tick(hass, freezer, 11)
    assert told == [("card", 1), ("tamper", None)]

    door.read_access_events.side_effect = Unreachable("192.0.2.10")
    await _tick(hass, freezer, 11)
    assert hass.states.get(ACCESS).state == STATE_UNAVAILABLE


async def test_a_door_station_without_an_access_log(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """No access log, no access event."""
    door.read_access_events.side_effect = Unsupported("no access event log")
    await _set_up(hass, entry)
    assert hass.states.get(ACCESS) is None
    assert hass.states.get("event.door_station_doorbell") is not None
