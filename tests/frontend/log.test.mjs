// Tests of the card's console lines: node --test tests/frontend
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import {
  LOG_LABEL,
  log,
  logLine,
  took,
  versionOf,
  warn,
} from "../../custom_components/hikvision_virtual_indoor_station/frontend/log.js";

describe("logLine", () => {
  it("is the label, styled, then the topic and the message", () => {
    const [text, style, reset] = logLine("video", "WebCodecs, the door's stream");
    assert.equal(text, `%c${LOG_LABEL}%c video: WebCodecs, the door's stream`);
    assert.match(String(style), /background/);
    assert.equal(reset, "");
  });

  it("ends with its details, when there are any", () => {
    const details = { token: "abc" };
    assert.equal(logLine("call", "ringing", details).at(-1), details);
    assert.equal(logLine("call", "ringing").length, 3);
  });
});

describe("log and warn", () => {
  it("tell the console: what the card did, and what failed", (context) => {
    const info = context.mock.method(console, "info", () => {});
    const warning = context.mock.method(console, "warn", () => {});
    log("talk", "started");
    warn("video", "WebCodecs failed");
    assert.deepEqual(info.mock.calls[0].arguments, logLine("talk", "started"));
    assert.deepEqual(warning.mock.calls[0].arguments, logLine("video", "WebCodecs failed"));
  });
});

describe("versionOf", () => {
  it("is the version in the address the integration serves the card from", () => {
    const url = "https://ha.example/hikvision_virtual_indoor_station/frontend/2026.12.1/card.js";
    assert.equal(versionOf(url), "2026.12.1");
  });

  it("is unknown elsewhere", () => {
    assert.equal(versionOf("file:///code/card.js"), "unknown");
    assert.equal(versionOf("https://ha.example/frontend/"), "unknown");
  });
});

describe("took", () => {
  it("counts milliseconds below a second, seconds above", () => {
    assert.equal(took(820.4), "820 ms");
    assert.equal(took(1850), "1.9 s");
    assert.equal(took(30000), "30.0 s");
  });
});
