/** GLSL for the whole house. One surface shader, specialised with defines per mesh group:
 *  LM lightmapped · VL light baked per vertex · DS two-sided, alpha tested · DC decal · GL glass
 *  LITE no relief, no reflections (computers without a graphics card) · HARD leaf edges cut instead of blended (no multisampling) */

export const NL = 64 // material slots
export const NR = 32 // room slots

export const surfaceVert = /* glsl */ `
precision highp float; precision highp int;
uniform mat4 modelMatrix, viewMatrix, projectionMatrix;
uniform vec3 uQo, uQe; uniform vec2 uTo, uTe; uniform float uTime;
in vec4 position; in vec4 normal; in vec2 uv; in vec4 uv2; in vec4 color; in vec4 aMat;
out vec3 vP; out vec3 vN; out vec2 vT; out vec4 vL; out vec4 vC; flat out ivec4 vM; out float vS;
void main() {
  vec3 p = position.xyz * uQe + uQo; ivec4 m = ivec4(aMat + .5);
  vec4 w = modelMatrix * vec4(p, 1.);
#ifdef DS
  if (m.y == 3) { float a = color.a * color.a; vec3 q = w.xyz; w.xyz += a * vec3(sin(uTime * 1.1 + q.x * .7 + q.z * .5) * .035 + sin(uTime * 3.7 + q.x * 5. + q.y * 4.) * .008, sin(uTime * 2.9 + q.z * 4.) * .008, cos(uTime * .9 + q.z * .8 + q.x * .3) * .03); }
#endif
  vP = w.xyz; vN = mat3(modelMatrix) * normal.xyz; vS = normal.w; vT = uv * uTe + uTo; vL = uv2; vC = vec4(color.rgb * color.rgb, color.a); vM = m;
  gl_Position = projectionMatrix * (viewMatrix * w);
}`

const common = /* glsl */ `
precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2D;
#define PI 3.14159265
float sat(float x) { return clamp(x, 0., 1.); }
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
`

