"""The live video of a door station for the cards: its pictures, for WebCodecs.

While the door rings and during a call, the card decodes the door's video itself
(WebCodecs) instead of waiting for a camera player: Home Assistant reads each stream of
the door station once (aiohikvision's LiveHub, one RTSP session), and every card gets
its pictures from the last key picture on, so it shows the door at once.

The pictures go over a websocket of their own, not Home Assistant's: they are binary
(no base64), and a card that cannot keep up (a phone on a slow network, a tab in the
background) slows only its own socket: sending waits for it, and the library then has
it skip to the next key picture. On Home Assistant's websocket the pictures would queue
ahead of the state, the commands of the call, and in the end close it.

Two sources, as the card's ``video`` chooses: a stream of the door station (RTSP, while
it rings and during a call), or the video of the answered call itself (SIP,
``?source=call``, when the card asked for it on answering), read with PyAV and shared by
every card the same way.

The socket is reached by a signed path (``auth/sign_path``), as browsers cannot set
headers on a websocket: ``/api/<domain>/live/<entry_id>?stream=<ISAPI id>``, or
``?source=call``. It sends
``{"type": "config", "codec"}`` (text) before the first picture and when the codec
changes, each picture as a binary message (``HEADER`` then the picture, Annex B), and
``{"type": "ended"}`` or ``{"type": "error"}`` when the stream stops.
"""

from __future__ import annotations

import asyncio
from contextlib import suppress
import logging
import struct
from typing import TYPE_CHECKING, Final

from aiohikvision import DecoderConfig, HikvisionError, StreamId, StreamKind, VideoChunk
from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN

if TYPE_CHECKING:
    from aiohikvision import LiveView

    from .station import IndoorStation

_LOGGER = logging.getLogger(__name__)

URL: Final = f"/api/{DOMAIN}/live/{{entry_id}}"
"""Where a card watches a door station live."""

HEADER: Final = struct.Struct(">BQ")
"""Before each picture: its flags (KEY_PICTURE) and its time in microseconds."""
SOURCE_CALL: Final = "call"
"""The ``source`` of the answered call's video (SIP); without it, a stream (RTSP)."""
KEY_PICTURE: Final = 0x01
"""The flag of a key picture, where a decoder can start."""

HEARTBEAT: Final = 30.0
"""Seconds between pings, so a card that vanished (a phone asleep) is noticed."""


@callback
def async_register(hass: HomeAssistant) -> None:
    """Serve the live video of the door stations."""
    hass.http.register_view(LiveVideoView())


def default_stream(station: IndoorStation) -> StreamId:
    """Return the stream a card watches: the sub stream, when the door station has one.

    A card is a few hundred pixels wide: the sub stream (720p on a DS-KD8003) looks the
    same there, at half the bits of the main one, which matters on a phone's network.
    """
    for stream in station.streams:
        if stream.id.kind is StreamKind.SUB:
            return stream.id
    return StreamId(1, 1)


def picture_message(chunk: VideoChunk) -> bytes:
    """Return the binary message of a picture: its header, then the picture."""
    flags = KEY_PICTURE if chunk.keyframe else 0
    return HEADER.pack(flags, chunk.timestamp_us) + chunk.data


class LiveVideoView(HomeAssistantView):
    """The websocket a card watches a door station's stream on."""

    url = URL
    name = f"api:{DOMAIN}:live"

    async def get(self, request: web.Request, entry_id: str) -> web.StreamResponse:
        """Send the stream's pictures until it ends or the card leaves."""
        hass = request.app[KEY_HASS]
        entry = hass.config_entries.async_get_entry(entry_id)
        if (
            entry is None
            or entry.domain != DOMAIN
            or entry.state is not ConfigEntryState.LOADED
        ):
            return web.Response(status=404)
        station: IndoorStation = entry.runtime_data
        source = request.query.get("source")
        if source == SOURCE_CALL:
            view = station.call_video()
        elif source is not None:
            return web.Response(status=400)
        else:
            try:
                stream = (
                    StreamId.parse(request.query["stream"])
                    if "stream" in request.query
                    else default_stream(station)
                )
            except ValueError:
                return web.Response(status=400)
            view = station.live_view(stream)
        if view is None:
            return web.Response(status=404)
        socket = web.WebSocketResponse(heartbeat=HEARTBEAT)
        await socket.prepare(request)
        sending = asyncio.create_task(_send(socket, view))
        # The card sends nothing: reading notices when it closes
        listening = asyncio.create_task(_listen(socket))
        try:
            await asyncio.wait(
                {sending, listening}, return_when=asyncio.FIRST_COMPLETED
            )
            # Closed while still reading: the card's answer to the close is read
            await socket.close()
        finally:
            # Also when the card's connection drops: aiohttp then cancels this handler
            for task in (sending, listening):
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
        return socket


async def _send(socket: web.WebSocketResponse, view: LiveView) -> None:
    """Send what the stream brings, waiting for the card, then how it ended."""
    end = {"type": "ended"}
    try:
        async with view:
            async for item in view:
                if isinstance(item, DecoderConfig):
                    await socket.send_json({"type": "config", "codec": item.codec})
                elif isinstance(item, VideoChunk):
                    await socket.send_bytes(picture_message(item))
                # The sound is not read: it comes over SIP during a call
    except HikvisionError as err:
        # Its message names the door station's address: kept to the log
        _LOGGER.debug("The live stream stopped: %s", err)
        end = {"type": "error"}
    except ConnectionResetError:
        return  # the card left while a picture was on its way
    await socket.send_json(end)


async def _listen(socket: web.WebSocketResponse) -> None:
    """Read until the card closes its socket; what else it sends is ignored."""
    async for _message in socket:
        pass
