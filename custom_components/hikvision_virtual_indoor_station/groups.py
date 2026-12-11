"""The groups of the door station's entities, which its options show or hide.

Each group follows a section of the door station's web page (Image, Video/Audio, Call
Settings...), or one of this integration's own (the visits, the motion's history). A
group hidden in the options has none of its entities: they are not created, and those
created before leave the entity registry. What the door station is for (its call, its
doorbell, its access, its motion, its cameras, its doors' buttons, the call's buttons
and its registration) is in no group: always shown.

Pure: the groups and the group of an entity's key.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import re
from typing import Any, Final

# Whether the options hide groups of entities: the groups hidden (none by default, so
# that a group added later is shown).
CONF_HIDDEN_GROUPS: Final = "hidden_groups"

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
    "touch_screen": (
        "screen_brightness",
        "keypad_tone",
        "home_screen",
        "screen_theme",
        "screen_picture",
        "screen_text",
        "screen_text_shown",
    ),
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
        "missed_visits",
        "visits_this_hour",
        "visits_today",
        "visits_by_hour",
        "visits_by_day",
    ),
    "motion_history": (
        "motion_events",
        "motion_this_hour",
        "motion_today",
        "motion_by_hour",
        "motion_by_day",
    ),
}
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


def hidden_groups(options: Mapping[str, Any]) -> frozenset[str]:
    """Return the groups the options hide; only the groups that exist."""
    hidden: Iterable[str] = options.get(CONF_HIDDEN_GROUPS, ())
    return frozenset(group for group in hidden if group in ENTITY_GROUPS)
