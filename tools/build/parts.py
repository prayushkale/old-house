"""Building parts on top of the mesh builder: walls with openings, floors, door leaves, windows, grilles, drapery, corrugated sheet, roof tiles."""
import math
import numpy as np
from mb import B, unit, lines, wob, rx, ry, rz

X, Y, Z = np.eye(3)
F = {}                                   # named wall faces, for decals


def grime(H0=.45, k=.30, top=0.0, var=.07, seed=0, col=None):
    """vertex tint multiplier: dirt rising from the floor, soft cloudiness, optional darkening at the ceiling"""
    def f(U, V, P):
        d = np.clip(1 - V / H0, 0, 1) ** 1.6 * k * (1 + .5 * wob(P, .8, seed + 3)); m = 1 - np.clip(d, 0, .8) + var * wob(P, 1.5, seed + 9)
        if top: m = m * (1 - top * np.clip(1 - (V.max() - V) / .5, 0, 1) ** 1.5)
        m = np.clip(m, .2, 1.25)
        return np.repeat(m[..., None], 3, -1) if col is None else 1 - (1 - np.asarray(col)) * (1 - m[..., None])
    return f


OUT = {'front', 'roof', 'lane', 'porch', 'yard', 'shed'}


def wall(b, ax, c0, c1, a0, a1, z0, z1, neg=(), pos=(), holes=(), col=True, r=.014):
    """solid wall c0..c1 thick, a0..a1 long. neg/pos: dicts (room, mat, c, a0, a1, z0, z1, name, shade, ...) for the two faces.
    holes: dicts a0, a1, z0, z1, room, mat, c [, sill=(mat, c), D0, D1]; an opening may be cut into one side only with side='neg'|'pos', depth"""
    def P(a, z, c): return np.array([a, c, z]) if ax == 'y' else np.array([c, a, z])
    A = X if ax == 'y' else Y
    for side, fs in (('neg', neg), ('pos', pos)):
        flip = (side == 'neg') == (ax == 'x'); u = -A if flip else A
        if ax == 'y' and side == 'pos': u = -A
        if ax == 'y' and side == 'neg': u = A
        if ax == 'x' and side == 'pos': u = A
        if ax == 'x' and side == 'neg': u = -A
        for f in ([fs] if isinstance(fs, dict) else fs):
            q0, q1, w0, w1 = f.get('a0', a0), f.get('a1', a1), f.get('z0', z0), f.get('z1', z1); o = P(q0 if u @ A > 0 else q1, w0, c0 if side == 'neg' else c1); H = []
            for h in holes:
                if h.get('side', side) != side or h['a1'] <= q0 or h['a0'] >= q1 or h['z1'] <= w0 or h['z0'] >= w1: continue
                rr = h.get('rad', r); x0, x1 = (h['a0'] - rr - q0, h['a1'] + rr - q0) if u @ A > 0 else (q1 - h['a1'] - rr, q1 - h['a0'] + rr); H.append((max(x0, 0), min(x1, q1 - q0), max(h['z0'] - rr - w0, 0), min(h['z1'] + rr - w0, w1 - w0)))
            with b.ctx(room=f['r'], dens=f.get('dens', b.dens)):
                fc = b.face(o, u, Z, q1 - q0, w1 - w0, f['m'], f.get('c'), holes=H, rel=f.get('rel', .005), shade=f.get('shade', grime(seed=q0 * 3 + c0)), g=f.get('g', .24), rough=f.get('rough', 1.0), us=f.get('us', 1.0), rot=f.get('rot', 0))
            if f.get('n'): F[f['n']] = fc
            if f['r'] in OUT and w0 <= 0:                       # outer walls go on below the ground, which lies lower in places
                with b.ctx(room=f['r']): upright(b, o - Z * .5, u, q1 - q0, .5, f['m'], f.get('c'), .55)
    for h in holes:
        sd = h.get('side'); D = h.get('depth', c1 - c0); rr = h.get('rad', r)
        s = sd or 'neg'; u = {('y', 'neg'): X, ('y', 'pos'): -X, ('x', 'neg'): -Y, ('x', 'pos'): Y}[(ax, s)]; o = P(0, 0, c0 if s == 'neg' else c1); hh = (h['a0'], h['a1'], h['z0'], h['z1']) if u @ A > 0 else (-h['a1'], -h['a0'], h['z0'], h['z1'])
        with b.ctx(room=h['r'], dens=h.get('dens', b.dens)):
            sides = h.get('sides', 'LRT'); b.reveal(o, u, Z, hh, D, h.get('m', 'paint'), h.get('c'), r=rr, sides=sides, rb=0 if sd else None)
            if h.get('sill'): b.reveal(o, u, Z, hh, D, h['sill'][0], h['sill'][1], r=rr, sides='B', rb=0 if sd else None)
            if sd: b.face(o - np.cross(u, Z) * D + u * hh[0] + Z * hh[2], u, Z, hh[1] - hh[0], hh[3] - hh[2], h.get('m', 'paint'), h.get('c'), rel=.003, shade=h.get('shade'))
    def rm(fs, m, z): return next((f['r'] for f in ([fs] if isinstance(fs, dict) else fs) if f.get('a0', a0) <= m <= f.get('a1', a1) and f.get('z0', z0) <= z <= f.get('z1', z1)), 'front')
    for h in holes:                                     # openings to the outside guide the sky sampling of the light bake
        if h.get('side'): continue
        m, z = (h['a0'] + h['a1']) / 2, (h['z0'] + h['z1']) / 2; rn, rp = rm(neg, m, z), rm(pos, m, z)
        if (rn in OUT) != (rp in OUT): c = b.R @ P(m, z, (c0 + c1) / 2) + b.t; c = c if b.warpf is None else b.warpf(c[None], c[None])[0][0]; b.meta.setdefault('portals', []).append(dict(p=c.tolist(), w=h['a1'] - h['a0'], h=h['z1'] - h['z0'], n=[float(x) for x in b.R @ (Y if ax == 'y' else X) * (1 if rn in OUT else -1)]))
    if col:
        E = sorted({round(a, 4) for h in holes if not h.get('side') for a in (h['a0'], h['a1'])} | {a0, a1})
        for p, q in zip(E[:-1], E[1:]):
            m = (p + q) / 2; hs = sorted((h['z0'], h['z1']) for h in holes if not h.get('side') and h['a0'] < m < h['a1'] and not h.get('solid')); z = z0
            for u0, u1 in hs + [(z1, z1)]:
                if u0 - z > .02: b.cbox(P(p, z, c0), P(q, u0, c1))
                z = max(z, u1)


