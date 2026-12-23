/** Everything on the glass: start screen, prompts, captions, menu, map, guided-walk bar, touch pads. */
import type { Level } from './quality'
import type { Target } from './things'

export interface Settings { time: 'day' | 'night'; quality: 'auto' | Level; volume: number; sens: number; fov: number; bob: boolean; invert: boolean }
export type State = 'start' | 'walk' | 'menu' | 'map'
const $ = <T extends HTMLElement = HTMLElement>(s: string) => document.querySelector<T>(s)!
const STORE = 'old-house', still = matchMedia('(prefers-reduced-motion: reduce)').matches
const FIRST: Settings = { time: 'day', quality: 'auto', volume: .8, sens: 1, fov: 64, bob: !still, invert: false }

export class UI {
  state: State = 'start'; settings: Settings
  /** pressed before the program was ready: kept for it */
  early: boolean | null = null; onWalk: (guided: boolean) => void = g => { this.early = g; this.waiting(g) }; onState: (s: State, was: State) => void = () => {}; onSetting: (k: keyof Settings) => void = () => {}; onTour: (a: 'start' | 'back' | 'next' | 'pause' | 'end') => void = () => {}; onUse: () => void = () => {}; onPad: (a: 'jump' | 'crouch' | 'torch') => void = () => {}; onPhoto: () => void = () => {}; onPlace: (room: string) => void = () => {}; onSpot: (x: number, y: number) => void = () => {}; onTap: () => void = () => {}
  private body = document.body.classList; private capT = 0; private toastT = 0; private shown = ''; private back: HTMLElement | null = null

  constructor() {
    let kept: Partial<Settings> = {}; try { kept = JSON.parse(localStorage.getItem(STORE) ?? '{}') } catch { /* private window */ } this.settings = { ...FIRST, ...kept, time: 'day' }; this.touch = matchMedia('(pointer: coarse)').matches
    const click = (id: string, f: () => void) => $(id).addEventListener('click', () => { this.onTap(); f() })
    click('#walk', () => this.onWalk(false)); click('#guided', () => this.onWalk(true)); click('#b-map', () => this.go('map')); click('#b-menu', () => this.go('menu')); click('#m-go', () => this.go('walk')); click('#m-map', () => this.go('map')); click('#map-x', () => this.go('walk')); click('#m-photo', () => { this.go('walk'); this.onPhoto() }); click('#m-tour', () => { this.go('walk'); this.onTour('start') })
    click('#m-full', () => { if (document.fullscreenElement) void document.exitFullscreen(); else document.documentElement.requestFullscreen?.().catch(() => {}); this.go('walk') }); if (!document.fullscreenEnabled) $('.fs').hidden = true; document.addEventListener('fullscreenchange', () => { $('#m-full').textContent = document.fullscreenElement ? 'Leave full screen' : 'Fill the screen' })
    for (const a of ['back', 'pause', 'next', 'end'] as const) click('#t-' + a, () => this.onTour(a)); $('#use').addEventListener('click', () => this.onUse()); for (const a of ['jump', 'crouch', 'torch'] as const) $('#p-' + a).addEventListener('pointerdown', e => { e.preventDefault(); this.onPad(a) })
    const f = $<HTMLFormElement>('#set'); f.addEventListener('submit', e => e.preventDefault()); f.addEventListener('input', e => {
      const t = e.target as HTMLInputElement, k = t.name as keyof Settings, v = t.type === 'checkbox' ? t.checked : t.type === 'range' ? +t.value : t.value; (this.settings as unknown as Record<string, unknown>)[k] = v; this.keep(); this.onSetting(k)
    }); this.fill()
    addEventListener('keydown', e => { const p = this.state === 'menu' ? $('#menu') : this.state === 'map' ? $('#map') : null; if (!p || e.key !== 'Tab') return; const q = [...p.querySelectorAll<HTMLElement>('button, input, select')].filter(x => x.offsetParent), a = q[0], b = q[q.length - 1]; if (e.shiftKey && document.activeElement === a) { b.focus(); e.preventDefault() } else if (!e.shiftKey && document.activeElement === b) { a.focus(); e.preventDefault() } })
  }

  private keep() { try { localStorage.setItem(STORE, JSON.stringify(this.settings)) } catch { /* private window */ } }
  /** shows the settings as they are */
  fill() { const s = this.settings as unknown as Record<string, string | number | boolean>; for (const i of $('#set').querySelectorAll('input')) { const v = s[i.name]; if (i.type === 'radio') i.checked = i.value === v; else if (i.type === 'checkbox') i.checked = !!v; else i.value = String(v) } }
  set(k: 'time', v: 'day' | 'night') { this.settings[k] = v; this.fill(); this.onSetting(k) }
  set touch(on: boolean) { this.body.toggle('touch', on) }
  /** no mouse capture: show buttons for what the keys do */
  set loose(on: boolean) { this.body.toggle('loose', on) }
  set gpu(t: string) { $('#gpu').textContent = t }

