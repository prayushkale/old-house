"""Wear on the walls and floors, drawn as geometry that shares the wall's light: cracks, flaked paint, stains, mould."""
from back import *
from scipy.spatial import Delaunay


def onface(b, f, U, V, I, mat, c=None, off=.003, mul=None, alpha=1.0, flag=0, us=1.0, rough=1.0, uv=None):
    """triangles given in wall coordinates (metres from the lower left corner)"""
    f = F[f] if isinstance(f, str) else f; U = np.clip(np.asarray(U, float), .001, f.W - .001); V = np.clip(np.asarray(V, float), .001, f.H - .001); P = f.o + U[:, None] * f.u + V[:, None] * f.v + (f.disp(U, V) + off)[:, None] * f.n; o = b.R, b.t; b.R, b.t = f.R, f.t; T_ = np.stack([U, -V], -1) / M[mat]['tile'] * us + [(f.cid * .37) % 1, (f.cid * .61) % 1] if uv is None else uv
    try:
        with b.ctx(room=f.room, warpf=f.__dict__.get('warpf') or b.warpf): b.tri(P, np.tile(f.n, (len(P), 1)), T_, I, mat, c, rough=rough, flag=flag, mul=mul, grp='dc', L=np.stack([np.full(len(P), float(f.cid)), U / f.W, V / f.H], 1), alpha=alpha)
    finally: b.R, b.t = o


def strip(b, f, Q, w, mat, c, off, seed=0, jag=.45, **k):
    """ribbon along Q (n,2) with ragged edges"""
    r = np.random.default_rng(seed); Q = np.asarray(Q, float); n = len(Q); t = np.gradient(Q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); m = np.stack([-t[:, 1], t[:, 0]], 1); w = np.broadcast_to(np.asarray(w, float), n) / 2; a = Q + m * (w * (1 + jag * r.uniform(-1, 1, n)))[:, None]; e = Q - m * (w * (1 + jag * r.uniform(-1, 1, n)))[:, None]
    i = np.arange(n - 1); I = np.concatenate([np.stack([n + i, n + i + 1, i + 1], 1), np.stack([n + i, i + 1, i], 1)]); P = np.concatenate([a, e]); q = P[I]; ar = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); I[ar < 0] = I[ar < 0][:, ::-1]; onface(b, f, P[:, 0], P[:, 1], I, mat, c, off, **k)


def path(pts, step=.03, rough=.012, seed=0):
    r = np.random.default_rng(seed); p = np.asarray(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(3, int(L[-1] / step)); s = np.linspace(0, L[-1], n); q = np.stack([np.interp(s, L, p[:, k]) for k in (0, 1)], 1); j = np.cumsum(r.normal(0, 1, (n, 2)), 0); j -= np.linspace(0, 1, n)[:, None] * j[-1]; j = j / max(np.abs(j).max(), 1e-6) * rough * 1.6 + r.normal(0, rough * .45, (n, 2)); j[0] = j[-1] = 0; return q + j


def lite(c, k=.42): return '%02x%02x%02x' % tuple(int(v + (255 - v) * k) for v in (int(c[i:i + 2], 16) for i in (0, 2, 4)))


def crack(b, f, pts, w=.006, seed=0, rim=None, rc='a99b86', rough=.012, dark='241e19', step=.03, taper=True, branch=0):
    """open crack: broken rim of bare plaster, black gap inside"""
    q = path(pts, step, rough, seed); n = len(q); s = np.linspace(0, 1, n); k = (np.clip(np.minimum(s, 1 - s) * 7, .18, 1) if taper else np.ones(n)) * (1 + .35 * np.sin(s * 23 + seed)); r = np.random.default_rng(seed + 50)
    if rim:                                                                                # plaster broken away in places, never an even border
        a = r.uniform(0, 6.28, 4); e = np.sin(s * 9 + a[0]) * .5 + np.sin(s * 21 + a[1]) * .4 + np.sin(s * 47 + a[2]) * .35; strip(b, f, q + r.normal(0, w * .12, q.shape), (w * 1.12 + rim * .55 * np.clip(e, 0, 1.2)) * k, 'crackcon', rc, .0022, seed + 1, .8)
        L_ = float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
        for i in range((int(L_ / .30) + (r.random() < .6)) * (abs(f.n[2]) < .5 and rim >= .012)): j = int(r.integers(1, n - 1)); d = q[min(j + 1, n - 1)] - q[j - 1]; d = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9); sg = r.choice((-1, 1)); R_ = rim * r.uniform(.35, .95); flake(b, f, *(q[j] + d * sg * R_ * .55), R_, 'crackcon', rc, seed * 13 + i, r.uniform(.6, 1.3), a=r.uniform(0, 180), rim=lite(rc))
    strip(b, f, q, w * k, 'plain', dark, .0036, seed, .5, rough=2)
    for i in range(branch): j = int(r.integers(n // 6, n - 2)); a = r.uniform(0, 6.28); L = r.uniform(.06, .22); crack(b, f, [q[j], q[j] + L * np.array([math.cos(a), math.sin(a)])], w * .45, seed * 7 + i, None, rough=rough * .6, dark=dark)


def deepcrack(b, f, pts, ws, seed=0, wall='5a4338', dark='15100e', rough=.010, step=.012, chips=(), cc='9c7c4c'):
    """a gap one could put a finger in: brick shows on one side, black behind, crisp stepped edges; chips (place 0..1, side, radius, asp) are spots where the plaster has gone"""
    r = np.random.default_rng(seed + 50); g = path(pts, .05, rough, seed); q = path(g, step, .0022, seed + 1); n = len(q); s = np.linspace(0, 1, n); t = np.gradient(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); m = np.stack([-t[:, 1], t[:, 0]], 1)
    w = np.interp(s, np.linspace(0, 1, len(ws)), ws) * (1 + .20 * np.repeat(r.uniform(-1, 1, n // 4 + 1), 4)[:n] + .10 * r.uniform(-1, 1, n))
    for p, sd, rad, asp in chips: i = int(p * (n - 1)); flake(b, f, *(q[i] + m[i] * sd * (w[i] * .5 + rad * .55)), rad, 'plaster', cc, seed * 17 + int(p * 99), asp, rim='dbe4e2', rough=.42, a=math.degrees(math.atan2(t[i, 1], t[i, 0])))
    strip(b, f, q, w, 'crackcon', wall, .0038, seed + 1, .16); strip(b, f, q + m * (w * .17 * np.sin(s * 8 + seed))[:, None], w * .64, 'plain', dark, .0046, seed + 2, .22, rough=2)


def gap(b, f, P, c='120f0d', off=.0046):
    """a hole in the wall, seen as plain darkness; P runs clockwise along the upper edge and back along the lower one"""
    P = np.array(P); n = len(P) // 2; A, B_ = P[:n], P[n:][::-1]; k = np.arange(n - 1); I = np.concatenate([np.stack([n + k, n + k + 1, k + 1], 1), np.stack([n + k, k + 1, k], 1)]); Q = np.concatenate([A, B_]); onface(b, f, Q[:, 0], Q[:, 1], I, 'plain', c, off, rough=2)


def blob2(r, rad, asp=1.0, n=22, rough=.35):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 1 + rough * (np.sin(t * 2 + r.random() * 6) * .5 + np.sin(t * 3 + r.random() * 6) * .4 + np.sin(t * 5 + r.random() * 6) * .3) + r.normal(0, rough * .22, n); return np.stack([np.cos(t) * rad * k, np.sin(t) * rad * k * asp], 1)


def flake(b, f, u, v, rad, mat='crackcon', c='a3947f', seed=0, asp=1.0, rim='f0f2ee', rough=.35, a=0, inner=None):
    """spot where the paint has come off: bare ground, pale broken edge"""
    r = np.random.default_rng(seed); q = blob2(r, rad, asp, max(7, int(6 + rad * 190)), rough); t = math.radians(a); q = q @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); n = len(q); k = np.arange(n); I = np.stack([np.full(n, n), k, (k + 1) % n], 1)
    if rim: p = q * (1 + .0035 / max(rad, .004)) + [.0012, -.0016]; onface(b, f, np.append(p[:, 0], 0) + u, np.append(p[:, 1], 0) + v, I, 'paint', rim, .0021)
    onface(b, f, np.append(q[:, 0], 0) + u, np.append(q[:, 1], 0) + v, I, mat, c, .0030, mul=np.append(r.uniform(.72, .95, n), 1.08)[:, None] * np.ones(3), us=1.7)
    if inner: p = blob2(r, rad * .5, asp, 14, .5) + r.normal(0, rad * .15, 2); m = len(p); j = np.arange(m); onface(b, f, np.append(p[:, 0], 0) + u, np.append(p[:, 1], 0) + v, np.stack([np.full(m, m), j, (j + 1) % m], 1), inner[0], inner[1], .0038, us=1.5)


def flakes(b, f, n, area, rad=(.004, .03), seed=0, avoid=(), pw=2.6, **k):
    r = np.random.default_rng(seed); f = F[f] if isinstance(f, str) else f
    for i in range(n):
        u, v = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); s = rad[0] + (rad[1] - rad[0]) * r.random() ** pw
        if any(x0 - s < u < x1 + s and y0 - s < v < y1 + s for x0, x1, y0, y1 in avoid): continue
        flake(b, f, u, v, s, seed=seed * 101 + i, asp=r.uniform(.5, 1.3), a=r.uniform(0, 180), **k)


def stain(b, f, u0, v0, w, h, al, mat='plain', c='2b2a22', g=.06, us=1.0, hard=True, off=.0026, rough=1.0, mul=None):
    """soft or speckled discolouration; al(s, t, U, V) -> opacity on 0..1 coordinates"""
    f = F[f] if isinstance(f, str) else f; w = min(w, f.W - u0); h = min(h, f.H - v0); ho = [q for q in f.holes if q[0] < u0 + w and q[1] > u0 and q[2] < v0 + h and q[3] > v0]; U, V = np.meshgrid(lines(u0, u0 + w, g, [x for q in ho for x in q[:2]]), lines(v0, v0 + h, g, [x for q in ho for x in q[2:4]])); S_, T_ = (U - u0) / w, (V - v0) / h; e = np.clip(np.minimum.reduce([S_ * w, (1 - S_) * w, T_ * h, (1 - T_) * h]) / (g * 1.5), 0, 1); A = np.clip(al(S_, T_, U, V), 0, 1.4) * np.where((V < .01) | (V > f.H - .01) | (U < .01) | (U > f.W - .01), 1, e); H_, W_ = U.shape; i = np.arange(H_ * W_).reshape(H_, W_); q = [i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()]; I = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]); a = A.ravel(); I = I[(a[I] > .02).any(1)]
    for q in ho: cu, cv = U.ravel()[I].mean(1), V.ravel()[I].mean(1); I = I[~((cu > q[0]) & (cu < q[1]) & (cv > q[2]) & (cv < q[3]))]                     # nothing hangs in the air of a doorway
    if len(I): u = np.unique(I); mp = np.full(H_ * W_, -1); mp[u] = np.arange(len(u)); onface(b, f, U.ravel()[u], V.ravel()[u], mp[I], mat, c, off, alpha=np.minimum(a[u], 1), flag=6 if hard else 0, us=us, rough=rough, mul=None if mul is None else mul(U, V).reshape(-1, 3)[u])


def page(b, f, cu, cv, w, h, name, rot=0, c=None, g=.06, off=.0034, alpha=1.0, flip=False):
    """a painted stain page (stains.py) w x h metres large, centred on (cu, cv) and turned by rot degrees; whatever would hang over the edge of the face is cut away"""
    f = F[f] if isinstance(f, str) else f; S_, T_ = np.meshgrid(np.linspace(0, 1, max(2, int(w / g) + 1)), np.linspace(0, 1, max(2, int(h / g) + 1))); a = math.radians(rot); x, y = (S_ - .5) * w, (T_ - .5) * h; U, V = cu + x * math.cos(a) - y * math.sin(a), cv + x * math.sin(a) + y * math.cos(a)
    n, m = S_.shape; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); I = np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)]); u, v = U.ravel(), V.ravel(); ok = (u > .001) & (u < f.W - .001) & (v > .001) & (v < f.H - .001); I = I[ok[I].all(1)]
    if not len(I): return
    k = np.unique(I); mp = np.full(n * m, -1); mp[k] = np.arange(len(k)); onface(b, f, u[k], v[k], mp[I], name, c, off, alpha=alpha, uv=np.stack([(1 - S_ if flip else S_).ravel()[k], 1 - T_.ravel()[k]], -1))


