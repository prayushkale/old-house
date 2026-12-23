// What a frame costs in every room, at several places along the guided walk, looking ahead and back.
//   node tools/perf.mjs URL [1920x1080] [basic|low|medium|high]        SOFT=1: without a graphics card
import { launch } from './chrome.mjs'
const [url, size = '1920x1080', level = 'high'] = process.argv.slice(2), [width, height] = size.split('x').map(Number), n = process.env.SOFT ? 2 : 10
const b = await launch(), p = await b.newPage(); await p.setViewport({ width, height }); p.on('pageerror', e => console.log('PAGE ERROR', e.message))
await p.goto(url + '?still=1&cull=1' + (level === 'high' ? '' : '&level=' + level), { waitUntil: 'load' }); await p.waitForFunction('window.__ready', { timeout: 100000, polling: 100 })
const rows = await p.evaluate(async n => {
  const a = window.__app, gl = a.r.getContext(), px = new Uint8Array(4), out = []; const run = k => { const t = performance.now(); for (let i = 0; i < k; i++) a.frame(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return (performance.now() - t) / k }
  for (const k of a.man.meta.order) {
    const w = a.man.meta.tour.filter(q => q.room === k), pick = w.length > 3 ? [0, 1, 2].map(i => w[Math.floor((i + .5) / 3 * w.length)]) : w; if (k === 'garden') pick.push({ x: -9.4, y: .4, yaw: -20, pitch: 0 }); if (k === 'far') pick.push({ x: 4.7, y: -12.6, yaw: -10, pitch: 0 }); if (!pick.length) continue
    let ms = 0, worst = 0, calls = 0, tris = 0
    for (const q of pick) for (const turn of [0, 180]) { a.ph.gather(q.x, q.y, 0, 2); const z = a.ph.floor(q.x, q.y, k === 'roof' ? 3.9 : 1.4) + 1.6; a.place([q.x, q.y, z, q.yaw + turn, q.pitch, 64]); run(2); const t = run(n), i = a.info(); ms += t / pick.length / 2; worst = Math.max(worst, t); calls = Math.max(calls, i.calls); tris = Math.max(tris, i.triangles); await new Promise(f => setTimeout(f)) }
    out.push([k, ms, worst, calls, tris])
  }
  return out
}, n)
console.log(`${level} ${size}      mean ms  worst ms  draws  triangles`); for (const [k, ms, w, c, t] of rows) console.log(k.padEnd(12), ms.toFixed(1).padStart(12), w.toFixed(1).padStart(9), String(c).padStart(6), String(t).padStart(10))
await b.close()
