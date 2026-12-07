"""Add a door station by its address and an account; sign in again when refused."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from aiohikvision import (
    DoorStationInfo,
    HikvisionError,
    NotADoorStation,
    RtpParser,
    VideoSource,
    connect,
)
from aiohikvision.isapi.wire.faults import (
    BadCredentials,
    LockedOut,
    NotIsapi,
    Unreachable,
)
from homeassistant.components import webhook
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.const import (
    CONF_DEVICE_ID,
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    CONF_WEBHOOK_ID,
)
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    DeviceSelector,
    DeviceSelectorConfig,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
)
import probatio

from .const import (
    CONF_DO_NOT_DISTURB,
    CONF_OPEN_DOOR,
    CONF_RTP_PARSER,
    CONF_VIDEO_SOURCE,
    CONF_VOICEMAIL,
    CONF_VOICEMAIL_DELAY,
    CONF_VOICEMAIL_GREETING,
    CONF_VOICEMAIL_TTS,
    DEFAULT_PORT,
    DEFAULT_USERNAME,
    DOMAIN,
    MOBILE_APP,
    SUBENTRY_EXTENSION,
)
from .sip import (
    DEFAULT_RTP_PARSER,
    DEFAULT_VIDEO_SOURCE,
    async_install_choices,
    call_choices,
)
from .voicemail import (
    DEFAULT_DELAY,
    MAX_DELAY,
    MIN_DELAY,
    RING_MARGIN,
    VoicemailOptions,
)

_LOGGER = logging.getLogger(__name__)

USER_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST): str,
        probatio.Required(CONF_USERNAME, default=DEFAULT_USERNAME): str,
        probatio.Required(CONF_PASSWORD): str,
    }
)
# What each refusal of the device shows, the most specific first
ERRORS: tuple[tuple[type[HikvisionError], str], ...] = (
    (BadCredentials, "invalid_auth"),
    (LockedOut, "locked_out"),
    (NotADoorStation, "not_door_station"),
    (NotIsapi, "not_isapi"),
    (Unreachable, "cannot_connect"),
)
REAUTH_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_USERNAME): str,
        probatio.Required(CONF_PASSWORD): str,
    }
)

# What an extension may do: changed at any time (reconfigure)
EXTENSION_SETTINGS = {
    probatio.Required(CONF_DO_NOT_DISTURB, default=False): bool,
    probatio.Required(CONF_OPEN_DOOR, default=True): bool,
}
EXTENSION_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_DEVICE_ID): DeviceSelector(
            DeviceSelectorConfig(integration=MOBILE_APP)
        ),
        **EXTENSION_SETTINGS,
    }
)
EXTENSION_SETTINGS_SCHEMA = probatio.Schema(EXTENSION_SETTINGS)

# How the door station's calls are read: aiohikvision's choices, by their strings
OPTIONS_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_RTP_PARSER, default=DEFAULT_RTP_PARSER): SelectSelector(
            SelectSelectorConfig(
                options=[choice.value for choice in RtpParser],
                translation_key=CONF_RTP_PARSER,
                mode=SelectSelectorMode.LIST,
            )
        ),
        probatio.Required(
            CONF_VIDEO_SOURCE, default=DEFAULT_VIDEO_SOURCE
        ): SelectSelector(
            SelectSelectorConfig(
                options=[choice.value for choice in VideoSource],
                translation_key=CONF_VIDEO_SOURCE,
                mode=SelectSelectorMode.LIST,
            )
        ),
        # Voicemail: off by default; after the delay, the greeting, then the message
        probatio.Required(CONF_VOICEMAIL, default=False): BooleanSelector(),
        probatio.Required(CONF_VOICEMAIL_DELAY, default=DEFAULT_DELAY): NumberSelector(
            NumberSelectorConfig(
                min=MIN_DELAY,
                max=MAX_DELAY,
                step=1,
                unit_of_measurement="s",
                mode=NumberSelectorMode.BOX,
            )
        ),
        probatio.Optional(CONF_VOICEMAIL_TTS): EntitySelector(
            EntitySelectorConfig(domain="tts")
        ),
        probatio.Optional(CONF_VOICEMAIL_GREETING): TextSelector(
            TextSelectorConfig(multiline=True)
        ),
    }
)


class IndoorStationConfigFlow(ConfigFlow, domain=DOMAIN):
    """The config flow of a door station."""

    VERSION = 1
    # 1.2: the id of its webhook (async_migrate_entry gives it to older entries)
    MINOR_VERSION = 2

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> IndoorStationOptionsFlow:
        """Return the options of a door station: how its calls are read."""
        return IndoorStationOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Return the subentries of a door station: the phones that ring with it."""
        return {SUBENTRY_EXTENSION: ExtensionSubentryFlow}

    async def _read(
        self, data: Mapping[str, Any]
    ) -> tuple[DoorStationInfo | None, str | None]:
        """Read what the door station is, or the error to show."""
        try:
            hik = await connect(
                data[CONF_HOST],
                data[CONF_USERNAME],
                data[CONF_PASSWORD],
                session=async_get_clientsession(self.hass),
                port=data.get(CONF_PORT, DEFAULT_PORT),
            )
            if hik.door_station is None:
                raise NotADoorStation(f"{hik.model} is no video intercom")
            return hik.door_station.info, None
        except HikvisionError as err:
            for fault, error in ERRORS:
                if isinstance(err, fault):
                    return None, error
            _LOGGER.exception("Unexpected answer of %s", data[CONF_HOST])
            return None, "unknown"

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the door station's address and account."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**user_input, CONF_HOST: user_input[CONF_HOST].strip()}
            info, error = await self._read(data)
            if info is not None:
                await self.async_set_unique_id(info.identity.stable_id)
                self._abort_if_unique_id_configured(
                    updates={CONF_HOST: data[CONF_HOST]}
                )
                return self.async_create_entry(
                    title=info.identity.name,
                    # The webhook's id is a secret: the path its events are posted to
                    data={
                        **data,
                        CONF_PORT: DEFAULT_PORT,
                        CONF_WEBHOOK_ID: webhook.async_generate_id(),
                    },
                )
            errors["base"] = error or "unknown"
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start over when the door station refuses the stored account."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the account again."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**entry.data, **user_input}
            info, error = await self._read(data)
            if info is not None:
                await self.async_set_unique_id(info.identity.stable_id)
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(
                    entry, data_updates=user_input
                )
            errors["base"] = error or "unknown"
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=self.add_suggested_values_to_schema(
                REAUTH_SCHEMA, {CONF_USERNAME: entry.data[CONF_USERNAME]}
            ),
            description_placeholders={"host": entry.data[CONF_HOST]},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the address or the account of the door station."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            changes = {**user_input, CONF_HOST: user_input[CONF_HOST].strip()}
            info, error = await self._read({**entry.data, **changes})
            if info is not None:
                await self.async_set_unique_id(info.identity.stable_id)
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(entry, data_updates=changes)
            errors["base"] = error or "unknown"
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                USER_SCHEMA, user_input or dict(entry.data)
            ),
            errors=errors,
        )


