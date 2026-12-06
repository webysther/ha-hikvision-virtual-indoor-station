"""Watching live: the pictures of a stream for the cards' WebCodecs decoder."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Awaitable, Callable
from dataclasses import replace
from typing import Any, Self
from unittest.mock import AsyncMock, MagicMock, patch

from aiohikvision import (
    AudioChunk,
    AudioConfig,
    DecoderConfig,
    EndReason,
    HikvisionError,
    StreamId,
    VideoAnswer,
    VideoChunk,
)
from aiohttp import ClientWebSocketResponse, WSMsgType, web
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import (
    ClientSessionGenerator,
    WebSocketGenerator,
)

from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.live import (
    HEADER,
    KEY_PICTURE,
    SOUND,
    SOURCE_CALL,
    _send,
    sound_stream,
)

from .conftest import DOOR_IP, PACKAGE, FakeCallServer

CONFIG = DecoderConfig("avc1.640032")
KEY = VideoChunk(0, True, b"\x00\x00\x00\x01key")
DELTA = VideoChunk(33_333, False, b"\x00\x00\x00\x01delta")
ULAW = AudioConfig("ulaw", 8000, 1)
SOUND_PIECE = AudioChunk(40_000, b"\xff" * 320)


class FakeView:
    """A viewer of a stream: what the hub hands, then the end it was told."""

    def __init__(
        self, url: Callable[[], Awaitable[str]], hub: FakeHub, *, audio: bool
    ) -> None:
        """Watch the stream at the address the coroutine gives; its sound with audio."""
        self.url = url
        self.hub = hub
        self.audio = audio
        sound = (AudioConfig, AudioChunk)
        self.items = [
            item for item in hub.items if audio or not isinstance(item, sound)
        ]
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
        """Bring a key and a delta picture, and the sound to whom asks; then end."""
        self.items: list[Any] = [CONFIG, KEY, ULAW, SOUND_PIECE, DELTA]
        self.error: Exception | None = None
        self.endless = False
        self.views: list[FakeView] = []
        self.closed = False

    def view(
        self,
        url: Callable[[], Awaitable[str]],
        *,
        audio: bool = False,
        on_refused: Any = None,
    ) -> FakeView:
        """Return a viewer of the stream at the address the coroutine gives."""
        self.on_refused = on_refused
        self.views.append(FakeView(url, self, audio=audio))
        return self.views[-1]

    async def close(self) -> None:
        """End every session."""
        self.closed = True


@pytest.fixture
async def hub(hass: HomeAssistant) -> AsyncGenerator[FakeHub]:
    """Replace the library's hub of live sessions; the card signs its path.

    Asked for before the entry is loaded: the socket is served once HTTP runs.
    """
    assert await async_setup_component(hass, "http", {})
    assert await async_setup_component(hass, "auth", {})
    fake = FakeHub()
    with patch(f"{PACKAGE}.station.LiveHub", return_value=fake):
        yield fake


async def watch(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    entry_id: str,
    query: str = "",
) -> ClientWebSocketResponse:
    """Watch live as the card does: sign the path, then open its socket."""
    path = f"/api/{DOMAIN}/live/{entry_id}{query}"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "auth/sign_path", "path": path})
    signed = (await client.receive_json())["result"]["path"]
    session = await hass_client_no_auth()
    return await session.ws_connect(signed)


async def left(socket: ClientWebSocketResponse, view: FakeView) -> None:
    """Close the card's socket, and wait until the server left the stream."""
    await socket.close()
    for _ in range(100):
        # A moment more, for the server to close its side too
        await asyncio.sleep(0.01)
        if view.left:
            return
    raise AssertionError("the server kept watching")


def picture(data: bytes) -> tuple[bool, int, bytes]:
    """Read a picture's binary message: key or not, its time, the picture."""
    flags, timestamp = HEADER.unpack_from(data)
    return bool(flags & KEY_PICTURE), timestamp, data[HEADER.size :]


