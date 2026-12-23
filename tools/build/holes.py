"""Looks for gaps: rays from eye height in every room; where the first thing met is the back of a one-sided surface, the visitor would see through it.
blender -b --factory-startup -P holes.py -- BUILD_DIR [eyes per room] [rays per eye]
blender -b --factory-startup -P holes.py -- BUILD_DIR spots.json [rays per eye]      only from where visitors can stand (walk.py --reach), listed by how large a gap looks from the worst spot"""
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

d, *R = sys.argv[sys.argv.index('--') + 1:]; SPOTS = json.load(open(R[0])) if R and R[0].endswith('.json') else None; EYES, RAYS = (int(R[0]) if R and not SPOTS else 24), (int(R[1]) if len(R) > 1 else 1500)
Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); rooms = J['rooms']; Ps, Is, one, src, k = [], [], [], [], 0
for i in range(int(Z['n'])):
    name, g = Z[f'{i}/key']; P, A, I = Z[f'{i}/P'], Z[f'{i}/A'], Z[f'{i}/I']
    if g in ('dc', 'gl') or not len(I): continue
    f = A[I[:, 0], 1]; I = I[f != 3]                                                                    # leaves are left out
    if not len(I): continue
    Ps.append(P); Is.append(I + k); k += len(P); one.append(np.full(len(I), g in ('lm', 'vl'))); src.append(np.stack([np.full(len(I), i), A[I[:, 0], 3], A[I[:, 0], 0]], 1))
P, I, one, src = np.concatenate(Ps).astype(np.float64), np.concatenate(Is), np.concatenate(one), np.concatenate(src); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-9; I, one, src, fn = I[ok], one[ok], src[ok], fn[ok]; fn /= np.linalg.norm(fn, axis=1, keepdims=True)
T = BVHTree.FromPolygons(P.tolist(), I.tolist(), all_triangles=True); r = np.random.default_rng(1); H = {}; seen = {}; C = np.array(J['col']); C0, C1 = C.min(1), C.max(1)
def look(o, D):
    """rays that meet the back of a one-sided surface with nothing behind it to close the gap -> [(point, face)]"""
    out = []
    for v in D:
        v = Vector(v); q, nn, j, s = T.ray_cast(o, v, 60)
        if j is None or not one[j] or fn[j] @ np.array(v) < .02: continue
        a, dist, good = q, 0.0, False
        for _ in range(6):
            a = a + v * 2e-4; q2, n2, j2, s2 = T.ray_cast(a, v, .06)
            if j2 is None: break
            dist += s2
            if not one[j2] or fn[j2] @ np.array(v) < 0: good = dist < .06; break
            a = q2
        if not good: out.append((np.array(q), j))
    return out


if SPOTS:
    E = {}; n = 0
    for x, y, z in SPOTS:
        for up in (1.6, 1.0):
            o = Vector((x, y, z + up)); D = r.normal(size=(RAYS, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); c = {}; n += 1
            for q, j in look(o, D): k = (*(q / .8).round().astype(int), int(src[j][1]), int(src[j][2])); e = c.setdefault(k, [0, np.zeros(3), j]); e[0] += 1; e[1] += q
            for k, e in c.items():
                w = E.setdefault(k, [0, 0, None]); w[0] += e[0]
                if e[0] > w[1]: w[1] = e[0]; w[2] = (e[1] / e[0], e[2], np.array(o))
    print('SPOTS', n, 'eyes x', RAYS, 'rays;', len(E), 'places, rays lost', sum(e[0] for e in E.values()))
    for k, (t, m, (q, j, o)) in sorted(E.items(), key=lambda u: -u[1][1])[:70]: print('HOLE %.2f%% (%5d in all) at %s back of %s layer %d facing %s  from %s' % (100 * m / RAYS, t, q.round(2), rooms[src[j][1]], src[j][2], fn[j].round(1), o.round(2)))
    sys.exit()
for name, b in J['meta']['rooms'].items():
    lo, hi = np.array(b['lo']), np.array(b['hi']); n = t = 0
    while n < EYES and t < EYES * 12:
        t += 1; o = Vector((r.uniform(lo[0] + .2, hi[0] - .2), r.uniform(lo[1] + .2, hi[1] - .2), hi[2] - .35)); q, nn, j, s = T.ray_cast(o, Vector((0, 0, -1)), 6)
        if j is None or fn[j][2] < .5: continue                                                          # the eye has to stand on something
        o = q + Vector((0, 0, r.choice([1.0, 1.55, 1.6])))
        if o.z > hi[2] - .05 or ((C0 < np.array(o) - [0, 0, .5]) & (C1 > np.array(o) - [0, 0, .5])).all(1).any(): continue          # nobody stands inside a wall
        n += 1; D = r.normal(size=(RAYS, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); seen[name] = n
        for v in D:
            v = Vector(v); q, nn, j, s = T.ray_cast(o, v, 60)
            if j is None and v.z < -.10:                                                                # looking down there is always something, or a piece is missing: where does this ray leave the room?
                k_ = min((((hi if v[a] > 0 else lo)[a] - o[a]) / v[a], a) for a in range(3) if abs(v[a]) > 1e-6)[0]; q = np.array(o + v * max(k_, 0)); e = H.setdefault((name, 'void', *(q / .3).round().astype(int)), [0, np.zeros(3), None, None, np.array(o)]); e[0] += 1; e[1] += q; continue
            if j is None or not one[j] or fn[j] @ np.array(v) < .02: continue
            a, dist = q, 0.0; good = False
            for _ in range(6):                                                                         # something facing the eye right behind it closes the gap
                a = a + v * 2e-4; q2, n2, j2, s2 = T.ray_cast(a, v, .06)
                if j2 is None: break
                dist += s2
                if not one[j2] or fn[j2] @ np.array(v) < 0: good = dist < .06; break
                a = q2
            if good: continue
            key = (name, *(np.array(q) / .3).round().astype(int), *fn[j].round().astype(int)); e = H.setdefault(key, [0, np.zeros(3), src[j], fn[j], np.array(o)]); e[0] += 1; e[1] += np.array(q)
tot = {k: v * RAYS for k, v in seen.items()}; print('GAPS rooms', {k: sum(e[0] for q, e in H.items() if q[0] == k) for k in seen}, 'of', RAYS, 'rays x', EYES)
for k in seen:
    for q, e in sorted(((q, e) for q, e in H.items() if q[0] == k), key=lambda u: (u[1][2] is not None, -u[1][0]))[:9]:
        if e[2] is None: print('VOID %-9s %5.2f%% leaves the room at %s  seen from %s' % (k, 100 * e[0] / tot[k], (e[1] / e[0]).round(2), e[4].round(2))); continue
        if e[0] > 3: print('GAP %-9s %5.2f%% at %s back of %s layer %d facing %s  seen from %s' % (k, 100 * e[0] / tot[k], (e[1] / e[0]).round(2), rooms[e[2][1]], e[2][2], e[3].round(1), e[4].round(2)))
