"""Hikvision Virtual Indoor Station: Home Assistant as a door station's indoor station.

Each entry is a door station. Its calls come over SIP, to a server shared by all entries
(sip.py); everything else (identity, doors, picture, speaker, settings, load) is ISAPI,
through aiohikvision's DoorStation. The entities and the cards read and command an
IndoorStation (station.py). Its events come over its alert stream and over the entry's
webhook, where its notification hosts post them once a repair points one there.
"""

from __future__ import annotations

import asyncio
from http import HTTPStatus
import logging
import socket
from typing import Final

from aiohikvision import (
    AlarmServer,
    DoorStation,
    EventMonitor,
    EventSource,
    Hikvision,
    HikvisionError,
    NotADoorStation,
    Setting,
    connect,
)
from aiohikvision.isapi.wire.faults import BadCredentials, LockedOut, Unsupported
from aiohttp import hdrs, web
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    CONF_WEBHOOK_ID,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryError,
    ConfigEntryNotReady,
)
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    issue_registry as ir,
)
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from . import live, services, sip, websocket
from .const import DEFAULT_PORT, DOMAIN, WEBHOOK_MAX_BODY
from .coordinator import (
    AccessCoordinator,
    Health,
    HealthCoordinator,
    Settings,
    SettingsCoordinator,
    read_settings,
)
from .dashboard import async_offer_the_frontend
from .motion import MotionLog
from .phones import Phones
from .screen import ScreenCoordinator, ScreenCopies, read_screen
from .station import IndoorStation
from .visits import VisitLog

_LOGGER = logging.getLogger(__name__)
# A notification host that posts nowhere, as Hikvision devices list an unused one (and
# their web page's Reset leaves it): address 0.0.0.0, port 80, path /, HTTP
UNUSED_HOST: Final = ("0.0.0.0", 80, "/", "http")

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
    # HTTP runs: the webhook, a dependency, needs it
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
        streams = hik.camera.streams if hik.camera else ()
        motion = _motion_of(hik.events)
        load = await door.read_health()
        # What it offers is read once (its capabilities); their values are followed
        settings = await door.read_settings()
        values = await read_settings(
            door, settings, info.inputs, motion[0].events if motion else None
        )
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
    station.device, station.streaming = device, device.streaming
    station.streams = streams
    station.events, station.motion = motion or (None, None)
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
    _follow_motion(hass, entry, station)
    _receive_events(hass, entry, station)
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
    station.settings = SettingsCoordinator(
        hass,
        entry,
        door,
        settings,
        station.events.events if station.events is not None else None,
    )
    station.settings.async_set_updated_data(values)
    entry.async_on_unload(station.settings.async_add_listener(station.inputs_changed))
    entry.async_on_unload(
        station.settings.async_add_listener(station.async_check_clock)
    )
    station.async_check_clock()
    entry.async_on_unload(
        station.settings.async_add_listener(station.async_check_priority)
    )
    station.async_check_priority()
    entry.async_on_unload(
        station.settings.async_add_listener(station.async_check_webhook)
    )
    station.async_check_webhook()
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


def _motion_of(
    events: EventMonitor | None,
) -> tuple[EventMonitor, EventSource] | None:
    """Return its events and, of them, the motion of its camera; None without it."""
    motion = (
        next((source for source in events.sources if source.kind == "motion"), None)
        if events is not None
        else None
    )
    if events is None or motion is None:
        return None
    return events, motion


def _follow_motion(
    hass: HomeAssistant, entry: IndoorStationConfigEntry, station: IndoorStation
) -> None:
    """Keep its alert stream open while it notifies the motion of its camera.

    The stream ends with the entry; a door station that refuses it (or has none) leaves
    the motion sensor unavailable, unless it posts to the webhook. Each detection goes
    to its motion log.
    """
    events, motion = station.events, station.motion
    if events is None or motion is None:
        return
    entry.async_on_unload(station.motion_log.async_follow(events, motion))
    entry.async_create_background_task(
        hass, events.run(), f"{DOMAIN} alert stream {entry.entry_id}"
    )


