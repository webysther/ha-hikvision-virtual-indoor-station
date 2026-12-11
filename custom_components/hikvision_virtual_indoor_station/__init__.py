"""Hikvision Virtual Indoor Station: Home Assistant as a door station's indoor station.

Each entry is a door station. Its calls come over SIP, to a server shared by all entries
(sip.py); everything else (identity, doors, picture, speaker, settings, load) is ISAPI,
through aiohikvision's DoorStation. The entities and the cards read and command an
IndoorStation (station.py).
"""

from __future__ import annotations

# isort: off
# Before any name of aiohikvision: another integration may have loaded a release
# without them, and the check says so (library.py).
from . import library  # noqa: F401
# isort: on

import asyncio
import logging
import socket

from aiohikvision import (
    DoorStation,
    EventMonitor,
    HikvisionError,
    NotADoorStation,
    Setting,
    Streaming,
    connect,
)
from aiohikvision.isapi.wire.faults import BadCredentials, LockedOut, Unsupported
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    CONF_WEBHOOK_ID,
    Platform,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryError,
    ConfigEntryNotReady,
)
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from . import live, services, sip, websocket
from .const import CONF_MOTION_PERIOD, DEFAULT_PORT, DOMAIN, MOTION_PERIODS
from .coordinator import (
    AccessCoordinator,
    Health,
    HealthCoordinator,
    Settings,
    SettingsCoordinator,
    read_settings,
)
from .dashboard import async_offer_the_frontend
from .groups import hidden_groups
from .motion import MotionLog
from .phones import Phones
from .screen import ScreenCoordinator, ScreenCopies, read_screen
from .station import IndoorStation
from .visits import VisitLog

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CAMERA,
    Platform.EVENT,
    Platform.IMAGE,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type IndoorStationConfigEntry = ConfigEntry[IndoorStation]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the commands of the cards, and offer the card and the dashboard."""
    websocket.async_register_commands(hass)
    services.async_register(hass)
    if "http" in hass.config.components:
        live.async_register(hass)
    await async_offer_the_frontend(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> bool:
    """Reach the door station, then hear its calls."""
    host: str = entry.data[CONF_HOST]
    try:
        # One link for everything: one count of failed logins
        hik = await connect(
            host,
            entry.data[CONF_USERNAME],
            entry.data[CONF_PASSWORD],
            session=async_get_clientsession(hass),
            port=entry.data.get(CONF_PORT, DEFAULT_PORT),
            trusted=True,
        )
        door = hik.door_station
        if door is None:
            raise NotADoorStation(f"{hik.model} is no video intercom")
        info, device = door.info, hik.device
        # Capabilities that show no video (no isSupportSnapshot, no VideoCap) leave the
        # library without streaming, yet a door station has a camera: ask it directly
        streaming = device.streaming or Streaming(device.link)
        streams = hik.camera.streams if hik.camera else await streaming.streams()
        load = await door.read_health()
        # What it offers is read once (its capabilities); their values are followed
        settings = await door.read_settings()
        values = await read_settings(door, settings, info.inputs)
        access = await _access_log(door)
        # The pictures of its touch screen, when it shows any
        screen_limits = await door.screen.limits()
        screen = await read_screen(door) if screen_limits is not None else None
    except (BadCredentials, LockedOut) as err:
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN,
            translation_key="auth_failed",
            translation_placeholders={"error": str(err)},
        ) from err
    except NotADoorStation as err:
        raise ConfigEntryError(
            translation_domain=DOMAIN, translation_key="not_door_station"
        ) from err
    except HikvisionError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
            translation_placeholders={"error": str(err)},
        ) from err

    if entry.unique_id is not None and info.identity.stable_id != entry.unique_id:
        # The address now reaches another door station: reconfigure the entry
        raise ConfigEntryError(
            translation_domain=DOMAIN,
            translation_key="wrong_device",
            translation_placeholders={"host": host},
        )

    station = IndoorStation(hass, entry, door, info, await _address(host))
    station.device, station.streaming = device, streaming
    station.streams = streams
    await station.visits.async_load()
    await station.motion_log.async_load()
    _poll(
        station,
        Health(info.outputs, load),
        settings,
        values,
        access=access,
    )
    if screen_limits is not None and screen is not None:
        station.screen = ScreenCoordinator(hass, entry, door, screen_limits)
        station.screen.async_set_updated_data(screen)
        await station.screen_copies.async_keep(
            {picture.id for picture in screen.pictures}
        )
    try:
        station.sip = await sip.async_acquire(hass, station)
    except OSError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="sip_port_in_use",
            translation_placeholders={"port": str(sip.PORT), "error": str(err)},
        ) from err
    _follow_motion(hass, entry, station, hik.events)
    entry.async_on_unload(
        hass.bus.async_listen(
            er.EVENT_ENTITY_REGISTRY_UPDATED,
            station.async_door_renamed,
            event_filter=_renamed,
        )
    )
    entry.runtime_data = station
    # Its device first: the touch screen's names it as the device it goes through
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, **station.device_fields
    )
    # Its options apply to the next call it makes, without a reload: a call goes on
    await sip.async_check_choices(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    # The phones ring with the door station
    entry.async_on_unload(await Phones(hass, station).async_start())
    # The voicemail's messages older than the visits are deleted, now and every day
    entry.async_on_unload(station.voicemail.async_start())
    # The groups its options hide have no entities: those of before go
    station.async_remove_hidden()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.debug("%s", "\n  ".join(station.summary()))
    return True


def _poll(
    station: IndoorStation,
    health: Health,
    settings: tuple[Setting, ...],
    values: Settings,
    *,
    access: bool,
) -> None:
    """Follow what is polled: its health, its settings, and its access log if any.

    Each starts from what was just read: no second request before its first interval.
    """
    hass, entry, door = station.hass, station.entry, station.door
    station.health = HealthCoordinator(hass, entry, door)
    station.health.async_set_updated_data(health)
    entry.async_on_unload(
        station.health.async_add_listener(station.async_check_presence)
    )
    entry.async_on_unload(station.health.async_add_listener(station.outputs_changed))
    station.settings = SettingsCoordinator(hass, entry, door, settings)
    station.settings.async_set_updated_data(values)
    entry.async_on_unload(station.settings.async_add_listener(station.inputs_changed))
    entry.async_on_unload(
        station.settings.async_add_listener(station.door_names_changed)
    )
    entry.async_on_unload(
        station.settings.async_add_listener(station.async_check_clock)
    )
    station.async_check_clock()
    entry.async_on_unload(
        station.settings.async_add_listener(station.async_check_priority)
    )
    station.async_check_priority()
    if access:
        station.access = AccessCoordinator(hass, entry, door)
        station.access.async_set_updated_data(())


async def _access_log(door: DoorStation) -> bool:
    """Mark where its access log stands; False when the door station keeps none."""
    try:
        await door.read_access_events()
    except Unsupported:
        return False
    return True


def _follow_motion(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    station: IndoorStation,
    events: EventMonitor | None,
) -> None:
    """Keep its alert stream open while it notifies the motion of its camera.

    The stream ends with the entry; a door station that refuses it (or has none) leaves
    the motion sensor unavailable. Each detection goes to its motion log.
    """
    motion = (
        next((source for source in events.sources if source.kind == "motion"), None)
        if events is not None
        else None
    )
    if events is None or motion is None:
        return
    station.events, station.motion = events, motion
    entry.async_on_unload(station.motion_log.async_follow(events, motion))
    entry.async_create_background_task(
        hass, events.run(), f"{DOMAIN} alert stream {entry.entry_id}"
    )


@callback
def _renamed(data: er.EventEntityRegistryUpdatedData) -> bool:
    """Whether an entity was renamed: a door's button names a card's key."""
    return data["action"] == "update" and "name" in data["changes"]


async def _async_entry_updated(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> None:
    """Answer the next calls, and show the cards, as the options now say.

    A phone changed too: harmless. Groups of entities shown or hidden reload the entry,
    which creates the entities as they now are.
    """
    station = entry.runtime_data
    if hidden_groups(entry.options) != station.hidden_groups:
        hass.config_entries.async_schedule_reload(entry.entry_id)
        return
    if station.sip is not None:  # pragma: no branch  # attached before this listener
        station.sip.update(station)
    # The cards take the defaults of the cards at once
    station.async_options_changed()
    await sip.async_check_choices(hass, entry)


async def async_migrate_entry(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> bool:
    """Bring an entry of an older version up to date.

    1.3 drops the id of the webhook 1.2 kept (2026.12.6), gone: the alert stream brings
    the door station's events, and a DS-KD8003 posted nothing to it.

    1.4 splits the motion's day into periods of 4 hours at least: periods of 1 hour,
    which 2026.12.7b3 offered, are of 4 (the shortest now), as 24 would not fit.
    """
    # Home Assistant refuses an entry of a later major version before asking here; one
    # of a later minor version reads as this one
    # 3 and 4: the minor versions of config_flow.py's MINOR_VERSION
    if entry.minor_version < 3:
        data = {k: v for k, v in entry.data.items() if k != CONF_WEBHOOK_ID}
        hass.config_entries.async_update_entry(entry, data=data, minor_version=3)
    if entry.minor_version < 4:
        options = dict(entry.options)
        if options.get(CONF_MOTION_PERIOD, MOTION_PERIODS[0]) not in MOTION_PERIODS:
            options[CONF_MOTION_PERIOD] = MOTION_PERIODS[0]
        hass.config_entries.async_update_entry(entry, options=options, minor_version=4)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> bool:
    """Stop hearing the door station; its call ends, and its talk."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        station = entry.runtime_data
        await sip.async_release(hass, station)
        await station.async_close()
    return unloaded


async def async_remove_entry(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> None:
    """Forget what is kept of a door station that is removed.

    Its visits, its motion, its pictures' copies, and the repair issue of its options.
    """
    await VisitLog(hass, entry.entry_id).async_remove()
    await MotionLog(hass, entry.entry_id).async_remove()
    ir.async_delete_issue(hass, DOMAIN, sip.missing_issue_id(entry))
    assert entry.unique_id is not None  # the serial of the door station (config flow)
    await ScreenCopies(hass, entry.unique_id).async_remove()


async def _address(host: str) -> str:
    """Find the IP address the door station calls from (SIP packets carry no name)."""
    try:
        found = await asyncio.get_running_loop().getaddrinfo(
            host, None, type=socket.SOCK_DGRAM
        )
    except OSError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
            translation_placeholders={"error": str(err)},
        ) from err
    return str(found[0][4][0])
