// What each room reflects and what can be seen from it, measured with the running app.
//   node tools/probe.mjs URL OUT_DIR [env|see|both]      -> OUT_DIR/env.webp, OUT_DIR/probe.json
import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { launch } from './chrome.mjs'
import sharp from 'sharp'
const [url, out, what = 'both'] = process.argv.slice(2), N = 96, W = 128, H = 64, LV = 5, FILE = out + '/probe.json', R = existsSync(FILE) ? JSON.parse(readFileSync(FILE, 'utf8')) : {}
const FACES = [[1, 0, 0, 0, 1, 0], [-1, 0, 0, 0, 1, 0], [0, 1, 0, 0, 0, 1], [0, -1, 0, 0, 0, -1], [0, 0, 1, 0, 1, 0], [0, 0, -1, 0, 1, 0]]
// for what can be seen: eight upright views around the horizon, then up and down (direction, up, field of view, aspect)
const LOOKS = [...Array(8).keys()].map(i => [Math.sin(i * Math.PI / 4), 0, -Math.cos(i * Math.PI / 4), 0, 1, 0, 100, Math.tan(24 * Math.PI / 180) / Math.tan(50 * Math.PI / 180)]).concat([[0, 1, 0, 0, 0, 1, 93, 1], [0, -1, 0, 0, 0, -1, 93, 1]])
const b = await launch([], 900000)
const open = async () => { const p = await b.newPage(); await p.setViewport({ width: 320, height: 180 }); p.on('pageerror', e => console.log('PAGE ERROR', e.message)); await p.goto(url + (url.includes('?') ? '&' : '?') + 'still=1&noenv=1&lo=1', { waitUntil: 'load' }); await p.waitForFunction('window.__ready', { timeout: 120000, polling: 200 }); return p }
const only = process.env.ROOMS?.split(","), jobs = async (list, n, f) => { let i = 0; await Promise.all(Array.from({ length: Math.min(n, list.length) }, async () => { const p = await open(); while (i < list.length) { const j = list[i++], t = Date.now(); await f(p, j); console.log(j, Date.now() - t, 'ms') } await p.close() })) }

const first = await open(), info = await first.evaluate(() => { const m = window.__app.man; return { rooms: m.rooms, meta: Object.fromEntries(Object.entries(m.meta.rooms).map(([k, v]) => [k, { lo: v.lo, hi: v.hi, probe: v.probe, outdoor: !!v.outdoor }])) } }); await first.close(); const names = info.rooms.filter(k => info.meta[k] && (!only || only.includes(k)))

