"""What is read from the door station over ISAPI, on two clocks.

The calls are pushed over SIP; the rest is polled:

- HealthCoordinator, once a minute (HEALTH_INTERVAL): what its outputs drive (its web
  page can change it at any time: a door may gain or lose its lock) and how loaded it is
  (its CPU, how many clients stream its video). Its entities are unavailable while the
  door station does not answer, and the station checks whether its door still calls.
- SettingsCoordinator, every few minutes (SETTINGS_INTERVAL): the values of its settings
  (image, volumes, how long each door stays open, its voice prompt), what its inputs
  read, whether each door is held open, how far its clock is from Home Assistant's,
  and where it posts its events over HTTP (whether its notification hosts reach the
  entry's webhook). They change only when someone changes them, here or on its web
  page.
- AccessCoordinator, every few seconds (ACCESS_INTERVAL): what its access log tells
  since the last read (a door opened by card, an alarm), for the access event entity.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
import logging
from typing import TYPE_CHECKING

from aiohikvision import (
    AccessEvent,
    AlarmServer,
    DoorMode,
    DoorStation,
    DoorStationHealth,
    HikvisionError,
    Input,
    Output,
    Setting,
    SettingValue,
)
from aiohikvision.isapi.wire.faults import (
    BadCredentials,
    DeviceRejected,
    Forbidden,
    LockedOut,
    Unsupported,
)
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import ACCESS_INTERVAL, DOMAIN, HEALTH_INTERVAL, SETTINGS_INTERVAL

if TYPE_CHECKING:
    from aiohikvision import Events
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)
# Home Assistant logs every fetch of a coordinator at debug ("Finished fetching..."),
# once a minute here: the debug log of the integration keeps the failures and the
# recoveries (warning, error, info) without that line
_POLLING = logging.getLogger(f"{__name__}.polling")
_POLLING.setLevel(logging.INFO)


@dataclass(frozen=True, slots=True)
class Health:
    """What the door station's outputs drive, and how loaded it is."""

    outputs: tuple[Output, ...]
    load: DoorStationHealth = field(default_factory=DoorStationHealth)


@dataclass(frozen=True, slots=True)
class Settings:
    """The values of the door station's settings, by ``Setting.ref``, and its inputs.

    And whether each door follows its lock or is held, when it holds doors open; how
    many seconds its clock is ahead of Home Assistant's (behind when negative), when it
    tells its time; whether its VoIP line rings first, when a priority calls it; and
    its notification hosts (where it posts its events over HTTP), when it notifies
    motion.
    """

    values: dict[tuple[str, str], SettingValue]
    inputs: tuple[Input, ...] = ()
    door_modes: dict[int, DoorMode] = field(default_factory=dict)
    clock_ahead: int | None = None
    voip_first: bool | None = None
    alarm_servers: tuple[AlarmServer, ...] = ()


@contextmanager
def reading() -> Iterator[None]:
    """Translate the faults of a read: a refused account asks to sign in again."""
    try:
        yield
    except (BadCredentials, LockedOut) as err:
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN,
            translation_key="auth_failed",
            translation_placeholders={"error": str(err)},
        ) from err
    except HikvisionError as err:
        raise UpdateFailed(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
            translation_placeholders={"error": str(err)},
        ) from err


class HealthCoordinator(DataUpdateCoordinator[Health]):
    """Ask the door station what its outputs drive and how loaded it is."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, door: DoorStation
    ) -> None:
        """Check one door station."""
        super().__init__(
            hass,
            _POLLING,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title}",
            update_interval=HEALTH_INTERVAL,
        )
        self.door = door
        # Whether to read its CPU: only while the CPU sensor is enabled, since each
        # read is an entry in the door station's access log, which keeps only its
        # latest ones.
        self.read_cpu = False

    async def _async_update_data(self) -> Health:
        """Ask the door station."""
        with reading():
            return Health(
                await self.door.read_outputs(),
                await self.door.read_health(cpu=self.read_cpu),
            )


class SettingsCoordinator(DataUpdateCoordinator[Settings]):
    """Read the values of the door station's settings, and its inputs."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        door: DoorStation,
        settings: tuple[Setting, ...],
        events: Events | None = None,
    ) -> None:
        """Follow the settings the door station offers (fixed while it runs).

        And its notification hosts, through its events, when it notifies motion.
        """
        super().__init__(
            hass,
            _POLLING,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title} settings",
            update_interval=SETTINGS_INTERVAL,
        )
        self.door = door
        self.settings = settings
        self.events = events

    async def _async_update_data(self) -> Settings:
        """Read the settings and the inputs again."""
        with reading():
            return await read_settings(
                self.door, self.settings, await self.door.read_inputs(), self.events
            )


async def read_settings(
    door: DoorStation,
    settings: tuple[Setting, ...],
    inputs: tuple[Input, ...],
    events: Events | None,
) -> Settings:
    """Read what SettingsCoordinator follows, its inputs given (setup has them read)."""
    return Settings(
        await door.read_setting_values(settings),
        inputs,
        await read_door_modes(door),
        await read_clock_ahead(door),
        await door.read_voip_first(),
        await read_alarm_servers(events),
    )


async def read_door_modes(door: DoorStation) -> dict[int, DoorMode]:
    """Read whether each door is held open, when the door station holds doors."""
    return await door.read_door_modes() if door.info.holds_doors_open else {}


async def read_clock_ahead(door: DoorStation) -> int | None:
    """Read how many seconds the door station's clock is ahead of Home Assistant's."""
    clock = await door.read_clock()
    ahead = clock.ahead_of(dt_util.utcnow()) if clock is not None else None
    return round(ahead.total_seconds()) if ahead is not None else None


async def read_alarm_servers(events: Events | None) -> tuple[AlarmServer, ...]:
    """Read where the door station posts its events over HTTP (its notification hosts).

    None without events to receive; a door station without the list, or whose account
    may not read it, has none: its webhook is then not asked for.
    """
    if events is None:
        return ()
    try:
        return await events.alarm_servers()
    except (Unsupported, Forbidden, DeviceRejected):
        return ()


class AccessCoordinator(DataUpdateCoordinator[tuple[AccessEvent, ...]]):
    """Read what the door station's access log tells since the last read."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, door: DoorStation
    ) -> None:
        """Follow the access log of one door station (its first read is done)."""
        super().__init__(
            hass,
            _POLLING,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title} access",
            update_interval=ACCESS_INTERVAL,
            # Each read is news: the same events are never read twice
            always_update=True,
        )
        self.door = door

    async def _async_update_data(self) -> tuple[AccessEvent, ...]:
        """Read the new entries."""
        with reading():
            return await self.door.read_access_events()
