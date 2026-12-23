/** Every sound of the house, synthesised on the spot: no recordings and nothing to download.
 *  Pure functions from a seed to samples, so the tests can measure them. */
export type Surface = 'tile' | 'cement' | 'stone' | 'dirt' | 'leaves' | 'sheet' | 'clay'
export type Cue = 'doorOpen' | 'doorClose' | 'doorShut' | 'gateOpen' | 'gateClose' | 'gateShut' | 'locked' | 'switch' | 'starter' | 'torch' | 'tap'
export type Bird = 'sparrow' | 'bulbul' | 'dove' | 'barbet' | 'crow' | 'cricket'
type Rng = () => number
type Mode = [freq: number, decay: number, gain: number]

const TAU = Math.PI * 2
export const rng = (s: number): Rng => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }

export function filt(kind: 'lp' | 'hp' | 'bp', f: number, q: number, fs: number) {
  const w = TAU * Math.min(f, fs * .45) / fs, c = Math.cos(w), a = Math.sin(w) / (2 * q), n = 1 + a, b0 = (kind === 'lp' ? (1 - c) / 2 : kind === 'hp' ? (1 + c) / 2 : a) / n, b1 = (kind === 'lp' ? 1 - c : kind === 'hp' ? -1 - c : 0) / n, b2 = kind === 'bp' ? -b0 : b0, a1 = -2 * c / n, a2 = (1 - a) / n
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0; return (x: number) => { const y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y }
}

/** loudness as the ear weighs it (ITU-R BS.1770), loudest `win` seconds */
export function loudness(x: Float32Array, fs: number, win = .2) {
  let K = Math.tan(Math.PI * 1681.97445 / fs), Q = .70717524; const V = 10 ** (3.99984385 / 20), W = V ** .49966677, d = 1 + K / Q + K * K, b = [(V + W * K / Q + K * K) / d, 2 * (K * K - V) / d, (V - W * K / Q + K * K) / d], a = [2 * (K * K - 1) / d, (1 - K / Q + K * K) / d]
  K = Math.tan(Math.PI * 38.1354709 / fs); Q = .50032704; const e = 1 + K / Q + K * K, c = [2 * (K * K - 1) / e, (1 - K / Q + K * K) / e]
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0, z1 = 0, z2 = 0; const n = Math.max(1, Math.round(fs * .05)), sums: number[] = []; let s = 0
  for (let i = 0; i < x.length; i++) { const v = x[i], y = b[0] * v + b[1] * x1 + b[2] * x2 - a[0] * y1 - a[1] * y2, z = y - 2 * y1 + y2 - c[0] * z1 - c[1] * z2; x2 = x1; x1 = v; y2 = y1; y1 = y; z2 = z1; z1 = z; s += z * z; if ((i + 1) % n === 0) { sums.push(s); s = 0 } }
  sums.push(s); const k = Math.max(1, Math.round(win / .05)); let best = 0; for (let i = 0; i < sums.length; i++) { let q = 0; for (let j = i; j < Math.min(i + k, sums.length); j++) q += sums[j]; best = Math.max(best, q) }
  return -.691 + 10 * Math.log10(best / (k * n) + 1e-12)
}

