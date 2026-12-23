/** Fetches and unpacks beside the picture: the work itself is in files.ts. */
import { serve, type Order } from './files'

onmessage = (e: MessageEvent<{ id: number; o: Order }>) => {
  const { id, o } = e.data
  serve(o, (f, i, raw) => postMessage({ id, f, i, raw }, { transfer: raw ? Object.values(raw).map(a => a.buffer) : [] }))
    .then(d => postMessage({ id, done: true, d }, { transfer: d instanceof ArrayBuffer ? [d] : d ? [d.d.buffer] : [] }), x => postMessage({ id, fail: String(x) }))
}
