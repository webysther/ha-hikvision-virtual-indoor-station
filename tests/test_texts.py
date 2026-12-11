"""Tests of the texts and icons: every entity has both, in every language."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

import pytest
import yaml

from custom_components.hikvision_virtual_indoor_station.button import CALL_BUTTONS
from custom_components.hikvision_virtual_indoor_station.const import (
    CALL_STATES,
    EVENT_TYPES,
)
from custom_components.hikvision_virtual_indoor_station.sensor import (
    INPUT_USES,
    OUTPUT_USES,
)
from custom_components.hikvision_virtual_indoor_station.setting import (
    SETTING_KEYS,
    STREAM_NAMES,
)

INTEGRATION = (
    Path(__file__).parent.parent
    / "custom_components"
    / "hikvision_virtual_indoor_station"
)
STRINGS = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
ICONS = json.loads((INTEGRATION / "icons.json").read_text(encoding="utf-8"))
LANGUAGES = sorted(path.stem for path in (INTEGRATION / "translations").glob("*.json"))
# The languages of Hikvision Bridge, which the integration speaks too.
BRIDGE_LANGUAGES = (
    "ar", "bn", "cs", "da", "de", "el", "en", "es", "fa", "fi",
    "fr", "hi", "hu", "id", "it", "ja", "ko", "nb", "nl", "pl",
    "pt", "pt-BR", "ro", "ru", "sv", "tr", "uk", "ur", "vi", "zh-Hans",
)  # fmt: skip
# A placeholder of a text, filled in by Home Assistant: {name}, {door}.
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")


def texts(data: Any, prefix: str = "") -> dict[str, str]:
    """Return the texts of a translation, by their path."""
    if isinstance(data, dict):
        return {
            path: text
            for key, value in data.items()
            for path, text in texts(value, f"{prefix}/{key}").items()
        }
    return {prefix: data}


def paths(data: Any, prefix: str = "") -> set[str]:
    """Return the paths of the texts of a translation."""
    if isinstance(data, dict):
        return {
            path
            for key, value in data.items()
            for path in paths(value, f"{prefix}/{key}")
        }
    return {prefix}


def test_english_is_the_strings() -> None:
    """Test that the English translation is strings.json."""
    english = json.loads((INTEGRATION / "translations" / "en.json").read_text("utf-8"))

    assert english == STRINGS
    assert sorted(BRIDGE_LANGUAGES) == LANGUAGES


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_text_in_every_language(language: str) -> None:
    """Test that every language has the same texts, with the same placeholders."""
    translation = json.loads(
        (INTEGRATION / "translations" / f"{language}.json").read_text("utf-8")
    )

    assert paths(translation) == paths(STRINGS)
    english = texts(STRINGS)
    for path, text in texts(translation).items():
        assert text.strip(), path
        assert sorted(PLACEHOLDER.findall(text)) == sorted(
            PLACEHOLDER.findall(english[path])
        ), path


def test_every_entity_has_a_name_and_an_icon() -> None:
    """Test the names, states and icons of every entity."""
    entities = STRINGS["entity"]
    icons = ICONS["entity"]

    assert (
        set(entities)
        == set(icons)
        == {
            "binary_sensor",
            "button",
            "camera",
            "event",
            "image",
            "number",
            "select",
            "sensor",
            "switch",
            "text",
        }
    )
    for platform, names in entities.items():
        assert set(names) == set(icons[platform]), platform
    assert set(entities["button"]) == {
        "open_door",
        "open_door_numbered",
        "open_door_named",
        *(button.translation_key for button in CALL_BUTTONS),
    }
    assert "{door}" in entities["button"]["open_door_numbered"]["name"]
    assert "{name}" in entities["button"]["open_door_named"]["name"]
    event_types = entities["event"]["doorbell"]["state_attributes"]["event_type"]
    assert list(event_types["state"]) == EVENT_TYPES
    event_icons = icons["event"]["doorbell"]["state_attributes"]["event_type"]
    assert list(event_icons["state"]) == EVENT_TYPES
    assert list(entities["sensor"]["call"]["state"]) == CALL_STATES
    assert list(icons["sensor"]["call"]["state"]) == CALL_STATES


def test_every_setting_has_a_name() -> None:
    """Test that each setting that is an entity has a name, on one platform only."""
    entities = STRINGS["entity"]
    named = [
        *entities["number"],
        *entities["select"],
        *entities["switch"],
        *entities["text"],
    ]

    assert len(named) == len(set(named))
    # Besides the settings, the picture the touch screen shows, its text and whether
    # it shows, the doors held open, and each phone's "do not disturb"
    # A stream's setting is named after its stream, as its camera is
    stream_keys = {
        "video_codec",
        "resolution",
        "frame_rate",
        "bitrate_control",
        "video_quality",
        "max_bitrate",
        "keyframe_interval",
        "audio_codec",
    }
    streams = {
        f"{stream}_{key}" for stream in STREAM_NAMES.values() for key in stream_keys
    }
    assert set(named) == {
        *(key for key in SETTING_KEYS.values() if key not in stream_keys),
        *streams,
        "open_time_numbered",
        "door_name_numbered",
        "call_button_number_numbered",
        "screen_picture",
        "screen_text",
        "screen_text_shown",
        "hold_open",
        "hold_open_numbered",
        "do_not_disturb",
    }
    assert "{door}" in entities["number"]["open_time_numbered"]["name"]
    assert "{door}" in entities["text"]["door_name_numbered"]["name"]
    # The options of the selects are the door station's, in lower case
    for name in entities["select"].values():
        assert all(option == option.lower() for option in name.get("state", {}))


def test_every_action_has_its_texts_and_icon() -> None:
    """Test that each action of services.yaml has a name, its fields and an icon."""
    actions = yaml.safe_load((INTEGRATION / "services.yaml").read_text("utf-8"))

    assert set(actions) == set(STRINGS["services"]) == set(ICONS["services"])
    for action, described in actions.items():
        texts = STRINGS["services"][action]
        assert set(described["fields"]) == set(texts["fields"]), action


def test_the_sensors_of_the_outputs_and_inputs() -> None:
    """Test that each use of an output and an input has its name and icon."""
    sensors = STRINGS["entity"]["sensor"]
    icons = ICONS["entity"]["sensor"]

    assert list(sensors["output"]["state"]) == OUTPUT_USES
    assert list(sensors["input"]["state"]) == INPUT_USES
    assert list(icons["input"]["state"]) == INPUT_USES
    assert "{input}" in sensors["input"]["name"]
