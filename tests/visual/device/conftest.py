"""The real door station of ``.env`` (see ``.env.example``), and a guard: only reads.

The tests here run only with ``pytest -m device``, never in CI, and are skipped without
``DEVICE_HOST`` and ``DEVICE_PASSWORD``. Every ISAPI request the integration makes is a
GET, or a POST of the searches it reads with: any other request fails the test before
it leaves, so the door station is never changed. Its calls stay the tests'
(FakeCallServer): its VoIP line calls the Home Assistant it points at, not this one.
Only it and this machine are reached.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any

from aiohikvision.isapi.wire.link import IsapiLink, Reply
from aiohikvision.services.intercom import access_log, overview
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
import pytest_socket

from custom_components.hikvision_virtual_indoor_station.config_flow import (
    IndoorStationConfigFlow,
)
from custom_components.hikvision_virtual_indoor_station.const import CONF_SIP, DOMAIN
from custom_components.hikvision_virtual_indoor_station.groups import (
    CONF_SHOWN_GROUPS,
    ENTITY_GROUPS,
)

from ..conftest import LOCALHOST

READ_ONLY_POSTS = (
    access_log.SEARCH_PATH,
    overview.EVENTS_PATH,
    overview.LINKED_PATH,
)
"""The POSTs the integration reads with: its access log, how many entries it holds,
and the devices linked to it (searches, which change nothing)."""

RESULTS = Path(os.environ.get("DEVICE_RESULTS", "/tmp/hikvision-indoor-station-device"))
"""Where the screenshots of the door station go: out of the repository, as they show
someone's door (``DEVICE_RESULTS`` in ``.env`` moves them)."""


@dataclass(frozen=True, slots=True)
class Account:
    """Where the door station is, and the account to read it with."""

    host: str
    username: str
    password: str
    port: int


@pytest.fixture
def account() -> Account:
    """Return the door station of ``.env``; skip without one."""
    host, password = os.environ.get("DEVICE_HOST"), os.environ.get("DEVICE_PASSWORD")
    if not host or not password:
        pytest.skip("no door station: fill DEVICE_HOST and DEVICE_PASSWORD in .env")
    if (os.environ.get("DEVICE_HTTPS") or "").lower() in {"1", "true", "yes"}:
        pytest.skip("the integration reaches its door station over HTTP")
    return Account(
        host,
        os.environ.get("DEVICE_USERNAME") or "admin",
        password,
        int(os.environ.get("DEVICE_PORT") or 80),
    )


def _allowed(method: str, path: str) -> bool:
    return method == "GET" or (method == "POST" and path in READ_ONLY_POSTS)


@pytest.fixture(autouse=True)
def read_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse, before it leaves, any request that could change the door station."""
    call, open_stream = IsapiLink.call, IsapiLink.open_stream

    async def guarded_call(
        self: IsapiLink,
        method: str,
        path: str,
        *,
        body: bytes | str | None = None,
        content_type: str = "application/xml; charset=UTF-8",
    ) -> Reply:
        assert _allowed(method, path), f"device tests only read: {method} {path}"
        return await call(self, method, path, body=body, content_type=content_type)

    @asynccontextmanager
    async def guarded_stream(
        self: IsapiLink,
        path: str,
        **kwargs: Any,  # IsapiLink.open_stream's options, passed on
    ) -> AsyncIterator[object]:
        method = kwargs.get("method", "GET")
        assert _allowed(method, path), f"device tests only read: {method} {path}"
        async with open_stream(self, path, **kwargs) as stream:
            yield stream

    async def refused_upload(self: IsapiLink, path: str, **kwargs: object) -> None:
        raise AssertionError(f"device tests only read: upload to {path}")

    monkeypatch.setattr(IsapiLink, "call", guarded_call)
    monkeypatch.setattr(IsapiLink, "open_stream", guarded_stream)
    monkeypatch.setattr(IsapiLink, "open_upload", refused_upload)


@pytest.fixture
def device_entry(account: Account, socket_enabled: None) -> MockConfigEntry:
    """Return the entry of the door station of ``.env``, which only it is reached for.

    Without a unique ID: setting up gives the door station's device its serial. Every
    group shown, no sub module read: the tests look at the card, not at the screen.
    """
    pytest_socket.socket_allow_hosts([LOCALHOST, account.host])
    return MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        data={
            CONF_HOST: account.host,
            CONF_USERNAME: account.username,
            CONF_PASSWORD: account.password,
            CONF_PORT: account.port,
        },
        options={CONF_SIP: True, CONF_SHOWN_GROUPS: list(ENTITY_GROUPS)},
        minor_version=IndoorStationConfigFlow.MINOR_VERSION,
    )


@pytest.fixture
async def loaded_device(
    hass: HomeAssistant, frontend_url: str, device_entry: MockConfigEntry
) -> AsyncGenerator[MockConfigEntry]:
    """Set the door station of ``.env`` up, after the frontend; unload it after."""
    device_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(device_entry.entry_id)
    await hass.async_block_till_done()
    yield device_entry
    # Its RTSP sessions and alert stream end with it
    assert await hass.config_entries.async_unload(device_entry.entry_id)
    await hass.async_block_till_done()
