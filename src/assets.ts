import * as THREE from 'three'
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js'
import type { Way } from './tour'
import { again, serve, type Layers, type Order, type Raw, type Say } from './files'

export type Vec3 = [number, number, number]
export type Group = 'lm' | 'vl' | 'ds' | 'dc' | 'gl'
type Span = [offset: number, length: number]

export interface MeshRec {
  name: string; g: Group; nv: number; ni: number; lo: Vec3; ex: Vec3; bb: [Vec3, Vec3]; tl: [number, number]; te: [number, number]; qp: number; qt: number      // qp, qt: stored steps -> full range
  idx: Span; pos: Span; nrm: Span; uv: Span; uv2: Span; col: Span; mat: Span
}
export interface DoorNode { kind: 'door'; p: Vec3; ac: number; now: number; opn: number; w: number; h: number; t: number; side: number; room: string; snd: string; lock: string | null; label: string }
export interface FanNode { kind: 'fan'; p: Vec3; room: string; r: number }
/** light that is only seen while these doors are shut */
export interface GlowNode { kind: 'glow'; p: Vec3; room: string; doors: string[] }
export type Node = DoorNode | FanNode | GlowNode
export interface Lamp { kind: 'tube' | 'bulb'; p: Vec3; e?: Vec3; room: string; col: Vec3; w: number }
/** a spot that can be looked at from above: where it is, where one must stand (x0, y0, x1, y1), where the eyes go */
export interface Look { label: string; room: string; p: Vec3; r: number; far: number; from: [number, number, number, number]; at: { x: number; y: number; z: number; yaw: number; pitch: number } }
export interface RoomInfo { label: string; lo: Vec3; hi: Vec3; probe: Vec3; outdoor?: boolean; surface?: string }
/** which meshes can be seen: sets of meshes as bits, and for every square of a room the sets for ten directions: eight compass points from the back of the house clockwise, then up and down */
export interface Visibility { sets: string[]; rooms: Record<string, { size: number; all: number; cells: Record<string, number[]> }> }
export interface Manifest {
  meshes: MeshRec[]; mats: { n: string; layer: number; metal: number; nrm: number; spec: number; norm?: number }[]
  nodes: Record<string, Node>; rooms: string[]; col: Vec3[][]; ramps: Vec3[][]
  meta: { lamps?: Lamp[]; rooms?: Record<string, RoomInfo>; terrain?: { x0: number; y0: number; d: number; nx: number; ny: number; z: number[] }; order?: string[]; boards?: { p: Vec3; room: string; n: number }[]; looks?: Look[]; spawn?: number[]; tour?: Way[]; bytes?: Record<string, number>; v?: string; light?: Record<string, [number, number, number]>; env?: { levels: number; h: number; mean: Record<string, number> }; first?: string[]; vis?: Visibility; [k: string]: unknown }
}

const base = import.meta.env.BASE_URL + 'assets/', whole = (u: string) => new URL(u, document.baseURI).href                                                  // a worker would look for "./" beside itself
export const asset = (f: string, v?: string) => whole(base + f + (v ? '?v=' + v : ''))
const geo = (import.meta.env.DEV && new URLSearchParams(location.search).get('geo')) || base              // dev only: look at a different build
export const loadManifest = (): Promise<Manifest> => again(async () => { const a = await fetch(geo + 'house.json', { cache: 'no-cache' }); if (!a.ok) throw new Error(`house.json: ${a.status}`); return a.json() })

interface Reply { id: number; f: number; i?: number; raw?: Raw; done?: boolean; d?: unknown; fail?: string }
interface Task { o: Order; say: Say; ok(d: unknown): void; no(e: unknown): void }
const open = new Map<number, Task>(); let helper: Worker | null | undefined, ids = 0
const here = (id: number, t: Task) => void serve(t.o, t.say).then(t.ok, t.no).finally(() => open.delete(id))
/** has a file fetched and unpacked by the worker, or on the spot where there can be none */
function ask<T>(o: Order, say: Say = () => {}): Promise<T> {
  if (helper === undefined) try {
    helper = new Worker(new URL('./files.worker.ts', import.meta.url), { type: 'module' })
    helper.onmessage = (e: MessageEvent<Reply>) => { const m = e.data, t = open.get(m.id); if (!t) return; if (m.fail) { open.delete(m.id); t.no(new Error(m.fail)) } else if (m.done) { open.delete(m.id); t.ok(m.d) } else t.say(m.f, m.i, m.raw) }
    helper.onerror = e => { e.preventDefault(); helper = null; for (const [id, t] of open) here(id, t) }
  } catch { helper = null }
  return new Promise<unknown>((ok, no) => { const id = ids++, t = { o, say, ok, no }; open.set(id, t); if (helper) helper.postMessage({ id, o }); else here(id, t) }) as Promise<T>
}
/** once everything is there the helpers go home and give their memory back */
export function rest() { if (open.size) return; if (helper) { helper.terminate(); helper = undefined } ktx?.dispose(); ktx = null }

/** once the graphics card has a copy, main memory lets go of its own */
function attr(a: Uint8Array | Int8Array | Uint16Array | Uint32Array, n: number, norm = false) { const b = new THREE.BufferAttribute(a, n, norm); return b.onUpload(() => { (b as { array: unknown }).array = null }) }

