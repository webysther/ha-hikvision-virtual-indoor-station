// Tests of the indoor station card: node --test tests/frontend
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import {
  AUTO,
  CARD,
  CALL_ONLY_KEYS,
  HIDDEN_KEYS,
  SHOW_OPTIONS,
  MAX_COLUMNS,
  MAX_ROWS,
  PANEL,
  RING,
  Ringer,
  ScreenLock,
  answerFor,
  keepsAwake,
  monitoringOf,
  callMessage,
  callStateName,
  callStateOf,
  callsHere,
  checkConfig,
  configFromEditor,
  doorKeysOf,
  doorName,
  deviceKeys,
  doorsOf,
  editorData,
  editorSchema,
  elapsed,
  keyColumns,
  keyName,
  locksOf,
  openDoorMessage,
  panelTarget,
  screenLabel,
  screenOf,
  pageAway,
  soundHeld,
  streamVideo,
  withDefaults,
  shortcutService,
  shortcutView,
  shortcutsOf,
  stubConfig,
  talkAllowed,
  talkMessage,
  liveSocketUrl,
  livePath,
  liveSourceOf,
  VIDEO_CHOICES,
  pictureOf,
  playerKind,
  videoChoiceOf,
  webCodecsAvailable,
} from "../../custom_components/hikvision_virtual_indoor_station/frontend/hikvision-indoor-station-card.js";
import { TEXTS } from "../../custom_components/hikvision_virtual_indoor_station/frontend/hikvision-indoor-station-dashboard.js";
import { STATIONS, homeAssistant } from "./fixtures.mjs";

/** Return a snapshot of a door station, as `subscribe` gives it, with a call in a state. */
const snapshot = (state) => ({
  registered: true,
  doors: [1],
  speaker: true,
  call: state ? { id: "call-1", state, caller: "100", callee: "200", end_reason: null } : null,
});

describe("callsHere", () => {
  it("is false only once the door station tells that its calls are off", () => {
    assert.equal(callsHere(null), true);
    assert.equal(callsHere(snapshot(null)), true);
    assert.equal(callsHere({ ...snapshot(null), sip: true }), true);
    assert.equal(callsHere({ ...snapshot(null), sip: false }), false);
  });

  it("leaves the keys that work without a call", () => {
    const names = Object.values(HIDDEN_KEYS).filter((name) => !CALL_ONLY_KEYS.includes(name));
    assert.deepEqual(names, ["monitor", "talk"]);
  });
});

describe("callStateOf", () => {
  it("follows the latest call, and an ended call leaves the station idle", () => {
    assert.equal(callStateOf(null), "idle");
    assert.equal(callStateOf(snapshot(null)), "idle");
    assert.equal(callStateOf(snapshot("ringing")), "ringing");
    assert.equal(callStateOf(snapshot("answered")), "answered");
    assert.equal(callStateOf(snapshot("ended")), "idle");
  });

  it("is named as the states of the call sensor", () => {
    const hass = homeAssistant(["front"], {
      "component.hikvision_virtual_indoor_station.entity.sensor.call.state.ringing": "Tocando",
    });
    assert.equal(callStateName(hass, "ringing"), "Tocando");
    assert.equal(callStateName(hass, "idle"), "idle");
  });

  it("is said over the screen: live while monitored, timed once answered", () => {
    const hass = {
      ...homeAssistant(["front"], {
        "component.hikvision_virtual_indoor_station.entity.sensor.call.state.idle": "Livre",
        "component.hikvision_virtual_indoor_station.entity.sensor.call.state.answered":
          "Em chamada",
      }),
      language: "pt-BR",
    };
    // An idle line with nobody watching shows no label at all
    assert.equal(screenLabel(hass, "idle"), null);
    // Monitoring shows the door live: the line is idle, the screen is not
    assert.deepEqual(screenLabel(hass, "idle", { monitoring: true }), {
      text: TEXTS["pt-BR"].live,
      tone: "live",
    });
    const answeredAt = "2026-11-26T10:00:00Z";
    const now = Date.parse(answeredAt) + 65_000;
    assert.deepEqual(screenLabel(hass, "answered", { answeredAt, now }), {
      text: "Em chamada 1:05",
      tone: "answered",
    });
  });
});

describe("configuration", () => {
  it("names a device, or none to show the first door station", () => {
    assert.deepEqual(checkConfig({ type: CARD, device_id: "d" }), { type: CARD, device_id: "d" });
    assert.deepEqual(checkConfig({ type: CARD }), { type: CARD });
    assert.throws(() => checkConfig(null));
    assert.throws(() => checkConfig({ type: CARD, device_id: 1 }));
    assert.deepEqual(checkConfig({ type: CARD, show_name: false }), {
      type: CARD,
      show_name: false,
    });
    assert.throws(() => checkConfig({ type: CARD, show_name: "no" }));
    assert.deepEqual(checkConfig({ type: CARD, show_state: false }), {
      type: CARD,
      show_state: false,
    });
    assert.throws(() => checkConfig({ type: CARD, show_state: 0 }));
    assert.deepEqual(checkConfig({ type: CARD, show_ringer: false, columns: 6 }), {
      type: CARD,
      show_ringer: false,
      columns: 6,
    });
    assert.throws(() => checkConfig({ type: CARD, show_talk: "no" }));
    assert.deepEqual(checkConfig({ type: CARD, mute_while_talking: false }), {
      type: CARD,
      mute_while_talking: false,
    });
    assert.throws(() => checkConfig({ type: CARD, mute_while_talking: "no" }));
    assert.deepEqual(checkConfig({ type: CARD, always_live: true }), {
      type: CARD,
      always_live: true,
    });
    assert.throws(() => checkConfig({ type: CARD, always_live: "yes" }));
    for (const columns of [0, 2.5, 13, "4"]) {
      assert.throws(() => checkConfig({ type: CARD, columns }));
    }
    assert.deepEqual(checkConfig({ type: CARD, rows: 2 }), { type: CARD, rows: 2 });
    for (const rows of [0, 1.5, MAX_ROWS + 1, "2"]) {
      assert.throws(() => checkConfig({ type: CARD, rows }));
    }
  });

  it("of a new card is the first door station", () => {
    assert.deepEqual(stubConfig(homeAssistant(["front", "back"])), {
      type: `custom:${CARD}`,
      device_id: STATIONS.back.device,
    });
    assert.deepEqual(stubConfig(homeAssistant([])), { type: `custom:${CARD}` });
  });
});

