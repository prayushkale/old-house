import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { registerHooks } from 'node:module'
import { test } from 'node:test'
import type { DoorNode, Manifest, Vec3 } from '../src/assets.ts'
import { Physics, boxFrom, doorBox, rayBox } from '../src/physics.ts'
import { Player, type Wish } from '../src/player.ts'
import { PLACES, roomAt } from '../src/rooms.ts'
import { Tour } from '../src/tour.ts'

const man: Manifest = JSON.parse(readFileSync(new URL('../public/assets/house.json', import.meta.url), 'utf8'))
const NO: Wish = { fwd: 0, right: 0, run: false, crouch: false, jump: false }, GO: Wish = { ...NO, fwd: 1 }, D = 1 / 60
const cube = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): Vec3[] => [x0, x1].flatMap(x => [y0, y1].flatMap(y => [z0, z1].map(z => [x, y, z] as Vec3)))
const flat = (col: Vec3[][], ramps: Vec3[][] = []): Manifest => ({ meshes: [], mats: [], nodes: {}, rooms: [], col, ramps, meta: { terrain: { x0: -20, y0: -20, d: 40, nx: 2, ny: 2, z: [0, 0, 0, 0] } } })
const run = (p: Player, w: Wish, secs: number) => { for (let i = 0; i < secs / D; i++) p.update(D, w) }
/** every ordinary door open, as after using it */
const opened = () => { const ph = new Physics(man); for (const [id, n] of Object.entries(man.nodes)) if (n.kind === 'door' && !n.lock) ph.setDoor(id, n, n.opn); return ph }

test('a wall stops the visitor and lets them slide along it', () => {
  const p = new Player(new Physics(flat([cube(-5, 2, 0, 5, 2.3, 3)]))); p.place(0, 0, 0); run(p, GO, 3); assert.ok(Math.abs(p.y - 1.8) < .01, `stopped at ${p.y}`); assert.ok(p.speed < .05)
  p.yaw = 45; run(p, GO, 2); assert.ok(p.y < 1.81 && p.x > 1.5, `slid to ${p.x}`)
})

test('no wall is thin or fast enough to run through', () => {
  const p = new Player(new Physics(flat([cube(-5, 2, 0, 5, 2.02, 3)]))); for (const dt of [1 / 144, 1 / 60, 1 / 20, .12]) { p.place(0, 0, 0); for (let t = 0; t < 3; t += dt) p.update(dt, { ...GO, run: true }); assert.ok(p.y < 1.85, `dt ${dt}: ${p.y}`) }
})

test('steps are climbed, ledges are not', () => {
  const p = new Player(new Physics(flat([cube(-5, 1, 0, 5, 9, .3)]))); p.place(0, 0, 0); run(p, GO, 2); assert.ok(p.y > 2 && Math.abs(p.z - .3) < 1e-6)
  const q = new Player(new Physics(flat([cube(-5, 1, 0, 5, 9, .6)]))); q.place(0, 0, 0); run(q, GO, 2); assert.ok(q.y < .81 && q.z === 0)
})

test('jumping lands again and falling makes a sound', () => {
  let steps = 0; const p = new Player(new Physics(flat([cube(-2, -2, 0, 2, 2, 2)]))); p.onStep = () => { steps++ }; p.place(0, 0, 0, 0, 2); p.update(D, { ...NO, jump: true }); assert.ok(!p.grounded); let top = 0; for (let i = 0; i < 90; i++) { p.update(D, NO); top = Math.max(top, p.z) } assert.ok(top > 2.3 && p.grounded && p.z === 2 && steps === 1)
  run(p, GO, 3); assert.ok(p.z === 0 && p.y > 2)
})

test('low lintels make the visitor duck and stand up again', () => {
  const p = new Player(new Physics(flat([cube(-1, 1, 1.45, 1, 1.4, 3)]))); p.place(0, 0, 0); let low = 9; for (let i = 0; i < 150; i++) { p.update(D, GO); if (p.y > .9 && p.y < 1.5) low = Math.min(low, p.eye) } assert.ok(p.y > 2, `got to ${p.y}`); assert.ok(low < 1.4); run(p, NO, 1); assert.ok(p.eye > 1.58)
})

