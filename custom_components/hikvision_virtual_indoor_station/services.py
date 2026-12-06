"""The actions of the integration: the pictures of a door station's touch screen.

Adding one reads a picture Home Assistant may read (allowlist_external_dirs, or its
configuration folder), makes it a JPG the door station takes (screen.screen_picture) and
adds it; removing one deletes it by the name the screen's select shows.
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
from .screen import picture_name, screen_picture

if TYPE_CHECKING:
    from .station import IndoorStation

SERVICE_ADD_PICTURE: Final = "add_screen_picture"
SERVICE_REMOVE_PICTURE: Final = "remove_screen_picture"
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


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the actions, once for every door station."""

    async def add_picture(call: ServiceCall) -> None:
        await _async_add_picture(hass, call)

    async def remove_picture(call: ServiceCall) -> None:
        await _async_remove_picture(hass, call)

    hass.services.async_register(
        DOMAIN, SERVICE_ADD_PICTURE, add_picture, schema=ADD_PICTURE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_REMOVE_PICTURE, remove_picture, schema=REMOVE_PICTURE_SCHEMA
    )


def _station(hass: HomeAssistant, call: ServiceCall) -> IndoorStation:
    """Return the station of the door station an action names, once it is set up."""
    entry = service.async_get_config_entry(
        hass, DOMAIN, call.data[ATTR_CONFIG_ENTRY_ID]
    )
    station: IndoorStation = entry.runtime_data
    return station


async def _async_add_picture(hass: HomeAssistant, call: ServiceCall) -> None:
    """Add a picture to the screen of a door station, and show it unless told not to."""
    station = _station(hass, call)
    limits = station.screen_limits
    path = Path(call.data[ATTR_FILE])
    if not hass.config.is_allowed_path(str(path)):
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="path_not_allowed",
            translation_placeholders={"path": str(path)},
        )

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