def hole(a0, a1, z0, z1, r, m='paint', c=None, **k): return dict(a0=a0, a1=a1, z0=z0, z1=z1, r=r, m=m, c=c, **k)
def side(r, m, c=None, **k): return dict(r=r, m=m, c=c, **k)


def upright(b, o, u, L, H, mat, c, mul=.8):
    """plain vertical strip of masonry that is hardly ever seen, lit at its corners; faces u x Z"""
    o = np.asarray(o, float); s = np.linspace(0, L, max(2, int(L / .3) + 1)); t = np.linspace(0, H, 3)[:, None]; P = o + s[None, :, None] * u + t[..., None] * Z; b.patch(P, mat, c, grp='vl', mul=np.repeat((mul * (.9 + .16 * wob(P, .3, 3)))[..., None], 3, -1))


def skirt(b, x0, x1, y0, y1, z, h=.30, c='867f74'):
    """the edges of a floor slab: they show as risers wherever a doorway leads to a lower floor; set back a little so that they stay behind the walls"""
    x0, x1, y0, y1 = x0 + .012, x1 - .012, y0 + .012, y1 - .012
    for o, u, L in (((x0, y1, z - h), -Y, y1 - y0), ((x1, y0, z - h), Y, y1 - y0), ((x0, y0, z - h), X, x1 - x0), ((x1, y1, z - h), -X, x1 - x0)): upright(b, o, u, L, h, 'cement', c)


