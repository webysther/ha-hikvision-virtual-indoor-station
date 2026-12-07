"""Tests of the options of a door station: how its calls are read."""

from __future__ import annotations

from collections.abc import Generator
from importlib.machinery import ModuleSpec
import importlib.util
from typing import Any
from unittest.mock import MagicMock, patch

from aiohikvision import RtpParser, VideoSource
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.const import (
    CONF_RTP_PARSER,
    CONF_VIDEO_SOURCE,
    DOMAIN,
)

from .conftest import DOOR_IP, ENTRY_DATA, UNIQUE_ID, FakeCallServer

AIORTC = {CONF_RTP_PARSER: "aiortc", CONF_VIDEO_SOURCE: "aiortc"}
DEFAULTS = {CONF_RTP_PARSER: "stdlib", CONF_VIDEO_SOURCE: "pyav"}

FIND_SPEC = importlib.util.find_spec


@pytest.fixture
def without_aiortc() -> Generator[None]:
    """Home Assistant without aiortc, as it is installed by default."""
    with patch(
        "importlib.util.find_spec",
        side_effect=lambda name, *args: None if name == "aiortc" else FIND_SPEC(name),
    ):
        yield


@pytest.fixture
def with_aiortc() -> Generator[None]:
    """Home Assistant with aiortc, which the tests' requirements leave out."""
    with patch(
        "importlib.util.find_spec",
        side_effect=lambda name, *args: (
            ModuleSpec(name, None) if name == "aiortc" else FIND_SPEC(name)
        ),
    ):
        yield


def schema_values(schema: dict[Any, Any]) -> dict[str, str]:
    """Return the values a form suggests."""
    return {str(key): key.description["suggested_value"] for key in schema}


def _issue(hass: HomeAssistant, entry: MockConfigEntry) -> ir.IssueEntry | None:
    return ir.async_get(hass).async_get_issue(
        DOMAIN, f"aiortc_not_installed_{entry.entry_id}"
    )


async def test_the_calls_are_read_with_what_home_assistant_ships(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer
) -> None:
    """Without options: the standard library reads the sound, PyAV the video."""
    assert server.options["rtp_parser"] is RtpParser.STDLIB
    assert server.options["video_source"] is VideoSource.PYAV
    profile = server.profiles[DOOR_IP]
    assert (profile.rtp_parser, profile.video_source) == (
        RtpParser.STDLIB,
        VideoSource.PYAV,
    )
    assert _issue(hass, loaded) is None


@pytest.mark.usefixtures("with_aiortc")
async def test_choosing_how_the_calls_are_read(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    door: MagicMock,
) -> None:
    """The options apply to the next call, without a reload."""
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"
    assert schema_values(result["data_schema"].schema) == DEFAULTS

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=AIORTC
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == AIORTC
    profile = server.profiles[DOOR_IP]
    assert (profile.rtp_parser, profile.video_source) == (
        RtpParser.AIORTC,
        VideoSource.AIORTC,
    )
    # Not reloaded: the door station was read once
    assert door.read_info.call_count == 1
    # The form shows what is chosen
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert schema_values(result["data_schema"].schema) == AIORTC


@pytest.mark.usefixtures("without_aiortc")
async def test_a_choice_that_is_not_installed_is_refused(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Choosing aiortc without it shows an error, and keeps the form as filled in."""
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**DEFAULTS, CONF_VIDEO_SOURCE: "aiortc"}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "aiortc_not_installed"}
    assert schema_values(result["data_schema"].schema)[CONF_VIDEO_SOURCE] == "aiortc"
    assert loaded.options == {}


@pytest.mark.usefixtures("door")
async def test_options_without_aiortc_are_a_repair_issue(
    hass: HomeAssistant, without_aiortc: None
) -> None:
    """Options that chose aiortc, once it is gone: a warning until they change."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        options=AIORTC,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    issue = _issue(hass, entry)
    assert issue is not None
    assert issue.translation_key == "aiortc_not_installed"
    assert issue.translation_placeholders == {"name": "Door Station"}
    assert issue.severity is ir.IssueSeverity.WARNING
    assert not issue.is_fixable

    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=DEFAULTS
    )
    await hass.async_block_till_done()
    assert _issue(hass, entry) is None


@pytest.mark.usefixtures("without_aiortc")
async def test_a_removed_door_station_takes_its_issue_away(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Removing a door station whose options need aiortc removes its repair issue."""
    hass.config_entries.async_update_entry(loaded, options=AIORTC)
    await hass.async_block_till_done()
    assert _issue(hass, loaded) is not None

    await hass.config_entries.async_remove(loaded.entry_id)
    await hass.async_block_till_done()
    assert _issue(hass, loaded) is None
