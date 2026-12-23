/** The guided walk: the way the camera went through the house on the day it was filmed. */
export interface Way { x: number; y: number; yaw: number; pitch: number; t: number; z?: number; room?: string; up?: number }     // up: camera held above eye level
export interface Pose { x: number; y: number; yaw: number; pitch: number; up: number }

export class Tour {
  at = 0; on = false; paused = false; readonly total: number; readonly stops: { room: string; t: number }[] = []
  private T: number[] = []; private M: number[][] = []; private V: number[][]; private pace = 0

  constructor(way: Way[]) {
    let t = 0; for (const w of way) { t += w.t; this.T.push(t); if (w.room) this.stops.push({ room: w.room, t }) } this.total = t
    this.V = way.map(w => [w.x, w.y, w.yaw, w.pitch, w.up ?? 0]); const n = way.length, d = (i: number, k: number) => (this.V[i + 1][k] - this.V[i][k]) / Math.max(this.T[i + 1] - this.T[i], 1e-6)
    // speeds at the waypoints: smooth through curves, never overshooting a turn of the head
    for (let i = 0; i < n; i++) this.M.push([0, 1, 2, 3, 4].map(k => {
      if (i === 0 || i === n - 1) return 0; const a = d(i - 1, k), b = d(i, k); if (k < 2) return (this.V[i + 1][k] - this.V[i - 1][k]) / (this.T[i + 1] - this.T[i - 1])
      if (a * b <= 0) return 0; const h0 = this.T[i] - this.T[i - 1], h1 = this.T[i + 1] - this.T[i], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; return (w1 + w2) / (w1 / a + w2 / b)
    }))
  }

  pose(t: number): Pose {
    const T = this.T, n = T.length; t = Math.min(Math.max(t, 0), this.total); let i = 0, j = n - 1; while (j - i > 1) { const m = (i + j) >> 1; if (T[m] <= t) i = m; else j = m }
    const h = Math.max(T[i + 1] - T[i], 1e-6), u = (t - T[i]) / h, a = (1 + 2 * u) * (1 - u) ** 2, b = u * (1 - u) ** 2, c = u * u * (3 - 2 * u), d = u * u * (u - 1), v = [0, 1, 2, 3, 4].map(k => a * this.V[i][k] + b * h * this.M[i][k] + c * this.V[i + 1][k] + d * h * this.M[i + 1][k]); return { x: v[0], y: v[1], yaw: v[2], pitch: v[3], up: v[4] }
  }

  start(at = 0) { this.on = true; this.paused = false; this.at = at; this.pace = 0 }
  stop() { this.on = false; this.paused = false }

  /** moves on; starts and stops gently */
  step(dt: number): Pose { this.pace += ((this.paused ? 0 : 1) - this.pace) * (1 - Math.exp(-dt * 2.6)); this.at = Math.min(this.total, this.at + dt * this.pace); return this.pose(this.at) }

  /** index of the room the walk is in */
  get stop_(): number { let i = 0; while (i + 1 < this.stops.length && this.stops[i + 1].t <= this.at + .05) i++; return i }
  next() { const s = this.stops[this.stop_ + 1]; if (s) { this.at = s.t; this.pace = 0; this.paused = false } return s?.room }
  back() { const i = this.stop_, s = this.stops[this.at - this.stops[i].t > 4 ? i : Math.max(0, i - 1)]; this.at = s.t; this.pace = 0; this.paused = false; return s.room }
}
