"""The ringback tone of a door station, and the sound files made what it takes."""

from __future__ import annotations

import io
import math
from pathlib import Path
import struct
from unittest.mock import MagicMock
import wave

from aiohikvision import RingbackLimits
from aiohikvision.isapi.wire.faults import Unreachable
import av
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from PIL import Image
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hikvision_virtual_indoor_station.audio import mono_pcm, wav
from custom_components.hikvision_virtual_indoor_station.const import DOMAIN
from custom_components.hikvision_virtual_indoor_station.ringback import (
    RINGBACK_RATE,
    ringback_name,
)

# A DS-KD8003 (V3.7.3): one tone of up to 819200 bytes, named in up to 32 characters
LIMITS = RingbackLimits(max_bytes=819200, max_name_length=32)


def _tone(seconds: float, rate: int = 16000, channels: int = 2) -> bytes:
    """Return a WAV of a 440 Hz tone, stereo at 16 kHz: not what the door takes."""
    frames = int(seconds * rate)
    samples = (
        int(8000 * math.sin(2 * math.pi * 440 * n / rate)) for n in range(frames)
    )
    pcm = b"".join(struct.pack("<h", sample) * channels for sample in samples)
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(channels)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(pcm)
    return out.getvalue()


@pytest.fixture
def allowed(hass: HomeAssistant, tmp_path: Path) -> Path:
    """Return a folder Home Assistant may read."""
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    return tmp_path


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock) -> None:
    door.read_ringback_limits.return_value = LIMITS
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _set(
    hass: HomeAssistant, entry: MockConfigEntry, file: Path, **fields: object
) -> None:
    await hass.services.async_call(
        DOMAIN,
        "set_ringback_tone",
        {"config_entry_id": entry.entry_id, "file": str(file), **fields},
        blocking=True,
    )


def test_a_sound_made_mono_at_a_rate() -> None:
    """Any sound PyAV reads, mono 16-bit at the rate asked; a WAV cut to its size."""
    pcm = mono_pcm(_tone(1), RINGBACK_RATE)
    assert len(pcm) == pytest.approx(2 * RINGBACK_RATE, abs=64)
    made = wav(pcm, RINGBACK_RATE, max_bytes=1000)
    assert len(made) == 1000
    with wave.open(io.BytesIO(made)) as reader:
        assert (reader.getnchannels(), reader.getsampwidth()) == (1, 2)
        assert reader.getframerate() == RINGBACK_RATE
    # Uncut
    assert len(wav(pcm, RINGBACK_RATE)) == len(pcm) + 44
    with pytest.raises(ValueError, match="Invalid data"):
        mono_pcm(b"not a sound", RINGBACK_RATE)
    with pytest.raises(ValueError, match="no sound"):
        mono_pcm(_tone(0), RINGBACK_RATE)


def _mp3(seconds: float, rate: int = 22050) -> bytes:
    """Return an MP3 of a 440 Hz tone, its ID3 tag first, as an encoder writes it."""
    out = io.BytesIO()
    with av.open(out, "w", format="mp3") as container:
        stream = container.add_stream("libmp3lame", rate=rate, layout="mono")
        frames = int(seconds * rate)
        samples = (
            int(8000 * math.sin(2 * math.pi * 440 * n / rate)) for n in range(frames)
        )
        pcm = b"".join(struct.pack("<h", sample) for sample in samples)
        frame = av.AudioFrame(format="s16", layout="mono", samples=frames)
        frame.planes[0].update(pcm)
        frame.rate = rate
        for packet in [*stream.encode(frame), *stream.encode(None)]:
            container.mux(packet)
    return out.getvalue()


def test_an_mp3_in_parts() -> None:
    """An MP3 made of parts, each with its ID3 tag (ElevenLabs), is all its sound."""
    part = _mp3(1)
    assert part.startswith(b"ID3")

    pcm = mono_pcm(part + part, RINGBACK_RATE)

    # The packet the tag in the middle breaks is skipped: about two seconds remain
    assert len(pcm) == pytest.approx(2 * 2 * RINGBACK_RATE, rel=0.1)


def test_a_sound_without_sound() -> None:
    """A file PyAV reads that holds no sound (a picture) is no sound."""
    out = io.BytesIO()
    Image.new("RGB", (4, 4)).save(out, "PNG")
    with pytest.raises(ValueError, match="no sound"):
        mono_pcm(out.getvalue(), RINGBACK_RATE)


def test_the_name_of_a_tone() -> None:
    """Letters, digits, - and _, within the door station's length; a default."""
    assert ringback_name("Front door chime.mp3", 32) == "Frontdoorchime"
    assert ringback_name("ding-dong_2", 32) == "ding-dong_2"
    assert ringback_name("x" * 40, 32) == "x" * 32
    assert ringback_name("ÀÉ.wav", 32) == "ringback"
    assert ringback_name("ÀÉ.wav", 4) == "ring"


async def test_set_a_ringback_tone(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock, allowed: Path
) -> None:
    """A sound file is made a WAV within the door station's size, named after it."""
    await _set_up(hass, entry, door)
    file = allowed / "chime.wav"
    file.write_bytes(_tone(60))
    await _set(hass, entry, file)
    name, sound = door.set_ringback.await_args.args
    assert name == "chime"
    assert len(sound) == LIMITS.max_bytes  # a minute is more than it takes
    with wave.open(io.BytesIO(sound)) as reader:
        assert (reader.getnchannels(), reader.getframerate()) == (1, RINGBACK_RATE)

    await _set(hass, entry, file, name="Visitors")
    assert door.set_ringback.await_args.args[0] == "Visitors"

    await hass.services.async_call(
        DOMAIN,
        "remove_ringback_tone",
        {"config_entry_id": entry.entry_id},
        blocking=True,
    )
    door.remove_ringback.assert_awaited_once()


async def test_a_ringback_tone_refused(
    hass: HomeAssistant, entry: MockConfigEntry, door: MagicMock, allowed: Path
) -> None:
    """A file it may not read, or no sound; a door station without one, or failing."""
    await _set_up(hass, entry, door)
    file = allowed / "chime.wav"
    file.write_bytes(_tone(1))

    with pytest.raises(ServiceValidationError) as raised:
        await _set(hass, entry, Path("/etc/passwd"))
    assert raised.value.translation_key == "path_not_allowed"
    with pytest.raises(ServiceValidationError) as raised:
        await _set(hass, entry, allowed / "missing.wav")
    assert raised.value.translation_key == "sound_unreadable"
    door.set_ringback.assert_not_called()

    door.set_ringback.side_effect = Unreachable("gone")
    with pytest.raises(HomeAssistantError) as raised:
        await _set(hass, entry, file)
    assert raised.value.translation_key == "ringback_failed"
    door.remove_ringback.side_effect = Unreachable("gone")
    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(
            DOMAIN,
            "remove_ringback_tone",
            {"config_entry_id": entry.entry_id},
            blocking=True,
        )
    assert raised.value.translation_key == "ringback_failed"

    door.read_ringback_limits.side_effect = Unreachable("gone")
    with pytest.raises(HomeAssistantError) as raised:
        await _set(hass, entry, file)
    assert raised.value.translation_key == "ringback_failed"
    door.read_ringback_limits.side_effect = None
    door.read_ringback_limits.return_value = None
    with pytest.raises(ServiceValidationError) as raised:
        await _set(hass, entry, file)
    assert raised.value.translation_key == "no_ringback"
