"""Tests of the options of a door station: a menu of steps, each saved on its own."""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass, field
from importlib.machinery import ModuleSpec
import importlib.util
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from aiohikvision import HikvisionError, RtpParser, VideoSource
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
from homeassistant.requirements import RequirementsNotFound
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.const import (
    CONF_RTP_PARSER,
    CONF_VIDEO_SOURCE,
    DOMAIN,
)
from custom_components.hikvision_virtual_indoor_station.sip import extra_requirements

from .conftest import ALL_SHOWN, DOOR_IP, ENTRY_DATA, UNIQUE_ID, FakeCallServer

AIORTC = {"sip": True, CONF_RTP_PARSER: "aiortc", CONF_VIDEO_SOURCE: "aiortc"}
DEFAULTS = {"sip": True, CONF_RTP_PARSER: "stdlib", CONF_VIDEO_SOURCE: "pyav"}
SHOWN = (
    "show_name",
    "show_state",
    "show_answer",
    "show_hang_up",
    "show_monitor",
    "show_talk",
    "show_ringer",
)
# The defaults of the cards, as saved, and as the form suggests them: what is on checked
# in its list
CARD_SAVED = {
    "talk_mode": "hold",
    "video": "webcodecs",
    "mute_while_talking": True,
    "always_live": False,
    **dict.fromkeys(SHOWN, True),
}
CARD_FORM = {
    "talk_mode": "hold",
    "video": "webcodecs",
    "behaviour": ["mute_while_talking"],
    "show": list(SHOWN),
    "columns": "auto",
    "rows": "auto",
}
# The charts, as the form suggests them (4 weeks, the motion's periods of 6 hours)
CHARTS_FORM = {"chart_days": "28", "motion_period": "6"}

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


@dataclass
class Pip:
    """Home Assistant's installer, in place: what it was asked, and what it does."""

    installs: bool = True
    """Whether installing puts aiortc in place; else it is still missing afterwards."""
    fails: bool = False
    """Whether Home Assistant says it could not install it."""
    installed: bool = False
    asked: list[list[str]] = field(default_factory=list)

    async def process(
        self, hass: HomeAssistant, name: str, requirements: list[str], is_built_in: bool
    ) -> None:
        """Install, or fail to, as Home Assistant's async_process_requirements."""
        assert (name, is_built_in) == (DOMAIN, False)
        self.asked.append(requirements)
        if self.fails:
            raise RequirementsNotFound(name, requirements)
        self.installed = self.installs


@pytest.fixture
def pip(hass: HomeAssistant) -> Generator[Pip]:
    """Home Assistant that installs requirements, aiortc missing until it does."""
    hass.config.skip_pip = False
    installer = Pip()
    with (
        patch(
            "importlib.util.find_spec",
            side_effect=lambda name, *args: (
                (ModuleSpec(name, None) if installer.installed else None)
                if name == "aiortc"
                else FIND_SPEC(name)
            ),
        ),
        patch(
            "custom_components.hikvision_virtual_indoor_station.sip.async_process_requirements",
            AsyncMock(side_effect=installer.process),
        ),
    ):
        yield installer


def schema_values(schema: dict[Any, Any]) -> dict[str, Any]:
    """Return the values a form suggests (the fields left empty are left out)."""
    return {
        str(key): key.description["suggested_value"]
        for key in schema
        if key.description is not None
    }


async def options_step(
    hass: HomeAssistant, entry: MockConfigEntry, step: str
) -> dict[str, Any]:
    """Open a step of the options of a door station, from their menu."""
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": step}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == step
    return dict(result)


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