ns = lambda U, V, s, k=0: wob(np.stack([U, V, 0 * U + k * 3.7], -1), s, k)
foot = lambda k=.7, h=.5, seed=0: (lambda S_, T_, U, V: k * np.clip(1 - T_ - .30 * np.abs(ns(U, V, .35, seed)) + .25 * ns(U, V, .8, seed + 1), 0, 1) ** 1.6)
runs = lambda k=.6, seed=0, n=.12: (lambda S_, T_, U, V: k * np.clip(ns(U, 0 * V + seed, n, seed) - .25, 0, 1.2) * T_ ** .8 + .10 * k * T_ ** 2)


def front_wear(b):
    f = F['bath']; Z0 = .1                                                                 # wall face starts at z = -0.1, x = 2.48
    u = lambda x: x - 2.48; v = lambda z: z + Z0
    deepcrack(b, f, [(u(x), v(z)) for x, z in ((2.90, 1.712), (2.882, 1.64), (2.884, 1.57), (2.915, 1.48), (2.945, 1.40), (2.985, 1.325), (3.060, 1.235), (3.135, 1.150), (3.205, 1.105), (3.240, 1.03), (3.300, .965), (3.400, .905), (3.515, .855))], (.030, .036, .034, .030, .032, .026, .024, .020, .018, .014, .010), 1, chips=((.13, 1, .030, 1.5), (.30, -1, .034, .9), (.74, 1, .022, .8)))
    P_ = [(u(x), v(z)) for x, z in ((2.755, 1.955), (2.80, 1.985), (3.02, 1.990), (3.24, 1.985), (3.38, 1.950), (3.515, 1.905), (3.515, 1.885), (3.38, 1.915), (3.232, 1.945), (2.80, 1.945))]; gap(b, f, P_)
    deepcrack(b, f, [(u(3.20), v(1.968)), (u(3.36), v(1.935)), (u(3.515), v(1.895))], (.040, .034, .026), 3); deepcrack(b, f, [(.0, v(1.965)), (.10, v(1.972)), (.20, v(1.955)), (.30, v(1.965))], (.005, .007, .010, .016), 5)
    flake(b, f, u(2.93), v(.99), .072, 'plaster', 'a8843f', 5, 1.35, rim='cfd6cf', rough=.3); crack(b, f, [(u(2.90), v(1.05)), (u(2.94), v(1.0)), (u(2.93), v(.92))], .005, 6, None, dark='3a2c18'); crack(b, f, [(u(2.96), v(1.06)), (u(2.94), v(1.0))], .004, 7, None, dark='3a2c18')
    flakes(b, f, 46, (.80, 1.03, .2, 2.05), (.005, .034), 11, c='a99a86'); flakes(b, f, 60, (.02, 1.0, .15, 2.4), (.003, .016), 12, avoid=[(.3, .78, 1.75, 2.1)]); flakes(b, f, 14, (.0, .16, 1.2, 2.3), (.006, .04), 13, c='9c8f7e'); flakes(b, f, 18, (.02, 1.0, .1, .5), (.006, .035), 14, c='8f8372')
    stain(b, f, 0, 0, 1.04, .62, foot(1.0, seed=3), 'litter2', (.30, .30, .22), us=2.2); stain(b, f, 0, 1.9, 1.04, .7, runs(.9, 4, .10), 'plain', '55564a', hard=False)
    f = F['bathR']; flakes(b, f, 50, (.0, .13, .1, 2.3), (.006, .045), 21, c='a39276'); flakes(b, f, 20, (.75, .91, .1, 2.3), (.004, .03), 22); stain(b, f, 0, 0, .92, .6, foot(1.1, seed=5), 'litter2', (.3, .3, .22), us=2.2); crack(b, f, [(0, 1.99), (.12, 2.06), (.3, 2.10), (.6, 2.07), (.91, 2.11)], .008, 23, .022)
    f = F['bathL']; crack(b, f, [(0, 2.10), (.25, 2.08), (.42, 2.10), (.7, 2.06), (.92, 2.065)], .011, 24, .03, '9a8b76'); flakes(b, f, 26, (.0, .9, .3, 2.4), (.004, .022), 25); stain(b, f, 0, 0, .92, .5, foot(.9, seed=6), 'litter2', (.32, .32, .24), us=2.2)
    f = F['fac']; u = lambda x: x + 3.9; v = lambda z: z + .4                                          # the long front
    for i, p in enumerate(([(1.60, 1.27), (1.45, 1.20), (1.36, 1.06), (1.18, .98), (1.02, .86), (.80, .78), (.66, .74)], [(2.30, 1.25), (2.36, 1.02), (2.33, .8), (2.40, .55)], [(-.86, 1.54), (-.75, 1.42), (-.70, 1.22), (-.60, 1.1)], [(-2.02, 1.5), (-2.2, 1.1), (-2.24, .8), (-2.35, .5)], [(.36, 2.35), (.5, 2.2), (.55, 1.9)], [(-3.5, 1.9), (-3.42, 1.4), (-3.5, .9)])): crack(b, f, [(u(x), v(z)) for x, z in p], .0045 if i else .006, 31 + i, .012, 'b7b3a6', .014, branch=2 if i < 3 else 1)
    crack(b, f, [(u(2.478), v(.5)), (u(2.474), v(1.3)), (u(2.472), v(2.4))], .020, 38, .05, '7f7466', .006, taper=False)
    flakes(b, f, 46, (.1, 6.35, .92, 2.3), (.003, .020), 40, avoid=[(u(-1.95), u(-.82), v(1.5), v(2.4)), (u(-.42), u(.40), 0, v(2.4)), (u(1.55), u(2.35), v(1.22), v(2.4)), (u(-2.95), u(-2.40), 0, 3)]); flakes(b, f, 12, (u(2.1), u(2.47), v(.5), v(1.2)), (.006, .04), 41, c='9b8d79')
    stain(b, f, .0, .9, 6.38, .34, foot(.55, seed=8), 'litter2', (.55, .50, .40), us=2.0)
    for k, (x0, w) in enumerate(((-3.9, 3.46), (.44, 2.06))):
        g = F['pl%d' % k]; r = np.random.default_rng(60 + k)
        for i in range(5 if k == 0 else 4): x = r.uniform(.1, w - .15); crack(b, g, [(x, .86), (x + r.uniform(-.12, .12), .72), (x + r.uniform(-.2, .2), .55), (x + r.uniform(-.25, .25), .42)], .005, 70 + i + k * 9, .02, '9b8f7d', .016, branch=2)
        flakes(b, g, 34, (.02, w - .02, .42, .85), (.006, .055), 80 + k, c='9d8f7a'); stain(b, g, 0, .36, w, .32, foot(.95, seed=k), 'litter2', (.42, .38, .29), us=2.2)
    for nm, n in (('gplinth', 3),):
        g = F[nm]; r = np.random.default_rng(5)
        for i in range(n): x = r.uniform(.2, g.W - .2); crack(b, g, [(x, .0), (x + r.uniform(-.2, .2), g.H * .5), (x + r.uniform(-.3, .3), g.H)], .006, 90 + i, .016, '6f665a', .02, branch=2)
        stain(b, g, 0, 0, g.W, g.H, lambda S_, T_, U, V: .45 + .5 * ns(U, V, .4, 2) + .5 * np.clip(1 - S_ * 3, 0, 1), 'litter2', (.62, .54, .42), us=2)