def floor(b, x0, x1, y0, y1, z, mat, c=None, col=True, rel=.004, shade=None, g=.3, name=None, holes=(), us=1.0, dens=None, rough=1.0, thick=.25, uo=(0, 0)):
    f = b.face((x0, y0, z), X, Y, x1 - x0, y1 - y0, mat, c, rel=rel, shade=shade or (lambda U, V, P: np.repeat(np.clip(1 + .07 * wob(P, 1.2, 5) - .16 * np.clip(1 - np.minimum.reduce([U, x1 - x0 - U, V, y1 - y0 - V]) / .3, 0, 1), .3, 1.3)[..., None], 3, -1)), g=g, holes=holes, us=us, dens=dens, rough=rough, uo=uo)
    if name: F[name] = f
    if col: b.cbox((x0, y0, z - thick), (x1, y1, z))
    skirt(b, x0, x1, y0, y1, z); return f


def ceil(b, x0, x1, y0, y1, z, mat, c=None, holes=(), name=None, shade=None, dens=None, rel=.004):
    f = b.face((x0, y1, z), X, -Y, x1 - x0, y1 - y0, mat, c, rel=rel, holes=holes, dens=dens, shade=shade or grime(0.01, 0, var=.06, seed=z)); F[name or ''] = f; return f


def gable(b, o, u, W, top, mat, c=None, base=0.0, n=9, shade=None, flip=False, dens=None, rel=.004, us=1.0, rows=None):
    """wall panel with a straight bottom and a varying top height top(s)"""
    o = np.asarray(o, float); u = unit(u); s = np.linspace(0, W, n); h = np.array([max(top(x), base + 1e-3) for x in s]); m = rows or max(2, int(math.ceil((h.max() - base) / .3)) + 1); t = np.linspace(0, 1, m)[:, None]; P = o + s[None, :, None] * u + (base + t * (h - base))[..., None] * Z
    nn = np.cross(u, Z); w = np.clip(np.minimum(np.minimum(t, 1 - t) * 4, np.minimum(s, W - s)[None] * 4), 0, 1); P = P + (w * rel * wob(P))[..., None] * nn; return b.patch(P, mat, c, flip=flip, mul=None if shade is None else shade(s[None] + 0 * t, P[..., 2] - o[2], P), dens=dens, us=us)


# ------------------------------------------------------------------ joinery
def frame(b, w, h, t=.07, d=.09, mat='doorwood', c=None, sill=False, r=.004, y0=0.0):
    """door/window lining in the local x-z plane, opening w x h measured outside; front face at y = y0 .. y0+d"""
    b.box((0, y0, 0), (t, y0 + d, h), mat, c, r=r, rot=1); b.box((w - t, y0, 0), (w, y0 + d, h), mat, c, r=r, rot=1); b.box((t, y0, h - t), (w - t, y0 + d, h), mat, c, r=r)
    if sill: b.box((t, y0, 0), (w - t, y0 + d, t), mat, c, r=r)


