/** The visitor's body: walking, steps, stairs, ducking under low doors, jumping, falling. House frame, metres. */
import type { Physics } from './physics'

export interface Wish { fwd: number; right: number; run: boolean; crouch: boolean; jump: boolean }
/** a place the eyes can be raised to, such as the edge of the loft: k 0 on the ground, 1 up there */
export interface Peek { x: number; y: number; z: number; yaw: number; pitch: number; k: number; on: boolean }

const R = .2, STEP = .38, STAND = 1.60, CROUCH = 1.0, GRAV = 13
const damp = (a: number, b: number, k: number, dt: number) => b + (a - b) * Math.exp(-k * dt), smooth = (t: number) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t) }

export class Player {
  x = 0; y = 0; z = 0; vx = 0; vy = 0; vz = 0; yaw = 0; pitch = 0        // z: soles of the feet; angles in degrees, yaw 0 looks into the house
  eye = STAND; view = 0; grounded = true; walked = 0; speed = 0; dip = 0; stride = 0; bob = 1; landed = 0; bumped = false; peek: Peek | null = null; lift = 0
  private stepAt = 0
  /** called at every footfall and on landing: strength 0..1.5 */
  onStep: (strength: number) => void = () => {}

  constructor(private ph: Physics) {}

  /** z: feet; or from: start looking for the floor at this height */
  place(x: number, y: number, yaw = this.yaw, pitch = 0, z?: number, from = 1.0) {
    Object.assign(this, { x, y, yaw, pitch, vx: 0, vy: 0, vz: 0, dip: 0, lift: 0, peek: null }); this.ph.gather(x, y, z ?? from - 1, 2)
    this.z = z ?? this.support(x, y, from); this.view = this.z; this.grounded = true
  }

  private support(x: number, y: number, from: number) {
    let h = this.ph.floor(x, y, from); for (const [a, b] of [[.12, 0], [-.12, 0], [0, .12], [0, -.12]]) h = Math.max(h, this.ph.floor(x + a, y + b, from)); return h
  }

  /** height for the eyes that fits under whatever is above here and just ahead */
  private headroom(dx: number, dy: number) { let c = 3; for (const k of [0, .28, .5]) c = Math.min(c, this.ph.ceiling(this.x + dx * k, this.y + dy * k, this.z + .95)); return c + .95 }

  /** climbs up for a look; the first step brings the visitor down again */
  climb(p: Omit<Peek, 'k' | 'on'>) { this.peek = { ...p, k: 0, on: true }; this.onStep(.5) }
  down() { if (this.peek?.on) { this.peek.on = false; this.onStep(.4) } }

  private hold(dt: number, w: Wish): Wish {
    const p = this.peek!; if (w.fwd || w.right || w.jump) this.down(); p.k = Math.min(1, Math.max(0, p.k + (p.on ? dt / 1.7 : -dt / 1.0)))
    if (p.on && p.k < 1) { const e = 1 - Math.exp(-dt * 3.2); this.yaw += (((p.yaw - this.yaw + 180) % 360 + 360) % 360 - 180) * e; this.pitch += (p.pitch - this.pitch) * e }
    if (!p.k) { this.peek = null; return w } return { fwd: 0, right: 0, run: false, crouch: false, jump: false }
  }