  progress(f: number, word = 'Loading the house') { const p = Math.round(Math.min(f, 1) * 100), b = $('#bar'); (b.firstElementChild as HTMLElement).style.transform = `scaleX(${Math.min(f, 1)})`; if (b.ariaValueNow !== String(p)) { b.ariaValueNow = String(p); $('#load').textContent = `${word}, ${p}%` } }
  ready() { this.body.add('ready') }
  live() { this.body.add('live') }
  waiting(guided: boolean) { $(guided ? '#guided' : '#walk').textContent = 'Opening the gate' }

  go(s: State) {
    if (s === this.state) return; const was = this.state; this.state = s; for (const c of ['start', 'walk', 'menu', 'map']) this.body.toggle('on-' + c, c === s); $('#menu').hidden = s !== 'menu'; $('#map').hidden = s !== 'map'; $('#start').inert = s !== 'start'; const panel = s === 'menu' || s === 'map'; $('#hud').inert = $('#walkbar').inert = panel
    if (panel) { if (was === 'walk') this.back = document.activeElement as HTMLElement | null; if (s === 'menu') { this.fill(); $('#menu').scrollTop = 0 } requestAnimationFrame(() => (s === 'menu' ? $('#m-go') : $<HTMLElement>('#places button') ?? $('#map-x')).focus({ preventScroll: true })) } else if (was !== 'start') { (document.activeElement as HTMLElement | null)?.blur(); this.back?.focus?.({ preventScroll: true }); this.back = null } else (document.activeElement as HTMLElement | null)?.blur()
    this.onState(s, was)
  }

  places(list: { id: string; name: string; paint: string }[], hover: (id: string) => void) {
    const u = $('#places'); u.textContent = ''; for (const p of list) { const li = document.createElement('li'), b = document.createElement('button'), i = document.createElement('i'); b.type = 'button'; i.style.background = p.paint; b.append(i, p.name); b.dataset.id = p.id; b.addEventListener('click', () => { this.onTap(); this.onPlace(p.id) }); for (const e of ['pointerenter', 'focus']) b.addEventListener(e, () => hover(p.id)); b.addEventListener('pointerleave', () => hover('')); li.append(b); u.append(li) }
    const c = $<HTMLCanvasElement>('#plan'); c.addEventListener('click', e => { this.onTap(); this.onSpot(e.clientX, e.clientY) })
  }
  mark(id: string) { for (const b of $('#places').querySelectorAll('button')) b.classList.toggle('hot', b.dataset.id === id) }

  caption(name: string, note: string, paint: string) {
    const c = $('#caption'), [i, b, s] = c.children as unknown as HTMLElement[]; i.style.background = paint; b.textContent = name; s.textContent = note; c.classList.add('show'); clearTimeout(this.capT); this.capT = window.setTimeout(() => c.classList.remove('show'), 4200)
  }

  prompt(t: Target | null) {
    const k = t ? `${t.id}|${t.verb}|${t.note ?? ''}` : ''; if (k === this.shown) return; this.shown = k; const u = $('#use'); u.hidden = !t; this.body.toggle('can', !!t); if (!t) return; u.children[0].textContent = t.verb; u.children[1].textContent = t.note ?? ''; u.classList.toggle('note', !!t.note)
  }

  toast(s: string, ms = 3600) { const t = $('#toast'); t.textContent = s; t.classList.add('show'); clearTimeout(this.toastT); this.toastT = window.setTimeout(() => t.classList.remove('show'), ms) }

  walkbar(on: boolean, name = '', note = '', f = 0, paused = false) {
    const w = $('#walkbar'); if (w.hidden === on) { w.hidden = !on; this.body.toggle('touring', on); $('#caption').classList.remove('show') } if (!on) return; const [b, s] = w.querySelector('p')!.children as unknown as HTMLElement[]; if (b.textContent !== name) { b.textContent = name; s.textContent = note } (w.querySelector('.line i') as HTMLElement).style.transform = `scaleX(${f.toFixed(4)})`; const p = $('#t-pause'), t = paused ? 'Go on' : 'Pause'; if (p.textContent !== t) p.textContent = t
  }

  stick(s: { x: number; y: number; id: number; ox: number; oy: number }) { const e = $('#stick'), k = e.firstElementChild as HTMLElement, rest = s.id < 0; e.classList.toggle('rest', rest); e.style.transform = rest ? `translate(${88}px, ${innerHeight - 98}px)` : `translate(${s.ox}px, ${s.oy}px)`; k.style.transform = `translate(${s.x * 40}px, ${s.y * 40}px)` }
  pad(a: 'crouch' | 'torch', on: boolean) { $('#p-' + a).classList.toggle('on', on) }

  fail(title: string, text: string) { const f = $('#fail'); f.querySelector('h2')!.textContent = title; f.querySelector('p')!.textContent = text; f.querySelector('button')!.onclick = () => location.reload(); f.hidden = false }
}