class Clip {
  d: Float32Array
  constructor(public fs: number, secs: number, public r: Rng) { this.d = new Float32Array(Math.ceil(secs * fs)) }
  /** a struck object: a few ringing modes */
  strike(at: number, amp: number, modes: Mode[], bend = 0) {
    const { d, fs } = this, i0 = Math.round(at * fs)
    for (const [f, dec, g] of modes) { let ph = 0; const n = Math.min(d.length - i0, Math.ceil(dec * 7 * fs)), k = Math.exp(-1 / (dec * fs)), up = Math.max(8, .0006 * fs); let e = amp * g; for (let i = 0; i < n; i++) { d[i0 + i] += Math.sin(ph) * e * Math.min(1, i / up); ph += TAU * f * (1 + bend * Math.exp(-i / (.012 * fs))) / fs; e *= k } }
  }
  /** a puff of filtered noise */
  hiss(at: number, amp: number, dec: number, lp: number, hp = 40, rise = .001) {
    const { d, fs, r } = this, a = filt('lp', lp, .7, fs), b = filt('hp', hp, .7, fs), i0 = Math.round(at * fs), n = Math.min(d.length - i0, Math.ceil((rise + dec * 6) * fs)); for (let i = 0; i < n; i++) { const t = i / fs; d[i0 + i] += b(a(r() * 2 - 1)) * amp * (t < rise ? t / rise : Math.exp((rise - t) / dec)) }
  }
  /** grit, gravel, dry leaves: a scatter of tiny snaps */
  grains(at: number, dur: number, n: number, amp: number, lo: number, hi: number, len: number) {
    const { d, fs, r } = this; for (let k = 0; k < n; k++) { const t = at + dur * (r() + r()) / 2, f = lo * (hi / lo) ** r(), a = amp * r() ** 2.2, m = Math.ceil(len * (.5 + r()) * fs), b = filt('bp', f, 1.4, fs), i0 = Math.round(t * fs); for (let i = 0; i < m * 4 && i0 + i < d.length; i++) d[i0 + i] += b(i < m ? (r() * 2 - 1) * (1 - i / m) : 0) * a * 3 }
  }
  /** stick and slip: a hinge that wants oil. A train of small snaps rings the wood or the iron it hangs on */
  creak(at: number, secs: number, amp: number, lo: number, hi: number, modes: Mode[], bursts: number) {
    const { d, fs, r } = this, n = Math.ceil(secs * fs), x = new Float32Array(n), b = Array.from({ length: bursts }, (_, i) => ({ c: (i + .3 + r() * .5) / bursts, w: (.22 + r() * .25) / bursts, a: .45 + r() * .55, f: lo + (hi - lo) * r(), s: (r() - .4) * .9 })); let t = .004, ph = r() * 9
    while (t < secs) { const u = t / secs; let e = 0, f = 0; for (const q of b) { const k = Math.exp(-(((u - q.c) / q.w) ** 2)) * q.a; e += k; f += k * q.f * (1 + q.s * (u - q.c) / q.w * .3) } ph += .31; f = (e > .001 ? f / e : lo) * (1 + .07 * Math.sin(ph) + (r() - .5) * .10); const i = Math.floor(t * fs), g = Math.min(1, e) * (.65 + .35 * r()); if (i < n - 2) { x[i] += g; x[i + 1] -= g * .6 } t += 1 / Math.max(f, 20) }
    const fl = modes.map(([f, q, g]) => [filt('bp', f * (.97 + r() * .06), q, fs), g] as const), i0 = Math.round(at * fs); for (let i = 0; i < n && i0 + i < d.length; i++) { let y = 0; for (const [q, g] of fl) y += q(x[i]) * g; d[i0 + i] += y * amp * 9 }
  }
  /** a note that bends from f0 over f1 to f2 */
  note(at: number, dur: number, f0: number, f1: number, f2: number, amp: number, harm: number[] = [1], trem = 0, breath = 0) {
    const { d, fs, r } = this, i0 = Math.round(at * fs), n = Math.min(d.length - i0, Math.ceil(dur * fs)); let ph = 0; const bp = filt('bp', f1, 2, fs)
    for (let i = 0; i < n; i++) { const u = i / n, f = (1 - u) * (1 - u) * f0 + 2 * u * (1 - u) * f1 + u * u * f2; ph += TAU * f / fs; let y = 0; for (let k = 0; k < harm.length; k++) y += Math.sin(ph * (k + 1)) * harm[k]; const e = Math.min(1, u / .16) * Math.min(1, (1 - u) / .35); d[i0 + i] += (y + (breath ? bp(r() * 2 - 1) * breath * 4 : 0)) * amp * e * e * (3 - 2 * e) * (1 - trem * (.5 + .5 * Math.sin(TAU * 27 * i / fs))) }
  }
  /** set to a loudness, never above -4 dB peak, silent at both ends */
  out(lufs: number, tail = .02) {
    const { d, fs } = this, n = d.length, m = Math.min(Math.round(tail * fs), n >> 1); for (let i = 0; i < m; i++) d[n - 1 - i] *= i / m; for (let i = 0; i < 16; i++) d[i] *= i / 16; let hi = 1e-9; for (const v of d) hi = Math.max(hi, Math.abs(v))
    const g = Math.min(10 ** ((lufs - loudness(d, fs)) / 20), .63 / hi); for (let i = 0; i < n; i++) d[i] *= g; return d
  }
}

