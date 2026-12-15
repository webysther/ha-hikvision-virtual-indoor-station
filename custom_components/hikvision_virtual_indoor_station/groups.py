"""The groups of the door station's entities, which its options show or hide.

Each group follows a section of the door station's web page (Image, Video/Audio, Call
Settings...), or one of this integration's own (the visits, the motion's history). A
group hidden in the options has none of its entities: they are not created, and those
created before leave the entity registry. What the door station is for (its call, its
doorbell, its access, its motion, its cameras, its doors' buttons, the call's buttons
and its registration) is in no group: always shown.

The sub modules plugged into the door station (its touch screen, a keypad...), as it
lists them, are no group: the options keep or remove each whole, and one removed is
not read (its settings; the touch screen's pictures and text, and its device). The
options show the groups of DEFAULT_SHOWN_GROUPS and read no sub module until they are
checked.

What only the calls bring (CALL_KEYS) is left out while the options keep the calls (SIP)
off, whatever the groups shown.

Pure: the groups and the group of an entity's key; the sub modules removed, and which
one is the touch screen.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import re
from typing import Any, Final

from aiohikvision import Setting, SubModule

# The groups of entities the options show: those of DEFAULT_SHOWN_GROUPS until they are
# chosen, a group added later not
CONF_SHOWN_GROUPS: Final = "shown_groups"

# The sub modules the options read, by their ids as the door station lists them: none
# by default, a module plugged in later too
CONF_READ_SUB_MODULES: Final = "read_sub_modules"

# What 2026.12.8b2 and b3 saved instead, the groups hidden (none by default): the
# migration to 1.6 shows the others
CONF_HIDDEN_GROUPS: Final = "hidden_groups"

# What 2026.12.8b3 saved instead, the ids of the sub modules removed (none by default):
# the migration to 1.6 reads the touch screen's unless it was removed
CONF_HIDDEN_SUB_MODULES: Final = "hidden_sub_modules"

# The group of the touch screen in 2026.12.8b2: the migration to 1.5 makes the screen
# hidden there a sub module removed
TOUCH_SCREEN_GROUP: Final = "touch_screen"

# The source of the settings of a sub module (aiohikvision's): their channel is its id
SCREEN_SOURCE: Final = "screen"

# The groups, in the order the options list them, and the keys of their entities. A key
# that ends with a number is that of a door, a call button, a stream, an input or an
# output (open_time_1, max_bitrate_101, input_2): its group is that of the key without
# the number.
ENTITY_GROUPS: Final[dict[str, tuple[str, ...]]] = {
    "image": (
        "day_night",
        "day_night_sensitivity",
        "brightness",
        "contrast",
        "saturation",
        "sharpness",
        "wdr",
        "wdr_level",
        "blc",
        "blc_area",
        "power_line_frequency",
        "date_overlay",
        "name_overlay",
    ),
    "video": (
        "video_codec",
        "resolution",
        "frame_rate",
        "bitrate_control",
        "video_quality",
        "max_bitrate",
        "keyframe_interval",
    ),
    "audio": ("audio_codec", "microphone_volume", "speaker_volume", "talk_volume"),
    "call_settings": ("talk_time", "message_time", "max_ring_time"),
    "call_priority": ("voip_ring_time",),
    "call_buttons": ("call_button_number", "button_backlight"),
    "doors": (
        "open_time",
        "door_name",
        "door_voice_prompt",
        "door_voice_prompt_type",
        "hold_open",
    ),
    "motion_detection": ("motion_detection", "motion_sensitivity"),
    "status": (
        "persons",
        "persons_capacity",
        "cards",
        "cards_capacity",
        "fingerprints",
        "fingerprints_capacity",
        "access_log_entries",
        "access_log_capacity",
        "linked_door_stations_online",
        "linked_door_stations_offline",
        "linked_indoor_stations_online",
        "linked_indoor_stations_offline",
        "wired_network",
        "hik_connect",
    ),
    "system": (
        "model",
        "serial_number",
        "firmware",
        "clock_offset",
        "cpu_usage",
        "video_sessions",
        "input",
        "output",
        "event_connection",
        "restart",
    ),
    "visits": (
        "visits",
        "answered_visits",
        "voicemail_visits",
        "missed_visits",
        "rejected_visits",
        "visits_this_hour",
        "visits_today",
        "visits_by_hour",
    ),
    "motion_history": (
        "motion_events",
        "motion_this_hour",
        "motion_today",
        "motion_by_hour",
    ),
}
# The groups shown until the options choose them: what the dashboard shows beside the
# card (the visits and the motion of now, whether the door station is reached: its
# status and system) and the history its charts draw.
DEFAULT_SHOWN_GROUPS: Final = ("status", "system", "visits", "motion_history")

# The keys of the entities in no group: what the door station is for, always shown
# (a door's button, a stream's camera: numbered as above).
ALWAYS_SHOWN: Final = (
    "call",
    "doorbell",
    "access",
    "motion",
    "camera",
    "open_door",
    "answer",
    "hang_up",
    "reject",
    "sip_registered",
)

# The keys of the entities that only the calls (SIP) bring, the visits' too: none while
# the options keep the calls off
CALL_KEYS: Final[frozenset[str]] = frozenset(
    (
        "call",
        "doorbell",
        "answer",
        "hang_up",
        "reject",
        "sip_registered",
        *ENTITY_GROUPS["visits"],
    )
)

# The keys of the entities this integration no longer creates: those left in the entity
# registry leave it at setup. The charts of the days (images, until 2026.12.9) are the
# counters' statistics now.
REMOVED: Final = ("visits_by_day", "motion_by_day")

_GROUP_OF_KEY: Final = {
    key: group for group, keys in ENTITY_GROUPS.items() for key in keys
}
_NUMBERED: Final = re.compile(r"(?P<key>.+)_\d+")


def group_of(key: str) -> str | None:
    """Return the group of an entity's key; None for one always shown, or unknown.

    A numbered key (a door's, a stream's...) is in the group of its key without the
    number; a key that is a group's as it is comes first (none ends with a number).
    """
    if (group := _GROUP_OF_KEY.get(key)) is not None:
        return group
    if (numbered := _NUMBERED.fullmatch(key)) is not None:
        return _GROUP_OF_KEY.get(numbered["key"])
    return None


def shown_groups(options: Mapping[str, Any]) -> frozenset[str]:
    """Return the groups the options show; only the groups that exist.

    Until they are chosen, the default ones (DEFAULT_SHOWN_GROUPS).
    """
    shown: Iterable[str] = options.get(CONF_SHOWN_GROUPS, DEFAULT_SHOWN_GROUPS)
    return frozenset(group for group in shown if group in ENTITY_GROUPS)


def read_sub_modules(options: Mapping[str, Any]) -> frozenset[str]:
    """Return the ids of the sub modules the options read."""
    read: Iterable[object] = options.get(CONF_READ_SUB_MODULES, ())
    return frozenset(str(module) for module in read)


def screen_module(
    modules: Iterable[SubModule],
    settings: Iterable[Setting],
    read: frozenset[str] | None = None,
) -> SubModule | None:
    """Return the touch screen among the sub modules read (all, without read), if any.

    The sub module that offers the screen's settings; else the first one listed (a door
    station whose settings are not read yet, or a screen that offers none).
    """
    kept = [module for module in modules if read is None or str(module.id) in read]
    offered = {
        setting.channel for setting in settings if setting.spec.source == SCREEN_SOURCE
    }
    screen = next((module for module in kept if str(module.id) in offered), None)
    return screen or (kept[0] if kept else None)


def settings_kept(
    settings: Iterable[Setting], read: frozenset[str]
) -> tuple[Setting, ...]:
    """Return the settings the integration reads: of sub modules, those read only."""
    return tuple(
        setting
        for setting in settings
        if setting.spec.source != SCREEN_SOURCE or setting.channel in read
    )
