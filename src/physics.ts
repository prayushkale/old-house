/** Collision for one walking visitor. Works in the house frame (x right, y into the house, z up, metres) and knows nothing about rendering. */
import type { DoorNode, Manifest, Vec3 } from './assets'

export interface Box { c: Vec3; h: Vec3; ax: [Vec3, Vec3, Vec3]; lo: Vec3; hi: Vec3; door?: string }
export interface Hit { t: number; box: Box }

const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const clamp = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x

/** eight corners, ordered x, y, z with z fastest -> oriented box */
export function boxFrom(q: Vec3[]): Box {
  const c: Vec3 = [0, 0, 0], lo: Vec3 = [1e9, 1e9, 1e9], hi: Vec3 = [-1e9, -1e9, -1e9]
  for (const p of q) for (let i = 0; i < 3; i++) { c[i] += p[i] / 8; lo[i] = Math.min(lo[i], p[i]); hi[i] = Math.max(hi[i], p[i]) }
  const e = [4, 2, 1].map(k => sub(q[k], q[0])), l = e.map(v => Math.hypot(...v))
  return { c, h: l.map(x => x / 2) as Vec3, ax: e.map((v, i) => v.map(x => x / Math.max(l[i], 1e-9)) as Vec3) as [Vec3, Vec3, Vec3], lo, hi }
}

/** leaf of a hinged door standing open by `angle` degrees */
export function doorBox(id: string, d: DoorNode, angle: number, grow = 0): Box {
  const a = (d.ac + angle) * Math.PI / 180, u: Vec3 = [Math.cos(a), Math.sin(a), 0], v: Vec3 = [-u[1], u[0], 0], o = d.side < 0 ? -d.t / 2 : d.t / 2, h: Vec3 = [d.w / 2, d.t / 2 + grow, d.h / 2]
  const c: Vec3 = [d.p[0] + u[0] * h[0] + v[0] * o, d.p[1] + u[1] * h[0] + v[1] * o, d.p[2] + h[2]], ex = Math.abs(u[0]) * h[0] + Math.abs(v[0]) * h[1], ey = Math.abs(u[1]) * h[0] + Math.abs(v[1]) * h[1]
  return { c, h, ax: [u, v, [0, 0, 1]], lo: [c[0] - ex, c[1] - ey, c[2] - h[2]], hi: [c[0] + ex, c[1] + ey, c[2] + h[2]], door: id }
}

/** distance along a ray to a box, or -1 */
export function rayBox(b: Box, o: Vec3, d: Vec3, max: number): number {
  const q = sub(o, b.c); let t0 = 0, t1 = max
  for (let i = 0; i < 3; i++) {
    const p = dot(q, b.ax[i]), v = dot(d, b.ax[i])
    if (Math.abs(v) < 1e-8) { if (Math.abs(p) > b.h[i]) return -1; continue }
    let a = (-b.h[i] - p) / v, e = (b.h[i] - p) / v; if (a > e) [a, e] = [e, a]
    if (a > t0) t0 = a; if (e < t1) t1 = e; if (t0 > t1) return -1
  }
  return t0
}

export class Physics {
  boxes: Box[]; doors = new Map<string, Box>(); near: Box[] = []; private ramps: Vec3[][]; private ter: NonNullable<Manifest['meta']['terrain']>

  constructor(man: Manifest) {
    this.boxes = man.col.map(boxFrom); this.ramps = man.ramps.flatMap(q => [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]); this.ter = man.meta.terrain!
    for (const [id, n] of Object.entries(man.nodes)) if (n.kind === 'door') this.setDoor(id, n, n.now)
  }

  setDoor(id: string, d: DoorNode, angle: number) { this.doors.set(id, doorBox(id, d, angle)) }

  /** boxes within reach; refreshed once per frame */
  gather(x: number, y: number, z: number, r = 1.4) {
    const n = this.near; n.length = 0; const t = (b: Box) => { if (b.lo[0] < x + r && b.hi[0] > x - r && b.lo[1] < y + r && b.hi[1] > y - r && b.lo[2] < z + 3 && b.hi[2] > z - 1.2) n.push(b) }
    for (const b of this.boxes) t(b); for (const b of this.doors.values()) t(b)
  }