async def test_the_pictures_of_the_sub_stream(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """The codec, each picture (binary), then the end; the browser gets no address."""
    socket = await watch(hass, hass_ws_client, hass_client_no_auth, loaded.entry_id)
    assert await socket.receive_json() == {"type": "config", "codec": "avc1.640032"}
    assert picture(await socket.receive_bytes()) == (True, 0, KEY.data)
    assert picture(await socket.receive_bytes()) == (False, 33_333, DELTA.data)
    assert await socket.receive_json() == {"type": "ended"}
    assert (await socket.receive()).type is WSMsgType.CLOSE
    # The server closed it: its close is answered as the card leaves
    await left(socket, hub.views[0])
    [view] = hub.views
    # A card watches the sub stream when there is one: lighter, the same in a card
    assert (
        view.address == f"rtsp://admin:s3cret-pass@{DOOR_IP}:554/Streaming/Channels/102"
    )
    assert view.left
    # An account the RTSP refuses stops the link, as ISAPI's refusal does
    assert hub.on_refused == loaded.runtime_data.streaming.rtsp_refused


async def test_monitoring_brings_the_sound(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """With sound=1, the stream's G.711 comes too, in the card's words and flagged."""
    socket = await watch(
        hass, hass_ws_client, hass_client_no_auth, loaded.entry_id, "?sound=1"
    )
    assert await socket.receive_json() == {"type": "config", "codec": "avc1.640032"}
    assert picture(await socket.receive_bytes()) == (True, 0, KEY.data)
    assert await socket.receive_json() == {"type": "sound", "codec": "G.711ulaw"}
    message = await socket.receive_bytes()
    flags, timestamp = HEADER.unpack_from(message)
    assert (flags, timestamp, message[HEADER.size :]) == (
        SOUND,
        40_000,
        SOUND_PIECE.data,
    )
    assert picture(await socket.receive_bytes()) == (False, 33_333, DELTA.data)
    assert await socket.receive_json() == {"type": "ended"}
    await left(socket, hub.views[0])
    [view] = hub.views
    # The sub stream carries the sound on this door station: the lighter one
    assert view.audio
    assert view.address is not None
    assert view.address.endswith("/102")


async def test_sound_the_card_cannot_play(hass: HomeAssistant) -> None:
    """Sound other than G.711 is left out; the pictures still go."""
    socket = MagicMock()
    socket.send_json = AsyncMock()
    socket.send_bytes = AsyncMock()
    hub = FakeHub()
    hub.items = [CONFIG, AudioConfig("mp4a.40.2", 16000, 1), SOUND_PIECE, KEY]
    await _send(socket, hub.view(AsyncMock(return_value="rtsp://"), audio=True))
    assert [call.args[0] for call in socket.send_json.await_args_list] == [
        {"type": "config", "codec": "avc1.640032"},
        {"type": "ended"},
    ]
    [message] = [call.args[0] for call in socket.send_bytes.await_args_list]
    assert picture(message) == (True, 0, KEY.data)


async def test_the_stream_monitored(
    hass: HomeAssistant, loaded: MockConfigEntry
) -> None:
    """The lightest stream with the sound: the sub stream, else the main one."""
    station = loaded.runtime_data
    assert sound_stream(station) == StreamId(1, 2)
    main, sub = station.streams
    station.streams = (main, replace(sub, audio=None))
    assert sound_stream(station) == StreamId(1, 1)
    # Without sound anywhere, the stream a card watches anyway
    station.streams = (replace(main, audio=None), replace(sub, audio=None))
    assert sound_stream(station) == StreamId(1, 2)
    station.streams = ()
    assert sound_stream(station) == StreamId(1, 1)


async def test_another_stream(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """A stream the door station has is named by its id."""
    socket = await watch(
        hass, hass_ws_client, hass_client_no_auth, loaded.entry_id, "?stream=101"
    )
    assert await socket.receive_json() == {"type": "config", "codec": "avc1.640032"}
    assert hub.views[0].address.endswith("/101")
    await left(socket, hub.views[0])


async def test_the_main_stream_without_others(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """A door station that lists no sub stream is watched on its main stream."""
    loaded.runtime_data.streams = ()
    socket = await watch(hass, hass_ws_client, hass_client_no_auth, loaded.entry_id)
    await socket.receive_json()
    assert hub.views[0].address.endswith("/101")
    await left(socket, hub.views[0])


async def test_what_cannot_be_watched(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """No socket for a stream it does not have, an unknown door, or without signing."""
    for entry_id, query, status in (
        (loaded.entry_id, "?stream=103", 404),
        (loaded.entry_id, "?stream=main", 400),
        ("nope", "", 404),
    ):
        path = f"/api/{DOMAIN}/live/{entry_id}{query}"
        client = await hass_ws_client(hass)
        await client.send_json_auto_id({"type": "auth/sign_path", "path": path})
        signed = (await client.receive_json())["result"]["path"]
        response = await (await hass_client_no_auth()).get(signed)
        assert response.status == status, query
    unsigned = await (await hass_client_no_auth()).get(
        f"/api/{DOMAIN}/live/{loaded.entry_id}"
    )
    assert unsigned.status == 401
    assert hub.views == []


async def test_a_door_station_without_video(
    hass: HomeAssistant, hub: FakeHub, loaded: MockConfigEntry
) -> None:
    """Without streaming, there is nothing to watch; the cards share one hub."""
    station = loaded.runtime_data
    assert station.live_view(StreamId(1, 1)) is not None
    assert station.live_view(StreamId(1, 2)) is not None
    assert len(hub.views) == 2
    station.streaming = None
    assert station.live_view(StreamId(1, 1)) is None


async def test_a_stream_that_fails(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """The card is told, without the address the error names."""
    hub.items = []
    hub.error = HikvisionError(f"rtsp://{DOOR_IP}:554/Streaming/Channels/102 failed")
    socket = await watch(hass, hass_ws_client, hass_client_no_auth, loaded.entry_id)
    assert await socket.receive_json() == {"type": "error"}
    await left(socket, hub.views[0])


async def test_the_card_leaves(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """Closing the socket leaves the stream, while it waits for pictures."""
    hub.endless = True
    socket = await watch(hass, hass_ws_client, hass_client_no_auth, loaded.entry_id)
    for _ in range(3):
        await socket.receive()
    await socket.send_str("ignored")
    await left(socket, hub.views[0])


async def test_unloading_ends_the_sessions(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """The door station's live sessions end with its entry."""
    socket = await watch(hass, hass_ws_client, hass_client_no_auth, loaded.entry_id)
    await socket.receive_json()
    await hass.config_entries.async_unload(loaded.entry_id)
    assert hub.closed
    await left(socket, hub.views[0])


async def test_a_card_gone_while_a_picture_is_sent(hass: HomeAssistant) -> None:
    """Its connection reset: the sending stops, with nothing more to tell it."""
    socket = MagicMock(spec=web.WebSocketResponse)
    socket.send_json = AsyncMock()
    socket.send_bytes = AsyncMock(side_effect=ConnectionResetError)
    hub = FakeHub()
    await _send(socket, hub.view(AsyncMock(return_value="rtsp://192.0.2.1/x")))
    socket.send_json.assert_awaited_once_with(
        {"type": "config", "codec": "avc1.640032"}
    )


async def test_the_video_of_the_call(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """A card that answered with the video watches the call's (SIP), until it ends."""
    station = loaded.runtime_data
    server = FakeCallServer.instances[0]
    call = server.ring()
    await hass.async_block_till_done()
    query = f"?source={SOURCE_CALL}"
    assert station.call_video() is None  # not answered yet

    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": f"{DOMAIN}/call",
            "entry_id": loaded.entry_id,
            "call_id": call.id,
            "action": "answer",
            "video": True,
        }
    )
    answered = await client.receive_json()
    assert answered["success"]
    assert answered["result"]["video"] is True
    assert server.answered_with is VideoAnswer.RECEIVE

    feed = call._video_feed
    assert feed is not None
    feed.take(CONFIG)
    feed.take(KEY)
    socket = await watch(
        hass, hass_ws_client, hass_client_no_auth, loaded.entry_id, query
    )
    assert await socket.receive_json() == {"type": "config", "codec": "avc1.640032"}
    assert picture(await socket.receive_bytes()) == (True, 0, KEY.data)
    feed.take(DELTA)
    assert picture(await socket.receive_bytes()) == (False, 33_333, DELTA.data)
    server.end(call, EndReason.DOOR_HUNG_UP)
    assert await socket.receive_json() == {"type": "ended"}
    assert (await socket.receive()).type is WSMsgType.CLOSE
    await socket.close()
    for _ in range(10):
        await asyncio.sleep(0.01)  # the server closes its side
    assert hub.views == []  # the door's stream was not opened


async def test_no_video_of_the_call(
    hass: HomeAssistant,
    hub: FakeHub,
    hass_ws_client: WebSocketGenerator,
    hass_client_no_auth: ClientSessionGenerator,
    loaded: MockConfigEntry,
) -> None:
    """Answered without it, or with a source unknown: no socket."""
    station = loaded.runtime_data
    server = FakeCallServer.instances[0]
    call = server.ring()
    await station.async_answer(call.id)
    assert server.answered_with is None
    assert station.snapshot()["call"]["video"] is False  # type: ignore[index]
    for query, status in ((f"?source={SOURCE_CALL}", 404), ("?source=nope", 400)):
        path = f"/api/{DOMAIN}/live/{loaded.entry_id}{query}"
        client = await hass_ws_client(hass)
        await client.send_json_auto_id({"type": "auth/sign_path", "path": path})
        signed = (await client.receive_json())["result"]["path"]
        response = await (await hass_client_no_auth()).get(signed)
        assert response.status == status, query