const vary = (m: Mode[], r: Rng, k = .06): Mode[] => m.map(([f, d, g]) => [f * (1 + (r() - .5) * k * 2), d * (.85 + r() * .3), g * (.75 + r() * .5)])
const WOOD: Mode[] = [[74, .085, 1], [121, .07, .85], [236, .05, .6], [415, .034, .42], [690, .02, .24], [1120, .011, .12]]
const IRON: Mode[] = [[1850, .03, .8], [2740, .024, .6], [3900, .016, .35], [5600, .009, .14]]
const CLANG: Mode[] = [[118, .10, .9], [212, .22, .8], [387, .34, .75], [612, .30, .55], [934, .22, .42], [1410, .15, .26], [2140, .09, .14], [3060, .05, .06]]
const HINGE: Mode[] = [[330, 9, 1], [590, 12, .85], [940, 14, .6], [1430, 13, .36], [2150, 10, .16]], SQUEAL: Mode[] = [[540, 16, 1], [905, 22, .8], [1420, 22, .42], [2230, 18, .16]]

const FEET: Record<Surface, { body: Mode[]; sole: [number, number, number]; tick: Mode[]; grit: [n: number, amp: number, lo: number, hi: number, len: number]; secs: number }> = {
  tile: { body: [[128, .026, 1], [262, .018, .55], [470, .011, .3]], sole: [.016, 1500, .5], tick: [[1180, .006, .34], [1960, .0045, .22], [3150, .003, .10]], grit: [5, .10, 1500, 4200, .0016], secs: .30 },
  cement: { body: [[112, .028, 1], [226, .020, .62], [405, .012, .36]], sole: [.020, 1150, .55], tick: [[880, .006, .20], [1450, .004, .10]], grit: [12, .16, 900, 3400, .002], secs: .30 },
  stone: { body: [[118, .027, 1], [240, .02, .6], [430, .012, .36]], sole: [.018, 1300, .5], tick: [[1040, .006, .26], [1700, .004, .14]], grit: [24, .26, 900, 4200, .0022], secs: .34 },
  dirt: { body: [[88, .032, .8], [176, .026, .75], [310, .015, .45]], sole: [.034, 760, 1.1], tick: [], grit: [50, .34, 420, 2500, .003], secs: .36 },
  leaves: { body: [[82, .034, .8], [165, .025, .5]], sole: [.034, 700, .6], tick: [], grit: [120, .5, 1000, 5200, .0024], secs: .46 },
  sheet: { body: [[96, .06, 1], [163, .09, .9], [291, .08, .7], [498, .06, .42], [820, .035, .2]], sole: [.014, 1400, .3], tick: [[1340, .012, .14], [2210, .008, .07]], grit: [8, .10, 900, 3200, .002], secs: .5 },
  clay: { body: [[132, .022, 1], [286, .02, .6]], sole: [.014, 1500, .4], tick: [[760, .014, .5], [1240, .011, .4], [1980, .008, .2]], grit: [14, .18, 1000, 3600, .002], secs: .36 },
}

export function footstep(s: Surface, seed: number, fs: number) {
  const r = rng(seed * 7919 + s.length * 101 + s.charCodeAt(0)), q = FEET[s], c = new Clip(fs, q.secs, r), toe = .072 + r() * .05
  c.strike(.004, 1, vary(q.body, r), .28); c.hiss(.004, q.sole[2], q.sole[0], q.sole[1]); if (q.tick.length) c.strike(.004, .8 + r() * .4, vary(q.tick, r, .12))
  c.strike(toe, .34 + r() * .16, vary(q.body, r).map(([f, d, g]) => [f * 1.22, d * .8, g] as Mode), .15); c.hiss(toe, q.sole[2] * .5, q.sole[0] * 1.3, q.sole[1] * 1.15, 90, .008); if (q.tick.length) c.strike(toe + .006, .3, vary(q.tick, r, .12))
  c.grains(.002, toe + (s === 'leaves' ? .2 : .07), Math.round(q.grit[0] * (.7 + r() * .6)), q.grit[1], q.grit[2], q.grit[3], q.grit[4]); return c.out(-25)
}

