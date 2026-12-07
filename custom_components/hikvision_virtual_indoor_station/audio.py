"""Sound files made what the door station takes: mono 16-bit PCM at its rate, or a WAV.

Any file PyAV reads (MP3, WAV, OGG, a TTS engine's answer...) is decoded and resampled
with PyAV, which aiohikvision's streams already require. Pure functions, meant for an
executor: decoding is blocking.
"""

from __future__ import annotations

import io
from itertools import chain
from typing import Final
import wave

import av
from av.audio.resampler import AudioResampler

# 16-bit samples: two bytes each, as the door station's WAVs and G.711's PCM have them
SAMPLE_WIDTH: Final = 2
# The size of a WAV's header (RIFF, fmt and data chunks) as the wave module writes it
WAV_HEADER_BYTES: Final = 44


def mono_pcm(data: bytes, rate: int) -> bytes:
    """Decode a sound file to mono signed 16-bit little-endian PCM at ``rate`` Hz.

    Raise ValueError for a file without sound, or one PyAV cannot read.
    """
    try:
        with av.open(io.BytesIO(data), mode="r") as container:
            if not container.streams.audio:
                msg = "no sound in the file"
                raise ValueError(msg)
            resampler = AudioResampler(format="s16", layout="mono", rate=rate)
            pcm = bytearray()
            # None last drains the resampler
            for frame in chain(container.decode(audio=0), [None]):
                for resampled in resampler.resample(frame):
                    size = resampled.samples * SAMPLE_WIDTH
                    pcm += bytes(resampled.planes[0])[:size]
    except av.FFmpegError as err:
        raise ValueError(str(err)) from err
    if not pcm:
        msg = "no sound in the file"
        raise ValueError(msg)
    return bytes(pcm)


def wav(pcm: bytes, rate: int, *, max_bytes: int | None = None) -> bytes:
    """Return mono 16-bit PCM as a WAV, cut to fit ``max_bytes`` (header included)."""
    if max_bytes is not None:
        room = max(max_bytes - WAV_HEADER_BYTES, 0)
        pcm = pcm[: room - room % SAMPLE_WIDTH]
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(SAMPLE_WIDTH)
        writer.setframerate(rate)
        writer.writeframes(pcm)
    return out.getvalue()
