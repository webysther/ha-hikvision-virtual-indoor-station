"""The card of a door station, in a browser, with the door station of the tests."""

from __future__ import annotations

import asyncio
from io import BytesIO
from typing import Any, Self
from unittest.mock import MagicMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from PIL import Image
from playwright.async_api import Browser
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from tests.conftest import PACKAGE
from tests.visual import LAPTOP, PHONE, card_screenshot, differs, opened

pytestmark = pytest.mark.visual


@pytest.fixture(autouse=True)
def picture(streaming: MagicMock) -> None:
    """Have the door station's camera give a picture a browser draws: a gray one."""
    jpeg = BytesIO()
    Image.new("RGB", (1280, 720), "#56606b").save(jpeg, "JPEG")
    streaming.snapshot.return_value = jpeg.getvalue()


class SilentView:
    """A viewer of a stream that brings nothing until it is left: no RTSP is opened."""

    async def __aenter__(self) -> Self:
        """Join the stream."""
        return self

    async def __aexit__(self, *exc: object) -> None:
        """Leave the stream."""

    def __aiter__(self) -> Self:
        """Read the stream."""
        return self

    async def __anext__(self) -> Any:
        """Wait: the stream brings nothing."""
        await asyncio.Event().wait()


class SilentHub:
    """The live sessions of the door station, none of which brings a picture."""

    def view(self, url: Any, **kwargs: Any) -> SilentView:
        """Return a viewer of a stream."""
        return SilentView()

    async def close(self) -> None:
        """End every session."""


async def _set_up(
    hass: HomeAssistant, entry: MockConfigEntry, options: dict[str, Any] | None = None
) -> None:
    """Set the door station up, after the frontend, with these options, its calls on."""
    entry.add_to_hass(hass)
    if options is not None:
        hass.config_entries.async_update_entry(entry, options={"sip": True, **options})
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
        # The other door is named as a door: its key opens it
        await page.get_by_role("button", name="Door 2").wait_for()


ONLY_OPEN_AND_TALK: dict[str, Any] = {
    "views": [
        {
            "title": "Door",
            "path": "door",
            "type": "sections",
            "sections": [
                {
                    "type": "grid",
                    "cards": [
                        {
                            "type": "custom:hikvision-indoor-station-card",
                            "show_answer": False,
                            "show_hang_up": False,
                        }
                    ],
                }
            ],
        }
    ]
}
"""A card without the keys of a call: it monitors, talks and opens (issue #3)."""


@pytest.mark.parametrize("dashboard", [ONLY_OPEN_AND_TALK])
async def test_a_card_without_the_call_keys(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """Answer and Hang up are hidden; the other keys take their room."""
    await _set_up(hass, entry)

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
    ) as page:
        assert not await page.get_by_role("button", name="Answer").is_visible()
        assert not await page.get_by_role("button", name="Hang up").is_visible()
        await page.get_by_role("button", name="Monitor").wait_for()
        problem = differs(
            f"card-without-call-keys-{PHONE}", await card_screenshot(page)
        )

    assert problem is None, problem


async def test_a_card_of_a_door_station_that_does_not_call(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """With its calls (SIP) off: no key of a call, no warning that it cannot call."""
    await _set_up(hass, entry, {"sip": False})

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
    ) as page:
        await page.get_by_role("button", name="Monitor").wait_for()
        await page.get_by_role("button", name="Door 1").wait_for()
        for name in ("Answer", "Hang up", "Mute ringer"):
            assert not await page.get_by_role("button", name=name).is_visible(), name
        assert not await page.get_by_text("is not registered").is_visible()
        problem = differs(f"card-without-calls-{PHONE}", await card_screenshot(page))

    assert problem is None, problem


async def test_the_defaults_of_the_cards(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A card that sets nothing takes the door station's options for its cards."""
    await _set_up(hass, entry, {"card": {"show_answer": False, "show_hang_up": False}})

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
    ) as page:
        await page.get_by_role("button", name="Monitor").wait_for()
        assert not await page.get_by_role("button", name="Answer").is_visible()
        problem = differs(
            f"card-without-call-keys-{PHONE}", await card_screenshot(page)
        )

    assert problem is None, problem


async def test_a_card_always_live(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A card always live monitors while idle, until Monitor is tapped off."""
    await _set_up(hass, entry, {"card": {"always_live": True}})

    with patch(f"{PACKAGE}.station.LiveHub", return_value=SilentHub()):
        async with opened(
            browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
        ) as page:
            # Monitor is lit: a tap stops the live video
            stop = page.get_by_role("button", name="Stop monitoring")
            await stop.wait_for()
            await page.get_by_text("Live", exact=True).wait_for()
            await stop.click()
            await page.get_by_role("button", name="Monitor", exact=True).wait_for()
            await page.get_by_text("Live", exact=True).wait_for(state="hidden")


async def test_the_picture_opens_the_camera(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A tap on the door's picture opens Home Assistant's dialog of the camera."""
    await _set_up(hass, entry)

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
    ) as page:
        await page.get_by_role("button", name="Monitor", exact=True).wait_for()
        await page.locator("hikvision-indoor-station-card .screen").click()
        await (
            page.locator("ha-more-info-dialog")
            .get_by_text("Main stream")
            .first.wait_for()
        )


async def test_a_live_picture_opens_nothing(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    entry: MockConfigEntry,
    door: MagicMock,
) -> None:
    """A live screen already plays the door: a tap on it opens no dialog."""
    await _set_up(hass, entry, {"card": {"always_live": True}})

    with patch(f"{PACKAGE}.station.LiveHub", return_value=SilentHub()):
        async with opened(
            browser, frontend_url, "/lovelace/door", hass_access_token, PHONE
        ) as page:
            await page.get_by_role("button", name="Stop monitoring").wait_for()
            await page.locator("hikvision-indoor-station-card .screen").click()
            await page.wait_for_timeout(500)
            assert (
                not await page.locator("ha-more-info-dialog")
                .get_by_text("Main stream")
                .count()
            )