  update(dt: number, w: Wish) {
    if (this.peek) w = this.hold(dt, w); this.lift = damp(this.lift, 0, 5, dt)
    const ph = this.ph, a = this.yaw * Math.PI / 180, l = Math.max(1, Math.hypot(w.fwd, w.right)), fx = Math.sin(a), fy = Math.cos(a), low = this.eye < 1.3, top = low ? 1.15 : w.run ? 3.6 : 1.75
    const wx = (fx * w.fwd + fy * w.right) / l * top, wy = (fy * w.fwd - fx * w.right) / l * top, k = this.grounded ? 11 : 1.6
    this.vx = damp(this.vx, wx, k, dt); this.vy = damp(this.vy, wy, k, dt); if (Math.abs(this.vx) + Math.abs(this.vy) < .004) this.vx = this.vy = 0
    ph.gather(this.x, this.y, this.z)
    if (w.jump && this.grounded && this.headroom(0, 0) > this.eye + .35) { this.vz = 3.3; this.grounded = false }

    const px = this.x, py = this.y, sp = Math.hypot(this.vx, this.vy), n = Math.max(1, Math.ceil(sp * dt / .07)), h = dt / n; this.bumped = false
    const dirx = sp > .05 ? this.vx / sp : 0, diry = sp > .05 ? this.vy / sp : 0, room = this.headroom(dirx, diry), want = Math.min(w.crouch ? CROUCH : STAND, Math.max(.72, room - .11)); this.eye = damp(this.eye, want, want < this.eye ? 13 : 7, dt)
    for (let i = 0; i < n; i++) {
      this.x += this.vx * h; this.y += this.vy * h
      for (let j = 0; j < 4; j++) { let t = false; for (const z of [STEP + R, .88, Math.min(1.2, this.eye - .22), this.eye - .08]) t = ph.push(this, this.z + z, z > this.eye - .1 ? .13 : R) || t; if (!t) break; this.bumped = true }
      const g = this.support(this.x, this.y, this.z + STEP)
      if (this.grounded) { if (g > this.z - .42) this.z = g; else { this.grounded = false; this.vz = 0 } }
      if (!this.grounded) {
        this.vz -= GRAV * h; let z = this.z + this.vz * h; if (this.vz > 0 && ph.ceiling(this.x, this.y, this.z + this.eye) < .16) { this.vz = 0; z = this.z }
        if (this.vz <= 0 && z <= g) { const hard = Math.min(-this.vz / 5, 1.5); this.z = g; this.grounded = true; this.dip = Math.min(.05 + hard * .16, .30); this.landed = hard; this.vz = 0; this.onStep(.7 + hard * .6) } else this.z = z
      }
    }
    if (this.z < -8) this.place(px, py, this.yaw, this.pitch)                       // never fall out of the world
    // what was really covered: walking into a wall must not leave speed behind
    if (dt > 0) { const rx = (this.x - px) / dt, ry = (this.y - py) / dt; if (this.bumped) { this.vx = rx; this.vy = ry } this.speed = Math.hypot(rx, ry) }
    this.view = this.grounded ? damp(this.view, this.z, Math.abs(this.view - this.z) > .6 ? 30 : 13, dt) : damp(this.view, this.z, 40, dt); this.dip = damp(this.dip, 0, 7, dt)
    if (this.grounded) this.pace(dt, low)
  }

  /** guided walk: carried along a path that is known to be clear; feet, eyes and footsteps work as usual */
  glide(dt: number, x: number, y: number, yaw: number, pitch: number, lift = 0) {
    this.lift = lift; this.peek = null
    const px = this.x, py = this.y, d = Math.hypot(x - px, y - py); this.ph.gather(x, y, this.z); this.x = x; this.y = y; this.yaw = yaw; this.pitch = pitch; this.z = this.support(x, y, this.z + STEP); this.grounded = true; this.bumped = false
    const room = this.headroom(d > 1e-5 ? (x - px) / d : 0, d > 1e-5 ? (y - py) / d : 0), want = Math.min(STAND, Math.max(.72, room - .11)); this.eye = damp(this.eye, want, want < this.eye ? 13 : 7, dt); this.view = damp(this.view, this.z, 9, dt); this.dip = damp(this.dip, 0, 7, dt)
    if (d > .6) { this.view = this.z; this.speed = 0; this.vx = this.vy = 0; return } this.vx = (x - px) / Math.max(dt, 1e-4); this.vy = (y - py) / Math.max(dt, 1e-4); this.speed = damp(this.speed, Math.hypot(this.vx, this.vy), 8, dt); this.pace(dt, false)
  }

  private pace(dt: number, low: boolean) { this.walked += this.speed * dt; const s = low ? .52 : this.speed > 2.4 ? .98 : .68; this.stride += this.speed * dt / s * Math.PI; if (this.walked - this.stepAt > s) { this.stepAt = this.walked; this.onStep(low ? .35 : Math.min(1, .45 + this.speed * .16)) } }

  /** where the eyes are, with a light walking motion */
  camera(): { x: number; y: number; z: number; roll: number } {
    const m = Math.min(this.speed / 1.75, 1.35) * this.bob * (this.grounded ? 1 : 0), a = this.yaw * Math.PI / 180, s = Math.sin(this.stride) * .011 * m, p = this.peek
    const c = { x: this.x + Math.cos(a) * s, y: this.y - Math.sin(a) * s, z: this.view + this.eye + this.lift - this.dip - (.5 - .5 * Math.cos(this.stride * 2)) * .019 * m, roll: Math.sin(this.stride) * .16 * m }
    if (p) { const h = smooth(p.k * 1.7), v = smooth(p.k * 1.25 - .25); c.x += (p.x - c.x) * h; c.y += (p.y - c.y) * h; c.z += (p.z - c.z) * v } return c
  }
}