function geometry(m: MeshRec, r: Raw): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(), lit = m.g === 'lm' || m.g === 'dc'
  g.setIndex(attr(m.nv > 65535 ? new Uint32Array(r.idx.buffer) : new Uint16Array(r.idx.buffer), 1))
  g.setAttribute('position', attr(new Uint16Array(r.pos.buffer), 4, true))
  g.setAttribute('normal', attr(new Int8Array(r.nrm.buffer), 4, true))
  g.setAttribute('uv', attr(new Uint16Array(r.uv.buffer), 2, true))
  g.setAttribute('uv2', lit ? attr(new Uint16Array(r.uv2.buffer), 2, true) : attr(r.uv2, 4, true))
  g.setAttribute('color', attr(r.col, 4, true)); g.setAttribute('aMat', attr(r.mat, 4))
  const b = g.boundingBox = new THREE.Box3(new THREE.Vector3(...m.bb[0]), new THREE.Vector3(...m.bb[1])); g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += .1
  return g
}

/** until the next picture has been drawn (or a while later, when nobody is looking) */
const picture = () => new Promise<void>(f => { const t = setTimeout(f, 150); requestAnimationFrame(() => { clearTimeout(t); setTimeout(f) }) })

/** Has house.bin fetched and passes on every mesh as it comes, once each: all at once while the visitor waits, a little per picture as soon as they are inside. */
export async function streamMeshes(man: Manifest, onMesh: (m: MeshRec, g: THREE.BufferGeometry) => void, onProgress: (f: number) => void, inside: () => boolean) {
  const total = Math.max(...man.meshes.map(m => Math.max(...(['idx', 'pos', 'nrm', 'uv', 'uv2', 'col', 'mat'] as const).map(k => m[k][0] + m[k][1])))), queue: [number, Raw][] = [], seen = new Set<number>(); let most = 0, busy = false
  const pass = async () => { if (busy) return; busy = true; while (queue.length) { let n = 0; while (queue.length && n < 1.5e6) { const [i, r] = queue.shift()!; onMesh(man.meshes[i], geometry(man.meshes[i], r)); for (const a of Object.values(r)) n += a.byteLength } if (inside()) await picture() } busy = false }
  await ask<void>({ what: 'house', url: whole(geo + 'house.bin' + (man.meta.v ? '?v=' + man.meta.v : '')), meshes: man.meshes }, (f, i, r) => { onProgress(most = Math.max(most, f / total)); if (r && !seen.has(i!)) { seen.add(i!); queue.push([i!, r]); void pass() } })
  while (busy) await picture()
}

let ktx: KTX2Loader | null = null
export function ktxLoader(r: THREE.WebGLRenderer) { return ktx ??= new KTX2Loader().setWorkerLimit(2).detectSupport(r) }
/** without texture compression the full-size pages would need 300 MB */
export const hasCompressed = (r: THREE.WebGLRenderer) => ['WEBGL_compressed_texture_astc', 'EXT_texture_compression_bptc', 'WEBGL_compressed_texture_s3tc', 'WEBGL_compressed_texture_etc', 'WEBGL_compressed_texture_pvrtc'].some(k => r.extensions.has(k))
export async function loadArray(r: THREE.WebGLRenderer, f: string, aniso: number, onProgress?: Say, v?: string) {
  const [d] = await Promise.all([ask<ArrayBuffer>({ what: 'file', url: asset(f, v) }, onProgress), again(() => ktxLoader(r).init().catch(e => { ktx = null; throw e }))])
  const t = await new Promise<THREE.CompressedArrayTexture>((ok, no) => ktxLoader(r).parse(d, x => ok(x as THREE.CompressedArrayTexture), no)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = aniso; t.needsUpdate = true; return t
}
/** how sharp a page stays at a shallow angle; it does not have to be sent again for that */
export function sharpen(r: THREE.WebGLRenderer, t: THREE.Texture, n: number) {
  t.anisotropy = n; const gl = r.getContext() as WebGL2RenderingContext, h = (r.properties.get(t) as { __webglTexture?: WebGLTexture }).__webglTexture, x = gl.getExtension('EXT_texture_filter_anisotropic'); if (!h || !x) return
  r.state.bindTexture(gl.TEXTURE_2D_ARRAY, h); gl.texParameterf(gl.TEXTURE_2D_ARRAY, x.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(n, r.capabilities.getMaxAnisotropy()))
}
/** Hands a page array to the graphics card a few layers per picture: in one piece a full-size one would hold the picture up. Its copy in main memory goes afterwards. */
export async function upload(r: THREE.WebGLRenderer, t: THREE.CompressedArrayTexture) {
  const mips = t.mipmaps as { data: Uint8Array }[], n = (t.image as { depth: number }).depth, each = Math.max(1, Math.floor(3e6 / (mips.reduce((s, m) => s + m.data.length, 0) / n)))
  for (let i = 0; i < n; i += each) { for (let k = i; k < Math.min(n, i + each); k++) t.addLayerUpdate(k); t.needsUpdate = true; r.initTexture(t); await new Promise(f => requestAnimationFrame(f)) }
  for (const m of mips) m.data = new Uint8Array(0)
}
export async function loadImage(f: string, v?: string) {
  const b = new Blob([await ask<ArrayBuffer>({ what: 'file', url: asset(f, v) })]), im = await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(im)
  t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t
}
/** env.webp: layers stacked vertically (room by room, sharp to blurred) */
export async function loadLayers(f: string, h: number, v?: string) {
  const a = await ask<Layers>({ what: 'layers', url: asset(f, v) }), t = new THREE.DataArrayTexture(new Uint8Array(a.d.buffer), a.w, h, a.h / h)
  t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t
}
