/** Picks a picture quality this machine can hold, and keeps the frame rate up by changing how many pixels are drawn. */
export type Level = 'basic' | 'low' | 'medium' | 'high'
export const ORDER: Level[] = ['basic', 'low', 'medium', 'high']
export interface Preset { px: number; dpr: number; samples: number; q: number; shadow: number; aniso: number; bloom: boolean; lite: boolean; full: boolean }
export const PRESETS: Record<Level, Preset> = {
  basic: { px: .23e6, dpr: 1, samples: 0, q: 0, shadow: 1024, aniso: 1, bloom: false, lite: true, full: false },
  low: { px: .93e6, dpr: 1, samples: 0, q: 0, shadow: 2048, aniso: 4, bloom: true, lite: false, full: false },
  medium: { px: 2.1e6, dpr: 1.25, samples: 2, q: 1, shadow: 2048, aniso: 8, bloom: true, lite: false, full: true },
  high: { px: 3.7e6, dpr: 1.5, samples: 4, q: 2, shadow: 4096, aniso: 8, bloom: true, lite: false, full: true },
}

export const isSoftware = (gpu: string) => /swiftshader|llvmpipe|softpipe|software|basic render/i.test(gpu)

export function guess(gpu: string, phone: boolean, memory = 8): Level {
  if (isSoftware(gpu)) return 'basic'
  if (phone) return memory <= 3 || /mali-[gt][5-7]\d\b|adreno.{0,8} [3-5]\d\d|powervr/i.test(gpu) ? 'low' : 'medium'
  if (/nvidia|geforce|rtx|gtx|quadro|radeon (rx|pro)|\brx \d{3,4}|\barc\b|apple m\d/i.test(gpu)) return /\b(gt|mx) ?\d{3}|gtx [4-7]\d\d|quadro (k|m)\d/i.test(gpu) ? 'medium' : 'high'
  if (/iris|vega|radeon(\(tm\))? (6|7|8|graphics)|apple/i.test(gpu)) return 'medium'
  if (/intel|hd graphics|uhd|mali|adreno|videocore/i.test(gpu)) return 'low'
  return 'medium'
}

/** GPU time of a frame, where the browser is willing to tell */
export class GpuClock {
  ms = 0; private ext: { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number } | null; private open: WebGLQuery | null = null; private wait: WebGLQuery[] = []
  constructor(private gl: WebGL2RenderingContext) { this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2') }
  begin() { if (!this.ext || this.open || this.wait.length > 3) return; this.open = this.gl.createQuery(); if (this.open) this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT, this.open) }
  end() {
    if (!this.ext) return; const g = this.gl; if (this.open) { g.endQuery(this.ext.TIME_ELAPSED_EXT); this.wait.push(this.open); this.open = null }
    const q = this.wait[0]; if (q && g.getQueryParameter(q, g.QUERY_RESULT_AVAILABLE)) { this.wait.shift(); const v = g.getQueryParameter(q, g.QUERY_RESULT) / 1e6; g.deleteQuery(q); if (!g.getParameter(this.ext.GPU_DISJOINT_EXT) && v > 0 && v < 400) this.ms = this.ms ? this.ms * .9 + v * .1 : v }
  }
}

export interface Verdict { scale?: number; level?: -1 | 1 }
/** Watches frame times and says when to draw fewer or more pixels, or to change the preset. Knows nothing about WebGL. */
export class Governor {
  scale = 1; floor = .55; private t: number[] = []; private usual = 16; private good = 0; private bad = 0; private top = 1; private patience = 9; private hold = 0; private before = 0; private useless = 0; private raised = false
  constructor(private budget = 1000 / 60) {}
  reset(scale = 1) { this.scale = scale; this.t = []; this.good = this.bad = this.useless = 0; this.top = 1; this.patience = 9; this.hold = 2; this.before = 0; this.raised = false }

  /** ms between frames, GPU time if known (0 = unknown) */
  tick(ms: number, gpu = 0): Verdict | null {
    const away = ms > 260 && ms > this.usual * 3; this.usual += (Math.min(ms, 500) - this.usual) * .2; if (away) { this.t = []; return null }                                    // tab was away, or something was loading; if all are that long, the machine is very slow
    this.t.push(ms); const n = this.t.length; if (n < 40 && (n < 10 || this.t.reduce((a, b) => a + b) < 2500)) return null; const s = this.t.sort((a, b) => a - b), m = s[n >> 1], tail = s[Math.floor(n * .86)]; this.t = []; if (this.hold > 0) { this.hold -= n < 40 ? 2 : 1; return null }
    if (this.before) { if (m > this.before * .95) this.useless++; else this.useless = 0; this.before = 0; if (this.useless >= 2) { this.useless = 0; this.hold = 30; this.scale = this.top = 1; return { scale: 1 } } }      // fewer pixels did not help: the brake is somewhere else
    if (m > this.budget * 1.22 || tail > this.budget * 1.9) {
      if (gpu && gpu < this.budget * .7) return null; this.good = 0; if (this.raised) { this.top = this.scale - .01; this.patience = Math.min(80, this.patience * 2); this.raised = false }
      if (this.scale > this.floor + .01) { this.before = m; this.scale = Math.max(this.floor, this.scale * Math.max(.78, Math.sqrt(this.budget * 1.02 / m))); this.hold = 1; return { scale: this.scale } }
      if (++this.bad >= 3) { this.bad = 0; this.hold = 3; this.scale = .85; this.top = 1; return { level: -1, scale: .85 } } return null
    }
    this.bad = 0; this.good++; const room = gpu ? gpu < this.budget * .62 : this.good > this.patience
    if (room && this.scale < Math.min(1, this.top) - .005) { this.scale = Math.min(1, this.top, this.scale * 1.07); this.good = 0; this.raised = true; this.hold = 1; return { scale: this.scale } }
    if (this.good > 6) this.raised = false; return null
  }
}
