"""The card of a door station, in a browser, with the door station of the tests."""

from __future__ import annotations

from io import BytesIO
from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from PIL import Image
from playwright.async_api import Browser
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from tests.visual import LAPTOP, PHONE, card_screenshot, differs, opened

pytestmark = pytest.mark.visual


@pytest.fixture(autouse=True)
def picture(streaming: MagicMock) -> None:
    """Have the door station's camera give a picture a browser draws: a gray one."""
    jpeg = BytesIO()
    Image.new("RGB", (1280, 720), "#56606b").save(jpeg, "JPEG")
    streaming.snapshot.return_value = jpeg.getvalue()


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Set the door station up, after the frontend."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_card(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """The card of a door station nobody calls: its picture and its keys."""
    await _set_up(hass, entry)

    problems = []
    for width in (PHONE, LAPTOP):
        async with opened(
            browser, frontend_url, "/lovelace/door", hass_access_token, width
        ) as page:
            problems.append(differs(f"card-{width}", await card_screenshot(page)))

    assert not [problem for problem in problems if problem]


async def test_a_door_a_person_named(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A door's key takes the name a person gave its button (issue #3)."""
    await _set_up(hass, entry)
    entity_registry.async_update_entity(
        "button.door_station_open_door_1", name="Open gate"
    )
    await hass.async_block_till_done()

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
    ) as page:
        await page.get_by_role("button", name="Open gate").wait_for()
        # The other door keeps the name the integration gives it
        await page.get_by_role("button", name="Open door 2").wait_for()
