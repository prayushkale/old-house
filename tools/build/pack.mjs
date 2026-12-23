// raw.bin + raw.json -> public/assets/house.bin (meshopt streams, in loading order) + house.json      node pack.mjs BUILD_DIR OUT_DIR
import fs from 'node:fs'
import path from 'node:path'
import { gzipSync } from 'node:zlib'
import { MeshoptEncoder } from 'meshoptimizer'
const [dir, out] = process.argv.slice(2)
await MeshoptEncoder.ready
const J = JSON.parse(fs.readFileSync(path.join(dir, 'raw.json'))), B = fs.readFileSync(path.join(dir, 'raw.bin')), ab = B.buffer.slice(B.byteOffset, B.byteOffset + B.length)
const chunks = []; let off = 0
const put = (u8) => { const o = off; chunks.push(u8); off += u8.length; return [o, u8.length] }
const S = { pos: 8, nrm: 4, uv: 4, uv2: 4, col: 4, mat: 4 }
let tris = 0
for (const m of J.meshes) {
  const idx = new Uint32Array(ab.slice(m.idx, m.idx + m.ni * 4)); tris += m.ni / 3
  // merge identical vertices, then order for the vertex cache
  const all = new Uint8Array(m.nv * 28); let q = 0
  for (const k in S) { const s = new Uint8Array(ab, m[k], m.nv * S[k]); for (let i = 0; i < m.nv; i++) all.set(s.subarray(i * S[k], (i + 1) * S[k]), i * 28 + q); q += S[k] }
  const seen = new Map(), to = new Uint32Array(m.nv), src = []; const dv = Buffer.from(all.buffer)
  for (let i = 0; i < m.nv; i++) { const key = dv.latin1Slice(i * 28, i * 28 + 28); let j = seen.get(key); if (j === undefined) { j = src.length; seen.set(key, j); src.push(i) } to[i] = j }
  for (let i = 0; i < idx.length; i++) idx[i] = to[idx[i]]
  const [remap, n] = MeshoptEncoder.reorderMesh(idx, true, true)
  const e = { name: m.name, g: m.g, nv: n, ni: m.ni, lo: m.lo, ex: m.ex, bb: m.bb, tl: m.tl, te: m.te, qp: m.qp, qt: m.qt }
  e.idx = put(MeshoptEncoder.encodeGltfBuffer(new Uint8Array(idx.buffer), m.ni, 4, 'TRIANGLES'))
  q = 0
  for (const k in S) {
    const s = new Uint8Array(n * S[k]); src.forEach((i, j) => { const r = remap[j]; if (r !== 0xffffffff) s.set(all.subarray(i * 28 + q, i * 28 + q + S[k]), r * S[k]) }); q += S[k]
    e[k] = put(MeshoptEncoder.encodeGltfBuffer(s, n, S[k], 'ATTRIBUTES'))
  }
  Object.assign(m, e); for (const k of Object.keys(m)) if (!(k in e)) delete m[k]
}
fs.mkdirSync(out, { recursive: true }); const raw = Buffer.concat(chunks), gz = gzipSync(raw, { level: 9 }); fs.writeFileSync(path.join(out, 'house.bin'), gz); fs.writeFileSync(path.join(out, 'house.json'), JSON.stringify(J))
console.log(J.meshes.length, 'meshes', tris, 'triangles', (off / 1e6).toFixed(2), 'MB,', (gz.length / 1e6).toFixed(2), 'MB compressed,', (fs.statSync(path.join(out, 'house.json')).size / 1e3).toFixed(0), 'kB manifest')
