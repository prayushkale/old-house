import * as THREE from 'three'
import type { DoorNode, Manifest, MeshRec, RoomInfo } from './assets'
import { NL, NR, depthFrag, depthVert, dustFrag, dustVert, skyFrag, skyVert, surfaceFrag, surfaceVert } from './shaders'

export const SUN = new THREE.Vector3(-.552, .656, .515).normalize()         // towards the sun, 11 AM in December
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
/** house frame (x right, y into the house, z up) -> three.js */
export const H = (x: number, y: number, z: number) => v3(x, z, -y)

/** Shared uniforms: every material references these same objects. */
export const U = {
  tAlb: { value: null as THREE.Texture | null }, tNrm: { value: null as THREE.Texture | null }, tDec: { value: null as THREE.Texture | null }, tEnv: { value: null as THREE.Texture | null },
  tLm: { value: null as THREE.Texture | null }, tLc: { value: null as THREE.Texture | null }, tLq: { value: null as THREE.Texture | null }, tLd: { value: null as THREE.Texture | null }, tLp: { value: null as THREE.Texture | null }, tSh: { value: null as THREE.Texture | null }, tShC: { value: null as THREE.Texture | null },
  uCam: { value: v3() }, uSunD: { value: SUN.clone() }, uSunC: { value: v3(1, .9, .76) }, uSkyA: { value: v3(.92, .98, 1.08) }, uSkyB: { value: v3(.42, .38, .32) }, uFog: { value: v3(.78, .86, .95) },
  uShM: { value: new THREE.Matrix4() }, uShP: { value: new THREE.Vector4(1 / 4096, 32, 40, 1) },
  uMat: { value: Array.from({ length: NL }, () => new THREE.Vector4(0, 1, .5, 0)) }, uRoom: { value: Array.from({ length: NR }, () => new THREE.Vector4(1, 1, 1, .2)) },
  uRLo: { value: Array.from({ length: NR }, () => v3(-500, -500, -500)) }, uRHi: { value: Array.from({ length: NR }, () => v3(500, 500, 500)) }, uRC: { value: Array.from({ length: NR }, () => v3()) },
  uDay: { value: 1 }, uTime: { value: 0 }, uHas: { value: 0 }, uTorch: { value: 0 }, uTorD: { value: v3(0, 0, -1) }, uFogD: { value: .0024 }, uAnis: { value: 1 }, uQ: { value: 2 }, uEnvN: { value: 0 }, uDust: { value: 0 }, uPx: { value: 900 },
}

export interface Item { rec: MeshRec; mesh: THREE.Mesh; depth?: THREE.Mesh; room: string; index: number }

export class World {
  scene = new THREE.Scene(); root = new THREE.Group(); nodes = new Map<string, THREE.Group>(); items: Item[] = []
  sunCam = new THREE.OrthographicCamera(); shadow!: THREE.WebGLRenderTarget; private soft!: THREE.WebGLRenderTarget; shadowDirty = true; sky: THREE.Mesh; dust: THREE.Points

