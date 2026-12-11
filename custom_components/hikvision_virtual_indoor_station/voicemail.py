"""Voicemail: Home Assistant answers a ring nobody answered and records a message.

An option of each door station, off by default. When a call still rings after the delay
of the options, Home Assistant answers it, speaks the greeting of the options through a
TTS entity, plays a tone and records the door's sound for at most MESSAGE_SECONDS, then
hangs up. The message is a WAV in Home Assistant's media (the local media source), kept
as long as the visits (8 weeks), and the doorbell tells it (``voicemail``).

Someone who answers the call from a card meanwhile takes it over: the greeting or the
recording stops, and nothing is kept. A call answered, refused or over before the delay
is left alone.

The greeting goes into the call as a card's microphone does (20 ms G.711 frames, sent by
the call in 40 ms packets), paced as it is spoken: the sender keeps only a short queue.
The message is the door's sound of the call, as the cards hear it (``on_audio``).
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import partial
from itertools import count
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

from aiohikvision import Call, CallState
from aiohikvision.media import g711
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.util import dt as dt_util

from .audio import mono_pcm, wav
from .const import (
    CONF_VOICEMAIL,
    CONF_VOICEMAIL_DELAY,
    CONF_VOICEMAIL_GREETING,
    CONF_VOICEMAIL_TTS,
    DOMAIN,
)
from .visits import Outcome

if TYPE_CHECKING:
    from .station import IndoorStation

_LOGGER = logging.getLogger(__name__)

# The delay before Home Assistant answers, by default: the maintainer's figure, time to
# reach a card or a phone. A door station that rings its VoIP line for less (its
# voip_ring_time: 30 to 120 s on a DS-KD8003) is answered before it gives up.
DEFAULT_DELAY: Final = 30
# The shortest delay the options take: time for the phones' notifications to arrive.
MIN_DELAY: Final = 5
# The longest delay the options take: the longest ring of a DS-KD8003's VoIP line
# (voip_ring_time, 120 s) less RING_MARGIN.
MAX_DELAY: Final = 118
# How long before the door gives up ringing Home Assistant answers at the latest: the
# answer (200 OK) and the door's ACK cross the local network in milliseconds, and a
# door station busy streaming may take longer to take them in.
RING_MARGIN: Final = 2
# The longest message recorded: the maintainer's figure, enough for a visitor to say who
# they are and why they came. A door station that ends its calls sooner (its talk_time)
# ends the message with them.
MESSAGE_SECONDS: Final = 30
# The rate of the door's sound: G.711, 8000 samples of one byte a second.
RATE: Final = g711.RATE
# The frames of a packet: the call sends 40 ms packets (two 20 ms frames), the size a
# Hikvision door station plays best (AGENTS.md).
FRAMES_PER_PACKET: Final = 2
PACKET_SECONDS: Final = FRAMES_PER_PACKET * g711.FRAME_SAMPLES / RATE
# The tone that says the recording starts, as answering machines play it: 1 kHz, half
# a second, after a short pause that sets it apart from the greeting.
TONE_HZ: Final = 1000
TONE_SECONDS: Final = 0.5
PAUSE_SECONDS: Final = 0.3
# Where the messages are kept, below the folder of a media source.
MEDIA_FOLDER: Final = f"{DOMAIN}/voicemail"
# The media source of Home Assistant's own media folder (media_dirs).
LOCAL_SOURCE: Final = "local"
# How long a message is kept: 8 weeks. A recording of a visitor is kept no longer than
# needed, and not as long as the visits the charts count.
KEPT_DAYS: Final = 8 * 7
# How often the messages older than KEPT_DAYS are deleted (and once at setup).
CLEANUP_INTERVAL: Final = timedelta(days=1)


@dataclass(frozen=True, slots=True)
class VoicemailOptions:
    """What a door station's options say of its voicemail."""

    enabled: bool = False
    delay: int = DEFAULT_DELAY
    tts: str | None = None
    greeting: str = ""

    @classmethod
    def of(cls, options: Mapping[str, Any]) -> VoicemailOptions:
        """Read the voicemail of a door station's options (the defaults when unset)."""
        return cls(
            enabled=bool(options.get(CONF_VOICEMAIL, False)),
            delay=int(options.get(CONF_VOICEMAIL_DELAY, DEFAULT_DELAY)),
            tts=options.get(CONF_VOICEMAIL_TTS) or None,
            greeting=str(options.get(CONF_VOICEMAIL_GREETING) or "").strip(),
        )