if (what !== 'see') {
  const cubes = {}
  await jobs([...names], 3, async (p, k) => {
    cubes[k] = await p.evaluate(async (k, FACES, N) => {
      const { r, world, U, THREE, man } = window.__app, q = man.meta.rooms[k].probe, t = new THREE.WebGLRenderTarget(N, N, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), c = new THREE.PerspectiveCamera(90, 1, .04, 600), o = []; for (const i of world.items) i.mesh.visible = true; U.uTorch.value = 0; world.dust.visible = false; world.sky.material.uniforms.uSunC = { value: new THREE.Vector3() }      // the sun itself is no part of the reflections: at this size it would be a blob
      for (const f of FACES) { c.position.set(q[0], q[2], -q[1]); c.up.set(f[3], f[4], f[5]); c.lookAt(q[0] + f[0], q[2] + f[1], -q[1] + f[2]); c.updateMatrixWorld(); c.updateProjectionMatrix(); world.update(r, c); r.setRenderTarget(t); r.clear(); r.render(world.scene, c); const d = new Float32Array(N * N * 4); r.readRenderTargetPixels(t, 0, 0, N, N, d); let s = ''; const u = new Uint8Array(d.buffer); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); o.push(btoa(s)) }
      t.dispose(); r.setRenderTarget(null); return o
    }, k, FACES, N)
  })
  const D = new Float32Array(W * H * 3), A = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, a = ((x + .5) / W - .5) * 2 * Math.PI, t = (y + .5) / H * Math.PI; D.set([Math.cos(a) * Math.sin(t), Math.cos(t), Math.sin(a) * Math.sin(t)], i * 3); A[i] = Math.sin(t) }
  const all = new Uint8Array(info.rooms.length * LV * W * H * 4), mean = {}
  for (const [ri, k] of info.rooms.entries()) {
    if (!cubes[k]) continue; const F = cubes[k].map(s => new Float32Array(Uint8Array.from(Buffer.from(s, 'base64')).buffer)), E = new Float32Array(W * H * 3)
    for (let i = 0; i < W * H; i++) { const d = D.subarray(i * 3, i * 3 + 3), a = [Math.abs(d[0]), Math.abs(d[1]), Math.abs(d[2])], m = a[0] >= a[1] && a[0] >= a[2] ? (d[0] > 0 ? 0 : 1) : a[1] >= a[2] ? (d[1] > 0 ? 2 : 3) : d[2] > 0 ? 4 : 5, f = FACES[m], [fx, fy, fz, ux, uy, uz] = f, rx = fy * uz - fz * uy, ry = fz * ux - fx * uz, rz = fx * uy - fy * ux, w = d[0] * fx + d[1] * fy + d[2] * fz, px = Math.min(N - 1.001, Math.max(0, ((d[0] * rx + d[1] * ry + d[2] * rz) / w * .5 + .5) * N - .5)), py = Math.min(N - 1.001, Math.max(0, ((d[0] * ux + d[1] * uy + d[2] * uz) / w * .5 + .5) * N - .5)), x0 = Math.floor(px), y0 = Math.floor(py), gx = px - x0, gy = py - y0
      for (let c = 0; c < 3; c++) { const g = (x, y) => Math.min(F[m][(y * N + x) * 4 + c], 24); E[i * 3 + c] = (g(x0, y0) * (1 - gx) + g(x0 + 1, y0) * gx) * (1 - gy) + (g(x0, y0 + 1) * (1 - gx) + g(x0 + 1, y0 + 1) * gx) * gy } }
    let s = 0, wt = 0; for (let i = 0; i < W * H; i++) { s += (E[i * 3] * .2126 + E[i * 3 + 1] * .7152 + E[i * 3 + 2] * .0722) * A[i]; wt += A[i] } mean[k] = +(s / wt).toFixed(5)
    // half-size copy for the wide lobes
    const w2 = W / 2, h2 = H / 2, E2 = new Float32Array(w2 * h2 * 3), D2 = new Float32Array(w2 * h2 * 3), A2 = new Float32Array(w2 * h2); for (let y = 0; y < h2; y++) for (let x = 0; x < w2; x++) { const i = y * w2 + x; let q = 0; for (let j = 0; j < 4; j++) { const e = (y * 2 + (j >> 1)) * W + x * 2 + (j & 1); for (let c = 0; c < 3; c++) { E2[i * 3 + c] += E[e * 3 + c] / 4; D2[i * 3 + c] += D[e * 3 + c] / 4 } q += A[e] / 4 } A2[i] = q }
    for (let l = 0; l < LV; l++) {
      const rough = l / LV + .04, a = Math.max(rough * rough, .002), pw = Math.min(2 / (a * a) - 2, 6000) / 4, big = l > 0, SE = big ? E2 : E, SD = big ? D2 : D, SA = big ? A2 : A, n = SA.length, o = ((ri * LV + l) * W * H) * 4, cut = Math.exp(-7 / Math.max(pw, .5))
      for (let i = 0; i < W * H; i++) {
        let r = 0, g = 0, bl = 0, q = 0; if (l === 0) { r = E[i * 3]; g = E[i * 3 + 1]; bl = E[i * 3 + 2]; q = 1 } else { const dx = D[i * 3], dy = D[i * 3 + 1], dz = D[i * 3 + 2]; for (let j = 0; j < n; j++) { const c = dx * SD[j * 3] + dy * SD[j * 3 + 1] + dz * SD[j * 3 + 2]; if (c < cut || c <= 0) continue; const k = c ** pw * c * SA[j]; r += SE[j * 3] * k; g += SE[j * 3 + 1] * k; bl += SE[j * 3 + 2] * k; q += k } }
        const v = [r, g, bl].map(x => Math.sqrt(Math.max(x / q, 0))), m = Math.min(1, Math.max(...v, 1 / 255) / 8), al = Math.ceil(m * 255) / 255; for (let c = 0; c < 3; c++) all[o + i * 4 + c] = Math.min(255, Math.round(v[c] / (al * 8) * 255)); all[o + i * 4 + 3] = Math.round(al * 255)
      }
    }
  }
  await sharp(Buffer.from(all.buffer), { raw: { width: W, height: H * LV * info.rooms.length, channels: 4 } }).webp({ lossless: true, effort: 5, exact: true }).toFile(out + '/env.webp'); R.env = { levels: LV, h: H, mean }; console.log('env', readFileSync(out + '/env.webp').length, mean)
}