describe("the screen", () => {
  it("plays live only while it rings, a call is answered or someone monitors", () => {
    assert.deepEqual(screenOf("idle", false), { live: false, audible: false, source: null });
    // The visitor is seen while it rings, and heard once answered: from the call itself
    assert.deepEqual(screenOf("ringing", false), { live: true, audible: false, source: null });
    assert.deepEqual(screenOf("answered", false), { live: true, audible: true, source: "call" });
    // Monitored, the door is heard from the camera
    assert.deepEqual(screenOf("idle", true), { live: true, audible: true, source: "camera" });
  });

  it("is heard only where the call was answered: other devices show it silent", () => {
    assert.deepEqual(screenOf("answered", false, { elsewhere: true }), {
      live: true,
      audible: false,
      source: "call",
    });
    // Answered elsewhere matters only to a call: monitoring is heard
    assert.equal(screenOf("idle", true, { elsewhere: true }).audible, true);
  });

  it("plays live and silent while a card that is always live watches", () => {
    assert.deepEqual(screenOf("idle", false, { watching: true }), {
      live: true,
      audible: false,
      source: null,
    });
    // Out of sight, nothing plays
    assert.equal(screenOf("idle", false, { watching: true, away: true }).live, false);
  });
});

describe("monitoring", () => {
  const off = { on: false, sound: false };
  it("is on, with the door's sound, once Monitor is tapped, and only while idle", () => {
    assert.deepEqual(monitoringOf("idle"), off);
    assert.deepEqual(monitoringOf("idle", { tapped: true }), { on: true, sound: true });
    // A call takes the screen over
    assert.deepEqual(monitoringOf("ringing", { tapped: true }), off);
    assert.deepEqual(monitoringOf("answered", { tapped: true }), off);
  });

  it("is on by itself, silent, on a card that is always live, until tapped off", () => {
    assert.deepEqual(monitoringOf("idle", { alwaysLive: true }), { on: true, sound: false });
    assert.deepEqual(monitoringOf("idle", { alwaysLive: true, stopped: true }), off);
    // Tapped on again, the door is heard too
    assert.deepEqual(monitoringOf("idle", { alwaysLive: true, tapped: true }), {
      on: true,
      sound: true,
    });
    assert.deepEqual(monitoringOf("ringing", { alwaysLive: true }), off);
  });
});

describe("the doors", () => {
  it("are those of the door station, numbered when there are several", () => {
    assert.deepEqual(doorsOf(null), []);
    assert.deepEqual(doorsOf({ ...snapshot(null), doors: [1, 2] }), [1, 2]);
    // The key opens the door: named as the door, without "Open", in the person's language
    const hass = { ...homeAssistant(["front"]), language: "pt-BR" };
    assert.equal(doorName(hass, 1, 1), "Porta");
    assert.equal(doorName(hass, 2, 2), "Porta 2");
    assert.equal(doorName(homeAssistant(["front"]), 2, 2), "Door 2");
    assert.equal(doorName(homeAssistant(["front"]), 1, 1), "Door");
  });

  it("take the name a person gave their button", () => {
    const named = { ...snapshot(null), doors: [1, 2], door_names: { 1: "Gate" } };
    assert.equal(doorName(homeAssistant(["front"]), 1, 2, named), "Gate");
    // The other door keeps the integration's name
    assert.equal(doorName(homeAssistant(["front"]), 2, 2, named), "Door 2");
  });

  it("take the name the door station gives them", () => {
    const named = {
      ...snapshot(null),
      doors: [1, 2],
      door_names: { 1: "Garage door" },
      door_station_names: { 1: "Garage", 2: "Gate" },
    };
    assert.equal(doorName(homeAssistant(["front"]), 2, 2, named), "Gate");
    // The name a person gave its button comes first
    assert.equal(doorName(homeAssistant(["front"]), 1, 2, named), "Garage door");
  });

  it("open only when their output drives a lock", () => {
    assert.deepEqual(locksOf({ ...snapshot(null), doors: [1, 2], locks: [1] }), [1]);
    // A door station that does not say: every door is tried
    assert.deepEqual(locksOf({ ...snapshot(null), doors: [1, 2] }), [1, 2]);
    assert.deepEqual(locksOf(null), []);
    // A door that does not open has no key at all
    assert.deepEqual(doorKeysOf({ ...snapshot(null), doors: [1, 2], locks: [1] }), [1]);
    assert.deepEqual(doorKeysOf({ ...snapshot(null), doors: [1, 2] }), [1, 2]);
    assert.deepEqual(doorKeysOf(null), []);
  });

  it("open with the number of the door", () => {
    assert.deepEqual(openDoorMessage("entry_front", 2), {
      type: "hikvision_virtual_indoor_station/open_door",
      entry_id: "entry_front",
      door: 2,
    });
  });
});