def _receive_events(
    hass: HomeAssistant, entry: IndoorStationConfigEntry, station: IndoorStation
) -> None:
    """Hear the events the door station posts to the entry's webhook, until unloaded.

    Only from the local network, by POST, as its notification hosts post. Each body
    goes to its event monitor, as the frames of its alert stream do: its states, the
    motion sensor and the motion log. It is always answered 200 (the door station posts
    again otherwise), unless it is too large to be a notification.
    """
    webhook_id: str = entry.data[CONF_WEBHOOK_ID]

    async def async_receive(
        hass: HomeAssistant, webhook_id: str, request: web.Request
    ) -> web.Response:
        body = b""
        while chunk := await request.content.read(WEBHOOK_MAX_BODY + 1 - len(body)):
            body += chunk
            if len(body) > WEBHOOK_MAX_BODY:
                return web.Response(status=HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        if station.events is not None and station.hears_webhook:
            taken = station.events.push(
                body, request.headers.get(hdrs.CONTENT_TYPE, "")
            )
            _LOGGER.debug("%s posted %d event(s)", entry.title, taken)
        elif station.events is not None:
            _LOGGER.debug(
                "%s posted events, left: aiohikvision before 0.2.5 takes no posts",
                entry.title,
            )
        return web.Response(status=HTTPStatus.OK)

    webhook.async_register(
        hass,
        DOMAIN,
        f"{entry.title} events",
        webhook_id,
        async_receive,
        local_only=True,
        allowed_methods=(hdrs.METH_POST,),
    )
    entry.async_on_unload(lambda: webhook.async_unregister(hass, webhook_id))


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Bring an entry of an older version up to date.

    1.2 holds the id of its webhook (a secret: the path the door station posts to).
    """
    # Home Assistant refuses an entry of a later major version before asking here; one
    # of a later minor version reads as this one
    if entry.minor_version < 2:
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_WEBHOOK_ID: webhook.async_generate_id()},
            minor_version=2,
        )
    return True


async def _async_entry_updated(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> None:
    """Answer the next calls as the options now say (a phone changed too: harmless)."""
    station = entry.runtime_data
    if station.sip is not None:  # pragma: no branch  # attached before this listener
        station.sip.update(station)
    await sip.async_check_choices(hass, entry)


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

    Its visits, its motion, its pictures' copies, the repair issue of its options, and
    the notification host that posts to its webhook.
    """
    await _async_free_webhook_host(hass, entry)
    await VisitLog(hass, entry.entry_id).async_remove()
    await MotionLog(hass, entry.entry_id).async_remove()
    ir.async_delete_issue(hass, DOMAIN, sip.missing_issue_id(entry))
    assert entry.unique_id is not None  # the serial of the door station (config flow)
    await ScreenCopies(hass, entry.unique_id).async_remove()


async def _async_free_webhook_host(
    hass: HomeAssistant, entry: IndoorStationConfigEntry
) -> None:
    """Free the door station's notification host that posts to the entry's webhook.

    Nothing hears that webhook once the entry is gone: the host goes back to how the
    door station lists an unused one (its web page's Reset), the others as they are.
    A door station that cannot be reached or refuses keeps it: the removal goes on.
    """
    webhook_id: str | None = entry.data.get(CONF_WEBHOOK_ID)
    if webhook_id is None:
        return
    path = webhook.async_generate_path(webhook_id)
    hik: Hikvision | None = None
    try:
        hik = await connect(
            entry.data[CONF_HOST],
            entry.data[CONF_USERNAME],
            entry.data[CONF_PASSWORD],
            session=async_get_clientsession(hass),
            port=entry.data.get(CONF_PORT, DEFAULT_PORT),
            trusted=True,
        )
        if hik.events is not None:
            events = hik.events.events
            for server in await events.alarm_servers():
                if server.path == path:
                    await events.set_alarm_server(AlarmServer(server.id, *UNUSED_HOST))
    except HikvisionError as err:
        _LOGGER.warning(
            "%s keeps a notification host posting to its webhook: %s", entry.title, err
        )
    finally:
        if hik is not None:
            await hik.close()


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