def shed_wear(b):
    for nm, n, sd in (('s_wall', 70, 1), ('s_cream', 45, 2), ('s_back', 70, 3)):
        f = F[nm]; ops = {'s_wall': [(2.2, 2.9, 0, 1.95), (.75, 1.3, 1.45, 2.1)], 's_cream': [(.45, 1.32, 1.2, 2.7)], 's_back': [(2.9, 3.8, .2, 2.4), (1.65, 2.56, 1.1, 2.4)]}[nm]; flakes(b, f, n * 2, (.02, f.W - .02, .05, f.H - .05), (.003, .055 if nm != 's_back' else .022), 100 + sd, avoid=ops, c='8f7c6a' if nm != 's_back' else '7f7463', mat='crackcon' if nm != 's_back' else 'plaster', pw=3.6, rim=None); (flakes(b, f, 16, (3.1, f.W - .1, .06, .42), (.02, .10), 140, c='8f8f86', mat='crackcon', pw=1.6, rim='d8d5cb', avoid=ops) if nm == 's_back' else None); stain(b, f, 0, 0, f.W, .55, foot(1.0, seed=sd), 'litter2', (.42, .36, .28), us=2.2)
        stain(b, f, 0, f.H - .7, f.W, .7, runs(.75, sd, .16), 'plain', '6a5a46', hard=False)
        r = np.random.default_rng(sd)
        for i in range(4):
            x = r.uniform(.3, f.W - .3); z = r.uniform(.5, f.H - .5)
            if any(o[0] - .1 < x < o[1] + .1 for o in ops): continue
            crack(b, f, [(x, z), (x + r.uniform(-.2, .2), z - .25), (x + r.uniform(-.35, .35), z - .5)], .005, 120 + i + sd * 10, .014, '8f7f6a', .02, branch=2)
    f = F['s_floor']; u = lambda x: x + 8.75; v = lambda y: y + .55
    for i, (p, w) in enumerate((([(-5.70, -.5), (-5.72, .6), (-5.78, 1.45), (-5.95, 2.9), (-6.10, 3.6), (-6.2, 4.3)], .012), ([(-5.95, 2.9), (-5.2, 2.98), (-4.45, 3.02)], .009), ([(-5.78, 1.6), (-5.2, 1.68), (-4.75, 1.72)], .008), ([(-8.1, 2.4), (-7.6, 2.5), (-6.9, 2.7), (-6.1, 2.75)], .010), ([(-8.7, 3.7), (-7.9, 3.9), (-7.4, 4.3), (-7.2, 4.9)], .012), ([(-7.9, 3.9), (-7.7, 4.5), (-7.75, 5.0)], .010), ([(-6.1, 2.6), (-5.3, 3.2), (-4.9, 4.4)], .006), ([(-7.6, -.5), (-7.4, .6), (-7.6, 1.5)], .008), ([(-4.4, -.5), (-4.6, .4), (-5.3, .7)], .006))): crack(b, f, [(u(x), v(y)) for x, y in p], w, 150 + i, w * 2.6, '6e6457', .035, branch=4, step=.05)
    wet = lambda cx, cy, rx_, ry_, k: (lambda S_, T_, U, V: k * np.clip(1.35 - np.hypot((U - cx) / rx_, (V - cy) / ry_) + .35 * ns(U, V, .3, 4), 0, 1) ** .7)
    stain(b, f, u(-5.45), v(.35), .85, 1.9, wet(u(-4.98), v(1.32), .26, .72, .60), 'plain', '3b3126', hard=False, rough=.35, g=.08); stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: .04 + .26 * ns(U, V, .9, 6) + .45 * np.clip(1 - V / .6, 0, 1) + .45 * np.clip(1 - np.abs(U - 1.6) / .9, 0, 1) * (V > 2.2), 'litter2', (.62, .55, .46), us=1.6, g=.16); stain(b, f, u(-8.4), v(3.3), 3.8, 2.6, wet(u(-6.5), v(4.85), 1.5, .95, .55), 'dirt', '3a3028', hard=False, g=.12); stain(b, f, u(-5.2), v(-.5), 1.2, 1.3, wet(u(-4.55), v(.05), .5, .42, .6), 'plain', '3b3126', hard=False, rough=.3, g=.08)