describe("talking", () => {
  it("goes with an answered call, or through the speaker while idle, never while it rings", () => {
    const withSpeaker = snapshot(null);
    assert.equal(talkAllowed("answered", snapshot("answered")), true);
    assert.equal(talkAllowed("idle", withSpeaker), true);
    assert.equal(talkAllowed("idle", { ...withSpeaker, speaker: false }), false);
    assert.equal(talkAllowed("idle", null), false);
    assert.equal(talkAllowed("ringing", snapshot("ringing")), false);
    // A call answered on another device is joined first
    assert.equal(talkAllowed("answered", snapshot("answered"), true), false);
    assert.equal(talkAllowed("idle", withSpeaker, true), true);
  });

  it("mutes the door while you talk, unless the card talks over it", () => {
    assert.equal(screenOf("answered", false, { talking: true }).audible, false);
    assert.equal(screenOf("idle", true, { talking: true }).audible, false);
    const over = { talking: true, muteWhileTalking: false };
    assert.equal(screenOf("answered", false, over).audible, true);
    assert.equal(screenOf("idle", true, over).audible, true);
    assert.equal(screenOf("answered", false, { ...over, elsewhere: true }).audible, false);
  });

  it("shows and plays nothing out of sight: an app in the background goes on running", () => {
    const nothing = { live: false, audible: false, source: null };
    assert.deepEqual(screenOf("answered", false, { away: true }), nothing);
    assert.deepEqual(screenOf("idle", true, { away: true }), nothing);
    assert.deepEqual(screenOf("ringing", false, { away: true }), nothing);
    assert.equal(pageAway(), false);
    const before = globalThis.document;
    globalThis.document = /** @type {any} */ ({ visibilityState: "hidden" });
    try {
      assert.equal(pageAway(), true);
    } finally {
      globalThis.document = before;
    }
  });

  it("has a text in every language for every way a talk can fail or end", () => {
    const reasons = ["talk_https", "talk_unsupported", "talk_denied", "talk_failed"];
    const ends = ["replaced", "device", "unloaded", "call_answered"];
    for (const texts of Object.values(TEXTS)) {
      for (const reason of [...reasons, ...ends]) assert.ok(talkMessage(texts, reason), reason);
    }
    // Nothing to tell: you stopped it, or its call ended, which the card shows
    assert.equal(talkMessage(TEXTS.en, "stopped"), null);
    assert.equal(talkMessage(TEXTS.en, "call_ended"), null);
    assert.equal(talkMessage(TEXTS.en, "something new"), TEXTS.en.talk_failed);
  });

  it("is held by default, or toggled", () => {
    assert.deepEqual(checkConfig({ type: CARD, talk_mode: "toggle" }).talk_mode, "toggle");
    assert.throws(() => checkConfig({ type: CARD, talk_mode: "shout" }));
    for (const video of VIDEO_CHOICES) {
      assert.equal(checkConfig({ type: CARD, video }).video, video);
    }
    assert.throws(() => checkConfig({ type: CARD, video: "hls" }), /webcodecs, player, sip/);
  });
});

describe("the time of a call", () => {
  it("counts minutes and seconds since it was answered", () => {
    const answered = "2026-11-26T10:00:00+00:00";
    assert.equal(elapsed(answered, Date.parse(answered) + 65_000), "1:05");
    assert.equal(elapsed(answered, Date.parse(answered) - 1000), "0:00");
    assert.equal(elapsed(null, Date.now()), null);
  });
});

describe("the ringer", () => {
  /** An AudioContext that records the tones it plays. */
  function audio(state = "running") {
    const played = [];
    const context = {
      state,
      currentTime: 0,
      destination: {},
      resumed: 0,
      closed: 0,
      resume: async () => (context.resumed += 1),
      close: async () => (context.closed += 1),
      createOscillator: () => ({
        frequency: {},
        connect: (gain) => gain,
        start: () => {},
        stop: () => {},
      }),
      createGain: () => ({
        gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} },
        connect: () => {},
      }),
    };
    const create = context.createOscillator;
    context.createOscillator = () => {
      const oscillator = create();
      played.push(oscillator.frequency);
      return oscillator;
    };
    return { context, played };
  }

  it("rings its tones until stopped", () => {
    const { context, played } = audio();
    const ringer = new Ringer(() => context);
    ringer.start();
    ringer.start(); // once
    assert.equal(ringer.ringing, true);
    assert.equal(played.length, RING.tones.length);
    assert.deepEqual(
      played.map((frequency) => frequency.value),
      RING.tones,
    );
    ringer.stop();
    assert.equal(ringer.ringing, false);
    ringer.close();
    assert.equal(context.closed, 1);
  });

  it("is blocked until the page is tapped, and plays nothing meanwhile", () => {
    const { context, played } = audio("suspended");
    const ringer = new Ringer(() => context);
    ringer.start();
    assert.equal(ringer.blocked, true);
    assert.equal(played.length, 0);
    ringer.resume();
    assert.ok(context.resumed >= 2);
    ringer.stop();
  });
});

describe("the shortcuts", () => {
  const hass = {
    ...homeAssistant(["front"]),
    states: {
      "light.porch": { state: "on", attributes: { friendly_name: "Porch" } },
      "scene.welcome": {
        state: "unknown",
        attributes: { friendly_name: "Welcome", icon: "mdi:hand-wave" },
      },
      "lock.gate": { state: "unavailable", attributes: { friendly_name: "Gate" } },
    },
  };

  it("are entities, or entities with their own name and icon", () => {
    const config = checkConfig({
      type: CARD,
      shortcuts: ["light.porch", { entity: "scene.welcome", name: "Hello" }],
    });
    assert.deepEqual(shortcutsOf(config), [
      { entity: "light.porch" },
      { entity: "scene.welcome", name: "Hello" },
    ]);
    assert.deepEqual(shortcutsOf({ type: CARD }), []);
    assert.throws(() => checkConfig({ type: CARD, shortcuts: "light.porch" }));
    assert.throws(() => checkConfig({ type: CARD, shortcuts: [{ name: "No entity" }] }));
  });

  it("press buttons, turn scenes and scripts on, trigger automations, toggle the rest", () => {
    assert.deepEqual(shortcutService("button.bell"), {
      domain: "button",
      service: "press",
      data: { entity_id: "button.bell" },
    });
    assert.equal(shortcutService("scene.welcome").service, "turn_on");
    assert.equal(shortcutService("script.porch").service, "turn_on");
    assert.equal(shortcutService("automation.night").service, "trigger");
    assert.deepEqual(
      [shortcutService("light.porch").domain, shortcutService("light.porch").service],
      ["homeassistant", "toggle"],
    );
  });

  it("show the name and icon of their entity, and whether it is on", () => {
    assert.deepEqual(shortcutView(hass, { entity: "light.porch" }), {
      name: "Porch",
      icon: "mdi:lightbulb",
      active: true,
      available: true,
    });
    const scene = shortcutView(hass, { entity: "scene.welcome", name: "Hello" });
    assert.equal(scene.name, "Hello");
    assert.equal(scene.icon, "mdi:hand-wave");
    assert.equal(scene.active, false);
    assert.equal(shortcutView(hass, { entity: "lock.gate" }).available, false);
    assert.equal(shortcutView(hass, { entity: "switch.gone" }).available, false);
    assert.equal(shortcutView(hass, { entity: "switch.gone" }).name, "switch.gone");
  });
});

