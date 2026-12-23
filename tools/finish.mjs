// Last step after packing: adds reflections, visibility, file sizes and a version to house.json.   node tools/finish.mjs BUILD_DIR ASSETS_DIR
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
const [build, dir] = process.argv.slice(2), M = JSON.parse(readFileSync(dir + '/house.json', 'utf8')), P = existsSync(build + '/probe.json') ? JSON.parse(readFileSync(build + '/probe.json', 'utf8')) : {}
if (P.env && existsSync(build + '/env.webp')) { copyFileSync(build + '/env.webp', dir + '/env.webp'); M.meta.env = P.env; for (const [k, v] of Object.entries(P.env.mean)) (M.meta.light[k] ??= [1, 1, .1])[2] = Math.max(v, 1e-4) }
// what can be seen from each square metre in each of ten directions, neighbouring squares included: a list of different sets, and for every square the ten it uses
const ix = new Map(M.meshes.map((m, i) => [m.name + ':' + m.g, i])), sets = new Map(), vis = { sets: [], rooms: {} }, W = Math.ceil(M.meshes.length / 32); let n = 0, cells = 0
const put = s => { const w = new Uint32Array(W); for (const i of s) w[i >> 5] |= 1 << (i & 31); const h = [...w].map(v => (v >>> 0).toString(36)).join(' '); if (!sets.has(h)) { sets.set(h, vis.sets.length); vis.sets.push(h) } n += s.size; return sets.get(h) }
for (const [k, v] of Object.entries(P.vis ?? {})) if (M.meta.rooms[k]) {
  const map = v.names.map(q => ix.get(q)), R = { size: v.size, all: put(new Set(Object.values(v.cells).flat(2).map(i => map[i]).filter(i => i !== undefined))), cells: {} }; vis.rooms[k] = R
  for (const c of Object.keys(v.cells)) { const [x, y] = c.split(',').map(Number); cells++; R.cells[c] = v.cells[c].map((_, d) => { const s = new Set(); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const i of v.cells[`${x + a},${y + b}`]?.[d] ?? []) if (map[i] !== undefined) s.add(map[i]); return put(s) }) }
}
if (cells) M.meta.vis = vis
const end = m => Math.max(...['idx', 'pos', 'nrm', 'uv', 'uv2', 'col', 'mat'].map(k => m[k][0] + m[k][1])), near = new Set(['front', 'yard', 'roof', 'garden', 'lane'])          // what the first view shows
M.meta.bytes = Object.fromEntries(readdirSync(dir).filter(f => f !== 'house.json').map(f => [f.replace(/\.\w+$/, ''), statSync(dir + '/' + f).size])); M.meta.first = M.meshes.filter(m => !M.meta.late?.includes(m.name.split('~')[0]) && (near.has(m.name.split('#')[0]) || near.has(M.nodes[m.name]?.room))).map(m => m.name + ':' + m.g); M.meta.bytes.near = Math.round(Math.max(...M.meshes.filter(m => M.meta.first.includes(m.name + ':' + m.g)).map(end)) / Math.max(...M.meshes.map(end)) * M.meta.bytes.house)
const h = createHash('sha1'); for (const f of readdirSync(dir).sort()) if (f !== 'house.json') h.update(readFileSync(dir + '/' + f)); M.meta.v = h.digest('hex').slice(0, 8)
writeFileSync(dir + '/house.json', JSON.stringify(M)); const k = Object.keys(vis.rooms); console.log('version', M.meta.v, 'near', (M.meta.bytes.near / 1e6).toFixed(2), 'MB', k.length ? `visibility for ${k.length} rooms, ${cells} squares, ${(n / (cells * 10 + k.length)).toFixed(0)} meshes each, ${vis.sets.length} sets` : 'no visibility yet', M.meta.env ? 'env ok' : 'no env')
