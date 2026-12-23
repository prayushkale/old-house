/** Keyboard, mouse, touch and gamepad, reduced to "where do I want to go, where do I look, what do I do". */
import type { Wish } from './player'

export type Action = 'use' | 'jump' | 'torch' | 'map' | 'menu' | 'tour' | 'help' | 'crouch' | 'time' | 'photo'
const KEYS: Record<string, Action> = { KeyE: 'use', Enter: 'use', KeyF: 'torch', KeyL: 'torch', KeyM: 'map', Tab: 'map', KeyG: 'tour', KeyH: 'help', KeyN: 'time', KeyP: 'photo' }

export class Input {
  yaw = 0; pitch = 0                                     // look change since the last frame, degrees
  sens = 1; invert = false; enabled = false; touch = matchMedia('(pointer: coarse)').matches; pad = false
  stick = { x: 0, y: 0, id: -1, ox: 0, oy: 0 }
  /** on the guided walk the mouse stays free for the buttons, and dragging turns the view */
  guided = false
  onAction: (a: Action) => void = () => {}; onLock: (locked: boolean) => void = () => {}; onStick: () => void = () => {}; onWait: () => void = () => {}
  private keys = new Set<string>(); private look = { id: -1, x: 0, y: 0, moved: 0, t: 0 }; private crouched = false; private drag = false; private pads: boolean[] = []; private noLock = false; private jump = false; private idle = 0; private had = false; private again = 0; private asking = false; private plugged = false