describe("the defaults of a door station's cards", () => {
  it("fill what the card does not set", () => {
    const defaults = { talk_mode: "toggle", video: "sip", show_name: false, rows: 2 };
    assert.deepEqual(withDefaults({ type: CARD, video: "player" }, defaults), {
      type: CARD,
      talk_mode: "toggle",
      video: "player",
      show_name: false,
      rows: 2,
    });
    // The layout is taken whole: a card laid out by columns keeps its columns alone
    assert.deepEqual(withDefaults({ type: CARD, columns: 3 }, { columns: 5, rows: 2 }), {
      type: CARD,
      columns: 3,
    });
    assert.deepEqual(withDefaults({ type: CARD }, { columns: 5 }), { type: CARD, columns: 5 });
    // A card set to the automatic layout keeps it
    const automatic = { type: CARD, columns: AUTO };
    assert.deepEqual(withDefaults(automatic, { rows: 2 }), automatic);
    assert.equal(keyColumns(automatic, 6), null);
    // None, or defaults that are not a card's configuration, change nothing
    const card = { type: CARD, device_id: "d" };
    assert.equal(withDefaults(card, null), card);
    assert.equal(withDefaults(card, undefined), card);
    assert.equal(withDefaults(card, { talk_mode: "shout" }), card);
    // An empty list of shortcuts is the card's own
    assert.deepEqual(withDefaults({ type: CARD, shortcuts: [] }, { shortcuts: ["light.porch"] }), {
      type: CARD,
      shortcuts: [],
    });
  });

  it("accept the automatic layout in a card's configuration", () => {
    assert.deepEqual(checkConfig({ type: CARD, columns: AUTO }), { type: CARD, columns: AUTO });
    assert.deepEqual(checkConfig({ type: CARD, rows: AUTO }), { type: CARD, rows: AUTO });
    assert.throws(() => checkConfig({ type: CARD, rows: "many" }), /rows must be auto/);
  });
});