  terrain(x: number, y: number) {
    const t = this.ter, i = clamp((x - t.x0) / t.d, 0, t.nx - 1.001), j = clamp((y - t.y0) / t.d, 0, t.ny - 1.001), a = Math.floor(i), b = Math.floor(j), f = i - a, g = j - b, z = (p: number, q: number) => t.z[q * t.nx + p]
    return (z(a, b) * (1 - f) + z(a + 1, b) * f) * (1 - g) + (z(a, b + 1) * (1 - f) + z(a + 1, b + 1) * f) * g
  }

  /** highest support at (x, y) that is no higher than `from` */
  floor(x: number, y: number, from: number): number {
    let best = this.terrain(x, y); if (best > from) best = -50
    const o: Vec3 = [x, y, from], d: Vec3 = [0, 0, -1]
    for (const b of this.near) { if (b.door || x < b.lo[0] || x > b.hi[0] || y < b.lo[1] || y > b.hi[1] || b.lo[2] > from) continue; const t = rayBox(b, o, d, 60); if (t > 1e-4 && from - t > best) best = from - t }
    for (const q of this.ramps) {
      const [a, b, c] = q, x1 = b[0] - a[0], y1 = b[1] - a[1], x2 = c[0] - a[0], y2 = c[1] - a[1], k = x1 * y2 - x2 * y1; if (Math.abs(k) < 1e-9) continue
      const u = ((x - a[0]) * y2 - x2 * (y - a[1])) / k, v = (x1 * (y - a[1]) - (x - a[0]) * y1) / k; if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue
      const z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); if (z <= from && z > best) best = z
    }
    return best
  }

  /** free height above (x, y, z) */
  ceiling(x: number, y: number, z: number, max = 3): number {
    let best = max; const o: Vec3 = [x, y, z], d: Vec3 = [0, 0, 1]
    for (const b of this.near) { if (x < b.lo[0] || x > b.hi[0] || y < b.lo[1] || y > b.hi[1] || b.hi[2] < z) continue; const t = rayBox(b, o, d, best); if (t >= 0 && t < best) best = t }
    return best
  }

  /** pushes a circle of radius r at height z out of everything; writes to p, returns true when it touched something */
  push(p: { x: number; y: number }, z: number, r: number, skip?: string): boolean {
    let hit = false
    for (const b of this.near) {
      if (b.lo[2] > z + r || b.hi[2] < z - r || p.x + r < b.lo[0] || p.x - r > b.hi[0] || p.y + r < b.lo[1] || p.y - r > b.hi[1] || (skip && b.door === skip)) continue
      const q: Vec3 = [p.x - b.c[0], p.y - b.c[1], z - b.c[2]], l = b.ax.map(a => dot(q, a)) as Vec3, k = l.map((v, i) => clamp(v, -b.h[i], b.h[i])) as Vec3, e: Vec3 = [l[0] - k[0], l[1] - k[1], l[2] - k[2]], d2 = dot(e, e)
      if (d2 >= r * r) continue
      if (d2 > 1e-10) {                                                         // outside: straight back along the plan direction
        const nx = b.ax[0][0] * e[0] + b.ax[1][0] * e[1] + b.ax[2][0] * e[2], ny = b.ax[0][1] * e[0] + b.ax[1][1] * e[1] + b.ax[2][1] * e[2], nz = b.ax[0][2] * e[0] + b.ax[1][2] * e[1] + b.ax[2][2] * e[2], m = Math.hypot(nx, ny); if (m < 1e-6) continue
        const s = Math.sqrt(Math.max(r * r - nz * nz, 0)) - m; if (s <= 0) continue; p.x += nx / m * s; p.y += ny / m * s; hit = true
      } else {                                                                  // centre inside: leave through the closest upright side
        let best = 1e9, bx = 0, by = 0; for (let i = 0; i < 3; i++) { const a = b.ax[i], m = Math.hypot(a[0], a[1]); if (m < .5) continue; const s = (b.h[i] - Math.abs(l[i]) + r) / m; if (s < best) { best = s; const g = Math.sign(l[i]) || 1; bx = a[0] / m * g; by = a[1] / m * g } }
        if (best < 1e8) { p.x += bx * best; p.y += by * best; hit = true }
      }
    }
    return hit
  }

  /** first thing along a ray, furniture and doors alike */
  cast(o: Vec3, d: Vec3, max: number): Hit | null {
    let best: Hit | null = null
    for (const l of [this.boxes, [...this.doors.values()]]) for (const b of l) { const t = rayBox(b, o, d, best ? best.t : max); if (t >= 0 && (!best || t < best.t)) best = { t, box: b } }
    return best
  }
}