  constructor(private el: HTMLElement) {
    addEventListener('keydown', e => {
      if ((e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement) && !/^(Escape|Key[A-Z])$/.test(e.code)) return      // sliders and choices keep the arrows, space and enter
      if (e.code === 'Tab' && this.enabled) e.preventDefault(); if (e.ctrlKey && e.code !== 'ControlLeft') { if (this.enabled && /^Key[WASDE]$/.test(e.code)) e.preventDefault(); else return }
      if (['Space', 'ArrowUp', 'ArrowDown'].includes(e.code) && this.enabled) e.preventDefault()
      this.idle = 0; if (!e.repeat) { if (e.code === 'Escape' && !this.locked) this.onAction('menu'); const a = KEYS[e.code]; if (a && (this.enabled || (a !== 'use' && e.code !== 'Tab'))) this.onAction(a); if (e.code === 'KeyC' && this.enabled) this.crouched = !this.crouched; if (e.code === 'Space') this.jump = true }
      this.keys.add(e.code)
    })
    addEventListener('gamepadconnected', () => { this.plugged = true }); addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => this.keys.clear())
    document.addEventListener('pointerlockchange', () => { if (this.locked && this.guided) { document.exitPointerLock(); return } if (this.locked) { this.had = true; this.noLock = false } else this.keys.clear(); this.onLock(this.locked) }); document.addEventListener('pointerlockerror', () => { if (!this.asking) this.refused() })      // older browsers tell only through this event
    document.addEventListener('mousemove', e => { if (!this.enabled || !(this.locked || this.drag)) return; const { movementX: x, movementY: y } = e; if (Math.abs(x) > 400 || Math.abs(y) > 400) return; this.turn(x * .085, y * .085) })      // browsers sometimes report one wild jump
    el.addEventListener('pointerdown', e => this.down(e)); addEventListener('pointermove', e => this.move(e)); addEventListener('pointerup', e => this.up(e)); addEventListener('pointercancel', e => this.up(e)); el.addEventListener('contextmenu', e => e.preventDefault())
  }

  get locked() { return document.pointerLockElement === this.el }

  /** ask for the mouse; where that is not possible (embedded pages) dragging turns the view instead */
  async lock() {
    if (this.touch || this.noLock || this.locked || this.guided) return
    if (!this.had && navigator.userActivation?.isActive === false) { if (!this.pad) this.onWait(); return }          // the button was pressed long ago, while the house was loading: browsers want a fresh click, the next one into the picture will do
    // raw movement first; Linux has none and says no before it says yes to the plain kind
    this.asking = true; try { await (this.el.requestPointerLock as (o?: object) => Promise<void> | undefined)?.call(this.el, { unadjustedMovement: true }) } catch (e) { if ((e as DOMException)?.name === 'NotSupportedError') try { await this.el.requestPointerLock() } catch { this.refused() } else this.refused() } finally { this.asking = false }
  }
  /** right after Esc browsers refuse for about a second; a page that never got the mouse will not get it */
  private refused() { if (this.had) { clearTimeout(this.again); this.again = window.setTimeout(() => { if (this.enabled && !this.locked) void this.el.requestPointerLock()?.catch?.(() => {}) }, 1300) } else if (!this.noLock) { this.noLock = true; this.onLock(true) } }
  get free() { return this.touch || this.noLock }
  release() { if (this.locked) document.exitPointerLock() }

  private turn(x: number, y: number) { this.yaw += x * this.sens; this.pitch -= y * this.sens * (this.invert ? -1 : 1); this.idle = 0 }

  private down(e: PointerEvent) {
    if (e.pointerType === 'mouse') { if (!this.enabled) return; if (this.locked) { if (e.button === 0) this.onAction('use') } else { this.drag = true; void this.lock() } return }
    if (!this.touch) { this.touch = true; this.onStick() } if (!this.enabled) return
    if (e.clientX < innerWidth * .42 && this.stick.id < 0) { Object.assign(this.stick, { id: e.pointerId, ox: e.clientX, oy: e.clientY, x: 0, y: 0 }); this.onStick() } else if (this.look.id < 0) this.look = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0, t: performance.now() }
  }
  private move(e: PointerEvent) {
    if (e.pointerId === this.stick.id) { let x = (e.clientX - this.stick.ox) / 52, y = (e.clientY - this.stick.oy) / 52; const l = Math.hypot(x, y); if (l > 1.6) { this.stick.ox += (x - x / l * 1.6) * 52; this.stick.oy += (y - y / l * 1.6) * 52 } if (l > 1) { x /= l; y /= l } this.stick.x = x; this.stick.y = y; this.onStick() }
    else if (e.pointerId === this.look.id) { const x = e.clientX - this.look.x, y = e.clientY - this.look.y; this.look.x = e.clientX; this.look.y = e.clientY; this.look.moved += Math.abs(x) + Math.abs(y); const k = 170 / Math.min(innerWidth, 900); this.turn(x * k, y * k) }
  }
  private up(e: PointerEvent) {
    if (e.pointerType === 'mouse') { this.drag = false; return }
    if (e.pointerId === this.stick.id) { this.stick.id = -1; this.stick.x = this.stick.y = 0; this.onStick() }
    if (e.pointerId === this.look.id) { if (this.look.moved < 9 && performance.now() - this.look.t < 280 && this.enabled) this.onAction('use'); this.look.id = -1 }
  }

  press(a: 'jump' | 'crouch') { if (a === 'jump') this.jump = true; else this.crouched = !this.crouched }
  get crouching() { return this.crouched }

  /** seconds since the visitor last did anything */
  get still() { return this.idle }

  read(dt: number): Wish {
    const k = this.keys, on = (...c: string[]) => c.some(x => k.has(x)) ? 1 : 0; this.idle += dt
    let fwd = on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), right = on('KeyD') - on('KeyA'), run = !!on('ShiftLeft', 'ShiftRight'), jump = this.jump, crouch = this.crouched || !!on('ControlLeft'); this.jump = false
    const turn = on('ArrowRight') - on('ArrowLeft'); if (turn) this.turn(turn * 95 * dt / Math.max(this.sens, .1), 0)
    if (this.stick.id >= 0) { fwd = -this.stick.y; right = this.stick.x; run ||= Math.hypot(fwd, right) > .97 && fwd > .8 && innerHeight > 0 && this.stick.y < -.93 }
    const g = this.gamepad(); if (g) { const dz = (v: number) => Math.abs(v) < .16 ? 0 : (Math.abs(v) - .16) / .84 * Math.sign(v), ax = g.axes.map(dz); if (ax[0] || ax[1]) { right = ax[0]; fwd = -ax[1] } if (ax[2] || ax[3]) this.turn(ax[2] * Math.abs(ax[2]) * 175 * dt, ax[3] * Math.abs(ax[3]) * 120 * dt)
      const hit = (i: number) => this.hit(g, i); if (hit(0)) jump = true; if (hit(2)) this.onAction('use'); if (hit(1)) this.crouched = !this.crouched; if (hit(3)) this.onAction('torch'); if (hit(8)) this.onAction('map'); if (hit(9)) this.onAction('menu'); run ||= !!g.buttons[10]?.pressed || (g.buttons[7]?.value ?? 0) > .4 || !!g.buttons[4]?.pressed }
    if (run && this.crouched) this.crouched = false
    if (fwd || right) this.idle = 0
    if (!this.enabled) return { fwd: 0, right: 0, run: false, crouch: this.crouched, jump: false }
    return { fwd, right, run: run && fwd > .1, crouch, jump }
  }

  private hit(g: Gamepad, i: number) { const p = !!g.buttons[i]?.pressed, q = p && !this.pads[i]; this.pads[i] = p; if (q) this.idle = 0; return q }
  /** the controller while the visitor is not walking: start or B leaves a menu, back opens the map; true = A or start was pressed */
  padMenu(): boolean { const g = this.gamepad(); if (!g) return false; const [a, b, back, start] = [0, 1, 8, 9].map(i => this.hit(g, i)); if (start || b) this.onAction('menu'); else if (back) this.onAction('map'); return a || start }
  private gamepad(): Gamepad | null { if (!this.plugged) return null; const g = navigator.getGamepads?.().find(p => p?.mapping === 'standard') ?? null; if (g && !this.pad && g.buttons.some(b => b.pressed)) this.pad = true; return g }

  take(): [number, number] { const r: [number, number] = [this.yaw, this.pitch]; this.yaw = this.pitch = 0; return r }
}