describe("the editor", () => {
  it("edits the door station, the way to talk and the shortcuts", () => {
    const config = {
      type: `custom:${CARD}`,
      device_id: "device_front",
      shortcuts: ["light.porch", { entity: "scene.welcome", name: "Hello" }],
    };
    assert.deepEqual(editorData(config), {
      device_id: "device_front",
      talk_mode: "hold",
      video: "webcodecs",
      behaviour: ["mute_while_talking"],
      shortcuts: ["light.porch", "scene.welcome"],
      show: [...SHOW_OPTIONS],
      columns: AUTO,
      rows: AUTO,
    });
    // The names given in YAML stay; the default way to talk is left out
    assert.deepEqual(
      configFromEditor(config, {
        device_id: "device_back",
        talk_mode: "hold",
        shortcuts: ["scene.welcome", "switch.fan"],
      }),
      {
        type: `custom:${CARD}`,
        device_id: "device_back",
        shortcuts: [{ entity: "scene.welcome", name: "Hello" }, "switch.fan"],
      },
    );
    assert.deepEqual(configFromEditor({ type: CARD }, { talk_mode: "toggle", shortcuts: [] }), {
      type: CARD,
      talk_mode: "toggle",
    });
    // Each part is shown unless unchecked, as in Home Assistant's cards: the names under
    // the keys, the band on the screen (the door station's name and the state of the call)
    /** @param {string[]} hidden */
    const shown = (...hidden) => SHOW_OPTIONS.filter((option) => !hidden.includes(option));
    assert.deepEqual(configFromEditor({ type: CARD }, { show: shown("show_name") }), {
      type: CARD,
      show_name: false,
    });
    assert.deepEqual(configFromEditor({ type: CARD }, { show: shown() }), { type: CARD });
    assert.deepEqual(editorData({ type: CARD, show_name: false }).show, shown("show_name"));
    assert.deepEqual(configFromEditor({ type: CARD }, { show: shown("show_state") }), {
      type: CARD,
      show_state: false,
    });
    assert.deepEqual(editorData({ type: CARD, show_state: false }).show, shown("show_state"));
    // Talking mutes the door unless unchecked; the card is live only on demand unless
    // checked to be always live
    assert.deepEqual(configFromEditor({ type: CARD }, { behaviour: [] }), {
      type: CARD,
      mute_while_talking: false,
    });
    assert.deepEqual(configFromEditor({ type: CARD }, { behaviour: ["mute_while_talking"] }), {
      type: CARD,
    });
    assert.deepEqual(
      configFromEditor({ type: CARD }, { behaviour: ["mute_while_talking", "always_live"] }),
      { type: CARD, always_live: true },
    );
    assert.deepEqual(editorData({ type: CARD, mute_while_talking: false }).behaviour, []);
    assert.deepEqual(editorData({ type: CARD, always_live: true }).behaviour, [
      "mute_while_talking",
      "always_live",
    ]);
    assert.deepEqual(editorData({ type: CARD }, { always_live: true }).behaviour, [
      "mute_while_talking",
      "always_live",
    ]);
    // The keys that can be hidden, and how many keys a row takes, chosen from a list
    assert.deepEqual(
      configFromEditor(
        { type: CARD },
        {
          show: shown("show_monitor", "show_talk", "show_ringer"),
          columns: "4",
          rows: AUTO,
        },
      ),
      { type: CARD, show_monitor: false, show_talk: false, show_ringer: false, columns: 4 },
    );
    // Answer, and Hang up (Reject while it rings), for a card that only opens and talks
    assert.deepEqual(
      configFromEditor({ type: CARD }, { show: shown("show_answer", "show_hang_up") }),
      { type: CARD, show_answer: false, show_hang_up: false },
    );
    assert.deepEqual(HIDDEN_KEYS, {
      show_answer: "answer",
      show_hang_up: "hang_up",
      show_monitor: "monitor",
      show_talk: "talk",
      show_ringer: "ring",
    });
    assert.equal(editorData({ type: CARD, columns: 4 }).columns, "4");
    assert.equal(editorData({ type: CARD }).columns, AUTO);
    assert.equal(editorData({ type: CARD }).rows, AUTO);
    assert.deepEqual(configFromEditor({ type: CARD }, { columns: AUTO, rows: AUTO }), {
      type: CARD,
    });
  });

  it("lays the keys out by columns or by rows, the one just chosen winning", () => {
    const byColumns = { type: CARD, columns: 3 };
    // Rows chosen on a card laid out by columns
    assert.deepEqual(configFromEditor(byColumns, { columns: "3", rows: "2" }), {
      type: CARD,
      rows: 2,
    });
    // Columns chosen on a card laid out by rows
    const byRows = { type: CARD, rows: 2 };
    assert.deepEqual(configFromEditor(byRows, { columns: "4", rows: "2" }), {
      type: CARD,
      columns: 4,
    });
    assert.deepEqual(configFromEditor(byRows, { columns: AUTO, rows: "2" }), byRows);
    assert.equal(editorData(byRows).rows, "2");
  });

  it("shows and leaves out what the door station's defaults say", () => {
    const defaults = {
      talk_mode: "toggle",
      show_answer: false,
      shortcuts: ["light.porch"],
      columns: 4,
    };
    // A card without a configuration of its own shows them
    const data = editorData({ type: CARD }, defaults);
    assert.equal(data.talk_mode, "toggle");
    assert.equal(data.show.includes("show_answer"), false);
    assert.deepEqual(data.shortcuts, ["light.porch"]);
    assert.equal(data.columns, "4");
    // and keeps none of them when saved untouched
    assert.deepEqual(configFromEditor({ type: CARD }, data, defaults), { type: CARD });
    // What differs from them is written, the built-in defaults included
    assert.deepEqual(
      configFromEditor(
        { type: CARD },
        {
          ...data,
          talk_mode: "hold",
          show: [...SHOW_OPTIONS],
          shortcuts: [],
          columns: AUTO,
        },
        defaults,
      ),
      {
        type: CARD,
        talk_mode: "hold",
        show_answer: true,
        shortcuts: [],
        columns: AUTO,
      },
    );
    // A shortcut named in YAML is the card's own, even among the defaults' entities
    assert.deepEqual(
      configFromEditor(
        { type: CARD, shortcuts: [{ entity: "light.porch", name: "Porch" }] },
        data,
        defaults,
      ),
      { type: CARD, shortcuts: [{ entity: "light.porch", name: "Porch" }] },
    );
    // A layout the defaults set, chosen by rows instead
    assert.deepEqual(configFromEditor({ type: CARD }, { ...data, rows: "2" }, defaults), {
      type: CARD,
      rows: 2,
    });
  });

  it("chooses the video, leaving out the default", () => {
    assert.deepEqual(configFromEditor({ type: CARD }, { video: "sip" }), {
      type: CARD,
      video: "sip",
    });
    assert.deepEqual(configFromEditor({ type: CARD }, { video: "webcodecs" }), { type: CARD });
    const field = editorSchema({ ...homeAssistant(["front"]), language: "pt-BR" }).find(
      (item) => item.name === "video",
    );
    assert.deepEqual(
      field.selector.select.options.map((option) => option.value),
      [...VIDEO_CHOICES],
    );
    assert.ok(field.selector.select.options.every((option) => option.label));
  });

  it("answers with the call's video only for the sip video", () => {
    const call = { id: "call-1", state: "ringing", caller: null, callee: null, end_reason: null };
    const answer = callMessage("e", call, "answer", "sip");
    assert.deepEqual(answer, {
      type: "hikvision_virtual_indoor_station/call",
      entry_id: "e",
      call_id: "call-1",
      action: "answer",
      video: true,
    });
    assert.equal("video" in callMessage("e", call, "answer"), false);
    assert.equal("video" in callMessage("e", call, "reject", "sip"), false);
  });

  it("offers only the door stations of the integration, in the language of the user", () => {
    const schema = editorSchema({ ...homeAssistant(["front"]), language: "pt-BR" });
    assert.deepEqual(
      schema.map((field) => field.name),
      ["device_id", "talk_mode", "video", "behaviour", "shortcuts", "show", ""],
    );
    // The layout of the keys, side by side: Automatic first, then the numbers
    const layout = schema.at(-1);
    assert.equal(layout.type, "grid");
    assert.deepEqual(
      layout.schema.map((field) => [field.name, field.label]),
      [
        ["columns", "Colunas"],
        ["rows", "Linhas"],
      ],
    );
    const [columns, rows] = layout.schema.map((field) =>
      field.selector.select.options.map((option) => option.value),
    );
    assert.deepEqual(columns.slice(0, 3), [AUTO, "2", "3"]);
    assert.equal(columns.at(-1), String(MAX_COLUMNS));
    assert.deepEqual(rows, [AUTO, "1", "2", "3", "4"]);
    assert.equal(layout.schema[0].selector.select.options[0].label, "Automático");
    // How the card behaves and what it shows: lists of checkboxes, each option's text
    assert.equal(schema[3].label, "Comportamento");
    assert.deepEqual(schema[3].selector, {
      select: {
        multiple: true,
        mode: "list",
        options: [
          { value: "mute_while_talking", label: "Silenciar o porteiro enquanto você fala" },
          { value: "always_live", label: "Sempre ao vivo (Monitorar ligado em repouso)" },
        ],
      },
    });
    assert.equal(schema[5].label, "Mostrar");
    assert.equal(schema[5].selector.select.multiple, true);
    assert.deepEqual(
      schema[5].selector.select.options.map((option) => [option.value, option.label]),
      [
        ["show_name", "Nome"],
        ["show_state", "Estado"],
        ["show_answer", "Tecla Atender"],
        ["show_hang_up", "Tecla Desligar / Recusar"],
        ["show_monitor", "Tecla Monitorar"],
        ["show_talk", "Tecla Falar"],
        ["show_ringer", "Tecla da campainha"],
      ],
    );
    assert.deepEqual(schema[0].selector.device.filter, {
      integration: "hikvision_virtual_indoor_station",
    });
    assert.equal(schema[0].label, "Porteiro");
    assert.deepEqual(
      schema[1].selector.select.options.map((option) => option.value),
      ["hold", "toggle"],
    );
  });
});

