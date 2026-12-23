/** Doors, lights and fans: what the visitor is pointing at and what happens when it is used. */
import type { DoorNode, Manifest, Vec3 } from './assets'
import { doorBox, rayBox, type Physics } from './physics'
import type { Player } from './player'
import type { Sound } from './audio'
import { U, type World } from './world'

export interface Target { id: string; verb: string; note?: string; use(): void }
interface Door { id: string; n: DoorNode; angle: number; from: number; to: number; t: number; dirty: number }
interface Lamp { room: number; id: string; p: Vec3; on: boolean; level: number; t: number; tube: boolean }
interface Fan { id: string; p: Vec3; room: string; on: boolean; w: number; a: number }

const TURN = .95                                                              // seconds for a quarter turn
const ease = (t: number) => t * t * t * (t * (6 * t - 15) + 10)

export class Things {
  doors: Door[] = []; glows: { id: string; doors: string[] }[] = []; lamps: Lamp[] = []; fans: Fan[] = []; shadowEvery = 2
  onClimb: (p: { x: number; y: number; z: number; yaw: number; pitch: number }) => void = () => {}
  private spots: { p: Vec3; r: number; far: number; room: string; make: () => Target; from?: (eye: Vec3) => boolean }[] = []

  constructor(man: Manifest, private world: World, private ph: Physics, private snd: Sound) {
    for (const [id, n] of Object.entries(man.nodes)) {
      if (n.kind === 'door') this.doors.push({ id, n, angle: n.now, from: n.now, to: n.now, t: 1, dirty: 0 })
      else if (n.kind === 'glow') this.glows.push({ id, doors: n.doors })
      else { const f: Fan = { id, p: n.p, room: n.room, on: false, w: 0, a: 0 }; this.fans.push(f); this.spots.push({ p: [n.p[0], n.p[1], n.p[2] - .32], r: .5, far: 3.2, room: n.room, make: () => this.fanTarget(f) }) }
    }
    for (const l of man.meta.lamps ?? []) { const o: Lamp = { room: man.rooms.indexOf(l.room), id: l.room, p: l.p, on: true, level: 1, t: 9, tube: l.kind === 'tube' }; this.lamps.push(o); this.spots.push({ p: l.p, r: l.kind === 'tube' ? .4 : .16, far: 3.2, room: l.room, make: () => this.lampTarget(o) }) }
    for (const b of man.meta.boards ?? []) {          // wall switches work the light and the fan of their room
      const l = this.lamps.find(x => x.id === b.room), f = this.fans.find(x => x.room === b.room); if (!l && !f) continue
      this.spots.push({ p: b.p, r: .16, far: 2.2, room: b.room, make: () => l && f ? this.both(l, f) : l ? this.lampTarget(l) : this.fanTarget(f!) })
    }
    for (const l of man.meta.looks ?? []) this.spots.push({ p: l.p, r: l.r, far: l.far, room: l.room, from: e => e[0] > l.from[0] && e[0] < l.from[2] && e[1] > l.from[1] && e[1] < l.from[3], make: () => ({ id: 'look:' + l.label, verb: l.label, use: () => this.onClimb(l.at) }) })
  }

  private lampTarget(l: Lamp): Target { return { id: 'lamp:' + l.id, verb: l.on ? 'Switch off the light' : 'Switch on the light', use: () => this.light(l) } }
  private fanTarget(f: Fan): Target { return { id: f.id, verb: f.on ? 'Stop the fan' : 'Start the fan', use: () => { f.on = !f.on; this.snd.play('switch', f.p) } } }
  private both(l: Lamp, f: Fan): Target { const on = l.on || f.on; return { id: 'board:' + l.id, verb: on ? 'Switch off light and fan' : 'Switch on light and fan', use: () => { if (l.on === on) this.light(l); if (f.on === on) f.on = !on; this.snd.play('switch', l.p) } } }
  private light(l: Lamp) { l.on = !l.on; l.t = 0; this.snd.play('switch', l.p) }

