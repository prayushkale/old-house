"""Shared palette, page rectangles of the photographed surfaces, and fittings that appear in several rooms."""
import json, math, os
import numpy as np
from mb import B, unit, lines, wob, hexc, s2l, rx, ry, rz
from parts import *
from materials import M

FAC, FACP = 'dbe9ea', 'e2e8e5'                       # front limewash, its plinth
MINT, TEAL, HTQ = '8cdfcc', '74c2b6', '62bcc2'       # kitchen, corridor, hall front wall
CREAM, BEDC, BEDT = 'eeecd6', 'dfdaca', '86c4bd'     # cream room, bedroom and its turquoise wall
TQ, TQD = 'a2d6da', '80c6cd'                         # turquoise room, its darker door wall
PUR, LIME, PALE = '4d3e5e', 'bcc27c', 'dfebdb'
GAR, GARW = 'd8c2ce', 'd8d5cb'
STW, STO, STP, HW = 'dedad1', 'dcc6b0', 'd6a6b8', 'dfe4e1'
SHW, SHB = 'e6e3da', 'e2dbd1'
AOR, ARED, AWH = 'd9ab84', 'bf1f3e', 'ece8e3'

_p = os.path.expanduser('~/.cache/old-house/hero/rects.json')
HR = json.load(open(_p)) if os.path.exists(_p) else {}


def hero(name):
    """(material, uv rectangle) of a photographed or painted surface; plain paint until the page exists"""
    if name in HR: q = HR[name]; return q['page'], tuple(q['uv'])
    return 'plain', (0, 0, 1, 1)


def quad(b, x0, x1, z0, z1, y=0.0, name=None, mat='plain', c=None, flip=False, grp='vl', uv=None, **k):
    """upright rectangle facing -y (or +y with flip)"""
    if name: mat, uv = hero(name)
    if flip and uv is not None: uv = (uv[2], uv[1], uv[0], uv[3])
    q = np.array([[(x0, y, z0), (x1, y, z0)], [(x0, y, z1), (x1, y, z1)]], float); b.patch(q, mat, c, uv=uv, flip=flip, grp=grp, **k)


def blob(b, Q, n, mat='plain', c=None, mul=None, **k):
    """flat patch with the outline Q, a list of points that closes on itself, facing the direction n"""
    Q = np.asarray(Q, float); n = unit(np.asarray(n, float)); K = len(Q); m = Q.mean(0); I = np.stack([np.full(K, K), np.arange(K), (np.arange(K) + 1) % K], 1); I = I if np.cross(Q - m, np.roll(Q, -1, 0) - m).sum(0) @ n > 0 else I[:, ::-1]; e = unit(np.cross(n, [0, 0, 1.]) if abs(n[2]) < .9 else np.array([1., 0, 0])); P = np.vstack([Q, m])
    b.tri(P, np.tile(n, (K + 1, 1)), np.stack([P @ e, P @ np.cross(n, e)], 1), I, mat, c, mul=None if mul is None else np.full((K + 1, 3), mul), **k)


def tiled(b, fn, W, H, nu, nv, name, cell=.5, uo=0.0, vo=0.0, shade=None, grp='vl', flag=0, c=None):
    """cloth fn(u, v) -> xyz, u and v in metres along it, covered with a painted page. Pages are rectangles of an atlas and cannot wrap, so the cloth is cut where the print repeats; every second repeat is mirrored"""
    m, q = hero(name); cu, cv = np.broadcast_to(cell, 2); us, vs = (lines(0, L, L / n, [x for x in np.arange(-o % k, L, k)]) for L, n, o, k in ((W, nu, uo, cu), (H, nv, vo, cv))); U, V = np.meshgrid(us, vs); P = fn(U, V); N = np.cross(np.gradient(P, us, axis=1), np.gradient(P, vs, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); S = None if shade is None else shade(U, V, P)
    ku, kv = (np.floor((x[1:] + x[:-1]) / 2 / k + o / k).astype(int) for x, o, k in ((us, uo, cu), (vs, vo, cv)))
    for i in np.unique(ku):
        for j in np.unique(kv):
            a, e = np.where(ku == i)[0], np.where(kv == j)[0]; J = np.ix_(np.arange(e[0], e[-1] + 2), np.arange(a[0], a[-1] + 2)); s, t = (U[J] + uo) / cu - i, (V[J] + vo) / cv - j; s, t = 1 - s if i % 2 else s, t if j % 2 else 1 - t
            b.patch(P[J], m, c, uv=np.stack([q[0] + (q[2] - q[0]) * np.clip(s, 0, 1), q[1] + (q[3] - q[1]) * np.clip(t, 0, 1)], -1), N=N[J], mul=None if S is None else S[J], grp=grp, flag=flag)


def flatq(b, x0, x1, y0, y1, z, name=None, mat='plain', c=None, grp='vl', uv=None, a=0, n=2, bump=0.0, seed=0, **k):
    """rectangle lying face up; a turns it about its centre"""
    if name: mat, uv = hero(name)
    U, V = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n)); w, h = x1 - x0, y1 - y0; t = math.radians(a); X_, Y_ = U * w, V * h
    P = np.stack([(x0 + x1) / 2 + X_ * math.cos(t) - Y_ * math.sin(t), (y0 + y1) / 2 + X_ * math.sin(t) + Y_ * math.cos(t), z + 0 * X_], -1)
    if bump: P[..., 2] += bump * np.abs(wob(P, .12, seed))
    b.patch(P, mat, c, uv=uv, grp=grp, **k)


