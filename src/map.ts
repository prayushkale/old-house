/** The floor plan, drawn from the same boxes the visitor bumps into. */
import type { Manifest } from './assets'
import { boxFrom, type Box } from './physics'
import { PLACES } from './rooms'

const INK = '#14211f', X0 = -13.8, X1 = 16.6, Y0 = -11.8, Y1 = 13.4
const INSIDE = ['kitchen', 'corridor', 'bedroom', 'garage', 'hall', 'cream', 'tq', 'purple', 'store', 'annexA', 'annexB', 'annexC', 'porch', 'shed', 'front', 'lane']
const SHORT: Record<string, string> = { annexA: 'Annex', annexB: 'Annex, middle', annexC: 'Annex, back', porch: 'Porch', garden: 'Garden', shed: 'Shed', front: '', lane: 'Lane', cream: 'Cream room', tq: 'Turquoise room', purple: 'Purple room', hall: 'Hall', store: 'Storeroom' }

export class Plan {
  private boxes: Box[]; private base: HTMLCanvasElement | null = null; private s = 1; private ox = 0; private oy = 0; private key = ''; hot = ''
  constructor(private man: Manifest, private cv: HTMLCanvasElement) { this.boxes = man.col.map(boxFrom).filter(b => b.hi[2] > .57 && b.lo[2] < 1.9 && b.lo[2] > -1.9 && b.hi[0] - b.lo[0] < 40 && b.hi[1] - b.lo[1] < 40 && b.c[0] > X0 && b.c[0] < X1).sort((a, b) => a.hi[2] - b.hi[2]) }          // without the unseen barriers round the edge

  private X = (x: number) => this.ox + (x - X0) * this.s
  private Y = (y: number) => this.oy + (Y1 - y) * this.s

  private layout() {
    const w = this.cv.clientWidth, h = this.cv.clientHeight, d = Math.min(devicePixelRatio || 1, 2), k = `${w}x${h}@${d}`; if (!w || !h) return false; if (k === this.key) return true
    this.key = k; this.cv.width = Math.round(w * d); this.cv.height = Math.round(h * d); this.s = Math.min(this.cv.width / (X1 - X0), this.cv.height / (Y1 - Y0)); this.ox = (this.cv.width - (X1 - X0) * this.s) / 2; this.oy = (this.cv.height - (Y1 - Y0) * this.s) / 2
    const b = this.base = document.createElement('canvas'); b.width = this.cv.width; b.height = this.cv.height; const c = b.getContext('2d')!, R = this.man.meta.rooms ?? {}, s = this.s
    const rect = (lo: number[], hi: number[], f: string, a = 1) => { c.globalAlpha = a; c.fillStyle = f; c.fillRect(this.X(lo[0]), this.Y(hi[1]), (hi[0] - lo[0]) * s, (hi[1] - lo[1]) * s); c.globalAlpha = 1 }
    rect([X0, -10.6], [X1, Y1], '#7d9460', .5); rect([X0, Y0], [X1, -10.6], '#b8b0a0')                                                 // garden and road
    rect([2.6, -10.6], [6.8, -2], '#c9b592', .9); for (const k of INSIDE) if (R[k]) rect(R[k].lo, R[k].hi, PLACES[k].paint)
    for (const q of this.boxes) {
      const t = q.hi[2] - q.lo[2] > 1.6, p = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [q.c[0] + q.ax[0][0] * q.h[0] * i + q.ax[1][0] * q.h[1] * j, q.c[1] + q.ax[0][1] * q.h[0] * i + q.ax[1][1] * q.h[1] * j]); if (Math.abs(q.ax[2][2]) < .8) continue
      c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(this.X(x), this.Y(y)) : c.moveTo(this.X(x), this.Y(y))); c.closePath(); const w = q.hi[0] - q.lo[0], l = q.hi[1] - q.lo[1], inn = INSIDE.some(k => R[k] && q.c[0] > R[k].lo[0] - .3 && q.c[0] < R[k].hi[0] + .3 && q.c[1] > R[k].lo[1] - .3 && q.c[1] < R[k].hi[1] + .3)
      if (t && !inn && w > .15 && w < .9 && l < .9 && q.hi[2] > 1.9 && q.hi[2] - q.lo[2] < 3) { c.beginPath(); c.arc(this.X(q.c[0]), this.Y(q.c[1]), s * .55, 0, 7); c.fillStyle = '#48622f'; c.globalAlpha = .75; c.fill(); continue }                    // a tree; posts are thinner, the electricity pole is taller
      c.fillStyle = t && w > 2.5 && l > 2.5 ? '#8d978f' : INK; c.globalAlpha = t ? 1 : .2; c.fill()
    }
    c.globalAlpha = 1; c.textAlign = 'center'; c.textBaseline = 'middle'; const f = Math.max(10 * d, Math.min(15 * d, s * .42)); c.font = `600 ${f}px Mukta, sans-serif`; c.lineJoin = 'round'
    for (const k of [...INSIDE, 'garden']) { const r = R[k], n = SHORT[k] ?? r?.label ?? ''; if (!r || !n) continue; const x = this.X(k === 'garden' ? -11.2 : k === 'lane' ? 7.0 : (r.lo[0] + r.hi[0]) / 2), y = this.Y(k === 'garden' ? -6 : k === 'lane' ? 1 : (r.lo[1] + r.hi[1]) / 2), w = k === 'garden' || k === 'lane' ? 99 : (r.hi[0] - r.lo[0]) * s * .96, words = c.measureText(n).width > w ? n.split(' ') : [n]
      words.forEach((t, i) => { const yy = y + (i - (words.length - 1) / 2) * f * 1.05; c.strokeStyle = 'rgba(223,233,232,.88)'; c.lineWidth = f * .3; c.strokeText(t, x, yy); c.fillStyle = INK; c.fillText(t, x, yy) }) }
    return true
  }

  draw(me: { x: number; y: number; yaw: number }) {
    if (!this.layout()) return; const c = this.cv.getContext('2d')!, d = this.cv.width / this.cv.clientWidth; c.clearRect(0, 0, this.cv.width, this.cv.height); c.drawImage(this.base!, 0, 0); const R = this.man.meta.rooms ?? {}
    if (this.hot && R[this.hot] && !['roof', 'yard', 'garden', 'far'].includes(this.hot)) { const r = R[this.hot], x = Math.max(this.X(r.lo[0]), 2 * d), y = Math.max(this.Y(r.hi[1]), 2 * d), w = Math.min(this.X(r.hi[0]), this.cv.width - 2 * d) - x, h = Math.min(this.Y(r.lo[1]), this.cv.height - 2 * d) - y; c.strokeStyle = '#e9b23a'; c.lineWidth = 4 * d; c.strokeRect(x, y, w, h) }
    c.save(); c.translate(this.X(me.x), this.Y(me.y)); c.rotate(me.yaw * Math.PI / 180); const r = Math.max(9 * d, this.s * .38); c.beginPath(); c.moveTo(0, -r * 1.35); c.lineTo(r * .9, r); c.lineTo(0, r * .5); c.lineTo(-r * .9, r); c.closePath(); c.fillStyle = '#e9b23a'; c.strokeStyle = '#5a2420'; c.lineWidth = 2.5 * d; c.lineJoin = 'round'; c.fill(); c.stroke(); c.restore()
  }

  /** page position -> place in the house */
  at(px: number, py: number): [number, number] { const b = this.cv.getBoundingClientRect(), d = this.cv.width / b.width; return [((px - b.left) * d - this.ox) / this.s + X0, Y1 - ((py - b.top) * d - this.oy) / this.s] }
}
