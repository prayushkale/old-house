import * as THREE from 'three'
import { hasCompressed, loadArray, loadImage, loadLayers, loadManifest, rest, sharpen, streamMeshes, upload, type Manifest, type Vec3 } from './assets'
import { Sound } from './audio'
import { Input, type Action } from './input'
import { Plan } from './map'
import { Physics } from './physics'
import { Player } from './player'
import { Post } from './post'
import { Governor, GpuClock, ORDER, PRESETS, guess, isSoftware, type Level } from './quality'
import { PLACES, roomAt, surfaceAt } from './rooms'
import { Things } from './things'
import { Tour } from './tour'
import { UI, type State } from './ui'
import { U, World } from './world'

const q = new URLSearchParams(location.search), bench = q.has('still'), canvas = document.querySelector<HTMLCanvasElement>('#view')!, rad = THREE.MathUtils.degToRad, ui = new UI()

function graphics() {
  try { const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false, alpha: false }); r.autoClear = false; r.info.autoReset = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setPixelRatio(1); return r }
  catch { ui.fail('This browser cannot draw the house', 'It needs WebGL 2, which is switched off or missing here. Turn on hardware acceleration in the browser settings, or open this page in a current version of Chrome, Edge, Firefox or Safari.'); return null }
}

async function main(r: THREE.WebGLRenderer, coming: Promise<Manifest>) {
  const gl = r.getContext() as WebGL2RenderingContext, info = gl.getExtension('WEBGL_debug_renderer_info'), gpuName = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), phone = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900
  const man: Manifest = await coming, world = new World(man), post = new Post(r), ph = new Physics(man), me = new Player(ph), snd = new Sound(), input = new Input(canvas), things = new Things(man, world, ph, snd), tour = new Tour(man.meta.tour ?? []), cam = new THREE.PerspectiveCamera(64, 1, .04, 600), gov = new Governor(), clock = new GpuClock(gl), set = ui.settings
  const name = (k: string) => man.meta.rooms?.[k]?.label ?? k, look = [0, 0, 0], soft = isSoftware(gpuName); world.sparse = soft
  let level: Level = set.quality === 'auto' ? guess(gpuName, phone, (navigator as { deviceMemory?: number }).deviceMemory) : set.quality, room = 'yard', roomFor = 0, told = '', night = 0, torch = 0, torchOn = false, last = performance.now(), count = 0, photo = false, started = false, ready = false

  // ---- picture size and quality
  const crisp = (k: string) => Math.max(1, PRESETS[level].aniso / (k === 'dec' ? 2 : 1))
  function size() {
    const w = innerWidth, h = innerHeight, p = PRESETS[level], out = Math.min(devicePixelRatio || 1, p.dpr, Math.sqrt(p.px / (w * h))), a = level === 'basic' ? out * gov.scale : out; r.setSize(Math.round(w * a), Math.round(h * a), false); post.resize(Math.round(w * a), Math.round(h * a), level === 'basic' ? 1 : gov.scale); fov()
  }
  function fov() { const a = innerWidth / innerHeight; cam.aspect = a; cam.fov = Math.min(96, Math.max(set.fov, 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(rad(27)) / a)))); cam.updateProjectionMatrix() }
  function apply(l: Level) {
    level = l; const p = PRESETS[l]; U.uQ.value = p.q; post.samples = p.samples; post.bloom = p.bloom; things.shadowEvery = l === 'basic' ? 0 : l === 'low' ? 4 : 2; world.setQuality(p.lite, p.samples === 0); world.setupShadow(p.shadow); for (const k of ['alb', 'nrm', 'dec'] as const) { const t = U[k === 'alb' ? 'tAlb' : k === 'nrm' ? 'tNrm' : 'tDec'].value; if (t) sharpen(r, t, crisp(k)) } gov.reset(); gov.floor = l === 'basic' ? .7 : .55; size(); if (ready) void sharp().catch(() => {})
    ui.gpu = soft ? 'This browser is drawing without a graphics card, so the picture is kept simple. Turning on hardware acceleration in the browser settings makes it look and run much better.' : set.quality === 'auto' ? `Running at ${l}` : ''
  }
  addEventListener('resize', size); if (bench) { level = (q.get('level') ?? 'high') as Level; if (!PRESETS[level]) level = 'high'; apply(level); set.fov = 68 } else apply(level)
  r.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); r.setAnimationLoop(null); ui.fail('The picture stopped', 'The graphics driver dropped this page. Loading it again brings the house back.') })

  // ---- daylight or after dark
  const SUN = new THREE.Vector3(1, .9, .76).multiplyScalar(5 / Math.PI), MOON = new THREE.Vector3(.5, .66, 1).multiplyScalar(.022)
  function daylight() { const k = night * night * (3 - 2 * night); U.uDay.value = Math.exp(Math.log(.016) * k); U.uSunC.value.lerpVectors(SUN, MOON, 1 - (1 - k) ** 3); post.cap = k < .02 ? 1e9 : Math.exp(Math.log(400) * (1 - k) + Math.log(9) * k) }

  // ---- loading
  const bytes = man.meta.bytes ?? {}, parts = new Map<string, [number, number]>(), B = (k: string, d: number) => bytes[k] ?? d
  const note = (k: string, f: number, w: number) => { parts.set(k, [f, w]); let a = 0, b = 0; for (const [x, y] of parts.values()) { a += x * y; b += y } if (!ready) ui.progress(a / b) }
  const tex = (f: string, aniso: number, w: number) => { note(f, 0, w); return loadArray(r, f, aniso, n => note(f, Math.min(1, n / w), w), man.meta.v).then(t => { note(f, 1, w); return t }) }
  const img = (f: string, w: number) => { note(f, 0, w); return loadImage(f, man.meta.v).then(t => { note(f, 1, w); return t }) }
  const lt = man.meta.light ?? {}; man.rooms.forEach((n, i) => { const v = lt[n]; if (v) U.uRoom.value[i].set(v[0], v[1], 1, v[2]) }); const lit = Object.keys(lt).length > 0 && !q.has('nolm'), v = man.meta.v
  // pages start small; the relief is skipped where it is not drawn, the full sizes follow once the visitor is inside
  const slot = { alb: U.tAlb, nrm: U.tNrm, dec: U.tDec }, have = { alb: 0, nrm: 0, dec: 0 }, swap = async (k: keyof typeof slot, size: 1 | 2) => { if (have[k] >= size) return; const was = have[k]; have[k] = size; const t = await loadArray(r, k + (size === 1 ? '_lo' : '') + '.ktx2', crisp(k), undefined, v).catch(e => { have[k] = was; throw e }); if (have[k] > size) return t.dispose(); await upload(r, t); if (have[k] > size) return t.dispose(); const old = slot[k].value; slot[k].value = t; old?.dispose(); if (k === 'dec') world.shadowDirty = true; await new Promise(f => setTimeout(f, 60)) }
  let busy = 0; async function sharp() { busy++; try { const p = PRESETS[level]; if (!p.lite) await swap('nrm', 1); if (!hasCompressed(r)) return; await swap('dec', 2); if (p.full) { await swap('nrm', 2); await swap('alb', 2) } } finally { if (!--busy) rest() } }
  const left = new Set(man.meta.first ?? []); let near!: () => void; const nearby = new Promise<void>(f => { near = f }), wm = B('near', 5e6); note('house', 0, wm)
  const total = B('house', 1e7), meshes = streamMeshes(man, (m, g) => { world.add(m, g); if (left.delete(m.name + ':' + m.g) && !left.size) near() }, f => note('house', Math.min(1, f * total / wm), wm), () => ready); if (!left.size) near()
  const small = bench && !q.has('lo') ? '' : '_lo', pages = Promise.all((['alb', 'nrm', 'dec'] as const).filter(k => k !== 'nrm' || !PRESETS[level].lite).map(async k => { have[k] = small ? 1 : 2; slot[k].value = await tex(`${k}${small}.ktx2`, crisp(k), B(k + small, 5e5)) }))
  const light = lit ? Promise.all((['tLm', 'tLc', 'tLd', 'tLp', 'tLq'] as const).map(async k => { const f = k.slice(1).toLowerCase(); U[k].value = await img(f + '.webp', B(f, 1e5)) })).then(() => { U.uHas.value = 1 }) : null
  const env = man.meta.env, sky = async () => { if (!env || q.has('noenv')) return; const t = await loadLayers('env.webp', env.h, v); r.initTexture(t); U.tEnv.value = t; U.uEnvN.value = env.levels }
  daylight(); U.uSunC.value.copy(SUN)

  // ---- test hooks: fixed views drawn on demand
  const place = (s: number[]) => { cam.position.set(s[0], s[2], -s[1]); cam.rotation.set(rad(s[4] ?? 0), -rad(s[3]), rad(s[6] ?? 0), 'YXZ'); if (s[5]) cam.fov = s[5]; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); post['first'] = true }
  const draw = () => { const t = performance.now(), dt = Math.min((t - last) / 1000, .1); last = t; U.uTime.value = bench ? 1 : t / 1000; r.info.reset(); if (q.has('cull')) { const p = cam.position; world.cull(roomAt(man, p.x, -p.z, p.y - .7), p.x, -p.z, cam) } world.update(r, cam); post.render(world.scene, cam, dt, t / 1000) }
  Object.assign(window, { __app: { THREE: import.meta.env.DEV && bench ? THREE : null, place, frame: draw, world, post, U, r, cam, me, things, tour, snd, ui, input, gov, clock, ph, man, info: () => ({ ...r.info.render }), get level() { return level }, get room() { return room }, set night(n: number) { night = n; daylight() } } })
  if (bench) { await Promise.all([meshes, pages, light, sky()]); ui.go('walk'); document.body.classList.add('live'); document.querySelector<HTMLElement>('#start')!.hidden = document.querySelector<HTMLElement>('#hud')!.hidden = true; place((q.get('at') ?? '3.5,-5,1.5,0,0').split(',').map(Number)); post.sync = true; Object.assign(window, { __ready: true }); return }

  // ---- where things are
  const spots = new Map<string, number[]>(); for (const w of man.meta.tour ?? []) if (w.room && !spots.has(w.room)) spots.set(w.room, [w.x, w.y, w.yaw, w.pitch, ...(w.room === 'roof' ? [3] : [])]); spots.set('garden', [-9.4, .4, -20, 0]); spots.set('front', [-3.05, -1.5, 60, 4]); spots.set('far', [4.7, -12.6, -10, 0]); const start = man.meta.spawn ?? [5.05, -6.1, -17, 1]; spots.set('yard', start)
  const plan = new Plan(man, document.querySelector<HTMLCanvasElement>('#plan')!), shown = (man.meta.order ?? []).filter(k => k !== 'yard' && spots.has(k)), list = ['yard', ...['front', 'kitchen', 'corridor', 'shed', 'hall', 'tq', 'purple', 'store', 'cream', 'bedroom', 'porch', 'roof', 'garage', 'lane', 'annexA', 'annexB', 'annexC', 'garden', 'far'].filter(k => shown.includes(k))]
  const hover = (k: string) => { if (plan.hot === k) return; plan.hot = k; ui.mark(k); plan.draw(me) }
  ui.places(list.map(k => ({ id: k, name: name(k), paint: PLACES[k].paint })), hover); document.querySelector('#plan')!.addEventListener('pointermove', e => { const [x, y] = plan.at((e as PointerEvent).clientX, (e as PointerEvent).clientY); hover(roomAt(man, x, y, 1.2)) })
  const goTo = (k: string) => { const s = spots.get(k); if (!s) return; endTour(); me.place(s[0], s[1], ((s[2] + 540) % 360 + 360) % 360 - 180, s[3], undefined, s[4]); arrive() }, arrive = () => { room = roomAt(man, me.x, me.y, me.z + .9); told = ''; roomFor = 1; post['first'] = true; snd.enter(room, true) }
  ui.onPlace = k => { goTo(k); ui.go('walk') }
  ui.onSpot = (px, py) => { const [x, y] = plan.at(px, py), k = roomAt(man, x, y, 1.2), old = { x: me.x, y: me.y, z: me.z, yaw: me.yaw }; if (x < -13 || x > 15.8 || y < -14 || y > 12.8) return; ph.gather(x, y, 0, 2); const p = { x, y }, z = Math.max(ph.floor(x, y, 1), -9); for (let i = 0; i < 6; i++) if (!ph.push(p, z + .6, .22)) break; if (Math.hypot(p.x - x, p.y - y) > .7 || roomAt(man, p.x, p.y, 1.2) !== k) goTo(k); else { endTour(); me.place(p.x, p.y, old.yaw, 0); arrive() } ui.go('walk') }

  // ---- guided walk
  function startTour(at = 0) { tour.start(at); input.guided = true; input.release(); look.fill(0); const p = tour.pose(at); me.place(p.x, p.y, p.yaw, p.pitch); arrive(); ui.prompt(null); ui.toast(input.touch ? 'Drag to look around.' : 'Drag to look around. Space pauses, W walks on by yourself.', 6500) }
  function endTour() { if (!tour.on) return; tour.stop(); input.guided = false; if (ui.state === 'walk') void input.lock(); ui.walkbar(false); me.yaw += look[0]; me.pitch = Math.max(-86, Math.min(86, me.pitch + look[1])); me.yaw = ((me.yaw + 180) % 360 + 360) % 360 - 180 }
  ui.onTour = a => { if (a === 'start') startTour(); else if (a === 'end') endTour(); else if (a === 'pause') tour.paused = !tour.paused; else { if (a === 'next') tour.next(); else tour.back(); const p = tour.pose(tour.at); me.place(p.x, p.y, p.yaw, p.pitch, me.z); arrive() } }

  // ---- what the visitor does
  let target: ReturnType<Things['find']> = null
  const use = () => { if (ui.state === 'walk' && !tour.on && target) { target.use(); target = null } }, down = { id: 'down', verb: 'Come back down', use: () => me.down() }; things.onClimb = p => me.climb(p)
  const lamp = () => { torchOn = !torchOn; snd.play('torch'); ui.pad('torch', torchOn) }
  const setNight = (n: 'day' | 'night') => ui.set('time', n)
  const act: Record<Action, () => void> = {
    use, jump() {}, crouch() {}, help() { ui.go(ui.state === 'menu' ? 'walk' : 'menu') }, torch: lamp, photo() { if (ui.state === 'walk') photo = true },
    map() { if (ui.state !== 'start') ui.go(ui.state === 'map' ? 'walk' : 'map') }, menu() { if (ui.state !== 'start') ui.go(ui.state === 'walk' ? 'menu' : 'walk') },
    tour() { if (ui.state === 'walk') { if (tour.on) endTour(); else startTour() } }, time() { if (ui.state === 'walk') setNight(set.time === 'day' ? 'night' : 'day') },
  }
  input.onAction = a => { snd.start(); act[a]() }; ui.onUse = use; ui.onTap = () => { snd.start(); snd.play('tap') }; ui.onPhoto = () => { photo = true }
  ui.onPad = a => { snd.start(); if (a === 'torch') lamp(); else { input.press(a); if (a === 'crouch') ui.pad('crouch', input.crouching) } }
  input.onStick = () => { ui.touch = true; ui.stick(input.stick) }; ui.stick(input.stick); addEventListener('resize', () => ui.stick(input.stick))
  input.onLock = on => { ui.loose = input.free; if (!on && ui.state === 'walk' && !input.free && !document.hidden && !tour.on) ui.go('menu') }
  input.onWait = () => ui.toast('Click into the picture to look around with the mouse.', 9000)
  me.onStep = s => snd.step(surfaceAt(man, room, me.x, me.y, me.z), s)
  ui.onSetting = k => {
    if (k === 'volume') snd.volume = set.volume; else if (k === 'sens') input.sens = set.sens; else if (k === 'invert') input.invert = set.invert; else if (k === 'fov') fov(); else if (k === 'bob') me.bob = set.bob ? 1 : 0
    else if (k === 'quality') apply(set.quality === 'auto' ? guess(gpuName, phone, (navigator as { deviceMemory?: number }).deviceMemory) : set.quality); else if (k === 'time' && ui.state === 'walk') ui.toast(set.time === 'night' ? (torchOn ? 'After dark' : input.touch ? 'After dark. The torch button lights the way.' : 'After dark. Press F for the torch.') : 'Morning')
  }
  for (const k of ['volume', 'sens', 'invert', 'fov', 'bob'] as const) ui.onSetting(k)
  ui.onState = (s: State) => { input.enabled = s === 'walk'; snd.paused = s === 'menu' || s === 'map'; if (s === 'walk') { last = performance.now(); count = 0; if (tour.on) ui.prompt(null); else void input.lock() } else { input.release(); if (s === 'map') { plan.hot = ''; ui.mark(room); requestAnimationFrame(() => plan.draw(me)) } } }
  addEventListener('resize', () => { if (ui.state === 'map') plan.draw(me) })

  // ---- every frame
  function frame(now: number) {
    const ms = now - last; last = now; count++; const dt = Math.min(ms / 1000, .4), walking = ui.state === 'walk'; if (!walking && input.padMenu() && ui.state === 'start') ui.onWalk(false); if (!walking && ui.state !== 'start' && count % 8) return                                  // behind the menu the house idles
    if (walking) {
      const w = input.read(dt), [dy, dp] = input.take(), k = cam.fov / 64
      if (tour.on && w.jump) tour.paused = !tour.paused; else if (tour.on && (w.fwd || w.right)) endTour()
      if (tour.on) {
        look[2] = dy || dp ? 2.5 : look[2] - dt; look[0] += dy * k; look[1] += dp * k; if (look[2] < 0) { const e = Math.exp(-dt * 1.6); look[0] *= e; look[1] *= e }
        const p = tour.step(dt), a = tour.pose(tour.at + 1.7), b = tour.pose(tour.at + .8); for (const c of [a, b]) things.openNear(c.x, c.y, .8); me.glide(dt, p.x, p.y, p.yaw, p.pitch, p.up); const s = tour.stops[tour.stop_]; ui.walkbar(true, name(s.room), PLACES[s.room].note, tour.at / tour.total, tour.paused); if (tour.at >= tour.total) { endTour(); ui.toast('That was the whole house. Now it is yours to explore.', 6000) }
      } else { me.yaw += dy * k; me.pitch = Math.max(-86, Math.min(86, me.pitch + dp * k)); for (let s = dt; s > 1e-4; s -= .1) { me.update(Math.min(s, .1), w); w.jump = false } ui.pad('crouch', input.crouching) }
    }
    things.update(dt, me); const c = me.camera(), yaw = me.yaw + (tour.on ? look[0] : 0), pitch = Math.max(-86, Math.min(86, me.pitch + (tour.on ? look[1] : 0))), eye: Vec3 = [c.x, c.y, c.z]
    if (ui.state === 'start') cam.rotation.set(rad(pitch + Math.sin(now / 5200) * .35), -rad(yaw + Math.sin(now / 7100) * (set.bob ? 1.1 : 0)), 0, 'YXZ'); else cam.rotation.set(rad(pitch), -rad(yaw), rad(c.roll), 'YXZ'); cam.position.set(c.x, c.z, -c.y); cam.updateMatrixWorld()
    const here = roomAt(man, me.x, me.y, me.z + .9); if (here !== room) { room = here; roomFor = 0; snd.enter(room) } roomFor += dt
    if (walking && roomFor > .4 && told !== room) { const quiet = told === '' && !started; told = room; if (!quiet && !tour.on) ui.caption(name(room), PLACES[room].note, PLACES[room].paint) }
    const a = rad(yaw), b = rad(pitch), dir: Vec3 = [Math.sin(a) * Math.cos(b), Math.cos(a) * Math.cos(b), Math.sin(b)]; if (walking && !tour.on) { target = me.peek ? me.peek.on ? down : null : things.find(eye, dir); ui.prompt(target) }
    const goal = set.time === 'night' ? 1 : 0; if (night !== goal) { night = goal > night ? Math.min(1, night + dt / 2.6) : Math.max(0, night - dt / 2.2); daylight() }
    torch += ((torchOn ? 1 : 0) - torch) * (1 - Math.exp(-dt * 18)); U.uTorch.value = torch < .01 ? 0 : torch * (.10 + .55 * (1 - night)); const td = U.uTorD.value, f = 1 - Math.exp(-dt * 14); td.lerp(new THREE.Vector3(dir[0], dir[2], -dir[1]), torch < .05 ? 1 : f).normalize()
    snd.listen(eye, yaw, pitch, night); snd.tick(); U.uTime.value = now / 1000; r.info.reset(); clock.begin(); world.cull(room, c.x, c.y, cam); world.update(r, cam); post.render(world.scene, cam, dt, now / 1000); clock.end()
    if (photo) { photo = false; canvas.toBlob(async p => { if (!p) return; const l = document.createElement('a'); l.href = URL.createObjectURL(p); l.download = `the-old-house-${room}.png`; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 9000); ui.toast('Photo saved to your downloads') }, 'image/png') }
    if (walking && ready) { const v = gov.tick(ms, clock.ms); if (v) { if (v.level && set.quality === 'auto' && ORDER.indexOf(level) > 0) { apply(ORDER[ORDER.indexOf(level) + v.level]); gov.scale = v.scale ?? 1 } size() } }
  }

  // ---- come in
  let wish: 'walk' | 'tour' | null = null
  const slow = () => { if (ui.state === 'walk') ui.toast('This browser draws without the graphics card, so walking is slow. Hardware acceleration, in the browser settings, makes it smooth.', 10000) }
  const enter = () => { if (!wish) return; started = true; if (soft) setTimeout(slow, 12500); if (wish === 'tour') startTour(); ui.go('walk'); told = ''; roomFor = 0; if (wish === 'walk') { const keys = !input.touch; setTimeout(() => { if (ui.state === 'walk' && (input.locked || input.free || input.pad)) ui.toast(keys ? 'Walk with W A S D, look with the mouse. M opens the map.' : 'Left thumb walks, right thumb looks around.', 6500) }, 5200) } }
  ui.onWalk = guided => { snd.start(); wish = guided ? 'tour' : 'walk'; if (ready) enter(); else ui.waiting(guided) }; if (ui.early !== null) ui.onWalk(ui.early)
  for (const e of ['pointerdown', 'pointerup', 'keydown']) addEventListener(e, () => { if (snd.ctx) snd.start() })                    // sound a browser held back, or that a phone call broke off, comes with the next touch
  me.place(start[0], start[1], start[2], start[3]); room = roomAt(man, me.x, me.y, me.z + .9); const hash = location.hash.slice(1); if (spots.has(hash)) goTo(hash)
  await Promise.all([Promise.race([nearby, meshes]), pages, light]); fov(); snd.prepare(); r.setRenderTarget(post.main); await r.compileAsync(world.scene, cam).catch(() => {}); r.setRenderTarget(null)
  last = performance.now(); r.setAnimationLoop(frame); await new Promise<void>(f => { const go = () => count > 5 ? f() : setTimeout(go, 16); go() }); ready = true; ui.progress(1); ui.ready(); ui.live(); if (wish) enter(); Object.assign(window, { __ready: true })
  await meshes; await sky().catch(() => {}); await sharp().catch(() => {}); Object.assign(window, { __full: true })
}

const coming = loadManifest(); coming.catch(() => {}); const r = graphics(); if (r) main(r, coming).catch(e => { console.error(e); ui.fail('The house did not load', navigator.onLine ? 'Some of its files did not arrive. Check the connection and try again.' : 'This device is offline. Connect it and try again.') })
