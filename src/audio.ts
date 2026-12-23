/** The sound of the place: birds and wind outside, dulled by the walls inside, footsteps, hinges, switches. Everything is made by bank.ts. */
import type { Vec3 } from './assets'
import { ECHO, make, rng, type Bird, type Cue, type Order, type Surface } from './bank'

type Ctx = AudioContext | OfflineAudioContext
interface Singer { kind: Bird; p: Vec3[]; every: [number, number]; next: number; gain: number; night: boolean }
interface Hum { g: GainNode; lfo: OscillatorNode; band: BiquadFilterNode; tone: OscillatorNode; pan: PannerNode; w: number }

// how much of the outside comes in, which echo answers, how strongly
const AIR: Record<string, [open: number, echo: 'room' | 'hall' | 'yard', wet: number]> = {
  kitchen: [.44, 'room', .20], corridor: [.36, 'room', .30], bedroom: [.34, 'room', .18], garage: [.55, 'room', .26], hall: [.34, 'hall', .30], cream: [.2, 'room', .24], tq: [.18, 'room', .26], purple: [.32, 'room', .26], store: [.4, 'hall', .22],
  annexA: [.4, 'hall', .30], annexB: [.28, 'room', .36], annexC: [.26, 'room', .36], porch: [.88, 'room', .13], shed: [.88, 'yard', .30], roof: [1, 'yard', .06], front: [1, 'yard', .20], lane: [1, 'yard', .18], yard: [1, 'yard', .08], garden: [1, 'yard', .06], far: [1, 'yard', .04],
}
const RATE = 48000, LOW: Bird[] = ['dove', 'barbet', 'crow']                       // deep voices get by with half the samples
const count = (kind: Order['kind'], what: string) => kind === 'step' ? 8 : kind === 'cue' ? (what === 'tap' || what === 'torch' ? 2 : 4) : what === 'cricket' ? 3 : 6
const order = (kind: Order['kind'], what: string, i: number): Order => ({ key: `${kind}:${what}`, i, kind, what, fs: LOW.includes(what as Bird) ? RATE / 2 : RATE })
const answer = (what: string, i: number, fs: number): Order => ({ key: `echo${fs}:${what}`, i, kind: 'echo', what, fs }), answers = (fs: number) => Object.keys(ECHO).flatMap(k => [0, 1].map(i => answer(k, i, fs)))       // echoes have to be made at the rate the speakers run at
const BEDS: [string, number][] = [['11.3', 11], ['7.9', 23], ['5.3', 31]]
const TREES: Vec3[] = [[-10.9, 3.7, 5], [-1.5, -3.2, 4.2], [-9.5, -3.4, 6], [8.8, -5.5, 4.5], [-12.5, -8, 5], [13, 1, 6], [2, 17, 6], [-15, 12, 7], [18, -9, 7]], FAR: Vec3[] = [[-24, 16, 8], [27, 14, 9], [-22, -20, 8], [24, -22, 8], [3, 34, 9]]

export class Sound {
  ctx: Ctx | null = null; refused = 0; played = 0
  private level = .8; private hush = false; private master!: GainNode; private sfx!: GainNode; private ui!: GainNode; private amb!: GainNode; private outside!: BiquadFilterNode; private outG!: GainNode; private wet!: Record<'room' | 'hall' | 'yard', GainNode>
  private made = new Map<string, Float32Array<ArrayBuffer>>(); private coming = new Set<string>(); private due = new Map<string, () => void>(); private asked = false; private bufs = new Map<string, AudioBuffer[]>(); private bags = new Map<string, number[]>(); private r = rng(Date.now() | 0); private gust: { wind: GainNode; leaf: GainNode; leaf2: GainNode; next: number } | null = null; private room = ''; private evening = 0; private fans = new Map<string, Hum>(); private ends: number[] = []
  private singers: Singer[] = [
    { kind: 'sparrow', p: TREES, every: [1.6, 7], next: 1.2, gain: 1, night: false }, { kind: 'sparrow', p: TREES, every: [4, 14], next: 3.5, gain: .7, night: false }, { kind: 'bulbul', p: TREES, every: [5, 17], next: 2.2, gain: 1, night: false },
    { kind: 'dove', p: TREES.slice(3).concat(FAR), every: [16, 48], next: 9, gain: 1.2, night: false }, { kind: 'barbet', p: FAR.concat(TREES.slice(6)), every: [30, 80], next: 20, gain: 1.6, night: false }, { kind: 'crow', p: FAR, every: [22, 70], next: 13, gain: 1.8, night: false },
    { kind: 'cricket', p: [[-7.5, -4.2, .1]], every: [.62, .74], next: 0, gain: 1, night: true }, { kind: 'cricket', p: [[7.4, -4.8, .1]], every: [.83, .95], next: .3, gain: .8, night: true }, { kind: 'cricket', p: [[-10, 6.5, .1]], every: [.5, .56], next: .5, gain: .7, night: true }, { kind: 'cricket', p: [[11, 4.6, .1]], every: [.71, .8], next: .1, gain: .7, night: true },
  ]