export function cue(k: Cue, seed: number, fs: number): Float32Array {
  const r = rng(seed * 104729 + k.length * 7 + k.charCodeAt(4)), chain = (c: Clip, at: number, dur: number, n: number, a: number) => { for (let i = 0; i < n; i++) c.strike(at + dur * r(), a * (.4 + .6 * r()), vary(IRON, r, .14)) }
  switch (k) {
    case 'doorOpen': { const c = new Clip(fs, 1.35, r); c.strike(.004, .55, vary(WOOD.slice(2), r)); chain(c, .003, .05, 3, .16); c.creak(.09, 1.1, 1, 62, 170, HINGE, 3); c.hiss(.06, .02, .5, 420, 60, .3); return c.out(-24, .1) }
    case 'doorClose': { const c = new Clip(fs, 1.2, r); c.creak(.02, 1.0, 1, 74, 190, HINGE, 2); c.hiss(.02, .02, .5, 420, 60, .3); return c.out(-25, .1) }
    case 'doorShut': { const c = new Clip(fs, .75, r); c.strike(.003, 1, vary(WOOD, r), .2); c.hiss(.003, .5, .022, 700); c.strike(.055 + r() * .02, .3, vary(WOOD, r)); chain(c, .02, .16, 5, .10); return c.out(-20, .1) }
    case 'gateOpen': { const c = new Clip(fs, 1.9, r); chain(c, .004, .11, 5, .4); c.strike(.12, .5, vary(CLANG.slice(1), r)); c.creak(.2, 1.55, .8, 190, 400, SQUEAL, 4); return c.out(-24, .15) }
    case 'gateClose': { const c = new Clip(fs, 1.7, r); c.creak(.02, 1.5, .8, 210, 430, SQUEAL, 3); return c.out(-26, .15) }
    case 'gateShut': { const c = new Clip(fs, 1.9, r); c.strike(.003, 1, vary(CLANG, r), .04); c.hiss(.003, .3, .012, 1400); c.strike(.085 + r() * .03, .42, vary(CLANG, r)); c.strike(.2 + r() * .04, .17, vary(CLANG, r)); chain(c, .02, .3, 5, .09); return c.out(-20, .3) }
    case 'locked': { const c = new Clip(fs, .7, r); for (let i = 0; i < 3; i++) { const t = .004 + i * (.12 + r() * .03); c.strike(t, .8 - i * .15, vary(WOOD.slice(1), r)); chain(c, t, .05, 3, .28) } return c.out(-24, .1) }
    case 'switch': { const c = new Clip(fs, .12, r), m: Mode[] = [[410, .012, .7], [1240, .006, .7], [2360, .0035, .45], [3900, .002, .2]]; c.strike(.002, .5, vary(m, r)); c.strike(.013 + r() * .004, 1, vary(m, r)); return c.out(-27) }
    case 'starter': { const c = new Clip(fs, .25, r), m: Mode[] = [[1520, .03, .6], [2480, .022, .4], [3710, .012, .16]]; c.strike(.002, 1, vary(m, r)); return c.out(-36) }
    case 'torch': { const c = new Clip(fs, .1, r), m: Mode[] = [[620, .008, .7], [1720, .004, .6], [2900, .002, .25]]; c.strike(.002, .7, vary(m, r)); c.strike(.018, .5, vary(m, r)); return c.out(-30) }
    case 'tap': { const c = new Clip(fs, .16, r); c.strike(.002, 1, vary([[392, .022, 1], [784, .012, .35], [1570, .006, .12]], r, .02)); return c.out(-31) }
  }
}

