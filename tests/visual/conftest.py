"""Fixtures of the visual tests: Home Assistant served to a browser."""

from __future__ import annotations

from collections.abc import AsyncGenerator
import logging
import os
from pathlib import Path
import socket
from typing import Any

from dotenv import load_dotenv
from homeassistant.components.http.config import HTTP_STORAGE_SCHEMA
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from playwright.async_api import Browser, async_playwright
import pytest

LOCALHOST = "127.0.0.1"

# The machine's settings of the browser, and the door station of the device tests
load_dotenv(Path(__file__).parents[2] / ".env")

CARD_DASHBOARD: dict[str, Any] = {
    "views": [
        {
            "title": "Door",
            "path": "door",
            "type": "sections",
            "sections": [
                {
                    "type": "grid",
                    "cards": [{"type": "custom:hikvision-indoor-station-card"}],
                }
            ],
        }
    ]
}
"""A dashboard of the user with the card of the first door station, as it is."""


@pytest.fixture(autouse=True)
def disable_http_server() -> None:
    """Let the server of Home Assistant start: the harness keeps it closed."""


@pytest.fixture
def dashboard() -> dict[str, Any]:
    """Return the configuration of the default dashboard; parametrize it."""
    return CARD_DASHBOARD


def free_port() -> int:
    """Return a port of the machine nobody listens on."""
    with socket.socket() as sock:
        sock.bind((LOCALHOST, 0))
        port: int = sock.getsockname()[1]
        return port


@pytest.fixture
async def frontend_url(
    hass: HomeAssistant,
    hass_storage: dict[str, Any],
    socket_enabled: None,
    dashboard: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> str:
    """Serve the frontend of Home Assistant, onboarded, with the dashboard.

    Set up before the integration, which offers its modules (and its live video) only
    to a frontend already set up. Return the address of the server.
    """
    # Each request logs a line at the level of the tests
    monkeypatch.setattr(logging.getLogger("aiohttp.access"), "disabled", True)
    port = free_port()
    hass_storage["onboarding"] = {
        "version": 4,
        "minor_version": 1,
        "key": "onboarding",
        "data": {"done": ["user", "core_config", "analytics", "integration"]},
    }
    hass_storage["lovelace"] = {
        "version": 1,
        "minor_version": 1,
        "key": "lovelace",
        "data": {"config": dashboard},
    }
    # The address as already confirmed: a new one would ask to confirm it
    hass_storage["http"] = {
        "version": 2,
        "minor_version": 2,
        "key": "http",
        "data": {
            "stable": HTTP_STORAGE_SCHEMA(
                {"server_host": [LOCALHOST], "server_port": port}
            ),
            "pending": None,
            "yaml_migration_done": True,
        },
    }
    assert await async_setup_component(hass, "http", {})
    assert await async_setup_component(hass, "frontend", {})
    return f"http://{LOCALHOST}:{port}"


@pytest.fixture
async def browser() -> AsyncGenerator[Browser]:
    """Return Chromium, headless.

    ``CHROMIUM_LIBRARIES`` (in ``.env``) is where the libraries it needs are, on a
    machine that cannot install them (``playwright install --with-deps`` does in CI).
    """
    libraries = os.environ.get("CHROMIUM_LIBRARIES")
    env = {**os.environ, "LD_LIBRARY_PATH": libraries} if libraries else None
    async with async_playwright() as playwright:
        chromium = await playwright.chromium.launch(env=env)
        yield chromium
        await chromium.close()