  /** has every sound made in the background, those needed first in front; without a worker each is made when it is first heard */
  prepare() {
    if (this.asked) return; this.asked = true
    const all = (kind: Order['kind'], ...what: string[]) => what.flatMap(w => Array.from({ length: count(kind, w) }, (_, i) => order(kind, w, i)))
    this.bank([...answers(RATE), ...BEDS.map(([w, i]) => order('bed', w, i)), ...all('cue', 'tap'), ...all('step', 'leaves', 'dirt', 'stone', 'cement', 'tile'), ...all('bird', 'sparrow', 'bulbul'), ...all('cue', 'doorOpen', 'doorClose', 'doorShut', 'gateOpen', 'gateClose', 'gateShut', 'switch', 'starter', 'locked', 'torch'), ...all('step', 'sheet', 'clay'), ...all('bird', 'dove', 'crow', 'barbet', 'cricket')])
  }
  private bank(list: Order[]) {
    const left = new Set(list.map(o => o.key + o.i)), here = (k: string) => { left.delete(k); this.coming.delete(k); const f = this.due.get(k); this.due.delete(k); f?.() }, alone = () => { for (const k of [...left]) here(k) }; for (const k of left) this.coming.add(k)
    try { const w = new Worker(new URL('./bank.worker.ts', import.meta.url), { type: 'module' }); w.onmessage = (e: MessageEvent<{ key: string; i: number; d: Float32Array<ArrayBuffer> }>) => { const { key, i, d } = e.data; if (!this.bufs.get(key)?.[i]) this.made.set(key + i, d); here(key + i) }; w.onerror = e => { e.preventDefault(); alone() }; w.postMessage(list) } catch { alone() }
  }
  /** calls back at once, or the moment the worker hands the sound over: the press that starts everything must not wait for it */
  private soon(o: Order, then: () => void) { if (this.coming.has(o.key + o.i)) this.due.set(o.key + o.i, then); else then() }