def kitchen_wear(b):
    """where a switch board used to hang, torn soffit over the shelves, hairline cracks, rust marks beside the shelf pier"""
    f, u, v = fpt('k_xm', -2.59, .50, 2.07); sd = lambda S_, T_: np.maximum(np.abs(S_ - .5) * .6 / .165, np.abs(T_ * .56 - .28 - .020 * np.cos((S_ - .5) * 5.4)) / .215) + .05 * ns(S_ * .6, T_ * .56, .10, 3)
    s = -1 if fpt('k_xm', -2.59, .60, 2.07)[1] < u else 1; stain(b, f, u - .30, v - .28, .60, .56, lambda S_, T_, U, V: .92 * np.clip((1.02 - sd(S_, T_)) * 9, 0, 1), 'paint', '9cb89c', us=1.2, g=.03, hard=False); stain(b, f, u - .20, v - .24, .40, .48, lambda S_, T_, U, V: .55 * np.clip(ns(U, V, .16, 5) - .1, 0, 1) * np.clip((1.0 - np.maximum(np.abs(S_ - .5) / .40, np.abs(T_ - .5) / .43)) * 6, 0, 1), 'plaster', '8a9c80', us=1.2, g=.03, hard=False, off=.0036); stain(b, f, u - .30, v - .28, .60, .56, lambda S_, T_, U, V: .80 * np.exp(-((sd(S_, T_) - 1.0) / .05) ** 2) * np.clip(.7 + ns(U, V, .1, 7), 0, 1), 'plain', '5f7a60', g=.02, hard=False, off=.0040)
    for dy, dz in ((-.10, .13), (.10, .15)): q, uu, vv = fpt('k_xm', -2.59, .50 + dy, 2.07 + dz); stain(b, f, uu - .03, vv - .03, .06, .06, lambda S_, T_, U, V: np.clip(1.5 - np.hypot(S_ - .5, T_ - .5) * 6, 0, 1), 'plain', '1c1a16', g=.012, hard=False, off=.0040)
    q, uu, vv = fpt('k_xm', -2.59, .43, 1.93); stain(b, f, uu - .03, vv - .035, .06, .07, lambda S_, T_, U, V: np.clip(2 - np.hypot(S_ - .5, T_ - .5) * 5, 0, 1), 'plaster', 'd9b48a', g=.012, hard=False, off=.0042)
    for i, p in enumerate(([(.95, 2.05), (1.02, 2.22), (1.00, 2.38), (1.08, 2.54)], [(.62, 2.42), (.95, 2.46), (1.35, 2.43), (1.85, 2.50), (2.3, 2.47)], [(2.05, 1.92), (2.32, 1.90), (2.55, 1.93)])): crack(b, f, [fpt('k_xm', -2.59, *q)[1:] for q in p], .0014, 860 + i, .005, '9accb8', .012, branch=2, dark='6f9c8a')
    r = np.random.default_rng(4)
    for i in range(16): z = r.uniform(1.6, 2.5); q, uu, vv = fpt('k_xm', -2.59, 2.545 + r.normal(0, .010), z); stain(b, f, uu - .012, vv - .03, .024, .06 + .04 * r.random(), lambda S_, T_, U, V: .75 * np.clip(1.3 - np.hypot((S_ - .5) * 2, (T_ - .5) * 1.6) * 1.3, 0, 1), 'plain', '9a6a42', g=.012, hard=False)