def fpt(name, x, y, z):
    """world point -> (u, v) on a named wall face"""
    f = F[name]; o = f.R @ f.o + f.t; d = np.array([x, y, z], float) - o; return f, float(d @ (f.R @ f.u)), float(d @ (f.R @ f.v))


def stick(b, face, p, w, h, name, a=0, alpha=1.0, c=None, off=.0035, mat=None, **k):
    """decal centred on world point p of a named face"""
    if name not in HR: return
    m, uv = hero(name); f, u, v = fpt(face, *p); b.decal(f, u - w / 2, v - h / 2, w, h, uv, mat=mat or m, c=c, a=a, alpha=alpha, off=off, **k)


LIFT = .48               # the annex stands this much higher than its drawing (annex.py)


def door(b, name, hinge, ac, now, opn, room, w, h, fn, t=.036, snd='wood', lock=None, label='door', bake=None):
    """hinged leaf. ac: direction of the closed leaf (degrees), now: opening angle seen in the video, opn: fully open (signed).
    Geometry is exported in the filmed pose; the runtime turns it about the pivot."""
    b.nodes[name] = dict(kind='door', p=[float(x) for x in b.R @ np.asarray(hinge, float) + b.t], ac=ac, now=now, opn=opn, w=w, h=h, t=t, room=room, snd=snd, lock=lock, label=label, side=-1 if opn > 0 else 1, **({} if bake is None else {'bake': bake}))
    with b.at(hinge, a=ac + now), b.ctx(node=name, grp='vl', room=room):
        with b.at((0, -t if opn > 0 else 0, 0)): fn(b)


