"""The layout of the dashboard on the screens of phones, tablets and desktops.

For each width of ``devices.py``, each state of the sidebar and each pointer, the
sections of a door station's view must take every column the sections view of Home
Assistant has there, up to four with a mouse and three on a touch screen (a tablet
zoomed out, as wide as a laptop, too), without a section wider than the screen; and
from three columns on, every section in one row: none alone on a row of its own, under
the card (what the door station sees now goes under the card instead).
"""

from __future__ import annotations

from typing import Any, Final
from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from playwright.async_api import Browser, Page
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from tests.test_motion import VMD, FakeEvents
from tests.test_overview import OVERVIEW
from tests.visual import HEIGHT, opened
from tests.visual.devices import screens
from tests.visual.test_card import picture  # noqa: F401  # a picture the card draws

pytestmark = pytest.mark.visual

SIDEBARS: Final = ["docked", "auto", "always_hidden"]
"""The states of the sidebar (``dockedSidebar``): open, collapsed to its icons,
hidden, as in kiosk mode."""

POINTERS: Final = {"mouse": False, "touch": True}
"""The main pointers of a screen: whether it is a finger (``(pointer: coarse)``)."""

COLUMN_MIN_WIDTH: Final = 320
"""The narrowest column of a sections view (hui-sections-view.ts)."""

COLUMN_GAP: Final = 32
"""The gap between the columns of a sections view, and at its edges."""

NARROW_COLUMN_GAP: Final = 8
"""That gap up to 600 px (hui-sections-view.ts)."""

NARROW_SCREEN: Final = 600
"""The widest screen with the narrow gap."""

MAX_COLUMNS: Final = 4
"""The most columns of the view of a door station (``MAX_VIEW_COLUMNS``)."""

TOUCH_MAX_COLUMNS: Final = 3
"""The most columns on a touch screen (``TOUCH_MAX_COLUMNS``), as the dashboards of
Home Assistant."""

ONE_ROW: Final = 3
"""The columns from which the sections of the view are all in one row: the card (what
the door station sees now beside it or under it), its motion and its visits."""

LAYOUT_MS: Final = 300
"""The time the view takes to lay its sections out again after a resize, in
milliseconds: the columns follow the window."""

MEASURE = """() => {
  const find = (root) => {
    for (const element of root.querySelectorAll("*")) {
      if (element.tagName === "HUI-SECTIONS-VIEW") return element;
      const inside = element.shadowRoot && find(element.shadowRoot);
      if (inside) return inside;
    }
    return null;
  };
  const view = find(document);
  const wrapper = view.shadowRoot.querySelector(".wrapper");
  return {
    width: view.getBoundingClientRect().width,
    spans: view.sections
      .filter((section) => !section.hidden)
      .map((section) => section.config.column_span ?? 1),
    columns: Number(getComputedStyle(wrapper).getPropertyValue("--column-count")),
    overflow: document.documentElement.scrollWidth - window.innerWidth,
  };
}"""
"""Measure the sections view: its width, the columns of its visible sections, the
columns it shows, and how far the page overflows the window."""


def available_columns(width: float, screen: int, most: int) -> int:
    """Return the columns of a sections view of a width, as Home Assistant does."""
    gap = NARROW_COLUMN_GAP if screen <= NARROW_SCREEN else COLUMN_GAP
    columns = int((width - 2 * gap + gap) // (COLUMN_MIN_WIDTH + gap))
    return max(1, min(columns, most))


def problems_of(layout: dict[str, Any], screen: int, touch: bool) -> list[str]:
    """Return what is wrong with the layout of the sections at a screen width."""
    most = TOUCH_MAX_COLUMNS if touch else MAX_COLUMNS
    available = available_columns(layout["width"], screen, most)
    spans: list[int] = layout["spans"]
    problems = []
    if layout["columns"] != available:
        problems.append(f"{layout['columns']} of {available} columns")
    if any(span > available for span in spans):
        problems.append(f"sections of {spans} columns in {available}")
    if available >= ONE_ROW and sum(spans) != available:
        problems.append(f"sections of {spans} columns in a row of {available}")
    if layout["overflow"] > 0:
        problems.append(f"{layout['overflow']} px wider than the screen")
    return problems


async def measured(page: Page, width: int) -> dict[str, Any]:
    """Resize the window to a width, and measure its sections view."""
    await page.set_viewport_size({"width": width, "height": HEIGHT})
    await page.wait_for_timeout(LAYOUT_MS)
    layout: dict[str, Any] = await page.evaluate(MEASURE)
    return layout


async def set_up_station(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock
) -> None:
    """Set the door station up with every section of its view: its motion too."""
    events = FakeEvents((VMD,))
    events.connected = True
    door.hik.events = events
    door.read_overview.return_value = OVERVIEW
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


@pytest.fixture
def dashboard() -> dict[str, Any]:
    """Return the dashboard of the integration: its strategy builds its views."""
    return {"strategy": {"type": "custom:hikvision-indoor-station"}}


@pytest.mark.parametrize("pointer", POINTERS)
@pytest.mark.parametrize("sidebar", SIDEBARS)
async def test_every_screen(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
    sidebar: str,
    pointer: str,
) -> None:
    """A door station: its card, its motion and its visits, on every screen."""
    await set_up_station(hass, entry, door)
    touch = POINTERS[pointer]
    widths = screens()

    problems = []
    async with opened(
        browser,
        frontend_url,
        "/lovelace/0",
        hass_access_token,
        max(widths),
        stored={"dockedSidebar": sidebar},
        touch=touch,
    ) as page:
        # The strategy asks the browser for its pointer as it builds the view
        assert await page.evaluate("matchMedia('(pointer: coarse)').matches") is touch
        for width, names in widths.items():
            layout = await measured(page, width)
            problems += [
                f"{width} px ({names[0]}…): {problem}"
                for problem in problems_of(layout, width, touch)
            ]

    assert not problems, "\n".join(problems)