describe("the keys under the screen", () => {
  it("take as many columns as asked, or as fill the rows asked for", () => {
    assert.equal(keyColumns({ type: CARD }, 6), null);
    assert.equal(keyColumns({ type: CARD, columns: 4 }, 6), 4);
    // No more columns than keys
    assert.equal(keyColumns({ type: CARD, columns: 8 }, 6), 6);
    assert.equal(keyColumns({ type: CARD, rows: 2 }, 7), 4);
    assert.equal(keyColumns({ type: CARD, rows: 3 }, 6), 2);
    assert.equal(keyColumns({ type: CARD, columns: 3, rows: 3 }, 6), 3);
    assert.equal(keyColumns({ type: CARD, rows: 2 }, 0), null);
  });

  const keys = (now) => deviceKeys(now).map((key) => [key.key, key.enabled]);

  it("are always the same, lit when the state allows them", () => {
    assert.deepEqual(keys({ state: "idle" }), [
      ["answer", false],
      ["hang_up", false],
      ["monitor", true],
      ["talk", false],
      ["ring", true],
    ]);
    // Hang up refuses a call that rings
    assert.deepEqual(keys({ state: "ringing" }).slice(0, 3), [
      ["answer", true],
      ["reject", true],
      ["monitor", false],
    ]);
    assert.deepEqual(keys({ state: "answered", talkable: true }).slice(0, 4), [
      ["answer", false],
      ["hang_up", true],
      ["monitor", false],
      ["talk", true],
    ]);
    // Answered on another device: Answer joins the call here, and hanging up still ends it
    assert.deepEqual(keys({ state: "answered", elsewhere: true }).slice(0, 4), [
      ["answer", true],
      ["hang_up", true],
      ["monitor", false],
      ["talk", false],
    ]);
  });

  it("answer in green, hang up in red", () => {
    const [answer, hangUp, monitor] = deviceKeys({ state: "ringing" });
    assert.equal(answer.tone, "accept");
    assert.equal(hangUp.tone, "decline");
    assert.equal(monitor.tone, "plain");
  });

  it("show what is on: the monitoring, the talk, the muted ringer", () => {
    const [, , monitor, talk, ring] = deviceKeys({
      state: "idle",
      monitoring: true,
      talking: true,
      ringMuted: true,
    });
    assert.deepEqual([monitor.active, monitor.icon], [true, "mdi:video-off-outline"]);
    assert.deepEqual([talk.active, talk.icon], [true, "mdi:microphone"]);
    assert.deepEqual([ring.active, ring.icon], [true, "mdi:bell-off"]);
  });

  it("are named as the integration's buttons, and by the texts of the card", () => {
    const hass = {
      ...homeAssistant(["front"], {
        "component.hikvision_virtual_indoor_station.entity.button.answer.name": "Atender",
        "component.hikvision_virtual_indoor_station.entity.button.reject.name": "Recusar",
      }),
      language: "pt-BR",
    };
    const [answer, reject, monitor, talk, ring] = deviceKeys({ state: "ringing" });
    assert.equal(keyName(hass, answer), "Atender");
    assert.equal(keyName(hass, reject), "Recusar");
    assert.equal(keyName(hass, monitor), "Monitorar");
    assert.equal(keyName(hass, talk), "Falar");
    assert.equal(keyName(hass, ring), "Silenciar campainha");
    const on = deviceKeys({ state: "idle", monitoring: true, talking: true, ringMuted: true });
    assert.deepEqual(
      on.slice(2).map((key) => keyName(hass, key)),
      ["Parar", "Falando…", "Campainha"],
    );
    // Before the texts are loaded
    assert.equal(
      keyName(homeAssistant(["front"]), deviceKeys({ state: "answered" })[1]),
      "hang_up",
    );
  });
});

describe("the panel the phones open", () => {
  it("is named as the integration registers it", () => {
    assert.equal(PANEL, "hikvision-indoor-station-panel");
  });

  it("reads the door station, the call and whether to answer from its address", () => {
    assert.deepEqual(panelTarget("?entry=e1&call=abc&answer=1"), {
      entry: "e1",
      call: "abc",
      answer: true,
    });
    assert.deepEqual(panelTarget(""), { entry: null, call: null, answer: false });
    assert.equal(panelTarget("?entry=e1&call=abc&answer=yes").answer, false);
  });

  it("answers the named call while it rings, and only that one", () => {
    const named = (state) => ({
      ...snapshot(state),
      call: { ...snapshot(state).call, token: "t1" },
    });
    assert.equal(answerFor(null, "t1"), "wait");
    assert.equal(answerFor(snapshot(null), "t1"), "wait");
    // Another call: the named one may still come
    assert.equal(answerFor(snapshot("ringing"), "t1"), "wait");
    assert.equal(answerFor(named("ringing"), "t1"), "answer");
    // Answered elsewhere, or over: nothing to answer
    assert.equal(answerFor(named("answered"), "t1"), "forget");
    assert.equal(answerFor(named("ended"), "t1"), "forget");
  });
});

