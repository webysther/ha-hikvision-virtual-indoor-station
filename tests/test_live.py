"""Watching live: the pictures of a stream for the cards' WebCodecs decoder."""

from __future__ import annotations

import asyncio
import base64
from collections.abc import Awaitable, Callable, Generator
from typing import Any, Self
from unittest.mock import patch

from aiohikvision import (
    AudioConfig,
    DecoderConfig,
    HikvisionError,
    StreamId,
    VideoChunk,
)
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.hikvision_virtual_indoor_station.const import DOMAIN

from .conftest import DOOR_IP, PACKAGE

CONFIG = DecoderConfig("avc1.640032")
KEY = VideoChunk(0, True, b"\x00\x00\x00\x01key")
DELTA = VideoChunk(33_333, False, b"\x00\x00\x00\x01delta")


class FakeView:
    """A viewer of a stream: what the hub hands, then the end it was told."""

    def __init__(self, url: Callable[[], Awaitable[str]], hub: FakeHub) -> None:
        """Watch the stream at the address the coroutine gives."""
        self.url = url
        self.hub = hub
        self.items = list(hub.items)
        self.address: str | None = None
        self.left = False

    async def __aenter__(self) -> Self:
        """Join, reading the address as the library does."""
        self.address = await self.url()
        return self

    async def __aexit__(self, *exc: object) -> None:
        """Leave the stream."""
        self.left = True

    def __aiter__(self) -> Self:
        """Read the stream."""
        return self

    async def __anext__(self) -> Any:
        """Return the next item; then end, fail, or wait for more."""
        if self.items:
            return self.items.pop(0)
        if self.hub.error is not None:
            raise self.hub.error
        if self.hub.endless:
            await asyncio.Event().wait()
        raise StopAsyncIteration


class FakeHub:
    """The live sessions of the door station; each test says what the stream does."""

    def __init__(self) -> None:
        """Bring a key and a delta picture, then end; sound is not sent."""
        self.items: list[Any] = [CONFIG, KEY, AudioConfig("ulaw", 8000, 1), DELTA]
        self.error: Exception | None = None
        self.endless = False
        self.views: list[FakeView] = []
        self.closed = False

    def view(self, url: Callable[[], Awaitable[str]]) -> FakeView:
        """Return a viewer of the stream at the address the coroutine gives."""
        self.views.append(FakeView(url, self))
        return self.views[-1]

    async def close(self) -> None:
        """End every session."""
        self.closed = True


@pytest.fixture
def hub() -> Generator[FakeHub]:
    """Replace the library's hub of live sessions."""
    fake = FakeHub()
    with patch(f"{PACKAGE}.station.LiveHub", return_value=fake):
        yield fake


async def watch(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    entry: MockConfigEntry,
    **fields: Any,
) -> Any:
    """Start watching live; return the client, after its reply."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/live", "entry_id": entry.entry_id, **fields}
    )
    reply = await client.receive_json()
    return client, reply


async def test_the_pictures_of_the_main_stream(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """The codec, then each picture, then the end; the browser gets no address."""
    client, reply = await watch(hass, hass_ws_client, loaded)
    assert reply["success"]
    events = [(await client.receive_json())["event"] for _ in range(4)]
    assert events == [
        {"type": "config", "codec": "avc1.640032"},
        {
            "type": "video",
            "timestamp": 0,
            "keyframe": True,
            "data": base64.b64encode(KEY.data).decode(),
        },
        {
            "type": "video",
            "timestamp": 33_333,
            "keyframe": False,
            "data": base64.b64encode(DELTA.data).decode(),
        },
        {"type": "ended"},
    ]
    [view] = hub.views
    assert (
        view.address == f"rtsp://admin:s3cret-pass@{DOOR_IP}:554/Streaming/Channels/101"
    )
    assert view.left
    # Ended by itself: nothing left to unsubscribe
    await client.send_json_auto_id(
        {"type": "unsubscribe_events", "subscription": reply["id"]}
    )
    assert (await client.receive_json())["error"]["code"] == "not_found"


async def test_another_stream(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """A stream the door station has is named by its id; the cards share the hub."""
    client, reply = await watch(hass, hass_ws_client, loaded, stream="102")
    assert reply["success"]
    while (await client.receive_json())["event"]["type"] != "ended":
        pass
    _, again = await watch(hass, hass_ws_client, loaded)
    assert again["success"]
    await hass.async_block_till_done(wait_background_tasks=True)
    assert [view.address.rsplit("/", 1)[1] for view in hub.views] == ["102", "101"]


async def test_streams_it_does_not_have(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """Nothing to watch in a stream that is not there, nor in an unknown door."""
    _, reply = await watch(hass, hass_ws_client, loaded, stream="103")
    assert reply["error"]["code"] == "not_found"
    _, reply = await watch(hass, hass_ws_client, loaded, stream="main")
    assert reply["error"]["code"] == "invalid_format"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/live", "entry_id": "nope"})
    assert (await client.receive_json())["error"]["code"] == "not_found"
    assert hub.views == []


async def test_a_door_station_that_does_not_list_its_streams(
    hass: HomeAssistant, loaded: MockConfigEntry, hub: FakeHub
) -> None:
    """Its main stream is still there; without streaming, nothing is."""
    station = loaded.runtime_data
    station.streams = ()
    assert station.live_view(StreamId(1, 1)) is not None
    station.streaming = None
    assert station.live_view(StreamId(1, 1)) is None


async def test_a_stream_that_fails(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """The card is told, without the address the error names."""
    hub.items = []
    hub.error = HikvisionError(f"rtsp://{DOOR_IP}:554/Streaming/Channels/101 failed")
    client, reply = await watch(hass, hass_ws_client, loaded)
    assert reply["success"]
    assert (await client.receive_json())["event"] == {"type": "error"}


async def test_the_card_stops_watching(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """Unsubscribing leaves the stream at once, with nothing more sent."""
    hub.endless = True
    client, reply = await watch(hass, hass_ws_client, loaded)
    for _ in range(3):
        await client.receive_json()
    await client.send_json_auto_id(
        {"type": "unsubscribe_events", "subscription": reply["id"]}
    )
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hub.views[0].left
    await client.send_json_auto_id({"type": "ping"})
    assert (await client.receive_json())["type"] == "pong"


async def test_unloading_ends_the_sessions(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    loaded: MockConfigEntry,
    hub: FakeHub,
) -> None:
    """The door station's live sessions end with its entry."""
    await watch(hass, hass_ws_client, loaded)
    await hass.config_entries.async_unload(loaded.entry_id)
    assert hub.closed
