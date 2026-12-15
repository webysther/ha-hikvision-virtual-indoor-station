// @ts-check
/**
 * The Hikvision Virtual Indoor Station card: a standard card of the theme, laid out like
 * an indoor station. On top the door's camera with the state of the call; under it the
 * keys (answer and refuse while it rings, hang up while it is answered, monitor while
 * idle, talk, mute the ringer); then a key for each door and the shortcuts.
 *
 * The card follows its door station through the websocket command
 * `hikvision_virtual_indoor_station/subscribe` (the latest call and its id), and every
 * command names that call, so a late tap never touches the next visitor.
 *
 * The camera plays live only while the door rings, a call is answered or someone
 * monitors: a door station serves few streams at once, and every open dashboard would
 * hold one. Otherwise the card shows the camera's picture, which a tap opens in Home
 * Assistant's dialog of the camera, unless it is set to monitor whenever the line is
 * idle (`always_live`, for a screen on the wall). The door's sound plays once
 * the call is answered or the monitoring starts, both taps, which browsers require
 * before a page plays sound; it is muted while you talk, as the door station hears
 * and speaks by turns.
 *
 * Plain JavaScript without build or dependencies, served by the integration
 * (dashboard.py). The functions are exported for the tests (tests/frontend).
 */
import {
  CARD,
  PLATFORM,
  TEXTS,
  findStations,
  stationOf,
  textsIn,
  translated,
  withTexts,
} from "./hikvision-indoor-station-dashboard.js";
import { DoorSpeaker, bytesOf, playAsMedia } from "./door-sound.js";
import { clientOf, log, sendTo, took, versionOf, warn } from "./log.js";
import { Microphone } from "./talk.js";

export { CARD };

/**
 * @typedef {import("./hikvision-indoor-station-dashboard.js").Hass} Hass
 * @typedef {import("./hikvision-indoor-station-dashboard.js").Station} Station
 * @typedef {import("./talk.js").TalkEnd} TalkEnd
 * @typedef {typeof TEXTS.en} Texts
 * @typedef {{
 *   id: string,
 *   token?: string,
 *   state: "ringing" | "answered" | "ended",
 *   caller: string | null,
 *   callee: string | null,
 *   end_reason: string | null,
 *   started_at?: string | null,
 *   answered_at?: string | null,
 *   ended_at?: string | null,
 *   video?: boolean,
 *   voicemail?: boolean,
 * }} Call A call of the door station, as `subscribe` gives it (`video`: the door's
 *   video comes with the call, asked for on answering; `voicemail`: voicemail answered
 *   it, and answering takes it over).
 * @typedef {{ sip?: boolean, registered: boolean, doors: number[], locks?: number[], speaker: boolean,
 *   door_names?: Record<string, string>, door_station_names?: Record<string, string>,
 *   card?: Partial<CardConfig>, call: Call | null }} Snapshot
 *   The state of a door station, as `subscribe` gives it (IndoorStation.snapshot;
 *   `sip`: false when its options keep its calls off, and nothing of a call is shown;
 *   `door_names`: the names a person gave the doors' buttons, by door number;
 *   `door_station_names`: the names the door station gives its doors, "Gate";
 *   `card`: the defaults of its cards, its options, which a card's configuration overrides).
 * @typedef {"idle" | "ringing" | "answered"} CallState The states of the call sensor.
 * @typedef {"answer" | "reject" | "hang_up" | "monitor" | "talk" | "ring"} KeyName
 * @typedef {{ key: KeyName, icon: string, tone: "accept" | "decline" | "plain", enabled: boolean,
 *   active: boolean }} Key A key under the screen.
 * @typedef {"hold" | "toggle"} TalkMode The Talk key: talk while the button is held, or
 *   from one press to the next.
 * @typedef {{ entity: string, name?: string, icon?: string }} Shortcut A button of the card
 *   for another entity: a light, a scene, another door.
 * @typedef {"webcodecs" | "player" | "sip"} VideoChoice How the card shows the door
 *   while it rings and during a call (see VIDEO_CHOICES).
 * @typedef {"stream" | "call" | "monitor"} LiveSource What the live video decodes: the
 *   door's stream (RTSP), the video of the answered call (SIP), or the door's stream with
 *   its sound (monitoring).
 * @typedef {{ type: string, device_id?: string, talk_mode?: TalkMode,
 *   mute_while_talking?: boolean, video?: VideoChoice, always_live?: boolean,
 *   shortcuts?: Array<string | Shortcut>, show_name?: boolean, show_state?: boolean,
 *   show_answer?: boolean, show_hang_up?: boolean, show_monitor?: boolean,
 *   show_talk?: boolean, show_ringer?: boolean, columns?: number | "auto",
 *   rows?: number | "auto" }} CardConfig
 * @typedef {{ media: HTMLElement, overlay: HTMLElement, name: HTMLElement, state: HTMLElement,
 *   warning: HTMLElement, keys: HTMLElement, extra: HTMLElement,
 *   buttons: Map<KeyName, HTMLButtonElement> }} Parts
 *   The parts of the card: the screen with the band on top of it (the name of the door
 *   station and the state of the call), the keys under it, the doors and shortcuts.
 */

/** The action of the websocket command `call` for each button of the call. */
export const CALL_ACTIONS = { answer: "answer", reject: "reject", hang_up: "hangup" };

/** Where the browser remembers that its ringer is muted (one choice per browser). */
export const RING_MUTED_KEY = `${PLATFORM}.ring_muted`;
/**
 * Where a page keeps the call it answered, by door station (`<key>.<entry id>`): for this
 * tab only (sessionStorage), so that it is still heard after the page reloads or the
 * panel opened from a notification moves to a dashboard.
 */
export const ANSWERED_KEY = `${PLATFORM}.answered`;

/** The custom element of the indoor station panel (dashboard.py registers it). */
export const PANEL = "hikvision-indoor-station-panel";

/**
 * The ring of the browser: two tones, then a pause, again and again. Its own sound,
 * made by the browser: no recording is played.
 */
export const RING = { tones: [880, 660], tone: 0.4, period: 2.5, volume: 0.25 };

/**
 * How the card shows the door while it rings and during a call (`video`), a strategy:
 * - `webcodecs` (the default): the browser decodes the door's stream (RTSP), which Home
 *   Assistant reads once for every card: no WebRTC or HLS to set up, so it starts fast;
 * - `player`: Home Assistant's camera player (WebRTC, or HLS);
 * - `sip`: the video of the call itself once answered (the card asks for it on
 *   answering), decoded as `webcodecs` decodes the stream, which it shows while ringing.
 * Each falls back to the next (the call's video to the stream, the stream to the
 * player). Monitoring decodes the stream with its sound, which the card plays as it plays
 * the sound of a call (Web Audio, allowed by the tap on Monitor): Home Assistant's player
 * drops G.711 over HLS (an iPad), and phones keep it silent when its sound is turned on
 * after the tap. `video` is about ringing and calls: monitoring decodes the stream whatever
 * it says, and uses the player only without WebCodecs or when that fails.
 */
export const VIDEO_CHOICES = /** @type {const} */ (["webcodecs", "player", "sip"]);

/**
 * Return what the live video decodes, or null for Home Assistant's player.
 *
 * @param {VideoChoice} video The card's `video`.
 * @param {{ live: boolean, source: "call" | "camera" | null }} screen What the screen shows.
 * @param {{ webCodecs: boolean, callVideo: boolean, failed: ReadonlySet<LiveSource> }} state
 *   Whether the browser decodes video, the answered call brings its video, and the
 *   sources that failed in this call.
 * @returns {LiveSource | null}
 */
export function liveSourceOf(video, screen, { webCodecs, callVideo, failed }) {
  if (!screen.live || !webCodecs) return null;
  // Monitoring brings the stream's sound too (the call's comes over SIP), whatever `video`
  // says: the player is silent over HLS
  if (screen.source === "camera") return failed.has("monitor") ? null : "monitor";
  if (video === "player") return null;
  if (video === "sip" && screen.source === "call" && callVideo && !failed.has("call")) {
    return "call";
  }
  return failed.has("stream") ? null : "stream";
}

/**
 * Return how the screen shows the door, and why, for the console: null while it shows
 * the camera's picture.
 *
 * @param {VideoChoice} video The card's `video`.
 * @param {{ live: boolean, source: "call" | "camera" | null }} screen What the screen shows.
 * @param {LiveSource | null} source What the live video decodes (`liveSourceOf`).
 * @param {{ webCodecs: boolean, callVideo: boolean, failed: ReadonlySet<LiveSource> }} state
 */
export function videoChoiceOf(video, screen, source, { webCodecs, callVideo, failed }) {
  if (!screen.live) return null;
  if (source === "call") return "WebCodecs, the video of the call";
  if (source === "monitor") return "WebCodecs, the door's stream with its sound";
  if (source === "stream") {
    const why =
      video === "sip" && screen.source === "call"
        ? failed.has("call")
          ? " (the video of the call failed)"
          : callVideo
            ? ""
            : " (the call brought no video)"
        : "";
    return `WebCodecs, the door's stream${why}`;
  }
  /** @type {string} */
  let why;
  if (video === "player" && screen.source !== "camera") why = "video: player";
  else if (!webCodecs) why = "this browser has no WebCodecs";
  else if (failed.has(screen.source === "camera" ? "monitor" : "stream")) {
    why = "WebCodecs failed in this call";
  } else why = "no live source";
  return `Home Assistant's player (${why})`;
}

/**
 * Why monitoring through Home Assistant's player over HLS is silent: its HLS keeps AAC
 * and MP3 sound only (the stream integration), and the door sends G.711.
 */
export const HLS_SILENT =
  "the camera player plays HLS, which keeps none of the door's sound (G.711)";

/**
 * Return what Home Assistant's camera stream plays: the player it shows (it keeps the one
 * that works and hides the others), or null while it has none.
 *
 * @param {Element | null} stream
 */
export function playerKind(stream) {
  for (const child of Array.from(stream?.shadowRoot?.children ?? [])) {
    if (child.classList.contains("hidden")) continue;
    if (child.localName === "ha-web-rtc-player") return "WebRTC";
    if (child.localName === "ha-hls-player") return "HLS";
    if (child.localName === "ha-mjpeg-player") return "MJPEG";
  }
  return null;
}

/** The options that show or hide a part of the card; each one is shown unless false. */
export const SHOW_OPTIONS = /** @type {const} */ ([
  "show_name",
  "show_state",
  "show_answer",
  "show_hang_up",
  "show_monitor",
  "show_talk",
  "show_ringer",
]);
/** The options of how the card behaves, each on or off: its editor checks them in a list. */
export const BEHAVIOUR_OPTIONS = /** @type {const} */ (["mute_while_talking", "always_live"]);
/**
 * What each option that is on or off is when a card and its door station leave it out:
 * the door muted while you talk, not always live, every part shown.
 */
const CHECKED_DEFAULTS = /** @type {Record<CheckedOption, boolean>} */ ({
  mute_while_talking: true,
  always_live: false,
  ...Object.fromEntries(SHOW_OPTIONS.map((option) => [option, true])),
});
/**
 * The lists of checkboxes of the editor, by their field: how the card behaves and what
 * it shows, each written in the configuration as its own option (true or false).
 */
const CHECKED_FIELDS = /** @type {const} */ ({ behaviour: BEHAVIOUR_OPTIONS, show: SHOW_OPTIONS });
/** @typedef {typeof BEHAVIOUR_OPTIONS[number] | typeof SHOW_OPTIONS[number]} CheckedOption */
/** The keys each option hides. */
export const HIDDEN_KEYS = /** @type {const} */ ({
  show_answer: "answer",
  // Hang up refuses a call that rings: hidden, neither is shown
  show_hang_up: "hang_up",
  show_monitor: "monitor",
  show_talk: "talk",
  show_ringer: "ring",
});
/**
 * The keys of a call, which a door station that does not call here (SIP off) leaves out.
 *
 * @type {readonly KeyName[]}
 */
export const CALL_ONLY_KEYS = ["answer", "hang_up", "ring"];
/**
 * The options of a card a door station's options give all its cards, unless a card sets
 * them: its layout (`columns` or `rows`) is one more, taken whole.
 */
