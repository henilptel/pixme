// Encodes a GIF off the main thread, so the page stays smooth while it works.
import { GIFEncoder, quantize, applyPalette } from "./gifenc.esm.js";
onmessage = ({ data: { job, W, frames, delays, clear, repeat } }) => {
  const enc = GIFEncoder(), fmt = clear ? "rgba4444" : "rgb565";
  frames.forEach((buf, i) => {
    const data = new Uint8ClampedArray(buf), palette = quantize(data, 256, { format: fmt, oneBitAlpha: clear });
    const index = applyPalette(data, palette, fmt), t = clear ? palette.findIndex(c => c[3] === 0) : -1;
    enc.writeFrame(index, W, W, { palette, delay: delays[i], transparent: t >= 0, transparentIndex: Math.max(0, t), dispose: 2, repeat });
    postMessage({ job, progress: (i + 1) / frames.length });
  });
  enc.finish();
  const bytes = enc.bytes();
  postMessage({ job, bytes }, [bytes.buffer]);
};