def inside_wear(b):
    for nm in ('k_back', 'k_fac', 'b_fac', 'b_back', 'b_xp', 'cr_xm', 'cr_xp', 'tq_xm', 'tq_xp', 'c_front', 'c_bath', 'h_front', 'h_front2', 'h_xm', 'h_xp', 'h_backw', 'st_front', 'st_xm', 'st_xp', 'st_xp2', 'st_back', 'st_back2', 'st_pink', 'st_or', 'st_y0', 'pu_front', 'pu_xp', 'g_xm', 'g_back', 'p_bed', 'p_gar', 'ln_store', 'ln_store2', 'aA_back', 'aA_front', 'aA_red', 'aA_xm', 'aB_front', 'aB_back', 'aB_xp', 'aC_front', 'aC_back', 'aC_xm', 'aC_xp', 'aB_xm'):
        if nm not in F: print('no face', nm); continue
        WEAR.append(nm)
    old = dict(h_xm=.22, h_xp=.24, st_front=.6, st_xm=.2, st_xp=.35, st_xp2=.25, st_back=.2, st_back2=.35, st_pink=.5, st_or=.6, st_y0=.35, aA_back=.02, aA_front=.06, aA_red=.03, aA_xm=.10, aB_front=.05, aB_back=.05, aB_xp=.05, aC_front=.05, aC_back=.06, aC_xm=.05, aC_xp=.08, aB_xm=.06, pu_front=.24, pu_xp=.45, g_xm=.6, g_back=.6, c_front=.3, c_bath=.3, ln_store=.7, ln_store2=.7, h_front=.08, h_front2=.08, h_backw=.24)
    for i, nm in enumerate(WEAR):
        f = F[nm]; k = old.get(nm, .16); n = int(f.W * f.H * 9 * k); flakes(b, f, n, (.03, f.W - .03, .05, f.H - .05), (.003, .012 + .06 * k), 200 + i, avoid=f.holes, c='b3a58e' if k > .5 else 'c6c0b0', rim='f3f1ea' if k < .5 else None, mat='plaster', pw=3)
        if k > .2: stain(b, f, 0, 0, f.W, min(.7, f.H * .4), foot(.75 * min(k * 1.6, 1), seed=i), 'dirt', '6d6252' if nm[:2] != 'h_' else '8b8579', us=1.4, g=.09, hard=False); stain(b, f, 0, f.H - .8, f.W, .8, runs(.55 * k, i, .15), 'plain', '4b4336', hard=False, g=.09)
        for j in range(int(1 + 2.5 * k * f.W / 2) * (k > .1 or nm[0] != 'a')):
            q = np.random.default_rng(300 + i * 7 + j); x, y = q.uniform(.15, f.W - .15), q.uniform(.6, f.H - .1); a = q.uniform(-2.6, -.6); L = q.uniform(.35, 1.0) * (.6 + .6 * k); p = [(x, y), (x + L * .5 * math.cos(a), y + L * .5 * math.sin(a)), (x + L * math.cos(a + .3), y + L * math.sin(a + .3))]
            if any(h[0] - .05 < p_[0] < h[1] + .05 and h[2] - .05 < p_[1] < h[3] + .05 for h in f.holes for p_ in p) or not all(.02 < p_[0] < f.W - .02 and .02 < p_[1] < f.H - .02 for p_ in p): continue
            crack(b, f, p, .002 + .003 * k, 400 + i * 9 + j, .007 + .012 * k, 'b9b09d', .014, branch=1, dark='2e2822')
    # porch: the limewash beside and under the electricity board is tearing open
    for i, (P_, w_, rm) in enumerate((([(4.86, 2.06), (4.852, 1.99), (4.868, 1.92)], .005, .012), ([(4.74, 2.05), (4.724, 1.98), (4.732, 1.91), (4.712, 1.84)], .007, .018), ([(4.60, 1.97), (4.606, 1.90), (4.588, 1.82)], .006, .016), ([(4.50, 1.81), (4.506, 1.72)], .005, .010), ([(5.32, 1.92), (5.26, 1.80), (5.28, 1.70), (5.22, 1.60)], .003, .008), ([(5.08, 1.94), (4.96, 1.80), (4.80, 1.73), (4.64, 1.71)], .003, .006), ([(4.90, 1.64), (4.86, 1.52), (4.885, 1.42)], .004, .010), ([(5.42, 2.12), (5.46, 1.98), (5.43, 1.86)], .003, .008))): q = [fpt('p_gar', x_, 2.62, z_) for x_, z_ in P_]; crack(b, q[0][0], [(u_, v_) for _, u_, v_ in q], w_, 520 + i, rm, 'd8cdbb', .009, branch=1 + (i > 3), dark='4b4640')
    for i, (x_, z_, s_, as_) in enumerate(((4.73, 2.02, .030, .55), (4.60, 1.91, .024, .5), (5.44, 1.90, .055, .8), (5.40, 1.82, .030, 1.1), (4.98, 1.72, .012, 1.4))): q, u_, v_ = fpt('p_gar', x_, 2.62, z_); flake(b, q, u_, v_, s_, 'plaster', 'd6c9b4', 530 + i, as_, rim='f1f1ee')
    # end wall of the stairwell: mould and lost limewash above the top step, a wet streak below it, putlog holes; black mould on the blue wall beside the steps
    f = F['p_side']; zz = lambda z: z + .1
    stain(b, f, 0, zz(2.62), f.W, .60, lambda S_, T_, U, V: np.clip(1.9 * (.86 - T_ * 2.5 + 1.0 * np.clip(.42 - S_, 0, 1) * np.clip(1.6 - T_ * 1.6, 0, 1) + .42 * ns(U, V, .060, 3) + .34 * ns(U, V, .022, 8)), 0, 1), 'mud', '8c7b66', us=2.2, g=.017, off=.0034)
    stain(b, f, 0, zz(2.64), f.W, .34, lambda S_, T_, U, V: np.clip(1.8 * (.62 - T_ * 1.9 + .40 * ns(U, V, .055, 13) + .34 * ns(U, V, .020, 18)), 0, 1), 'mossy', (.36, .29, .23), us=2.4, g=.017, off=.0040)
    stain(b, f, .10, zz(1.98), .44, .64, lambda S_, T_, U, V: .66 * np.clip(1.5 * np.exp(-((S_ - .48) / .30) ** 2) * (.42 + .75 * ns(U, V * .22, .055, 5) + .3 * ns(U, V, .02, 7)) * np.clip(1.6 * T_, .15, 1), 0, 1), 'plain', '4d3d28', g=.022, hard=False, off=.0030)
    flakes(b, f, 16, (.02, .59, zz(2.72), zz(3.24)), (.002, .010), 741, c='a4977f', mat='plaster', rim='f4f6f0', pw=2.4); [flake(b, f, y_ - 3.4, zz(z_), r_, 'plain', '2f2b24', 742 + i, 1.4, rim='c9cdbf') for i, (y_, z_, r_) in enumerate(((3.62, 3.06, .009), (3.77, 3.13, .010), (3.86, 2.98, .008), (3.70, 2.90, .007), (3.93, 3.17, .012), (3.52, 3.15, .006)))]
    crack(b, f, [(.03, zz(2.86)), (.20, zz(2.84)), (.36, zz(2.79)), (.59, zz(2.80))], .0022, 743, .006, 'b9b7a6', .010)
    for nm, zb in (('st_front', -.1), ('st_top', 2.12)):
        f = F[nm]; hi = f.__dict__.get('top') or (lambda u: 0 * u + 9.); m_ = lambda U, V: np.exp(-((U - .74) / .46) ** 2) * np.exp(-((V + zb - (2.70 - (U - .07) * 1.2647) - .27) / .27) ** 2) * np.clip((hi(U) - V - .03) / .05, 0, 1)
        v0, h_ = (0, .95) if zb > 0 else (1.45, .765)
        stain(b, f, .02, v0, 1.62, h_, lambda S_, T_, U, V: .80 * np.clip(1.5 * m_(U, V) * (.50 + .75 * ns(U, V * .7, .10, 3) + .45 * ns(U, V, .035, 8)), 0, 1), 'plain', '33383a', g=.030, hard=False, off=.0040)
    # the two cracks above the inner door of the annex, damp foot of its walls
    f, u, v = fpt('aA_back', 9.72, 9.75, 2.36 + LIFT); crack(b, f, [(u + .02, v), (u + .05, v + .17), (u + .16, v + .34), (u + .19, v + .52), (u + .30, v + .67)], .0028, 501, .006, 'cfccc2', .014); crack(b, f, [(u + .02, v + .02), (u - .06, v + .22), (u - .04, v + .45)], .002, 502, .005, 'cfccc2', .012); [flake(b, f, u + x, v + z, r_, 'plain', '4a443d', 505 + i, 2.2, rim='d9d5cb', a=-12) for i, (x, z, r_) in enumerate(((.33, .60, .020), (.36, .44, .015), (.30, .30, .010)))]
    crack(b, f, [(f.W - (11.75 - 8.85), .02), (f.W - (11.73 - 8.85), .13), (f.W - (11.77 - 8.85), .27)], .0026, 503, None, 'cfccc2', .010)
    for nm in ('aA_back', 'aB_front', 'aB_back', 'aC_back', 'aC_front', 'aB_xp', 'aC_xm', 'aB_xm'): stain(b, F[nm], 0, 0, F[nm].W, .5, foot(.55, seed=len(nm)), 'plaster', '8e8a80', us=1.6, g=.09, hard=False)
    for nm in ('fl_annexA', 'fl_annexB', 'fl_annexC'):                                         # tide marks on the cement floors
        f = F[nm]; stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: (.34 if nm[-1] == 'A' else .16) * np.exp(-(ns(U, V, .9, 3) / .16) ** 2) * np.clip(.5 + ns(U, V, 1.4, 9), 0, 1), 'plaster', 'b9b2a6', g=.07, hard=False); stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: .42 * np.clip(ns(U, V, 1.1, 5), 0, 1), 'plain', '4d4c48', g=.12, hard=False)
        waterlines(b, f, dict(A=6, B=11, C=9)[nm[-1]], ord(nm[-1]), dict(A=.30, B=.52, C=.36)[nm[-1]], dict(A='a39b92', B='b7b4ae', C='b3aaa2')[nm[-1]])
    f, u, v = fpt('st_back', 4.70, 8.5, 2.10); X_ = lambda U: 3.3 + U                         # black mould in a band under the ragged top of the white wall, a rat hole, plaster gone at its foot
    band = lambda U, V: np.exp(-((3.0 - .27 * U - (V + .34) - .58 + .15 * np.clip((U - 1.0) / 1.0, 0, 1)) / .17) ** 2 / 2) * np.clip((U - .45) / .4, 0, 1) * np.clip((2.12 - U) / .22, 0, 1)
    stain(b, f, .4, f.H - 1.0, 1.75, 1.0, lambda S_, T_, U, V: np.clip(1.5 * band(U, V) * (.72 + .55 * ns(U, V, .16, 3) + .34 * ns(U, V, .06, 8)), 0, 1) * .85, 'mud', '4a4334', us=2.2, g=.05, off=.0034, hard=False); stain(b, f, .4, f.H - 1.0, 1.75, 1.0, lambda S_, T_, U, V: np.clip(1.15 * band(U, V) * (.30 + .75 * ns(U, V, .11, 13) + .55 * ns(U, V, .045, 18)), 0, 1), 'mossy', (.30, .22, .15), us=2.4, g=.04, off=.0040); stain(b, f, .1, f.H - 1.3, f.W - .3, 1.3, lambda S_, T_, U, V: .30 * np.clip(ns(U, V * .6, .13, 11) - .75, 0, 1) * np.clip(1.4 * T_, 0, 1), 'plain', '3a352c', g=.05, hard=False, off=.0030)
    stain(b, f, 0, .35, f.W, f.H - .5, lambda S_, T_, U, V: .26 * np.clip(ns(U, V, .45, 5) + .3 * ns(U, V, .15, 9) - .15, 0, 1), 'mud', '9b9a90', g=.09, hard=False, off=.0026)
    q, uu, vv = fpt('st_back', 5.04, 8.5, .50); K = np.array([(-.022, -.028), (.020, -.030), (.026, -.006), (.010, .012), (.012, .036), (-.004, .040), (-.012, .010), (-.026, .000)]) + [uu, vv]
    with b.ctx(room='store', grp='vl'): blob(b, q.o + K[:, :1] * q.u + K[:, 1:] * q.v + (q.disp(K[:, 0], K[:, 1]) + .006)[:, None] * q.n, q.n, 'plain', '060504')
    for k, (x, w, h) in enumerate(((4.75, .20, .085), (4.55, .16, .060), (4.44, .11, .045), (3.95, .22, .05), (5.55, .16, .04))): q, uu, vv = fpt('st_back', x, 8.5, .34); stain(b, q, uu - w / 2, 0, w, h * 1.6, lambda S_, T_, U, V, k=k: np.clip(6 * (.62 - np.abs(S_ - .5) * 1.0 - T_ * .62 + .16 * ns(U, V, .035, k)), 0, 1), 'dirt', '231c16', us=2, g=.014, hard=False, off=.0042); stain(b, q, uu - w * .65, 0, w * 1.3, h * 2.3, lambda S_, T_, U, V, k=k: .7 * np.clip(4 * (.66 - np.abs(S_ - .5) - T_ * .62 + .18 * ns(U, V, .045, k + 4)), 0, 1), 'brickr', (.70, .55, .44), us=1.6, g=.02, hard=False, off=.0036)
    q, uu, vv = fpt('st_back', 5.29, 8.5, .36); crack(b, q, [(uu, .02), (uu + .008, .5), (uu - .004, 1.0), (uu + .010, 1.5), (uu, 1.92)], .0035, 733, .012, 'c9bca6', .008, branch=1, dark='6f6455')
    # dirt on the floors
    for nm, c, k in (('h_floor', '666c64', .80), ('st_floor', '332c27', .9), ('st_floor2', '332c27', .9), ('tq_floor', '8f887c', .5), ('cr_floor', '6f665a', .30), ('g_floor', '6f665a', .8), ('pu_floor', '2e2a24', 1.0), ('p_floor', '776c5e', .7)):
        if nm not in F: print('no floor', nm); continue
        f = F[nm]; stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V, k=k: k * np.clip(.42 + .5 * ns(U, V, .8, 6) + .8 * np.exp(-np.minimum.reduce([U, f.W - U, V, f.H - V]) / .16) - .3, 0, 1), 'dirt', c, us=1.8, g=.11, hard=False)
    f = F['pu_floor']; [stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V, k=k: np.clip(.55 * ns(U, V, .55, 21 + k) + .35 * ns(U, V, .2, 5 + k) - .05 + .5 * np.exp(-np.minimum.reduce([U, f.W - U, V, f.H - V]) / .22), 0, .9), m_, c_, us=1.5, g=.10, off=.004 + .001 * k) for k, (m_, c_) in enumerate((('litter2', (.27, .27, .23)), ('litter', (.30, .28, .24))))]
    for i, (u, v, s, asp) in enumerate(((.78, .34, .046, 1.2), (.81, .27, .020, .8), (1.36, .07, .050, .7), (1.44, .12, .022, 1.1), (.89, .68, .011, 1.0), (.30, .12, .030, .6), (1.10, .05, .034, .5), (.52, 1.10, .008, 1.0), (1.18, 1.42, .007, 1.3))): flake(b, 'lime', u, v, s, 'crackcon', '8d8468', seed=40 + i, asp=asp, rim='a5ab6c')          # lime-green wall: bare spots low down, dirt splashed up from the floor
    f = F['lime']; stain(b, f, 0, 0, f.W, .55, lambda S_, T_, U, V: np.clip((.62 - V / .34) + .45 * ns(U, V, .16, 3) + .25 * ns(U, V, .05, 4), 0, .75), 'dirt', '6a6242', g=.05, hard=False)
    # turquoise room: a crust of pale dust over the mosaic, thickest towards the broken doorway;  hall: joints between the stone slabs
    for nm, z0 in (('h_xp', .4), ('h_backw', .4), ('h_xm', .4)):                                # hall walls: ochre water marks, flaking under the eaves, a grey bloom near the lamp side
        f = F[nm]; stain(b, f, 0, f.H - .75, f.W, .75, lambda S_, T_, U, V, nm=nm: .62 * np.clip(.9 * ns(U * .5, V * 2.6, .30, len(nm)) + .35 * T_ - .30, 0, 1), 'mud', '9c9384', g=.05, hard=False); stain(b, f, 0, .2, f.W, f.H - .4, lambda S_, T_, U, V, nm=nm: .22 * np.clip(ns(U, V, .42, 3 + len(nm)) - .35, 0, 1), 'mud', 'b3a68a', g=.08, hard=False)
    f, u, v = fpt('h_backw', 1.12, 8.65, 1.62); crack(b, f, [(u, v), (u + .02, v - .16), (u - .03, v - .34), (u - .01, v - .52)], .006, 771, .014, 'cfccc4', .02, branch=2, dark='3a3630')
    flakes(b, F['tq_floor'], 70, (.05, 1.15, .35, 1.45), (.004, .020), 320, mat='dirt', c='3b352c', rim=None, rough=.6); flakes(b, F['tq_floor'], 60, (.6, 3.4, .2, 1.8), (.003, .010), 321, mat='dirt', c='4a443a', rim=None, rough=.6)
    if 'b_xm' in F:          # somebody tried a purple over the bedroom's turquoise and stopped
        Q = [(.72, 1.86), (.745, 1.832), (.775, 1.842), (.86, 1.812), (.95, 1.818), (1.03, 1.845), (1.088, 1.892), (1.092, 1.83), (1.108, 1.76), (1.118, 1.70), (1.150, 1.655), (1.118, 1.612), (1.122, 1.555), (1.146, 1.520), (1.118, 1.478), (1.105, 1.435), (1.122, 1.395), (1.128, 1.318), (1.07, 1.345), (.99, 1.378), (.905, 1.402), (.885, 1.352), (.852, 1.372), (.80, 1.385), (.735, 1.412), (.662, 1.432), (.676, 1.53), (.694, 1.64), (.706, 1.76)]; q_ = np.array([fpt('b_xm', .55, y_, z_)[1:] for y_, z_ in Q]); q_ = q_[::-1] if np.sum(q_[:, 0] * np.roll(q_[:, 1], -1) - np.roll(q_[:, 0], -1) * q_[:, 1]) < 0 else q_; c_ = q_.mean(0); r = np.random.default_rng(331); n = len(q_); w = np.concatenate([q_, c_ + (q_ - c_) * .72, [c_]]); k = np.arange(n); k1 = (k + 1) % n
        onface(b, 'b_xm', w[:, 0], w[:, 1], np.concatenate([np.stack([k, k1, n + k1], 1), np.stack([k, n + k1, n + k], 1), np.stack([n + k, n + k1, np.full(n, 2 * n)], 1)]), 'paint', '6f3f68', .0030, mul=np.concatenate([r.uniform(.86, .98, n), r.uniform(.92, 1.05, n), [1.0]])[:, None] * np.ones(3), us=1.4)
        for i, (y_, z_, h_) in enumerate(((.70, 1.30, .10), (.80, 1.33, .07), (1.17, 1.46, .06))): u_, v_ = fpt('b_xm', .55, y_, z_)[1:]; stain(b, F['b_xm'], u_ - .05, v_ - h_, .10, h_ * 1.6, lambda S_, T_, U, V, i=i: .5 * np.clip(ns(U, V, .05, 70 + i) + .3 - 2.2 * np.hypot(S_ - .5, T_ - .5), 0, 1), 'paint', '7d8d8c', g=.02, hard=False)
    # turquoise room: the wall has parted from the corner beside the broken doorway, hairlines on the pier and round the corner behind the desk
    for i, (P_, w_, rm, br) in enumerate((([(6.90, 1.22), (6.76, 1.12), (6.63, 1.01), (6.53, .95), (6.49, .80), (6.41, .66)], .007, .020, 2), ([(7.80, 1.68), (7.98, 1.735), (8.17, 1.76), (8.46, 1.75)], .004, .010, 1), ([(7.84, 1.36), (7.98, 1.41), (8.12, 1.42)], .003, None, 0), ([(7.38, 3.19), (7.355, 3.10), (7.26, 2.97), (7.20, 2.82)], .004, None, 1), ([(7.76, 2.02), (7.79, 1.70), (7.77, 1.30), (7.80, .90)], .003, None, 0))): q = [fpt('tq_xm', -4.28, y_, z_) for y_, z_ in P_]; crack(b, q[0][0], [(u_, v_) for _, u_, v_ in q], w_, 300 + i, rm, 'b9c9c2', .010, dark='2b3a3a', branch=br)
    q = [fpt('tq_back', x_, 8.48, z_) for x_, z_ in ((-4.20, 1.67), (-4.05, 1.685), (-3.82, 1.685), (-3.62, 1.59), (-3.50, 1.44), (-3.40, 1.35), (-3.33, 1.22))]; crack(b, q[0][0], [(u_, v_) for _, u_, v_ in q], .005, 310, .012, 'a9c4c0', .010, dark='2b3a3a', branch=2)
    f = F['tq_floor']; stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: np.clip(.26 + .30 * ns(U, V, .7, 11) + .30 * ns(U, V, .09, 12) + .20 * np.clip(1 - U / 2.4, 0, 1) - .30 * np.clip((U - 2.7) / .9, 0, 1), 0, .80), 'dirt', 'a09583', us=1.3, g=.10, hard=False, off=.0022)
    f = F['tq_floor']; stain(b, f, 0, 0, 1.75, f.H, lambda S_, T_, U, V: np.clip(1.00 - U / .44 + .30 * ns(U, V, .35, 4) + .34 * ns(U, V, .10, 6) + .34 * ns(U, V, .035, 8) - .45 * np.abs(V - .85), 0, .82), 'dirt', '37322a', us=1.8, g=.06, hard=False, off=.0034)          # earth trodden in from the purple room
    f = F['pu_back']; zl = lambda U: 1.98 + .10 * np.sin(U * 2.1) + .16 * ns(U, 0 * U, .5, 3)
    stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: np.clip(.86 * np.clip((V - zl(U)) / .34 + .22 * ns(U, V, .16, 4), 0, 1) + .55 * np.clip(1 - np.abs(f.W - U - 2.72) / .16 + .3 * ns(U, V, .2, 6), 0, 1) * (V > .2) + .14 * ns(U, V, .3, 9), 0, .88), 'plaster', '7a7258', us=1.3, g=.08, hard=False, off=.0022)
    flakes(b, f, 60, (.9, 2.6, .6, 2.5), (.0025, .009), 330, mat='plain', c='4b453a', rim=None, rough=.7)
    f = F['h_floor']
    for k, (p, q) in enumerate((((.62, .3), (.60, 5.2)), ((1.52, .1), (1.55, 3.05)), ((1.68, 3.05), (1.66, 5.2)), ((2.46, .2), (2.44, 5.2)), ((.05, 1.02), (3.2, 1.0)), ((.05, 2.02), (3.2, 2.06)), ((.05, 3.04), (3.2, 3.06)), ((.05, 4.10), (3.2, 4.06)))): crack(b, f, [p, ((p[0] * 2 + q[0]) / 3 + .008, (p[1] * 2 + q[1]) / 3 - .006), ((p[0] + 2 * q[0]) / 3 - .006, (p[1] + 2 * q[1]) / 3 + .008), q], .0040, 640 + k, .011, '565751', .004, taper=False, dark='2f302d')


