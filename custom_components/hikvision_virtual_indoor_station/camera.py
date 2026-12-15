"""The cameras of the door station: one per stream (with sound), and snapshots."""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, Final

from aiohikvision import (
    DeviceRejected,
    HikvisionError,
    Stream,
    StreamId,
    StreamKind,
    Unsupported,
)
from homeassistant.components.camera import Camera, CameraEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from PIL import Image  # Pillow comes with Home Assistant (its own requirement)

from . import IndoorStationConfigEntry
from .entity import IndoorStationEntity

if TYPE_CHECKING:
    from aiohikvision import Streaming

    from .station import IndoorStation

PARALLEL_UPDATES = 0

MAIN: Final = StreamId(1, 1)
"""The main stream of the door station: the camera it had before it had more."""

# The entities of the other streams, by their place in the channel
TRANSLATION_KEYS: Final = {
    StreamKind.MAIN: "main_stream",
    StreamKind.SUB: "sub_stream",
    StreamKind.THIRD: "third_stream",
}

# How much the shape of a picture may differ from the shape of its stream and be left as
# it is: sizes are rounded (1920x1080 and 1280x720 are both 16:9, 1366x768 nearly).
SHAPE_TOLERANCE: Final = 0.02
# The JPEG quality of a reshaped picture: well above Pillow's default (75), so redrawing
# it adds no visible loss to what the door station already compressed.
JPEG_QUALITY: Final = 90


def shaped_like_stream(picture: bytes, width: int, height: int) -> bytes:
    """Return a picture in the shape of its stream, width by height.

    A door station that refuses the size of its stream takes its picture at one of its
    own, not always in that shape: a DS-KD8003's is 11:9 of a 16:9 view, which squeezes
    the street.
    The picture keeps its height and takes the width of the live video's shape, so both
    show the door alike. A picture that cannot be read is left as it is.
    """
    shape = width / height
    try:
        with Image.open(io.BytesIO(picture)) as image:
            if abs(image.width / image.height / shape - 1) <= SHAPE_TOLERANCE:
                return picture
            reshaped = image.convert("RGB").resize(
                (round(image.height * shape), image.height), Image.Resampling.LANCZOS
            )
    except OSError:  # not a picture, or a truncated one
        return picture
    output = io.BytesIO()
    reshaped.save(output, format="JPEG", quality=JPEG_QUALITY)
    return output.getvalue()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a camera for each stream of the door station."""
    station = entry.runtime_data
    # A door station has a camera, even when its capabilities show none (__init__.py)
    assert station.streaming is not None
    # A door station that does not list its streams still has its main stream
    streams = station.streams or (Stream(MAIN),)
    async_add_entities(
        StreamCamera(station, station.streaming, stream) for stream in streams
    )


class StreamCamera(IndoorStationEntity, Camera):
    """A stream of the door: what the visitor shows and says.

    Each is named after its stream (Main stream, Sub stream); the others than the main
    one, lighter to play, start disabled: a door station serves few video sessions at
    once.
    """

    _attr_supported_features = CameraEntityFeature.STREAM

    def __init__(
        self, station: IndoorStation, streaming: Streaming, door_stream: Stream
    ) -> None:
        """Create the camera of a stream."""
        main = door_stream.id == MAIN
        IndoorStationEntity.__init__(
            self, station, "camera" if main else f"camera_{door_stream.id.isapi}"
        )
        Camera.__init__(self)
        self.streaming = streaming
        self.door_stream = door_stream
        # Named after its stream, as the door station names them (Main stream)
        self._attr_translation_key = TRANSLATION_KEYS.get(door_stream.kind, "stream")
        if not main:
            self._attr_translation_placeholders = {"stream": door_stream.id.isapi}
            self._attr_entity_registry_enabled_default = False

    async def stream_source(self) -> str | None:
        """Return the RTSP address of the stream (played with WebRTC).

        Its port is asked of the door station the first time: None while it does not
        answer, or while its account is refused (each attempt would be a failed login).
        """
        try:
            return await self.streaming.rtsp_url(self.door_stream.id)
        except HikvisionError:
            return None

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Take a snapshot of the stream, at the size of the stream.

        The size Home Assistant asks for is not passed on: a door station gives a few
        sizes only, that of its streams among them.
        """
        video = self.door_stream.video
        try:
            if video is None or not video.width or not video.height:
                return await self.streaming.snapshot(self.door_stream.id)
            picture = await self._sized_snapshot(video.width, video.height)
        except HikvisionError:
            return None
        return await self.hass.async_add_executor_job(
            shaped_like_stream, picture, video.width, video.height
        )

    async def _sized_snapshot(self, width: int, height: int) -> bytes:
        """Take a snapshot at a size, or at the door station's own when it refuses that.

        It may refuse it for a moment only (a DS-KD8003 did while audio was sent to its
        speaker), so the size is asked for each time.
        """
        try:
            return await self.streaming.snapshot(
                self.door_stream.id, width=width, height=height
            )
        except (Unsupported, DeviceRejected):
            return await self.streaming.snapshot(self.door_stream.id)
