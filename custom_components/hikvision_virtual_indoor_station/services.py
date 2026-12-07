"""The actions: the pictures of a door station's touch screen, and its ringback tone.

Adding a picture reads a file Home Assistant may read (allowlist_external_dirs, or its
configuration folder), makes it a JPG the door station takes (screen.screen_picture) and
adds it; removing one deletes it by the name the screen's select shows. Setting the
ringback tone reads a sound file the same way and makes it the WAV the door station
takes (ringback.ringback_wav); removing it leaves the door station with none.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Final

from homeassistant.const import ATTR_NAME
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, service
import probatio

from .const import DOMAIN
from .ringback import ringback_name, ringback_wav
from .screen import picture_name, screen_picture

if TYPE_CHECKING:
    from .station import IndoorStation

SERVICE_ADD_PICTURE: Final = "add_screen_picture"
SERVICE_REMOVE_PICTURE: Final = "remove_screen_picture"
SERVICE_SET_RINGBACK: Final = "set_ringback_tone"
SERVICE_REMOVE_RINGBACK: Final = "remove_ringback_tone"
ATTR_CONFIG_ENTRY_ID: Final = "config_entry_id"
ATTR_FILE: Final = "file"
ATTR_SHOW: Final = "show"
ATTR_PICTURE: Final = "picture"

ADD_PICTURE_SCHEMA: Final = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_FILE): cv.string,
        probatio.Optional(ATTR_NAME): cv.string,
        probatio.Optional(ATTR_SHOW, default=True): cv.boolean,
    }
)
REMOVE_PICTURE_SCHEMA: Final = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_PICTURE): cv.string,
    }
)
SET_RINGBACK_SCHEMA: Final = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_FILE): cv.string,
        probatio.Optional(ATTR_NAME): cv.string,
    }
)
REMOVE_RINGBACK_SCHEMA: Final = probatio.Schema(
    {probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string}
)


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the actions, once for every door station."""

    async def add_picture(call: ServiceCall) -> None:
        await _async_add_picture(hass, call)

    async def remove_picture(call: ServiceCall) -> None:
        await _async_remove_picture(hass, call)

    async def set_ringback(call: ServiceCall) -> None:
        await _async_set_ringback(hass, call)

    async def remove_ringback(call: ServiceCall) -> None:
        await _station(hass, call).async_remove_ringback()

    hass.services.async_register(
        DOMAIN, SERVICE_ADD_PICTURE, add_picture, schema=ADD_PICTURE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_REMOVE_PICTURE, remove_picture, schema=REMOVE_PICTURE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_RINGBACK, set_ringback, schema=SET_RINGBACK_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_REMOVE_RINGBACK,
        remove_ringback,
        schema=REMOVE_RINGBACK_SCHEMA,
    )


def _station(hass: HomeAssistant, call: ServiceCall) -> IndoorStation:
    """Return the station of the door station an action names, once it is set up."""
    entry = service.async_get_config_entry(
        hass, DOMAIN, call.data[ATTR_CONFIG_ENTRY_ID]
    )
    station: IndoorStation = entry.runtime_data
    return station


def _allowed_file(hass: HomeAssistant, call: ServiceCall) -> Path:
    """Return the file an action names; one Home Assistant may not read is refused."""
    path = Path(call.data[ATTR_FILE])
    if not hass.config.is_allowed_path(str(path)):
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="path_not_allowed",
            translation_placeholders={"path": str(path)},
        )
    return path


async def _async_add_picture(hass: HomeAssistant, call: ServiceCall) -> None:
    """Add a picture to the screen of a door station, and show it unless told not to."""
    station = _station(hass, call)
    limits = station.screen_limits
    path = _allowed_file(hass, call)

    def prepare() -> bytes:
        return screen_picture(path.read_bytes(), limits)

    try:
        jpeg = await hass.async_add_executor_job(prepare)
    except (OSError, ValueError) as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="picture_unreadable",
            translation_placeholders={"path": str(path), "error": str(err)},
        ) from err
    name = picture_name(call.data.get(ATTR_NAME) or path.name)
    await station.async_add_picture(name, jpeg, show=call.data[ATTR_SHOW])


async def _async_remove_picture(hass: HomeAssistant, call: ServiceCall) -> None:
    """Delete a picture of the screen of a door station, by its name."""
    station = _station(hass, call)
    name: str = call.data[ATTR_PICTURE]
    picture = station.require_screen().data.named(name)
    if picture is None:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unknown_picture",
            translation_placeholders={"picture": name},
        )
    await station.async_remove_picture(picture)


async def _async_set_ringback(hass: HomeAssistant, call: ServiceCall) -> None:
    """Make a sound file the ringback tone of a door station."""
    station = _station(hass, call)
    path = _allowed_file(hass, call)
    limits = await station.async_ringback_limits()

    def prepare() -> bytes:
        return ringback_wav(path.read_bytes(), limits)

    try:
        sound = await hass.async_add_executor_job(prepare)
    except (OSError, ValueError) as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="sound_unreadable",
            translation_placeholders={"path": str(path), "error": str(err)},
        ) from err
    name = ringback_name(call.data.get(ATTR_NAME) or path.name, limits.max_name_length)
    await station.async_set_ringback(name, sound)
