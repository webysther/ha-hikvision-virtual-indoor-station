"""The dashboard of the integration, in a browser, as a screenshot."""

from __future__ import annotations

from typing import Final
from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from playwright.async_api import Browser
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from tests.visual import differs, opened
from tests.visual.test_card import picture  # noqa: F401  # a picture the card draws
from tests.visual.test_layouts import dashboard, set_up_station  # noqa: F401

pytestmark = pytest.mark.visual

IPAD_ZOOMED: Final = round(1180 / 0.75)
"""An iPad Air in landscape (1180 px) at 75% in Safari: 1573 px, as wide as a laptop
on which the sections view of Home Assistant has four columns."""

CHARTS: Final = 'img[src*="/api/image_proxy/"]'
"""The clocks, images of the integration: their numbers are drawn in the sans-serif of
the machine, which changes from one to another. Masked: their place and size are
compared, their drawing is the one of test_charts.py."""

MASK_COLOR: Final = "#333333"
"""The color over the clocks: a gray of the dark theme, as a card."""


async def test_one_station_on_an_ipad(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A door station on an iPad zoomed out: three columns, as on a touch screen.

    The card with what the door station sees now under it, its motion and its visits
    in a row, rather than the visits alone under the card.
    """
    await set_up_station(hass, entry, door)

    async with opened(
        browser,
        frontend_url,
        "/lovelace/0",
        hass_access_token,
        IPAD_ZOOMED,
        touch=True,
    ) as page:
        image = await page.screenshot(
            full_page=True,
            animations="disabled",
            caret="hide",
            mask=[page.locator(CHARTS)],
            mask_color=MASK_COLOR,
        )

    assert not differs("dashboard-one-station-ipad", image)
