// @ts-check
/** Decode and draw a live H.264 stream away from Home Assistant's main thread. */

/** @type {OffscreenCanvas | null} */
let canvas = null;
/** @type {OffscreenCanvasRenderingContext2D | null} */
let context = null;
/** @type {VideoDecoder | null} */
let decoder = null;
let failed = false;

/** @param {unknown} error */
function fail(error) {
  if (failed) return;
  failed = true;
  decoder?.close();
  decoder = null;
  self.postMessage({ type: "error", message: String(error) });
}

/** @param {VideoFrame} frame */
function draw(frame) {
  if (!canvas || !context) {
    frame.close();
    return;
  }
  if (canvas.width !== frame.displayWidth || canvas.height !== frame.displayHeight) {
    canvas.width = frame.displayWidth;
    canvas.height = frame.displayHeight;
  }
  context.drawImage(frame, 0, 0, canvas.width, canvas.height);
  frame.close();
}

/** @param {string} codec */
function configure(codec) {
  decoder?.close();
  decoder = new VideoDecoder({ output: draw, error: fail });
  try {
    decoder.configure({ codec, optimizeForLatency: true });
  } catch (error) {
    fail(error);
  }
}

self.onmessage = ({ data }) => {
  if (data.type === "canvas") {
    canvas = data.canvas;
    context = canvas.getContext("2d");
    if (!context) fail("The browser cannot draw video frames");
  } else if (data.type === "config") {
    configure(data.codec);
  } else if (data.type === "video" && decoder && !failed) {
    try {
      decoder.decode(
        new EncodedVideoChunk({
          type: data.keyframe ? "key" : "delta",
          timestamp: data.timestamp,
          data: data.data,
        }),
      );
    } catch (error) {
      fail(error);
    }
  } else if (data.type === "close") {
    decoder?.close();
  }
};