def answer_delay(delay: int, ring_time: int | None) -> int:
    """Return when to answer: the delay, unless the door gives up ringing before it."""
    if ring_time is None:
        return delay
    return max(0, min(delay, ring_time - RING_MARGIN))


def greeting_frames(pcm: bytes | None, payload_type: int) -> list[bytes]:
    """Return the greeting, a pause and the tone, as the call's 20 ms G.711 frames."""
    pause = bytes(round(PAUSE_SECONDS * RATE) * g711.SAMPLE_BYTES)
    sound = (pcm or b"") + pause + g711.tone(TONE_HZ, TONE_SECONDS)
    return g711.frames(g711.encode(sound, payload_type), payload_type)


def media_folder(hass: HomeAssistant) -> tuple[str, Path] | None:
    """Return the media source the messages go to, and their folder; None without one.

    Home Assistant's own media folder (``local``), or else the first one configured.
    """
    folders = hass.config.media_dirs
    if not folders:
        return None
    source = LOCAL_SOURCE if LOCAL_SOURCE in folders else next(iter(folders))
    return source, Path(folders[source]) / MEDIA_FOLDER


def message_stem(moment: datetime) -> str:
    """Return the name of a message without its extension: when, in local time."""
    return dt_util.as_local(moment).strftime("%Y-%m-%d_%H-%M-%S")


def write_message(folder: Path, stem: str, data: bytes) -> str:
    """Write a message as a new file of the folder; return its name. In the executor.

    Two door stations ringing within the same second get a file each.
    """
    folder.mkdir(parents=True, exist_ok=True)
    for attempt in count(1):
        name = f"{stem}.wav" if attempt == 1 else f"{stem}-{attempt}.wav"
        try:
            with (folder / name).open("xb") as file:
                file.write(data)
        except FileExistsError:
            continue
        return name
    raise AssertionError  # pragma: no cover (count() never ends)


def delete_older(folder: Path, oldest: float) -> int:
    """Delete the messages written before a moment (a timestamp); in the executor."""
    if not folder.is_dir():
        return 0
    deleted = 0
    for path in folder.glob("*.wav"):
        if path.stat().st_mtime < oldest:
            path.unlink(missing_ok=True)
            deleted += 1
    return deleted


@dataclass(eq=False)
class _Session:
    """A call voicemail answered: its greeting, then its message."""

    call: Call
    answered_at: datetime
    """When voicemail answered (UTC): the message is named after it."""
    held: bool = True
    """Voicemail holds the call: nobody took it over."""
    payload_type: int = g711.PCMU
    message: bytearray = field(default_factory=bytearray)
    ended: bool = False
    stops: list[CALLBACK_TYPE] = field(default_factory=list)

    def stop(self) -> None:
        """Stop hearing the door and the limit of the message."""
        for stop in self.stops:
            stop()
        self.stops.clear()