export const CARD_OPTIONS = /** @type {const} */ ([
  "talk_mode",
  "mute_while_talking",
  "video",
  "always_live",
  "shortcuts",
  ...SHOW_OPTIONS,
]);
/** The most keys a row can take (`columns`): beyond, a key is narrower than its icon. */
export const MAX_COLUMNS = 12;
/**
 * The fewest keys a row takes in the editor's list: one key a row stacks the keys down the
 * whole card (a configuration written in YAML may still ask for it).
 */
export const MIN_LISTED_COLUMNS = 2;
/**
 * The most rows of keys (`rows`): a door station has five keys, a door or two and a few
 * shortcuts, two keys a row at least on a phone.
 */
export const MAX_ROWS = 4;
/** The choice of the editor's lists that leaves the keys in one row while they fit. */
export const AUTO = "auto";

/**
 * How long after the door should be heard the card looks whether the browser plays its
 * sound (ms): long enough for Home Assistant's player to start or give up.
 */
export const SOUND_CHECK_MS = 2000;
/**
 * How long the sound of a card taken out of the page is kept (ms): a dashboard puts a
 * card back when it rearranges (a tablet turned, the window resized), and the sound a
 * tap allowed on an iPhone would need another tap if it were closed.
 */
export const SPEAKER_KEEP_MS = 30000;
/** HTMLMediaElement.HAVE_CURRENT_DATA: the video shows a frame, it is no longer loading. */
const HAVE_CURRENT_DATA = 2;

/** Return whether this browser can draw a WebCodecs stream in a worker. */
export function webCodecsAvailable() {
  return Boolean(
    globalThis.VideoDecoder &&
      globalThis.EncodedVideoChunk &&
      globalThis.Worker &&
      globalThis.HTMLCanvasElement?.prototype.transferControlToOffscreen,
  );
}

/** The live video's socket, by its entry: `live.py` of the integration serves it. */
export const LIVE_PATH = `/api/${PLATFORM}/live`;
/** How long a signed path to the live video stays valid (s): only to open it. */
export const LIVE_SIGN_SECONDS = 30;
/** Bytes before each picture: its flags (1 byte) and its time in µs (8, big-endian). */
export const PICTURE_HEADER = 9;
/** The flag of a key picture, where a decoder can start. */
export const KEY_PICTURE = 0x01;
/** The flag of a piece of the door's sound (G.711), not a picture. */
export const SOUND = 0x02;
/**
 * How long the live video may take to draw its first picture (ms) before the card
 * falls back to Home Assistant's player: the door's key pictures come 2 s apart, and
 * a decoder that accepts the pictures but draws none must not leave the screen black.
 */
export const FIRST_PICTURE_MS = 5000;
/** How often the card looks whether Home Assistant's player shows a picture (ms). */
export const PLAYER_LOOK_MS = 250;
/**
 * How long the card waits for Home Assistant's player to show a picture before it says
 * so in the console (ms): WebRTC through relays has taken 10 to 25 s to start.
 */
export const PLAYER_WAIT_MS = 30000;

/**
 * Return the websocket address of a signed path, on Home Assistant's address.
 *
 * @param {string} hassUrl Home Assistant's address (`hass.hassUrl()`)
 * @param {string} signed The path `auth/sign_path` gave
 */
export function liveSocketUrl(hassUrl, signed) {
  const url = new URL(signed, hassUrl);
  url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
  return url.toString();
}

/**
 * Return the path of the live video of a door station: its stream, its call's video, or
 * its stream with its sound.
 *
 * @param {string} entryId
 * @param {LiveSource} source
 */
export function livePath(entryId, source = "stream") {
  const path = `${LIVE_PATH}/${entryId}`;
  if (source === "call") return `${path}?source=call`;
  return source === "monitor" ? `${path}?sound=1` : path;
}

/**
 * Return a picture of the live video, or a piece of its sound, from its binary message.
 *
 * @param {ArrayBuffer} message
 * @returns {{ sound: boolean, keyframe: boolean, timestamp: number, data: ArrayBuffer }}
 */
export function pictureOf(message) {
  const header = new DataView(message, 0, PICTURE_HEADER);
  return {
    sound: (header.getUint8(0) & SOUND) !== 0,
    keyframe: (header.getUint8(0) & KEY_PICTURE) !== 0,
    timestamp: Number(header.getBigUint64(1)),
    data: message.slice(PICTURE_HEADER),
  };
}

/**
 * The live video of a door station, decoded with WebCodecs in a worker and drawn on
 * its canvas. It comes over a socket of its own (not Home Assistant's websocket), so
 * a slow network slows only the video. Any failure, or no picture drawn in
 * FIRST_PICTURE_MS, calls `failed` once, with its reason: the card then uses Home
 * Assistant's player. The console tells its codec and how long its first picture took.
 */
export class LiveVideo {
  /**
   * @param {Hass} hass
   * @param {string} entryId
   * @param {(reason: string) => void} failed
   * @param {LiveSource} source The door's stream, the video of the answered call, or the
   *   stream with its sound.
   * @param {(bytes: Uint8Array, codec: string) => void} [heard] Takes the door's sound.
   */
  constructor(hass, entryId, failed, source = "stream", heard = () => {}) {
    this.hass = hass;
    this.entryId = entryId;
    this.failed = failed;
    this.source = source;
    this.heard = heard;
    /** @type {string | null} The codec of the sound, once the stream said it. */
    this.soundCodec = null;
    this.canvas = document.createElement("canvas");
    this.canvas.className = "live";
    /** @type {Worker | null} */
    this.worker = null;
    /** @type {WebSocket | null} */
    this.socket = null;
    /** @type {ReturnType<typeof setTimeout> | null} */
    this.watchdog = null;
    this.stopped = false;
    this.failedOnce = false;
    /** When it started (performance.now()), for the time of its first picture. */
    this.started = 0;
  }

  async start() {
    this.started = performance.now();
    if (!webCodecsAvailable() || !this.hass.callWS || !this.hass.hassUrl) {
      return this.#fail("this browser has no WebCodecs");
    }
    try {
      const canvas = this.canvas.transferControlToOffscreen();
      this.worker = new Worker(new URL("./live-worker.js", import.meta.url), { type: "module" });
      this.worker.onmessage = ({ data }) => {
        if (data.type === "error") this.#fail(`the decoder: ${data.message}`);
        else if (data.type === "picture") this.#drawn(data);
      };
      this.worker.onerror = (event) =>
        this.#fail(`the worker did not run: ${event.message || "no message"}`);
      this.worker.postMessage({ type: "canvas", canvas }, [canvas]);
      this.watchdog = setTimeout(
        () => this.#fail(`no picture in ${took(FIRST_PICTURE_MS)}`),
        FIRST_PICTURE_MS,
      );
      const { path } = await this.hass.callWS({
        type: "auth/sign_path",
        path: livePath(this.entryId, this.source),
        expires: LIVE_SIGN_SECONDS,
      });
      if (this.stopped) return;
      const socket = new WebSocket(liveSocketUrl(this.hass.hassUrl(), path));
      socket.binaryType = "arraybuffer";
      socket.onmessage = ({ data }) => this.#message(data);
      // Closed without saying why (the network, Home Assistant restarting): a failure
      socket.onclose = (event) => this.#fail(`its socket closed (code ${event.code})`);
      this.socket = socket;
    } catch (error) {
      this.#fail(String(error));
    }
  }

  /** @param {string | ArrayBuffer} message */
  #message(message) {
    if (!this.worker || this.stopped) return;
    if (typeof message !== "string") {
      const picture = pictureOf(message);
      if (!picture.sound) {
        this.worker.postMessage({ type: "video", ...picture }, [picture.data]);
      } else if (this.soundCodec) {
        this.heard(new Uint8Array(picture.data), this.soundCodec);
      }
      return;
    }
    const event = JSON.parse(message);
    if (event.type === "config" && event.codec) {
      log(
        "video",
        `${this.#name}: ${event.codec}, ${took(performance.now() - this.started)} after it started`,
      );
      this.worker.postMessage({ type: "config", codec: event.codec });
    } else if (event.type === "sound" && event.codec) {
      log(
        "sound",
        `${this.#name}: ${event.codec}, ${took(performance.now() - this.started)} after it started`,
      );
      this.soundCodec = event.codec;
    } else if (event.type === "error") {
      this.#fail("Home Assistant could not read it (its log tells why)");
    } else if (event.type === "ended") {
      this.#fail("it ended");
    }
  }

  /** What it shows, for the console. */
  get #name() {
    return this.source === "call" ? "the video of the call" : "the door's stream";
  }

  /**
   * The first picture is on the screen: the video works.
   *
   * @param {{ width?: number, height?: number }} picture
   */
  #drawn(picture) {
    if (!this.watchdog) return;
    this.#stopWatching();
    const size = picture.width && picture.height ? `, ${picture.width}×${picture.height}` : "";
    log(
      "video",
      `${this.#name}: first picture in ${took(performance.now() - this.started)}${size}`,
    );
  }

  #stopWatching() {
    if (this.watchdog) clearTimeout(this.watchdog);
    this.watchdog = null;
  }

  stop() {
    if (this.stopped) return;
    this.stopped = true;
    this.#stopWatching();
    if (this.socket) {
      this.socket.onclose = null;
      this.socket.close();
      this.socket = null;
    }
    this.worker?.postMessage({ type: "close" });
    this.worker?.terminate();
    this.worker = null;
  }

  /** @param {string} reason */
  #fail(reason) {
    if (this.failedOnce || this.stopped) return;
    this.failedOnce = true;
    this.stop();
    warn("video", `WebCodecs failed, ${this.#name}: ${reason}`);
    this.failed(reason);
  }
}

/**
 * Return the state of the call the card shows: an ended call leaves the station idle.
 *
 * @param {Snapshot | null} snapshot
 * @returns {CallState}
 */
export function callStateOf(snapshot) {
  const state = snapshot?.call?.state;
  return state === "ringing" || state === "answered" ? state : "idle";
}

/**
 * Return the name of the state of the call in the language of the user, from the
 * states of the call sensor.
 *
 * @param {Hass} hass
 * @param {CallState} state
 */
export function callStateName(hass, state) {
  return translated(hass, `entity.sensor.call.state.${state}`) ?? state;
}

/**
 * Return the label over the screen: the state of the call, with its time once answered,
 * or "Live" while someone monitors the door (the line is idle, but the screen is not).
 * An idle line with nobody watching has nothing to say, so it has no label.
 *
 * @param {Hass} hass
 * @param {CallState} state
 * @param {{ monitoring?: boolean, answeredAt?: string | null, now?: number }} [more]
 * @returns {{ text: string, tone: CallState | "live" } | null}
 */
export function screenLabel(
  hass,
  state,
  { monitoring = false, answeredAt, now = Date.now() } = {},
) {
  if (state === "idle") {
    return monitoring ? { text: textsIn(hass.language).live, tone: "live" } : null;
  }
  const time = state === "answered" ? elapsed(answeredAt, now) : null;
  return { text: [callStateName(hass, state), time].filter(Boolean).join(" "), tone: state };
}

/**
 * Return how long a call has been answered, as minutes and seconds ("1:05").
 *
 * @param {string | null | undefined} since When it was answered (ISO 8601).
 * @param {number} now In ms since the epoch.
 */