  constructor(public man: Manifest) {
    this.root.rotation.x = -Math.PI / 2; this.scene.add(this.root); this.scene.matrixWorldAutoUpdate = true
    for (const [k, n] of Object.entries(man.nodes)) { const g = new THREE.Group(); g.name = k; g.position.set(...n.p); this.nodes.set(k, g); this.root.add(g) }
    for (const m of man.mats) if (m.layer < NL) U.uMat.value[m.layer].set(m.metal, m.nrm, m.spec, m.norm ? 1 : 0)
    man.rooms.forEach((r, i) => { const q = man.meta.rooms?.[r]; if (!q || i >= NR) return; const a = H(...q.lo), b = H(...q.hi), out = q.outdoor; U.uRLo.value[i].copy(a).min(b); U.uRHi.value[i].copy(a).max(b); if (out) { U.uRLo.value[i].setScalar(-500); U.uRHi.value[i].setScalar(500) } U.uRC.value[i].copy(H(...q.probe)) })
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))
    this.sky = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: skyVert, fragmentShader: skyFrag, uniforms: { ...U, uInv: { value: new THREE.Matrix4() } }, depthWrite: false, depthFunc: THREE.LessEqualDepth })); this.sky.frustumCulled = false; this.sky.renderOrder = 5; this.scene.add(this.sky)
    const n = 2600, a = new Float32Array(n * 4); let k = 1; for (let i = 0; i < a.length; i++) { k = (k * 48271) % 2147483647; a[i] = k / 2147483647 }
    const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(a, 4)); this.dust = new THREE.Points(dg, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: dustVert, fragmentShader: dustFrag, uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); this.dust.frustumCulled = false; this.dust.renderOrder = 30; this.scene.add(this.dust)
  }

  room(id: string): RoomInfo | undefined { return this.man.meta.rooms?.[id] }

  setupShadow(size: number) {
    // the same depths twice: plain numbers to find what casts the shadow, and one the hardware compares and blends
    const mk = (cmp: boolean) => {
      const d = new THREE.DepthTexture(size, size, THREE.UnsignedShortType); d.minFilter = d.magFilter = cmp ? THREE.LinearFilter : THREE.NearestFilter; d.compareFunction = cmp ? THREE.LessEqualCompare : null
      return new THREE.WebGLRenderTarget(size, size, { depthTexture: d, depthBuffer: true, format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false })
    }
    this.shadow?.dispose(); this.soft?.dispose(); this.shadow = mk(false); this.soft = mk(true); U.tSh.value = this.shadow.depthTexture; U.tShC.value = this.soft.depthTexture
    // light frustum around the plot
    const lo = [-11.5, -9.5, -.6], hi = [16.5, 14, 5.2], up = Math.abs(SUN.y) > .99 ? v3(1, 0, 0) : v3(0, 1, 0), cen = H(2.5, 2.2, 1.5), c = this.sunCam; c.position.copy(cen).addScaledVector(SUN, 45); c.up.copy(up); c.lookAt(cen); c.updateMatrixWorld()
    const inv = c.matrixWorld.clone().invert(); let a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]
    for (let i = 0; i < 8; i++) { const q = H(i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]).applyMatrix4(inv).toArray(); a = a.map((x, k) => Math.min(x, q[k])); b = b.map((x, k) => Math.max(x, q[k])) }
    const half = Math.max(b[0] - a[0], b[1] - a[1]) / 2, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; c.left = mx - half; c.right = mx + half; c.bottom = my - half; c.top = my + half; c.near = Math.max(-b[2] - 14, .1); c.far = -a[2] + .5; c.updateProjectionMatrix(); c.layers.set(1)
    U.uShM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(inv); U.uShP.value.set(1 / size, half * 2, c.far - c.near, 1); this.shadowDirty = true
  }

  /** lite: albedo and baked light only; hard: leaf edges are cut instead of blended (no multisampling) */
  setQuality(lite: boolean, hard: boolean) { this.lite = lite; this.hard = hard; this.dust.visible = !lite; for (const i of this.items) { const m = i.mesh.material as THREE.RawShaderMaterial; this.flags(m); m.needsUpdate = true } }
  private lite = false; private hard = false; private fresh: THREE.Mesh[] = []; private px = new THREE.Vector2()
  private flags(m: THREE.RawShaderMaterial) { for (const [k, on] of [['LITE', this.lite], ['HARD', this.hard]] as const) if (on) m.defines[k] = 1; else delete m.defines[k]; if (m.defines.DS) m.alphaToCoverage = !this.hard }

  add(rec: MeshRec, geo: THREE.BufferGeometry) {
    const node = this.nodes.get(rec.name), n = this.man.nodes[rec.name], room = (node ? n.room : rec.name).split('#')[0], g = rec.g, def: Record<string, number> = { [g.toUpperCase()]: 1 }
    const own = { uQo: { value: v3(...rec.lo) }, uQe: { value: v3(...rec.ex).multiplyScalar(rec.qp) }, uTo: { value: new THREE.Vector2(...rec.tl) }, uTe: { value: new THREE.Vector2(...rec.te).multiplyScalar(rec.qt) } }; if (g === 'dc') def.LM = 1
    const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: surfaceVert, fragmentShader: surfaceFrag, uniforms: { ...U, ...own }, defines: def, side: g === 'ds' ? THREE.DoubleSide : THREE.FrontSide, transparent: g === 'dc' || g === 'gl', depthWrite: g !== 'dc' && g !== 'gl' })
    this.flags(mat)
    if (g === 'dc') { mat.polygonOffset = true; mat.polygonOffsetFactor = -.35; mat.polygonOffsetUnits = -2 }
    const mesh = new THREE.Mesh(geo, mat); mesh.name = `${rec.name}:${g}`; mesh.renderOrder = g === 'dc' ? 10 : g === 'gl' ? 20 : 0; const it: Item = { rec, mesh, room, index: this.man.meshes.indexOf(rec) }; const host = node ?? this.root
    if (g !== 'dc' && g !== 'gl' && !rec.name.startsWith('far')) {
      const dm = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: depthVert, fragmentShader: depthFrag, uniforms: { tDec: U.tDec, ...own }, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.2, polygonOffsetUnits: 2 }); it.depth = new THREE.Mesh(geo, dm); it.depth.layers.set(2); this.fresh.push(it.depth); host.add(it.depth)
    }
    if (node) for (const q of [mesh, it.depth]) if (q) { q.position.set(-n.p[0], -n.p[1], -n.p[2]) }               // geometry is stored in place; shift it so the node turns about its pivot
    host.add(mesh); this.items.push(it)
  }

  /** stands a door at `angle` degrees from closed */
  turn(id: string, angle: number, shadow = true) { const n = this.man.nodes[id] as DoorNode, g = this.nodes.get(id)!; g.rotation.z = THREE.MathUtils.degToRad(angle - n.now); if (shadow) this.shadowDirty = true }

  /** Near things first, so that what they hide is never worked out; leaves and cloth, which are full of holes and hide little, after all walls. This halves the work in most rooms. */
  private sort(room: string, x: number, y: number, z: number) {
    const off = (v: number, lo: number, hi: number) => Math.max(lo - v, v - hi, 0)
    for (const { rec, mesh, room: at } of this.items) if (rec.g !== 'dc' && rec.g !== 'gl') { const [lo, hi] = rec.bb, d = at === room ? 0 : 1 + Math.hypot(off(x, lo[0], hi[0]), off(y, lo[1], hi[1]), off(z, lo[2], hi[2])); mesh.renderOrder = (rec.g === 'ds' ? 1 : 0) + d / 1000 + Math.hypot(hi[0] - lo[0], hi[1] - lo[1]) / 1e6 }
  }

  /** without a graphics card: from inside, the trees before the windows have no leaves, which doubles the speed */
  sparse = false; private seen = ''; private sets: Uint32Array[] = []; private bits = new Uint32Array(1)
  /** draws only what can be seen from this square of the room in the directions the picture covers, as measured beforehand (tools/probe.mjs). Doors and fans move, so those nearby always stay. */
  cull(room: string, x: number, y: number, cam?: THREE.PerspectiveCamera) {
    const vis = this.man.meta.vis, R = vis?.rooms[room]; let faces = 1023
    if (R && cam) {
      faces = 0; const e = cam.matrixWorld.elements, t = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * 1.05, s = t * cam.aspect
      for (let i = -3; i < 4; i++) for (let j = -2; j < 3; j++) { const a = i / 3 * s, b = j / 2 * t, X = e[0] * a + e[4] * b - e[8], Y = e[1] * a + e[5] * b - e[9], Z = e[2] * a + e[6] * b - e[10], h = Math.hypot(X, Z); faces |= Math.abs(Y) > h ? (Y > 0 ? 256 : 512) : 1 << (Math.round(Math.atan2(X, -Z) / (Math.PI / 4)) & 7) }
    }
    const at = R ? `${Math.floor(x / R.size)},${Math.floor(y / R.size)}` : '', key = `${room} ${at} ${faces} ${this.items.length}`; if (key === this.seen) return; this.seen = key
    this.sort(room, x, y, cam?.position.y ?? 1.2); U.uDust.value = this.man.meta.rooms?.[room]?.outdoor ? .10 : 1; if (!vis || !R) { for (const i of this.items) i.mesh.visible = true; return }
    const set = (i: number) => this.sets[i] ??= Uint32Array.from(vis.sets[i].split(' '), v => parseInt(v, 36)), all = set(R.all), c = R.cells[at], has = (w: Uint32Array, i: number) => (w[i >> 5] >>> (i & 31) & 1) === 1
    let w = all; if (c) { if (this.bits.length !== all.length) this.bits = new Uint32Array(all.length); w = this.bits.fill(0); for (let d = 0; d < 10; d++) if (faces >> d & 1) { const s = set(c[d]); for (let k = 0; k < s.length; k++) w[k] |= s[k] } }
    const out = (k: string) => !!this.man.meta.rooms?.[k]?.outdoor, bare = this.sparse && !out(room)
    for (const i of this.items) { const n = this.man.nodes[i.rec.name]; i.mesh.visible = (has(w, i.index) || !!n && (has(all, i.index) || Math.hypot(n.p[0] - x, n.p[1] - y) < 6)) && !(bare && i.rec.g === 'ds' && out(i.room)) }
  }

  update(r: THREE.WebGLRenderer, cam: THREE.PerspectiveCamera) {
    U.uCam.value.setFromMatrixPosition(cam.matrixWorld); const m = (this.sky.material as THREE.RawShaderMaterial).uniforms.uInv.value as THREE.Matrix4; m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).invert(); U.uPx.value = r.getDrawingBufferSize(this.px).y * cam.projectionMatrix.elements[5] * .5
    if ((this.shadowDirty || this.fresh.length) && this.shadow) {                              // pieces still arriving are added to the shadows there are; only what moves needs all of them again
      const all = this.shadowDirty, t = r.getRenderTarget(), vis = this.sky.visible, dv = this.dust.visible, layer = (n: number) => { for (const m of this.fresh) m.layers.set(n) }; this.shadowDirty = false; this.sky.visible = this.dust.visible = false; r.setRenderTarget(this.shadow)
      if (all) { layer(1); r.clear() } else this.sunCam.layers.set(2); r.render(this.scene, this.sunCam); layer(1); this.fresh.length = 0; this.sunCam.layers.set(1)
      const gl = r.getContext() as WebGL2RenderingContext, n = this.shadow.width, fb = (q: THREE.WebGLRenderTarget) => (r.properties.get(q) as { __webglFramebuffer: WebGLFramebuffer }).__webglFramebuffer; r.initRenderTarget(this.soft)
      r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, fb(this.shadow)); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb(this.soft)); gl.blitFramebuffer(0, 0, n, n, 0, 0, n, n, gl.DEPTH_BUFFER_BIT, gl.NEAREST); r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null)
      r.setRenderTarget(t); this.sky.visible = vis; this.dust.visible = dv }
  }
}
