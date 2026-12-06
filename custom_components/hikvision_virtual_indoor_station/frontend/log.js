// @ts-check
/**
 * The card's account of itself in the browser's console: how it plays the door's video
 * and why, how long the first picture took, what the browser holds until a tap, how the
 * talk and the call go. One line per change, never one per picture: enough to tell from
 * a console (a phone's too, through remote debugging) why the video was slow to start or
 * the door stayed silent.
 *
 * Nothing private goes there, as people paste it into issues: no address, no account,
 * no SIP Call-ID (it may carry the door's address; the call's token stands for it).
 */

/** The label of every line: filter the console by it to see only the card. */
export const LOG_LABEL = "hikvision-indoor-station";
/** The label's look, in the colour of Home Assistant. */
const LABEL_STYLE = "background:#41bdf5;color:#fff;border-radius:3px;padding:0 4px";

/**
 * @typedef {"card" | "station" | "call" | "command" | "video" | "player" | "sound" | "talk" |
 *   "ring"} LogTopic What a line is about.
 */

/**
 * Return the arguments of a console line: the label, styled, then the topic and the message.
 *
 * @param {LogTopic} topic
 * @param {string} message
 * @param {Record<string, unknown>} [details] Shown after the line, unfolded by a click.
 * @returns {unknown[]}
 */
export function logLine(topic, message, details) {
  const line = [`%c${LOG_LABEL}%c ${topic}: ${message}`, LABEL_STYLE, ""];
  return details ? [...line, details] : line;
}

/**
 * Tell what the card did or chose.
 *
 * @param {LogTopic} topic
 * @param {string} message
 * @param {Record<string, unknown>} [details]
 */
export function log(topic, message, details) {
  console.info(...logLine(topic, message, details));
}

/**
 * Tell what failed, and what the card does instead.
 *
 * @param {LogTopic} topic
 * @param {string} message
 * @param {Record<string, unknown>} [details]
 */
export function warn(topic, message, details) {
  console.warn(...logLine(topic, message, details));
}

/**
 * Return the version of the integration from the address of a module of the card: the
 * integration serves them under `/<domain>/frontend/<version>/` (const.FRONTEND_URL).
 *
 * @param {string} moduleUrl `import.meta.url`
 */
export function versionOf(moduleUrl) {
  const parts = new URL(moduleUrl).pathname.split("/");
  const frontend = parts.indexOf("frontend");
  return frontend >= 0 && parts[frontend + 1] ? parts[frontend + 1] : "unknown";
}

/**
 * Return a duration for a person: milliseconds below a second, seconds above.
 *
 * @param {number} ms
 */
export function took(ms) {
  return ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`;
}
