"""The ringback tone of a door station: what a visitor hears while it rings.

The door station keeps one, a WAV within the size its capabilities say (800 KiB on a
DS-KD8003, V3.7.3). Any sound file is made one: mono 16-bit PCM at the rate of its
calls, cut to fit (some 51 s at 8 kHz).
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Final

from .audio import mono_pcm, wav

if TYPE_CHECKING:
    from aiohikvision import RingbackLimits

# The rate of the door station's sound: G.711, 8 kHz (its calls and streams)
RINGBACK_RATE: Final = 8000
# The name of a tone without a usable one
DEFAULT_NAME: Final = "ringback"


def ringback_name(name: str, max_length: int) -> str:
    """Return a name the door station takes: letters, digits, - and _, no extension."""
    stem = re.sub(r"\.[A-Za-z0-9]+$", "", name.strip())
    kept = re.sub(r"[^A-Za-z0-9_-]", "", stem)[:max_length]
    return kept or DEFAULT_NAME[:max_length]


def ringback_wav(data: bytes, limits: RingbackLimits) -> bytes:
    """Return a sound file as the door station takes it: a WAV within its size.

    Raises ValueError for a file without sound, or one PyAV cannot read. Runs in the
    executor.
    """
    return wav(mono_pcm(data, RINGBACK_RATE), RINGBACK_RATE, max_bytes=limits.max_bytes)
