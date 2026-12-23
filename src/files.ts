/** What comes over the line: fetching, unpacking, decoding. It knows nothing of three.js and normally runs in a worker, so that none of it holds up the picture. */
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'

const STRIDE = { pos: 8, nrm: 4, uv: 4, uv2: 4, col: 4, mat: 4 } as const, KEYS = ['idx', 'pos', 'nrm', 'uv', 'uv2', 'col', 'mat'] as const
type Part = typeof KEYS[number]
/** where the parts of a mesh lie in house.bin */
export type Packed = { nv: number; ni: number } & Record<Part, [offset: number, length: number]>
export type Raw = Record<Part, Uint8Array<ArrayBuffer>>
/** how many bytes have come so far; a mesh that is complete */
export type Say = (bytes: number, i?: number, raw?: Raw) => void
export type Order = { what: 'house'; url: string; meshes: Packed[] } | { what: 'file' | 'layers'; url: string }
export interface Layers { w: number; h: number; d: Uint8ClampedArray<ArrayBuffer> }
type Body = ReadableStream<Uint8Array<ArrayBuffer>>

/** a connection that drops gets three more chances, a little later each time */
export async function again<T>(f: () => Promise<T>, wait = 600): Promise<T> { for (let i = 0; ; i++) try { return await f() } catch (e) { if (i > 2) throw e; await new Promise(r => setTimeout(r, wait * 2.5 ** i)) } }

/** hands over a file as it arrives; a line that has said nothing for so many milliseconds counts as broken */
async function pieces(url: string, each: (b: Uint8Array) => void, open: (b: Body) => Promise<Body> = async b => b, quiet = 20000) {
  const stop = new AbortController(); let t: ReturnType<typeof setTimeout> | undefined; const alive = () => { clearTimeout(t); t = setTimeout(() => stop.abort(new Error(url + ': no answer')), quiet) }
  try { alive(); const a = await fetch(url, { signal: stop.signal }); if (!a.ok) throw new Error(`${url}: ${a.status}`); const rd = (await open(a.body!)).getReader(); for (;;) { alive(); const { done, value } = await rd.read(); if (done) return; each(value) } } finally { clearTimeout(t) }
}

/** The file is gzipped by us, because few servers compress .bin; one that does hands it over already unpacked. */
async function unzip(body: Body): Promise<Body> {
  const rd = body.getReader(), head = (await rd.read()).value ?? new Uint8Array(), all: Body = new ReadableStream({ start(c) { if (head.length) c.enqueue(head) }, async pull(c) { const { done, value } = await rd.read(); if (done) c.close(); else c.enqueue(value) }, cancel: e => rd.cancel(e) })
  if (head[0] !== 0x1f || head[1] !== 0x8b) return all
  if ('DecompressionStream' in globalThis) return all.pipeThrough(new DecompressionStream('gzip'))
  const { gunzipSync } = await import('three/examples/jsm/libs/fflate.module.js'); return new Response(gunzipSync(new Uint8Array(await new Response(all).arrayBuffer())) as Uint8Array<ArrayBuffer>).body!
}

function decode(m: Packed, bin: Uint8Array): Raw {
  const get = (k: keyof typeof STRIDE) => { const o = new Uint8Array(m.nv * STRIDE[k]), [a, n] = m[k]; MeshoptDecoder.decodeGltfBuffer(o, m.nv, STRIDE[k], bin.subarray(a, a + n), 'ATTRIBUTES'); return o }
  const size = m.nv > 65535 ? 4 : 2, idx = new Uint8Array(m.ni * size); MeshoptDecoder.decodeGltfBuffer(idx, m.ni, size, bin.subarray(m.idx[0], m.idx[0] + m.idx[1]), 'TRIANGLES')
  return { idx, pos: get('pos'), nrm: get('nrm'), uv: get('uv'), uv2: get('uv2'), col: get('col'), mat: get('mat') }
}

/** Reads house.bin and hands over every mesh the moment its bytes are complete, each of them once, however often the connection has to be made. */
async function house(url: string, meshes: Packed[], say: Say) {
  await MeshoptDecoder.ready; const end = meshes.map(m => Math.max(...KEYS.map(k => m[k][0] + m[k][1]))), bin = new Uint8Array(Math.max(...end)); let next = 0
  await again(async () => {
    let have = 0, told = 0; await pieces(url, b => { bin.set(b, have); have += b.length; while (end[next] <= have) { const i = next++; say(have, i, decode(meshes[i], bin)) } if (have - told > 2e5) say(told = have) }, unzip)
    if (next < meshes.length) throw new Error(url + ' ended early')
  })
}

const file = (url: string, say: Say) => again(async () => { const all: Uint8Array[] = []; let n = 0; await pieces(url, b => { all.push(b); say(n += b.length) }); const d = new Uint8Array(n); let o = 0; for (const b of all) { d.set(b, o); o += b.length } return d.buffer })

/** a picture as plain numbers */
async function layers(url: string, say: Say): Promise<Layers> {
  const im = await createImageBitmap(new Blob([await file(url, say)]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), c = new OffscreenCanvas(im.width, im.height), x = c.getContext('2d', { willReadFrequently: true })!; x.drawImage(im, 0, 0); return { w: im.width, h: im.height, d: x.getImageData(0, 0, im.width, im.height).data as Layers['d'] }
}

export const serve = (o: Order, say: Say): Promise<ArrayBuffer | Layers | void> => o.what === 'house' ? house(o.url, o.meshes, say) : o.what === 'file' ? file(o.url, say) : layers(o.url, say)
