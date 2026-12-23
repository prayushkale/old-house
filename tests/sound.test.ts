import assert from 'node:assert/strict'
import { test } from 'node:test'
import { bed, bird, cue, echo, filt, footstep, loudness, make, type Bird, type Cue, type Surface } from '../src/bank.ts'

const FS = 48000, CUES: Record<Cue, number> = { doorOpen: -24, doorClose: -25, doorShut: -20, gateOpen: -24, gateClose: -26, gateShut: -20, locked: -24, switch: -27, starter: -36, torch: -30, tap: -31 }, FEET: Surface[] = ['tile', 'cement', 'stone', 'dirt', 'leaves', 'sheet', 'clay'], BIRDS: Bird[] = ['sparrow', 'bulbul', 'dove', 'barbet', 'crow', 'cricket']
const peak = (x: Float32Array) => x.reduce((a, b) => Math.max(a, Math.abs(b)), 0), pow = (x: Float32Array) => x.reduce((a, b) => a + b * b, 0)
const band = (x: Float32Array, lo: number, hi: number) => { const a = filt('hp', lo, .7, FS), b = filt('hp', lo, .7, FS), c = filt('lp', hi, .7, FS), d = filt('lp', hi, .7, FS); return pow(x.map(v => d(c(b(a(v)))))) }
const sane = (x: Float32Array, what: string) => { assert.ok(x.every(Number.isFinite), what); assert.ok(peak(x) <= .6301, `${what} peak ${peak(x)}`); const dc = x.reduce((a, b) => a + b, 0) / x.length; assert.ok(Math.abs(dc) < .003, `${what} dc ${dc}`); assert.ok(Math.abs(x[x.length - 1]) < .002 && Math.abs(x[0]) < .002, `${what} clicks at its ends`) }

test('loudness meter: a full-scale 997 Hz sine reads -3 LUFS', () => { const x = Float32Array.from({ length: FS }, (_, i) => Math.sin(2 * Math.PI * 997 * i / FS)); assert.ok(Math.abs(loudness(x, FS, .4) + 3.01) < .1) })

test('every cue is clean, at its level, and not shrill', () => {
  for (const [k, l] of Object.entries(CUES)) for (let s = 1; s <= 4; s++) { const x = cue(k as Cue, s, FS); sane(x, `${k} ${s}`); const v = loudness(x, FS); assert.ok(v <= l + .6 && v > l - 7, `${k} ${s}: ${v.toFixed(1)} LUFS, wanted ${l}`); const hard = 10 * Math.log10(band(x, 2000, 6000) / pow(x)); assert.ok(hard < -4, `${k} ${s}: ${hard.toFixed(1)} dB between 2 and 6 kHz`) }
})

test('footsteps: eight different takes for every floor, all equally loud', () => {
  for (const f of FEET) { const t = Array.from({ length: 8 }, (_, i) => footstep(f, i + 1, FS)); t.forEach((x, i) => sane(x, `${f} ${i}`)); const l = t.map(x => loudness(x, FS)); assert.ok(Math.max(...l) - Math.min(...l) < 1.5 && Math.abs(l[0] + 25) < 1.6, `${f}: ${l.map(v => v.toFixed(1))}`); for (let i = 1; i < 8; i++) assert.notDeepEqual(t[i].slice(200, 260), t[i - 1].slice(200, 260))
    const hit = t[0].findIndex(v => Math.abs(v) > peak(t[0]) * .5); assert.ok(hit / FS < .02 || f === 'leaves', `${f} answers after ${(hit / FS * 1000).toFixed(0)} ms`); const small = 10 * Math.log10(band(t[0], 180, 6000) / pow(t[0])); assert.ok(small > -9, `${f} would vanish on laptop speakers (${small.toFixed(1)} dB above 180 Hz)`) }
})

test('birds are finite and quiet, the deep ones also with half the samples', () => { for (const b of BIRDS) for (const fs of ['dove', 'barbet', 'crow'].includes(b) ? [FS, FS / 2] : [FS]) for (let s = 1; s <= 6; s++) sane(bird(b, s, fs), `${b} ${s} at ${fs}`) })

test('the background worker makes the same sounds', () => { const o = { i: 2, fs: FS }; assert.deepEqual(make({ ...o, key: '', kind: 'step', what: 'tile' }), footstep('tile', 3, FS)); assert.deepEqual(make({ ...o, key: '', kind: 'cue', what: 'gateShut' }), cue('gateShut', 3, FS)); assert.deepEqual(make({ ...o, key: '', kind: 'bird', what: 'crow' }), bird('crow', 3, FS)); assert.deepEqual(make({ key: '', i: 31, fs: FS, kind: 'bed', what: '5.3' }), bed(5.3, 31, FS)) })

test('loops join without a step and do not pulse', () => {
  for (const [secs, seed] of [[11.3, 11], [7.9, 23], [5.3, 31]]) {
    const x = bed(secs, seed, FS); assert.ok(peak(x) < 1); let d = 0; for (let i = 1; i < x.length; i++) d = Math.max(d, Math.abs(x[i] - x[i - 1])); assert.ok(Math.abs(x[0] - x[x.length - 1]) <= d)
    const n = Math.floor(x.length / 882), e = Array.from({ length: n }, (_, i) => Math.sqrt(pow(x.subarray(i * 882, i * 882 + 882)))), m = e.reduce((a, b) => a + b) / n, v = e.map(q => q - m), z = v.reduce((a, b) => a + b * b, 0); let worst = 0; for (let k = 25; k < n / 2; k++) { let s = 0; for (let i = 0; i < n; i++) s += v[i] * v[(i + k) % n]; worst = Math.max(worst, s / z) } assert.ok(worst < .3, `envelope repeats: ${worst.toFixed(2)}`)
  }
})

test('room echoes have unit energy and fade out', () => { for (const [rt, first, dark] of [[.55, .008, 9], [.95, .013, 6], [.3, .022, 12]]) for (const x of echo(rt, first, dark, 3, FS)) { assert.ok(Math.abs(pow(x) - 1) < 1e-3); assert.ok(pow(x.subarray(Math.floor(x.length * .8))) < .001) } })
