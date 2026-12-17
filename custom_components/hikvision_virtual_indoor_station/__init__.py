"""Hikvision Virtual Indoor Station: Home Assistant as a door station's indoor station.

Each entry is a door station. Its calls, when its options turn them on, come over SIP,
to a server shared by all entries (sip.py); everything else (identity, doors, picture,
speaker, settings, load) is ISAPI, through aiohikvision's DoorStation. The entities and
the cards read and command an IndoorStation (station.py).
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
from typing import Any

from aiohikvision import (
    DoorStation,
    EventMonitor,
    Hikvision,
    HikvisionError,
    NotADoorStation,
    ScreenLimits,
    Setting,
    Stream,
    Streaming,
    SubModule,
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
from .const import (
    CONF_MOTION_PERIOD,
    CONF_SIP,
    DEFAULT_PORT,
    DOMAIN,
    MOTION_PERIODS,
    sip_enabled,
)
from .coordinator import (
    AccessCoordinator,
    Health,
    HealthCoordinator,
    Settings,
    SettingsCoordinator,
    read_settings,
)
from .dashboard import async_offer_the_frontend
from .groups import (
    CONF_HIDDEN_GROUPS,
    CONF_HIDDEN_SUB_MODULES,
    CONF_READ_SUB_MODULES,
    CONF_SHOWN_GROUPS,
    ENTITY_GROUPS,
    TOUCH_SCREEN_GROUP,
    read_sub_modules,
    screen_module,
    settings_kept,
    shown_groups,
)
from .motion import MotionLog
from .phones import Phones
from .screen import ScreenCoordinator, ScreenCopies, ScreenState, read_screen
from .setting import SETTING_KEYS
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
    """Reach the door station, then hear its calls if its options want them."""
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
        streaming, streams = await _streaming(hik)
        load = await door.read_health()
        # What it offers is read once (its capabilities); their values are followed
        # A sub module the options remove is not read: its settings, its screen
        offered = await door.read_settings()
        settings, screen_kept = _sub_modules_kept(info.sub_modules, offered, entry)
        values = await read_settings(door, settings, info.inputs)
        access = await _access_log(door)
        screen_limits, screen = await _touch_screen(door, screen_kept=screen_kept)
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
    station.offered_settings = offered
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
    await _follow_screen(station, screen_limits, screen)
    if station.sip_enabled:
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
    # The groups its options hide have no entities, and a device they remove is gone:
    # those of before go
    station.async_remove_hidden()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.debug("%s", "\n  ".join(station.summary()))
    return True


async def _streaming(hik: Hikvision) -> tuple[Streaming, tuple[Stream, ...]]:
    """Return the streaming of the door station, and the streams it lists.

    A door station has a camera: the library streams it even when its capabilities
    show no video (no isSupportSnapshot, no VideoCap), and makes its camera of the
    streams it lists (none when it lists none).
    """
    if hik.device.streaming is not None:
        return hik.device.streaming, hik.camera.streams if hik.camera else ()
    # A door station by its device type alone (VIS), whose capabilities show neither
    # video nor calls: the library made no streaming, so it is asked here, as the
    # library asks one that shows no video (shown=False)
    streaming = Streaming(hik.device.link, shown=False)
    return streaming, await streaming.streams()


def _sub_modules_kept(
    modules: tuple[SubModule, ...],
    settings: tuple[Setting, ...],
    entry: IndoorStationConfigEntry,
) -> tuple[tuple[Setting, ...], bool]:
    """Return the settings read, and whether the touch screen is, as the options say.

    Only those that are entities (SETTING_KEYS) are read: the door station may offer
    many more, each a request at every poll. The settings of a sub module the options
    do not read are not read; nor is the touch screen then (one of a door station that
    lists no sub module is).
    """
    read = read_sub_modules(entry.options)
    screen = screen_module(modules, settings)
    screen_kept = screen is None or str(screen.id) in read
    entities = tuple(setting for setting in settings if setting.key in SETTING_KEYS)
    return settings_kept(entities, read), screen_kept


async def _touch_screen(
    door: DoorStation, *, screen_kept: bool
) -> tuple[ScreenLimits | None, ScreenState | None]:
    """Return what its touch screen takes, and what it shows when the options keep it.

    Neither is read of a screen whose sub module the options remove.
    """
    if not screen_kept:
        return None, None
    limits = await door.screen.limits()
    if limits is None:
        return None, None
    return limits, await read_screen(door)


async def _follow_screen(
    station: IndoorStation, limits: ScreenLimits | None, screen: ScreenState | None
) -> None:
    """Follow its touch screen, when it has one the options keep.

    The copies of the pictures it no longer has are deleted.
    """
    if limits is None or screen is None:
        return
    station.screen = ScreenCoordinator(
        station.hass, station.entry, station.door, limits
    )
    station.screen.async_set_updated_data(screen)
    await station.screen_copies.async_keep({picture.id for picture in screen.pictures})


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

    A phone changed too: harmless. Its calls (SIP) turned on or off, groups of entities
    shown or hidden, and sub modules kept or removed, reload the entry, which creates
    them as they now are.
    """
    station = entry.runtime_data
    if (
        sip_enabled(entry.options) != station.sip_enabled
        or shown_groups(entry.options) != station.shown_groups
        or read_sub_modules(entry.options) != station.read_sub_modules
    ):
        hass.config_entries.async_schedule_reload(entry.entry_id)
        return
    if station.sip is not None:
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

    1.5 keeps the touch screen removed where 2026.12.8b2 hid its group: the options keep
    or remove sub modules, the screen's among them, no longer a group of entities.

    1.6 saves the groups shown, and the sub modules read, none by default: an entry of
    before shows every group but those it hid, and reads the touch screen's sub module
    unless it removed it.

    1.7 turns the calls (SIP) on where they were: every entry of before has them, and
    only a door station added from then on starts without.
    """
    # Home Assistant refuses an entry of a later major version before asking here; one
    # of a later minor version reads as this one
    # 3 to 7: the minor versions of config_flow.py's MINOR_VERSION
    if entry.minor_version < 3:
        data = {k: v for k, v in entry.data.items() if k != CONF_WEBHOOK_ID}
        hass.config_entries.async_update_entry(entry, data=data, minor_version=3)
    if entry.minor_version < 4:
        options = dict(entry.options)
        if options.get(CONF_MOTION_PERIOD, MOTION_PERIODS[0]) not in MOTION_PERIODS:
            options[CONF_MOTION_PERIOD] = MOTION_PERIODS[0]
        hass.config_entries.async_update_entry(entry, options=options, minor_version=4)
    if entry.minor_version < 5:
        hass.config_entries.async_update_entry(
            entry, options=_screen_as_sub_module(hass, entry), minor_version=5
        )
    if entry.minor_version < 6:
        hass.config_entries.async_update_entry(
            entry, options=_shown_as_before(hass, entry), minor_version=6
        )
    if entry.minor_version < 7:
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_SIP: True}, minor_version=7
        )
    return True


def _screen_devices(hass: HomeAssistant, entry: IndoorStationConfigEntry) -> list[str]:
    """Return the ids of the sub modules whose touch screen has a device.

    The device of a screen is <serial>_screen_<id>.
    """
    screen = f"{entry.unique_id}_screen_"
    return [
        identifier.removeprefix(screen)
        for device in dr.async_entries_for_config_entry(
            dr.async_get(hass), entry.entry_id
        )
        for domain, identifier in device.identifiers
        if domain == DOMAIN and identifier.startswith(screen)
    ]


def _screen_as_sub_module(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> dict[str, Any]:
    """Return options whose touch screen hidden as a group (2026.12.8b2) is removed.

    Its sub module is the one its device names: hiding its group left the device in
    place.
    """
    options = dict(entry.options)
    groups = list(options.get(CONF_HIDDEN_GROUPS, ()))
    if TOUCH_SCREEN_GROUP not in groups:
        return options
    groups.remove(TOUCH_SCREEN_GROUP)
    options[CONF_HIDDEN_GROUPS] = groups
    options[CONF_HIDDEN_SUB_MODULES] = _screen_devices(hass, entry)
    return options


def _shown_as_before(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> dict[str, Any]:
    """Return the options of an entry of before 1.6, showing what it showed.

    Every group but those it hid; the touch screen's sub module unless it removed it
    (only the screen's sub module brings entities: another one has nothing to read).
    """
    options = dict(entry.options)
    hidden = set(options.pop(CONF_HIDDEN_GROUPS, ()))
    removed = {str(module) for module in options.pop(CONF_HIDDEN_SUB_MODULES, ())}
    options[CONF_SHOWN_GROUPS] = [
        group for group in ENTITY_GROUPS if group not in hidden
    ]
    options[CONF_READ_SUB_MODULES] = [
        module for module in _screen_devices(hass, entry) if module not in removed
    ]
    return options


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
