import assert from 'node:assert/strict'
import { test } from 'node:test'
import { Governor, guess, isSoftware } from '../src/quality.ts'

/** a machine whose frame takes `fixed` ms plus `fill` ms at full size, shown on a 60 Hz screen */
const machine = (g: Governor, fixed: number, fill: number, frames: number, gpu = false) => { const out = { scale: 1, down: 0, ms: 0 }; for (let i = 0; i < frames; i++) { const w = fixed + fill * g.scale ** 2, ms = Math.max(1, Math.ceil(w / (1000 / 60) - .02)) * 1000 / 60, v = g.tick(ms, gpu ? w : 0); if (v?.level) out.down++; out.ms = ms } out.scale = g.scale; return out }

test('a fast machine is left alone', () => { const g = new Governor(), r = machine(g, 2, 6, 6000); assert.deepEqual([r.scale, r.down], [1, 0]) })
test('a slow one gets fewer pixels until it holds 60', () => { const g = new Governor(), r = machine(g, 3, 24, 3000); assert.ok(r.scale < .8 && r.scale >= .55); assert.equal(r.down, 0); assert.ok(r.ms < 17) })
test('it settles instead of see-sawing', () => { const g = new Governor(); machine(g, 3, 24, 9000); let changes = 0, s = g.scale; for (let i = 0; i < 9000; i++) { const w = 3 + 24 * g.scale ** 2; g.tick(Math.ceil(w / (1000 / 60) - .02) * 1000 / 60); if (g.scale !== s) { changes++; s = g.scale } } assert.ok(changes <= 6, `${changes} changes in 150 s`) })
test('a hopeless one steps down a preset', () => assert.ok(machine(new Governor(), 6, 90, 3000).down >= 1))
test('when pixels are not the problem they are given back', () => { const g = new Governor(); let s = 1; for (let i = 0; i < 1200; i++) { g.tick(1000 / 30); s = g.scale } assert.equal(s, 1) })
test('a 30 Hz display with a bored graphics card changes nothing', () => { const g = new Governor(); for (let i = 0; i < 2000; i++) g.tick(1000 / 30, 5); assert.equal(g.scale, 1) })
test('pauses do not count as slow frames', () => { const g = new Governor(); for (let i = 0; i < 2000; i++) g.tick(i % 50 ? 16.7 : 900); assert.equal(g.scale, 1) })
test('a machine that needs a third of a second is noticed too, however uneven it runs', () => { const g = new Governor(); for (let i = 0; i < 60; i++) g.tick((150 + 170 * g.scale ** 2) * [.75, 1, .8, 1.3, .9][i % 5]); assert.ok(g.scale < .8, `${g.scale}`) })
test('coming back to the tab changes nothing, on a slow machine either', () => { for (const ms of [16.7, 90]) { const g = new Governor(1000 / 11); for (let i = 0; i < 2000; i++) g.tick(i % 40 ? ms : 20000); assert.equal(g.scale, 1) } })
test('graphics cards are sorted sensibly', () => {
  const T: [string, boolean, string][] = [['ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 (0x00002504) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'high'], ['ANGLE (Intel, Intel(R) UHD Graphics 620 (0x00003EA0) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'low'], ['ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'medium'], ['ANGLE (AMD, AMD Radeon(TM) Graphics (0x00001638) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'medium'], ['ANGLE (AMD, AMD Radeon RX 6600 (0x000073FF) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'high'], ['ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)', false, 'high'], ['ANGLE (NVIDIA, NVIDIA GeForce GT 1030 (0x00001D01) Direct3D11 vs_5_0 ps_5_0, D3D11)', false, 'medium'], ['Apple GPU', true, 'medium'], ['Mali-G57', true, 'low'], ['Adreno (TM) 740', true, 'medium'], ['ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)', false, 'basic'], ['llvmpipe (LLVM 20.1.2, 256 bits)', false, 'basic']]
  for (const [g, phone, want] of T) assert.equal(guess(g, phone), want, g); assert.ok(isSoftware('Microsoft Basic Render Driver'))
})
