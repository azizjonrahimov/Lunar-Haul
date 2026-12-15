// Phase 8 (F8): decodes the site's PNG data layers (16-bit heightmaps, horizon and normal maps) off the main thread for
// terrain.js decodePng(). Receives {id, buffer} (transferred) and answers {id, png} with the samples transferred back.
import { decodePngHere } from './terrain.js';

self.onmessage = async e => {
  const { id, buffer } = e.data;
  try {
    const png = await decodePngHere(buffer);
    self.postMessage({ id, png }, [png.data.buffer]);
  } catch (err) {
    self.postMessage({ id, error: String(err && err.message || err) });
  }
};