test('rays hit turned boxes and door leaves', () => {
  const b = boxFrom(cube(1, -1, 0, 2, 1, 2)); assert.equal(rayBox(b, [0, 0, 1], [1, 0, 0], 9), 1); assert.equal(rayBox(b, [0, 0, 3], [1, 0, 0], 9), -1)
  const d: DoorNode = { kind: 'door', p: [0, 0, 0], ac: 0, now: 0, opn: 90, w: .8, h: 2, t: .04, side: 1, room: 'x', snd: 'wood', lock: null, label: '' }; assert.ok(rayBox(doorBox('d', d, 0), [.4, -2, 1], [0, 1, 0], 9) > 1.9); assert.equal(rayBox(doorBox('d', d, 90), [.4, -2, 1], [0, 1, 0], 9), -1)
})

test('the visitor starts on open ground', () => { const ph = new Physics(man), p = new Player(ph), s = man.meta.spawn!; p.place(s[0], s[1], s[2]); const [x, y] = [p.x, p.y]; run(p, NO, .5); assert.ok(Math.hypot(p.x - x, p.y - y) < .02); assert.equal(roomAt(man, p.x, p.y, p.z + .9), 'yard') })

test('the guided walk is smooth and never brushes a wall', () => {
  const ph = opened(), t = new Tour(man.meta.tour!), p = new Player(ph); let a = t.pose(0), z = NaN, worst = 9, at = ''; p.place(a.x, a.y, a.yaw, 0)
  for (let s = 0; s <= t.total; s += .05) {
    const b = t.pose(s); assert.ok(Math.hypot(b.x - a.x, b.y - a.y) < .11, `jump at ${s}`); assert.ok(Math.abs(b.yaw - a.yaw) < 5.5, `whip pan at ${s.toFixed(1)}: ${Math.abs(b.yaw - a.yaw) * 20} degrees/s`); p.glide(.05, b.x, b.y, b.yaw, b.pitch); if (!Number.isNaN(z)) assert.ok(Math.abs(p.z - z) < .42, `floor jumps ${z} -> ${p.z} at ${s.toFixed(1)} (${b.x.toFixed(2)}, ${b.y.toFixed(2)})`); z = p.z
    for (const h of [.58, .9, 1.25]) { let r = .3; const q = { x: b.x, y: b.y }; while (r > .04) { q.x = b.x; q.y = b.y; if (!ph.push(q, p.z + h, r)) break; r -= .02 } if (r < worst) { worst = r; at = `${s.toFixed(1)} s (${b.x.toFixed(2)}, ${b.y.toFixed(2)}, ${(p.z + h).toFixed(2)})` } } a = b
  }
  assert.ok(worst >= .1, `clearance ${worst.toFixed(2)} at ${at}`)
})

test('on the guided walk every door is out of the way in time, even when all of them were shut', async () => {
  registerHooks({ resolve: (s, c, next) => next(/^\.\/\w+$/.test(s) ? s + '.ts' : s, c) })          // the app leaves the endings to its bundler
  const { Things } = await import('../src/things.ts'), ph = new Physics(man), t = new Tour(man.meta.tour!), me = new Player(ph), at: Record<string, number> = {}, hits: string[] = [], world = { nodes: { get: () => ({ visible: true, rotation: {} }) }, turn: (id: string, a: number) => { at[id] = a } }, dt = 1 / 30
  const th = new Things(man, world as never, ph, { play() {}, fan() {} } as never); for (const d of th.doors) if (!d.n.lock) { d.angle = d.from = d.to = 0; ph.setDoor(d.id, d.n, 0) } const a = t.pose(0); me.place(a.x, a.y, a.yaw, 0); t.start()
  while (t.at < t.total) { const p = t.step(dt); for (const s of [1.7, .8]) { const c = t.pose(t.at + s); th.openNear(c.x, c.y, .8) } me.glide(dt, p.x, p.y, p.yaw, p.pitch, p.up); th.update(dt, me); ph.gather(p.x, p.y, me.z); for (const h of [.6, 1.2]) if (ph.push({ x: p.x, y: p.y }, me.z + h, .1)) { hits.push(`${t.at.toFixed(1)} s at ${p.x.toFixed(2)}, ${p.y.toFixed(2)}`); break } }
  assert.deepEqual(hits, []); assert.ok(Object.keys(at).length > 8, `only ${Object.keys(at)} moved`)
})