describe("the door's sound on phones", () => {
  it("is held when the browser keeps the video muted or paused", () => {
    const playing = { muted: false, paused: false, readyState: 4 };
    assert.equal(soundHeld(playing, true), false);
    // Answered from a notification: the browser kept it muted, or paused it
    assert.equal(soundHeld({ ...playing, muted: true }, true), true);
    assert.equal(soundHeld({ ...playing, paused: true }, true), true);
    // Not while it loads, nor when the door should not be heard
    assert.equal(soundHeld({ muted: true, paused: true, readyState: 0 }, true), false);
    assert.equal(soundHeld({ ...playing, muted: true }, false), false);
    assert.equal(soundHeld(null, true), false);
  });
});

describe("the live video", () => {
  it("is drawn with WebCodecs only where a worker can draw it", () => {
    assert.equal(webCodecsAvailable(), false);
    const parts = {
      VideoDecoder: class {},
      EncodedVideoChunk: class {},
      Worker: class {},
      HTMLCanvasElement: class {},
    };
    Object.assign(globalThis, parts);
    try {
      assert.equal(webCodecsAvailable(), false);
      globalThis.HTMLCanvasElement.prototype.transferControlToOffscreen = () => null;
      assert.equal(webCodecsAvailable(), true);
    } finally {
      for (const name of Object.keys(parts)) delete globalThis[name];
    }
  });

  it("is reached on Home Assistant's address, by its signed path", () => {
    assert.equal(
      liveSocketUrl("https://ha.example:8123", "/api/x/live/e?authSig=s"),
      "wss://ha.example:8123/api/x/live/e?authSig=s",
    );
    assert.equal(liveSocketUrl("http://192.0.2.10:8123/", "/api/x"), "ws://192.0.2.10:8123/api/x");
  });

  it("is the door's stream, or the video of the answered call", () => {
    assert.equal(livePath("e"), "/api/hikvision_virtual_indoor_station/live/e");
    assert.equal(livePath("e", "call"), "/api/hikvision_virtual_indoor_station/live/e?source=call");
    assert.equal(livePath("e", "monitor"), "/api/hikvision_virtual_indoor_station/live/e?sound=1");
  });

  it("follows the card's video, falling back to the stream, then to the player", () => {
    const none = new Set();
    const ringing = { live: true, source: null };
    const answered = { live: true, source: "call" };
    const monitoring = { live: true, source: "camera" };
    const idle = { live: false, source: null };
    const state = { webCodecs: true, callVideo: true, failed: none };
    // webcodecs: the stream while ringing and in a call
    assert.equal(liveSourceOf("webcodecs", ringing, state), "stream");
    assert.equal(liveSourceOf("webcodecs", answered, state), "stream");
    // Monitoring decodes the stream with its sound; an idle door station shows its picture
    assert.equal(liveSourceOf("webcodecs", monitoring, state), "monitor");
    assert.equal(liveSourceOf("sip", monitoring, state), "monitor");
    assert.equal(liveSourceOf("player", monitoring, state), "monitor");
    assert.equal(liveSourceOf("player", ringing, state), null);
    assert.equal(liveSourceOf("player", answered, state), null);
    assert.equal(liveSourceOf("webcodecs", monitoring, { ...state, webCodecs: false }), null);
    assert.equal(
      liveSourceOf("webcodecs", monitoring, { ...state, failed: new Set(["monitor"]) }),
      null,
    );
    assert.equal(liveSourceOf("webcodecs", idle, state), null);
    // player: always the player; nor without WebCodecs
    assert.equal(liveSourceOf("player", ringing, state), null);
    assert.equal(liveSourceOf("webcodecs", ringing, { ...state, webCodecs: false }), null);
    // sip: the stream while ringing, the call's video once answered with it
    assert.equal(liveSourceOf("sip", ringing, state), "stream");
    assert.equal(liveSourceOf("sip", answered, state), "call");
    assert.equal(liveSourceOf("sip", answered, { ...state, callVideo: false }), "stream");
    // A failed source falls back: the call's video to the stream, the stream to the player
    assert.equal(liveSourceOf("sip", answered, { ...state, failed: new Set(["call"]) }), "stream");
    assert.equal(
      liveSourceOf("sip", answered, { ...state, failed: new Set(["call", "stream"]) }),
      null,
    );
    assert.equal(
      liveSourceOf("webcodecs", ringing, { ...state, failed: new Set(["stream"]) }),
      null,
    );
  });

  it("tells the console how the screen shows the door, and why", () => {
    const none = new Set();
    const ringing = { live: true, source: null };
    const answered = { live: true, source: "call" };
    const monitoring = { live: true, source: "camera" };
    const state = { webCodecs: true, callVideo: true, failed: none };
    const choice = (video, screen, live = state) =>
      videoChoiceOf(video, screen, liveSourceOf(video, screen, live), live);
    assert.equal(choice("webcodecs", { live: false, source: null }), null);
    assert.equal(choice("webcodecs", ringing), "WebCodecs, the door's stream");
    assert.equal(choice("sip", answered), "WebCodecs, the video of the call");
    assert.equal(
      choice("sip", answered, { ...state, callVideo: false }),
      "WebCodecs, the door's stream (the call brought no video)",
    );
    assert.equal(
      choice("sip", answered, { ...state, failed: new Set(["call"]) }),
      "WebCodecs, the door's stream (the video of the call failed)",
    );
    assert.equal(choice("webcodecs", monitoring), "WebCodecs, the door's stream with its sound");
    assert.equal(
      choice("webcodecs", monitoring, { ...state, failed: new Set(["monitor"]) }),
      "Home Assistant's player (WebCodecs failed in this call)",
    );
    assert.equal(choice("player", ringing), "Home Assistant's player (video: player)");
    assert.equal(choice("player", monitoring), "WebCodecs, the door's stream with its sound");
    assert.equal(
      choice("player", monitoring, { ...state, failed: new Set(["monitor"]) }),
      "Home Assistant's player (WebCodecs failed in this call)",
    );
    assert.equal(
      choice("player", monitoring, { ...state, webCodecs: false }),
      "Home Assistant's player (this browser has no WebCodecs)",
    );
    assert.equal(
      choice("webcodecs", ringing, { ...state, webCodecs: false }),
      "Home Assistant's player (this browser has no WebCodecs)",
    );
    assert.equal(
      choice("webcodecs", ringing, { ...state, failed: new Set(["stream"]) }),
      "Home Assistant's player (WebCodecs failed in this call)",
    );
    assert.equal(
      videoChoiceOf("webcodecs", ringing, null, state),
      "Home Assistant's player (no live source)",
    );
  });

  it("names the player Home Assistant's camera stream shows", () => {
    const player = (localName, hidden = false) => ({
      localName,
      classList: { contains: (name) => hidden && name === "hidden" },
    });
    const stream = (...children) => ({ shadowRoot: { children } });
    assert.equal(playerKind(null), null);
    assert.equal(playerKind({ shadowRoot: null }), null);
    assert.equal(playerKind(stream(player("img"))), null);
    assert.equal(
      playerKind(stream(player("ha-hls-player", true), player("ha-web-rtc-player"))),
      "WebRTC",
    );
    assert.equal(
      playerKind(stream(player("ha-hls-player"), player("ha-web-rtc-player", true))),
      "HLS",
    );
    assert.equal(playerKind(stream(player("ha-mjpeg-player"))), "MJPEG");
  });

  it("comes as binary pictures: key or not, their time, the picture", () => {
    const message = new Uint8Array([1, 0, 0, 0, 0, 0, 0, 0x82, 0x35, 0, 0, 0, 1, 0x65]);
    const picture = pictureOf(message.buffer);
    assert.equal(picture.keyframe, true);
    assert.equal(picture.timestamp, 33_333);
    assert.deepEqual(new Uint8Array(picture.data), new Uint8Array([0, 0, 0, 1, 0x65]));
    assert.equal(picture.sound, false);
    message[0] = 0;
    assert.equal(pictureOf(message.buffer).keyframe, false);
    // The door's sound comes flagged on the same socket
    message[0] = 2;
    assert.equal(pictureOf(message.buffer).sound, true);
  });

  it("uses the camera stream's own video, else finds it", () => {
    const video = { localName: "video" };
    assert.equal(streamVideo(/** @type {any} */ ({ videoElement: video })), video);
    assert.equal(streamVideo(null), null);
  });
});