if (what !== 'env') {
  const got = {}
  await jobs(names, 4, async (p, k) => {
    got[k] = await p.evaluate(async (k, LOOKS) => {
      const { r, world, THREE, man, ph } = window.__app, gl = r.getContext(), M = man.meta.rooms[k], t = new THREE.WebGLRenderTarget(112, 168, { depthBuffer: true }), cam = new THREE.PerspectiveCamera(93, 1, .04, 600), mat = new Map(), roomAt = (x, y, z) => { for (const n of man.meta.order) { const q = man.meta.rooms[n]; if (x > q.lo[0] && x < q.hi[0] && y > q.lo[1] && y < q.hi[1] && z > q.lo[2] && z < q.hi[2]) return n } return 'yard' }
      world.sky.visible = world.dust.visible = false; const solid = i => i.rec.g === 'lm' || i.rec.g === 'vl', doors = new Set(Object.entries(man.nodes).filter(([, n]) => n.kind === 'door' && !n.lock).map(([n]) => n))
      if (!window.__flat) { window.__flat = (own, off) => { const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: own, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: off, polygonOffsetUnits: off, vertexShader: 'precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 uQo, uQe; in vec4 position; void main(){ gl_Position = projectionMatrix * (viewMatrix * (modelMatrix * vec4(position.xyz * uQe + uQo, 1.))); }', fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' }); return m } }
      for (const i of world.items) { const o = i.mesh.material.uniforms, own = { uQo: o.uQo, uQe: o.uQe }; mat.set(i, [i.mesh.material, window.__flat(own, 1), window.__flat(own, -1)]) }
      // where can the head be? a grid over the room, wherever a person fits, plus its thresholds; standing and crouching
      const wide = ['yard', 'garden', 'far', 'roof'].includes(k), size = M.outdoor ? 2 : 1, step = wide ? 1.2 : M.outdoor ? .8 : .4, pts = [], lo = k === 'yard' || k === 'garden' ? [-13, -10.4] : k === 'far' ? [-12, -16.6] : M.lo, hi = k === 'yard' ? [15, 7.6] : k === 'far' ? [14, -11.6] : M.hi, zs = k === 'roof' ? [2.6, 3.5] : M.outdoor && k !== 'porch' ? [.35] : [M.lo[2] + .35]
      const add = (x, y, up = 0) => { for (const z of zs) { ph.gather(x, y, z, 1.6); const f = ph.floor(x, y, z + .5); if (f < -3 || roomAt(x, y, f + .9) !== k) continue; const q = { x, y }; for (let n = 0; n < 5; n++) if (!ph.push(q, f + .9, .16)) break; if (Math.hypot(q.x - x, q.y - y) > .5 || roomAt(q.x, q.y, f + .9) !== k) continue; pts.push([q.x, q.y, f + 1.6 + up]); if (!wide && !up) pts.push([q.x, q.y, f + 1.0]) } }
      for (let x = lo[0] + .2; x < hi[0]; x += step) for (let y = lo[1] + .2; y < hi[1]; y += step) add(x, y); for (const w of man.meta.tour) for (const [a, b] of [[0, 0], [.25, 0], [-.25, 0], [0, .25], [0, -.25]]) add(w.x + a, w.y + b, w.up ?? 0)
      for (const l of man.meta.looks ?? []) if (l.room === k) for (const a of [-.15, .15]) pts.push([l.at.x + a, l.at.y, l.at.z])
      for (const n of doors) { const d = man.nodes[n], a = d.ac * Math.PI / 180, cx = d.p[0] + Math.cos(a) * d.w / 2, cy = d.p[1] + Math.sin(a) * d.w / 2; for (const s of [-.5, -.2, .2, .5]) for (const o of [-.25, 0, .25]) add(cx - Math.sin(a) * s + Math.cos(a) * o, cy + Math.cos(a) * s + Math.sin(a) * o) }
      // openings without a door: wherever the edge of the room can be walked across
      if (!wide) for (const ax of [0, 1]) for (const [e, s] of [[lo[ax], 1], [hi[ax], -1]]) for (let q = lo[1 - ax] + .08; q < hi[1 - ax]; q += .16) { const at = d => ax ? [q, e + s * d] : [e + s * d, q], [x, y] = at(0); if (!zs.some(z => { ph.gather(x, y, z, 1.6); const f = ph.floor(x, y, z + .5); return f > -3 && !ph.push({ x, y }, f + .9, .16) })) continue; for (const d of [.03, .14, .3]) add(...at(d)) }
      // answers to occlusion queries arrive only after the script has handed control back to the browser
      const cells = {}, wait = [], turn = () => new Promise(f => { const c = new MessageChannel(); c.port1.onmessage = f; c.port2.postMessage(0) }), collect = async rest => { do { await turn(); for (let i = wait.length; i--;) { const [hit, n, q] = wait[i]; if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) continue; if (gl.getQueryParameter(q, gl.QUERY_RESULT)) hit.add(n); gl.deleteQuery(q); wait.splice(i, 1) } } while (wait.length > rest) }
      for (const [x, y, z] of pts) for (const [d, f] of LOOKS.entries()) {
        const hit = (cells[Math.floor(x / size) + ',' + Math.floor(y / size)] ??= LOOKS.map(() => new Set()))[d]; cam.fov = f[6]; cam.aspect = f[7]; cam.updateProjectionMatrix()
        cam.position.set(x, z, -y); cam.up.set(f[3], f[4], f[5]); cam.lookAt(x + f[0], z + f[1], -y + f[2]); cam.updateMatrixWorld(); r.setRenderTarget(t); r.clear(); for (const i of world.items) { i.mesh.visible = solid(i) && !doors.has(i.rec.name); i.mesh.material = mat.get(i)[1] } r.render(world.scene, cam)
        for (const i of world.items) { i.mesh.visible = !hit.has(i.index); i.mesh.material = mat.get(i)[2]; i.mesh.onBeforeRender = () => { const q = gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED, q); wait.push([hit, i.index, q]) }; i.mesh.onAfterRender = () => gl.endQuery(gl.ANY_SAMPLES_PASSED) } const sort = r.sortObjects; r.sortObjects = false; r.render(world.scene, cam); r.sortObjects = sort; gl.flush(); await collect(500)
      }
      await collect(0); for (const i of world.items) { i.mesh.visible = true; i.mesh.material = mat.get(i)[0]; i.mesh.onBeforeRender = i.mesh.onAfterRender = () => {}; mat.get(i)[1].dispose(); mat.get(i)[2].dispose() } world.sky.visible = true; r.setRenderTarget(null); t.dispose()
      return { n: pts.length, size, names: man.meshes.map(m => m.name + ':' + m.g), cells: Object.fromEntries(Object.entries(cells).map(([c, v]) => [c, v.map(s => [...s])])) }
    }, k, LOOKS)
  })
  R.vis ??= {}; for (const [k, v] of Object.entries(got)) { if (v.n) R.vis[k] = v; const c = Object.values(v.cells), all = new Set(c.flat(2)); console.log(k.padEnd(9), v.n, 'points,', c.length, 'cells,', all.size, 'meshes in all,', (c.flat().reduce((a, s) => a + s.length, 0) / Math.max(1, c.length * 10)).toFixed(0), 'in one direction', v.n ? '' : '  NOTHING MEASURED') } delete R.sees
}
await b.close(); writeFileSync(FILE, JSON.stringify(R))