def panel_leaf(b, w, h, mat, c, panels, t=.036, pc=None, pm=None, inset=.012, bead=.018, back=True):
    """stile-and-rail door leaf, local: hinge edge at x=0, leaf 0..w, faces at y=0 and y=t. panels = [(x0,x1,z0,z1)] in leaf units 0..1, optional 5th = (mat, colour)"""
    P = [(q[0] * w, q[1] * w, q[2] * h, q[3] * h) + ((q[4],) if len(q) > 4 else ()) for q in panels]; gx = sorted({0, w} | {a for p in P for a in p[:2]}); gz = sorted({0, h} | {a for p in P for a in p[2:4]})
    for i, (x0, x1) in enumerate(zip(gx[:-1], gx[1:])):
        run = None
        for z0, z1 in list(zip(gz[:-1], gz[1:])) + [(None, None)]:
            solid = z0 is not None and not any(p[0] - 1e-6 <= x0 and x1 <= p[1] + 1e-6 and p[2] - 1e-6 <= z0 and z1 <= p[3] + 1e-6 for p in P)
            if solid: run = (run[0], z1) if run else (z0, z1)
            elif run: b.box((x0, 0, run[0]), (x1, t, run[1]), mat, c, r=.0025, rot=1); run = None
    for p in P:
        m, k = p[4] if len(p) > 4 else (pm or mat, pc or c); x0, x1, z0, z1 = p[:4]
        for sg, y in ((-1, inset), (1, t - inset)):
            if sg > 0 and not back: continue
            q = np.array([[(x0, y, z0), (x1, y, z0)], [(x0, y, z1), (x1, y, z1)]], float); b.patch(q, m, k, flip=sg > 0, rot=1, grp='vl')
            for a, e in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
                d = np.array([e[0] - a[0], e[1] - a[1]]); d = d / np.linalg.norm(d); nn = np.array([-d[1], d[0]]); a = np.array(a); e = np.array(e); yf = 0 if sg < 0 else t
                q = np.array([[(a[0], yf, a[1]), (e[0], yf, e[1])], [(a[0] + (nn + d)[0] * bead, y, a[1] + (nn + d)[1] * bead), (e[0] + (nn - d)[0] * bead, y, e[1] + (nn - d)[1] * bead)]]); b.patch(q, mat, c, flip=sg > 0, grp='vl')


def latch(b, x, z, y=-.004, L=.2, horiz=True, c='8a8478'):
    """tower bolt / aldrop"""
    if horiz: b.box((x - L / 2, y - .006, z - .016), (x + L / 2, y, z + .016), 'steel', c, r=.001); b.rod((x - L * .62, y - .014, z), (x + L * .5, y - .014, z), .007, 'steel', c); b.rod((x, y - .014, z), (x, y - .05, z - .035), .005, 'steel', c)
    else: b.box((x - .014, y - .006, z - L / 2), (x + .014, y, z + L / 2), 'steel', c, r=.001); b.rod((x, y - .012, z - L * .5), (x, y - .012, z + L * .62), .006, 'steel', c)


def grille(b, w, h, nx, nz, rad=.006, mat='metalpaint', c='3a2f2b', y=0.0, flat=False):
    for x in np.linspace(0, w, nx + 2)[1:-1]: b.rod((x, y, 0), (x, y, h), rad, mat, c, seg=5, cap=False)
    for z in np.linspace(0, h, nz + 2)[1:-1]:
        if flat: b.box((0, y - .003, z - .009), (w, y + .003, z + .009), mat, c, r=0)
        else: b.rod((0, y - rad, z), (w, y - rad, z), rad, mat, c, seg=5, cap=False)


def diamond(b, w, h, s=.075, mat='metalpaint', c='1c1c1c', y=0.0, th=.0028, wd=.0075, k=1.35):
    """expanded diamond grille from flat strips"""
    n = int((w + h / k) / s) + 1
    for d in (1, -1):
        for i in range(n + 1):
            q = i * s; pts = []
            x0 = q; a = np.array([x0, 0.0]); e = np.array([x0 - h / k, h])
            t0, t1 = 0.0, 1.0; dx = e[0] - a[0]
            if a[0] > w: t0 = (w - a[0]) / dx
            if e[0] < 0: t1 = (0 - a[0]) / dx
            if t1 - t0 < .02: continue
            p, r = a + (e - a) * t0, a + (e - a) * t1
            if d < 0: p, r = np.array([w - p[0], p[1]]), np.array([w - r[0], r[1]])
            b.bar((p[0], y + d * .0015, p[1]), (r[0], y + d * .0015, r[1]), wd, th, mat, c, up=(0, 1, 0), r=0)


def pane(b, x0, x1, z0, z1, y, c='c9d6cf', alpha=.35, rough=1.0, mat='plastic', flag=0, two=True):
    q = np.array([[(x0, y, z0), (x1, y, z0)], [(x0, y, z1), (x1, y, z1)]], float); b.patch(q, mat, c, grp='gl', alpha=alpha, rough=rough, flag=flag)
    if two: b.patch(q, mat, c, grp='gl', alpha=alpha, flip=True, rough=rough, flag=flag)