export function elapsed(since, now) {
  const start = since ? Date.parse(since) : NaN;
  if (Number.isNaN(start)) return null;
  const seconds = Math.max(0, Math.floor((now - start) / 1000));
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

/**
 * Return the keys under the screen, as on an indoor station: always the same ones in the
 * same places, lit when the state allows them. Answer is green and hang up red; hang up
 * refuses a call that rings, and ends one that is answered. A call answered on another
 * device keeps Answer lit: it joins the call here.
 *
 * @param {{ state: CallState, monitoring?: boolean, ringMuted?: boolean, talkable?: boolean,
 *   talking?: boolean, elsewhere?: boolean }} now
 * @returns {Key[]}
 */
export function deviceKeys({
  state,
  monitoring = false,
  ringMuted = false,
  talkable = false,
  talking = false,
  elsewhere = false,
}) {
  return [
    {
      key: "answer",
      icon: "mdi:phone",
      tone: "accept",
      enabled: state === "ringing" || (state === "answered" && elsewhere),
      active: false,
    },
    {
      key: state === "ringing" ? "reject" : "hang_up",
      icon: "mdi:phone-hangup",
      tone: "decline",
      enabled: state !== "idle",
      active: false,
    },
    {
      key: "monitor",
      icon: monitoring ? "mdi:video-off-outline" : "mdi:video-outline",
      tone: "plain",
      enabled: state === "idle",
      active: monitoring,
    },
    {
      key: "talk",
      icon: talking ? "mdi:microphone" : "mdi:microphone-outline",
      tone: "plain",
      enabled: talkable,
      active: talking,
    },
    {
      key: "ring",
      icon: ringMuted ? "mdi:bell-off" : "mdi:bell",
      tone: "plain",
      enabled: true,
      active: ringMuted,
    },
  ];
}

/**
 * Return the name of a key in the language of the user: the names of the buttons of the
 * integration for the call, the texts of the card for the others.
 *
 * @param {Hass} hass
 * @param {Key} key
 */
export function keyName(hass, key) {
  const texts = textsIn(hass.language);
  if (key.key === "monitor") return key.active ? texts.stop_monitor : texts.monitor;
  if (key.key === "talk") return key.active ? texts.talking : texts.talk;
  if (key.key === "ring") return key.active ? texts.unmute_ring : texts.mute_ring;
  return translated(hass, `entity.button.${key.key}.name`) ?? key.key;
}

/**
 * Return what the screen shows: the live camera or its picture, whether the door's sound
 * plays, and where it comes from: the call once answered (over SIP, which every browser
 * plays), the camera while monitored. A call is heard only where it was answered: another
 * screen of the same door station shows it silent. The door is muted while you talk,
 * unless the card is set to talk over it (`mute_while_talking: false`). A page out of
 * sight (an app sent to the background, which an Android phone keeps running) shows and
 * plays nothing.
 *
 * @param {CallState} state
 * @param {boolean} monitoring Whether someone monitors the door, with its sound.
 * @param {{ talking?: boolean, away?: boolean, elsewhere?: boolean,
 *   muteWhileTalking?: boolean, watching?: boolean }} [now] Whether you talk; whether the
 *   page is out of sight; whether the call was answered on another device; whether
 *   talking mutes the door; whether the screen is live without the sound (`always_live`).
 * @returns {{ live: boolean, audible: boolean, source: "call" | "camera" | null }}
 */
export function screenOf(
  state,
  monitoring,
  {
    talking = false,
    away = false,
    elsewhere = false,
    muteWhileTalking = true,
    watching = false,
  } = {},
) {
  if (away) return { live: false, audible: false, source: null };
  const source = state === "answered" ? "call" : monitoring ? "camera" : null;
  return {
    live: state !== "idle" || monitoring || watching,
    audible: source !== null && !(source === "call" && elsewhere) && !(talking && muteWhileTalking),
    source,
  };
}

/** Whether the page is out of sight: the app in the background, another tab. */
export function pageAway() {
  return globalThis.document?.visibilityState === "hidden";
}

/**
 * Return the video of the camera stream: Home Assistant's player keeps it in the shadow
 * roots of its elements, at a depth that changes between its versions.
 *
 * @param {Element | ShadowRoot | null | undefined} root
 * @returns {HTMLVideoElement | null}
 */
export function videoIn(root) {
  if (!root) return null;
  if (root instanceof Element && root.localName === "video") {
    return /** @type {HTMLVideoElement} */ (root);
  }
  const shadow = root instanceof Element ? root.shadowRoot : null;
  for (const child of [...(shadow ? [shadow] : []), ...Array.from(root.children)]) {
    const found = videoIn(/** @type {Element | ShadowRoot} */ (child));
    if (found) return found;
  }
  return null;
}

/**
 * Return the video of Home Assistant's camera stream: its own getter (2026.12), or found
 * in its shadow roots (2026.10 and 2026.11).
 *
 * @param {(Element & { videoElement?: HTMLVideoElement }) | null} stream
 */
export function streamVideo(stream) {
  return stream?.videoElement ?? videoIn(stream);
}

/**
 * Return whether the browser keeps the door silent while it should be heard: phones play
 * a video with sound only after a tap, and keep it muted (or pause it) when the sound is
 * turned on later, as when a call is answered from a notification. A video still loading
 * is not held: it has nothing to play yet.
 *
 * @param {{ muted: boolean, paused: boolean, readyState: number } | null} video
 * @param {boolean} audible Whether the door should be heard now.
 */
export function soundHeld(video, audible) {
  return Boolean(
    audible && video && video.readyState >= HAVE_CURRENT_DATA && (video.muted || video.paused),
  );
}

/**
 * Return whether the door station calls Home Assistant (SIP), as its options say: false
 * only once it tells that its calls are off.
 *
 * @param {Snapshot | null} snapshot
 */
export function callsHere(snapshot) {
  return snapshot?.sip !== false;
}

/**
 * Return whether you can talk to the door: with a call answered here, or through the
 * door's speaker while idle. Not while it rings, nor in a call answered on another device:
 * the call is answered (or joined) first.
 *
 * @param {CallState} state
 * @param {Snapshot | null} snapshot
 * @param {boolean} [elsewhere] Whether the call was answered on another device.
 */
export function talkAllowed(state, snapshot, elsewhere = false) {
  return (state === "answered" && !elsewhere) || (state === "idle" && Boolean(snapshot?.speaker));
}

/**
 * Return the text of why a talk could not start or ended, or null when there is nothing
 * to tell: you stopped it, or its call ended (the card shows that already).
 *
 * @param {Texts} texts
 * @param {string} reason A code of talk.js (talk_https, …) or a TalkEnd.
 */
export function talkMessage(texts, reason) {
  if (reason === "stopped" || reason === "call_ended") return null;
  const known = /** @type {Record<string, string>} */ (texts);
  return known[reason] ?? texts.talk_failed;
}

/**
 * Return what the panel was opened for, from its address: the door station (its entry),
 * the call a phone's notification names (its token) and whether to answer it.
 *
 * @param {string} search The query of the address (`?entry=…&call=…&answer=1`).
 */
export function panelTarget(search) {
  const query = new URLSearchParams(search);
  return {
    entry: query.get("entry"),
    call: query.get("call"),
    answer: query.get("answer") === "1",
  };
}

/**
 * Return what to do with the call a notification asked to answer: answer it while it
 * rings, forget it once it no longer does, or wait for it to show.
 *
 * @param {Snapshot | null} snapshot
 * @param {string} token
 * @returns {"answer" | "forget" | "wait"}
 */
export function answerFor(snapshot, token) {
  const call = snapshot?.call;
  if (!call || call.token !== token) return "wait";
  return call.state === "ringing" ? "answer" : "forget";
}

/**
 * Return the websocket message of a button of the call, naming the call it acts on.
 *
 * @param {string} entryId
 * @param {Call} call
 * @param {"answer" | "reject" | "hang_up"} key
 * @param {VideoChoice} video The card's `video`: `sip` answers with the door's video.
 */
export function callMessage(entryId, call, key, video = "webcodecs") {
  const message = {
    type: `${PLATFORM}/call`,
    entry_id: entryId,
    call_id: call.id,
    action: CALL_ACTIONS[key],
  };
  return key === "answer" && video === "sip" ? { ...message, video: true } : message;
}

/**
 * Return the doors of the door station: their numbers, from the door station itself.
 *
 * @param {Snapshot | null} snapshot
 * @returns {number[]}
 */
export function doorsOf(snapshot) {
  return snapshot?.doors ?? [];
}

/**
 * Return the doors that have a key on the card: those that open. A door whose output rings
 * a doorbell, or drives nothing, has no key.
 *
 * @param {Snapshot | null} snapshot
 * @returns {number[]}
 */
export function doorKeysOf(snapshot) {
  const locks = locksOf(snapshot);
  return doorsOf(snapshot).filter((door) => locks.includes(door));
}

/**
 * Return the doors that open: those whose output drives a lock (not a doorbell, nor
 * nothing), as the door station's I/O settings say.
 *
 * @param {Snapshot | null} snapshot
 * @returns {number[]}
 */
export function locksOf(snapshot) {
  return snapshot?.locks ?? doorsOf(snapshot);
}

/**
 * Return the name of the key of a door: the name a person gave its button ("Gate"),
 * else the name the door station gives the door, else the door, numbered when the door
 * station has several doors. The key opens the door: its name needs no "Open".
 *
 * @param {Hass} hass
 * @param {number} door
 * @param {number} count
 * @param {Snapshot | null} [snapshot]
 */
export function doorName(hass, door, count, snapshot = null) {
  const named =
    snapshot?.door_names?.[String(door)] ?? snapshot?.door_station_names?.[String(door)];
  if (named) return named;
  const texts = textsIn(hass.language);
  return count > 1 ? texts.door_numbered.replace("{door}", String(door)) : texts.door;
}

/**
 * Return the websocket message that opens a door.
 *
 * @param {string} entryId
 * @param {number} door
 */
export function openDoorMessage(entryId, door) {
  return { type: `${PLATFORM}/open_door`, entry_id: entryId, door };
}

/**
 * Check the configuration of the card.
 *
 * @param {any} config
 * @returns {CardConfig}
 */
export function checkConfig(config) {
  if (!config || typeof config !== "object") throw new Error("Invalid configuration");
  if (config.device_id !== undefined && typeof config.device_id !== "string") {
    throw new Error("device_id must be the ID of a device of Hikvision Virtual Indoor Station");
  }
  if (config.talk_mode !== undefined && !["hold", "toggle"].includes(config.talk_mode)) {
    throw new Error("talk_mode must be hold or toggle");
  }
  if (config.video !== undefined && !VIDEO_CHOICES.includes(config.video)) {
    throw new Error(`video must be one of ${VIDEO_CHOICES.join(", ")}`);
  }
  for (const option of [...SHOW_OPTIONS, "mute_while_talking", "always_live"]) {
    if (config[option] !== undefined && typeof config[option] !== "boolean") {
      throw new Error(`${option} must be true or false`);
    }
  }
  if (
    config.columns !== undefined &&
    config.columns !== AUTO &&
    !(Number.isInteger(config.columns) && config.columns >= 1 && config.columns <= MAX_COLUMNS)
  ) {
    throw new Error(`columns must be auto or a whole number from 1 to ${MAX_COLUMNS}`);
  }
  if (
    config.rows !== undefined &&
    config.rows !== AUTO &&
    !(Number.isInteger(config.rows) && config.rows >= 1 && config.rows <= MAX_ROWS)
  ) {
    throw new Error(`rows must be auto or a whole number from 1 to ${MAX_ROWS}`);
  }
  if (config.shortcuts !== undefined) {
    const valid = (/** @type {any} */ item) =>
      typeof item === "string" ||
      (item && typeof item === "object" && typeof item.entity === "string");
    if (!Array.isArray(config.shortcuts) || !config.shortcuts.every(valid)) {
      throw new Error("shortcuts must be a list of entities, or of { entity, name, icon }");
    }
  }
  return config;
}

/**
 * Return how many keys each row of the card takes, or null for one row while they fit:
 * `columns` keys a row (no more than there are keys), or as few as fill `rows` rows.
 *
 * @param {CardConfig} config
 * @param {number} count The keys the card shows: its own, the doors and the shortcuts.
 */
export function keyColumns(config, count) {
  if (count < 1) return null;
  if (typeof config.columns === "number") return Math.min(config.columns, count);
  if (typeof config.rows === "number") return Math.ceil(count / config.rows);
  return null;
}

/**
 * Return the shortcuts of a card, each as `{ entity, name?, icon? }`.
 *
 * @param {CardConfig} config
 * @returns {Shortcut[]}
 */
export function shortcutsOf(config) {
  return (config.shortcuts ?? []).map((item) =>
    typeof item === "string" ? { entity: item } : item,
  );
}

/**
 * The action of a shortcut, by the domain of its entity: buttons are pressed, scenes and
 * scripts turned on, automations triggered; anything else is toggled.
 */
export const SHORTCUT_SERVICES = /** @type {Record<string, [string, string]>} */ ({
  button: ["button", "press"],
  input_button: ["input_button", "press"],
  scene: ["scene", "turn_on"],
  script: ["script", "turn_on"],
  automation: ["automation", "trigger"],
});

/** The icon of a shortcut whose entity has none of its own, by domain. */
export const SHORTCUT_ICONS = /** @type {Record<string, string>} */ ({
  light: "mdi:lightbulb",
  switch: "mdi:toggle-switch-variant",
  lock: "mdi:lock",
  cover: "mdi:garage",
  scene: "mdi:palette",
  script: "mdi:script-text",
  automation: "mdi:robot",
  button: "mdi:gesture-tap-button",
});

/**
 * Return the service a shortcut calls.
 *
 * @param {string} entityId
 */
export function shortcutService(entityId) {
  const [domain, service] = SHORTCUT_SERVICES[entityId.split(".")[0]] ?? [
    "homeassistant",
    "toggle",
  ];
  return { domain, service, data: { entity_id: entityId } };
}

/**
 * Return how a shortcut shows: its name, its icon, and whether its entity is on.
 *
 * @param {Hass} hass
 * @param {Shortcut} shortcut
 */
export function shortcutView(hass, shortcut) {
  const state = hass.states[shortcut.entity];
  const domain = shortcut.entity.split(".")[0];
  return {
    name: shortcut.name ?? state?.attributes.friendly_name ?? shortcut.entity,
    icon:
      shortcut.icon ?? state?.attributes.icon ?? SHORTCUT_ICONS[domain] ?? "mdi:gesture-tap-button",
    active: ["on", "open", "unlocked"].includes(state?.state ?? ""),
    available: Boolean(state) && state?.state !== "unavailable",
  };
}

/**
 * Return a card's configuration with the defaults of its door station (its options) for
 * what the card does not set; its layout, `columns` or `rows`, is taken whole. Defaults
 * that are not a card's configuration are left out.
 *
 * @param {CardConfig} config
 * @param {Partial<CardConfig> | null | undefined} defaults
 * @returns {CardConfig}
 */
export function withDefaults(config, defaults) {
  if (!defaults) return config;
  /** @type {CardConfig} */
  let given;
  try {
    given = checkConfig({ ...defaults, type: config.type });
  } catch {
    return config;
  }
  /** @type {Record<string, unknown>} */
  const result = { ...config };
  for (const option of CARD_OPTIONS) {
    if (result[option] === undefined && given[option] !== undefined) result[option] = given[option];
  }
  if (config.columns === undefined && config.rows === undefined) {
    if (given.columns !== undefined) result.columns = given.columns;
    else if (given.rows !== undefined) result.rows = given.rows;
  }
  return /** @type {CardConfig} */ (result);
}

/**
 * Return the values of the editor of a card: the shortcuts as their entities, the options
 * that are on checked in their lists, and what the card does not set as its door
 * station's defaults say.
 *
 * @param {CardConfig} given
 * @param {Partial<CardConfig> | null} [defaults]
 */
export function editorData(given, defaults = null) {
  const config = withDefaults(given, defaults);
  return {
    device_id: config.device_id,
    talk_mode: config.talk_mode ?? "hold",
    video: config.video ?? "webcodecs",
    behaviour: BEHAVIOUR_OPTIONS.filter((option) => config[option] ?? CHECKED_DEFAULTS[option]),
    shortcuts: shortcutsOf(config).map((shortcut) => shortcut.entity),
    show: SHOW_OPTIONS.filter((option) => config[option] ?? CHECKED_DEFAULTS[option]),
    columns: typeof config.columns === "number" ? String(config.columns) : AUTO,
    rows: typeof config.rows === "number" ? String(config.rows) : AUTO,
  };
}

/**
 * Return the number chosen in a list of the editor, or undefined for `AUTO`.
 *
 * @param {string | number | undefined} choice
 */
function chosenNumber(choice) {
  return choice === undefined || choice === AUTO ? undefined : Number(choice);
}

/**
 * Return the configuration the editor makes: the shortcuts keep the names and icons
 * given in YAML, and what the door station's defaults (or the card's own) already say
 * is left out.
 *
 * @param {CardConfig} config
 * @param {{ device_id?: string, talk_mode?: TalkMode, video?: VideoChoice,
 *   behaviour?: string[], shortcuts?: string[], show?: string[], columns?: string,
 *   rows?: string }} value
 * @param {Partial<CardConfig> | null} [defaults]
 * @returns {CardConfig}
 */
export function configFromEditor(config, value, defaults = null) {
  const given = new Map(shortcutsOf(config).map((shortcut) => [shortcut.entity, shortcut]));
  // What the card would do without a configuration of its own
  const base = withDefaults({ type: config.type }, defaults);
  /** @type {CardConfig} */
  const result = { type: config.type };
  if (value.device_id) result.device_id = value.device_id;
  if (value.talk_mode && value.talk_mode !== (base.talk_mode ?? "hold")) {
    result.talk_mode = value.talk_mode;
  }
  if (value.video && value.video !== (base.video ?? "webcodecs")) result.video = value.video;
  // Each option of the lists: checked is true, and written only when it differs
  for (const [field, options] of Object.entries(CHECKED_FIELDS)) {
    const checked = value[/** @type {keyof typeof CHECKED_FIELDS} */ (field)];
    if (!checked) continue;
    for (const option of options) {
      const on = checked.includes(option);
      if (on !== (base[option] ?? CHECKED_DEFAULTS[option])) result[option] = on;
    }
  }
  const listed = value.shortcuts ?? [];
  const inherited = shortcutsOf(base).map((shortcut) => shortcut.entity);
  const shortcuts = listed.map((entity) => {
    const shortcut = given.get(entity);
    return shortcut && (shortcut.name || shortcut.icon) ? shortcut : entity;
  });
  const asInherited =
    listed.length === inherited.length &&
    listed.every((entity, index) => entity === inherited[index]) &&
    shortcuts.every((shortcut) => typeof shortcut === "string");
  // None, when its door station gives some, is written: an empty list
  if (!asInherited) result.shortcuts = shortcuts;
  // The keys are laid out by columns or by rows: the one just chosen wins
  const columns = chosenNumber(value.columns);
  const rows = chosenNumber(value.rows);
  const before = withDefaults(config, defaults);
  /** @type {{ columns?: number | "auto", rows?: number | "auto" }} */
  let layout = {};
  if (rows && (!columns || rows !== before.rows)) layout = { rows };
  else if (columns) layout = { columns };
  /** @type {{ columns?: number | "auto", rows?: number | "auto" }} */
  const inheritedLayout =
    typeof base.columns === "number"
      ? { columns: base.columns }
      : typeof base.rows === "number"
        ? { rows: base.rows }
        : {};
  if (layout.columns !== inheritedLayout.columns || layout.rows !== inheritedLayout.rows) {
    // Automatic, when its door station sets a layout, is written
    Object.assign(result, layout.columns || layout.rows ? layout : { columns: AUTO });
  }
  return result;
}

/**
 * Return a list of the editor: `AUTO`, then the numbers from `first` to `last`.
 *
 * @param {string} auto The text of `AUTO`.
 * @param {number} first
 * @param {number} last
 */
function numberList(auto, first, last) {
  const numbers = Array.from({ length: last - first + 1 }, (_, index) => String(first + index));
  return {
    select: {
      mode: "dropdown",
      options: [{ value: AUTO, label: auto }, ...numbers.map((n) => ({ value: n, label: n }))],
    },
  };
}

/**
 * Return a list of checkboxes of the editor, more compact than a switch each.
 *
 * @param {[string, string][]} options Each option's value and text.
 */
function checkboxes(options) {
  return {
    select: {
      multiple: true,
      mode: "list",
      options: options.map(([value, label]) => ({ value, label })),
    },
  };
}

/**
 * Return the form of the editor: the door station, the way to talk, the video, how the card
 * behaves and what it shows (lists of checkboxes: the keys' names, the screen's band of name
 * and state, each key), the shortcuts, and how the keys are laid out (keys a row, or rows),
 * side by side.
 *
 * @param {Hass} hass
 */
export function editorSchema(hass) {
  const texts = textsIn(hass.language);
  return [
    {
      name: "device_id",
      label: texts.editor_device,
      selector: { device: { filter: { integration: PLATFORM } } },
    },
    {
      name: "talk_mode",
      label: texts.editor_talk_mode,
      selector: {
        select: {
          mode: "list",
          options: [
            { value: "hold", label: texts.talk_hold },
            { value: "toggle", label: texts.talk_toggle },
          ],
        },
      },
    },
    {
      name: "video",
      label: texts.editor_video,
      selector: {
        select: {
          mode: "dropdown",
          options: VIDEO_CHOICES.map((value) => ({ value, label: texts[`video_${value}`] })),
        },
      },
    },
    {
      name: "behaviour",
      label: texts.editor_behaviour,
      selector: checkboxes(BEHAVIOUR_OPTIONS.map((value) => [value, texts[`editor_${value}`]])),
    },
    { name: "shortcuts", label: texts.editor_shortcuts, selector: { entity: { multiple: true } } },
    {
      name: "show",
      label: texts.editor_show,
      selector: checkboxes(SHOW_OPTIONS.map((value) => [value, texts[`editor_${value}`]])),
    },
    {
      name: "",
      type: "grid",
      schema: [
        {
          name: "columns",
          label: texts.editor_columns,
          selector: numberList(texts.editor_auto, MIN_LISTED_COLUMNS, MAX_COLUMNS),
        },
        {
          name: "rows",
          label: texts.editor_rows,
          selector: numberList(texts.editor_auto, 1, MAX_ROWS),
        },
      ],
    },
  ];
}

/**
 * Return the configuration of a new card: the first door station.
 *
 * @param {Hass} hass
 * @returns {CardConfig}
 */
export function stubConfig(hass) {
  const station = findStations(hass)[0];
  return station
    ? { type: `custom:${CARD}`, device_id: station.device_id }
    : { type: `custom:${CARD}` };
}

/**
 * Return how the card monitors the door while the line is idle: `on` (the screen live,
 * the Monitor key lit) and `sound` (the door's sound too). Monitor tapped on brings both.
 * A card set to be always live (`always_live`, a screen on the wall) is on by itself,
 * silent, so that a tap on a shortcut never sets the street's sound playing, until
 * Monitor is tapped off; a call takes the screen over, and once it is over, or the page
 * is back in sight, the card is on again.
 *
 * @param {CallState} state
 * @param {{ tapped?: boolean, alwaysLive?: boolean, stopped?: boolean }} how Whether
 *   Monitor was tapped on; whether the card is always live; whether Monitor was tapped
 *   off since.
 * @returns {{ on: boolean, sound: boolean }}
 */
export function monitoringOf(state, { tapped = false, alwaysLive = false, stopped = false } = {}) {
  if (state !== "idle") return { on: false, sound: false };
  if (tapped) return { on: true, sound: true };
  return { on: alwaysLive && !stopped, sound: false };
}

/**
 * Whether the card keeps the screen awake: while the door rings, a call lasts or someone
 * monitors the door, as the screen of an indoor station stays lit. Never out of sight:
 * the browser lets the lock go there, and the card asks again once back.
 *
 * @param {CallState} state
 * @param {boolean} monitoring
 * @param {boolean} away
 */
export function keepsAwake(state, monitoring, away) {
  return !away && (state !== "idle" || monitoring);
}

/**
 * @typedef {{ released: boolean, release(): Promise<void> }} WakeLockSentinelLike
 * @typedef {{ request(type: "screen"): Promise<WakeLockSentinelLike> }} WakeLockLike
 */

/**
 * The screen kept awake with the Screen Wake Lock API, where the browser has it (a secure
 * page: HTTPS, as the microphone). A browser that refuses the lock is not asked again
 * until the card no longer wants it.
 */
export class ScreenLock {
  /** @type {WakeLockLike | undefined} */
  #api;
  /** @type {WakeLockSentinelLike | null} */
  #sentinel = null;
  #wanted = false;
  #asking = false;
  #refused = false;

  /** @param {WakeLockLike | undefined} [api] The browser's `navigator.wakeLock`. */
  constructor(api = /** @type {any} */ (globalThis.navigator)?.wakeLock) {
    this.#api = api;
  }

  /** Whether the screen is kept awake now. */
  get held() {
    return this.#sentinel !== null && !this.#sentinel.released;
  }

  /** @param {boolean} wanted Keep the screen awake, or let it sleep again. */
  hold(wanted) {
    this.#wanted = wanted;
    if (!wanted) {
      this.#refused = false;
      const sentinel = this.#sentinel;
      this.#sentinel = null;
      sentinel?.release().catch(() => {});
      return;
    }
    if (this.held || this.#asking || this.#refused || !this.#api) return;
    this.#asking = true;
    this.#api.request("screen").then(
      (sentinel) => {
        this.#asking = false;
        if (this.#wanted) {
          this.#sentinel = sentinel;
          log("screen", "kept awake");
        } else {
          sentinel.release().catch(() => {});
        }
      },
      (/** @type {any} */ err) => {
        this.#asking = false;
        this.#refused = true;
        warn("screen", `not kept awake: ${err?.name ?? err}`);
      },
    );
  }
}

/**
 * The ringer of the browser: it rings while the door station rings. Browsers let a page
 * play sound only after a tap on it: until then it is `blocked`, and `resume` (called on
 * a tap) lets it ring.
 */
export class Ringer {
  /** @param {() => AudioContext} [createContext] */
  constructor(createContext = () => new AudioContext()) {
    this.createContext = createContext;
    /** @type {AudioContext | null} */
    this.context = null;
    /** @type {ReturnType<typeof setInterval> | null} */
    this.timer = null;
  }

  get ringing() {
    return this.timer !== null;
  }

  /** Whether the browser holds the sound until a tap on the page. */
  get blocked() {
    return this.context?.state === "suspended";
  }

  start() {
    if (this.timer) return;
    this.context ??= this.createContext();
    this.resume();
    this.#ring();
    this.timer = setInterval(() => this.#ring(), RING.period * 1000);
  }

  stop() {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }

  resume() {
    this.context?.resume().catch(() => {});
  }

  close() {
    this.stop();
    this.context?.close().catch(() => {});
    this.context = null;
  }

  /** One ring: its tones one after the other, each fading in and out. */
  #ring() {
    const context = this.context;
    if (!context || context.state !== "running") return;
    RING.tones.forEach((frequency, index) => {
      const start = context.currentTime + index * RING.tone;
      const oscillator = context.createOscillator();
      const gain = context.createGain();
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.exponentialRampToValueAtTime(RING.volume, start + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + RING.tone);
      oscillator.connect(gain).connect(context.destination);
      oscillator.start(start);
      oscillator.stop(start + RING.tone);
    });
  }
}

if (typeof customElements !== "undefined") {
  // A standard card of the theme, laid out like an indoor station: the door's camera on
  // top, its name and the state of the call over it, and one row of keys under it, green
  // to answer and red to hang up, with the doors and the shortcuts on its right. The rest
  // takes the colors of the theme.
  const STYLE = `
    ha-card { overflow: hidden; }
    [hidden] { display: none !important; }
    .screen { position: relative; aspect-ratio: 16 / 9; background: #000; }
    .screen.openable { cursor: pointer; }
    .media, .media > * { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
    .overlay { position: absolute; inset: 0 0 auto 0; display: flex; align-items: center;
      justify-content: space-between; gap: 8px; padding: 8px 12px; font-size: 14px; color: #fff;
      background: linear-gradient(rgba(0, 0, 0, 0.6), transparent); pointer-events: none; }
    .name { font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .chip { padding: 2px 10px; border-radius: 999px; white-space: nowrap;
      background: rgba(0, 0, 0, 0.45); font-variant-numeric: tabular-nums; }
    .chip.ringing { background: var(--success-color, #43a047);
      animation: pulse 1s ease-in-out infinite; }
    .chip.answered { background: var(--info-color, #039be5); }
    .chip.live { background: var(--error-color, #db4437); }
    .warning { position: absolute; inset: auto 0 0 0; padding: 6px 12px; font-size: 13px;
      background: rgba(0, 0, 0, 0.7); color: var(--warning-color, #ffa600); }
    .keys { display: flex; flex-wrap: wrap; justify-content: space-around; align-items: stretch;
      gap: 2px; padding: 8px; }
    .extra { display: contents; }
    .keys.columned { justify-content: center; }
    .keys.columned > .key, .keys.columned .key {
      flex: 0 0 calc((100% - (var(--columns) - 1) * 2px) / var(--columns));
      min-width: 0; max-width: none; }
    .keys.columned .divider { display: none; }
    .divider { flex: none; width: 1px; margin: 6px 2px; background: var(--divider-color); }
    .no-names .caption { display: none; }
    .key { flex: 1 1 0; min-width: 48px; max-width: 96px; display: flex; flex-direction: column;
      align-items: center; gap: 4px; padding: 6px 2px; border: none; border-radius: 12px;
      background: none; color: var(--primary-text-color); font: inherit; font-size: 11px;
      cursor: pointer; -webkit-tap-highlight-color: transparent; }
    .key ha-icon { --mdc-icon-size: 28px; }
    .key .caption { color: var(--secondary-text-color); line-height: 1.2; text-align: center; }
    .key:hover:not(:disabled), .key:focus-visible {
      background: var(--secondary-background-color); outline: none; }
    .key:disabled { opacity: 0.38; cursor: default; }
    .key.accept { color: var(--success-color, #43a047); }
    .key.decline { color: var(--error-color, #db4437); }
    .key.active, .key.active .caption { color: var(--primary-color); }
    .key.talk { touch-action: none; user-select: none; -webkit-user-select: none; }
    .key.talk.active { background: var(--secondary-background-color); }
    @keyframes pulse { 50% { opacity: 0.6; } }
  `;

  /**
   * Have the frontend define its camera stream, which it loads with its picture cards.
   * Resolves once it is defined, however long the frontend takes (a phone opening the
   * panel from a notification may load it for seconds).
   *
   * @param {string} camera
   */
  async function loadCameraStream(camera) {
    if (!customElements.get("ha-camera-stream")) {
      try {
        const helpers = await /** @type {any} */ (window).loadCardHelpers();
        await helpers.createCardElement({
          type: "picture-entity",
          entity: camera,
          camera_view: "live",
        });
      } catch (_err) {
        /* the helpers are missing: the stream shows once something else defines it */
      }
    }
    await customElements.whenDefined("ha-camera-stream");
  }

  /**
   * Have the frontend define its forms, which it loads with the editors of its own
   * cards: the editor of a tile has one.
   */
  async function loadForms() {
    if (customElements.get("ha-form")) return;
    const helpers = await /** @type {any} */ (window).loadCardHelpers();
    helpers.createCardElement({ type: "tile", entity: "sun.sun" });
    await customElements.whenDefined("hui-tile-card");
    await /** @type {any} */ (customElements.get("hui-tile-card")).getConfigElement();
  }

  /** Return whether this browser muted its ringer; a page without storage rings. */
  function ringMutedHere() {
    try {
      return localStorage.getItem(RING_MUTED_KEY) === "1";
    } catch (_err) {
      return false;
    }
  }

  /** @type {Map<string, string>} The calls answered here, for a page without storage. */
  const answeredInPage = new Map();

  /**
   * Return the call this page answered at a door station, if any.
   *
   * @param {string} entryId
   */
  function answeredHere(entryId) {
    try {
      return sessionStorage.getItem(`${ANSWERED_KEY}.${entryId}`);
    } catch (_err) {
      return answeredInPage.get(entryId) ?? null;
    }
  }

  /**
   * Remember the call this page answered at a door station, or forget it (null).
   *
   * @param {string} entryId
   * @param {string | null} callId
   */
  function rememberAnswered(entryId, callId) {
    if (callId) answeredInPage.set(entryId, callId);
    else answeredInPage.delete(entryId);
    try {
      if (callId) sessionStorage.setItem(`${ANSWERED_KEY}.${entryId}`, callId);
      else sessionStorage.removeItem(`${ANSWERED_KEY}.${entryId}`);
    } catch (_err) {
      /* remembered for this page only */
    }
  }

  /** @param {boolean} muted */
  function rememberRingMuted(muted) {
    try {
      if (muted) localStorage.setItem(RING_MUTED_KEY, "1");
      else localStorage.removeItem(RING_MUTED_KEY);
    } catch (_err) {
      /* remembered for this page only */
    }
  }

  /**
   * Return a key: its icon over its caption.
   *
   * @param {string} className
   */
  function keyElement(className) {
    const button = document.createElement("button");
    button.className = className;
    const caption = document.createElement("span");
    caption.className = "caption";
    button.append(document.createElement("ha-icon"), caption);
    return button;
  }

  /**
   * Show a key: its icon, its caption, and whether it can be pressed.
   *
   * @param {HTMLButtonElement} button
   * @param {{ icon: string, name: string, className: string, enabled: boolean }} look
   */
  function showKey(button, look) {
    button.className = look.className;
    button.disabled = !look.enabled;
    button.title = look.name;
    button.setAttribute("aria-label", look.name);
    button.querySelector("ha-icon")?.setAttribute("icon", look.icon);
    const caption = button.querySelector(".caption");
    if (caption && caption.textContent !== look.name) caption.textContent = look.name;
  }

  let loggingToHomeAssistant = false;

  /**
   * Send the card's lines to Home Assistant's log too, once for every card.
   *
   * @param {Hass} hass
   */
  function logToHomeAssistant(hass) {
    if (loggingToHomeAssistant || !hass.callWS) return;
    loggingToHomeAssistant = true;
    const client = clientOf(window);
    sendTo((entry) => {
      // A line that does not get there is no reason to tell anyone
      hass.callWS?.({ type: `${PLATFORM}/log`, client, ...entry }).catch(() => {});
    });
  }

  class IndoorStationCard extends HTMLElement {
    /** @type {CardConfig | undefined} */
    #config;
    /** @type {Hass | undefined} */
    #hass;
    /** @type {Station | undefined} */
    #station;
    /** @type {Snapshot | null} */
    #snapshot = null;
    /** @type {(() => void) | null} */
    #unsubscribe = null;
    /** @type {string | null} The entry the subscription follows. */
    #subscribed = null;
    /** @type {Hass["localize"]} */
    #localize;
    /** Whether Monitor was tapped on outside a call: the door is heard too. */
    #monitoring = false;
    /**
     * Whether Monitor was tapped off on a card that is always live: it stays off until
     * the next call is over, or the page comes back in sight.
     */
    #liveStopped = false;
    /** @type {string | null} The command waiting for its answer: its keys are disabled. */
    #busy = null;
    /** @type {Parts | null} */
    #parts = null;
    /** @type {any} The live camera, kept while it plays: rebuilding it restarts the stream. */
    #stream = null;
    /** @type {LiveVideo | null} The WebCodecs picture, while ringing or in a call. */
    #live = null;
    /** @type {Set<LiveSource>} The live sources that failed in this call: not tried again. */
    #liveFailed = new Set();
    /**
     * @type {boolean | null} Whether the frontend defined its camera stream; null until
     * the card asks for it, as soon as it shows a camera, so that it is ready to play
     * when the door rings.
     */
    #streamDefined = null;
    #ringMuted = ringMutedHere();
    #ringer = new Ringer();
    /** The screen, kept awake while the door rings, a call lasts or someone monitors. */
    #screenLock = new ScreenLock();
    /** @type {string | null} The call to answer once it rings here (from a notification). */
    #answerToken = null;
    /** @type {Microphone | null} The talk in progress. */
    #microphone = null;
    /** @type {ReturnType<typeof setInterval> | null} Ticks the time of an answered call. */
    #clock = null;
    /** Whether the browser keeps the door silent until a tap (see `soundHeld`). */
    #soundHeld = false;
    /** The door's sound of an answered call, from the call itself. */
    #speaker = new DoorSpeaker();
    /** @type {ReturnType<typeof setTimeout> | null} Closes the sound of a card taken out. */
    #speakerClose = null;
    /** @type {{ callId: string, unsubscribe: (() => void) | null } | null} What it hears. */
    #listening = null;
    /** @type {ReturnType<typeof setTimeout> | null} The next look at the sound. */
    #soundCheck = null;
    /** @type {string | null} How the screen shows the door, as the console last told it. */
    #videoChoice = null;
    /** @type {ReturnType<typeof setInterval> | null} Looks for the player's first picture. */
    #playerLook = null;
    /** @type {string | null} The call and its state, as the console last told them. */
    #callSeen = null;
    /** Whether the console told that the browser holds the ring. */
    #ringHeldTold = false;

    constructor() {
      super();
      // A tap on the card lets the browser play the ring, the microphone and the door's
      // sound. Phones count the end of a touch as the tap (pointerup, click), computers
      // the press (pointerdown).
      const unlock = () => {
        this.#ringer.resume();
        this.#microphone?.resume();
        const screen = this.#screen();
        if (screen.audible && screen.source) this.#hearDoor(screen.source);
      };
      this.addEventListener("pointerdown", unlock);
      this.addEventListener("click", unlock);
    }

    /**
     * The card's configuration with its door station's defaults (its options) for what
     * it does not set.
     */
    #options() {
      return this.#config && withDefaults(this.#config, this.#snapshot?.card);
    }

    /** How the card monitors the door now (see `monitoringOf`). */
    #monitor() {
      return monitoringOf(callStateOf(this.#snapshot), {
        tapped: this.#monitoring,
        alwaysLive: this.#options()?.always_live === true,
        stopped: this.#liveStopped,
      });
    }

    /** What the screen shows now (see `screenOf`). */
    #screen() {
      const state = callStateOf(this.#snapshot);
      const monitor = this.#monitor();
      return screenOf(state, monitor.sound, {
        watching: monitor.on,
        talking: this.#microphone !== null,
        away: pageAway(),
        elsewhere: this.#elsewhere(),
        muteWhileTalking: this.#options()?.mute_while_talking !== false,
      });
    }

    /**
     * Whether the answered call was answered on another device (another browser, the app
     * on a tablet): this page neither answered nor joined it.
     */
    #elsewhere() {
      const call = this.#snapshot?.call;
      const entry = this.#station?.entry_id;
      if (call?.state !== "answered" || !entry) return false;
      return answeredHere(entry) !== call.id;
    }

    /**
     * What the live video decodes for a screen (see `liveSourceOf`).
     *
     * @param {{ live: boolean, source: "call" | "camera" | null }} screen
     */
    #liveSourceFor(screen) {
      return liveSourceOf(this.#options()?.video ?? "webcodecs", screen, this.#liveState());
    }

    /** What decides the live video besides the screen: the browser, the call, the failures. */
    #liveState() {
      return {
        webCodecs: webCodecsAvailable(),
        callVideo: this.#snapshot?.call?.video === true,
        failed: this.#liveFailed,
      };
    }

    /**
     * Whether the card plays the door's sound itself (Web Audio): the call's, or the
     * monitored stream's; otherwise Home Assistant's player plays it.
     *
     * @param {{ live: boolean, source: "call" | "camera" | null }} screen
     */
    #speakerPlays(screen) {
      return (
        screen.source === "call" ||
        (screen.source === "camera" && this.#liveSourceFor(screen) === "monitor")
      );
    }

    /**
     * Turn the door's sound on: the card's own player (the call's sound, the monitored
     * stream's), and the camera's video when Home Assistant's player plays it. Called
     * within a tap: only there do phones and iPads let sound play.
     *
     * @param {"call" | "camera"} source
     */
    #hearDoor(source) {
      // The sound starts a moment after the tap: the warning goes once it plays
      this.#speaker.unlock(() => {
        if (this.#soundHeld && !this.#heldNow()) {
          this.#holdSound(false);
          this.#render();
        }
      });
      if (source === "camera") {
        const video = streamVideo(this.#stream);
        if (this.#stream) this.#stream.muted = false;
        if (video) {
          video.muted = false;
          video.play().catch(() => {});
        }
      }
      if (this.#soundHeld && !this.#heldNow()) {
        this.#holdSound(false);
        this.#render();
      }
    }

    /**
     * Note whether the browser keeps the door silent, and tell the console when it changes.
     *
     * @param {boolean} held
     */
    #holdSound(held) {
      if (held === this.#soundHeld) return;
      this.#soundHeld = held;
      const screen = this.#screen();
      const source =
        screen.source === "call"
          ? "the call's sound"
          : this.#speakerPlays(screen)
            ? "the door's sound"
            : "the camera player's sound";
      if (held) warn("sound", `the browser holds ${source} until a tap on the card`);
      else log("sound", `${source} plays`);
    }

    /** Whether the browser keeps the door silent now, though it should be heard. */
    #heldNow() {
      const screen = this.#screen();
      if (!screen.audible) return false;
      return this.#speakerPlays(screen)
        ? this.#speaker.held
        : soundHeld(streamVideo(this.#stream), true);
    }

    /**
     * Hear the door's sound of the answered call, or stop hearing it (null).
     *
     * @param {string | null} callId
     */
    #listen(callId) {
      if ((this.#listening?.callId ?? null) === callId) return;
      this.#listening?.unsubscribe?.();
      this.#listening = null;
      this.#speaker.reset();
      const entry = this.#station?.entry_id;
      const connection = this.#hass?.connection;
      if (!callId || !entry || !connection) return;
      /** @type {{ callId: string, unsubscribe: (() => void) | null }} */
      const listening = { callId, unsubscribe: null };
      this.#listening = listening;
      const asked = performance.now();
      let heard = false;
      connection
        .subscribeMessage(
          (/** @type {{ audio: string, codec: string }} */ event) => {
            if (!heard) {
              heard = true;
              const held = this.#speaker.held ? ", held by the browser until a tap" : "";
              log(
                "sound",
                `the call's sound arrives: ${event.codec}, ${took(performance.now() - asked)} after asking${held}`,
              );
            }
            this.#speaker.play(bytesOf(event.audio), event.codec);
          },
          { type: `${PLATFORM}/listen`, entry_id: entry, call_id: callId },
        )
        .then((/** @type {() => void} */ unsubscribe) => {
          if (this.#listening === listening) listening.unsubscribe = unsubscribe;
          else unsubscribe();
        })
        .catch((/** @type {any} */ err) => {
          // The call ended meanwhile, or the integration has no sound to give
          warn("sound", `no sound from the call: ${err?.message ?? err?.code ?? err}`);
        });
    }

    /**
     * Look, a moment after the sound should start, whether the browser plays it: if not,
     * the card asks for a tap. The player takes a moment to start (and to give up).
     */
    #checkSound() {
      if (this.#soundCheck) return;
      this.#soundCheck = setTimeout(() => {
        this.#soundCheck = null;
        const held = this.#heldNow();
        if (held !== this.#soundHeld) {
          this.#holdSound(held);
          this.#render();
        }
      }, SOUND_CHECK_MS);
    }

    /** @param {any} config */
    setConfig(config) {
      this.#config = checkConfig(config);
      if (this.#hass) this.#station = stationOf(findStations(this.#hass), this.#config);
      this.#render();
    }

    /** @param {Hass} hass */
    set hass(hass) {
      const first = !this.#hass;
      this.#hass = hass;
      if (first) logToHomeAssistant(hass);
      if (first) {
        withTexts(hass).then(({ localize }) => {
          this.#localize = localize;
          this.#render();
        });
      }
      this.#station = this.#config ? stationOf(findStations(hass), this.#config) : undefined;
      this.#follow();
      this.#render();
    }

    connectedCallback() {
      if (this.#speakerClose) clearTimeout(this.#speakerClose);
      this.#speakerClose = null;
      globalThis.document?.addEventListener("visibilitychange", this.#visibility);
      this.#follow();
    }

    disconnectedCallback() {
      globalThis.document?.removeEventListener("visibilitychange", this.#visibility);
      this.#stop();
      this.#stopTalk();
      this.#ringer.close();
      this.#screenLock.hold(false);
      this.#monitoring = false;
      this.#liveStopped = false;
      this.#stream?.remove();
      this.#stream = null;
      this.#stopLive();
      this.#stopLookingForPlayer();
      this.#videoChoice = null;
      if (this.#clock) clearInterval(this.#clock);
      this.#clock = null;
      if (this.#soundCheck) clearTimeout(this.#soundCheck);
      this.#soundCheck = null;
      this.#soundHeld = false;
      this.#listen(null);
      this.#speaker.suspend();
      this.#speakerClose = setTimeout(() => {
        this.#speakerClose = null;
        this.#speaker.close();
      }, SPEAKER_KEEP_MS);
    }

    /**
     * The page goes out of sight (the app to the background, which an Android phone
     * keeps running) or comes back: out of sight, the monitoring and the talk end and
     * the door's sound and video stop; the ring goes on, as a ringing indoor station's.
     */
    #visibility = () => {
      if (pageAway()) {
        if (this.#monitor().on || this.#microphone) {
          log("sound", "page out of sight: the door stops");
        }
        this.#monitoring = false;
        this.#liveStopped = false;
        this.#stopTalk();
      }
      this.#render();
    };

    /** Subscribe to the state of the door station of the card, once. */
    #follow() {
      const entry = this.#station?.entry_id ?? null;
      if (!this.isConnected || !this.#hass?.connection || entry === this.#subscribed) return;
      this.#stop();
      if (!entry) return;
      this.#subscribed = entry;
      this.#hass.connection
        .subscribeMessage(
          (/** @type {Snapshot} */ snapshot) => {
            // A new call ends the monitoring: its screen takes over
            if (callStateOf(snapshot) !== "idle") {
              this.#monitoring = false;
              this.#liveStopped = false;
            }
            this.#tellChanges(this.#snapshot, snapshot);
            this.#snapshot = snapshot;
            this.#answerIfAsked();
            this.#render();
          },
          { type: `${PLATFORM}/subscribe`, entry_id: entry },
        )
        .then((/** @type {() => void} */ unsubscribe) => {
          if (this.#subscribed === entry) this.#unsubscribe = unsubscribe;
          else unsubscribe();
        })
        .catch((/** @type {any} */ err) => {
          // The entry is not loaded: the state stays unknown until it is
          warn("station", `not followed: ${err?.message ?? err?.code ?? err}`);
          if (this.#subscribed === entry) this.#subscribed = null;
        });
    }

    /**
     * Tell the console what changed at the door station: its registration and its call
     * (by its token: the SIP Call-ID may carry the door's address).
     *
     * @param {Snapshot | null} before
     * @param {Snapshot} now
     */
    #tellChanges(before, now) {
      if (!before) {
        log(
          "station",
          `followed: SIP ${callsHere(now) ? (now.registered ? "registered" : "not registered") : "off"}, doors ${now.doors.join(", ") || "none"}, speaker ${now.speaker ? "yes" : "no"}`,
        );
      } else if (before.registered !== now.registered) {
        (now.registered ? log : warn)(
          "station",
          `SIP ${now.registered ? "registered" : "no longer registered"}`,
        );
      }
      const call = now.call;
      const seen = call ? `${call.token}|${call.state}` : null;
      if (seen === this.#callSeen) return;
      const first = this.#callSeen === null && !before;
      this.#callSeen = seen;
      // A call that ended before the card opened is history, not news
      if (!call || (first && call.state === "ended")) return;
      const reason = call.state === "ended" && call.end_reason ? ` (${call.end_reason})` : "";
      const video = call.state === "answered" && call.video ? ", with its video" : "";
      log("call", `${call.state}${reason}${video}`, { token: call.token });
    }

    #stop() {
      this.#unsubscribe?.();
      this.#unsubscribe = null;
      this.#subscribed = null;
      this.#snapshot = null;
    }

    /** The `hass` of the card, with the texts of the integration once loaded. */
    get #texts() {
      return this.#hass && { ...this.#hass, localize: this.#localize ?? this.#hass.localize };
    }

    /** @param {string | null} message */
    #notify(message) {
      if (!message) return;
      this.dispatchEvent(
        new CustomEvent("hass-notification", {
          detail: { message },
          bubbles: true,
          composed: true,
        }),
      );
    }

    /**
     * Send a command, its keys disabled until it is answered; a refusal is shown.
     *
     * @param {string} key
     * @param {Record<string, any>} message
     */
    async #send(key, message) {
      if (!this.#hass?.callWS || this.#busy) return;
      this.#busy = key;
      this.#render();
      const sent = performance.now();
      try {
        await this.#hass.callWS(message);
        log(
          "command",
          `${key}${message.video ? ", asking for the video of the call" : ""}: done in ${took(performance.now() - sent)}`,
        );
      } catch (err) {
        warn("command", `${key} refused: ${/** @type {any} */ (err)?.message ?? err}`);
        // A call answered elsewhere first is not heard here
        const entry = this.#station?.entry_id;
        if (key === "answer" && entry) rememberAnswered(entry, null);
        this.#notify(/** @type {any} */ (err)?.message ?? String(err));
      } finally {
        this.#busy = null;
        this.#render();
      }
    }

    /** @param {KeyName} key */
    #press(key) {
      const entry = this.#station?.entry_id;
      const call = this.#snapshot?.call;
      if (key === "answer" && entry && call) {
        // This page hears the call it answers, or joins one answered on another device
        rememberAnswered(entry, call.id);
        if (call.state === "answered") {
          log("call", "joined here: its sound plays on this device too");
          this.#hearDoor("call");
          // A call voicemail holds is taken from it: its greeting or recording stops
          if (call.voicemail)
            this.#send(key, callMessage(entry, call, key, this.#options()?.video));
          this.#render();
          return;
        }
      }
      // Within the tap: the sound of an answered or monitored door may start
      if (key === "answer") this.#hearDoor("call");
      const monitoring = this.#monitor().on;
      if (key === "monitor" && !monitoring) this.#hearDoor("camera");
      if (key === "monitor") {
        // On: with the door's sound. Off: a card that is always live too, until the next call
        this.#monitoring = !monitoring;
        this.#liveStopped = monitoring;
        this.#render();
      } else if (key === "ring") {
        this.#ringMuted = !this.#ringMuted;
        rememberRingMuted(this.#ringMuted);
        this.#render();
      } else if ((key === "answer" || key === "reject" || key === "hang_up") && entry && call) {
        this.#send(key, callMessage(entry, call, key, this.#options()?.video));
      }
    }

    /** Start talking to the door: with the call if one is answered, through its speaker otherwise. */
    async #startTalk() {
      const entry = this.#station?.entry_id;
      const connection = this.#hass?.connection;
      if (this.#microphone || !entry || !this.#hass || !connection) return;
      const texts = textsIn(this.#hass.language);
      const microphone = new Microphone({ connection }, entry, (/** @type {TalkEnd} */ reason) => {
        if (this.#microphone === microphone) this.#microphone = null;
        log("talk", `ended: ${reason}`);
        this.#notify(talkMessage(texts, reason));
        this.#render();
      });
      this.#microphone = microphone;
      this.#render();
      // An iPhone opens the microphone only with the sound in the browser's hands
      playAsMedia(false);
      try {
        await microphone.start();
        if (this.#microphone === microphone) {
          const target =
            microphone.target === "call" ? "with the call" : "through the door's speaker";
          log("talk", `started, ${target}`);
        }
      } catch (err) {
        warn("talk", `could not start: ${/** @type {any} */ (err)?.message ?? err}`);
        if (this.#microphone === microphone) this.#microphone = null;
        this.#notify(talkMessage(texts, /** @type {any} */ (err)?.message ?? "talk_failed"));
        this.#render();
      }
    }

    #stopTalk() {
      const microphone = this.#microphone;
      if (!microphone) return;
      this.#microphone = null;
      if (this.#speaker.context) playAsMedia(true);
      this.#render();
      microphone.stop();
      log("talk", "stopped");
    }

    /** Build the card once: the screen keeps its stream and the keys their presses. */
    #build() {
      const root = this.shadowRoot ?? this.attachShadow({ mode: "open" });
      const style = document.createElement("style");
      style.textContent = STYLE;
      /** @param {string} tag @param {string} className */
      const part = (tag, className) => Object.assign(document.createElement(tag), { className });
      const card = document.createElement("ha-card");
      const screen = part("div", "screen");
      /** @type {Parts} */
      const parts = {
        media: part("div", "media"),
        overlay: part("div", "overlay"),
        name: part("div", "name"),
        state: part("div", "chip"),
        warning: part("div", "warning"),
        keys: part("div", "keys"),
        extra: part("div", "extra"),
        buttons: new Map(),
      };
      parts.overlay.append(parts.name, parts.state);
      screen.append(parts.media, parts.overlay, parts.warning);
      screen.addEventListener("click", () => this.#openCamera());
      card.append(screen, parts.keys);
      root.replaceChildren(style, card);
      for (const name of /** @type {KeyName[]} */ ([
        "answer",
        "hang_up",
        "monitor",
        "talk",
        "ring",
      ])) {
        const button = name === "talk" ? this.#talkKey() : keyElement("key");
        if (name !== "talk") {
          // The key of hang up refuses a call that rings: its name says which it does
          button.addEventListener("click", () =>
            this.#press(/** @type {KeyName} */ (button.dataset.key)),
          );
        }
        button.dataset.key = name;
        parts.buttons.set(name, button);
        parts.keys.append(button);
      }
      // The doors and the shortcuts, on the right of the same row
      parts.keys.append(parts.extra);
      return parts;
    }

    /**
     * Open Home Assistant's dialog of the camera, with its player, from the door's
     * picture; a live screen already plays the door.
     */
    #openCamera() {
      const camera = this.#station?.camera;
      if (!camera || this.#screen().live) return;
      this.dispatchEvent(
        new CustomEvent("hass-more-info", {
          detail: { entityId: camera },
          bubbles: true,
          composed: true,
        }),
      );
    }

    /** The Talk key: held to talk, or pressed once to talk and once to stop. */
    #talkKey() {
      const button = keyElement("key talk");
      const hold = () => (this.#options()?.talk_mode ?? "hold") === "hold";
      button.addEventListener("pointerdown", (event) => {
        if (!hold() || button.disabled) return;
        button.setPointerCapture?.(event.pointerId);
        this.#startTalk();
      });
      for (const end of ["pointerup", "pointercancel"]) {
        button.addEventListener(end, () => hold() && this.#stopTalk());
      }
      button.addEventListener("click", () => {
        if (hold()) return;
        if (this.#microphone) this.#stopTalk();
        else this.#startTalk();
      });
      // The space bar, while the key has the focus: held to talk, as the pointer
      button.addEventListener("keydown", (event) => {
        if (event.key !== " " || event.repeat || !hold()) return;
        event.preventDefault();
        this.#startTalk();
      });
      button.addEventListener("keyup", (event) => {
        if (event.key !== " " || !hold()) return;
        event.preventDefault();
        this.#stopTalk();
      });
      return button;
    }

    #render() {
      if (!this.#config) return;
      const hass = this.#texts;
      const parts = (this.#parts ??= this.#build());
      const station = this.#station;
      if (!hass || !station) {
        parts.name.textContent = "";
        parts.state.textContent = "";
        parts.state.hidden = true;
        parts.warning.textContent = textsIn(hass?.language).no_station;
        parts.warning.hidden = false;
        parts.keys.hidden = true;
        parts.extra.replaceChildren();
        this.#ringer.stop();
        this.#screenLock.hold(false);
        // A door station gone during a call: its video and sound stop with it
        this.#listen(null);
        this.#stopScreen();
        parts.media.replaceChildren();
        return;
      }
      const texts = textsIn(hass.language);
      const state = callStateOf(this.#snapshot);
      const talking = this.#microphone !== null;
      // The call this page answered, forgotten once it is over
      if (state === "idle" && answeredHere(station.entry_id)) {
        rememberAnswered(station.entry_id, null);
      }
      const elsewhere = this.#elsewhere();
      const talkable = talkAllowed(state, this.#snapshot, elsewhere);
      // A talk the state no longer allows stops; one the door ends ends by itself
      if (talking && !talkable) this.#stopTalk();
      parts.keys.hidden = false;
      const options = /** @type {CardConfig} */ (this.#options());
      parts.keys.classList.toggle("no-names", options.show_name === false);
      parts.overlay.hidden = options.show_state === false;
      parts.name.textContent = station.name;
      const label = screenLabel(hass, state, {
        monitoring: this.#monitor().on,
        answeredAt: this.#snapshot?.call?.answered_at,
      });
      parts.state.hidden = label === null;
      parts.state.className = `chip ${label?.tone ?? ""}`.trim();
      parts.state.textContent = label?.text ?? "";
      this.#tick(state === "answered");
      this.#ring(state === "ringing" && !this.#ringMuted);
      // Monitor tapped on keeps the screen awake; a card always live lets it sleep as usual
      this.#screenLock.hold(keepsAwake(state, this.#monitoring, pageAway()));
      const warnings = [];
      if (this.#snapshot && callsHere(this.#snapshot) && !this.#snapshot.registered)
        warnings.push(texts.unregistered);
      const ringHeld = this.#ringer.ringing && this.#ringer.blocked;
      if (ringHeld) warnings.push(texts.tap_for_sound);
      if (ringHeld && !this.#ringHeldTold)
        warn("ring", "the browser holds the ring until a tap on the card");
      this.#ringHeldTold = ringHeld;
      if (elsewhere) warnings.push(texts.answered_elsewhere);
      const screen = this.#screen();
      // The call's sound: heard only where the call was answered (or joined), muted while
      // you talk unless the card talks over it, and not at all out of sight; a browser
      // that allows sound without a new tap plays it at once
      this.#listen(
        state === "answered" && screen.source === "call" && !elsewhere
          ? (this.#snapshot?.call?.id ?? null)
          : null,
      );
      const speakerPlays = this.#speakerPlays(screen);
      this.#speaker.mute(!screen.audible || !speakerPlays);
      if (speakerPlays && this.#speaker.held) this.#speaker.unlock();
      if (screen.audible) this.#checkSound();
      else this.#soundHeld = false;
      if (this.#soundHeld) warnings.push(texts.tap_to_hear);
      parts.warning.textContent = warnings.join(" ");
      parts.warning.hidden = !warnings.length;
      this.#renderScreen(hass, station, screen);
      this.#renderKeys(hass, state, talkable, elsewhere);
      this.#renderExtra(hass, station);
      // A grid of keys: full rows line up, and a last row with fewer keys is centred
      const shown = parts.keys.querySelectorAll(".key:not([hidden])").length;
      const columns = keyColumns(/** @type {CardConfig} */ (this.#options()), shown);
      parts.keys.classList.toggle("columned", columns !== null);
      if (columns !== null) parts.keys.style.setProperty("--columns", String(columns));
    }

    /** @param {boolean} answered Tick every second while a call is answered. */
    #tick(answered) {
      if (answered && !this.#clock) this.#clock = setInterval(() => this.#render(), 1000);
      if (!answered && this.#clock) {
        clearInterval(this.#clock);
        this.#clock = null;
      }
    }

    /** @param {boolean} ring */
    #ring(ring) {
      if (ring) this.#ringer.start();
      else this.#ringer.stop();
    }

    /**
     * @param {Hass} hass
     * @param {Station} station
     * @param {{ live: boolean, audible: boolean, source: "call" | "camera" | null }} screen
     */
    #renderScreen(hass, station, screen) {
      const { media } = /** @type {Parts} */ (this.#parts);
      const camera = station.camera ? hass.states[station.camera] : undefined;
      // The picture opens the camera's dialog (#openCamera)
      media.parentElement?.classList.toggle("openable", Boolean(camera) && !screen.live);
      if (!camera) {
        this.#stopScreen();
        media.replaceChildren();
        return;
      }
      // A failed live video is retried with the next call, not for the page's life
      if (!screen.live) this.#liveFailed.clear();
      // While ringing and in a call the sound comes by SIP, so the video can be decoded
      // here: the door's stream, which every card shares, or the call's own video
      const video = this.#options()?.video ?? "webcodecs";
      const live = this.#liveState();
      const source = liveSourceOf(video, screen, live);
      const choice = videoChoiceOf(video, screen, source, live);
      if (choice !== this.#videoChoice) {
        this.#videoChoice = choice;
        if (choice) log("video", choice);
      }
      if (this.#live && this.#live.source !== source) {
        this.#stopLive();
      }
      if (source && !this.#live && station.entry_id) {
        const live = new LiveVideo(
          hass,
          station.entry_id,
          () => {
            if (this.#live === live) {
              this.#live = null;
              this.#liveFailed.add(source);
              this.#render();
            }
          },
          source,
          (bytes, codec) => this.#speaker.play(bytes, codec),
        );
        this.#live = live;
        // Home Assistant's player, if it played (monitoring before the ring), is let
        // go: the fallback makes a new one rather than keep one out of the page
        this.#stream?.remove();
        this.#stream = null;
        media.replaceChildren(live.canvas);
        live.start();
        return;
      }
      if (this.#live) return;
      if (this.#streamDefined === null) {
        // Once, before any call: the frontend defines its camera stream with its
        // picture cards, and the screen goes live the moment it is there
        this.#streamDefined = false;
        loadCameraStream(station.camera ?? "").then(() => {
          this.#streamDefined = true;
          this.#render();
        });
      }
      if (!screen.live || !this.#streamDefined) {
        // The camera's picture: outside a call, or while the stream loads
        this.#stream?.remove();
        this.#stream = null;
        const picture = camera.attributes.entity_picture;
        let image = media.querySelector("img");
        if (!image) media.replaceChildren((image = document.createElement("img")));
        if (picture && image.getAttribute("src") !== picture) image.src = picture;
        return;
      }
      if (!this.#stream || !this.#stream.isConnected) {
        this.#stream = document.createElement("ha-camera-stream");
        media.replaceChildren(this.#stream);
        this.#lookForPlayer(this.#stream);
      }
      this.#stream.stateObj = camera;
      // During a call the door is heard from the call: the camera would play it twice
      this.#stream.muted = !screen.audible || screen.source !== "camera";
      this.#stream.fitMode = "cover";
    }

    /** Stop the live video; the sound it brought stops with it. */
    #stopLive() {
      if (this.#live?.source === "monitor") this.#speaker.reset();
      this.#live?.stop();
      this.#live = null;
    }

    /** Stop the live video and Home Assistant's player. */
    #stopScreen() {
      this.#stopLive();
      this.#stream?.remove();
      this.#stream = null;
      this.#stopLookingForPlayer();
    }

    /**
     * Tell the console which player Home Assistant's camera stream chose and how long its
     * first picture took, or that none came.
     *
     * @param {any} stream
     */
    #lookForPlayer(stream) {
      this.#stopLookingForPlayer();
      const started = performance.now();
      this.#playerLook = setInterval(() => {
        const waited = performance.now() - started;
        if (this.#stream !== stream) {
          this.#stopLookingForPlayer();
          return;
        }
        const kind = playerKind(stream);
        const video = streamVideo(stream);
        if ((video && video.readyState >= HAVE_CURRENT_DATA) || kind === "MJPEG") {
          log("player", `${kind ?? "a player"}: first picture in ${took(waited)}`);
          // Home Assistant's HLS keeps no G.711: monitoring stays silent, whatever the tap
          const screen = this.#screen();
          if (kind === "HLS" && screen.audible && screen.source === "camera") {
            warn("sound", HLS_SILENT);
          }
          this.#stopLookingForPlayer();
        } else if (waited >= PLAYER_WAIT_MS) {
          warn("player", `no picture in ${took(waited)}${kind ? ` (trying ${kind})` : ""}`);
          this.#stopLookingForPlayer();
        }
      }, PLAYER_LOOK_MS);
    }

    #stopLookingForPlayer() {
      if (this.#playerLook) clearInterval(this.#playerLook);
      this.#playerLook = null;
    }

    /**
     * @param {Hass} hass
     * @param {CallState} state
     * @param {boolean} talkable
     * @param {boolean} elsewhere Whether the call was answered on another device.
     */
    #renderKeys(hass, state, talkable, elsewhere) {
      const { buttons } = /** @type {Parts} */ (this.#parts);
      const hasCall = Boolean(this.#snapshot?.call);
      const keys = deviceKeys({
        state,
        monitoring: this.#monitor().on,
        ringMuted: this.#ringMuted,
        talkable,
        talking: this.#microphone !== null,
        elsewhere,
      });
      keys.forEach((key, index) => {
        const name = /** @type {KeyName} */ (
          ["answer", "hang_up", "monitor", "talk", "ring"][index]
        );
        const button = /** @type {HTMLButtonElement} */ (buttons.get(name));
        const ofCall = index < 2;
        // What the key does now: hang up refuses a call that rings
        if (name !== "talk") button.dataset.key = key.key;
        showKey(button, {
          icon: key.icon,
          name: keyName(hass, key),
          className: `key ${key.tone}${key.active ? " active" : ""}${name === "talk" ? " talk" : ""}`,
          enabled: key.enabled && (!ofCall || (hasCall && this.#busy === null)),
        });
      });
      // The keys the card was set to hide, and those of a call without calls (SIP off)
      const calls = callsHere(this.#snapshot);
      const config = /** @type {CardConfig} */ (this.#options());
      for (const [option, name] of Object.entries(HIDDEN_KEYS)) {
        /** @type {HTMLButtonElement} */ (buttons.get(name)).hidden =
          config[/** @type {keyof typeof HIDDEN_KEYS} */ (option)] === false ||
          (!calls && CALL_ONLY_KEYS.includes(name));
      }
    }

    /**
     * The doors that open and the shortcuts, on the right of the keys.
     *
     * @param {Hass} hass
     * @param {Station} station
     */
    #renderExtra(hass, station) {
      const { extra } = /** @type {Parts} */ (this.#parts);
      // Named as the integration names its buttons, numbered among all the doors
      const count = doorsOf(this.#snapshot).length;
      const entry = station.entry_id;
      const doors = doorKeysOf(this.#snapshot).map((door) => {
        const button = keyElement("key");
        showKey(button, {
          icon: "mdi:key-variant",
          name: doorName(hass, door, count, this.#snapshot),
          className: "key",
          enabled: Boolean(entry) && this.#busy === null,
        });
        button.addEventListener(
          "click",
          () => entry && this.#send(`door_${door}`, openDoorMessage(entry, door)),
        );
        return button;
      });
      const shortcuts = shortcutsOf(/** @type {CardConfig} */ (this.#options())).map((shortcut) => {
        const view = shortcutView(hass, shortcut);
        const button = keyElement("key");
        showKey(button, {
          icon: view.icon,
          name: view.name,
          className: `key${view.active ? " active" : ""}`,
          enabled: view.available,
        });
        button.addEventListener("click", () => {
          const { domain, service, data } = shortcutService(shortcut.entity);
          this.#hass?.callService?.(domain, service, data).catch((/** @type {any} */ err) => {
            this.#notify(err?.message ?? String(err));
          });
        });
        return button;
      });
      const keys = [...doors, ...shortcuts];
      const divider = Object.assign(document.createElement("span"), { className: "divider" });
      extra.replaceChildren(...(keys.length ? [divider, ...keys] : []));
    }

    /**
     * Answer the call a phone's notification names, once it rings here: the panel its
     * Answer button opens asks for it.
     *
     * @param {string} token
     */
    answerOnRing(token) {
      this.#answerToken = token;
      this.#answerIfAsked();
    }

    #answerIfAsked() {
      if (!this.#answerToken) return;
      const next = answerFor(this.#snapshot, this.#answerToken);
      if (next === "wait") return;
      this.#answerToken = null;
      if (next === "answer") this.#press("answer");
    }

    getCardSize() {
      return 7;
    }

    /** @param {Hass} hass */
    static getStubConfig(hass) {
      return stubConfig(hass);
    }

    static async getConfigElement() {
      await loadForms();
      return document.createElement(`${CARD}-editor`);
    }
  }

  /** The editor of the card: the door station, the way to talk, the shortcuts. */
  class IndoorStationCardEditor extends HTMLElement {
    /** @type {CardConfig | undefined} */
    #config;
    /** @type {Hass | undefined} */
    #hass;
    /** @type {any} */
    #form;
    /** The defaults of the chosen door station's cards (its options), once read. */
    /** @type {Partial<CardConfig> | null} */
    #defaults = null;
    /** The entry whose defaults were asked for. */
    /** @type {string | undefined} */
    #defaultsOf;

    /** @param {CardConfig} config */
    setConfig(config) {
      this.#config = config;
      this.#readDefaults();
      this.#render();
    }

    /** @param {Hass} hass */
    set hass(hass) {
      this.#hass = hass;
      this.#readDefaults();
      this.#render();
    }

    /** Ask for the defaults of the chosen door station's cards, when it changes. */
    #readDefaults() {
      if (!this.#hass || !this.#config) return;
      const entry = stationOf(findStations(this.#hass), this.#config)?.entry_id;
      if (entry === this.#defaultsOf) return;
      this.#defaultsOf = entry;
      this.#defaults = null;
      if (!entry || !this.#hass.callWS) return;
      this.#hass
        .callWS({ type: `${PLATFORM}/card_options`, entry_id: entry })
        .then(
          (defaults) => /** @type {Partial<CardConfig>} */ (defaults),
          // Without them the editor still works, as if the door station gave none
          () => ({}),
        )
        .then((defaults) => {
          if (entry !== this.#defaultsOf) return;
          this.#defaults = defaults;
          this.#render();
        });
    }

    #render() {
      if (!this.#hass || !this.#config) return;
      if (!this.#form) {
        this.#form = document.createElement("ha-form");
        this.#form.computeLabel = (/** @type {{ name: string, label?: string }} */ field) =>
          field.label ?? field.name;
        this.#form.addEventListener("value-changed", (/** @type {CustomEvent} */ event) => {
          event.stopPropagation();
          const config = configFromEditor(
            /** @type {CardConfig} */ (this.#config),
            event.detail.value,
            this.#defaults,
          );
          this.dispatchEvent(
            new CustomEvent("config-changed", {
              detail: { config },
              bubbles: true,
              composed: true,
            }),
          );
        });
        this.append(this.#form);
      }
      this.#form.hass = this.#hass;
      this.#form.schema = editorSchema(this.#hass);
      this.#form.data = editorData(this.#config, this.#defaults);
    }
  }

  const PANEL_STYLE = `
    :host { display: block; min-height: 100%; background: var(--primary-background-color); }
    .toolbar { display: flex; align-items: center; gap: 12px; padding: 0 12px;
      height: var(--header-height, 56px); font-size: 20px;
      background: var(--app-header-background-color, var(--primary-color));
      color: var(--app-header-text-color, var(--text-primary-color)); }
    .content { max-width: 640px; margin: 0 auto; padding: 16px; }
  `;

  /**
   * The indoor station panel: a door station's card on a page of its own, out of the
   * sidebar. The phones' notifications open it (?entry=…&call=…, and answer=1 from
   * their Answer button).
   */
  class IndoorStationPanel extends HTMLElement {
    /** @type {Hass | undefined} */
    #hass;
    #narrow = false;
    /** @type {{ card: any, menu: any, title: HTMLElement } | null} */
    #parts = null;
    /** What the card was last set to show and answer, from the address. */
    #applied = "";

    /** @param {Hass} hass */
    set hass(hass) {
      this.#hass = hass;
      this.#render();
    }

    /** @param {boolean} narrow */
    set narrow(narrow) {
      this.#narrow = narrow;
      this.#render();
    }

    /** The address changed: another call may be named. @param {unknown} _route */
    set route(_route) {
      this.#render();
    }

    connectedCallback() {
      this.#render();
    }

    #build() {
      const root = this.attachShadow({ mode: "open" });
      const style = document.createElement("style");
      style.textContent = PANEL_STYLE;
      const toolbar = Object.assign(document.createElement("div"), { className: "toolbar" });
      const menu = document.createElement("ha-menu-button");
      const title = document.createElement("div");
      toolbar.append(menu, title);
      const content = Object.assign(document.createElement("div"), { className: "content" });
      const card = document.createElement(CARD);
      content.append(card);
      root.replaceChildren(style, toolbar, content);
      return { card, menu, title };
    }

    #render() {
      const hass = this.#hass;
      if (!hass || !this.isConnected) return;
      const parts = (this.#parts ??= this.#build());
      const target = panelTarget(window.location.search);
      const stations = findStations(hass);
      const station = stations.find((item) => item.entry_id === target.entry) ?? stations[0];
      const applied = `${station?.device_id}|${target.call}|${target.answer}`;
      if (applied !== this.#applied) {
        this.#applied = applied;
        parts.card.setConfig(
          station
            ? { type: `custom:${CARD}`, device_id: station.device_id }
            : { type: `custom:${CARD}` },
        );
        if (target.answer && target.call) parts.card.answerOnRing(target.call);
      }
      parts.card.hass = hass;
      parts.menu.hass = hass;
      parts.menu.narrow = this.#narrow;
      parts.title.textContent = station?.name ?? "Hikvision Virtual Indoor Station";
    }
  }

  if (!customElements.get(CARD)) {
    log(
      "card",
      `version ${versionOf(import.meta.url)} in ${clientOf(window)}, WebCodecs ${webCodecsAvailable() ? "available" : "unavailable"}`,
    );
  }
  customElements.get(CARD) || customElements.define(CARD, IndoorStationCard);
  customElements.get(PANEL) || customElements.define(PANEL, IndoorStationPanel);
  customElements.get(`${CARD}-editor`) ||
    customElements.define(`${CARD}-editor`, IndoorStationCardEditor);

  // Listed in the card picker, with a preview
  const pickable = /** @type {any} */ (window).customCards ?? [];
  /** @type {any} */ (window).customCards = pickable;
  if (!pickable.some((/** @type {{ type: string }} */ item) => item.type === CARD)) {
    pickable.push({
      type: CARD,
      name: "Hikvision Virtual Indoor Station",
      description: textsIn(document.documentElement.lang || navigator.language).description,
      preview: true,
      documentationURL:
        "https://github.com/webysther/ha-hikvision-virtual-indoor-station#dashboard-and-card",
    });
  }
}