export const surfaceFrag = common + /* glsl */ `
in vec3 vP; in vec3 vN; in vec2 vT; in vec4 vL; in vec4 vC; flat in ivec4 vM; in float vS;
out vec4 o;
uniform highp sampler2DShadow tShC; uniform sampler2DArray tAlb, tNrm, tDec, tEnv; uniform sampler2D tLm, tLc, tLd, tLp, tLq, tSh;
uniform vec3 uCam, uSunD, uSunC, uFog, uSkyA, uSkyB; uniform mat4 uShM; uniform vec4 uShP;   // uShP: texel, metres per uv, depth range, softness
uniform vec4 uMat[${NL}];          // metal, normal scale, specular, 1 = page levelled to a mid grey
uniform vec4 uRoom[${NR}];         // lightmap scale, lamp scale, lamp on, reflection level
uniform vec3 uRLo[${NR}], uRHi[${NR}], uRC[${NR}];
uniform float uDay, uTime, uHas, uTorch, uFogD, uAnis; uniform vec3 uTorD; uniform int uQ, uEnvN;

const vec3 B1 = vec3(.8164966, 0., .5773503), B2 = vec3(-.4082483, .7071068, .5773503), B3 = vec3(-.4082483, -.7071068, .5773503);

float sunShadow(vec3 P, vec3 N, float nl, int half_) {          // half_ 1: half the samples, enough on leaves
  vec3 q = (uShM * vec4(P + N * (.012 + .03 * (1. - nl)), 1.)).xyz;
  if (any(lessThan(q, vec3(.002))) || any(greaterThan(q, vec3(.998)))) return 1.;
  float bias = .0035 / uShP.z + .004 * (1. - nl) / uShP.z, z = q.z - bias;
  if (uQ == 0) return texture(tShC, vec3(q.xy, z));                // the hardware blends four texels
  ivec2 k = ivec2(gl_FragCoord.xy) & 1; float k4 = float(k.x + 2 * k.y), jr = .125 + .25 * k4;      // the four pixels of a block take different samples; quadMean() joins them, so no grain is left
  float a = k4 * 1.5707963, sb = 0., nb = 0.; int n = (uQ == 1 ? 8 : 16) >> half_, nbk = (uQ == 1 ? 5 : 8) >> half_;
  float R = .055 / uShP.y;                                       // blocker search radius, metres -> uv
  for (int i = 0; i < nbk; i++) { float r = sqrt((float(i) + jr) / float(nbk)), t = a + float(i) * 2.3999632; float d = texture(tSh, q.xy + vec2(cos(t), sin(t)) * r * R).r; if (d < z) { sb += d; nb += 1.; } }
  if (nb < .5) return 1.;
  float pm = (z - sb / nb) * uShP.z * .0115 * uShP.w; if (nb > float(nbk) - .5 && pm < .045) return 0.;   // well inside the shade
  float pen = clamp(pm, .007, .07) / uShP.y, s = 0.;               // sun disc ~ 0.53 degrees
  for (int i = 0; i < n; i++) { float r = sqrt((float(i) + jr) / float(n)), t = a + 1.7 + float(i) * 2.3999632; s += texture(tShC, vec3(q.xy + vec2(cos(t), sin(t)) * r * pen, z)); }
  return s / float(n);
}
/** mean over the 2 x 2 pixel block; has to be called outside of every branch */
float quadMean(float s) { vec2 k = vec2(ivec2(gl_FragCoord.xy) & 1) - .5; s -= dFdx(s) * k.x; return clamp(s - dFdy(s) * k.y, 0., 1.); }

vec3 envAt(vec3 d, float layer) { vec2 e = vec2(atan(d.z, d.x) * .15915494 + .5, acos(clamp(d.y, -1., 1.)) * .31830989); vec4 c = texture(tEnv, vec3(e, layer)); c.rgb *= c.a * 8.; return c.rgb * c.rgb; }
vec3 envSpec(vec3 P, vec3 R, float rough, int room) {
  vec3 a = (uRHi[room] - P) / R, b = (uRLo[room] - P) / R, m = max(a, b); float t = min(min(m.x, m.y), m.z); vec3 d = t > 0. && t < 60. ? normalize(P + R * t - uRC[room]) : R;
  float l = clamp(rough * float(uEnvN), 0., float(uEnvN) - 1.001), f = floor(l), k = float(room * uEnvN); return mix(envAt(d, k + f), envAt(d, k + f + 1.), l - f);
}
vec2 envBRDF(float r, float nv) { vec4 c = r * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(c.x * c.x, exp2(-9.28 * nv)) * c.x + c.y; return vec2(-1.04, 1.04) * a + c.zw; }
float ggx(vec3 N, vec3 H, float a) { float d = sat(dot(N, H)); a *= a; d = d * d * (a - 1.) + 1.; return a / (PI * d * d); }

void main() {
  int layer = vM.x, flag = vM.y, room = min(vM.w, ${NR - 1}); vec4 mp = layer >= 128 ? vec4(0., 1., .5, 0.) : uMat[layer & 63]; float alpha = 1.;
  vec3 V = uCam - vP; float dist = length(V); V /= dist;
  vec3 N = normalize(vN);
#if defined(DS) || defined(GL)
  if (flag != 3 && dot(N, V) < 0.) N = -N;
#endif
  vec3 dPx = dFdx(vP), dPy = dFdy(vP); vec2 dTx = dFdx(vT), dTy = dFdy(vT);
  vec4 nr; vec3 alb;
  if (layer >= 128) {
    vec4 c = texture(tDec, vec3(vT, float(layer - 128))); alb = c.rgb; alpha = c.a; nr = vec4(.5, .5, .85, 1.);
#ifdef DS
    if (flag == 3 && dist < .8 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) > smoothstep(.30, .80, dist)) discard;      // no leaf hangs right in front of the face
    { vec2 e = vec2(textureSize(tDec, 0).xy); float mip = max(0., .5 * log2(max(dot(dTx * e, dTx * e), dot(dTy * e, dTy * e)))); alpha *= 1. + mip * .22; float w = fwidth(alpha); alpha = sat((alpha - .5) / max(w, .02) + .5); }
  #ifdef HARD
    if (alpha < .5) discard; alpha = 1.;
  #else
    if (alpha < .02) discard;
  #endif
#endif
  } else { alb = texture(tAlb, vec3(vT, float(layer))).rgb; nr = vec4(.5, .5, .8, 1.);
#ifndef LITE
    nr = texture(tNrm, vec3(vT, float(layer)));
#endif
  }
  vec3 tx = alb; alb = min(alb * 2. * vC.rgb, vec3(.92));
  float rough = clamp(nr.b * float(vM.z) / 128., .05, 1.);
  // tangent frame from derivatives; v runs down the image
  vec3 Ng = N;
#ifndef LITE
  float det = dTx.x * dTy.y - dTx.y * dTy.x;
  if (layer < 128 && abs(det) > 1e-14) { vec3 T = (dPx * dTy.y - dPy * dTx.y) * sign(det), B = -(dPy * dTx.x - dPx * dTy.x) * sign(det); T -= N * dot(N, T); B -= N * dot(N, B); float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 q = (nr.xy * 2. - 1.) * mp.y; N = normalize(N * sqrt(max(1. - dot(q, q) * .9, .05)) + (T * q.x + B * q.y) * k); }
#endif

  // ---- baked light
  vec3 E; float occ = 1.; vec3 lampE = vec3(0.); vec4 rs = uRoom[room];
#ifdef LM
  if (uHas > .5) {
    vec3 L0 = texture(tLc, vL.xy).rgb, lq = texture(tLq, vL.xy).rgb; float lm = texture(tLm, vL.xy).r, lp = texture(tLp, vL.xy).r; L0 *= lm * lm * rs.x / max(lum(L0), .05); lampE = lq * (lp * lp * rs.y * rs.z / max(lum(lq), .05));
  #ifdef LITE
    E = L0;
  #else
    vec3 r = texture(tLd, vL.xy).rgb * 2.;
    vec2 lx = dFdx(vL.xy), ly = dFdy(vL.xy); float dl = lx.x * ly.y - lx.y * ly.x; vec3 n3 = vec3(0., 0., 1.);
    if (abs(dl) > 1e-16) { vec3 T = normalize((dPx * ly.y - dPy * lx.y) * sign(dl)), B = normalize((dPy * lx.x - dPx * ly.x) * sign(dl)); n3 = vec3(dot(N, T), dot(N, B), dot(N, Ng)); }
    vec3 w = clamp(vec3(dot(n3, B1), dot(n3, B2), dot(n3, B3)), 0., 1.); w *= w; float s = dot(w, vec3(1.)); E = L0 * (s > 1e-3 ? dot(w, r) / s : 1.); lampE *= mix(1., s, .35);
  #endif
  } else E = mix(uSkyB, uSkyA, N.y * .5 + .5) * .3;
#else
  if (uHas > .5) { E = vL.rgb * vL.rgb * vL.a * vL.a * 4.; float lp = max(vS, 0.); lampE = vec3(1., .97, .9) * lp * lp * .06 * rs.z; E *= 1. + .3 * (N.y - Ng.y); }
  else E = mix(uSkyB, uSkyA, N.y * .5 + .5) * .3;
#endif
  E *= uDay; float el = lum(E) + lum(lampE); vec3 Eb = E + lampE;

  // ---- sun
  float nl = dot(N, uSunD), ng = dot(Ng, uSunD); vec3 sun = vec3(0.); float sh = 0.;
#ifdef DS
  bool leaf = flag == 3; if (leaf) sh = sunShadow(vP, Ng * sign(ng + 1e-4), .5, 1); else
#endif
  if (nl > 0. && ng > 0.) sh = sunShadow(vP, Ng, ng, 0);
  if (uQ > 0) sh = quadMean(sh);
#ifdef DS
  if (leaf) { sh = .10 + .90 * sh; sun = uSunC * sh * (sat(nl) + sat(-nl) * vec3(.62, .96, .30) * .62 + .05) * 1.22; Eb *= .92; }        // leaves let the light through: brighter and yellower when seen against the sun
  else
#endif
  if (nl > 0. && ng > 0.) sun = uSunC * nl * sh; else sh = 0.;
  vec3 dif = alb * (Eb + sun);
#ifdef DS
  if (leaf) dif += E * vec3(.024, .027, .032);                                                      // waxy: in the shade they show more of the sky than of themselves
#endif

  // ---- torch
  if (uTorch > 0.) { vec3 L = -V; float c = dot(L, uTorD), s = smoothstep(.80, .97, c) * .9 + smoothstep(.55, .95, c) * .1; vec3 t = vec3(1., .95, .86) * uTorch * s / (1. + dist * dist * .55); dif += alb * t * sat(dot(N, V)); el += lum(t) * .3; }

  // ---- specular
  float metal = mp.x; rough = max(rough, .34 * metal); vec3 spc = vec3(0.), env = vec3(0.); float nv = flag == 3 ? max(abs(dot(N, V)), .45) : sat(dot(N, V)) + 1e-4;                   // a leaf card seen edge-on is no mirror
#ifdef LITE
  env = mix(uSkyB, uSkyA, .5) * uDay * min(el * 1.5, .5); spc = env * .03;
#else
  vec3 F0 = mix(vec3(.08 * mp.z), alb, metal); dif *= 1. - metal; if (flag == 3) { F0 = vec3(.04); rough = min(rough, .5); }
  vec3 R = reflect(-V, N); vec2 ab = envBRDF(rough, nv);
  if (uEnvN > 0 && flag != 3) env = envSpec(vP, R, rough, room) * uDay * clamp(el / (max(rs.w, 1e-4) * max(uDay, .02)), 0., 2.5);      // the room as seen from its middle, dimmed where little light gets to
  else env = mix(uSkyB, uSkyA, R.y * .5 + .5) * el;
  env = mix(env, vec3(lum(env)), max(.55 * metal, .42)); spc = env * (F0 * ab.x + ab.y) * (flag == 3 ? .25 : flag == 5 ? .45 : flag == 0 && vM.z > 250 ? 0. : 1.);          // dusty things take little colour from the sky; panes face the trees; a crack is hollow and mirrors nothing
  if (sh > 0. && ng > 0.) { vec3 H = normalize(V + uSunD); float a = max(rough * rough, .02), vh = sat(dot(V, H)); vec3 F = F0 + (1. - F0) * pow(1. - vh, 5.); spc += uSunC * sh * sat(nl) * F * min(ggx(N, H, a), 40.) * (flag == 3 ? .12 : .25) / max(.1, mix(sat(nl) * nv, 1., a)); }
#endif
  vec3 c = dif + spc;

  if (flag == 1) c = alb * (rs.z > .01 ? 1.6 * rs.z : .5 * el);                                          // lamp
  else if (flag == 2) c = alb * alb * uSkyA * uDay * (vM.z > 250 ? mix(2.4, 11., uDay) : 2.4) * (.75 + .5 * nr.r) + spc * .3;    // pane lit from behind; the rough ones are open to the day and burn out
#ifdef GL
  if (flag != 2) { float fr = .04 + .96 * pow(1. - nv, 5.), gl = sh * smoothstep(.99984, .99996, dot(reflect(-V, N), uSunD)) * uDay; alpha = clamp(vC.a + fr * .8 + gl, 0., 1.); c = dif * vC.a / max(alpha, .01) + (env * fr + uSunC * gl * 6.) / max(alpha, .01); }
#endif
#ifdef DC
  if (flag == 6) alpha = mp.w > .5 ? smoothstep(.38, .66, vC.a + (lum(tx) - .5) * 5.) : smoothstep(.40, .62, vC.a + (lum(tx) * 2.6 - .34)); else alpha *= vC.a; if (alpha < .004) discard;
#endif
  float fg = 1. - exp(-max(dist - 14., 0.) * uFogD); c = mix(c, uFog * uDay, fg * step(.5, float(uDay > 0.)));
#ifdef DBG_N
  c = N * .5 + .5;
#endif
  o = vec4(max(c, 0.), alpha);
}`