def roof_wear(b):
    """lime wash brushed over the terrace in wide arcs, black algae along the edges, hairline cracks"""
    f = F['roofA']
    for i, (u, v, s, a, k) in enumerate(((1.0, 1.1, 2.6, 20, .75), (2.6, 2.4, 2.8, 200, .9), (4.15, 2.72, 1.9, 95, 1), (5.45, 2.2, 2.6, 40, 1), (6.2, .9, 2.4, 310, 1), (7.0, 2.7, 2.3, 15, 1), (7.3, 1.5, 2.5, 200, 1), (3.5, .8, 2.2, 150, .8))): page(b, f, u, v, s, s, 'scuff', a, g=.12, alpha=k, flip=i % 2 == 1, off=.0030 + .0002 * i)
    stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: np.clip(1.15 * np.clip(1 - np.minimum(V, np.minimum(U, f.W - U)) / .50, 0, 1) + .42 * ns(U, V, .35, 4) - .20, 0, .92), 'litter2', (.66, .56, .46), us=2.2, g=.12, hard=False)
    for i, p in enumerate(([(.4, 2.2), (1.6, 1.9), (2.8, 2.3), (4.1, 2.1), (5.6, 2.4)], [(3.0, .3), (3.3, 1.2), (3.1, 2.2), (3.4, 3.6)])): crack(b, f, p, .0018, 300 + i, .006, '7f7566', .03, branch=3, step=.05)
    f = F['roofB']
    for i, (u, v, s, a, k) in enumerate(((1.1, 1.0, 2.6, 70, .5), (3.3, 1.0, 2.6, 185, .28), (2.0, 2.7, 2.9, 300, .55), (3.6, 3.7, 2.4, 25, .6), (1.2, 4.6, 2.5, 140, .6), (3.0, 5.0, 2.2, 230, .5))): page(b, f, u, v, s, s, 'scuff', a, g=.12, alpha=k, flip=i % 2 == 0, off=.0030 + .0002 * i)
    f = F['roofC']; stain(b, f, .05, .05, f.W - .1, f.H - .1, lambda S_, T_, U, V: .26 * np.clip(ns(U, V, .7, 5) + .4 * ns(U, V, .2, 6), 0, 1), 'concrete', 'b3a896', us=1.1, g=.085, hard=False); stain(b, f, 0, 0, f.W, f.H, lambda S_, T_, U, V: .8 * np.clip(1 - np.minimum(U, f.W - U) / .35 + .5 * ns(U, V, .3, 4), 0, 1), 'litter2', (.34, .32, .27), us=2.2, g=.12)


