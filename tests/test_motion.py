"""The motion of the door station's camera, from its alert stream."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from unittest.mock import MagicMock

from aiohikvision import EventSource, EventState
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

MOTION = "binary_sensor.door_station_motion"
VMD = EventSource("vmd")


class FakeEvents:
    """The alert stream of a door station, as aiohikvision's EventMonitor has it."""

    def __init__(self, sources: tuple[EventSource, ...]) -> None:
        """Notify these events; closed until a test opens it."""
        self.sources = sources
        self.connected = False
        self.states: dict[EventSource, EventState] = {}
        self.callbacks: dict[EventSource | None, list[Callable[[], object]]] = {}
        self.running = asyncio.Event()
        self.stopped = False

    def state(self, source: EventSource) -> EventState:
        """How an event stands; off until told."""
        return self.states.get(source, EventState())

    def subscribe(
        self, callback: Callable[[], object], source: EventSource | None = None
    ) -> Callable[[], None]:
        """Call back when told; return the function that stops it."""
        self.callbacks.setdefault(source, []).append(callback)
        return lambda: self.callbacks[source].remove(callback)

    async def run(self) -> None:
        """Stay open until cancelled."""
        self.running.set()
        try:
            await asyncio.Event().wait()
        finally:
            self.stopped = True

    def tell(
        self, *, connected: bool | None = None, active: bool | None = None
    ) -> None:
        """Change what the stream says, and tell the subscribers."""
        if connected is not None:
            self.connected = connected
        if active is not None:
            self.states[VMD] = EventState(active=active)
        for callback in [*self.callbacks.get(VMD, ()), *self.callbacks.get(None, ())]:
            callback()


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_motion(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """On while the camera sees motion; unavailable while the stream is closed."""
    events = FakeEvents((EventSource("io", 1), VMD))
    door.hik.events = events
    await _set_up(hass, entry)
    await events.running.wait()
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    events.tell(connected=True)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_OFF
    events.tell(active=True)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_ON
    assert hass.states.get(MOTION).attributes["device_class"] == "motion"
    events.tell(connected=False)
    await hass.async_block_till_done()
    assert hass.states.get(MOTION).state == STATE_UNAVAILABLE
    # The stream ends with the entry
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED
    assert events.stopped


@pytest.mark.parametrize(
    "events", [None, FakeEvents((EventSource("io", 1),))], ids=["none", "no motion"]
)
async def test_no_motion_sensor(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    door: MagicMock,
    events: FakeEvents | None,
) -> None:
    """Without an alert stream, or one that tells no motion, there is no sensor."""
    door.hik.events = events
    await _set_up(hass, entry)
    assert hass.states.get(MOTION) is None
    assert entry.runtime_data.events is None
