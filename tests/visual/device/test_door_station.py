"""The card with the real door station of ``.env``, in a browser.

Run with ``pytest -m device -s``: it prints where its screenshots are.

What the mocked tests cannot show: that the door station loads, and that its picture
reaches the card (RTSP, the live socket, WebCodecs in a worker), as in issue #4, where
the card monitored a black screen.
"""

from __future__ import annotations

import asyncio
from io import BytesIO
from typing import Final

from homeassistant.components.camera import async_get_image
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from PIL import Image
from playwright.async_api import Browser, ConsoleMessage
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.camera import SHAPE_TOLERANCE
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from tests.visual import CARD, LAPTOP, PHONE, opened

from .conftest import RESULTS

pytestmark = pytest.mark.device

FIRST_PICTURE: Final = "first picture in"
"""What the card tells in the console once a picture of the video is on the screen."""

FIRST_PICTURE_TIMEOUT: Final = 30
"""How long the door station's picture may take to arrive, in seconds: its RTSP session
opens in a second or two, and its next key frame comes within its I-frame interval."""

DARK: Final = 24
"""A pixel darker than this, in each channel, is black (the card's empty screen)."""

LIT_SHARE: Final = 0.2
"""The share of the video's pixels that must not be black: a picture of a door at night
is dark, not black."""


def _entity_of(
    hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str
) -> str | None:
    """Return the entity ID of one of the door station's entities, by its key.

    Its unique ID starts with the door station's serial, which setting up gave.
    """
    unique_id = f"{entry.runtime_data.unique_id}_{key}"
    return er.async_get(hass).async_get_entity_id(domain, DOMAIN, unique_id)


async def test_the_door_station_loads(
    hass: HomeAssistant, loaded_device: MockConfigEntry
) -> None:
    """It loads, with its camera and the home page of its web page (issue #4)."""
    assert loaded_device.state is ConfigEntryState.LOADED
    camera = _entity_of(hass, loaded_device, "camera", "camera")
    assert camera is not None
    assert hass.states.get(camera).state != STATE_UNAVAILABLE
    # A DS-KD8003 (V3.7.3) gives its home page: its counts are entities
    if (persons := _entity_of(hass, loaded_device, "sensor", "persons")) is not None:
        assert hass.states.get(persons).state != STATE_UNAVAILABLE


async def test_a_snapshot_takes_the_size_of_the_stream(
    hass: HomeAssistant, loaded_device: MockConfigEntry
) -> None:
    """Its picture is the stream's; at least in its shape, if it refuses the size."""
    camera = _entity_of(hass, loaded_device, "camera", "camera")
    assert camera is not None
    video = loaded_device.runtime_data.streams[0].video
    assert video is not None
    image = await async_get_image(hass, camera)
    with Image.open(BytesIO(image.content)) as picture:
        print(f"snapshot {picture.size}, stream {(video.width, video.height)}")
        assert picture.width / picture.height == pytest.approx(
            video.width / video.height, rel=SHAPE_TOLERANCE
        )


@pytest.mark.parametrize("width", [PHONE, LAPTOP])
async def test_monitoring_shows_the_door(
    hass: HomeAssistant,
    frontend_url: str,
    browser: Browser,
    hass_access_token: str,
    loaded_device: MockConfigEntry,
    width: int,
) -> None:
    """Monitor draws the door station's picture in the card, not a black screen."""
    pictured = asyncio.Event()
    lines: list[str] = []

    def heard(message: ConsoleMessage) -> None:
        if "Hikvision" in message.text or "video" in message.text:
            lines.append(message.text)
        if FIRST_PICTURE in message.text:
            pictured.set()

    async with opened(
        browser, frontend_url, "/lovelace/door", hass_access_token, width, heard
    ) as page:
        await page.get_by_role("button", name="Monitor").click()
        try:
            async with asyncio.timeout(FIRST_PICTURE_TIMEOUT):
                await pictured.wait()
        except TimeoutError:
            pytest.fail(f"no picture in {FIRST_PICTURE_TIMEOUT} s: {lines}")
        # A few pictures more, past the first key frame
        await page.wait_for_timeout(2000)
        image = await page.locator(CARD).screenshot()
        await page.get_by_role("button", name="Stop monitoring").click()

    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / f"monitoring-{width}.png"
    path.write_bytes(image)
    print(f"\n{path}: " + " | ".join(lines))
    picture = Image.open(BytesIO(image)).convert("RGB")
    # The video's part of the card: its upper half, over the keys
    video = picture.crop((0, 0, picture.width, picture.height // 2))
    pixels = list(video.getdata())
    lit = sum(1 for pixel in pixels if max(pixel) > DARK) / len(pixels)
    assert lit > LIT_SHARE, f"the video is black: {lit:.0%} lit, see {path}"