async def test_the_options_are_a_menu(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The options open on their steps: one goes to the one to change."""
    result = await hass.config_entries.options.async_init(loaded.entry_id)

    assert result["type"] is FlowResultType.MENU
    assert result["menu_options"] == [
        "calls",
        "voicemail",
        "charts",
        "card",
        "entities",
    ]


@pytest.mark.usefixtures("with_aiortc")
async def test_choosing_how_the_calls_are_read(
    hass: HomeAssistant,
    loaded: MockConfigEntry,
    server: FakeCallServer,
    door: MagicMock,
) -> None:
    """The options apply to the next call, without a reload."""
    result = await options_step(hass, loaded, "calls")
    assert schema_values(result["data_schema"].schema) == DEFAULTS

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=AIORTC
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {**ALL_SHOWN, **AIORTC}
    profile = server.profiles[DOOR_IP]
    assert (profile.rtp_parser, profile.video_source) == (
        RtpParser.AIORTC,
        VideoSource.AIORTC,
    )
    # Not reloaded: the door station was read once
    assert door.read_info.call_count == 1
    # The form shows what is chosen
    result = await options_step(hass, loaded, "calls")
    assert schema_values(result["data_schema"].schema) == AIORTC


async def test_choosing_the_charts(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Their days and the motion's periods are saved as numbers, and suggested."""
    result = await options_step(hass, loaded, "charts")
    assert schema_values(result["data_schema"].schema) == CHARTS_FORM

    chosen = {"chart_days": "84", "motion_period": "4"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=chosen
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {**ALL_SHOWN, "chart_days": 84, "motion_period": 4}
    result = await options_step(hass, loaded, "charts")
    assert schema_values(result["data_schema"].schema) == chosen


async def test_choosing_the_defaults_of_the_cards(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The cards' defaults are saved as a card's configuration, and suggested back.

    Each option of the lists is saved on its own: True when checked, else False.
    """
    result = await options_step(hass, loaded, "card")
    assert schema_values(result["data_schema"].schema) == CARD_FORM

    chosen = {
        **CARD_FORM,
        "talk_mode": "toggle",
        "behaviour": ["always_live"],
        "show": [show for show in SHOWN if show != "show_monitor"],
        "shortcuts": ["light.porch"],
        "columns": "4",
    }
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=chosen
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options["card"] == {
        **CARD_SAVED,
        "talk_mode": "toggle",
        "mute_while_talking": False,
        "always_live": True,
        "show_monitor": False,
        "shortcuts": ["light.porch"],
        "columns": 4,
    }
    result = await options_step(hass, loaded, "card")
    assert schema_values(result["data_schema"].schema) == chosen


async def test_the_cards_untouched(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Saved as the form suggests them, the cards' defaults are a card's own."""
    result = await options_step(hass, loaded, "card")
    await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=CARD_FORM
    )
    await hass.async_block_till_done()

    assert loaded.options == {**ALL_SHOWN, "card": CARD_SAVED}


async def test_a_step_keeps_the_other_options(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Each step saves its own options; those of the other steps stay as they are."""
    hass.config_entries.async_update_entry(
        loaded,
        options={**ALL_SHOWN, **DEFAULTS, "chart_days": 7, "card": {"columns": 3}},
    )
    result = await options_step(hass, loaded, "charts")
    await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"chart_days": "84", "motion_period": "6"}
    )
    await hass.async_block_till_done()

    assert loaded.options == {
        **ALL_SHOWN,
        **DEFAULTS,
        "chart_days": 84,
        "motion_period": 6,
        "card": {"columns": 3},
    }


@pytest.mark.usefixtures("without_aiortc")
async def test_a_choice_that_is_not_installed_is_refused(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Choosing aiortc without it shows an error, and keeps the form as filled in."""
    result = await options_step(hass, loaded, "calls")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**DEFAULTS, CONF_VIDEO_SOURCE: "aiortc"}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "aiortc_not_installed"}
    assert schema_values(result["data_schema"].schema)[CONF_VIDEO_SOURCE] == "aiortc"
    assert loaded.options == ALL_SHOWN


async def test_choosing_aiortc_installs_it(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, pip: Pip
) -> None:
    """Choosing aiortc where it is missing installs it, at the library's version."""
    result = await options_step(hass, loaded, "calls")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=AIORTC
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert pip.asked == [sorted(extra_requirements("video"))]
    assert server.profiles[DOOR_IP].video_source is VideoSource.AIORTC
    assert _issue(hass, loaded) is None


@pytest.mark.parametrize(
    ("fails", "installs"),
    [(True, False), (False, False)],
    ids=["refused", "still_missing"],
)
async def test_aiortc_that_cannot_be_installed_is_refused(
    hass: HomeAssistant, loaded: MockConfigEntry, pip: Pip, fails: bool, installs: bool
) -> None:
    """When aiortc cannot be installed, or is still missing, the form says so."""
    pip.fails, pip.installs = fails, installs
    result = await options_step(hass, loaded, "calls")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=AIORTC
    )

    assert result["errors"] == {"base": "aiortc_not_installed"}
    assert loaded.options == ALL_SHOWN


@pytest.mark.usefixtures("without_aiortc")
async def test_turning_the_calls_off_needs_nothing_installed(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The calls turn off even when what reads them cannot be installed."""
    result = await options_step(hass, loaded, "calls")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**AIORTC, "sip": False}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options["sip"] is False


def test_the_requirements_of_an_extra_come_from_the_library() -> None:
    """The video's are aiortc at the library's pin; never the library itself."""
    video = extra_requirements("video")
    assert any(requirement.startswith("aiortc==") for requirement in video)
    assert not any(requirement.startswith("aiohikvision") for requirement in video)
    assert extra_requirements("nothing") == []


@pytest.mark.parametrize(("installs", "issue"), [(True, False), (False, True)])
@pytest.mark.usefixtures("door")
async def test_options_with_aiortc_install_it_when_loaded(
    hass: HomeAssistant, pip: Pip, installs: bool, issue: bool
) -> None:
    """A door station loaded with aiortc missing installs it in the background.

    As after an update of Home Assistant that left it out; the issue says only when it
    cannot be installed.
    """
    pip.installs = installs
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id=UNIQUE_ID, data=ENTRY_DATA, options=AIORTC
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert len(pip.asked) == 1
    assert (_issue(hass, entry) is not None) is issue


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

    result = await options_step(hass, entry, "calls")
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
    hass.config_entries.async_update_entry(loaded, options={**ALL_SHOWN, **AIORTC})
    await hass.async_block_till_done()
    assert _issue(hass, loaded) is not None

    await hass.config_entries.async_remove(loaded.entry_id)
    await hass.async_block_till_done()
    assert _issue(hass, loaded) is None


async def test_the_menu_of_a_door_station_not_loaded(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """Unreachable, the door station's options list no sub module."""
    door.read_info.side_effect = HikvisionError("unreachable")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)

    assert "sub_modules" not in result["menu_options"]
