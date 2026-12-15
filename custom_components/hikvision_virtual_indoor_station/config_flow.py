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
    SubModule,
    VideoSource,
    connect,
)
from aiohikvision.isapi.wire.faults import (
    BadCredentials,
    LockedOut,
    NotIsapi,
    Unreachable,
)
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
)
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    DeviceSelector,
    DeviceSelectorConfig,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
)
import probatio

from .const import (
    CARD_AUTO,
    CARD_BEHAVIOUR,
    CARD_COLUMNS,
    CARD_ROWS,
    CARD_SHOW,
    CARD_TALK_MODES,
    CARD_VIDEO,
    CHART_DAYS,
    CONF_CARD,
    CONF_CHART_DAYS,
    CONF_DO_NOT_DISTURB,
    CONF_MOTION_PERIOD,
    CONF_OPEN_DOOR,
    CONF_RTP_PARSER,
    CONF_SIP,
    CONF_VIDEO_SOURCE,
    CONF_VOICEMAIL,
    CONF_VOICEMAIL_DELAY,
    CONF_VOICEMAIL_GREETING,
    CONF_VOICEMAIL_TTS,
    DEFAULT_CHART_DAYS,
    DEFAULT_MOTION_PERIOD,
    DEFAULT_PORT,
    DEFAULT_USERNAME,
    DOMAIN,
    MOBILE_APP,
    MOTION_PERIODS,
    SUBENTRY_EXTENSION,
    sip_enabled,
)
from .groups import (
    CONF_READ_SUB_MODULES,
    CONF_SHOWN_GROUPS,
    ENTITY_GROUPS,
    read_sub_modules,
    shown_groups,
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
# Whether its calls come to Home Assistant (SIP): off unless asked for. An option, which
# adding a door station asks too
SIP_SCHEMA = probatio.Schema({probatio.Required(CONF_SIP, default=False): bool})
ADD_SCHEMA = USER_SCHEMA.extend(SIP_SCHEMA.schema)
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

# The steps of the options, each saved on its own: whether its calls come here (SIP);
# with them on, how their sound and video are read, and the voicemail (CALL_STEPS); the
# charts, the defaults of the cards, the groups of entities; then the sub modules
# plugged into it, when it lists any (SUB_MODULES_STEP)
CALL_STEPS = ["calls", "voicemail"]
OPTIONS_MENU = ["charts", CONF_CARD, "entities"]
SUB_MODULES_STEP = "sub_modules"
# The field of the groups of entities shown: each one checked, in a list
GROUPS = "groups"
# The field of the sub modules kept: each one checked, in a list
SUB_MODULES = "sub_modules"


def _numbers(numbers: range, translation_key: str) -> SelectSelector:
    """Return a list of the card's form: automatic, then the numbers."""
    return SelectSelector(
        SelectSelectorConfig(
            options=[CARD_AUTO, *(str(number) for number in numbers)],
            translation_key=translation_key,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _checked(keys: tuple[str, ...], translation_key: str) -> SelectSelector:
    """Return a list of checkboxes, one per key of the card's that is on or off."""
    return SelectSelector(
        SelectSelectorConfig(
            options=list(keys),
            multiple=True,
            translation_key=translation_key,
            mode=SelectSelectorMode.LIST,
        )
    )


# What a card does unless told otherwise (the card's own defaults)
CARD_DEFAULTS: dict[str, Any] = {
    "talk_mode": CARD_TALK_MODES[0],
    "mute_while_talking": True,
    "video": CARD_VIDEO[0],
    "always_live": False,
    **dict.fromkeys(CARD_SHOW, True),
}
# The fields of the form that check some of the card's keys, each a list of them: how
# the card behaves, and what it shows (saved as the card's own keys, True or False)
CARD_CHECKED: dict[str, tuple[str, ...]] = {
    "behaviour": CARD_BEHAVIOUR,
    "show": CARD_SHOW,
}

# The defaults of the door station's cards: the fields of the card's editor, but the
# door station; a card's own configuration overrides each
CARD_SCHEMA = probatio.Schema(
    {
        probatio.Required(
            "talk_mode", default=CARD_DEFAULTS["talk_mode"]
        ): SelectSelector(
            SelectSelectorConfig(
                options=list(CARD_TALK_MODES),
                translation_key="talk_mode",
                mode=SelectSelectorMode.LIST,
            )
        ),
        probatio.Required("video", default=CARD_DEFAULTS["video"]): SelectSelector(
            SelectSelectorConfig(
                options=list(CARD_VIDEO),
                translation_key="video",
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
        probatio.Required("behaviour", default=[]): _checked(
            CARD_BEHAVIOUR, "card_behaviour"
        ),
        probatio.Optional("shortcuts"): EntitySelector(
            EntitySelectorConfig(multiple=True)
        ),
        probatio.Required("show", default=[]): _checked(CARD_SHOW, "card_show"),
        probatio.Required("columns", default=CARD_AUTO): _numbers(
            CARD_COLUMNS, "columns"
        ),
        probatio.Required("rows", default=CARD_AUTO): _numbers(CARD_ROWS, "rows"),
    }
)

# How the door station's calls are read: aiohikvision's choices, by their strings
CALLS_SCHEMA = probatio.Schema(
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
    }
)

# Voicemail: off by default; after the delay, the greeting, then the message
VOICEMAIL_SCHEMA = probatio.Schema(
    {
        # A checkbox (a plain boolean), as the cards' lists
        probatio.Required(CONF_VOICEMAIL, default=False): bool,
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
# The voicemail's options: those the form leaves out (no voice, no greeting) are unset
VOICEMAIL_KEYS = (
    CONF_VOICEMAIL,
    CONF_VOICEMAIL_DELAY,
    CONF_VOICEMAIL_TTS,
    CONF_VOICEMAIL_GREETING,
)

# The groups of entities shown, each a section of the door station's web page: saved as
# those hidden (groups.py)
ENTITIES_SCHEMA = probatio.Schema(
    {
        probatio.Required(GROUPS, default=[]): SelectSelector(
            SelectSelectorConfig(
                options=list(ENTITY_GROUPS),
                multiple=True,
                translation_key="entity_groups",
                mode=SelectSelectorMode.LIST,
            )
        ),
    }
)

# The charts: the days they cover and the motion's periods, saved as numbers
CHARTS_SCHEMA = probatio.Schema(
    {
        probatio.Required(
            CONF_CHART_DAYS, default=str(DEFAULT_CHART_DAYS)
        ): SelectSelector(
            # Named in the texts: 1 week, 2 weeks, 1 month, 2 months…
            SelectSelectorConfig(
                options=[str(days) for days in CHART_DAYS],
                mode=SelectSelectorMode.DROPDOWN,
                translation_key=CONF_CHART_DAYS,
            )
        ),
        probatio.Required(
            CONF_MOTION_PERIOD, default=str(DEFAULT_MOTION_PERIOD)
        ): SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectOptionDict(value=str(hours), label=f"{hours} h")
                    for hours in MOTION_PERIODS
                ],
                mode=SelectSelectorMode.LIST,
            )
        ),
    }
)


class IndoorStationConfigFlow(ConfigFlow, domain=DOMAIN):
    """The config flow of a door station."""

    VERSION = 1
    # 1.3: no webhook id (async_migrate_entry drops the one 1.2 kept); 1.4: periods of
    # the motion of 4 hours at least (async_migrate_entry makes those of 1 hour 4); 1.5:
    # the touch screen a sub module, no longer a group; 1.6: the groups shown and the
    # sub modules read, none by default (the migration keeps an entry of before as it
    # was); 1.7: whether its calls come here (SIP), off unless asked for (the migration
    # keeps them on for an entry of before)
    MINOR_VERSION = 7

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
        """Ask for its address and account, and whether its calls come here."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**user_input, CONF_HOST: user_input[CONF_HOST].strip()}
            sip = data.pop(CONF_SIP)
            info, error = await self._read(data)
            if info is not None:
                await self.async_set_unique_id(info.identity.stable_id)
                self._abort_if_unique_id_configured(
                    updates={CONF_HOST: data[CONF_HOST]}
                )
                return self.async_create_entry(
                    title=info.identity.name,
                    data={**data, CONF_PORT: DEFAULT_PORT},
                    options={CONF_SIP: sip},
                )
            errors["base"] = error or "unknown"
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(ADD_SCHEMA, user_input),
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
        """Choose a phone, and what it may do; it rings with the calls (SIP) only."""
        if not sip_enabled(self._get_entry().options):
            return self.async_abort(reason="sip_off")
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
    """The options of a door station: a menu of their steps, each saved on its own.

    Whether its calls come here, how their sound and video are read, whether Home
    Assistant answers the rings nobody answers, its charts, and the defaults of its
    cards: one goes to the step to change, the others kept as they are. Saved options
    apply from the next call, without a reload: a call goes on. Turning the calls on or
    off, the groups of entities and the sub modules reload the door station.
    """

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show what can be changed; its sub modules, when it has any.

        How its calls are read and the voicemail only while its calls are on.
        """
        menu = [
            CONF_SIP,
            *(CALL_STEPS if sip_enabled(self.config_entry.options) else ()),
            *OPTIONS_MENU,
            *((SUB_MODULES_STEP,) if self._sub_modules() else ()),
        ]
        return self.async_show_menu(step_id="init", menu_options=menu)

    def _sub_modules(self) -> tuple[SubModule, ...]:
        """Return the sub modules the door station lists, once loaded."""
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return ()
        modules: tuple[SubModule, ...] = entry.runtime_data.info.sub_modules
        return modules

    def _saved(
        self, options: Mapping[str, Any], replaced: tuple[str, ...] = ()
    ) -> ConfigFlowResult:
        """Save the options of a step with the others, these keys replaced by them."""
        kept = {
            key: value
            for key, value in self.config_entry.options.items()
            if key not in replaced
        }
        return self.async_create_entry(data={**kept, **options})

    async def async_step_sip(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose whether its calls come here (SIP); it reloads for the change."""
        if user_input is not None:
            return self._saved(user_input)
        return self.async_show_form(
            step_id=CONF_SIP,
            data_schema=self.add_suggested_values_to_schema(
                SIP_SCHEMA, {CONF_SIP: sip_enabled(self.config_entry.options)}
            ),
            last_step=True,
        )

    async def async_step_calls(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose what reads the calls' sound and video.

        An implementation not installed is installed, or refused.
        """
        errors: dict[str, str] = {}
        if user_input is not None:
            if await async_install_choices(self.hass, call_choices(user_input)):
                return self._saved(user_input)
            errors["base"] = "aiortc_not_installed"
        rtp_parser, video_source = call_choices(self.config_entry.options)
        return self.async_show_form(
            step_id="calls",
            data_schema=self.add_suggested_values_to_schema(
                CALLS_SCHEMA,
                user_input
                or {CONF_RTP_PARSER: rtp_parser, CONF_VIDEO_SOURCE: video_source},
            ),
            errors=errors,
            last_step=True,
        )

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

    async def async_step_voicemail(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose whether Home Assistant answers the rings nobody answers, and how.

        A voicemail that would answer after the door gives up ringing is refused.
        """
        errors: dict[str, str] = {}
        ring_time = self._ring_time()
        if user_input is not None:
            errors = self._voicemail_errors(VoicemailOptions.of(user_input), ring_time)
            if not errors:
                # A voice or a greeting left empty is unset
                return self._saved(user_input, replaced=VOICEMAIL_KEYS)
        voicemail = VoicemailOptions.of(self.config_entry.options)
        return self.async_show_form(
            step_id="voicemail",
            data_schema=self.add_suggested_values_to_schema(
                VOICEMAIL_SCHEMA,
                user_input
                or {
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
            last_step=True,
        )

    async def async_step_charts(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the days the charts cover and the motion's periods."""
        if user_input is not None:
            return self._saved({key: int(value) for key, value in user_input.items()})
        options = self.config_entry.options
        return self.async_show_form(
            step_id="charts",
            data_schema=self.add_suggested_values_to_schema(
                CHARTS_SCHEMA,
                {
                    CONF_CHART_DAYS: str(
                        options.get(CONF_CHART_DAYS, DEFAULT_CHART_DAYS)
                    ),
                    CONF_MOTION_PERIOD: str(
                        options.get(CONF_MOTION_PERIOD, DEFAULT_MOTION_PERIOD)
                    ),
                },
            ),
            last_step=True,
        )

    async def async_step_card(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the defaults of the door station's cards."""
        if user_input is not None:
            return self._saved({CONF_CARD: card_saved(user_input)})
        return self.async_show_form(
            step_id=CONF_CARD,
            data_schema=self.add_suggested_values_to_schema(
                CARD_SCHEMA, card_form(self.config_entry.options.get(CONF_CARD, {}))
            ),
            last_step=True,
        )

    async def async_step_entities(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the groups of entities shown; the door station reloads for them."""
        if user_input is not None:
            checked = user_input[GROUPS]
            return self._saved(
                {
                    CONF_SHOWN_GROUPS: [
                        group for group in ENTITY_GROUPS if group in checked
                    ]
                }
            )
        shown = shown_groups(self.config_entry.options)
        return self.async_show_form(
            step_id="entities",
            data_schema=self.add_suggested_values_to_schema(
                ENTITIES_SCHEMA,
                {GROUPS: [group for group in ENTITY_GROUPS if group in shown]},
            ),
            last_step=True,
        )

    async def async_step_sub_modules(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the sub modules read; the door station reloads for them."""
        modules = [str(module.id) for module in self._sub_modules()]
        if user_input is not None:
            checked = user_input[SUB_MODULES]
            return self._saved(
                {
                    CONF_READ_SUB_MODULES: [
                        module for module in modules if module in checked
                    ]
                }
            )
        read = read_sub_modules(self.config_entry.options)
        return self.async_show_form(
            step_id=SUB_MODULES_STEP,
            data_schema=self.add_suggested_values_to_schema(
                probatio.Schema(
                    {
                        probatio.Required(SUB_MODULES, default=[]): SelectSelector(
                            SelectSelectorConfig(
                                options=[
                                    SelectOptionDict(
                                        value=str(module.id), label=_named(module)
                                    )
                                    for module in self._sub_modules()
                                ],
                                multiple=True,
                                mode=SelectSelectorMode.LIST,
                            )
                        ),
                    }
                ),
                {SUB_MODULES: [module for module in modules if module in read]},
            ),
            last_step=True,
        )


def _named(module: SubModule) -> str:
    """Return a sub module as the door station's web page lists it: model and id."""
    return f"{module.type} ({module.id})" if module.type else str(module.id)


def card_saved(form: Mapping[str, Any]) -> dict[str, Any]:
    """Return the cards' defaults as the cards read them: as a card's configuration.

    Each checked key True and the others False; columns and rows as numbers, and only
    when chosen; the shortcuts only when any.
    """
    card = {
        key: value
        for key, value in form.items()
        if key not in ("columns", "rows", "shortcuts", *CARD_CHECKED)
    }
    for field, keys in CARD_CHECKED.items():
        card.update({key: key in form[field] for key in keys})
    for key in ("columns", "rows"):
        if form[key] != CARD_AUTO:
            card[key] = int(form[key])
    if shortcuts := form.get("shortcuts"):
        card["shortcuts"] = list(shortcuts)
    return card


def card_form(card: Mapping[str, Any]) -> dict[str, Any]:
    """Return the cards' defaults as the form shows them.

    The keys that are on checked in their lists, and columns and rows as text; those
    never saved as a card does without them.
    """
    values = {**CARD_DEFAULTS, **card}
    checked = [key for keys in CARD_CHECKED.values() for key in keys]
    form = {key: value for key, value in values.items() if key not in checked}
    for field, keys in CARD_CHECKED.items():
        form[field] = [key for key in keys if values[key]]
    for key in ("columns", "rows"):
        form[key] = str(card[key]) if key in card else CARD_AUTO
    return form
