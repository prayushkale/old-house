"""Looks for surfaces that lie exactly in each other: they flicker, and the light bake turns them black.
blender -b --factory-startup -P coplanar.py -- BUILD_DIR [metres between samples]"""
import json, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

d, *R = sys.argv[sys.argv.index('--') + 1:]; STEP = float(R[0]) if R else .12
Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); rooms = J['rooms']; Ps, Is, src, k = [], [], [], 0
for i in range(int(Z['n'])):
    name, g = Z[f'{i}/key']; P, A, I = Z[f'{i}/P'], Z[f'{i}/A'], Z[f'{i}/I']
    if g not in ('lm', 'vl') or not len(I): continue
    Ps.append(P); Is.append(I + k); k += len(P); src.append(np.stack([np.full(len(I), g == 'lm'), A[I[:, 0], 3], A[I[:, 0], 0]], 1))
P, I, src = np.concatenate(Ps).astype(np.float64), np.concatenate(Is), np.concatenate(src); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-8; I, src, fn, ar = I[ok], src[ok], fn[ok] / ar[ok][:, None], ar[ok] / 2
T = BVHTree.FromPolygons(P.tolist(), I.tolist(), all_triangles=True); r = np.random.default_rng(2); q = np.flatnonzero(src[:, 0] == 1); n = np.maximum(1, np.ceil(ar[q] / STEP ** 2)).astype(int); q = np.repeat(q, n); a, b = r.random(len(q)), r.random(len(q)); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]
X = P[I[q, 0]] + (P[I[q, 1]] - P[I[q, 0]]) * a[:, None] + (P[I[q, 2]] - P[I[q, 0]]) * b[:, None]; H = {}
for j, x in zip(q, X):
    o, v = Vector(x - fn[j] * .0012), Vector(fn[j]); t = 0.0
    for _ in range(6):
        h, nn, m, s = T.ray_cast(o, v, .0024 - t)
        if m is None: break
        t += s + 1e-5; o = h + v * 1e-5
        if m == j or abs(t - 1e-5 - .0012) > 2.5e-4 or abs(fn[m] @ fn[j]) < .9995: continue
        if (src[m] == src[j]).all() and fn[m] @ fn[j] > 0 and len(set(I[m]) & set(I[j])): continue          # neighbours in one patch
        key = (*(x / .25).round().astype(int), *fn[j].round().astype(int)); e = H.setdefault(key, [0, np.zeros(3), src[j], src[m], fn[j], fn[m] @ fn[j]]); e[0] += 1; e[1] += x; break
print('COINCIDE', sum(e[0] for e in H.values()), 'of', len(q), 'samples'); L = {}
for e in H.values(): L.setdefault((rooms[e[2][1]], int(e[2][2]), rooms[e[3][1]], int(e[3][2]), 'back to back' if e[5] < 0 else 'same way', *e[4].round(1)), []).append(e)
for k, v in sorted(L.items(), key=lambda u: -sum(e[0] for e in u[1])): c = sum(e[1] for e in v) / sum(e[0] for e in v); p = np.array([e[1] / e[0] for e in v]); print(f'{sum(e[0] for e in v):5d}  {k[0]} layer {k[1]} on {k[2]} layer {k[3]}, {k[4]}, facing {np.array(k[5:])}  x {p[:, 0].min():.2f}..{p[:, 0].max():.2f}  y {p[:, 1].min():.2f}..{p[:, 1].max():.2f}  z {p[:, 2].min():.2f}..{p[:, 2].max():.2f}')