class ExtensionSubentryFlow(ConfigSubentryFlow):
    """A phone with the Home Assistant app as an extension of the door station.

    Adding or changing an extension does not reload the door station: a call in
    progress goes on, and the next ring reads the extensions as they are.
    """

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Choose a phone, and what it may do."""
        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID]
            taken = (sub.unique_id for sub in self._get_entry().subentries.values())
            if device_id in taken:
                return self.async_abort(reason="already_configured")
            device = dr.async_get(self.hass).async_get(device_id)
            name = (device.name_by_user or device.name) if device else None
            return self.async_create_entry(
                title=name or device_id, data=user_input, unique_id=device_id
            )
        return self.async_show_form(step_id="user", data_schema=EXTENSION_SCHEMA)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change what the phone may do; another phone is another extension."""
        subentry = self._get_reconfigure_subentry()
        if user_input is not None:
            return self.async_update_and_abort(
                self._get_entry(), subentry, data_updates=user_input
            )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                EXTENSION_SETTINGS_SCHEMA, dict(subentry.data)
            ),
        )


class IndoorStationOptionsFlow(OptionsFlow):
    """How a door station's calls are read, and its voicemail.

    What reads their sound and their video; whether Home Assistant answers the rings
    nobody answers. Saved options apply from the next call, without a reload: a call
    goes on.
    """

    def _ring_time(self) -> int | None:
        """Return how long the door station rings Home Assistant, once loaded."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return None
        ring_time: int | None = entry.runtime_data.ring_time
        return ring_time

    def _voicemail_errors(
        self, voicemail: VoicemailOptions, ring_time: int | None
    ) -> dict[str, str]:
        """Return what keeps the voicemail of the options from working."""
        errors: dict[str, str] = {}
        if not voicemail.enabled:
            return errors
        if voicemail.greeting and voicemail.tts is None:
            errors[CONF_VOICEMAIL_TTS] = "voicemail_needs_tts"
        if ring_time is not None and voicemail.delay + RING_MARGIN > ring_time:
            errors[CONF_VOICEMAIL_DELAY] = "voicemail_delay_too_long"
        return errors

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the implementations and the voicemail.

        An implementation not installed is installed, or refused; a voicemail that
        would answer after the door gives up ringing is refused.
        """
        errors: dict[str, str] = {}
        ring_time = self._ring_time()
        if user_input is not None:
            errors = self._voicemail_errors(VoicemailOptions.of(user_input), ring_time)
            if not errors:
                if await async_install_choices(self.hass, call_choices(user_input)):
                    return self.async_create_entry(data=user_input)
                errors["base"] = "aiortc_not_installed"
        rtp_parser, video_source = call_choices(self.config_entry.options)
        voicemail = VoicemailOptions.of(self.config_entry.options)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                OPTIONS_SCHEMA,
                user_input
                or {
                    CONF_RTP_PARSER: rtp_parser,
                    CONF_VIDEO_SOURCE: video_source,
                    CONF_VOICEMAIL: voicemail.enabled,
                    CONF_VOICEMAIL_DELAY: voicemail.delay,
                    # Unset, the fields stay empty
                    **({CONF_VOICEMAIL_TTS: voicemail.tts} if voicemail.tts else {}),
                    **(
                        {CONF_VOICEMAIL_GREETING: voicemail.greeting}
                        if voicemail.greeting
                        else {}
                    ),
                },
            ),
            errors=errors,
            description_placeholders={
                "ring_time": str(ring_time) if ring_time is not None else "?",
                "margin": str(RING_MARGIN),
            },
        )