def waterlines(b, f, n, seed, al, c):
    """puddles that dried on a cement floor: a browner patch inside, a thin pale line of lime around it"""
    import contourpy; r = np.random.default_rng(seed); g = .03; U, V = np.meshgrid(np.arange(.04, f.W - .03, g), np.arange(.04, f.H - .03, g)); D = np.full(U.shape, -9.)
    for i in range(n):
        x, y = r.uniform(.2, f.W - .2), f.H * (1 - r.beta(1.2, 2.0)) if nm_b(f) else r.uniform(.2, f.H - .2); R_ = r.uniform(.16, .62) * (1 if i % 3 else .55)
        for k in range(3): a = r.uniform(0, 6.28); d = R_ * r.uniform(.0, .8); D = np.maximum(D, R_ * r.uniform(.5, .9) - np.hypot((U - x - d * math.cos(a)) * r.uniform(.8, 1.25), V - y - d * math.sin(a)))
    D = D + .055 * ns(U, V, .26, seed) + .022 * ns(U, V, .09, seed + 1); S = lambda q: np.clip(q, 0, 1)
    stain(b, f, .04, .04, f.W - .08, f.H - .08, lambda S_, T_, U_, V_: S((D_at(D, g, U_, V_) + .01) / .07) * al * (.75 + .35 * ns(U_, V_, .5, seed + 2)), 'plain', '4c4038', g=.09, hard=False, off=.0022)
    for lv, w, k in ((0, .017, 1.0), (.055, .009, .55)):
        for Q in contourpy.contour_generator(x=U[0], y=V[:, 0], z=D).lines(lv):
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
            if L[-1] < .35: continue
            m = max(5, int(L[-1] / .035)); s = np.linspace(0, L[-1], m); Q = np.stack([np.interp(s, L, Q[:, j]) for j in (0, 1)], 1); w_ = .55 + .45 * np.sin(s * 3.1 + seed) * np.sin(s * 1.3 + 2 * seed) + .25 * np.sin(s * 9 + 1); a_ = al * k * np.clip(.55 + .6 * np.sin(s * 2.3 + seed * 1.7) + .3 * np.sin(s * 7.1), .05, 1)
            strip(b, f, Q, w * np.clip(w_, .35, 1.3), 'plaster', c, .0030, seed + m, .5, alpha=np.concatenate([a_, a_]))


