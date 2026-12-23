// Pictures of the running app from any spot, on one sheet.   node tools/shots.mjs URL OUT.jpg COLS WxH name=x,y,z,yaw,pitch,fov[,roll] ...
import { launch } from './chrome.mjs'
import sharp from 'sharp'
const [url, out, cols, wh, ...views] = process.argv.slice(2), [W, Ht] = wh.split('x').map(Number), n = Math.min(+(process.env.JOBS ?? 3), views.length), dbg = process.env.LOG
const b = await launch([], 240000)
const res = {}; let next = 0
await Promise.all(Array.from({ length: n }, async () => {
  const p = await b.newPage(); await p.setViewport({ width: W, height: Ht }); p.on('pageerror', e => console.log('PAGE ERROR', e.message)); p.on('console', m => { if (dbg || m.type() === 'error') console.log('console:', m.text().slice(0, 1500)) })
  await p.goto(url + (url.includes('?') ? '&' : '?') + 'still=1', { waitUntil: 'load' }); await p.waitForFunction('window.__ready', { timeout: 50000, polling: 150 })
  while (next < views.length) {
    const v = views[next++], [name, s] = v.split('='); const t = Date.now()
    await p.evaluate(async s => { const a = window.__app; a.place(s); for (let i = 0; i < 3; i++) { a.frame(); await new Promise(r => setTimeout(r, 0)) } a.post.exposure = a.post.target; a.frame() }, s.split(',').map(Number))
    const im = await p.screenshot({ type: 'png' }); res[name] = im; if (dbg) console.log(name, Date.now() - t, 'ms', JSON.stringify(await p.evaluate(() => ({ ...window.__app.info(), ex: window.__app.post.exposure }))))
  }
}))
await b.close()
const tile = async (im, w, h, label) => sharp(im).resize(w, h, { fit: 'contain', background: '#000' }).composite([{ input: Buffer.from(`<svg width="${w}" height="${h}"><rect width="${label.length * 9 + 8}" height="20" fill="black"/><text x="4" y="15" font-family="sans-serif" font-size="15" fill="yellow">${label}</text></svg>`) }]).png().toBuffer()
const cw = +(process.env.CELL ?? W), ch = Math.round(cw * Ht / W), cells = []
for (const v of views) { const k = v.split('=')[0]; cells.push(await tile(res[k], cw, ch, k)); const ref = process.env.REF && process.env.REF.replace('%', k); if (ref) { try { cells.push(await tile(ref, cw, ch, k + ' video')) } catch { cells.push(null) } } }
const c = +cols, rows = Math.ceil(cells.length / c)
await sharp({ create: { width: cw * c, height: ch * rows, channels: 3, background: '#000' } }).composite(cells.map((im, i) => im && { input: im, left: (i % c) * cw, top: Math.floor(i / c) * ch }).filter(Boolean)).jpeg({ quality: 88 }).toFile(out)