class Voicemail:
    """The voicemail of one door station."""

    def __init__(self, hass: HomeAssistant, station: IndoorStation) -> None:
        """Answer the rings of a station nobody answers, as its options say."""
        self.hass = hass
        self.station = station
        # The ringing call waiting for the delay, and what answers it then
        self._waiting: Call | None = None
        self._cancel_answer: CALLBACK_TYPE | None = None
        self._session: _Session | None = None
        # The greeting, asked of the TTS entity when the door rings, kept while the
        # options do not change it: (entity, text) and its PCM
        self._greeting: asyncio.Task[bytes | None] | None = None
        self._greeting_of: tuple[str, str] | None = None
        self._listeners: list[Callable[[Call, str | None], None]] = []

    @property
    def options(self) -> VoicemailOptions:
        """The voicemail the door station's options say, read at each ring."""
        return VoicemailOptions.of(self.station.entry.options)

    # ------------------------------------------------------------ what it holds

    def holds(self, call: Call) -> bool:
        """Whether voicemail answered a call (or answers it now) and nobody took it."""
        session = self._session
        return session is not None and session.call is call and session.held

    def outcome(self, call: Call) -> Outcome | None:
        """How a call voicemail held ended: a message, or none; None for other calls."""
        session = self._session
        if session is None or session.call is not call:
            return None
        if not session.ended or not session.held:
            return None
        return Outcome.VOICEMAIL if session.message else Outcome.MISSED

    @callback
    def async_add_listener(
        self, listener: Callable[[Call, str | None], None]
    ) -> Callable[[], None]:
        """Be told of each message kept (its media source id; None when it was lost)."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    # ------------------------------------------------------------ the calls

    @callback
    def call_changed(self, call: Call) -> None:
        """Wait for the delay of a call that rings; stop when it moves on."""
        if call.state is CallState.RINGING:
            if call is not self._waiting and self._session_of(call) is None:
                self._wait(call)
            return
        if call is self._waiting:
            # Answered by someone, refused, or over: nothing to do
            self._stop_waiting()
        session = self._session_of(call)
        if session is not None and call.state is CallState.ENDED:
            self._end(session)

    def _session_of(self, call: Call) -> _Session | None:
        session = self._session
        return session if session is not None and session.call is call else None

    def _wait(self, call: Call) -> None:
        """Answer a ringing call after the delay, if the options want it."""
        self._stop_waiting()
        options = self.options
        if not options.enabled:
            return
        ring_time = self.station.ring_time
        delay = answer_delay(options.delay, ring_time)
        if delay < options.delay:
            _LOGGER.warning(
                "%s rings for %s s: voicemail answers after %s s, not %s s",
                self.station.entry.title,
                ring_time,
                delay,
                options.delay,
            )
        self._waiting = call
        self._cancel_answer = async_call_later(
            self.hass, delay, partial(self._answer, call)
        )
        self._prepare_greeting(options)

    def _stop_waiting(self) -> None:
        if self._cancel_answer is not None:
            self._cancel_answer()
            self._cancel_answer = None
        self._waiting = None

    @callback
    def _answer(self, call: Call, _now: datetime) -> None:
        """Answer the call once the delay is over, if it still rings."""
        self._cancel_answer = None
        self._waiting = None
        if call.state is not CallState.RINGING or self.station.call is not call:
            return  # pragma: no cover (a change of the call stops the wait first)
        session = _Session(call, dt_util.utcnow())
        self._session = session
        self.station.entry.async_create_background_task(
            self.hass, self._async_run(session), f"{DOMAIN} voicemail"
        )

    async def _async_run(self, session: _Session) -> None:
        """Answer, greet, then record the message."""
        call = session.call
        try:
            await self.station.async_answer(call.id, voicemail=True)
        except HomeAssistantError as err:
            # Someone answered first, or the door gave up meanwhile
            _LOGGER.debug("Voicemail could not answer: %s", err)
            self._session = None
            return
        if not self._playing(session):
            return
        assert call.microphone is not None  # an answered call has one
        session.payload_type = call.microphone.payload_type
        pcm = await self._greeting if self._greeting is not None else None
        frames = greeting_frames(pcm, session.payload_type)
        if await self._play(session, frames):
            self._record(session)

    def _playing(self, session: _Session) -> bool:
        """Whether voicemail still holds the answered call of a session."""
        return (
            self._session is session
            and session.held
            and session.call.state is CallState.ANSWERED
        )

    async def _play(self, session: _Session, frames: list[bytes]) -> bool:
        """Send frames into the call as they are spoken; False once it is taken."""
        loop = asyncio.get_running_loop()
        started = loop.time()
        for packet, index in enumerate(range(0, len(frames), FRAMES_PER_PACKET), 1):
            if not self._playing(session):
                return False
            for frame in frames[index : index + FRAMES_PER_PACKET]:
                session.call.push(frame)
            await asyncio.sleep(
                max(0.0, started + packet * PACKET_SECONDS - loop.time())
            )
        return self._playing(session)

    def _record(self, session: _Session) -> None:
        """Record the door's sound until the message is full or the call ends."""
        limit = MESSAGE_SECONDS * RATE

        @callback
        def heard(call: Call, payload: bytes) -> None:
            if call is not session.call:
                return
            session.message += payload[: limit - len(session.message)]
            if len(session.message) >= limit:
                self._full(session)

        session.stops.append(self.station.async_add_audio_listener(heard))
        session.stops.append(
            async_call_later(self.hass, MESSAGE_SECONDS, partial(self._full, session))
        )

    @callback
    def _full(self, session: _Session, _now: datetime | None = None) -> None:
        """Hang up: the message is as long as it may be."""
        session.stop()
        self.station.entry.async_create_background_task(
            self.hass, self._async_hang_up(session), f"{DOMAIN} voicemail hang up"
        )

    async def _async_hang_up(self, session: _Session) -> None:
        try:
            await self.station.async_hangup(session.call.id)
        except HomeAssistantError as err:  # the door hung up within the same moment
            _LOGGER.debug("Voicemail could not hang up: %s", err)

    @callback
    def take_over(self, call: Call) -> bool:
        """Let a person take a call voicemail holds: stop, keep nothing.

        Return False when voicemail does not hold the call.
        """
        session = self._session_of(call)
        if session is None or not session.held or session.ended:
            return False
        session.held = False
        session.stop()
        session.message.clear()
        return True

    def _end(self, session: _Session) -> None:
        """Keep the message of a call that is over, if voicemail recorded one."""
        if session.ended:
            return
        session.ended = True
        session.stop()
        if session.held and session.message:
            self.station.entry.async_create_task(
                self.hass, self._async_keep(session), f"{DOMAIN} voicemail message"
            )

    async def _async_keep(self, session: _Session) -> None:
        """Write the message into the media folder, then tell the listeners."""
        recording = await self._async_write(session)
        for listener in list(self._listeners):
            listener(session.call, recording)

    async def _async_write(self, session: _Session) -> str | None:
        """Write the message as a WAV; return its media source id, None on failure."""
        found = media_folder(self.hass)
        if found is None:
            _LOGGER.warning("No media folder to keep the visitor's message in")
            return None
        source, folder = found
        stem = message_stem(session.answered_at)
        pcm = g711.decode(bytes(session.message), session.payload_type)
        try:
            name = await self.hass.async_add_executor_job(
                write_message, folder, stem, wav(pcm, RATE)
            )
        except OSError as err:
            _LOGGER.error("Could not keep the visitor's message: %s", err)
            return None
        return f"media-source://media_source/{source}/{MEDIA_FOLDER}/{name}"

    # ------------------------------------------------------------ the greeting

    def _prepare_greeting(self, options: VoicemailOptions) -> None:
        """Have the greeting spoken while the door rings, unless it is ready."""
        if not options.greeting or options.tts is None:
            self._greeting, self._greeting_of = None, None
            return
        wanted = (options.tts, options.greeting)
        if wanted == self._greeting_of and self._greeting is not None:
            return
        self._greeting_of = wanted
        self._greeting = self.station.entry.async_create_background_task(
            self.hass, self._async_speak(*wanted), f"{DOMAIN} voicemail greeting"
        )

    async def _async_speak(self, engine: str, text: str) -> bytes | None:
        """Return the greeting spoken by a TTS entity, as 8 kHz PCM; None if it fails.

        Without it, voicemail plays the tone only.
        """
        # Imported once a TTS entity is chosen: Home Assistant's TTS, then loaded, has
        # its requirements installed
        from homeassistant.components import tts  # noqa: PLC0415

        try:
            media_id = tts.generate_media_source_id(self.hass, text, engine=engine)
            _extension, data = await tts.async_get_media_source_audio(
                self.hass, media_id
            )
            return await self.hass.async_add_executor_job(mono_pcm, data, RATE)
        except (HomeAssistantError, ValueError) as err:
            _LOGGER.warning("The voicemail's greeting could not be spoken: %s", err)
            self._greeting_of = None  # asked again at the next ring
            return None

    # ------------------------------------------------------------ the messages kept

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Delete the old messages now and every day; return what stops it."""
        self._cleanup(dt_util.utcnow())
        return async_track_time_interval(
            self.hass, self._cleanup, CLEANUP_INTERVAL, cancel_on_shutdown=True
        )

    @callback
    def _cleanup(self, now: datetime) -> None:
        found = media_folder(self.hass)
        if found is None:
            return
        oldest = (now - timedelta(days=KEPT_DAYS)).timestamp()
        self.station.entry.async_create_background_task(
            self.hass,
            self._async_cleanup(found[1], oldest),
            f"{DOMAIN} voicemail cleanup",
        )

    async def _async_cleanup(self, folder: Path, oldest: float) -> None:
        deleted = await self.hass.async_add_executor_job(delete_older, folder, oldest)
        if deleted:
            _LOGGER.debug(
                "Deleted %d voicemail messages older than %d days",
                deleted,
                KEPT_DAYS,
            )

    @callback
    def async_stop(self) -> None:
        """Stop waiting and recording: the entry unloads (its call ends with it)."""
        self._stop_waiting()
        if self._session is not None:
            self._session.stop()