# ------------------------------------------------------------------ cloth
def drape(b, x0, x1, z0, z1, mat, c=None, uv=None, folds=6, amp=.045, y=0.0, seed=0, tie=None, hem=.0, flare=1.0, nx=None, nz=14, us=1.0, two=True, grp='ds', drift=0.0):
    """hanging curtain in the local x-z plane. tie=(height 0..1, pinch) gathers it; flare spreads the folds toward the hem"""
    nx = int(nx or max(folds * 6, 4) + 1); s = np.linspace(0, 1, nx); t = np.linspace(0, 1, nz)[:, None]; r = np.random.default_rng(seed); ph = 2 * np.pi * folds * (s + .035 * np.sin(2 * np.pi * (s * 1.7 + r.random()))) + r.random() * 6
    A = amp * (flare + (1 - flare) * t) * (.75 + .35 * np.sin(s * 9 + seed)); X_ = x0 + (x1 - x0) * s + 0 * t; w = np.ones_like(t)
    if tie: w = 1 - (1 - tie[1]) * np.exp(-((t - tie[0]) / .16) ** 2) - (1 - tie[1]) * .35 * np.clip((tie[0] - t) / max(tie[0], .01), 0, 1); X_ = x0 + (x1 - x0) * (s * w + (tie[2] if len(tie) > 2 else 0) * (1 - w))
    Yy = y + A * np.sin(ph + .5 * np.sin(t * 3 + seed)) + .012 * wob(np.stack(np.broadcast_arrays(X_, 0 * X_, z0 + (z1 - z0) * t), -1), .5, seed) + drift * (1 - t); Zz = z0 + (z1 - z0) * t + hem * np.sin(ph * .5) * (1 - t); P = np.stack(np.broadcast_arrays(X_ + .3 * A * np.cos(ph), Yy, Zz), -1)
    if uv is not None: T = np.stack(np.broadcast_arrays(uv[0] + (uv[2] - uv[0]) * s, uv[3] + (uv[1] - uv[3]) * t), -1)
    else: arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))]); from materials import M as _M; T = np.stack(np.broadcast_arrays(arc, -Zz), -1) / _M[mat]['tile'] * us
    b.patch(P, mat, c, uv=T, grp=grp)


def cloth(b, f, nu, nv, mat, c=None, uv=None, grp='ds', us=1.0, **k):
    """free surface f(u, v) -> xyz for u, v in 0..1"""
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); b.patch(f(U, V), mat, c, uv=uv, grp=grp, us=us, **k)


def bag(b, w, d, h, mat, c, seed=0, neck=.35, tie=True, grp='vl', uv=None, slump=.18, seg=16, rows=11, rel=.06):
    """filled sack standing at the origin"""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, rows)[:, None]; th = np.linspace(0, 2 * np.pi, seg + 1)
    prof = np.where(t < .08, .78 + 2.6 * t, 1 - .1 * np.abs(t - .38)); cl = np.clip((t - .68) / .2, 0, 1); prof = prof * (1 - (1 - neck) * cl ** 1.3) if tie else prof * (1 - .12 * cl); prof = np.where(t > .93, prof * (1.25 if tie else 1.0), prof)
    e = .55; cs, sn = np.cos(th), np.sin(th); q = (np.abs(cs) ** 2.6 + np.abs(sn) ** 2.6) ** (-1 / 2.6); lean = np.array([r.normal() * slump, r.normal() * slump]) * h * .5
    P = np.stack([w / 2 * prof * q * cs + lean[0] * t ** 1.5, d / 2 * prof * q * sn + lean[1] * t ** 1.5, h * t * (1 - .04 * np.cos(th * 2)) + 0 * th], -1)
    cr = 1 + rel * (wob(P, .16, seed) * .6 + .5 * np.sin(th * 9 + 6 * t + seed) * cl); P[..., :2] *= cr[..., None]; b.patch(P, mat, c, wrapu=True, grp=grp, us=3 if mat == 'woven' else 1, uv=None if uv is None else np.stack(np.broadcast_arrays(uv[0] + (uv[2] - uv[0]) * (th / 6.2832), uv[3] + (uv[1] - uv[3]) * t), -1))
    top = P[-1, :-1]; m = top.mean(0) - np.array([0, 0, h * (.03 if tie else .10)]); n = seg; I = np.stack([np.zeros(n, int), 1 + np.arange(n), 1 + (np.arange(n) + 1) % n], 1); b.tri(np.concatenate([m[None], top]), np.tile([0, 0, 1.], (n + 1, 1)), np.concatenate([[[0, 0]], top[:, :2] * 2]), I, mat, c, mul=np.concatenate([[.45], np.full(n, .9)]), grp=grp)


