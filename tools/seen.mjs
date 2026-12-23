// Is anything missing from the picture because the app thought it could not be seen? Stands at random places in every room, looks in random directions with the doors at random angles, and compares the picture with one in which everything is drawn.
//   node tools/seen.mjs URL [views per room] [folder for pictures of the worst]
import { join } from 'node:path'
import sharp from 'sharp'
import { launch } from './chrome.mjs'
const [url, n = '24', dir] = process.argv.slice(2), W = 640, H = 360, b = await launch(), p = await b.newPage(); await p.setViewport({ width: W, height: H }); p.on('pageerror', e => console.log('PAGE ERROR', e.message))
await p.goto(url + '?still=1&cull=1&level=basic', { waitUntil: 'load' }); await p.waitForFunction('window.__ready', { timeout: 100000, polling: 100 })
let bad = 0, views = 0; const saved = []
for (const room of await p.evaluate(() => Object.keys(__app.man.meta.vis?.rooms ?? {}))) {
  const out = await p.evaluate(async (k, n) => {
    const a = window.__app, { man, ph, world, r } = a, gl = r.getContext(), M = man.meta.rooms[k], R = man.meta.vis.rooms[k], keys = Object.keys(R.cells).map(c => c.split(',').map(Number)); let s = [...k].reduce((h, c) => h * 31 + c.charCodeAt(0) >>> 0, 7); const rnd = () => (s = s * 1664525 + 1013904223 >>> 0) / 4294967296
    const at = (x, y, z) => { for (const n of man.meta.order) { const q = man.meta.rooms[n]; if (x > q.lo[0] && x < q.hi[0] && y > q.lo[1] && y < q.hi[1] && z > q.lo[2] && z < q.hi[2]) return n } return 'yard' }, doors = Object.entries(man.nodes).filter(([, n]) => n.kind === 'door' && !n.lock)
    const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, shot = () => { a.frame(); const d = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, d); return d }, res = []; let tries = 0, tris = 0, full = 0
    while (res.length < n && tries++ < n * 60) {
      const c = keys[Math.floor(rnd() * keys.length)], x = (c[0] + rnd()) * R.size, y = (c[1] + rnd()) * R.size, z0 = k === 'roof' ? (rnd() < .4 ? 2.6 : 3.5) : k === 'yard' || k === 'garden' || k === 'far' || k === 'lane' || k === 'front' || k === 'shed' ? .35 : M.lo[2] + .35
      ph.gather(x, y, z0, 1.6); const f = ph.floor(x, y, z0 + .5); if (f < -3 || at(x, y, f + .9) !== k || ph.push({ x, y }, f + .9, .16) || (k === 'yard' && f > .2)) continue          // (the closed wash rooms have no name of their own)
      for (const [id, d] of doors) world.turn(id, d.opn * (rnd() < .5 ? 1 : rnd()), false)
      const v = [x, y, f + (rnd() < .15 ? 1.05 : 1.6), rnd() * 360 - 180, (rnd() - .5) * (rnd() < .3 ? 120 : 40), 60 + rnd() * 15]; a.place(v); a.frame(); a.frame(); const A = shot(); tris += a.info().triangles; const real = world.cull; world.cull = () => { for (const i of world.items) i.mesh.visible = true }; const B = shot(); full += a.info().triangles; world.cull = real; world.seen = ''
      let q = 0; for (let i = 0; i < A.length; i += 4) if (Math.abs(A[i] - B[i]) + Math.abs(A[i + 1] - B[i + 1]) + Math.abs(A[i + 2] - B[i + 2]) > 36) q++
      const o = { v: v.map(t => +t.toFixed(2)), q }; if (q > w * h * 2e-4) { const s = t => { let o = ''; for (let i = 0; i < t.length; i += 8192) o += String.fromCharCode(...t.subarray(i, i + 8192)); return btoa(o) }; o.A = s(A); o.B = s(B) } res.push(o); if (res.length % 6 === 0) await new Promise(f => setTimeout(f))
    }
    for (const [id, d] of doors) world.turn(id, d.now, false); return { res, w, h, tris: tris / Math.max(1, res.length), full: full / Math.max(1, res.length) }
  }, room, +n)
  const miss = out.res.filter(o => o.A); views += out.res.length; bad += miss.length; console.log(room.padEnd(9), String(out.res.length).padStart(3), 'views', String(miss.length).padStart(3), 'with something missing', `${(out.tris / 1e3).toFixed(0)} of ${(out.full / 1e3).toFixed(0)} thousand triangles`, miss.length ? miss.sort((x, y) => y.q - x.q).slice(0, 2).map(o => `${o.q} px at ${o.v.join(',')}`).join('  ') : '')
  if (dir) for (const [i, o] of miss.slice(0, 2).entries()) { const im = s => sharp(Buffer.from(s, 'base64'), { raw: { width: out.w, height: out.h, channels: 4 } }).flip().removeAlpha().png().toBuffer(), f = join(dir, `seen_${room}_${i}.png`); await sharp({ create: { width: out.w * 2, height: out.h, channels: 3, background: '#000' } }).composite([{ input: await im(o.A), left: 0, top: 0 }, { input: await im(o.B), left: out.w, top: 0 }]).png().toFile(f); saved.push(f) }
}
console.log(`${views} views, ${bad} with something missing`); await b.close(); process.exit(bad ? 1 : 0)
