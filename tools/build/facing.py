"""Cloths and sheets are drawn from both sides but carry one light value. Finds the ones whose front lies against a wall or in a pile, so that the bake reads the light on their open side.
blender -b --factory-startup -P facing.py -- BUILD_DIR      -> BUILD_DIR/flip.npy, one mark for every vertex with vertex light"""
import json, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

t0 = time.time(); d = sys.argv[sys.argv.index('--') + 1]; Z = np.load(d + '/scene.npz'); Ps, Is, k, todo, o = [], [], 0, [], 0
for i in range(int(Z['n'])):
    name, g = map(str, Z[f'{i}/key']); I = Z[f'{i}/I']
    if g in ('dc', 'gl') or not len(I): continue
    P, A = Z[f'{i}/P'], Z[f'{i}/A']; solid = (A[I[:, 0], 1] != 3) & (A[I[:, 0], 0] < 128); used, J = np.unique(I[solid], return_inverse=True); Ps.append(P[used]); Is.append(J.reshape(-1, 3) + k); k += len(used)
    if g == 'ds' and len(used): todo.append((i, name, o, used, J.reshape(-1, 3)))
    if g != 'lm': o += len(P)
T = BVHTree.FromPolygons(np.concatenate(Ps).tolist(), np.concatenate(Is).tolist(), all_triangles=True); r = np.random.default_rng(1); D = r.normal(size=(14, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); flip = np.zeros(o, bool); out = []; n = 0
for i, name, o, used, I in todo:
    P, N = Z[f'{i}/P'][used].astype(float), Z[f'{i}/N'][used].astype(float); _, key = np.unique((P * 1e4).round().astype(np.int64) @ np.array([1, 3000017, 9000000000019 % (1 << 40)]), return_inverse=True); key = key.ravel(); root = np.arange(key.max() + 1); E = key[np.concatenate([I[:, [0, 1]], I[:, [1, 2]]])]
    while True:                                                               # pieces that hang together
        m = np.minimum(root[E[:, 0]], root[E[:, 1]]); new = root.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
        if (new == root).all(): break
        root = new
    root = root[key]; order = np.argsort(root, kind='stable'); cut = np.flatnonzero(np.diff(root[order])) + 1
    for q in np.split(order, cut):
        if len(q) < 12: continue
        n += 1; free = [0., 0.]; s = r.choice(q, 8, replace=False)
        for j in s:
            for side in (0, 1):
                w = N[j] * (1 - 2 * side); p = Vector(P[j] + w * .006)
                for v in np.where((D @ w > 0)[:, None], D, -D): h = T.ray_cast(p, Vector(v), 2.5); free[side] += h[3] if h[0] is not None else 2.5
        if free[1] > 1.7 * free[0]: flip[o + used[q]] = True; out.append((free[1] / max(free[0], .1), name, P[q].mean(0).round(2).tolist()))
np.save(d + '/flip.npy', flip); print('FACING', len(out), 'of', n, 'loose pieces face a wall or lie face down:', ', '.join(f'{b} {c}' for _, b, c in sorted(out, key=lambda t: -t[0])[:12]), f'{time.time() - t0:.0f} s')
