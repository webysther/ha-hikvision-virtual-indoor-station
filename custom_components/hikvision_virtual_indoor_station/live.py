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

While someone monitors the door, the card asks for its sound too (``?sound=1``): the
sound of the stream (G.711) comes over the same socket, and the card plays it as it
plays the sound of a call (Web Audio, allowed by the tap on Monitor). Home Assistant's
camera player cannot be relied on for it: its HLS, which an iPad plays, drops G.711, and
phones keep the player silent when its sound is turned on after the tap.

The socket is reached by a signed path (``auth/sign_path``), as browsers cannot set
headers on a websocket: ``/api/<domain>/live/<entry_id>?stream=<ISAPI id>``, or
``?source=call``, with ``&sound=1`` (or ``?sound=1``) for the sound. It sends
``{"type": "config", "codec"}`` (text) before the first picture and when the codec
changes, each picture as a binary message (``HEADER`` then the picture, Annex B),
``{"type": "sound", "codec"}`` before the sound and each piece of sound as a binary
message (``HEADER`` with the SOUND flag, then G.711), and ``{"type": "ended"}`` or
``{"type": "error"}`` when the stream stops.
"""

from __future__ import annotations

import asyncio
from contextlib import suppress
import logging
import struct
from typing import TYPE_CHECKING, Final

from aiohikvision import (
    AudioChunk,
    AudioConfig,
    DecoderConfig,
    HikvisionError,
    StreamId,
    StreamKind,
    VideoChunk,
)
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
SOUND: Final = 0x02
"""The flag of a piece of sound: the message is G.711, not a picture."""
SOUND_QUERY: Final = "sound"
"""The query that asks for the stream's sound too (``sound=1``), while monitoring."""
SOUND_CODECS: Final = {"ulaw": "G.711ulaw", "alaw": "G.711alaw"}
"""The sound the card plays, from the library's names to door-sound.js's."""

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


def sound_stream(station: IndoorStation) -> StreamId:
    """Return the stream a card monitors: the lightest one with the door's sound.

    A door station may leave the sound out of its sub stream: then the main stream,
    whose picture is larger but which has the sound monitoring is for.
    """
    with_sound = [stream for stream in station.streams if stream.audio is not None]
    for stream in with_sound:
        if stream.id.kind is StreamKind.SUB:
            return stream.id
    return with_sound[0].id if with_sound else default_stream(station)


def picture_message(chunk: VideoChunk) -> bytes:
    """Return the binary message of a picture: its header, then the picture."""
    flags = KEY_PICTURE if chunk.keyframe else 0
    return HEADER.pack(flags, chunk.timestamp_us) + chunk.data


def sound_message(chunk: AudioChunk) -> bytes:
    """Return the binary message of a piece of sound: its header, then the G.711."""
    return HEADER.pack(SOUND, chunk.timestamp_us) + chunk.data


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
        # The call's sound comes over SIP (the listen command): only a stream brings it
        sound = request.query.get(SOUND_QUERY) == "1"
        if source == SOURCE_CALL:
            view = station.call_video()
        elif source is not None:
            return web.Response(status=400)
        else:
            try:
                if "stream" in request.query:
                    stream = StreamId.parse(request.query["stream"])
                else:
                    stream = sound_stream(station) if sound else default_stream(station)
            except ValueError:
                return web.Response(status=400)
            view = station.live_view(stream, audio=sound)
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
    # Only sound the card can decode goes: a door station sends G.711
    playable = False
    try:
        async with view:
            async for item in view:
                if isinstance(item, DecoderConfig):
                    await socket.send_json({"type": "config", "codec": item.codec})
                elif isinstance(item, VideoChunk):
                    await socket.send_bytes(picture_message(item))
                elif isinstance(item, AudioConfig):
                    playable = item.codec in SOUND_CODECS
                    if playable:
                        codec = SOUND_CODECS[item.codec]
                        await socket.send_json({"type": "sound", "codec": codec})
                elif isinstance(item, AudioChunk) and playable:
                    await socket.send_bytes(sound_message(item))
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
