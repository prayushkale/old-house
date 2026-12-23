"""Checks the guided tour against the collision boxes and draws a plan.   walk.py house.json [plan.png]
walk.py house.json spots.json --reach   writes every spot a visitor can stand on (for holes.py)"""
import json, math, sys
import numpy as np
J = json.load(open(sys.argv[1])); C = np.array(J['col'], float); c = C.mean(1); ax = [(C[:, i] - C[:, 0]) for i in (4, 2, 1)]; h = np.stack([np.linalg.norm(a, axis=1) / 2 for a in ax], 1); R = np.stack([a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9) for a in ax], 1)
T = J['meta']['terrain']; tz = np.array(T['z']).reshape(T['ny'], T['nx'])


def ground(x, y, z):
    """highest support not more than a step above z"""
    best = -9.0; i, j = np.clip((x - T['x0']) / T['d'], 0, T['nx'] - 1.001), np.clip((y - T['y0']) / T['d'], 0, T['ny'] - 1.001); a, b = int(i), int(j); f, g = i - a, j - b; best = (tz[b, a] * (1 - f) + tz[b, a + 1] * f) * (1 - g) + (tz[b + 1, a] * (1 - f) + tz[b + 1, a + 1] * f) * g
    o = np.array([x, y, z + .42]); q = np.einsum('nij,nj->ni', R, o - c); d = np.einsum('nij,j->ni', R, np.array([0, 0, -1.])); d = np.where(abs(d) < 1e-9, 1e-9, d); t0, t1 = (-h - q) / d, (h - q) / d; a, b = np.minimum(t0, t1).max(1), np.maximum(t0, t1).min(1); ok = (a <= b) & (a > 0); best = max(best, (o[2] - a[ok]).max() if ok.any() else -9)
    for p in J['ramps']:
        p = np.array(p, float)
        for k in ((0, 1, 2), (0, 2, 3)):
            A, B, D = p[list(k)]; n = np.cross(B - A, D - A)
            if abs(n[2]) < 1e-9: continue
            w = np.linalg.solve(np.array([[B[0] - A[0], D[0] - A[0]], [B[1] - A[1], D[1] - A[1]]]), np.array([x, y]) - A[:2])
            if w.min() > -1e-6 and w.sum() < 1 + 1e-6: zz = A[2] + w[0] * (B[2] - A[2]) + w[1] * (D[2] - A[2]); best = max(best, zz) if zz <= z + .42 else best
    return best


def clear(x, y, z):
    """distance to the nearest box at body height"""
    m = 9.0
    for dz in (.58, .9, 1.25): p = np.array([x, y, z + dz]); q = np.einsum('nij,nj->ni', R, p - c); e = np.maximum(abs(q) - h, 0); m = min(m, np.linalg.norm(e, axis=1).min())
    return m


def along():
    """the path of the guided tour, a smooth curve through its waypoints: (x, y, floor, clearance)"""
    P = np.array([[w['x'], w['y']] for w in J['meta']['tour']]); z = 0.0; path = []
    for i in range(len(P) - 1):
        a, b, e, f = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, 9)[:-1]:
            p = .5 * (2 * b + (e - a) * t + (2 * a - 5 * b + 4 * e - f) * t * t + (3 * b - a - 3 * e + f) * t ** 3); z = ground(*p, z); path.append((*p, z, clear(*p, z)))
    return path


def reach(step=.5):
    """every spot a visitor can stand on, spread out from the guided tour"""
    seen = {}; todo = [(x, y, z, x, y) for x, y, z, _ in along()]; out = []
    while todo:
        x, y, g, fx, fy = todo.pop(); ok = True
        for t in (.33, .67, 1.0):                                                       # in short strides, so that stairs count
            u, v = fx + (x - fx) * t, fy + (y - fy) * t; z = g; g = ground(u, v, z); ok = ok and -3 < g <= z + .42 and g > z - 1.2 and clear(u, v, g) >= .19
        k = (round(x / step), round(y / step), round(g / .5))
        if not ok or k in seen: continue
        seen[k] = 1; out.append((round(x, 3), round(y, 3), round(float(g), 3))); todo += [(k[0] * step + a, k[1] * step + b, g, x, y) for a, b in ((step, 0), (-step, 0), (0, step), (0, -step))]
    return out


if __name__ == '__main__' and '--reach' in sys.argv: E = reach(); json.dump(E, open(sys.argv[2], 'w')); print(len(E), 'spots')
elif __name__ == '__main__':
    W = J['meta']['tour']; path = along(); bad = [(i, p) for i, p in enumerate(path) if p[3] < .12]
    for i, (x, y, z, q) in bad: print(f'tour {i // 8:3d}+{i % 8 / 8:.2f} ({x:.2f},{y:.2f},{z:.2f}) clearance {q:.2f}')
    print('waypoints', len(W), 'seconds', round(sum(w['t'] for w in W)), 'tight spots', len(bad))
    if len(sys.argv) > 2:
        import cv2
        S = 60; X0, Y0, X1, Y1 = -14, -11.5, 16, 14; im = np.full((int((Y1 - Y0) * S), int((X1 - X0) * S), 3), 245, np.uint8); X = lambda p: np.int32([[(x - X0) * S, (Y1 - y) * S] for x, y in p])
        for k in np.argsort(C[:, :, 2].max(1)):
            lo, hi = C[k, :, 2].min(), C[k, :, 2].max()
            if hi < .5 or lo > 2.0: continue
            v = 60 if hi - lo > 1.6 else 170; cv2.fillConvexPoly(im, cv2.convexHull(X(C[k][:, :2])), (v, v, v), cv2.LINE_AA)
        for (x, y, z, q) in path: cv2.circle(im, tuple(int(v) for v in X([(x, y)])[0]), 3, (0, 0, 220) if q < .12 else (0, 150, 0), -1)
        cv2.imwrite(sys.argv[2], im)