  /** must be called from a key press, click or tap: browsers keep silent until then */
  start(ctx?: Ctx) {
    if (this.ctx) { this.wake(); return }
    try { this.ctx = ctx ?? new AudioContext({ latencyHint: 'interactive' }) } catch { this.refused++; return }
    const c = this.ctx; if (!ctx) { this.prepare(); if (c.sampleRate !== RATE) this.bank(answers(c.sampleRate)) }
    const gain = (v: number, to: AudioNode) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g }, comp = (t: number, k: number, q: number, a: number, e: number) => { const d = c.createDynamicsCompressor(); d.threshold.value = t; d.knee.value = k; d.ratio.value = q; d.attack.value = a; d.release.value = e; return d }
    // glue -> make-up -> limiter -> soft clip: nothing leaves above the ceiling
    const clip = c.createWaveShaper(), n = 2049, curve = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i / (n - 1) * 2 - 1, a = Math.abs(x); curve[i] = Math.sign(x) * (a <= .6 ? a : .6 + .3 * Math.tanh((a - .6) / .3)) } clip.curve = curve; clip.oversample = '2x'; clip.connect(c.destination)
    const lim = comp(-4, 0, 20, .001, .08); lim.connect(clip); const lift = gain(.86, lim), glue = comp(-14, 12, 2, .008, .2); glue.connect(lift); this.master = gain(this.hush ? 0 : this.level ** 1.6, glue)
    this.sfx = gain(1, this.master); this.ui = gain(1, this.master); this.amb = gain(1, this.master)
    this.outG = gain(1, this.amb); this.outside = c.createBiquadFilter(); this.outside.type = 'lowpass'; this.outside.Q.value = .4; this.outside.frequency.value = 16000; this.outside.connect(this.outG)
    const room = (k: string, wait: number) => {
      const v = c.createConvolver(), g = gain(0, v), [l, r] = [0, 1].map(i => answer(k, i, c.sampleRate)), at = (o: Order) => { const x = this.made.get(o.key + o.i) ?? make(o); this.made.delete(o.key + o.i); return x }
      v.normalize = false; v.connect(this.master); this.sfx.connect(g); const fill = () => { const a = at(l), q = c.createBuffer(2, a.length, c.sampleRate); q.copyToChannel(a, 0); q.copyToChannel(at(r), 1); v.buffer = q }; if (ctx) fill(); else this.soon(r, () => setTimeout(fill, wait)); return g            // one after the other, not all with the press
    }
    this.wet = { room: room('room', 180), hall: room('hall', 260), yard: room('yard', 100) }
    const loop = (n: number, type: BiquadFilterType, f: number, q: number, v: number, pan: number, to: AudioNode = this.outside) => { const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(), p = c.createStereoPanner(); s.loop = true; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.value = v; p.pan.value = pan; s.connect(k).connect(g).connect(p).connect(to); beds[n].push(b => { s.buffer = b; s.start(0, this.r() * b.duration * .9) }); return g }
    const beds: ((b: AudioBuffer) => void)[][] = [[], []]
    this.gust = { wind: loop(0, 'lowpass', 380, .5, .16, -.15), leaf: loop(1, 'bandpass', 2900, .55, .05, .55), leaf2: loop(0, 'bandpass', 3700, .6, .04, -.6), next: 0 }
    loop(1, 'lowpass', 210, 1, .07, 0, this.amb)                                                             // the quiet of a closed room is not silence
    beds.forEach((l, i) => { const o = order('bed', ...BEDS[i]); this.soon(o, () => { const b = this.sound(o); for (const f of l) f(b) }) })
    const name = this.room; this.room = ''; this.enter(name || 'yard', true); this.wake()
    addEventListener('visibilitychange', () => { const a = this.ctx; if (a instanceof AudioContext) void (document.hidden ? a.suspend() : a.resume()).catch(() => { this.refused++ }) })
  }

  private wake() { const c = this.ctx; if (c instanceof AudioContext && c.state !== 'running' && !document.hidden) c.resume().catch(() => { this.refused++ }) }
  get silent() { return !this.ctx || (this.ctx instanceof AudioContext && this.ctx.state !== 'running') }

  set volume(v: number) { this.level = v; this.apply() }
  get volume() { return this.level }
  /** quiet while the menu is open */
  set paused(p: boolean) { this.hush = p; this.apply() }
  private apply() { if (this.ctx) this.master.gain.setTargetAtTime(this.hush ? this.level ** 1.6 * .25 : this.level ** 1.6, this.ctx.currentTime, .12) }

  private sound(o: Order): AudioBuffer {
    let b = this.bufs.get(o.key); if (!b) { b = []; this.bufs.set(o.key, b) } if (b[o.i]) return b[o.i]
    const x = this.made.get(o.key + o.i) ?? make(o), q = this.ctx!.createBuffer(1, x.length, o.fs); this.made.delete(o.key + o.i); q.copyToChannel(x, 0); return b[o.i] = q
  }

  /** the next take, never the same twice in a row */
  private takes(kind: Order['kind'], what: string) {
    const key = `${kind}:${what}`, n = count(kind, what); let bag = this.bags.get(key); if (!bag?.length) { const last = bag?.length === 0 ? (this.bags.get(key + '!')?.[0] ?? -1) : -1; bag = Array.from({ length: n }, (_, i) => i).sort(() => this.r() - .5); if (n > 1 && bag[n - 1] === last) bag.unshift(bag.pop()!); this.bags.set(key, bag) }
    const i = bag.pop()!; this.bags.set(key + '!', [i]); return this.sound(order(kind, what, i))
  }

  private voice(b: AudioBuffer, to: AudioNode, gain: number, rate: number, p: Vec3 | null, ref: number, roll: number, at?: number) {
    const c = this.ctx!, t = at ?? c.currentTime; this.ends = this.ends.filter(e => e > c.currentTime); if (this.ends.length > 40) return; this.ends.push(t + b.duration / rate); this.played++
    const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = gain; s.connect(g)
    if (p) { const n = c.createPanner(); n.panningModel = 'equalpower'; n.distanceModel = 'inverse'; n.refDistance = ref; n.rolloffFactor = roll; n.positionX.value = p[0]; n.positionY.value = p[1]; n.positionZ.value = p[2]; g.connect(n).connect(to) } else g.connect(to)
    s.start(t); s.onended = () => { s.disconnect(); g.disconnect() }
  }

  play(k: Cue, p?: Vec3, gain = 1, at?: number) { if (!this.ctx) return; this.voice(this.takes('cue', k), k === 'tap' ? this.ui : this.sfx, gain, .97 + this.r() * .06, p ?? null, 1.6, .9, at) }
  step(s: Surface, strength: number, at?: number) { if (!this.ctx) return; this.voice(this.takes('step', s), this.sfx, Math.max(.2, strength) * (.88 + this.r() * .24), .94 + this.r() * .12, null, 1, 1, at) }

  /** walls between the visitor and the garden */
  enter(room: string, now = false) {
    if (room === this.room) return; this.room = room; const c = this.ctx; if (!c) return; const [open, kind, wet] = AIR[room] ?? AIR.yard, k = now ? .01 : .35
    this.outside.frequency.setTargetAtTime(420 * (16000 / 420) ** (open ** 1.15), c.currentTime, k); this.outG.gain.setTargetAtTime(.16 + .84 * open ** 1.4, c.currentTime, k); for (const [n, g] of Object.entries(this.wet)) g.gain.setTargetAtTime(n === kind ? wet : 0, c.currentTime, k)
  }

  /** once a frame: ears follow the eyes */
  listen(p: Vec3, yaw: number, pitch: number, evening: number) {
    const c = this.ctx; if (!c) return; this.evening = evening; const l = c.listener, a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, f = [Math.sin(a) * Math.cos(b), Math.cos(a) * Math.cos(b), Math.sin(b)], u = [-Math.sin(a) * Math.sin(b), -Math.cos(a) * Math.sin(b), Math.cos(b)]
    if (l.positionX) { l.positionX.value = p[0]; l.positionY.value = p[1]; l.positionZ.value = p[2]; l.forwardX.value = f[0]; l.forwardY.value = f[1]; l.forwardZ.value = f[2]; l.upX.value = u[0]; l.upY.value = u[1]; l.upZ.value = u[2] }
    else { const o = l as unknown as { setPosition(x: number, y: number, z: number): void; setOrientation(...v: number[]): void }; o.setPosition(...p); o.setOrientation(f[0], f[1], f[2], u[0], u[1], u[2]) }
  }

  /** birds, crickets and gusts are planned a moment ahead on the audio clock */
  tick(now = this.ctx?.currentTime ?? 0) {
    const c = this.ctx, g = this.gust; if (!c || !g || (c instanceof AudioContext && c.state !== 'running')) return
    if (now >= g.next) { const v = this.r() ** 2, d = 2.2 + this.r() * 3.5; g.wind.gain.setTargetAtTime(.10 + v * .20, now, d / 3); g.leaf.gain.setTargetAtTime(.022 + v * .075, now, d / 3); g.leaf2.gain.setTargetAtTime(.018 + this.r() ** 2 * .06, now, d / 3); g.next = now + d }
    for (const s of this.singers) {
      if (now + .15 < s.next) continue; const at = Math.max(now, s.next), [a, b] = s.every, k = s.night ? this.evening : 1 - this.evening; s.next = at + a + (b - a) * this.r() ** (s.night ? 1 : 1.4); if (k < .05) continue
      const p = s.p[Math.floor(this.r() * s.p.length)], q: Vec3 = s.night ? p : [p[0] + (this.r() - .5) * 3, p[1] + (this.r() - .5) * 3, p[2] + this.r() * 1.5]; this.voice(this.takes('bird', s.kind), this.outside, s.gain * k * (.6 + this.r() * .4), .96 + this.r() * .08, q, 7, .8, at)
    }
  }

  /** a ceiling fan: air chopped by three blades over the drone of its motor */
  fan(id: string, p: Vec3, w: number, top: number) {
    const c = this.ctx; if (!c) return; let h = this.fans.get(id)
    if (w < .1) { if (h) { h.g.gain.setTargetAtTime(0, c.currentTime, .1); const q = h; this.fans.delete(id); setTimeout(() => { for (const n of [q.g, q.lfo, q.band, q.tone, q.pan]) n.disconnect(); q.lfo.stop(); q.tone.stop() }, 800) } return }
    if (!h) {
      const s = c.createBufferSource(), band = c.createBiquadFilter(), chop = c.createGain(), lfo = c.createOscillator(), depth = c.createGain(), tone = c.createOscillator(), tg = c.createGain(), g = c.createGain(), pan = c.createPanner(); s.buffer = this.sound(order('bed', ...BEDS[2])); s.loop = true; band.type = 'bandpass'; band.Q.value = .5; chop.gain.value = .7; depth.gain.value = .3; lfo.connect(depth).connect(chop.gain); tone.type = 'triangle'; tg.gain.value = .035; pan.panningModel = 'equalpower'; pan.refDistance = 1.2; pan.rolloffFactor = 1.1; pan.positionX.value = p[0]; pan.positionY.value = p[1]; pan.positionZ.value = p[2]
      g.gain.value = 0; s.connect(band).connect(chop).connect(g); tone.connect(tg).connect(g); g.connect(pan).connect(this.sfx); s.start(0, this.r() * 4); lfo.start(); tone.start(); lfo.onended = () => s.stop(); h = { g, lfo, band, tone, pan, w: 0 }; this.fans.set(id, h)
    }
    const k = w / top; if (Math.abs(w - h.w) > .02 * top || k > .99 !== h.w / top > .99) { h.w = w; const t = c.currentTime; h.g.gain.setTargetAtTime(.34 * k * k, t, .1); h.lfo.frequency.setTargetAtTime(3 * w / (2 * Math.PI), t, .1); h.band.frequency.setTargetAtTime(170 + 420 * k, t, .1); h.tone.frequency.setTargetAtTime(20 + 78 * k, t, .1) }
  }
}