  /** what is in front of the eyes */
  find(eye: Vec3, dir: Vec3): Target | null {
    const wall = this.ph.cast(eye, dir, 3.4), reach = wall ? wall.t : 3.4; let best = 1e9, hit: Target | null = null
    for (const d of this.doors) {
      const t = rayBox(doorBox(d.id, d.n, d.angle, .05), eye, dir, 2.5); if (t < 0 || t > reach + .12 || t > best) continue
      best = t; const open = Math.abs(d.to) > 12, name = d.n.label.toLowerCase(); hit = d.n.lock ? { id: d.id, verb: d.n.label, note: d.n.lock, use: () => this.snd.play('locked', d.n.p) } : { id: d.id, verb: (open ? 'Close the ' : 'Open the ') + name, use: () => this.toggle(d) }
    }
    for (const s of this.spots) {
      if (s.from && !s.from(eye)) continue
      const q: Vec3 = [s.p[0] - eye[0], s.p[1] - eye[1], s.p[2] - eye[2]], along = q[0] * dir[0] + q[1] * dir[1] + q[2] * dir[2]; if (along < .1 || along > s.far) continue
      const off = Math.sqrt(Math.max(q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - along * along, 0)); if (off > s.r || along > reach + s.r + .1 || along - .3 > best) continue; best = along; hit = s.make()
    }
    return hit
  }

  toggle(d: Door, open = Math.abs(d.to) <= 12) { this.move(d, open ? d.n.opn : 0) }
  private move(d: Door, to: number) { if (d.to === to) return; d.from = d.angle; d.to = to; d.t = 0; this.snd.play(d.n.snd === 'metal' ? (to ? 'gateOpen' : 'gateClose') : to ? 'doorOpen' : 'doorClose', this.middle(d)) }
  private middle(d: Door): Vec3 { return doorBox(d.id, d.n, d.angle).c }

  /** guided walk: whatever stands in the way ahead swings open */
  openNear(x: number, y: number, r: number) { for (const d of this.doors) { if (d.n.lock || Math.abs(d.to) > 40) continue; const c = doorBox(d.id, d.n, 0).c; if (Math.hypot(c[0] - x, c[1] - y) < r) this.move(d, d.n.opn) } }

  update(dt: number, me: Player | null) {
    for (const d of this.doors) {
      if (d.t >= 1) continue
      const span = Math.max(Math.abs(d.to - d.from) / 90, .25), t = Math.min(1, d.t + dt / (TURN * span * (d.n.snd === 'metal' ? 1.5 : 1))), a = d.from + (d.to - d.from) * ease(t)
      if (me) { const b = doorBox(d.id, d.n, a), p = { x: me.x, y: me.y }, keep = this.ph.near; this.ph.near = [b]; const touch = [.5, 1.1].some(z => this.ph.push(p, me.z + z, .17)); this.ph.near = keep; if (touch && b.lo[2] < me.z + 1.5 && b.hi[2] > me.z + .3) continue }      // waits for the visitor to step aside
      d.t = t; d.angle = t >= 1 ? d.to : a; this.ph.setDoor(d.id, d.n, d.angle); this.world.turn(d.id, d.angle, t >= 1 || (this.shadowEvery > 0 && ++d.dirty % this.shadowEvery === 0))
      for (const g of this.glows) if (g.doors.includes(d.id)) this.world.nodes.get(g.id)!.visible = this.doors.every(q => !g.doors.includes(q.id) || Math.abs(q.angle) < 4)
      if (t >= 1 && !d.to) this.snd.play(d.n.snd === 'metal' ? 'gateShut' : 'doorShut', this.middle(d))
    }
    for (const l of this.lamps) {
      if (l.t > 2) continue; l.t += dt; const was = l.level
      l.level = !l.on ? Math.max(0, l.level - dt * 9) : l.tube ? (l.t < .25 ? 0 : l.t < .33 ? .7 : l.t < .55 ? .04 : l.t < .6 ? .8 : l.t < .78 ? .1 : 1) : Math.min(1, l.level + dt * 10); if (l.tube && l.on && was < .2 && l.level > .5) this.snd.play('starter', l.p); if (l.room >= 0) U.uRoom.value[l.room].z = l.level      // a tube flickers before it catches
    }
    for (const f of this.fans) { const w = f.on ? 13.5 : 0; f.w += (w - f.w) * (1 - Math.exp(-dt * (f.on ? .7 : .45))); this.snd.fan(f.id, f.p, f.w, 13.5); if (f.w < .02 && !f.on) { f.w = 0; continue } f.a += f.w * dt; const g = this.world.nodes.get(f.id); if (g) g.rotation.z = -f.a }
  }

  fanSpeed(room: string) { return this.fans.find(f => f.room === room)?.w ?? 0 }
}
