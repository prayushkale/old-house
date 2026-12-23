"""Mesh builder. House frame: X right (facing the house), Y into the house, Z up, metres.

Everything is made from grid patches P[i, j] (i = up, j = right as seen from the front), so every surface gets
metric texture coordinates and a clean rectangular lightmap chart for free.

groups   lm  lightmapped, single sided        vl  light baked per vertex
         ds  double sided, alpha tested, vl   dc  decal (alpha blended), takes the chart of the wall it sits on
         gl  glass
"""
import math
from contextlib import contextmanager
import numpy as np
from materials import M

s2l = lambda c: np.where(np.asarray(c, float) <= 0.04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + 0.055) / 1.055) ** 2.4)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def unit(v):
    v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)


_r = np.random.default_rng(77)
_WK = np.concatenate([(lambda d: d / np.linalg.norm(d, axis=1, keepdims=True))(_r.normal(size=(5, 3))) * 2 * np.pi / w for w in (2.6, 1.3, .7, .42)])
_WA = np.repeat([1, .6, .34, .2], 5); _WP = _r.uniform(0, 6.28, len(_WA)); _WS = math.sqrt((_WA ** 2).sum() / 2)


def wob(p, scale=1.0, seed=0.0):
    """smooth world-space noise, unit variance"""
    p = np.asarray(p, float) / scale + seed * 17.31; return (np.sin(p @ _WK.T + _WP + seed) * _WA).sum(-1) / _WS


def lines(a, b, g, extra=()):
    n = max(1, int(math.ceil((b - a) / g - 1e-6))); L = list(np.linspace(a, b, n + 1)); ex = sorted(e for e in set(np.round(extra, 5)) if a + 1e-4 < e < b - 1e-4)
    keep = [x for x in L if x in (L[0], L[-1]) or all(abs(x - e) > g * .3 for e in ex)]; return np.array(sorted(keep + ex))


def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


class Buf:
    def __init__(s): s.d = {k: [] for k in 'PNTLCAI'}; s.n = 0

    def add(s, P, N, T, L, C, A, I):
        d = s.d; d['P'].append(P); d['N'].append(N); d['T'].append(T); d['L'].append(L); d['C'].append(C); d['A'].append(A); d['I'].append(I + s.n); s.n += len(P)

    def cat(s): return {k: np.concatenate(v) for k, v in s.d.items()}


class Face:
    """a wall face that remembers its grid, so decals can follow its relief and reuse its lightmap chart"""
    def __init__(s, **k): s.__dict__.update(k)

    def disp(s, u, v):
        U, V, D = s.gu, s.gv, s.D; i = np.clip(np.searchsorted(V, v, 'right') - 1, 0, len(V) - 2); j = np.clip(np.searchsorted(U, u, 'right') - 1, 0, len(U) - 2)
        a = (u - U[j]) / (U[j + 1] - U[j]); b = (v - V[i]) / (V[i + 1] - V[i]); return (D[i, j] * (1 - a) + D[i, j + 1] * a) * (1 - b) + (D[i + 1, j] * (1 - a) + D[i + 1, j + 1] * a) * b


DUSTY = dict(store=1.75, purple=1.6, garage=1.3, hall=1.25, shed=1.2, corridor=1.15, tq=1.15, cream=1.1)      # nothing in these rooms has been wiped for years
GRAIN = dict(oldwood='v', doorwood='u', tabwood='u', cabwood='u')      # natural direction of the grain on the page


