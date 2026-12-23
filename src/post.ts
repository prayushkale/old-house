import * as THREE from 'three'

const vs = `precision highp float; in vec3 position; out vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`
const head = `precision highp float; precision highp sampler2D; in vec2 v; out vec4 o; uniform sampler2D t0, t1; uniform vec2 px; uniform vec4 p; float lum(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }\n`
const down = head + `
vec3 s(vec2 d){ return min(texture(t0, v + d * px).rgb, vec3(400.)); }
void main(){ vec3 a=s(vec2(-2,2)),b=s(vec2(0,2)),c=s(vec2(2,2)),d=s(vec2(-2,0)),e=s(vec2(0)),f=s(vec2(2,0)),g=s(vec2(-2,-2)),h=s(vec2(0,-2)),i=s(vec2(2,-2)),j=s(vec2(-1,1)),k=s(vec2(1,1)),l=s(vec2(-1,-1)),m=s(vec2(1,-1));
  vec3 q; if (p.x > .5) { vec3 A=(a+b+d+e)*.25,B=(b+c+e+f)*.25,C=(d+e+g+h)*.25,D=(e+f+h+i)*.25,E=(j+k+l+m)*.25; float x=p.y, wa=1./(1.+lum(A)*x),wb=1./(1.+lum(B)*x),wc=1./(1.+lum(C)*x),wd=1./(1.+lum(D)*x),we=4./(1.+lum(E)*x); q=(A*wa+B*wb+C*wc+D*wd+E*we)/(wa+wb+wc+wd+we); }
  else q = e*.125+(a+c+g+i)*.03125+(b+d+f+h)*.0625+(j+k+l+m)*.125; o = vec4(max(q, 0.), 1.); }`
const up = head + `void main(){ vec3 c=vec3(0.); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) c += texture(t0, v + vec2(x,y)*px).rgb * float((2-abs(x))*(2-abs(y))); o = vec4(c/16. * p.x, 1.); }`
const meter = head + `void main(){ float s=0.,w=0.; for(int y=0;y<14;y++) for(int x=0;x<14;x++){ vec2 q=(vec2(x,y)+.5)/14.; vec2 d=(q-vec2(.5,.46))*2.; float k=exp(-dot(d,d)*1.3)+.12; s+=k*log2(clamp(lum(texture(t0,q).rgb),1e-4,60.)); w+=k; } float l=clamp((s/w+14.)/22.,0.,1.)*255.; o=vec4(floor(l)/255., fract(l), 0., 1.); }`
const final = head + `
uniform float uEx, uBloom, uTime, uGrain, uVig, uSharp, uSat; uniform vec3 uTint;
vec3 agxC(vec3 x){ vec3 a=x*x, b=a*a; return 15.5*b*a - 40.14*b*x + 31.96*b - 6.868*a*x + .4298*a + .1191*x - .00232; }
vec3 agx(vec3 c){ const mat3 M=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104), I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);
  c = clamp(log2(max(M*c,1e-10)), -12.47393, 4.026069); c = agxC((c+12.47393)/16.5); float l=lum(c); c = pow(max(c,0.), vec3(1.11)); c = l + uSat*(c-l); return pow(max(I*c,0.), vec3(2.2)); }
float h(vec2 q){ return fract(sin(dot(q, vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec3 c = texture(t0, v).rgb; if (uSharp > 0.) { vec3 n=texture(t0,v+vec2(0,px.y)).rgb,s=texture(t0,v-vec2(0,px.y)).rgb,e=texture(t0,v+vec2(px.x,0)).rgb,w=texture(t0,v-vec2(px.x,0)).rgb; vec3 mn=min(c,min(min(n,s),min(e,w))), mx=max(c,max(max(n,s),max(e,w))); c = clamp(c + (c - (n+s+e+w)*.25)*uSharp, mn, mx); }
  vec3 b = texture(t1, v).rgb; c = mix(c, b, uBloom) * uEx * uTint; vec2 d = v - .5; c *= 1. - uVig * smoothstep(.15, .95, dot(d,d)*2.2);
  c = agx(c); vec3 g = mix(c*12.92, 1.055*pow(max(c,1e-6), vec3(1./2.4))-.055, step(.0031308, c)); float n = h(gl_FragCoord.xy*.731 + fract(uTime)*61.)-.5; g += n*uGrain*(1.-.6*lum(g)) + (h(gl_FragCoord.xy+3.1)-.5)/255.; o = vec4(g, 1.); }`