export function bird(k: Bird, seed: number, fs: number): Float32Array {
  const r = rng(seed * 15485863 + k.charCodeAt(0) * 31 + k.length)
  switch (k) {
    case 'sparrow': { const n = 1 + Math.floor(r() * 4), c = new Clip(fs, n * .2 + .15, r); let t = .01; const f = 3300 + r() * 500; for (let i = 0; i < n; i++) { const d = .05 + r() * .04; c.note(t, d, f * 1.22, f * .92, f * (1.02 + r() * .15), .6 + r() * .4, [1, .16]); t += d + .06 + r() * .08 } return c.out(-29) }
    case 'bulbul': { const n = 3 + Math.floor(r() * 3), c = new Clip(fs, n * .19 + .25, r); let t = .01, f = 1900 + r() * 350; for (let i = 0; i < n; i++) { const d = .075 + r() * .085, g = f * (.86 + r() * .4); c.note(t, d, f, (f + g) / 2 * (1.04 + r() * .12), g, .65 + r() * .35, [1, .1, .03], .15); f = Math.min(2900, Math.max(1500, g)); t += d + .02 + r() * .06 } return c.out(-29) }
    case 'dove': { const m = 2 + Math.floor(r() * 2), c = new Clip(fs, m * 1.35 + .1, r), f = 440 + r() * 60; for (let i = 0; i < m; i++) { const t = .02 + i * 1.32; c.note(t, .15, f * .93, f * 1.03, f, .7, [1, .13, .05]); c.note(t + .24, .15, f * .94, f * 1.04, f, .75, [1, .13, .05]); c.note(t + .46, .52, f * .98, f * 1.07, f * .92, 1, [1, .16, .06], .7) } return c.out(-31) }
    case 'barbet': { const n = 7 + Math.floor(r() * 7), gap = .58 + r() * .1, c = new Clip(fs, n * gap + .2, r), f = 640 + r() * 80; for (let i = 0; i < n; i++) c.note(.01 + i * gap, .07, f * 1.05, f, f * .97, Math.min(1, .5 + i * .15), [1, .2, .05]); return c.out(-33) }
    case 'crow': { const n = 2 + Math.floor(r() * 2), c = new Clip(fs, n * .62 + .1, r), f = 465 + r() * 70; for (let i = 0; i < n; i++) c.note(.01 + i * (.5 + r() * .1), .25 + r() * .06, f * 1.04, f * 1.12, f * .86, .8, [.5, .9, 1, .75, .35, .14, .05], .25, .22); return c.out(-32) }
    case 'cricket': { const c = new Clip(fs, .22, r), f = 4150 + r() * 500; for (let i = 0; i < 3; i++) c.note(.006 + i * .034, .026, f, f, f * .99, 1, [1]); return c.out(-38) }
  }
}

/** pinkish noise that can loop: its end is folded over its beginning */
export function bed(secs: number, seed: number, fs: number) {
  const n = Math.round(secs * fs), m = Math.round(.6 * fs), r = rng(seed), x = new Float32Array(n + m), b = [0, 0, 0]; for (let i = 0; i < x.length; i++) { const w = r() * 2 - 1; b[0] = .99765 * b[0] + w * .099046; b[1] = .963 * b[1] + w * .2965164; b[2] = .57 * b[2] + w * 1.0526913; x[i] = (b[0] + b[1] + b[2] + w * .1848) * .05 }
  const o = x.slice(0, n); for (let i = 0; i < m; i++) { const u = i / m; o[i] = x[i] * Math.sqrt(u) + x[n + i] * Math.sqrt(1 - u) } return o
}

/** one sound, as it is asked for: the i-th take of a kind */
export interface Order { key: string; i: number; kind: 'step' | 'cue' | 'bird' | 'bed' | 'echo'; what: string; fs: number }
/** how the three kinds of place answer: seconds until silent, first reflection, how fast it darkens, seed */
export const ECHO: Record<string, [number, number, number, number]> = { room: [.55, .008, 9, 3], hall: [.95, .013, 6, 5], yard: [.3, .022, 12, 7] }
export const make = (o: Order): Float32Array<ArrayBuffer> => (o.kind === 'step' ? footstep(o.what as Surface, o.i + 1, o.fs) : o.kind === 'cue' ? cue(o.what as Cue, o.i + 1, o.fs) : o.kind === 'bird' ? bird(o.what as Bird, o.i + 1, o.fs) : o.kind === 'echo' ? ear(...ECHO[o.what], o.fs, o.i) : bed(+o.what, o.i, o.fs)) as Float32Array<ArrayBuffer>

/** what a clap would leave behind in a room: two ears, early echoes, then a fading, darkening tail */
export const echo = (rt: number, first: number, dark: number, seed: number, fs: number) => [0, 1].map(e => ear(rt, first, dark, seed, fs, e)) as [Float32Array, Float32Array]
function ear(rt: number, first: number, dark: number, seed: number, fs: number, e: number) {
    const n = Math.ceil(rt * 1.1 * fs), r = rng(seed + e * 977), d = new Float32Array(n); let lp = 0, s = 0; for (let i = 0; i < n; i++) { const t = i / fs, k = Math.min(.95, Math.exp(-t * dark) * .75 + .06); lp += (r() * 2 - 1 - lp) * k; d[i] = t < first ? 0 : lp * Math.exp(-6.9 * t / rt) * Math.min(1, (t - first) / .02 + .15) }
    for (let j = 0; j < 7; j++) { const i = Math.round((first * (1 + j * .62) + r() * .003) * fs); if (i < n) d[i] += (r() < .5 ? -1 : 1) * .9 * .72 ** j } for (const v of d) s += v * v; const g = 1 / Math.sqrt(s); for (let i = 0; i < n; i++) d[i] *= g; return d
}
