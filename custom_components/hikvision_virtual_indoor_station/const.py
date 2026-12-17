"""Constants of Hikvision Virtual Indoor Station."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from typing import Any, Final

from .version import __version__

DOMAIN: Final = "hikvision_virtual_indoor_station"

VERSION: Final = __version__
"""The version of the integration: "develop" in the repository, the tag in a release."""

OPEN_DOOR: Final = "open_door"
"""The key of a door's button, before its door number (its unique ID ends with both)."""

FRONTEND_URL: Final = f"/{DOMAIN}/frontend/{VERSION}"
"""URL of the modules of the frontend, loaded by the frontend of every user.

The browsers keep the modules in their cache: the version in the path makes them load
the modules again when the integration is updated, and the card imports the dashboard
strategy by a relative path, which keeps the version.
"""

FRONTEND_MODULES: Final = (
    "hikvision-indoor-station-dashboard.js",
    "hikvision-indoor-station-card.js",
)
"""The modules of the frontend: the dashboard strategy and the card."""

# The SIP port of Home Assistant, where the VoIP line of each door station registers and
# calls. One for all door stations: the doors tell their calls apart by address.
SIP_PORT: Final = 5060
# Longest registration granted. The doors ask for 3600 s; a shorter one lets Home
# Assistant notice a door that went away within minutes (its keepalives keep NAT
# bindings, not the registration).
SIP_MAX_EXPIRES: Final = 600
# How often the registrations that ran out are forgotten.
SIP_PRUNE_SECONDS: Final = 30
# A registered door sends a keepalive (eXosip2's "jaK") every 20 s, measured on a
# DS-KD8003 (V3.7.3): three missed ones, and it is no longer heard. Its keepalives
# tell Home Assistant, right after a restart, that the door still calls it, before
# the door registers again.
SIP_KEEPALIVE_TIMEOUT: Final = 70
# How long a door may go unheard on SIP before a repair issue says its VoIP line does
# not point at Home Assistant: longer than a registration (SIP_MAX_EXPIRES), so that
# a door that only waits to register again is not reported.
SIP_UNHEARD_GRACE: Final = timedelta(seconds=SIP_MAX_EXPIRES + 60)

# How often the door station is asked who it is (one small ISAPI request): its
# entities are unavailable while it does not answer. The calls are pushed over SIP and
# are not polled.
HEALTH_INTERVAL: Final = timedelta(seconds=60)
# How often the values of its settings (image, volumes, doors, voice prompt) and its
# inputs are read again: they change only when someone changes them, and a DS-KD8003
# (V3.7.3) runs near its limit (88% of CPU measured with five video clients), so they
# are not asked for every minute. A change made here is seen at once.
SETTINGS_INTERVAL: Final = timedelta(minutes=5)
# How often its access log is read for what happened at its doors (a card, the exit
# button, an alarm): the door station does not push it (aiohikvision's DEVICES.md:
# https://github.com/webysther/aio-hikvision/blob/main/DEVICES.md#door-stations-measured),
# and its own web page reads it every few seconds. One search a time; what happened
# shows within this delay.
ACCESS_INTERVAL: Final = timedelta(seconds=10)
# How far the door station's clock may be from Home Assistant's before a repair issue
# says so: it stamps its access log, its snapshots and the date over its video with it,
# and a clock set by NTP stays within a second. A read takes under a second, and a
# clock set by hand drifts a few seconds a week: five minutes is a clock that is wrong.
CLOCK_TOLERANCE: Final = timedelta(minutes=5)

DEFAULT_USERNAME: Final = "admin"
DEFAULT_PORT: Final = 80

# What the doorbell event entity tells: a call rang, was answered, refused, missed,
# ended, or voicemail kept the visitor's message.
EVENT_RING: Final = "ring"
EVENT_ANSWERED: Final = "answered"
EVENT_REJECTED: Final = "rejected"
EVENT_MISSED: Final = "missed"
EVENT_ENDED: Final = "ended"
EVENT_VOICEMAIL: Final = "voicemail"
EVENT_TYPES: Final = [
    EVENT_RING,
    EVENT_ANSWERED,
    EVENT_REJECTED,
    EVENT_MISSED,
    EVENT_ENDED,
    EVENT_VOICEMAIL,
]

# What the access event entity tells (aiohikvision's AccessKind): how a door opened,
# or an alarm. A kind a newer aiohikvision adds is left out until it is named here.
ACCESS_EVENT_TYPES: Final = [
    "card",
    "password",
    "exit_button",
    "remote",
    "indoor_station",
    "held_open",
    "forced_open",
    "not_closed",
    "open_too_long",
    "tamper",
]