/** HDR target, bloom, metered exposure, film-like tone curve */
export class Post {
  main!: THREE.WebGLRenderTarget; mips: THREE.WebGLRenderTarget[] = []; meterRT = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }); exposure = 1; target = 1; ev = 0; cap = 1e9; sync = false; samples = 4; bloom = true; w = 0; h = 0; scale = 1
  private cam = new THREE.Camera(); private scn = new THREE.Scene(); private quad: THREE.Mesh; private m: Record<string, THREE.RawShaderMaterial> = {}; private buf = new Uint8Array(4); private busy = false; private first = true; private metered = 0
  look = { uBloom: .035, uGrain: .022, uVig: .34, uSharp: .35, uSat: 1.02 }

  constructor(private r: THREE.WebGLRenderer) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false; this.scn.add(this.quad)
    const mk = (f: string, blend = false) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: vs, fragmentShader: f, depthTest: false, depthWrite: false, transparent: blend, blending: blend ? THREE.AdditiveBlending : THREE.NoBlending, uniforms: { t0: { value: null }, t1: { value: null }, px: { value: new THREE.Vector2() }, p: { value: new THREE.Vector4() }, uEx: { value: 1 }, uBloom: { value: 0 }, uTime: { value: 0 }, uGrain: { value: 0 }, uVig: { value: 0 }, uSharp: { value: 0 }, uSat: { value: 1 }, uTint: { value: new THREE.Vector3(1, 1, 1) } } })
    this.m = { down: mk(down), up: mk(up, true), meter: mk(meter), final: mk(final) }
  }

  resize(w: number, h: number, scale: number) {
    this.w = w; this.h = h; this.scale = scale; const W = Math.max(2, Math.round(w * scale)), Hh = Math.max(2, Math.round(h * scale)), o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, generateMipmaps: false } as const
    this.main?.dispose(); this.mips.forEach(m => m.dispose()); this.main = new THREE.WebGLRenderTarget(W, Hh, { ...o, samples: this.samples, depthBuffer: true }); this.mips = []; this.look.uSharp = scale > .97 ? .35 : .6
    for (let i = 0, a = W, b = Hh; i < 6 && Math.min(a, b) > 6; i++) { a = Math.max(1, a >> 1); b = Math.max(1, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { ...o, depthBuffer: false })) }
  }

  private pass(m: THREE.RawShaderMaterial, to: THREE.WebGLRenderTarget | null, clear = false) { this.quad.material = m; this.r.setRenderTarget(to); if (clear) this.r.clear(); this.r.render(this.scn, this.cam) }

  render(scene: THREE.Scene, cam: THREE.Camera, dt: number, time: number) {
    const r = this.r; r.setRenderTarget(this.main); r.clear(); r.render(scene, cam)
    const { down, up, meter, final } = this.m; let src = this.main
    for (let i = 0; i < this.mips.length; i++) { const u = down.uniforms; u.t0.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.p.value.set(i === 0 ? 1 : 0, this.exposure, 0, 0); this.pass(down, this.mips[i]); src = this.mips[i] }
    if (!this.busy && (this.sync || this.first || time - this.metered > .07)) {              // light metering without stalling the GPU; a dozen times a second is plenty
      this.metered = time
      meter.uniforms.t0.value = this.mips[this.mips.length - 1].texture; this.pass(meter, this.meterRT); this.busy = true
      const read = this.sync ? Promise.resolve(r.readRenderTargetPixels(this.meterRT, 0, 0, 1, 1, this.buf)) : r.readRenderTargetPixelsAsync(this.meterRT, 0, 0, 1, 1, this.buf)
      read.then(() => { const l = (this.buf[0] + this.buf[1] / 255) / 255 * 22 - 14; this.target = .4025 / Math.pow(2, Math.max(l, -11) * .854) * Math.pow(2, this.ev); this.target = Math.min(this.target, this.cap); this.busy = false; if (this.first) { this.first = false; this.exposure = this.target } }).catch(() => { this.busy = false })
    }
    const k = this.target < this.exposure ? 3.2 : 1.5; this.exposure *= Math.pow(this.target / this.exposure, 1 - Math.exp(-dt * k))
    if (this.bloom) for (let i = this.mips.length - 1; i > 0; i--) { const u = up.uniforms, a = this.mips[i]; u.t0.value = a.texture; u.px.value.set(1 / a.width, 1 / a.height); u.p.value.x = .85; r.autoClear = false; this.pass(up, this.mips[i - 1]) }
    const f = final.uniforms, sum = [1, .85, .7225, .614, .522, .4437].slice(0, this.mips.length).reduce((a, b) => a + b, 0); f.t0.value = this.main.texture; f.t1.value = this.mips[0].texture; f.px.value.set(1 / this.main.width, 1 / this.main.height); f.uEx.value = this.exposure; f.uTime.value = time % 10
    f.uBloom.value = this.bloom ? this.look.uBloom / sum : 0; f.uGrain.value = this.look.uGrain; f.uVig.value = this.look.uVig; f.uSharp.value = this.look.uSharp; f.uSat.value = this.look.uSat; this.pass(final, null)
  }
}
