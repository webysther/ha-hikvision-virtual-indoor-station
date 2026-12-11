"""Tests of the options of a door station: how its calls are read."""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass, field
from importlib.machinery import ModuleSpec
import importlib.util
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from aiohikvision import RtpParser, VideoSource
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType, section
from homeassistant.helpers import config_validation as cv, issue_registry as ir
from homeassistant.requirements import RequirementsNotFound
import probatio
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.const import (
    CONF_RTP_PARSER,
    CONF_VIDEO_SOURCE,
    DOMAIN,
)
from custom_components.hikvision_virtual_indoor_station.sip import extra_requirements

from .conftest import DOOR_IP, ENTRY_DATA, UNIQUE_ID, FakeCallServer

AIORTC = {CONF_RTP_PARSER: "aiortc", CONF_VIDEO_SOURCE: "aiortc"}
DEFAULTS = {CONF_RTP_PARSER: "stdlib", CONF_VIDEO_SOURCE: "pyav"}
# The voicemail, off, as the form suggests it
VOICEMAIL_OFF = {"voicemail": False, "voicemail_delay": 30}
# The defaults of the cards, as the form suggests them and as saved
CARD_SAVED = {
    "talk_mode": "hold",
    "mute_while_talking": True,
    "video": "webcodecs",
    "always_live": False,
    **dict.fromkeys(
        (
            "show_name",
            "show_state",
            "show_answer",
            "show_hang_up",
            "show_monitor",
            "show_talk",
            "show_ringer",
        ),
        True,
    ),
}
CARD_FORM = {**CARD_SAVED, "columns": "auto", "rows": "auto"}
# The sections, as the frontend sends them with their defaults (the motion's periods of
# 6 hours, the cards'), and as saved
CHARTS_FORM = {"chart_days": "28", "motion_period": "6"}
SECTIONS_FORM = {"charts": CHARTS_FORM, "card": CARD_FORM}
SECTIONS_SAVED = {"chart_days": 28, "motion_period": 6, "card": CARD_SAVED}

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
    """Return the values a form suggests (the fields left empty are left out).

    Those of a section, under its name.
    """
    values: dict[str, Any] = {}
    for key, value in schema.items():
        if isinstance(value, section):
            values[str(key)] = schema_values(value.schema.schema)
        elif key.description is not None:
            values[str(key)] = key.description["suggested_value"]
    return values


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
    assert schema_values(result["data_schema"].schema) == {
        **DEFAULTS,
        **VOICEMAIL_OFF,
        **SECTIONS_FORM,
    }

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**AIORTC, **SECTIONS_FORM}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {**AIORTC, **VOICEMAIL_OFF, **SECTIONS_SAVED}
    profile = server.profiles[DOOR_IP]
    assert (profile.rtp_parser, profile.video_source) == (
        RtpParser.AIORTC,
        VideoSource.AIORTC,
    )
    # Not reloaded: the door station was read once
    assert door.read_info.call_count == 1
    # The form shows what is chosen
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert schema_values(result["data_schema"].schema) == {
        **AIORTC,
        **VOICEMAIL_OFF,
        **SECTIONS_FORM,
    }


async def test_choosing_the_charts(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Their days and the motion's periods are saved flat, as numbers, and suggested."""
    chosen = {"chart_days": "84", "motion_period": "4"}
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={**DEFAULTS, **SECTIONS_FORM, "charts": chosen},
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options == {
        **DEFAULTS,
        **VOICEMAIL_OFF,
        **SECTIONS_SAVED,
        "chart_days": 84,
        "motion_period": 4,
    }
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert schema_values(result["data_schema"].schema)["charts"] == chosen


async def test_choosing_the_defaults_of_the_cards(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The cards' defaults are saved as a card's configuration, and suggested back."""
    chosen = {
        **CARD_FORM,
        "talk_mode": "toggle",
        "show_monitor": False,
        "shortcuts": ["light.porch"],
        "columns": "4",
    }
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**DEFAULTS, **SECTIONS_FORM, "card": chosen}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options["card"] == {
        **CARD_SAVED,
        "talk_mode": "toggle",
        "show_monitor": False,
        "shortcuts": ["light.porch"],
        "columns": 4,
    }
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert schema_values(result["data_schema"].schema)["card"] == chosen


async def test_the_frontend_fills_the_charts(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The frontend gets the section without a default, its field with its value.

    It fills a section from its fields only when the section has no default of its
    own: with one, no period was chosen in the form.
    """
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    fields = probatio.to_field_list(
        result["data_schema"], custom_serializer=cv.custom_serializer
    )
    charts = next(field for field in fields if field["name"] == "charts")
    assert "default" not in charts
    assert [field["description"] for field in charts["schema"]] == [
        {"suggested_value": "28"},
        {"suggested_value": "6"},
    ]


@pytest.mark.usefixtures("without_aiortc")
async def test_a_choice_that_is_not_installed_is_refused(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """Choosing aiortc without it shows an error, and keeps the form as filled in."""
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={**DEFAULTS, CONF_VIDEO_SOURCE: "aiortc", **SECTIONS_FORM},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "aiortc_not_installed"}
    assert schema_values(result["data_schema"].schema)[CONF_VIDEO_SOURCE] == "aiortc"
    assert loaded.options == {}


async def test_choosing_aiortc_installs_it(
    hass: HomeAssistant, loaded: MockConfigEntry, server: FakeCallServer, pip: Pip
) -> None:
    """Choosing aiortc where it is missing installs it, at the library's version."""
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**AIORTC, **SECTIONS_FORM}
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
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**AIORTC, **SECTIONS_FORM}
    )

    assert result["errors"] == {"base": "aiortc_not_installed"}
    assert loaded.options == {}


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

    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={**DEFAULTS, **SECTIONS_FORM}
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