# The states of the call sensor (an ended call is idle again; a call voicemail answered
# is voicemail until someone takes it over).
CALL_IDLE: Final = "idle"
CALL_RINGING: Final = "ringing"
CALL_ANSWERED: Final = "answered"
CALL_VOICEMAIL: Final = "voicemail"
CALL_STATES: Final = [CALL_IDLE, CALL_RINGING, CALL_ANSWERED, CALL_VOICEMAIL]

# A phone of the household as an extension of a door station (a subentry): it is
# notified when the door rings, and answers, refuses or opens the door from there.
SUBENTRY_EXTENSION: Final = "extension"
# The phone is not notified (its own do not disturb, for this door only).
CONF_DO_NOT_DISTURB: Final = "do_not_disturb"
# The phone's notification may open the door.
CONF_OPEN_DOOR: Final = "open_door"
# Whether the door station's calls come to Home Assistant, over SIP (its options): off,
# the SIP server does not hear it, and what only calls bring is left out.
CONF_SIP: Final = "sip"
# How a door station's calls are read (its options), as aiohikvision's strings: what
# reads their sound (RtpParser) and what receives their video (VideoSource).
CONF_RTP_PARSER: Final = "rtp_parser"
CONF_VIDEO_SOURCE: Final = "video_source"
# Its voicemail (its options, off by default): Home Assistant answers a ring nobody
# answered after a delay (seconds), says a greeting (text) through a TTS entity, and
# records the visitor's message.
CONF_VOICEMAIL: Final = "voicemail"
CONF_VOICEMAIL_DELAY: Final = "voicemail_delay"
CONF_VOICEMAIL_TTS: Final = "voicemail_tts"
CONF_VOICEMAIL_GREETING: Final = "voicemail_greeting"
# The periods the chart of the motion splits the day into (its options), in hours from
# midnight: divisors of 24, so that a day holds whole periods, and at most six of them,
# which fit on the right of the clock. Six hours by default: night, morning, afternoon
# and evening.
CONF_MOTION_PERIOD: Final = "motion_period"
MOTION_PERIODS: Final = (4, 6, 8, 12)
DEFAULT_MOTION_PERIOD: Final = 6
# The days the charts of the visits and of the motion cover (their options), today the
# last: whole weeks, so that each day of the week counts as often in the clocks (1 and 2
# weeks, a month of 4, 2 months and a quarter of 12). The last 4 weeks by default.
# The dashboard's statistics graphs cover the same days.
CONF_CHART_DAYS: Final = "chart_days"
CHART_DAYS: Final = (7, 14, 28, 56, 84)
DEFAULT_CHART_DAYS: Final = 28


def sip_enabled(options: Mapping[str, Any]) -> bool:
    """Return whether the options have the door station call here; off until chosen."""
    return bool(options.get(CONF_SIP, False))


def chart_days(options: Mapping[str, Any]) -> int:
    """Return the days the charts cover, today the last: those of the options."""
    return int(options.get(CONF_CHART_DAYS, DEFAULT_CHART_DAYS))


# The defaults of the cards of a door station, in its options (their section "card",
# saved as one mapping the cards get): a card's own configuration overrides each. The
# keys and values of the card's configuration (the card's TalkMode, VIDEO_CHOICES,
# SHOW_OPTIONS, MIN_LISTED_COLUMNS, MAX_COLUMNS and MAX_ROWS); columns and rows saved
# only when chosen, "auto" in the form.
CONF_CARD: Final = "card"
CARD_TALK_MODES: Final = ("hold", "toggle")
CARD_VIDEO: Final = ("webcodecs", "player", "sip")
CARD_BEHAVIOUR: Final = ("mute_while_talking", "always_live")
CARD_SHOW: Final = (
    "show_name",
    "show_state",
    "show_answer",
    "show_hang_up",
    "show_monitor",
    "show_talk",
    "show_ringer",
)
CARD_COLUMNS: Final = range(2, 13)
CARD_ROWS: Final = range(1, 5)
CARD_AUTO: Final = "auto"
# The integration of the Home Assistant app on phones, whose devices are extensions.
MOBILE_APP: Final = "mobile_app"
# The path of the indoor station panel: a door station's card on a page of its own,
# opened by the buttons of the phones' notifications (?entry=, call=, answer=1).
PANEL_PATH: Final = "hikvision-indoor-station"