/** sun depth pass */
export const depthVert = /* glsl */ `
precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 uQo, uQe; uniform vec2 uTo, uTe;
in vec4 position; in vec2 uv; in vec4 aMat; out vec2 vT; flat out int vLy; flat out int vF;
void main() { vT = uv * uTe + uTo; ivec4 m = ivec4(aMat + .5); vLy = m.x; vF = m.y; gl_Position = projectionMatrix * (viewMatrix * (modelMatrix * vec4(position.xyz * uQe + uQo, 1.))); }`
export const depthFrag = /* glsl */ `
precision highp float; precision highp int; precision highp sampler2DArray; uniform sampler2DArray tDec; in vec2 vT; flat in int vLy; flat in int vF; out vec4 o;
void main() { if (vLy >= 128 && texture(tDec, vec3(vT, float(vLy - 128)), -1.).a < .45) discard; o = vec4(1.); }`

export const skyVert = /* glsl */ `
precision highp float; uniform mat4 uInv; in vec3 position; out vec3 vD;
void main() { gl_Position = vec4(position.xy, 1., 1.); vec4 a = uInv * vec4(position.xy, 1., 1.), b = uInv * vec4(position.xy, -1., 1.); vD = a.xyz / a.w - b.xyz / b.w; }`
export const skyFrag = common + /* glsl */ `
in vec3 vD; out vec4 o; uniform vec3 uSunD, uSunC; uniform float uDay, uTime;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + 1.), f.x), f.y); }
void main() {
  vec3 d = normalize(vD); float y = max(d.y, 0.), s = max(dot(d, uSunD), 0.);
  vec3 z = mix(vec3(.13, .36, .86), vec3(.09, .46, 1.85), uDay) * 1.05, hz = mix(vec3(.62, .82, 1.), vec3(.52, 1.18, 2.35), uDay) * 1.05, c = mix(hz, z, pow(sat(y * 1.15), .62));
  c += vec3(1.2, 1.2, 1.05) * pow(s, 3.) * .45 + vec3(1., .86, .66) * (pow(s, 6.) * .22 + pow(s, 60.) * .5); c = mix(mix(c, vec3(.62, .60, .55), smoothstep(0., -.12, d.y)), vec3(.014, .012, .010), smoothstep(-.12, -.20, d.y));
  if (d.y > .02) { vec2 p = d.xz / (d.y + .12); float k = n2(p * 1.6) * .5 + n2(p * 3.4 + 7.) * .27 + n2(p * 8. + uTime * .004) * .15 + n2(p * 17.) * .08; c = mix(c, vec3(1.7, 1.9, 2.3), smoothstep(.58, .94, k) * .26 * smoothstep(.02, .25, d.y)); }
  c *= uDay; if (uDay < .5) { vec2 g = floor(d.xz / (abs(d.y) + .25) * 130.); float st = step(.9972, h(g)); c += vec3(.8, .9, 1.) * st * .03 * h(g + 3.) * smoothstep(.02, .2, d.y); c += vec3(.012, .02, .045) * (1. - uDay); }
  c += uSunC * smoothstep(.99985, .99997, s) * 30. * uDay;
  o = vec4(c, 1.);
}`