describe("the screen kept awake", () => {
  it("while the door rings, a call lasts or someone monitors, never out of sight", () => {
    assert.equal(keepsAwake("idle", false, false), false);
    assert.equal(keepsAwake("idle", true, false), true);
    assert.equal(keepsAwake("ringing", false, false), true);
    assert.equal(keepsAwake("answered", false, false), true);
    assert.equal(keepsAwake("answered", false, true), false);
    assert.equal(keepsAwake("idle", true, true), false);
  });

  /** A browser's wake lock: its requests, and whether it refuses them. */
  function wakeLock(refuse = false) {
    const lock = {
      requests: 0,
      /** @type {{ released: boolean, release(): Promise<void> }[]} */
      sentinels: [],
      async request() {
        lock.requests += 1;
        if (refuse) throw Object.assign(new Error("refused"), { name: "NotAllowedError" });
        const sentinel = {
          released: false,
          async release() {
            sentinel.released = true;
          },
        };
        lock.sentinels.push(sentinel);
        return sentinel;
      },
    };
    return lock;
  }
  const settle = () => new Promise((resolve) => setTimeout(resolve, 0));

  it("asks once, lets go, and asks again once the browser let it go", async () => {
    const api = wakeLock();
    const screen = new ScreenLock(api);
    screen.hold(true);
    screen.hold(true);
    await settle();
    assert.equal(api.requests, 1);
    assert.equal(screen.held, true);
    screen.hold(true);
    assert.equal(api.requests, 1);
    // Out of sight, the browser releases it: back in sight, the card asks again
    api.sentinels[0].released = true;
    assert.equal(screen.held, false);
    screen.hold(true);
    await settle();
    assert.equal(api.requests, 2);
    screen.hold(false);
    await settle();
    assert.equal(api.sentinels[1].released, true);
    assert.equal(screen.held, false);
  });

  it("lets go of a lock granted once no longer wanted", async () => {
    const api = wakeLock();
    const screen = new ScreenLock(api);
    screen.hold(true);
    screen.hold(false);
    await settle();
    assert.equal(api.sentinels[0].released, true);
    assert.equal(screen.held, false);
  });

  it("does not ask again a browser that refused, until wanted anew", async () => {
    const api = wakeLock(true);
    const screen = new ScreenLock(api);
    screen.hold(true);
    await settle();
    screen.hold(true);
    await settle();
    assert.equal(api.requests, 1);
    screen.hold(false);
    screen.hold(true);
    await settle();
    assert.equal(api.requests, 2);
  });

  it("does nothing without the API (a page without HTTPS)", () => {
    const screen = new ScreenLock(undefined);
    screen.hold(true);
    assert.equal(screen.held, false);
    screen.hold(false);
  });
});