# ------------------------------------------------------------------ sheet metal, tiles, pipes
def sheet(b, o, u, v, L, W, mat, c=None, pitch=.076, amp=.009, over=.0, seg=4, two=True, c2=None, sag=.0, rough=1.0, dens=None, prof='sin', mul=None, rows=2, mat2=None, grp='vl', edge=None, uvs=1.0):
    """profiled sheet. ribs run along u (length L), profile along v (width W)."""
    o = np.asarray(o, float); u = unit(u); v = unit(v); n = np.cross(u, v)
    if prof == 'sin': N = max(1, int(round(W / pitch))); s = np.linspace(0, W, N * seg + 1); h = amp * np.sin(s / pitch * 2 * np.pi)
    else:
        N = max(1, int(round(W / pitch))); k = np.array([0, .30, .38, .62, .70]); q = np.array([0, 0, 1, 1, 0.]) * amp * 2; s = np.concatenate([(i + k) * W / N for i in range(N)] + [[W]]); h = np.concatenate([np.tile(q, N), [0]])
    t = np.linspace(0, L, rows); T, S = np.meshgrid(t, s, indexing='ij'); H = np.broadcast_to(h, T.shape) - sag * np.sin(T / L * np.pi) + .006 * wob(o + T[..., None] * u + S[..., None] * v, 1.2)
    P = o + T[..., None] * u + S[..., None] * v + H[..., None] * n
    from materials import M as _M; Tt = np.stack([S, -T], -1) / _M[mat]['tile'] * uvs
    P2 = P[:, ::-1]; Tt2 = Tt[:, ::-1]; ml = None if mul is None else mul(P)
    b.patch(P2, mat, c, uv=Tt2, grp=grp, rough=rough, dens=dens, mul=None if ml is None else ml[:, ::-1])
    if two: m2 = mat2 or mat; b.patch(P - n * .0012, m2, c2 if c2 is not None else c, uv=Tt * _M[mat]['tile'] / _M[m2]['tile'], grp=grp, rough=rough, dens=dens)
    return n


def pantile(b, o, u, v, nu, nv, du, dv, mat, cols, seed=0, amp=.022, th=.012, miss=0.0, seg=5, lift=.018, under=None):
    """interlocking clay tiles laid on a slope: u across, v up the slope; every tile slightly different"""
    o = np.asarray(o, float); u = unit(u); v = unit(v); n = np.cross(u, v); r = np.random.default_rng(seed); s = np.linspace(0, 1, seg + 1)
    prof = amp * np.array([1.0, .35, 0, .15, .30, 1.0])[:seg + 1] if seg == 5 else amp * np.cos(s * 2 * np.pi)
    P = []; Nn = []; T = []; I = []; C = []; k = 0
    for j in range(nv):
        for i in range(nu):
            if r.random() < miss: continue
            c = np.array(cols[r.integers(len(cols))]) * r.uniform(.82, 1.14); jo = r.normal(0, .006, 3); tw = r.normal(0, .012); ln = dv * 1.16; w = du * 1.05
            for q, t in ((0, 0.0), (1, 1.0)):
                y = j * dv + jo[1] + t * ln; h = prof + lift * (1 - t) + jo[2] * .5 + (s - .5) * tw; p = o + (i * du + jo[0] + s * w)[:, None] * u + y * v + h[:, None] * n; P.append(p); T.append(np.stack([s * .3 + (i % 5) * .19, np.full(seg + 1, -t * .4 + (j % 3) * .31)], 1)); dh = np.gradient(h, s * w); Nn.append(n - dh[:, None] * u); C.append(np.tile(c, (seg + 1, 1)))
            p = P[-2]; P.append(p - n * th); Nn.append(np.tile(-v, (seg + 1, 1))); T.append(T[-2] + [0, .03]); C.append(np.tile(c * .55, (seg + 1, 1))); P.append(p.copy()); Nn.append(np.tile(-v, (seg + 1, 1))); T.append(T[-3]); C.append(np.tile(c * .8, (seg + 1, 1)))
            a = np.arange(seg) + k; e = seg + 1; I += [np.stack([a, a + 1, a + e + 1], 1), np.stack([a, a + e + 1, a + e], 1), np.stack([a + 2 * e, a + 2 * e + 1, a + 3 * e + 1], 1), np.stack([a + 2 * e, a + 3 * e + 1, a + 3 * e], 1)]; k += 4 * e
    if not P: return
    P = np.concatenate(P); b.tri(P, np.concatenate(Nn), np.concatenate(T), np.concatenate(I), mat, 1.0, mul=np.concatenate(C), grp='vl')