// ---- dust in the air, seen only where the sun reaches it; the cloud wraps around the visitor
export const dustVert = `
precision highp float; precision highp sampler2D;
uniform mat4 viewMatrix, projectionMatrix, uShM; uniform vec3 uCam; uniform sampler2D tSh; uniform float uTime, uDust, uPx; in vec4 position; out float vA;
void main() {
  float k = position.w; vec3 box = vec3(4.6, 2.8, 4.6), p = position.xyz * box + vec3(sin(uTime * .13 + k * 41.) * .35, sin(uTime * .09 + k * 73.) * .22 - uTime * .010 * (.3 + k), cos(uTime * .11 + k * 57.) * .35);
  p = uCam + mod(p - uCam + box * .5, box) - box * .5; vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; float z = -v.z, s = uPx * (.0011 + .0017 * fract(k * 17.)) / max(z, .1);
  vec3 q = (uShM * vec4(p, 1.)).xyz; float lit = q.x > 0. && q.x < 1. && q.y > 0. && q.y < 1. ? step(q.z - .0006, textureLod(tSh, q.xy, 0.).r) : 0.;
  vA = lit * uDust * smoothstep(.22, .6, z) * (1. - smoothstep(1.7, 2.3, length(p - uCam))) * min(s * s, 1.) * (.35 + .65 * fract(k * 29.)); gl_PointSize = clamp(s, 1., 4.); if (vA < .004) gl_Position = vec4(2., 2., 2., 1.);
}`
export const dustFrag = `
precision highp float; uniform vec3 uSunC; in float vA; out vec4 o;
void main() { vec2 d = gl_PointCoord - .5; o = vec4(uSunC * vA * .55 * smoothstep(.5, .1, length(d)), 0.); }`