def tubelight(b, p, a, L=1.2, on=False, room=None, fit=True, c='f4f4ee'):
    """fluorescent / LED batten: local x along the tube, -y away from the wall"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        if fit: b.box((-L / 2 - .03, -.03, -.018), (L / 2 + .03, 0, .022), 'plastic', 'e8e6dc', r=.004); [b.box((x - .012, -.052, -.02), (x + .012, -.02, .02), 'plastic', 'dcdacf', r=.003) for x in (-L / 2 - .015, L / 2 + .015)]
        b.tube([(-L / 2, -.045, 0), (L / 2, -.045, 0)], .013, 'plain', c, seg=8, flag=1 if on else 0)
        if on: q = b.R @ np.array([0, -.045, 0]) + b.t; e = b.R @ np.array([L / 2, 0, 0]); b.meta.setdefault('lamps', []).append(dict(kind='tube', p=q.tolist(), e=e.tolist(), room=b.room, col=[1, .98, .93], w=34))


def bulb(b, p, on=False, r=.03, holder='e9e6da', hang=0.0, down=True, col=(1, .97, .9), w=14, wall=None):
    """lamp in a holder; hang = flex length above, wall = angle when it sticks out from a wall"""
    with b.at(p, a=wall or 0, R=None if wall is None else rx(math.radians(62))), b.ctx(grp='vl'):
        if hang: b.rod((0, 0, 0), (0, 0, hang), .003, 'plastic', '1d1c1a', seg=5)
        b.lathe([(.0, .0), (.022, 0), (.024, -.012), (.018, -.02), (.018, -.055), (.0, -.055)][::-1], 'plastic', holder, seg=12)
        b.lathe([(0, -.055 - r * 3.1), (r * .55, -.055 - r * 2.95), (r * .95, -.055 - r * 2.4), (r, -.055 - r * 1.9), (r * .85, -.055 - r * 1.2), (r * .5, -.055 - r * .5), (r * .45, -.055)], 'plain', 'f7f5ee', seg=14, flag=1 if on else 0, crease=80)
        if on: q = b.R @ np.array([0, 0, -.055 - r * 1.9]) + b.t; b.meta.setdefault('lamps', []).append(dict(kind='bulb', p=q.tolist(), room=b.room, col=list(col), w=w))


def board(b, w=.16, h=.11, n=3, c='ece9df', name=None, plate='b9b4a6', sock=1, d=.02):
    """surface switch board, local: faces -y, centred"""
    b.meta.setdefault('boards', []).append(dict(p=(b.R @ np.array([0, -d, 0]) + b.t).round(3).tolist(), room=b.room, n=n))
    b.box((-w / 2, -d, -h / 2), (w / 2, 0, h / 2), 'plastic', plate, r=.004); b.box((-w / 2 + .008, -d - .004, -h / 2 + .008), (w / 2 - .008, -d + .002, h / 2 - .008), 'plastic', c, r=.003, skip='Y')
    if name: quad(b, -w / 2 + .01, w / 2 - .01, -h / 2 + .01, h / 2 - .01, -d - .005, name); return
    k = n + sock; xs = (np.arange(k) + .5) / k * (w - .03) - (w - .03) / 2
    for i, x in enumerate(xs):
        if i < n: b.box((x - .009, -d - .009, -.014), (x + .009, -d - .003, .014), 'plastic', 'f6f4ec', r=.002, skip='Y')
        else: [b.tube([(x + dx, -d - .0055, dz), (x + dx, -d - .0035, dz)], .0035, 'plastic', '15130f', seg=6) for dx, dz in ((0, .012), (-.009, -.007), (.009, -.007))]


def fan(b, name, p, drop=.32, r=.58, c='e7e2cf', a0=20, dirt='8a7b62', room=None):
    """ceiling fan; the blades are their own node so they can spin"""
    x, y, z = p
    with b.at(p), b.ctx(grp='vl'):
        b.rod((0, 0, 0), (0, 0, -drop + .05), .011, 'metalpaint', c); b.lathe([(.0, -.06), (.05, -.055), (.045, -.02), (.02, 0)], 'metalpaint', c, seg=14)
        with b.ctx(node=name):
            with b.at((0, 0, -drop)):
                b.lathe([(0, -.075), (.03, -.075), (.07, -.06), (.1, -.03), (.105, .0), (.09, .03), (.05, .05), (0, .055)], 'metalpaint', c, seg=20)
                for k in range(3):
                    with b.at((0, 0, 0), a=a0 + k * 120):
                        b.box((.08, -.018, -.006), (.2, .018, .0), 'steel', '9d9a90', r=.001)
                        s, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 7)); w = .058 + .018 * s; P = np.stack([.16 + s * (r - .16) - .012 * v ** 4 * (s > .99), v * w, -.004 + .012 * v - .010 * v ** 2], -1); q = np.stack([P[..., 0] + k * 3.1, P[..., 1] * 2, 0 * s], -1)          # dust sits on the edges and towards the tip
                        d = np.clip(.10 + .75 * np.clip((np.abs(v) - .45) / .55, 0, 1) ** 1.6 * (.55 + .45 * s) + .35 * np.clip((s - .82) / .18, 0, 1) + .22 * wob(q, .11, 3 + k), 0, .92)[..., None]; m = 1 - d * (1 - np.array([.58, .46, .34])); b.patch(P, 'metalpaint', c, mul=m); b.patch(P - [0, 0, .003], 'metalpaint', c, flip=True, mul=m * np.array([.90, .86, .80]))
    b.nodes[name] = dict(kind='fan', p=[x, y, z - drop], room=room or b.room, r=r)


def nail(b, p, a, L=.05, c='4a443c'):
    with b.at(p, a=a): b.rod((0, 0, 0), (0, -L, .008), .0025, 'steel', c, seg=5)


def streaks(H=1.4, k=.25, seed=0, base=None):
    """vertical dirt runs from the top of a wall, on top of the usual grime"""
    g = base or grime(seed=seed)
    def f(U, V, P):
        m = g(U, V, P); q = np.stack([U * 1.0, 0 * U, 0 * U + seed], -1); s = np.clip(wob(q, .35, seed) + .3, 0, 1.5) * np.clip(1 - (V.max() - V) / H, 0, 1) * k; return m * (1 - s[..., None])
    return f


def mossblock(b, a, e, c, cm, h, seed=0):
    """old cement block, black and green with moss from the ground up"""
    a, e = np.array(a, float), np.array(e, float); d = e - a; k0, k1 = s2l(np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)]) / 255.), s2l(np.array([int(cm[i:i + 2], 16) for i in (0, 2, 4)]) / 255.)
    for o, u, v, W, H in (((a[0], a[1], a[2]), X, Z, d[0], d[2]), ((e[0], e[1], a[2]), -X, Z, d[0], d[2]), ((a[0], e[1], a[2]), -Y, Z, d[1], d[2]), ((e[0], a[1], a[2]), Y, Z, d[1], d[2]), ((a[0], a[1], e[2]), X, Y, d[0], d[1])):
        nu, nv = max(4, int(W / .028)), max(4, int(H / .028)); U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = np.array(o) + (U * W)[..., None] * u + (V * H)[..., None] * v; n = np.cross(u, v); m = .5 * (a + e); q = np.stack([P[..., 0] + P[..., 1], P[..., 1] - P[..., 0], P[..., 2]], -1); w = wob(q, .11, seed) * .55 + wob(q, .035, seed + 1) * .45
        r_ = np.minimum(np.minimum(U * W, W - U * W), np.minimum(V * H + (.0 if v[2] else 0), H - V * H)); P = P - n * (.012 * np.clip(1 - r_ / .02, 0, 1) ** 2)[..., None] + n * (.006 * w)[..., None] * (r_ > .004)[..., None]; z = P[..., 2] - a[2]
        t = np.clip((h - z + .20 * w) / .16, 0, 1) if v[2] else np.clip(.30 * w - .10 + .8 * np.clip(1 - r_ / .05, 0, 1), 0, .7); b.patch(P, 'crackcon', None, mul=(k0 * (1 - t[..., None]) + k1 * t[..., None]) / s2l(np.array(.8)) * (1 + .10 * w)[..., None], grp='vl', us=1.3)