def nm_b(f): return f.room != 'annexA'                                                   # in the back rooms the water stood along the back wall


def D_at(D, g, U, V):
    i = np.clip((V - .04) / g, 0, D.shape[0] - 1.001); j = np.clip((U - .04) / g, 0, D.shape[1] - 1.001); i0, j0 = i.astype(int), j.astype(int); a, c = i - i0, j - j0
    return (D[i0, j0] * (1 - c) + D[i0, j0 + 1] * c) * (1 - a) + (D[i0 + 1, j0] * (1 - c) + D[i0 + 1, j0 + 1] * c) * a


def lane_wear(b):
    f, u0, v0 = fpt('ln_d', 6.05, YL, -.1); X_ = lambda x: x - 6.05
    stain(b, f, X_(7.45), .85, .85, .60, lambda S_, T_, U, V: np.clip(2.2 - 3.2 * np.hypot(S_ - .4, (T_ - .5) * 1.1) + .6 * ns(U, V, .3, 4), 0, 1) * .8, 'paint', 'a9d2c8', hard=False, g=.06, off=.0024)
    stain(b, f, .02, .75, f.W - .04, 1.35, lambda S_, T_, U, V: np.clip(.55 * ns(U, V, .42, 21) + .40 * ns(U, V, .15, 22) - .10, 0, 1) * np.clip(6 * T_, 0, 1) * np.clip(6 * (1 - T_), 0, 1) * .75, 'paint', '9fcfc6', hard=False, g=.06, off=.0021)
    x0, x1 = (5.92 + (x - 5.92) / .836 - 6.05 for x in (7.50, 8.33)); page(b, f, (x0 + x1) / 2, 1.16, x1 - x0, 2.0, 'mould', g=.05)                    # below the leaking eave: crust, three runs down to the ground, a green foot
    f = F['aA_gab']
    with b.ctx(warpf=None): stain(b, f, 2.2, 0, f.W - 2.2, f.H, lambda S_, T_, U, V: np.clip(2.6 * (.42 + .55 * ns(U, V, .30, 6) + .35 * ns(U, V, .09, 7) - .15 * T_), 0, 1), 'paint', 'cfc6bb', us=1.4, g=.05)                 # the annex stands beside the low part, not in it
    f = F['aA_out']; stain(b, f, 0, 0, f.W, .8, foot(1.1, seed=2), 'litter2', (.40, .38, .28), us=2.2, g=.09)
    for nm, k in (('ln_store', 1.0), ('ln_store2', .7)):
        g_ = F[nm]; stain(b, g_, 0, 0, g_.W, 1.5, lambda S_, T_, U, V: np.clip(.85 - 1.05 * V + .30 * ns(U, V, .5, 3) + .22 * ns(U, V, .12, 4), 0, 1) * .50, 'plaster', 'a9a57c', hard=False, g=.07, off=.0024)
        stain(b, g_, 0, 0, g_.W, .95, lambda S_, T_, U, V, k=k: np.clip(1.5 * k * (.50 - 1.0 * V + .34 * ns(U, V, .34, 6) + .30 * ns(U, V, .08, 7)), 0, .62), 'plaster', '6f7256', hard=False, g=.045, off=.0029); stain(b, g_, 0, 0, g_.W, .85, lambda S_, T_, U, V, k=k: np.clip(1.6 * k * (.30 - .95 * V + .36 * ns(U, V, .30, 9) + .34 * ns(U, V, .06, 3) + .30 * ns(U, V, .030, 5)), 0, 1), 'crackcon', '474a38', us=2.6, g=.026, off=.0034)


WEAR = []


def low_(P, N):
    """stains and cracks follow the low part of the store when it is drawn together"""
    from back import squeeze
    k = (P[:, 0] > 5.92) & (P[:, 0] < 8.82) & (P[:, 1] > 6.2) & (P[:, 1] < 9.2) & (P[:, 2] < 2.7); P, N = P.copy(), N.copy(); P[k], N[k] = squeeze(P[k], N[k]); return P, N


def build(b):
    WEAR.clear()
    with b.ctx(warpf=low_): front_wear(b); shed_wear(b); kitchen_wear(b); inside_wear(b); lane_wear(b); roof_wear(b)