class B:
    def __init__(s):
        s.buf = {}; s.charts = []; s.R = np.eye(3); s.t = np.zeros(3); s.room = 'yard'; s.grp = 'lm'; s.dens = 45.; s.node = ''; s.nodes = {}; s.col = []; s.ramps = []; s.rooms = []; s.meta = {}; s.colm = None; s.nocol = False; s.chunk = ''; s.warpf = None

    # ---- state
    @contextmanager
    def at(s, p=(0, 0, 0), a=0, R=None, sc=1.0):
        """nested transform; a = turn about Z in degrees, R = extra 3x3"""
        o = s.R, s.t; s.t = s.t + s.R @ np.asarray(p, float); s.R = s.R @ rz(math.radians(a)) @ (np.eye(3) if R is None else R) * sc
        try: yield s
        finally: s.R, s.t = o

    @contextmanager
    def ctx(s, **k):
        o = {q: getattr(s, q) for q in k}; s.__dict__.update(k)
        try: yield s
        finally: s.__dict__.update(o)

    def rid(s, r=None):
        r = r or s.room
        if r not in s.rooms: s.rooms.append(r)
        return s.rooms.index(r)

    def tint(s, mat, c, n):
        c = np.asarray(hexc(c) if isinstance(c, str) else (1.0 if c is None else c), float)
        if M[mat]['norm']: c = s2l(np.array([.8, .8, .8]) if c.ndim == 0 and c == 1 else c)
        else: c = c * .5
        return np.broadcast_to(c, (n, 3))

    # ---- raw triangles
    def tri(s, P, N, T, I, mat, c=None, rough=1.0, flag=0, mul=None, grp=None, L=None, alpha=1.0):
        g = grp or s.grp; g = 'vl' if g == 'lm' and L is None else g; P = np.asarray(P, float).reshape(-1, 3) @ s.R.T + s.t; N = np.asarray(N, float).reshape(-1, 3) @ s.R.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if s.warpf is not None: P, N = s.warpf(P, N)
        n = len(P); C = s.tint(mat, c, n).copy()
        if mul is not None: C = C * np.asarray(mul, float).reshape(n, -1)
        C8 = np.empty((n, 4), np.uint8); C8[:, :3] = np.clip(np.sqrt(np.clip(C, 0, 1)) * 255 + .5, 0, 255); C8[:, 3] = np.clip(np.broadcast_to(np.asarray(alpha, float).reshape(-1), n) * 255, 0, 255)
        A = np.empty((n, 4), np.uint8); A[:] = (M[mat]['layer'], flag, int(np.clip(rough * DUSTY.get(s.room, 1) * 128, 0, 255)), s.rid())
        if L is None: L = np.full((n, 3), -1.)
        I = np.asarray(I, np.int64).reshape(-1, 3)
        if np.linalg.det(s.R) < 0: I = I[:, ::-1]
        if s.warpf is not None: q = P[I]; I = I[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-8]          # squeezed flat
        s.buf.setdefault((s.node or s.room + s.chunk, g), Buf()).add(P.astype(np.float32), N.astype(np.float32), np.asarray(T, np.float32).reshape(-1, 2), L.astype(np.float32), C8, A, I)
        if s.colm is not None: s.colm.append((P, I))

    # ---- grid patch
    def patch(s, P, mat, c=None, uv=None, N=None, flip=False, rough=1.0, flag=0, rot=0, us=1.0, uo=(0, 0), mask=None, grp=None, dens=None, mul=None, wrapu=False, chart=None, alpha=1.0, flat=False):
        P = np.asarray(P, float); H, W = P.shape[:2]
        if flip: P = P[:, ::-1]; mul = None if mul is None else np.asarray(mul)[:, ::-1]; mask = None if mask is None else mask[:, ::-1]; N = None if N is None else np.asarray(N)[:, ::-1]
        du = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0); dv = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1)
        su = np.concatenate([[0], np.cumsum(du)]); sv = np.concatenate([[0], np.cumsum(dv)]); wm, hm = max(su[-1], 1e-6), max(sv[-1], 1e-6)
        if N is None:
            Pu = np.gradient(P, axis=1); Pv = np.gradient(P, axis=0)
            if wrapu: d = P[:, 1] - P[:, -2]; Pu[:, 0] = Pu[:, -1] = d
            N = np.cross(Pu, Pv); L = np.linalg.norm(N, axis=2, keepdims=True); bad = L[..., 0] < 1e-12
            if bad.any():
                for i, j in zip(*np.where(bad)): N[i, j] = N[min(i + 1, H - 1) if i == 0 else i - 1].mean(0) if H > 1 else (0, 0, 1)
            N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        else: N = np.broadcast_to(np.asarray(N, float), P.shape)
        tile = M[mat]['tile'] / us
        if uv is None:
            e1 = P[0, -1] - P[0, 0]; e2 = P[-1, 0] - P[0, 0]; l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
            if l1 > 1e-6 and l2 > 1e-6 and not wrapu and abs(l1 - wm) < .02 * wm + .01 and abs(l2 - hm) < .02 * hm + .01 and abs(e1 @ e2) < .2 * l1 * l2:
                a = (P @ s.R.T + s.t) @ (s.R @ e1 / l1); b = (P @ s.R.T + s.t) @ (s.R @ e2 / l2) if not s.node else P @ (e2 / l2)
                if s.node: a = P @ (e1 / l1)
            else: a = np.broadcast_to(su, (H, W)); b = np.broadcast_to(sv[:, None], (H, W))
            T = np.stack([b, a] if rot else [a, -b], -1) / tile + np.asarray(uo, float)
        elif len(np.shape(uv)) == 1:
            u0, v0, u1, v1 = uv; T = np.stack([np.broadcast_to(u0 + (u1 - u0) * su / wm, (H, W)), np.broadcast_to((v1 + (v0 - v1) * sv / hm)[:, None], (H, W))], -1)
        else: T = np.asarray(uv, float)
        g = grp or s.grp; Lc = None
        if chart is not None: Lc = np.concatenate([np.full((H * W, 1), chart[0], float), np.asarray(chart[1], float).reshape(-1, 2)], 1)
        elif g == 'lm':
            cid = len(s.charts); d = dens or s.dens; s.charts.append([wm * d, hm * d]); Lc = np.stack([np.full((H, W), cid, float), np.broadcast_to(su / wm, (H, W)), np.broadcast_to((sv / hm)[:, None], (H, W))], -1).reshape(-1, 3)
        id_ = np.arange(H * W).reshape(H, W); a, b_, c_, d_ = id_[:-1, :-1], id_[:-1, 1:], id_[1:, 1:], id_[1:, :-1]
        if mask is not None: m = np.asarray(mask, bool); a, b_, c_, d_ = a[m], b_[m], c_[m], d_[m]
        a, b_, c_, d_ = (q.reshape(-1) for q in (a, b_, c_, d_)); I = np.concatenate([np.stack([a, b_, c_], 1), np.stack([a, c_, d_], 1)])
        Pf, Nf, Tf = P.reshape(-1, 3), N.reshape(-1, 3), T.reshape(-1, 2); mul = None if mul is None else np.broadcast_to(np.asarray(mul, float).reshape(H, W, -1), (H, W, np.asarray(mul).reshape(H, W, -1).shape[2])).reshape(H * W, -1)
        if np.ndim(c) == 3: c = np.asarray(c, float).reshape(-1, 3)
        al = alpha if np.ndim(alpha) == 0 else np.asarray(alpha, float).reshape(-1)
        if mask is not None:
            u = np.unique(I); mp = np.full(H * W, -1); mp[u] = np.arange(len(u)); I = mp[I]; Pf, Nf, Tf = Pf[u], Nf[u], Tf[u]; Lc = None if Lc is None else Lc[u]; mul = None if mul is None else mul[u]; al = al if np.ndim(al) == 0 else al[u]; c = c[u] if np.ndim(c) == 2 else c
        s.tri(Pf, Nf, Tf, I, mat, c, rough, flag, mul, g, Lc, al)
        return len(s.charts) - 1 if g == 'lm' and chart is None else None

    # ---- flat rectangle with openings and relief
    def face(s, o, u, v, W, H, mat, c=None, holes=(), g=.24, rel=.006, seed=0, shade=None, dens=None, rough=1.0, uo=(0, 0), rot=0, grp=None, edge=.16, us=1.0, flag=0):
        o = np.asarray(o, float); u = unit(u); v = unit(v); n = np.cross(u, v)
        gu = lines(0, W, g, [x for h in holes for x in h[:2]]); gv = lines(0, H, g, [x for h in holes for x in h[2:4]]); U, V = np.meshgrid(gu, gv); P = o + U[..., None] * u + V[..., None] * v
        d = np.minimum.reduce([U, W - U, V, H - V])
        for h in holes: dx = np.maximum(np.maximum(h[0] - U, U - h[1]), 0); dy = np.maximum(np.maximum(h[2] - V, V - h[3]), 0); d = np.minimum(d, np.hypot(dx, dy))
        w = np.clip(d / edge, 0, 1); w = w * w * (3 - 2 * w); D = w * rel * wob(P @ s.R.T + s.t, 1, seed); P2 = P + D[..., None] * n
        mask = np.ones((len(gv) - 1, len(gu) - 1), bool); cu = (gu[1:] + gu[:-1]) / 2; cv = (gv[1:] + gv[:-1]) / 2
        for h in holes: mask &= ~((cu[None] > h[0]) & (cu[None] < h[1]) & (cv[:, None] > h[2]) & (cv[:, None] < h[3]))
        mul = None if shade is None else shade(U, V, P)
        # relief normals come from the displaced grid but holes must not disturb them
        cid = s.patch(P2, mat, c, mask=None if mask.all() else mask, mul=mul, dens=dens, rough=rough, uo=uo, rot=rot, grp=grp, us=us, flag=flag)
        return Face(o=o, u=u, v=v, n=n, W=W, H=H, gu=gu, gv=gv, D=D, cid=cid, R=s.R.copy(), t=s.t.copy(), room=s.room, dens=dens or s.dens, holes=[tuple(h[:4]) for h in holes])

    def decal(s, f, u0, v0, w, h, rect, mat='decal', c=None, off=.0035, a=0, alpha=1.0, flag=0, rough=1.0, grp='dc', clip=True):
        """picture on a wall face; centre-rotated by a degrees; follows the wall's relief and lighting. rect = (u0, v0, u1, v1) in the page"""
        nx = max(2, int(math.ceil(w / .24)) + 1); ny = max(2, int(math.ceil(h / .24)) + 1); X, Y = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(-.5, .5, ny)); t = math.radians(a)
        U = u0 + w / 2 + X * w * math.cos(t) - Y * h * math.sin(t); V = v0 + h / 2 + X * w * math.sin(t) + Y * h * math.cos(t); T = np.stack([rect[0] + (X + .5) * (rect[2] - rect[0]), rect[3] + (Y + .5) * (rect[1] - rect[3])], -1)
        if clip: U = np.clip(U, .001, f.W - .001); V = np.clip(V, .001, f.H - .001)
        P = f.o + U[..., None] * f.u + V[..., None] * f.v + (f.disp(U, V) + off)[..., None] * f.n; o = s.R, s.t; s.R, s.t = f.R, f.t
        try:
            with s.ctx(room=f.room, warpf=f.__dict__.get('warpf') or s.warpf): s.patch(P, mat, c, uv=T, N=f.n, grp=grp, chart=(f.cid, np.stack([U / f.W, V / f.H], -1)), alpha=alpha, flag=flag, rough=rough)
        finally: s.R, s.t = o

    # ---- openings
    def reveal(s, o, u, v, h, D, mat, c=None, r=.014, sides='LRTB', rf=None, rb=None, g=.3, rough=1.0, dens=None, shade=None):
        """lining of an opening h=(u0,u1,v0,v1) cut D deep behind the plane (o,u,v); rounded front and back arrises"""
        o = np.asarray(o, float); u = unit(u); v = unit(v); n = np.cross(u, v); rf = r if rf is None else rf; rb = r if rb is None else rb; u0, u1, v0, v1 = h
        prof = []
        if rf > 0: prof += [(rf, 0, (0, 1)), (rf * .29, rf * .29, (.707, .707)), (0, rf, (1, 0))]
        else: prof += [(0, 0, (1, 0))]
        if rb > 0: prof += [(0, D - rb, (1, 0)), (rb * .29, D - rb * .29, (.707, -.707)), (rb, D, (0, -1))]
        else: prof += [(0, D, (1, 0))]
        for sd in sides:
            L = (v1 - v0) if sd in 'LR' else (u1 - u0); m = max(2, int(math.ceil(L / g)) + 1); t = np.linspace(0, 1, m); P = []; N = []
            for a, d, (nr, nf) in prof:
                if sd == 'L': q = [(u0 - a, v0 - a), (u0 - a, v1 + a)]; ax = u
                elif sd == 'R': q = [(u1 + a, v1 + a), (u1 + a, v0 - a)]; ax = -u
                elif sd == 'T': q = [(u0 - a, v1 + a), (u1 + a, v1 + a)]; ax = -v
                else: q = [(u1 + a, v0 - a), (u0 - a, v0 - a)]; ax = v
                q = np.array(q); p = q[0] + (q[1] - q[0]) * t[:, None]; P.append(o + p[:, :1] * u + p[:, 1:] * v - d * n); N.append(np.broadcast_to(ax * nr + n * nf, (m, 3)))
            P = np.array(P); N = np.array(N); s.patch(P, mat, c, N=N, flip=True, rough=rough, dens=dens, uo=(.37, .11), mul=None if shade is None else shade(P))

    # ---- solids
    def box(s, a, b, mat, c=None, r=.004, skip='', rot=0, rough=1.0, flag=0, us=1.0, grp=None, dens=None, mul=None, uo=None, uvf=None, col=False):
        """bevelled box between corners a and b (local axes). skip: faces to leave out, from 'xXyYzZ'. uvf: {face: page rect}"""
        a = np.asarray(a, float); b = np.asarray(b, float); a, b = np.minimum(a, b), np.maximum(a, b); r = min(r, (b - a).min() * .45); g = grp or s.grp; ce = (a + b) / 2; hs = (b - a) / 2; tile = M[mat]['tile'] / us; gd = GRAIN.get(mat); la = int(np.argmax(hs)); wood = gd is not None and hs[la] > 1.25 * sorted(hs)[1]; ro = lambda u, v: rot if not wood or (abs(u[la]) + abs(v[la])) == 0 else int((abs(u[la]) > 0) == (gd == 'v'))
        if uo is None: q = s.R @ ce + s.t; uo = (float(np.sin(q @ [12.9, 78.2, 37.7]) * 43758.5 % 1), float(np.sin(q @ [39.3, 11.1, 83.1]) * 24634.6 % 1)) if g != 'lm' else (0, 0)
        F = {'x': ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), 'X': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'y': ((0, -1, 0), (1, 0, 0), (0, 0, 1)), 'Y': ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), 'z': ((0, 0, -1), (1, 0, 0), (0, -1, 0)), 'Z': ((0, 0, 1), (1, 0, 0), (0, 1, 0))}
        if col: s.cbox(a, b)
        if g == 'lm':
            for k, (n, u, v) in F.items():
                if k in skip: continue
                n, u, v = map(np.array, (n, u, v)); hu, hv, hn = abs(u) @ hs, abs(v) @ hs, abs(n) @ hs; eu = [-hu, -hu + r, hu - r, hu] if r > 0 else [-hu, hu]; ev = [-hv, -hv + r, hv - r, hv] if r > 0 else [-hv, hv]
                gu = np.array(eu); gv = np.array(ev); U, V = np.meshgrid(gu, gv); P = ce + U[..., None] * u + V[..., None] * v + n * hn; N = np.broadcast_to(n.astype(float), P.shape).copy()
                if r > 0:
                    k1 = .72
                    N[:, 0] -= k1 * u; N[:, -1] += k1 * u; N[0] -= k1 * v; N[-1] += k1 * v; dd = .29 * r; P[:, 0] -= n * dd; P[:, -1] -= n * dd; P[0] -= n * dd; P[-1] -= n * dd; P[:, 0] += u * dd; P[:, -1] -= u * dd; P[0] += v * dd; P[-1] -= v * dd
                    N /= np.linalg.norm(N, axis=2, keepdims=True)
                s.patch(P, mat, c, N=N, rot=ro(u, v), rough=rough, flag=flag, us=us, grp=g, dens=dens, uv=None if not uvf or k not in uvf else uvf[k], uo=uo, mul=None if mul is None else np.full((len(gv), len(gu)), mul))
            return
        P = []; N = []; T = []; I = []; vid = {}
        for k, (n, u, v) in F.items():
            n, u, v = map(np.array, (n, u, v)); hu, hv, hn = abs(u) @ hs, abs(v) @ hs, abs(n) @ hs; base = len(P)
            for q, (su, sv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                p = u * su * (hu - r) + v * sv * (hv - r) + n * hn; vid[(k, tuple(int(x) for x in np.sign(u * su + v * sv + n)))] = len(P); P.append(p + ce); N.append(n)
                if uvf and k in uvf: R = uvf[k]; T.append((R[0] + (R[2] - R[0]) * (su + 1) / 2, R[3] + (R[1] - R[3]) * (sv + 1) / 2))
                else: x, y = (p + ce) @ u, (p + ce) @ v; T.append(((y, x) if ro(u, v) else (x, -y)) / np.array(tile) + np.array(uo))
            if k not in skip: I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        if r > 0:
            ax = {'x': (0, -1), 'X': (0, 1), 'y': (1, -1), 'Y': (1, 1), 'z': (2, -1), 'Z': (2, 1)}; ks = list(ax)
            for i, k1 in enumerate(ks):
                for k2 in ks[i + 1:]:
                    (a1, s1), (a2, s2) = ax[k1], ax[k2]
                    if a1 == a2 or k1 in skip or k2 in skip: continue
                    a3 = 3 - a1 - a2; sg = lambda e: tuple(s1 if q == a1 else s2 if q == a2 else e for q in range(3)); q = [vid[(k1, sg(-1))], vid[(k1, sg(1))], vid[(k2, sg(1))], vid[(k2, sg(-1))]]
                    fn = np.cross(np.subtract(P[q[1]], P[q[0]]), np.subtract(P[q[2]], P[q[0]])); q = q if fn @ np.array(sg(0), float) > 0 else q[::-1]; I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        ks3 = ('X' if sx > 0 else 'x', 'Y' if sy > 0 else 'y', 'Z' if sz > 0 else 'z')
                        if any(k in skip for k in ks3): continue
                        q = [vid[(k, (sx, sy, sz))] for k in ks3]; fn = np.cross(np.subtract(P[q[1]], P[q[0]]), np.subtract(P[q[2]], P[q[0]])); I.append(tuple(q if fn @ np.array([sx, sy, sz]) > 0 else q[::-1]))
        s.tri(P, N, T, I, mat, c, rough, flag, None if mul is None else np.full(len(P), mul), g)

    def tube(s, path, r, mat, c=None, seg=8, cap=True, rough=1.0, grp=None, closed=False, us=1.0, flag=0, mul=None, up=None, dens=None, sq=0):
        """swept round section; r scalar or per point. parallel-transport frame"""
        p = np.asarray(path, float); n = len(p); r = np.broadcast_to(np.asarray(r, float), n); t = np.gradient(p, axis=0)
        if closed: t[0] = t[-1] = p[1] - p[-2]
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); a = np.array(up if up is not None else ((0, 0, 1.) if abs(t[0][2]) < .9 else (1., 0, 0))); e = np.cross(a, t[0]); e /= np.linalg.norm(e); E = [e]
        for i in range(1, n):
            e = E[-1] - t[i] * (E[-1] @ t[i]); E.append(e / max(np.linalg.norm(e), 1e-9))
        E = np.array(E); F = np.cross(t, E); th = np.linspace(0, 2 * np.pi, seg + 1); cs, sn = np.cos(th), np.sin(th)
        if sq: k = (np.abs(cs) ** sq + np.abs(sn) ** sq) ** (-1 / sq); csr, snr = cs * k, sn * k
        else: csr, snr = cs, sn
        P = p[:, None] + r[:, None, None] * (csr[None, :, None] * E[:, None] + snr[None, :, None] * F[:, None]); N = cs[None, :, None] * E[:, None] + sn[None, :, None] * F[:, None]
        dr = np.gradient(r) / np.maximum(np.linalg.norm(np.gradient(p, axis=0), axis=1), 1e-9); N = N - (dr[:, None, None] * t[:, None]); N /= np.linalg.norm(N, axis=2, keepdims=True)
        per = max(1, round(2 * math.pi * float(r.mean()) * us / M[mat]['tile'])) if 2 * math.pi * float(r.mean()) * us / M[mat]['tile'] > .6 else 2 * math.pi * float(r.mean()) * us / M[mat]['tile']
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); T = np.stack([np.broadcast_to(np.linspace(0, per, seg + 1), (n, seg + 1)), np.broadcast_to(L[:, None] * us / M[mat]['tile'], (n, seg + 1))], -1)
        s.patch(P, mat, c, uv=T, N=N, rough=rough, grp=grp, wrapu=True, flag=flag, mul=None if mul is None else np.broadcast_to(np.asarray(mul, float).reshape(n, 1), (n, seg + 1)), dens=dens)
        if cap and not closed:
            for q, sg in ((0, -1), (-1, 1)):
                if r[q] < 1e-4: continue
                k = np.arange(seg); pp = np.concatenate([p[q][None], P[q, :-1]]); nn = np.broadcast_to(t[q] * sg, pp.shape); tt = np.concatenate([[[0, 0]], np.stack([cs[:-1], sn[:-1]], 1) * r[q] / M[mat]['tile'] * us]); I = np.stack([np.zeros(seg, int), 1 + k, 1 + (k + 1) % seg], 1); I = I if sg > 0 else I[:, ::-1]
                s.tri(pp, nn, tt, I, mat, c, rough, flag, None if mul is None else np.full(len(pp), float(np.asarray(mul).reshape(-1)[q])), 'vl' if (grp or s.grp) == 'lm' else grp)

    def lathe(s, prof, mat, c=None, seg=20, rough=1.0, grp=None, us=1.0, uv=None, a0=0, a1=360, flag=0, dens=None, crease=35, two=False, c2=None):
        """profile [(r, z), ...] bottom to top on the outside; sharp corners are split so they shade crisply"""
        pr = np.asarray(prof, float); runs = [[0]]
        for i in range(1, len(pr) - 1):
            runs[-1].append(i); d1, d2 = pr[i] - pr[i - 1], pr[i + 1] - pr[i]; an = math.degrees(math.acos(np.clip(d1 @ d2 / max(np.linalg.norm(d1) * np.linalg.norm(d2), 1e-12), -1, 1)))
            if an > crease: runs.append([i])
        runs[-1].append(len(pr) - 1); th = np.radians(np.linspace(a0, a1, seg + 1)); cs, sn = np.cos(th), np.sin(th); full = abs(a1 - a0 - 360) < 1e-6
        for q in runs:
            p = pr[q]
            if len(p) < 2: continue
            P = np.stack([p[:, :1] * cs, p[:, :1] * sn, np.broadcast_to(p[:, 1:], (len(p), seg + 1))], -1); d = np.gradient(p, axis=0); nr, nz = d[:, 1], -d[:, 0]; l = np.maximum(np.hypot(nr, nz), 1e-9); N = np.stack([(nr / l)[:, None] * cs, (nr / l)[:, None] * sn, np.broadcast_to((nz / l)[:, None], (len(p), seg + 1))], -1)
            s.patch(P, mat, c, N=N, rough=rough, grp=grp, wrapu=full, us=us, uv=uv, flag=flag, dens=dens)

    def ball(s, p, r, mat, c=None, seg=14, rows=9, sq=(1, 1, 1), rel=0, seed=0, **k):
        ph = np.linspace(-np.pi / 2, np.pi / 2, rows); th = np.linspace(0, 2 * np.pi, seg + 1); d = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.broadcast_to(np.sin(ph)[:, None], (rows, seg + 1))], -1)
        P = np.asarray(p, float) + d * np.asarray(sq, float) * r * (1 + rel * wob(d * r * 1.0, max(r, .02) * .9, seed))[..., None]; s.patch(P, mat, c, wrapu=True, N=None if rel or tuple(sq) != (1, 1, 1) else d, **k)

    def rod(s, a, b, r, mat, c=None, seg=7, **k): s.tube([a, b], r, mat, c, seg=seg, **k)

    def bar(s, a, b, w, h, mat, c=None, up=(0, 0, 1), r=.002, **k):
        """square section from a to b; w across, h along 'up'"""
        a = np.asarray(a, float); b = np.asarray(b, float); d = b - a; L = np.linalg.norm(d); x = d / L; up = np.asarray(up, float); y = np.cross(up, x)
        if np.linalg.norm(y) < 1e-6: y = np.cross((0, 1., 0), x)
        y /= np.linalg.norm(y); z = np.cross(x, y)
        with s.at((a + b) / 2, R=np.stack([x, y, z], 1)): s.box((-L / 2, -w / 2, -h / 2), (L / 2, w / 2, h / 2), mat, c, r=r, **k)

    # ---- collision (world space)
    def cbox(s, a, b, room=None):
        a = np.asarray(a, float); b = np.asarray(b, float); c = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ s.R.T + s.t; c = c if s.warpf is None else s.warpf(c, c)[0]; s.col.append(c)

    def cquad(s, q): s.ramps.append(np.asarray(q, float) @ s.R.T + s.t)

    # ---- packing
    def pack(s, A=2048, pad=2, scale=None):
        """shelf packing of all charts; returns the texel scale that fits"""
        ch = np.array(s.charts, float); k = scale or 1.0
        while True:
            wh = np.maximum(np.ceil(ch * k), 2).astype(int) + 1; big = wh.max(1) > A - 2 * pad; assert not big.any(), 'chart too large'
            sw = wh[:, 1] > wh[:, 0]; w = np.where(sw, wh[:, 1], wh[:, 0]) + 2 * pad; h = np.where(sw, wh[:, 0], wh[:, 1]) + 2 * pad; od = np.lexsort((-w, -h)); sky = [(0, 0, A)]; pos = np.zeros((len(ch), 2), int); ok = True
            for i in od:
                best = None
                for q in range(len(sky)):
                    x = sky[q][0]
                    if x + w[i] > A: break
                    y = 0; wl = w[i]; r = q
                    while wl > 0: y = max(y, sky[r][1]); wl -= sky[r][2]; r += 1
                    if y + h[i] <= A and (best is None or (y, x) < best[:2]): best = (y, x, q)
                if best is None: ok = False; break
                y, x, q = best; pos[i] = x, y; new = [(x, y + h[i], w[i])]; x1 = x + w[i]; rest = []
                for (a, b, c) in sky[q:]:
                    if a + c <= x1: continue
                    if a < x1: rest.append((x1, b, a + c - x1))
                    else: rest.append((a, b, c))
                sky = sky[:q] + new + rest; m = [sky[0]]
                for e in sky[1:]:
                    if e[1] == m[-1][1]: m[-1] = (m[-1][0], m[-1][1], m[-1][2] + e[2])
                    else: m.append(e)
                sky = m
            if ok: break
            k *= .97
        s.place = dict(pos=pos + pad, wh=wh, sw=sw, k=k, A=A, use=float((wh.prod(1)).sum() / A / A)); return k

    def uv2(s, L):
        out = np.zeros((len(L), 2), np.float32); m = L[:, 0] >= 0; c = L[m, 0].astype(int); pl = s.place; a, b = L[m, 1], L[m, 2]; sw = pl['sw'][c]; u = np.where(sw, b, a); v = np.where(sw, a, b); wh = np.where(sw[:, None], pl['wh'][c][:, ::-1], pl['wh'][c]); out[m] = (pl['pos'][c] + .5 + np.stack([u, v], 1) * (wh - 1)) / pl['A']; return out