test('every room on the way can be reached on foot, with real collisions', () => {
  const ph = opened(), p = new Player(ph), W = man.meta.tour!, seen = new Set<string>(), stuck: string[] = []; p.place(W[0].x, W[0].y, W[0].yaw)
  for (let i = 1; i < W.length; i++) {
    const w = W[i]; let t = 0; for (; t < 14; t += D) { const dx = w.x - p.x, dy = w.y - p.y; if (Math.hypot(dx, dy) < .22) break; p.yaw = Math.atan2(dx, dy) * 180 / Math.PI; p.update(D, GO); seen.add(roomAt(man, p.x, p.y, p.z + .9)) }
    if (t >= 14) { stuck.push(`${i}: (${W[i - 1].x}, ${W[i - 1].y}) -> (${w.x}, ${w.y}) stopped at (${p.x.toFixed(2)}, ${p.y.toFixed(2)}, ${p.z.toFixed(2)})`); p.place(w.x, w.y, 0, 0, undefined, p.z + .4) }
  }
  assert.deepEqual(stuck, []); for (const r of ['yard', 'front', 'kitchen', 'corridor', 'shed', 'hall', 'tq', 'purple', 'store', 'cream', 'bedroom', 'porch', 'roof', 'garage', 'lane', 'annexA', 'annexB', 'annexC']) assert.ok(seen.has(r), `never got into ${r}`)
})

test('a look into the loft goes up through free space and ends with the first step', () => {
  const l = man.meta.looks![0], [x0, y0, x1, y1] = l.from
  for (const [x, y] of [[l.at.x, l.at.y], [x0 + .5, y0 + .3], [x1 - .5, y0 + .4]]) {
    const ph = opened(), p = new Player(ph); p.place(x, y, 20, 0); run(p, NO, .5); const back = [p.x, p.y, p.z]; assert.ok(p.x > x0 && p.x < x1 && p.y > y0 && p.y < y1, `stands at ${p.x}, ${p.y}`)
    p.climb(l.at); for (let i = 0; i < 150; i++) { p.update(D, NO); const c = p.camera(); assert.ok(!ph.push({ x: c.x, y: c.y }, c.z, .07), `inside something at ${c.x.toFixed(2)}, ${c.y.toFixed(2)}, ${c.z.toFixed(2)}, coming from ${x.toFixed(2)}, ${y.toFixed(2)}`) }
    assert.ok(Math.abs(p.camera().z - l.at.z) < .01, `eyes at ${p.camera().z}`); assert.ok(p.camera().z > 2.45)
    run(p, GO, .1); assert.ok(p.peek && !p.peek.on); run(p, NO, 1.3); assert.equal(p.peek, null); assert.ok(Math.hypot(p.x - back[0], p.y - back[1]) < .3 && Math.abs(p.z - back[2]) < .01 && p.eye > 1.5)
  }
})

test('nobody walks off the edge of the world', () => {
  const ph = opened(), p = new Player(ph); for (let a = 0; a < 360; a += 10) for (const [x, y, z] of [[4.75, -6.9, 1], [-9.4, .4, 1], [1, 1.5, 4.4]]) { p.place(x, y, a, 0, undefined, z); run(p, { ...GO, run: true }, 14); assert.ok(p.x > -16 && p.x < 18.5 && p.y > -17 && p.y < 15 && p.z > -3, `heading ${a} from ${x},${y}: ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`) }
})

test('every room has a name, a paint and a box', () => { for (const k of man.meta.order!) { assert.ok(PLACES[k], k); assert.ok(man.meta.rooms![k]?.label, k) } })