def smooth(p, k=4):
    """rounded path through the given points, k steps between two of them"""
    p = np.asarray(p, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); t = np.linspace(0, 1, k + 1)[:-1, None]
    return np.concatenate([.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3) for i in range(1, len(p))] + [p[-1:]])


def wire(b, a, e, sag=.1, r=.0035, c='1a1a1a', n=9, mat='plastic', wig=0.0, seed=0, seg=4):
    a = np.asarray(a, float); e = np.asarray(e, float); t = np.linspace(0, 1, n)[:, None]; p = a + (e - a) * t - Z * sag * 4 * t * (1 - t)
    if wig: q = np.stack([wob(np.concatenate([t * 3 + k, t, t], 1), 1, seed + k) for k in range(3)], 1) * wig; p = p + q * np.clip(np.minimum(t, 1 - t) * 6, 0, 1)
    b.tube(p, r, mat, c, seg=seg, cap=False)


def pipe(b, pts, r, mat='plastic', c='d8d4c8', seg=8, bend=.05, clips=0):
    """pipe through points with rounded corners"""
    p = [np.asarray(q, float) for q in pts]; out = [p[0]]
    for a, m, e in zip(p[:-2], p[1:-1], p[2:]):
        d1, d2 = unit(a - m), unit(e - m); k = min(bend, np.linalg.norm(a - m) * .45, np.linalg.norm(e - m) * .45); s, f = m + d1 * k, m + d2 * k; out += [s * (1 - t) ** 2 + 2 * m * t * (1 - t) + f * t * t for t in np.linspace(0, 1, 5)]
    b.tube(out + [p[-1]], r, mat, c, seg=seg)


def rubble(b, n, area, size, mats, seed=0, z=0.0, flat=.7, zf=None, rel=.22):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); s = size[0] + (size[1] - size[0]) * r.random() ** 2; m, c = mats[r.integers(len(mats))]; zz = zf(x, y) if zf else z
        b.ball((x, y, zz + s * flat * .3), s, m, c, seg=7, rows=5, sq=(1, r.uniform(.6, 1), flat * r.uniform(.6, 1.1)), rel=rel, seed=i + seed * 31)


def bricks(b, n, area, seed=0, z=0.0, zf=None, cols=((1, 1, 1),), mat='brickr', heap=0.0, size=(.225, .105, .07)):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); L, w, h = np.array(size) * r.uniform(.85, 1.05) * (1, 1, 1); L *= r.choice([1, 1, .55]); zz = (zf(x, y) if zf else z) + heap * r.random() ** 1.5
        with b.at((x, y, zz + h * .45), a=r.uniform(0, 360), R=rx(r.normal(0, .22 + heap)) @ ry(r.normal(0, .16 + heap))): b.box((-L / 2, -w / 2, -h / 2), (L / 2, w / 2, h / 2), mat, np.array(cols[r.integers(len(cols))]) * r.uniform(.75, 1.2), r=.008)
