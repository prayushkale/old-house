"""Everything outside the walls: ground, apron, lane, road, trees, neighbours."""
from back import *
from mb import Face
from props import table, wad

GD = 'garden'
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def T(x, y):
    """ground height"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = np.stack([x, y, 0 * x], -1); h = -.36 + .035 * wob(q, 2.4, 1) + .014 * wob(q, .6, 2)
    lane = .055 + .012 * wob(q, .9, 3) - .10 * ss(-.4, -2.6, y) + .28 * ss(4.6, 6.2, y) + .17 * ss(7.3, 8.8, x) * ss(4.9, 5.7, y) + (.16 + .18 * ss(10.8, 12.3, x)) * ss(6.35, 6.85, y) * ss(9.7, 10.1, x); e = ss(5.55, 6.1, x) * ss(-3.6, -1.6, y); h = h + (lane - h) * e                                  # lane beside the garage, on along the annex
    bank = ss(7.35, 8.3, x) * ss(-2.5, 0, y) * (1 - ss(4.6, 5.3, y)); h = h + bank * (.10 + .06 * wob(q, 1.3, 7))
    near = ss(-12.8, -10.0, x) * (1 - ss(-4.6, -3.7, x)) * ss(-3.6, -1.2, y) * (1 - ss(6.8, 8.6, y)); h = h + (-.045 + .022 * wob(q, .8, 11) - h) * near                              # the garden lies level with the shed floor
    under = ss(-9.0, -8.4, x) * ss(-.9, -.2, y) * (1 - ss(5.5, 5.9, x)); under = np.maximum(under, np.maximum(ss(5.9, 6.1, x) * (1 - ss(8.5, 8.7, x)) * ss(6.27, 6.45, y), ss(8.5, 8.7, x) * (1 - ss(15.2, 15.6, x)) * ss(6.98, 7.22, y))); h = h - .5 * under
    r = ss(-10.2, -11.7, y) * (1 - ss(-15.7, -16.6, y)); h = h * (1 - r) + r * (-.20 - .05 * np.abs((y + 13.7) / 2) ** 2)                                                 # road bed
    f = ss(-15.7, -17.5, y); return h * (1 - f) + f * (-.55 + .10 * wob(q, 5, 4))


SOIL = []


def ground(b, x0, x1, y0, y1, d, mat, c, room, dz=0.0, alpha=None, grp='lm', dens=8, cut=None, us=1.0, shade=None, uo=(0, 0), flag=0):
    gx, gy = lines(x0, x1, d), lines(y0, y1, d); X_, Y_ = np.meshgrid(gx, gy); P = np.stack([X_, Y_, T(X_, Y_) + dz], -1); e = .05; N = np.stack([T(X_ - e, Y_) - T(X_ + e, Y_), T(X_, Y_ - e) - T(X_, Y_ + e), 0 * X_ + 2 * e], -1); N /= np.linalg.norm(N, axis=2, keepdims=True)
    q = np.stack([X_, Y_, 0 * X_], -1); m = np.clip(1 + .10 * wob(q, 2.1, 5) + .05 * wob(q, .5, 6), .5, 1.4)[..., None] * np.ones(3) if shade is None else shade(q); mask = None; cx, cy = (gx[1:] + gx[:-1]) / 2, (gy[1:] + gy[:-1]) / 2; CX, CY = np.meshgrid(cx, cy)
    if cut is not None: mask = ~cut(CX, CY)
    a = 1.0
    if alpha is not None: a = np.clip(alpha(X_, Y_), 0, 1); k = np.maximum.reduce([a[:-1, :-1], a[1:, :-1], a[:-1, 1:], a[1:, 1:]]) > .01; mask = k if mask is None else mask & k
    if mask is not None and not mask.any(): return None
    with b.ctx(room=room):
        if alpha is None:
            cid = b.patch(P, mat, c, N=N, dens=dens, grp=grp, mask=mask, mul=m, us=us, uo=uo)
            if grp == 'lm': SOIL.append((x0, x1, y0, y1, cid))
            return cid
        g = next(g for g in SOIL if g[0] - .01 <= x0 and g[1] + .01 >= x1 and g[2] - .01 <= y0 and g[3] + .01 >= y1)      # lit by the soil underneath
        b.patch(P, mat, c, N=N, grp='dc', mask=mask, mul=m, alpha=a, us=us, uo=uo, flag=6, chart=(g[4], np.stack([(X_ - g[0]) / (g[1] - g[0]), (Y_ - g[2]) / (g[3] - g[2])], -1)))


# ------------------------------------------------------------------------------------------------ plants
def indoors(p):
    """points inside the buildings or under their eaves"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; bx = lambda x0, x1, y0, y1, h: (x > x0) & (x < x1) & (y > y0) & (y < y1) & (z < h)
    return bx(-4.7, 3.6, -.85, 9.1, 3.5) | bx(-4.5, 3.5, -.5, 9.0, 6.5) | bx(3.4, 5.75, -.70, 4.0, 2.65) | bx(2.4, 3.6, -1.0, .1, 2.6) | bx(-9.65, -3.8, -.95, 6.2, 2.75) | bx(-8.7, -4.3, 6, 8.9, 3.3) | bx(3.2, 6.35, 3.4, 8.7, 3.9) | bx(5.8, 9, 6.2, 8.8, 2.75) | bx(8.6, 15.5, 6.3, 13.4, 4.1) | bx(2.30, 4.35, -4.20, -3.10, .72)     # last: nothing hides the red cloth from the path


WAY = [np.array(q, float) for q in ([(3.3, -12), (3.5, -9.3), (4.1, -7), (4.3, -5), (4.45, -3), (4.6, -2.2), (3.5, -1.5), (2.6, -1.35), (1.6, -.8), (0, -1.0), (-.9, -1.4), (-.35, -2.45), (-.6, -1.2), (-2.3, -1.3), (-4.5, -.8), (-6.2, .2)], [(4.7, -2.9), (5.9, -.9), (6.4, 2.3), (6.6, 4.3), (7.05, 5.2), (7.8, 5.8), (9.2, 6.05), (14.4, 6.0)])]


def onway(p, r=.85):
    """points at head height close to the path"""
    d = np.full(len(p), 9.0)
    for q in WAY:
        for a, e in zip(q[:-1], q[1:]): t = np.clip(((p[:, :2] - a) @ (e - a)) / ((e - a) @ (e - a)), 0, 1); d = np.minimum(d, np.linalg.norm(p[:, :2] - a - t[:, None] * (e - a), axis=1))
    return (d < r) & (p[:, 2] < 2.35 + .4 * ss(5.0, 6.0, p[:, 1]) * ss(5.5, 6.5, p[:, 0]))


LC = dict(leafA=(.37, .385, .31), leafB=(.375, .385, .30), leafM=(1.28, 1.14, 1.18), leafR=(.69, .69, .66))        # waxy leaves seen in full sun


class Leaves:
    """collects leaf cards and writes them as one mesh"""
    def __init__(s): s.q = []

    def add(s, P, D, size, page, cen, cell=(0, 0, 1, 1), bend=.25, w=.95, seed=0, tint=(.8, 1.2), sway=(.3, 1), hue=.06, up=.25, face=None, free=False, col=(1, 1, 1), flat=False):
        """P base points (n,3), D directions (n,3), size (n,)"""
        r = np.random.default_rng(seed); D = D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); size = np.broadcast_to(np.asarray(size, float), len(P)); ok = np.full(len(P), free) | ~(indoors(P) | indoors(P + D * size[:, None]) | indoors(P + D * size[:, None] * .5) | (onway(P) | onway(P + D * size[:, None] * .7) if size.max() > .3 and page not in ('leafG', 'leafS') else False)); P, D, size = P[ok], D[ok], size[ok]; n = len(P)
        if not n: return
        a = np.where(np.abs(D[:, 2:]) < .95, [[0, 0, 1.]], [[1., 0, 0]]); S0 = np.cross(D, a); S0 /= np.linalg.norm(S0, axis=1, keepdims=True); U0 = np.cross(S0, D); t = r.uniform(-1.1, 1.1, n)[:, None] if face is None else np.full((n, 1), face); S_ = S0 * np.cos(t) + U0 * np.sin(t); Nn = np.cross(S_, D); fl = Nn[:, 2] < 0; S_[fl] *= -1; Nn[fl] *= -1
        size = np.broadcast_to(np.asarray(size, float), n)[:, None]; P3, N3, T3 = [], [], []; be = bend * (.6 + .8 * r.random((n, 1)))
        for v in (0, 1.0) if flat else (0, .5, 1.0):
            c = P + D * size * v + np.array([0, 0, -1.]) * size * be * v * v
            for u in (-.5, .5): P3.append(c + S_ * size * w * u - Nn * size * .10 * (abs(u) * 2) * v); T3.append(np.tile([cell[0] + (cell[2] - cell[0]) * (u + .5), cell[3] - (cell[3] - cell[1]) * v], (n, 1)))
        o = P + D * size * .5 - np.asarray(cen, float); o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6); N_ = o * .75 + Nn * .45 + np.array([0, 0, up]); N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
        m = len(P3); k = np.arange(n)[:, None] + n * (np.array([[0, 1, 3, 0, 3, 2]]) if flat else np.array([[0, 1, 3, 0, 3, 2, 2, 3, 5, 2, 5, 4]])); c = r.uniform(*tint, (n, 1)) * (1 + r.normal(0, hue, (n, 3)) * [1.2, .5, .8]) * np.array(col) * np.array(LC.get(page, (1, 1, 1))); s.q.append((page, np.concatenate(P3), np.tile(N_, (m, 1)), np.concatenate(T3), k.reshape(-1, 3), np.tile(np.clip(c, .05, 1.98), (m, 1)), np.repeat(np.linspace(sway[0], sway[1], m // 2), 2 * n)))

    def emit(s, b, rough=.75, flag=3):
        for pg, P, N, T_, I, C, A in s.q: b.tri(P, N, T_, I, pg, 1.0, rough=rough, flag=flag, mul=C, grp='ds', alpha=A)
        s.q = []


def tree(b, x, y, H, S, page, seed, stems=3, r0=.06, card=.5, n=380, bark='7d6f5e', lev=3, droop=.35, clear=.2, tint=(.8, 1.2), page2=None, mix=.0, bend=.3, lean=.35, gnarl=.16, up=.25, col=True, base=None, tw=.85, fill=0, fpage=None, ft=(.34, .58), fr=(.25, .80), fs=.30, low=0, bmat='bark2'):
    r = np.random.default_rng(seed); z0 = float(T(x, y)) - .06 if base is None else base; cen = np.array([x, y, z0 + H * (.5 + clear * .35)]); tips = []; ax = np.array([S * .5, S * .5, H * .5])

    def br(p, d, L, rad, l):
        m = (5, 4, 3, 3, 2)[min(l, 4)]; Q = [p]; dd = [d]
        for i in range(m):
            d = unit(d + r.normal(0, gnarl, 3) + np.array([0, 0, .05 if l < 2 else -.03])); p = p + d * L / m; e = (p - cen) / ax
            if np.linalg.norm(e) > 1: d = unit(d - .5 * e / np.linalg.norm(e))
            Q.append(p); dd.append(d)
        if (l < 2 or r.random() < (.9 if l == 2 else .38)) and not (rad < .022 and onway(np.array(Q), .5).any()): b.tube(Q, np.linspace(rad, rad * .66, m + 1), bmat, bark, seg=(8, 5, 4, 3, 3)[min(l, 4)] + (3 if rad > .1 else 0), cap=False, us=1.2, grp='vl', mul=np.linspace(1, .9, m + 1))
        if l >= lev - 1: tips.append((np.array(Q), np.array(dd)))
        if l == lev: return
        k = int(r.integers(2, 4)) if l else 3
        for i in range(k + (1 if l < 2 else 1)):
            j = m if i < k else int(r.integers(2, m)); a = r.uniform(.4, .85) if i or l == 0 else r.uniform(.1, .4); ph = i * 2.4 + r.random() * 1.2; w = unit(np.cross(dd[j], [.3, .2, 1])); v = np.cross(dd[j], w); br(Q[j], unit(dd[j] * math.cos(a) + (w * math.cos(ph) + v * math.sin(ph)) * math.sin(a)), L * r.uniform(.62, .84), rad * .62, l + 1)
    h1 = H * (.20 + clear * .5)
    for i in range(stems): a = i * 6.283 / stems + r.random() * 1.2; q = lean * r.uniform(.5, 1.2) if stems > 1 else lean * .25; br(np.array([x + .10 * math.cos(a) * (stems > 1), y + .10 * math.sin(a) * (stems > 1), z0]), unit([math.cos(a) * q, math.sin(a) * q, 1]), h1, r0 * r.uniform(.8, 1.1), 0)
    P, D = [], []; w = np.array([len(t[0]) for t in tips], float); per = np.maximum(1, np.round(n * w / w.sum())).astype(int)
    for (Q, dd), k in zip(tips, per):
        t = r.uniform(.15, 1, k) * (len(Q) - 1); i = np.minimum(t.astype(int), len(Q) - 2); f = (t - i)[:, None]; p = Q[i] * (1 - f) + Q[i + 1] * f; d = dd[i] * .55 + r.normal(0, .55, (k, 3)); o = p - cen; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), .1); P.append(p); D.append(d + o * .55 + np.array([0, 0, -droop]))
    P, D = np.concatenate(P), np.concatenate(D); L = Leaves()
    if low: k = P[:, 2] > z0 + low + r.uniform(0, .5, len(P)); P, D = P[k], D[k]; D[:, 2] = np.where(P[:, 2] < z0 + low + card, np.maximum(D[:, 2], -.25), D[:, 2])
    s = card * r.uniform(.72, 1.22, len(P)); q = r.random(len(P)) < mix if page2 else np.zeros(len(P), bool)
    hf = r.random(len(P)) < .55
    for i, (pg, m) in enumerate(((page, ~q), (page2, q))):
        k = m & (hf if pg in ('leafA', 'leafB', 'leafM', 'leafW', 'leafR') else False)
        if (m & ~k).any(): L.add(P[m & ~k], D[m & ~k], s[m & ~k], pg, cen, seed=seed + i, tint=tint, bend=bend, up=up, w=tw)
        if k.any(): L.add(P[k], D[k], s[k] * .58, pg, cen, seed=seed + i + 7, tint=tint, bend=bend, up=up, w=tw * 1.43, cell=(.12, 0, .95, .58))
    if fill:                                                                               # shaded boughs inside the crown
        m = fill * 3; d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); k = r.uniform(*fr, (m, 1)); q = cen + d * k * ax * [1.05, 1.05, .92]; g = q[:, 2] > z0 + H * .16 * (1 + clear); q, d = q[g], d[g]; z_ = S * fs * .72 * r.uniform(.8, 1.3, len(q))
        L.add(q - d * z_[:, None] * .5, d * .7 + r.normal(0, .5, (len(q), 3)) + np.array([0, 0, .1]), z_, fpage or page, cen, seed=seed + 5, tint=ft, bend=.25, up=up, w=1.0, sway=(.1, .3))
    L.emit(b)
    if col: b.cbox((x - r0 * 1.6 - (.08 if stems > 1 else 0), y - r0 * 1.6 - (.08 if stems > 1 else 0), z0), (x + r0 * 1.6 + (.08 if stems > 1 else 0), y + r0 * 1.6 + (.08 if stems > 1 else 0), 2.2))


def roots(b, x, y, r, n, seed, c='6a5646'):
    """knotty roots running out from the foot of an old tree"""
    q = np.random.default_rng(seed)
    for i in range(n):
        a = i * 6.283 / n + q.uniform(-.25, .25); L = q.uniform(.55, 1.25); w = q.normal(0, .35); t = np.array([0, .16, .38, .68, 1.0]); d = r * .7 + L * t; p = np.stack([x + d * np.cos(a + w * t), y + d * np.sin(a + w * t)], 1); z = np.array([.42, .15, .035, .005, -.05]) * q.uniform(.7, 1.15); b.tube([(u, v, float(T(u, v)) + h) for (u, v), h in zip(p, z)], np.array([.075, .062, .044, .028, .012]) * q.uniform(.75, 1.2), 'bark2', c, seg=7, us=1.3, grp='vl', cap=False)


def grove(L, x, y, H, S, seed, cells=(0, 3), n=18, k=(.34, .52), tint=(.8, 1.2), z0=None, whole=2, face=None, col=(1, 1, 1)):
    """tree seen from some way off: upright pictures of leafy boughs on an egg-shaped crown, around one or two pictures of the whole tree"""
    r = np.random.default_rng(seed); z0 = float(T(x, y)) if z0 is None else z0; C4 = ((0, 0, .5, .5), (.5, 0, 1, .5), (0, .5, .5, 1), (.5, .5, 1, 1)); B = []; a0 = r.uniform(0, math.pi) if face is None else face; c = np.array([x, y, z0 + H * .54])
    for i in range(whole): B.append(((x + r.normal(0, .04) * S, y + r.normal(0, .04) * S, z0 - .03 * H), H * r.uniform(.95, 1.05), S * r.uniform(1.0, 1.15), a0 + (i * math.pi / whole if face is None else (-.42, .42)[i % 2]), cells[i % len(cells)], r.uniform(*tint) * .86))
    for i in range(n):
        d = r.normal(size=3) * [1, 1, .85]; d /= np.linalg.norm(d); d[2] = -d[2] if d[2] < -.6 else d[2]; p = c + d * np.array([S * .5, S * .5, H * .43]) * r.uniform(.42, .84); h = S * r.uniform(*k); B.append((p - [0, 0, h * .5], h, h * r.uniform(.95, 1.3), math.atan2(d[1], d[0]) + r.normal(0, .5), cells[r.integers(len(cells))], r.uniform(*tint) * (.86 + .22 * d[2])))
    P, N_, T_, C = [], [], [], []
    for (p, h, w, a, cl, t) in B:
      for a, w in ((a, w), (a + 1.45, w * .85)):
        s = np.array([-math.sin(a), math.cos(a), 0]); o = np.array([math.cos(a), math.sin(a), 0]); q = C4[cl]; m = r.random() < .5; e = .004; tl = r.normal(0, .12)
        for u in (0, 1):
            for v in (0, 1): V = np.array(p) + s * (u - .5) * w + Z * v * h + o * tl * v * h; nn = V - c; nn = nn / max(np.linalg.norm(nn), .1) * .8 + o * .25 + Z * .45; P.append(V); N_.append(nn / np.linalg.norm(nn)); uu = 1 - u if m else u; T_.append((q[0] + e + (q[2] - q[0] - 2 * e) * uu, q[3] - e - (q[3] - q[1] - 2 * e) * v)); C.append(np.array(col) * (.97, 1.02, .92) * 1.10 * t * (1 + r.normal(0, .015, 3)))
    i = np.arange(len(P) // 4)[:, None] * 4; I = np.concatenate([i + [0, 2, 3], i + [0, 3, 1]]); L.q.append(('leafH', np.array(P), np.array(N_), np.array(T_), I, np.clip(np.array(C), .05, 1.9), np.tile([.05, .45], len(P) // 2)))


def almond(b, x, y, H, zf, seed):
    """Indian almond: a bare fork high above the bushes, limbs like an umbrella, big leaves in rosettes at their ends"""
    r = np.random.default_rng(seed); z0 = float(T(x, y)); bk = '5a4e43'; cen = np.array([x, y, zf + 1.0]); P, D = [], []
    b.tube([(x, y, z0 - .2), (x + .1, y, z0 + .35 * zf), (x - .06, y + .05, z0 + .7 * zf), (x, y, zf)], [.20, .17, .14, .11], 'bark2', bk, seg=9, cap=False, grp='vl', us=1.2)

    def limb(p, d, L, rad, l):
        m = 4; Q = [np.array(p, float)]
        for i in range(m): d = unit(d + r.normal(0, .10, 3) + np.array([0, 0, .03 - .05 * l])); Q.append(Q[-1] + d * L / m)
        b.tube(Q, np.linspace(rad, rad * .55, m + 1), 'bark2', bk, seg=(7, 5, 4, 3)[l], cap=False, grp='vl', us=1.2)
        if l < 2:
            for i in range(4 if l == 0 else 3): j = 2 + i % 3 if l == 0 else 1 + i % 3 + (i == 2); j = min(j, m); s = (-1) ** i; a = r.uniform(.45, .8) * s; e = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), d[2] * .7]); limb(Q[j], unit(e), L * r.uniform(.45, .62), rad * .5, l + 1)
        if l:
            for q in ((Q[-1], 10), (Q[-1] * .6 + Q[-2] * .4, 7), (Q[-2], 8), (Q[-3], 5)):
                for i in range(q[1] - 1): a = i * 6.283 / (q[1] - 1) + r.random(); P.append(q[0] + r.normal(0, .05, 3)); D.append([math.cos(a), math.sin(a), r.uniform(-.45, .75)])
    for i in range(11): a = i * 6.283 / 11 * 2 + r.normal(0, .16); el = (.22, .62, .95)[i % 3] + r.uniform(-.10, .10); limb((x, y, zf - .1 - .25 * (i % 3 == 0)), unit([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]), r.uniform(.9, 1.15) * (4.3, 3.7, 3.0)[i % 3] * (H - zf) / 3, .060, 0)
    for i in range(3): a = (.5, 2.9, -1.2)[i]; limb((x, y, zf - .5 - .3 * i), unit([math.cos(a), math.sin(a), .20]), r.uniform(2.6, 3.4), .05, 0)
    L = Leaves(); P, D = np.array(P), np.array(D); n = len(P); L.add(P, D, .29 * r.uniform(.70, 1.30, n), 'leafW', cen, seed=seed, tint=(.32, .76), flat=True, bend=.12, w=.72, up=.35, cell=(.22, .02, .78, .72), hue=.10); L.emit(b); tree(b, x + .5, y - .6, 7.4, 4.8, 'leafW', seed + 1, stems=3, r0=.06, card=.86, n=330, clear=.1, bark=bk, tint=(.62, 1.15), fill=16, ft=(.4, .7), fs=.26, col=False); b.cbox((x - .25, y - .25, z0), (x + .25, y + .25, 2.2))


def blob(b, L, x, y, H, S, page, seed, n=80, card=1.2, z0=None, tint=(.7, 1.1), low=.05, flat=False):
    """distant tree: cards on a lumpy ball"""
    r = np.random.default_rng(seed); z0 = float(T(x, y)) if z0 is None else z0; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = d[:, 2] * .9 + .05; k = r.uniform(.55, 1.0, (n, 1)); c = np.array([x, y, z0 + H * (.5 + low * .5)]); P = c + d * k * np.array([S * .5, S * .5, H * (.5 - low * .5)]) * (1 + .22 * wob(d, .8, seed))[:, None]; L.add(P - d * card * .4, d + r.normal(0, .5, (n, 3)) + np.array([0, 0, .15]), card * r.uniform(.8, 1.4, n), page, c, seed=seed, tint=tint, bend=.2, sway=(.2, .5), up=.35, flat=flat)


def litter(b, n, f, seed, room, L=(.08, .15), kinds=(0, 1, 2), p=(.5, .42, .08), z=None, lift=.004, tone=1.0):
    """fallen leaves; f(r, n) -> x, y; kinds are rows of the single-leaf page, tone darkens or tints them"""
    r = np.random.default_rng(seed); x, y = f(r, n); n = len(x); zz = (T(x, y) if z is None else z(x, y)) + lift; a = r.uniform(0, 6.283, n); l = r.uniform(*L, n); w = l * .46; rw = r.choice(kinds, n, p=p); cl = r.integers(0, 4, n); tl = r.normal(0, .30, n); cu = l * r.uniform(.04, .38, n); c, s = np.cos(a), np.sin(a); P, T_ = [], []; e = .008
    for i, u in enumerate((-.5, 0, .5)):
        for v in (-.5, .5): px, py = u * l, v * w; P.append(np.stack([x + px * c - py * s, y + px * s + py * c, zz + (cu if i != 1 else 0) * 1.0 + v * w * tl + (0 if i != 1 else cu * .1)], 1)); T_.append(np.stack([(cl + e + (u + .5) * (1 - 2 * e)) / 4, (rw + .5 - v * .40) / 4], 1))
    N = np.stack([-tl * -s, -tl * c, np.ones(n)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); k = np.arange(n)[:, None] + n * np.array([[0, 2, 3, 0, 3, 1, 2, 4, 5, 2, 5, 3]]); C = r.uniform(.7, 1.25, (n, 1)) * np.ones(3) * tone
    with b.ctx(room=room): b.tri(np.concatenate(P), np.tile(N, (6, 1)), np.concatenate(T_), k.reshape(-1, 3), 'leafS', 1.0, rough=.9, mul=np.tile(C, (6, 1)), grp='ds')


def tufts(b, n, f, seed, room, size=(.18, .42), cells=(0, 1), tint=(.7, 1.15), col=(1, 1, 1)):
    r = np.random.default_rng(seed); x, y = f(r, n); n = len(x); L = Leaves(); C = [(0, 0, .5, .5), (.5, 0, 1, .5), (0, .5, .5, 1), (.5, .5, 1, 1)]
    for c in cells:
        q = r.integers(0, len(cells), n) == cells.index(c); m = q.sum()
        if not m: continue
        for k in range(2): a = r.uniform(0, 6.28, m); p = np.stack([x[q], y[q], T(x[q], y[q]) - .015], 1); L.add(p, np.stack([.12 * np.cos(a), .12 * np.sin(a), np.ones(m)], 1), r.uniform(*size, m), 'leafG', (0, 0, -30), cell=C[c], bend=.05, w=1.0, seed=seed + k + c * 7, tint=tint, sway=(0, .6), face=None, up=1.2, col=col)
    with b.ctx(room=room): L.emit(b, .95)


def bigleaf(b, base, d, L, W, page, cell, seed=0, droop=.5, c=1.0, cup=.10, joint=.80, stem=None, sr=.012, sc='7f9a4e', n=6):
    """one large leaf modelled as a curved patch hanging from its stalk; d = heading in the plan"""
    d = np.asarray(d, float); d = np.append(d[:2], 0); d /= np.linalg.norm(d); s = np.array([-d[1], d[0], 0.]) * -1; u = np.linspace(-.5, .5, n); v = np.linspace(0, 1, n); U, V = np.meshgrid(u, v); t = V - (1 - joint); ang = droop * (.35 + 1.0 * np.clip(t, -.3, 1)); r_ = t * L; P = np.asarray(base, float) + (r_ * np.cos(ang))[..., None] * d - (r_ * np.sin(ang))[..., None] * Z + (U * W)[..., None] * s + ((np.abs(U) * 2) ** 1.6 * cup * W - .02 * W * np.sin(U * 26))[..., None] * Z
    T_ = np.stack([cell[0] + (cell[2] - cell[0]) * (U + .5), cell[3] - (cell[3] - cell[1]) * V], -1); b.patch(P, page, c, uv=T_, grp='ds', flag=3, rough=.55, alpha=.25 + .3 * V)
    if stem is not None: a = np.asarray(stem, float); e = np.asarray(base, float); m = (a + e) / 2 + np.array([0, 0, .10 * L]); q = np.linspace(0, 1, 7)[:, None]; b.tube(a * (1 - q) ** 2 + 2 * m * q * (1 - q) + e * q * q, np.linspace(sr * 1.7, sr * .7, 7), 'plain', sc, seg=6, grp='vl', cap=False)


# ------------------------------------------------------------------------------------------------ masonry on the ground
l2s_ = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)


def pad(b, x0, x1, y0, y1, zf, mat, c, seed, free='xXyY', d=.065, us=1.4, tone=lambda P: 1.0, dens=None):
    """old cement laid on the ground: worn edges on the free sides, zf(x, y) its height"""
    X_, Y_ = np.meshgrid(lines(x0, x1, d), lines(y0, y1, d)); e = np.full(X_.shape, 9.0)
    for k, q in (('x', X_ - x0), ('X', x1 - X_), ('y', Y_ - y0), ('Y', y1 - Y_)): e = np.minimum(e, q if k in free else 9)
    q = np.stack([X_, Y_, 0 * X_], -1); w = wob(q, .30, seed); w2 = wob(q, .09, seed + 1); s = np.clip(1 - e / .16, 0, 1); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; X2 = X_ - np.sign(X_ - cx) * .05 * (.5 + .5 * w) * s * ('X' in free) * (X_ > cx) - np.sign(X_ - cx) * .05 * (.5 + .5 * w) * s * ('x' in free) * (X_ <= cx); Y2 = Y_ - np.sign(Y_ - cy) * .05 * (.5 + .5 * w) * s * np.where(Y_ > cy, 'Y' in free, 'y' in free)
    z = zf(X_, Y_) + .006 * w + .004 * w2 - .018 * np.clip(1 - e / .10, 0, 1) ** 2; z = np.where(e < .5 * d, T(X2, Y2) - .10, z)
    with b.ctx(dens=dens or b.dens): return b.patch(np.stack([X2, Y2, z], -1), mat, c, us=us, mul=np.clip(1 + .10 * w + .08 * w2 - .22 * np.clip(1 - e / .05, 0, 1), .4, 1.5)[..., None] * np.ones(3) * tone(q))


def hard(b):
    """raised cement apron, edge of the shed floor, paving and kerbs of the lane"""
    ox = np.array([-4.0, -1.0, 1.2, 2.4, 6.05]); oy = np.array([-1.0, -1.22, -1.38, -1.80, -1.95]); s = lines(-3.9, 6.02, .26, [2.48, 3.52, 5.64]); yo = np.interp(s, ox, oy) + .025 * wob(np.stack([s, 0 * s, 0 * s], 1), .5, 3); t = np.array([0, .10, .3, .55, .8, .97, 1.0]); X_, V = np.meshgrid(s, t); Y_ = yo * (1 - V) + 0 * V; q = np.stack([X_, Y_, 0 * X_], -1); Zz = .010 * wob(q, .9, 4) - .018 * (V < .05)
    sh = np.clip(1 + .12 * wob(q, .8, 7) + .06 * wob(q, .25, 2) - .18 * np.exp(-np.abs(Y_) / .12), .45, 1.3)[..., None] * np.ones(3)
    with b.ctx(room=FR, dens=30):
        F['apron'] = Face(cid=b.patch(np.stack([X_, Y_, Zz], -1), 'crackcon', '877c6c', mul=sh * np.array([1.0, .97, .92]))); lo = np.stack([s, yo - .035 - .02 * np.abs(wob(np.stack([s, 0 * s, 0 * s], 1), .3, 5)), 0 * s - .55], 1); hi = np.stack([s, yo, Zz[0]], 1); md = hi * .5 + lo * .5 + np.stack([0 * s, .015 * wob(np.stack([s, 0 * s, 0 * s], 1), .4, 8), 0 * s], 1); b.patch(np.stack([lo, md, hi - [0, .004, .02], hi]), 'crackcon', '6f685d', mul=np.array([.55, .8, 1, 1.1])[:, None, None] * np.ones((4, len(s), 3)))
        b.patch(np.array([[(6.02, yo[-1], -.55), (6.02, .05, -.55)], [(6.02, yo[-1], .0), (6.02, .05, .0)]]), 'crackcon', '7d7568')
        # shed floor edge: broken lip just above the garden
        s = lines(-6.95, -3.9, .24); r1 = .03 * wob(np.stack([s, 0 * s, 0 * s], 1), .35, 9); b.patch(np.stack([np.stack([s, -.59 + r1, 0 * s - .3], 1), np.stack([s, -.57 + r1 * .8, 0 * s - .03], 1), np.stack([s, -.545 + 0 * s, .004 + 0 * s], 1)]), 'crackcon', '827a6d')
    for x0, x1, y0 in ((-4.0, -1.0, -1.1), (-1.0, 1.2, -1.3), (1.2, 2.4, -1.6), (2.4, 6.04, -1.88)): b.cbox((x0, y0, -.6), (x1, 0, .0))
    b.cbox((-4.0, -.6, -.6), (-3.8, 0.1, 0))
    r = np.random.default_rng(4)
    with b.ctx(room=LA):                                                                     # paving slabs, tilted and cracked, beside the garage
        for j in range(8):
            y = -2.35 + j * .62
            for i in range(2):
                x = 6.08 + i * .66; z = float(T(x + .3, y + .3)); w = .63 + r.normal(0, .015)
                with b.at((x + .32, y + .3, z - .015), a=r.normal(0, 1.6), R=rx(r.normal(0, .016)) @ ry(r.normal(0, .016))): b.box((-w / 2, -.29, -.05), (w / 2, .29, .028), 'crackcon', ('82776a', '796e60', '887d70')[r.integers(3)], r=.012, skip='z', dens=14)
        b.cbox((5.64, .3, -.5), (6.12, 3.9, .06))
        for y in np.arange(.4, 2.3, .62): z = float(T(5.85, y)); b.box((5.66, y, z - .1), (5.84, y + .60, z + .07 + r.normal(0, .01)), 'crackcon', '7b7163', r=.02, skip='z', dens=14)
        # mossy block and curb in front of the store, plinth along the low part
        mossblock(b, (6.05, 5.46, .0), (6.47, 5.84, .74), 'c4bea2', '34372a', .40, 1); [b.ball((x, y, .74 + s * .22), s, 'crackcon', c, seg=9, rows=6, sq=(1.3, .9, .34), rel=.3, seed=k) for k, (x, y, s, c) in enumerate(((6.13, 5.56, .062, '9a8f82'), (6.20, 5.66, .050, 'a99c8c'), (6.12, 5.72, .036, '8a8074')))]; b.cbox((6.0, 5.46, -.1), (6.47, 5.84, .74)); b.box((6.05, YL - .025, -.1), (7.40, YL + .01, .86), 'cement', '7b7d76', r=.008, skip='zxY', dens=26); b.box((6.04, 5.84, -.1), (6.075, YL, .86), 'cement', '85827a', r=.008, skip='zxy', dens=26)
        q = np.linspace(0, np.pi, 9); P_ = [np.stack([0 * q + x, 6.03 - .165 * np.cos(q), .62 + .165 * np.sin(q)], 1) for x in (6.53, 6.69)]; P_ = [np.concatenate([[[p[0, 0], p[0, 1], .0]], p, [[p[0, 0], p[-1, 1], .0]]]) for p in P_]                                        # stone slab with a round head leaning by the wall, a kerb, a second block
        with b.ctx(grp='vl'):
            b.patch(np.stack(P_[::-1]), 'crackcon', '66665c', us=1.2); [b.patch(np.stack([np.tile([[P_[k][0, 0], 6.03, .35]], (len(P_[k]), 1)), P_[k]][::(-1 if k == 0 else 1)]), 'crackcon', '6e6d62', us=1.2) for k in (0, 1)]
        b.cbox((6.50, 5.84, -.1), (6.72, YL, .78)); b.box((6.69, 5.81, -.1), (7.24, 5.92, .395), 'crackcon', '8a8474', r=.02, skip='zxX', dens=24); mossblock(b, (7.22, 5.86, .1), (7.54, 6.24, .86), 'a09a86', '2b2e22', .62, 4); b.cbox((7.22, 5.86, -.1), (7.54, YL, .86))
        with b.ctx(grp='vl'): b.bar((6.76, 6.00, .30), (6.80, 6.20, .82), .045, .012, 'oldwood', 'b59a6c', up=(1, 0, 0)); b.tube([(6.61 + .19 * math.sin(q), 6.0 + .05 * math.cos(q), .61 + .23 * math.cos(q)) for q in np.linspace(-1.5, 2.2, 16)], .010, 'plastic', '1b1a18', seg=6); wad(b, (6.31, 5.98, float(T(6.31, 5.98)) - .01), .42, .38, .26, '9c968a', k=3, a=30, mat='hessian'); wad(b, (6.24, 5.80, float(T(6.24, 5.80)) - .01), .30, .24, .13, '8d7466', k=1, a=-40); wad(b, (6.98, 6.04, float(T(6.98, 6.04)) - .01), .30, .15, .06, '3f9a63', k=4, a=10, mat='poly'); wad(b, (6.80, 5.72, float(T(6.80, 5.72)) - .005), .07, .15, .07, '3fa0d8', k=2, a=20, mat='poly'); pipe(b, [(6.06, YL - .02, 2.10), (7.3, YL - .02, 2.02), (8.28, YL - .02, 1.95)], .016, 'plastic', 'b9b3a4'); pipe(b, [(6.06, YL - .03, 2.05), (7.3, YL - .03, 1.97), (8.28, YL - .03, 1.90)], .009, 'plastic', '9a968a')
        # the porch floor runs out into the lane; at the stair foot a lighter patch of cement, stained and full of leaves
        pad(b, 5.665, 6.44, 2.52, 3.47, lambda x, y: .236 - .10 * ss(5.7, 6.5, x), 'cement', '8b7a66', 51, 'Xy', dens=30); b.cbox((5.66, 2.55, -.2), (6.08, 3.47, .215)); b.cbox((6.08, 2.58, -.2), (6.40, 3.47, .165))
        pad(b, 5.80, 6.50, 3.45, 4.04, lambda x, y: .205 - .06 * ss(5.9, 6.5, x), 'crackcon', 'bcae93', 53, 'XyY', us=2.0, dens=34, tone=lambda P: (1 - .42 * np.clip(1.5 * (wob(P, .13, 8) - .30), 0, 1))[..., None] * np.array([1, .98, .93])); b.cbox((5.80, 3.47, -.2), (6.46, 4.0, .17))
        # low brick wall, then fallen bricks along the far side of the lane
        g = grime(.3, .3, var=.14, seed=5); y0, y1 = -2.9, 1.5; top = lambda s: .46 + .06 * math.sin(s * 2.1) - .34 * max(0, (s - 3.4) / 1.0) ** 1.5; n = 19
        gable(b, (7.42, y1, -.28), -Y, y1 - y0, lambda s: top(y1 - y0 - s) + .28, 'brickr', (.66, .60, .55), dens=24, rel=.014, shade=g, n=n); gable(b, (7.66, y0, -.28), Y, y1 - y0, lambda s: top(s) + .28, 'brickr', (.62, .57, .52), dens=18, rel=.014, shade=g, n=n)
        s = np.linspace(0, y1 - y0, n); h = np.array([top(q) for q in s]); b.patch(np.stack([np.stack([7.42 + 0 * s, y0 + s, h], 1)[::-1], np.stack([7.54 + 0 * s, y0 + s, h + .03 + .02 * np.sin(s * 9)], 1)[::-1], np.stack([7.66 + 0 * s, y0 + s, h], 1)[::-1]])[::-1], 'brickr', (.66, .60, .53), dens=20, flip=True); b.patch(np.array([[(7.42, y0, -.4), (7.66, y0, -.4)], [(7.42, y0, h[0]), (7.66, y0, h[0])]]), 'brickr', .9, dens=20); b.cbox((7.42, y0, -.4), (7.66, y1, .5))
        zf = lambda x, y: float(T(x, y)); cols = ((.86, .66, .56), (.80, .74, .69), (.66, .56, .50), (.92, .87, .81))
        with b.ctx(grp='vl'):
            crest = lambda y: 7.42 + .62 * np.clip((np.asarray(y, float) - 4.2) / 1.0, 0, 1) ** 1.6
            hm = lambda x, y: .26 * np.clip(1 - ((np.asarray(x, float) - crest(y)) / .52) ** 2, 0, 1) * np.clip(1 - ((np.asarray(y, float) - 3.25) / 2.05) ** 2, 0, 1) ** .5; zf = lambda x, y: float(T(x, y) + hm(x, y)); mx, my = np.meshgrid(lines(6.80, 8.62, .065), lines(1.10, 5.35, .07)); mp_ = np.stack([mx, my, T(mx, my) + hm(mx, my) + .010 + .016 * wob(np.stack([mx, my, 0 * mx], -1), .22, 6) + .010 * wob(np.stack([mx, my, 0 * mx], -1), .06, 7)], -1); b.patch(mp_, 'stony', (1.05, .98, .88), us=1.5, mul=np.clip(1 + .30 * wob(mp_, .16, 8) + .16 * wob(mp_, .05, 9), .45, 1.5)[..., None] * np.array([1, .97, .92]))
            rubble(b, 210, (6.95, 8.45, 1.3, 5.2), (.010, .038), [('crackcon', 'a89c8c'), ('crackcon', '978a7a'), ('crackcon', 'a07a68'), ('plaster', 'b5a996')], 77, zf=lambda x, y: zf(x, y) + .008, flat=.6)
            bc = [s2l(np.array([int(q[k:k + 2], 16) for k in (0, 2, 4)]) / 255.) for q in ('8f857b', '8b7d71', '857b70', 'a0968a', '8a6e62', '8f796c', '7b736b', '937668', '83695f')]; rb = np.random.default_rng(20)
            def brick_(x, y, lay, a, tl=.10, k=1.0):
                L, w, h = .228 * rb.uniform(.93, 1.03) * k, .108, .072
                with b.at((x, y, zf(x, y) + .030 + .070 * lay), a=a, R=rx(rb.normal(0, tl)) @ ry(rb.normal(0, tl))): b.box((-L / 2, -w / 2, -h / 2), (L / 2, w / 2, h / 2), 'crackcon', '#%02x%02x%02x' % tuple(int(255 * v) for v in np.clip(l2s_(bc[rb.integers(9)] * rb.uniform(1.0, 1.55) * np.array([1.07, 1.0, .91])), 0, 1)), r=.010, us=1.6)
            for row, dx in enumerate((-.36, -.23, -.10, .03, .16, .30)):
                for y in np.arange(1.55 + .1 * (row % 2), 5.05, .238):
                    if rb.random() < (.22, .05, .02, .02, .08, .30)[row]: continue
                    x = float(crest(y)) + dx + rb.normal(0, .022); y_ = y + rb.normal(0, .025); tw = rb.random() < .22; brick_(x, y_, 0, 90 + rb.normal(0, 40 if tw else 9), .16 if tw else .07, .55 if rb.random() < .15 else 1)
                    if 1 <= row <= 4 and rb.random() < .66: brick_(x + rb.normal(0, .04), y_ + rb.normal(0, .06), 1, 90 + rb.normal(0, 30), .15)
                    if row in (2, 3) and rb.random() < .26: brick_(x + rb.normal(0, .05), y_ + rb.normal(0, .06), 2, rb.uniform(0, 180), .22)
            for i in range(26): brick_(rb.uniform(6.82, 7.12) + float(crest(3)) - 7.42, rb.uniform(1.5, 5.0), -.25, rb.uniform(0, 180), .25, rb.choice([.45, .6, 1]))
            rubble(b, 1050, (6.72, 7.9, 1.3, 5.3), (.010, .060), [('crackcon', '9f937f'), ('crackcon', '94705f'), ('crackcon', '8c806b'), ('crackcon', 'aa9d89'), ('crackcon', '7a6e5f'), ('crackcon', '89675a')], seed=3, zf=zf); rubble(b, 60, (5.95, 7.2, 5.6, 6.2), (.008, .03), [('crackcon', '9d9484'), ('crackcon', '9a7a6a')], seed=5, zf=zf)
            b.bar((7.56, 1.35, .47), (7.50, 3.75, .50), .15, .075, 'oldwood', 'b8ab94'); b.bar((7.72, 1.55, .42), (7.64, 3.35, .45), .13, .03, 'oldwood', 'a39277'); b.bar((7.46, 3.30, .44), (7.62, 3.92, .40), .11, .05, 'oldwood', 'c0b49c')
            table(b, (10.05, 2.05, float(T(10.05, 2.05))), 1.0, .5, .74, a=88, tc='b98a42', lc='a87a38')
            b.cbox((7.0, 1.35, -.2), (8.7, 5.2, .55))
        # garden wall on the far side of the lane, in deep shade
        lowwall(b)
    with b.ctx(room=GD, grp='vl'):
        boxwall_ = [(-.10, -2.3, .55, .30), (-5.2, -1.35, .5, .28), (-7.36, .15, .24, .17), (-6.62, -.42, .34, .14), (-7.05, -.40, .36, .12)]
        for k, (x, y, s, h) in enumerate(boxwall_): b.ball((x, y, float(T(x, y)) + h * .32), s / 2, 'crackcon', ('8f867a', '7c746a', '99907f')[k % 3], seg=12, rows=8, sq=(1, .72, h / s), rel=.16, seed=k)


def lowwall(b):
    """kerb of mossy concrete that holds the lane up against the lower garden: a pier of stones and bricks where it begins, a painted beam lying on it"""
    x = lines(8.20, 10.62, .11); q = np.stack([x, 0 * x, 0 * x], 1); yl = 5.46 + .035 * wob(q, .5, 3) + .02 * wob(q, .14, 4); yr = 5.20 + .02 * wob(q, .5, 5); zt = .695 + .012 * wob(q, .6, 6) - .03 * ss(10.0, 10.6, x); m0, m1 = s2l(np.array([.60, .57, .49])), s2l(np.array([.40, .40, .22])); P, M_ = [], []
    for y, z in ((yl + .03, zt - .60), (yl + .02, zt - .16), (yl + .008, zt - .03), (yl - .016, zt - .002), (yl * .67 + yr * .33, zt + .008), (yl * .33 + yr * .67, zt + .004), (yr + .016, zt - .002), (yr, zt - .03), (yr - .01, zt - .70)): P.append(np.stack([x, y, z], 1))
    P = np.array(P); w = wob(P, .16, 7); P = P + np.stack([0 * w, .010 * w, .008 * w], -1); k = np.clip(.42 + .55 * wob(P, .33, 8) + .30 * wob(P, .09, 9), 0, 1)[..., None]; dk = np.array([.55, .80, 1, 1.05, 1.05, 1.0, .9, .7, .4])[:, None, None]; b.patch(P[::-1], 'crackcon', None, mul=((m0 * (1 - k) + m1 * k) / s2l(np.array(.8)) * dk * 1.5)[::-1], dens=26, us=1.4)
    b.cbox((8.20, 5.2, -.2), (10.6, 5.46, .69))
    r = np.random.default_rng(44)
    with b.ctx(grp='vl'):
        for k in range(46):                                                                    # pier: field stones and bricks heaped up in crumbling mortar
            lay = k // 5; z = .12 + .088 * lay + r.normal(0, .010); a = 2 * math.pi * (k % 5) / 5 + lay * .7; px, py = 8.105 + .085 * math.cos(a), 5.34 + .135 * math.sin(a); c_ = ('86685b', '8a7263', '8f877a', '7a7468', 'a39a8b', '6c675c', '9a8f7e')[r.integers(7)]
            with b.at((px, py, z), a=math.degrees(a) + r.normal(0, 14), R=rx(r.normal(0, .12)) @ ry(r.normal(0, .12))): b.ball((0, 0, 0), .088, 'crackcon', c_, seg=9, rows=7, sq=(.72, 1.0, .56), rel=.26, seed=k) if r.random() < .6 else b.box((-.055, -.09, -.036), (.055, .09, .036), 'crackcon', c_, r=.012, us=1.6)
        b.box((8.04, 5.24, .05), (8.17, 5.44, .84), 'mud', '776b5a', r=.02)
        b.bar((8.33, 5.30, .80), (9.66, 5.17, .745), .115, .095, 'metalpaint', '5d2f2a'); b.bar((8.16, 5.318, .808), (8.36, 5.297, .799), .110, .090, 'oldwood', 'b8a393'); b.bar((8.42, 5.24, .845), (8.95, 5.19, .825), .05, .035, 'metalpaint', '6d3a33')
        for x_, y_, a in ((9.02, 5.36, 30), (10.1, 5.22, -12), (10.36, 5.30, 60)): b.ball((x_, y_, .70), .055, 'crackcon', '8b8274', seg=9, rows=6, sq=(1.2, .8, .6), rel=.25, seed=int(a) + 90)
        q = np.linspace(0, 1, 13); U, V = np.meshgrid(q, np.linspace(0, 1, 6)); P = np.stack([8.20 + 1.50 * U, 5.235 - .13 * U - .05 * (1 - V) + .006 * np.sin(40 * U), .04 + (.78 - .05 * U) * V], -1); b.patch(P, 'rustsheet', '50352c', us=1.0, mul=np.clip(1 + .25 * wob(P, .3, 3), .5, 1.4)[..., None] * np.ones(3)); b.patch(P + [0, .01, 0], 'rustsheet', '3c2823', flip=True)
    b.cbox((7.98, 5.15, -.2), (8.24, 5.52, .88)); b.cbox((8.20, 5.06, -.1), (9.70, 5.34, .85)); boxwall(b, 10.6, 15.3, 4.94, 5.18, -.2, 1.42, 'brickr', (.46, .42, .39), LA, 'xXyYZ', dens=14)


EDGE = np.array([(-6.72, -.9), (-6.75, .3), (-7.0, .8), (-7.2, 1.25), (-7.32, 1.5), (-7.62, 1.72), (-7.85, 1.88), (-8.1, 2.1), (-8.5, 2.5), (-8.8, 3.1), (-8.85, 3.8), (-8.72, 4.5), (-8.50, 5.0), (-8.50, 6.6)])


def soilz(x, y):
    """height of the soil that has crept over the shed's cement from the west"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = np.stack([x, y, 0 * x], -1); d = np.interp(y, EDGE[:, 1], EDGE[:, 0]) + .09 * wob(q, .28, 5) - x; h = .030 * np.tanh(d / .14) + .013 * wob(q, .45, 8) + .006 * wob(q, .15, 9)
    k = np.maximum(ss(-8.9, -9.35, x), ss(-.62, -.95, y)); return h + (T(x, y) - .03 - h) * k


def northz(x, y):
    """dark earth in front of the back wall"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = np.stack([x, y, 0 * x], -1); d = y - np.interp(x, [-7.3, -6.9, -6.35, -6.07, -5.8, -5.4, -5.05, -4.8], [4.40, 4.15, 4.40, 4.72, 5.05, 5.45, 5.62, 5.7]) + .08 * wob(q, .25, 3); return .020 * np.tanh(d / .12) + .008 * wob(q, .35, 2) + .004 * wob(q, .12, 4)


def shedsoil(b):
    n_ = lambda q, s, k: wob(q, s, k)
    with b.ctx(room=SH):
        for (x0, x1, y0, y1, zf, c, lc, k) in ((-9.4, -6.5, -1.0, 6.5, soilz, '6f6150', (1.02, .95, .86), .66), (-7.2, -4.62, 4.0, 6.0, northz, '453b32', (.42, .38, .33), .30)):
            gx, gy = lines(x0, x1, .13), lines(y0, y1, .13); X_, Y_ = np.meshgrid(gx, gy); P = np.stack([X_, Y_, zf(X_, Y_)], -1); q = np.stack([X_, Y_, 0 * X_], -1); m = np.clip(1 + .16 * n_(q, .7, 5) + .10 * n_(q, .2, 6), .5, 1.4)[..., None] * np.ones(3); mk = np.maximum.reduce([P[:-1, :-1, 2], P[1:, :-1, 2], P[:-1, 1:, 2], P[1:, 1:, 2]]) > -.005
            if zf is soilz: cx, cy = (gx[1:] + gx[:-1]) / 2, (gy[1:] + gy[:-1]) / 2; CX, CY = np.meshgrid(cx, cy); mk = (mk | (CX < -8.8) | (CY < -.6)) & ~((CX > -8.42) & (CY > 5.05)) & ~((CX > -8.5) & (CY > 6.02))
            cid = b.patch(P, 'dirt', c, mask=mk, mul=m, dens=20); a = np.clip(k + .45 * n_(q, .5, 3) + .2 * n_(q, .15, 4), 0, 1); b.patch(P + [0, 0, .004], 'leafbed', lc, grp='dc', mask=mk, mul=m, alpha=a, flag=6, chart=(cid, np.stack([(X_ - x0) / (x1 - x0), (Y_ - y0) / (y1 - y0)], -1)), us=1.2)


def fence(b):
    """stick fence and rags at the edge of the garden, half a chopped stump"""
    r = np.random.default_rng(11)
    with b.ctx(room=GD, grp='vl', chunk='#W'):
        ps = [(-13.25 + r.normal(0, .08), y + r.normal(0, .15)) for y in np.arange(-5, 11.5, 2.2)]; ps = [(x, y, float(T(x, y))) for x, y in ps]
        for i, (x, y, z) in enumerate(ps): log(b, (x, y, z - .3), (x + r.normal(0, .07), y + r.normal(0, .07), z + r.uniform(1.15, 1.4)), r.uniform(.025, .040), ('6a5c4c', '7b6d5c', '574a3d')[i % 3], 300 + i, seg=6, k=.25)
        for p, q in zip(ps[:-1], ps[1:]): [wire(b, (p[0] + .03, p[1], p[2] + h), (q[0] + .03, q[1], q[2] + h), .05, .003, '5b5149', n=6, seg=4) for h in (.35, .70, 1.05)]
    with b.ctx(room=GD, grp='vl', chunk='#M'):
        on = lambda s: (.92 + 1.75 * s, -1.50 - .62 * s)                                    # the line of the fence
        for i, (s, h, w) in enumerate(((.02, 1.62, .040), (.16, 1.18, .030), (.27, 1.50, .036), (.40, 1.06, .026), (.52, 1.66, .042), (.64, .98, .030), (.76, 1.34, .034), (.90, 1.20, .038), (1.0, .82, .030))): x, y = on(s); log(b, (x, y + r.normal(0, .03), -.45), (x + r.normal(0, .13), y + r.normal(0, .10), h), w, ('6b5a4a', '7d6a57', '57483b')[i % 3], 100 + i, seg=8, k=.4)
        for i, (s0, z0, s1, z1, w) in enumerate(((-.06, .92, 1.05, .74, .026), (-.02, .38, .86, .52, .022), (.10, .66, 1.08, .20, .024), (-.10, 1.28, .72, .30, .036), (.34, 1.12, 1.06, .96, .018), (.0, .10, 1.02, .02, .024))): (x, y), (X1, Y1) = on(s0), on(s1); log(b, (x, y - .05 * (-1) ** i, z0), (X1, Y1 - .05 * (-1) ** i, z1), w, ('75634f', '5e4e40', '8a7764')[i % 3], 130 + i, seg=8, k=.45)
        for i in range(58):
            s = r.uniform(-.05, 1.05); x, y = on(s); z = r.uniform(-.15, 1.0) ** 1.0; t = r.uniform(0, 6.283); L = r.uniform(.35, 1.05); up = r.normal(0, .55); log(b, (x, y + r.normal(0, .09), z), (x + L * .75 * math.cos(t), y + L * .22 * math.sin(t), max(z + L * up, -.25)), r.uniform(.003, .009), ('41362c', '5a4b3d', '75624e', '352b24')[i % 4], 150 + i, seg=5, k=.5)
        log(b, (1.18, -1.52, -.4), (1.30, -1.40, 1.55), .030, '54473a', 171, seg=8, k=.3); log(b, (.96, -1.35, .02), (1.45, -1.62, .95), .022, '7a6852', 172, seg=7); log(b, (3.02, -2.42, -.3), (2.80, -2.12, .46), .028, '5e4a39', 173, seg=8); b.box((2.10, -2.34, .04), (2.90, -2.31, .30), 'planks', (1.75, 1.85, 1.95), r=.006); b.bar((2.02, -2.36, .31), (2.95, -2.29, .29), .05, .02, 'planks', (1.5, 1.6, 1.7))
        b.cbox((1.0, -2.25, -.4), (2.9, -1.55, .8))
    with b.ctx(room=GD, grp='ds', chunk='#M'):
        cloth(b, lambda U, V: np.stack([1.15 + 1.2 * U, -1.60 - .36 * U + .07 * np.sin(U * 13 + V * 4), .78 - .10 * np.sin(U * 5) - (1 - V) * (.62 + .22 * np.sin(U * 7))], -1), 22, 9, 'hessian', '8d8067', us=.8)
        def red(U, V): lo, hi = np.interp(U, (0, .06, .3, .6, 1), (-.02, -.12, -.33, -.27, -.20)), np.interp(U, (0, .05, .14, .36, .7, 1), (.66, .60, .50, .34, .33, .40)) - .05 * np.sin(np.pi * U); s = 1 - V; return np.stack([2.44 + .10 * U + .22 * s ** 1.6 * (1 - .5 * U) + (.012 + .05 * s) * np.sin(U * 15 + 5 * V * (1 - U)) + .02 * np.sin(U * 31 + V * 4) * s, -3.56 - .92 * U + .06 * s * (1 - U) + .02 * np.sin(V * 7 + U * 5), lo + (hi - lo) * V], -1)
        cloth(b, red, 34, 14, 'cloth', '7c2740', us=.7)
        def tent(U, V): s = 1 - V; return np.stack([2.12 + .34 * U + .14 * s * np.sin(np.pi * U) + .025 * np.sin(U * 19 + V * 5) * s, -3.52 + .44 * U + .10 * s + .02 * np.sin(U * 13 + 2), (.60 + .32 * U - .06 * np.sin(np.pi * U)) * V + (-.16 + .26 * U) * s + .015 * np.sin(U * 23)], -1)
        cloth(b, tent, 22, 12, 'cloth', '6a2034', us=.7); hem = tent(np.linspace(0, 1, 22), np.ones(22)); b.tube(hem + [.004, -.004, .004], .010, 'cloth', '9a7f3c', seg=6, grp='vl')
        cloth(b, lambda U, V: np.stack([2.36 + .02 * np.sin(U * 9 + V * 3) + .05 * (1 - V), -3.34 + .24 * U + .03 * np.sin(V * 6), .56 - .52 * (1 - V) - .05 * np.sin(U * 5)], -1), 10, 12, 'cloth', '9a4a58', us=.7); cloth(b, lambda U, V: np.stack([2.16 + .02 * np.sin(U * 9 + V * 3) + .05 * (1 - V), -2.86 - .14 * U + .02 * np.sin(V * 8), -.31 + .60 * V + .03 * np.sin(U * 6)], -1), 6, 10, 'cloth', '87303a', us=.7)
        cloth(b, lambda U, V: np.stack([1.42 + .40 * U + .04 * np.sin(V * 6 + U * 9), -4.22 + .05 * np.sin(U * 15 + V * 2) + .10 * (1 - V), -.10 + (.44 - .16 * U) * V + .02 * np.sin(U * 13)], -1), 16, 8, 'cloth', '8f6420', us=.7)
        cloth(b, lambda U, V: np.stack([1.70 + .16 * V + .10 * U, -4.18 + .03 * np.sin(U * 9 + V * 5), .34 + .62 * V + .02 * np.sin(V * 9)], -1), 6, 10, 'cloth', '8a5a22', us=.7)
    with b.ctx(room=FR, grp='ds'):                                                          # checked bundle hung over the garden door
        def rag(U, V, k=1.0): f_ = np.sin(U * 25 + 2.2 * np.sin(U * 7) + 1.6 * V); h = .235 + .045 * np.sin(np.pi * U) + .022 * np.sin(U * 11 + 1); return np.stack([-.475 + .95 * U + .012 * np.sin(V * 7 + U * 9), -.085 - k * (.075 * np.sin(np.pi * np.clip(V * .92 + .04, 0, 1)) ** .7 * (1 + .30 * f_) + .018 * f_ * V), 2.478 - V * h - .018 * np.sin(np.pi * U) + .010 * f_ * V], -1)
        cloth(b, rag, 60, 13, 'cloth', '5b3238', us=.8); cloth(b, lambda U, V: rag(.05 + U * .46, .02 + V * .62, 1.28) + np.array([0, -.006, .004]), 34, 9, 'cloth', '74202b', us=.8)
    with b.ctx(room=FR, grp='vl'): b.tube([(-.47, -.19, 2.47), (-.455, -.205, 2.40), (-.47, -.19, 2.31), (-.445, -.20, 2.27), (-.46, -.19, 2.33), (-.45, -.19, 2.18)], .004, 'plain', 'd2cdc2', seg=5, cap=False)


# ------------------------------------------------------------------------------------------------ road, neighbours, far things
def road(b):
    s = lines(-46, 46, 1.0); t = np.array([0, .05, .3, .5, .7, .95, 1.0]); X_, V = np.meshgrid(s, t); q = np.stack([X_, V * 0, 0 * X_], -1); y0 = -15.65 + .10 * wob(q, 1.4, 3); y1 = -11.75 + .12 * wob(q, 1.2, 8); Y_ = y0 + (y1 - y0) * V; Zz = -.155 - .05 * np.abs(V * 2 - 1) ** 2 - .05 * ((V < .02) | (V > .98)); sh = np.clip(1 + .10 * wob(np.stack([X_, Y_, 0 * X_], -1), 3, 5) - .12 * (np.abs(V - .5) < .1), .6, 1.3)[..., None] * np.ones(3)
    with b.ctx(room=GD, chunk='#R'):
        b.patch(np.stack([X_, Y_, Zz], -1), 'asphalt', (1.0, 1.0, 1.0), mul=sh, dens=2.2)
    # field and the rest of the country, vertex lit
    for (x0, x1, y0, y1, d, m, c) in ((-46, 46, -48, -15.4, 2.0, 'drygrass', (1.08, .96, .98)), (-46, -13, -15.6, -9.7, 1.5, 'drygrass', (.98, .90, .84)), (13, 46, -15.6, -9.7, 1.5, 'drygrass', (.98, .90, .84)), (-46, -13, -9.9, 44, 2.0, 'drygrass', (.86, .82, .66)), (17.0, 46, -9.9, 44, 2.0, 'drygrass', (.90, .84, .72)), (-13, 17.0, 13.0, 44, 2.0, 'dirt', '8d7c65'), (-140, 140, -150, -47, 10, 'drygrass', (1.05, .98, .84)), (-140, -45, -48, 140, 10, 'drygrass', (.8, .82, .6)), (45, 140, -48, 140, 10, 'drygrass', (.8, .82, .6)), (-46, 46, 43, 140, 10, 'drygrass', (.7, .78, .5))): ground(b, x0, x1, y0, y1, d, m, c, 'far', grp='vl')
    with b.ctx(room=GD, grp='vl', chunk='#R'):                                                          # power line
        P = [(-22, -10.4), (6.6, -10.7), (33, -10.4)]
        for x, y in P:
            z = float(T(x, y)); b.tube([(x, y, z - .2), (x, y, z + 7.6)], [.12, .075], 'crackcon', '9d978b', seg=8, us=.6); b.box((x - .045, y - .62, z + 7.0), (x + .045, y + .62, z + 7.09), 'metalpaint', '6b655c', r=.004); [b.tube([(x, y + k, z + 7.09), (x, y + k, z + 7.22)], .03, 'plastic', 'c9c2b2', seg=7) for k in (-.55, 0, .55)]; b.cbox((x - .13, y - .13, -.4), (x + .13, y + .13, 3))
        for k in (-.55, 0, .55):
            for (x0, y0), (x1, y1) in zip([(-60, -10)] + P, P + [(70, -10)]): wire(b, (x0, y0 + k, float(T(x0, y0)) + 7.2), (x1, y1 + k, float(T(x1, y1)) + 7.2), .55, .009, '2a2927', n=11, seg=3)
        wire(b, (6.6, -10.7, 6.5), (3.60, 3.44, 3.80), .42, .007, '1d1c1a', n=18, seg=4)


def house(b, x0, x1, y0, y1, h, mat, c, room, roof=None, ridge=1.6, rc='8f8d88', rm='zinc', slabc=None, dens=6, hip=False, doors=(), over=.45, chunk='', faces='xXyY'):
    with b.ctx(room=room, dens=dens, chunk=chunk, **({'grp': 'vl'} if room == 'far' else {})):
        zb = float(T((x0 + x1) / 2, (y0 + y1) / 2)) - .4; g = dict(shade=grime(.9, .35, var=.12, seed=x0), rel=0, g=1.2)
        for k, o, u, w in (('y', (x0, y0, zb), X, x1 - x0), ('Y', (x1, y1, zb), -X, x1 - x0), ('x', (x0, y1, zb), -Y, y1 - y0), ('X', (x1, y0, zb), Y, y1 - y0)):
            if k in faces: b.face(o, u, Z, w, h - zb, mat, c, **g)
        if slabc: b.box((x0 - over, y0 - over, h), (x1 + over, y1 + over, h + .14), 'mossy', slabc, r=.02); b.box((x0 - .02, y0 - .02, h + .14), (x1 + .02, y0 + .12, h + .5), 'mossy', slabc, r=.02)
        with b.ctx(grp='vl'):
            for (sd, a, w, z0, z1, m, cc) in doors:                                       # sd: wall letter, a: position along it
                f = .02
                if sd == 'x': b.box((x0 - f, a, z0), (x0 + .02, a + w, z1), m, cc, r=.004, rot=1); b.box((x0 - f - .02, a - .06, z0 - .02), (x0, a, z1 + .06), 'oldwood', '5a4a3c', r=.004); b.box((x0 - f - .02, a + w, z0 - .02), (x0, a + w + .06, z1 + .06), 'oldwood', '5a4a3c', r=.004); b.box((x0 - f - .02, a, z1), (x0, a + w, z1 + .06), 'oldwood', '5a4a3c', r=.004)
                elif sd == 'y': b.box((a, y0 - f, z0), (a + w, y0 + .02, z1), m, cc, r=.004, rot=1); b.box((a - .06, y0 - f - .02, z0 - .02), (a, y0, z1 + .06), 'oldwood', '5a4a3c', r=.004); b.box((a + w, y0 - f - .02, z0 - .02), (a + w + .06, y0, z1 + .06), 'oldwood', '5a4a3c', r=.004)
            if roof:
                xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over; cx, cy = (xa + xb) / 2, (ya + yb) / 2; k = min(xb - xa, yb - ya) / 2 if hip else 0; L = (xb - xa) > (yb - ya); r1, r2 = ((xa + k, cy), (xb - k, cy)) if L else ((cx, ya + k), (cx, yb - k)); A = [(xa, ya, h), (xb, ya, h), (xb, yb, h), (xa, yb, h)]; R1, R2 = (*r1, h + ridge), (*r2, h + ridge); quads = ([(A[0], A[1], R2, R1), (A[2], A[3], R1, R2)] + ([(A[1], A[2], R2, R2), (A[3], A[0], R1, R1)])) if L else ([(A[1], A[2], R2, R1), (A[3], A[0], R1, R2), (A[0], A[1], R1, R1), (A[2], A[3], R2, R2)])
                for i, (p, q, s, t) in enumerate(quads):
                    if i > 1 and not hip:
                        m = np.array([[p, q], [t, s]], float); b.patch(m, mat, c, rough=1.0); continue
                    p, q, s, t = (np.array(v, float) for v in (p, q, s, t)); n = 13; u = np.linspace(0, 1, n); v = np.linspace(0, 1, 4)[:, None, None]; lo = p + (q - p) * u[:, None]; hi = t + (s - t) * u[:, None]; G = lo + (hi - lo) * v; col = np.clip(1 + .20 * wob(G, 1.4, i), .5, 1.4)[..., None] * np.array([1, .97, .92]); b.patch(G, rm, rc, mul=col, us=1.0); b.patch(G - [0, 0, .03], rm, '4d463e', flip=True)


def neighbours(b):
    # facing the lane: cream over blue wall, brown door, dark window, creeper on the slab
    house(b, 10.6, 15.8, -5.9, 3.9, 3.45, 'paint', 'd8d6c4', LA, dens=10, chunk='#E', doors=(('x', 1.25, .78, .1, 2.05, 'oldwood', '8a5f48'), ('x', -.75, .85, .95, 1.95, 'oldwood', '3b332c'), ('x', -3.6, .85, .95, 1.95, 'oldwood', '3b332c'))); b.cbox((10.2, -6.1, -.4), (15.8, 4.2, 4.3))
    with b.ctx(room=LA, chunk='#E', dens=10):
        b.face((10.585, 3.9, -.3), -Y, Z, 9.8, 1.15, 'paint', 'e2e0d2', shade=grime(.9, .4, var=.14, seed=3), rel=.0, g=.6); b.face((10.588, 3.9, 2.45), -Y, Z, 9.8, 1.0, 'mossy', '4c4741', shade=grime(.3, .3, var=.15, seed=4), rel=0, g=.6)
        sk = lambda U, V, P: np.clip(.96 + .20 * wob(P * [1, 1, .25], .5, 3) - .30 * np.clip(1 - V / .12, 0, 1) * (wob(P, .3, 5) < 0), .4, 1.25)[..., None] * np.array([1, .98, .95])                          # slab with a deep stained edge
        b.face((10.02, 4.3, 3.45), -Y, Z, 10.7, .86, 'plaster', 'a39c90', shade=sk, rel=.012, g=.25); b.face((10.02, -6.4, 3.45), X, Z, 6.3, .86, 'plaster', '9c9589', shade=sk, rel=.012, g=.3); b.face((16.3, 4.3, 3.45), -X, Z, 6.3, .86, 'plaster', '9c9589', shade=sk, rel=.012, g=.3); b.face((10.02, 4.3, 3.45), X, -Y, 6.3, 10.7, 'plaster', '6f6a62', rel=0, g=2.5); b.face((10.02, -6.4, 4.22), X, Y, 6.3, 10.7, 'dirtycon', .8, rel=0, g=2.5); b.face((10.20, -6.4, 4.31), Y, -X, 10.7, .18, 'cement', '8f887b', rel=0, g=.6)
        with b.ctx(grp='vl'):
            b.bar((10.15, 3.6, 2.42), (10.15, -2.6, 2.34), .10, .12, 'oldwood', '9c8d78'); b.bar((10.36, 3.6, 2.50), (10.36, -2.6, 2.42), .42, .025, 'oldwood', '8a7c69')
            for i in range(60): q = np.random.default_rng(900 + i); y = q.uniform(-5.5, 2.5); a = q.uniform(0, 6.283); l = q.uniform(.5, 1.6); b.tube([(10.3 + q.uniform(-.2, .8), y, 4.28), (10.3 + .5 * l * math.cos(a), y + .5 * l * math.sin(a), 4.30 + q.uniform(.05, .45)), (10.3 + l * math.cos(a) * .8, y + l * math.sin(a), 4.28 + q.uniform(-.5, .5))], [.008, .006, .003], 'bark2', ('8b7a64', '75654f')[i % 2], seg=4, cap=False)
            tp = [(0, 0), (.030, 0), (.030, .10), (.045, .13), (.028, .17), (.040, .30), (.045, .45), (.030, .56), (.048, .60), (.030, .64), (.036, .80), (.036, 1.18), (.044, 1.22), (.0, 1.24)]
            for (x, y) in ((9.42, 2.05), (9.50, 3.28)):
                with b.at((x, y, float(T(x, y)) - .02)): b.lathe(tp, 'doorwood', '4b3426', seg=11)
            z = float(T(9.45, 2.7)); b.bar((9.42, 1.92, z + 1.06), (9.50, 3.42, z + 1.08), .045, .085, 'oldwood', 'a98a62'); b.bar((9.42, 2.05, z + .30), (9.50, 3.28, z + .28), .035, .06, 'doorwood', '4b3426')
            for i in range(7): q = np.random.default_rng(70 + i); y = 1.5 + .33 * i; b.tube([(9.65 + q.uniform(-.2, .2), y, z - .05), (9.8 + q.uniform(-.1, .1), y + q.uniform(-.1, .1), z + .8), (10.0 + q.uniform(-.1, .1), y + q.uniform(-.25, .25), z + q.uniform(1.4, 1.9))], [.013, .011, .008], 'bark2', ('8f8a5c', '7a6e4e', '9a8a66')[i % 3], seg=6, cap=False)
            for i in range(6): b.bar((10.02 + .02 * (i % 2), 3.42 + .11 * i, z - .05), (10.44, 3.36 + .12 * i, z + 1.5 + .08 * math.sin(i * 2.3)), .10, .022, 'planks', ('8d7a66', '75644f', '9b8870')[i % 3], up=(1, 0, .25))
            b.tube([(10.12, 3.12, z), (10.20, 3.14, z + .55), (10.33, 3.16, z + 1.05)], [.15, .17, .14], 'hessian', '5a4636', seg=14)
    # brick house closing the lane, grey shutters, blue sheet
    house(b, 16.6, 22, 4.2, 12, 4.6, 'brickw', 'b49a8a', LA, slabc=(1.2, 1.1, .95), dens=8, chunk='#E', doors=(('x', 5.9, 1.05, 1.35, 2.35, 'metalpaint', '7f8a8e'), ('x', 8.2, .9, .1, 2.1, 'metalpaint', '64706f'))); b.cbox((15.45, 3.8, -.4), (17, 13, 4))
    with b.ctx(room=LA, grp='vl', chunk='#E'):
        for x, y in ((15.35, 5.0), (15.3, 6.55)): b.box((x, y, -.3), (x + .14, y + .12, 2.45), 'crackcon', '9a9285', r=.01)
        b.patch(np.array([[(15.55, 4.95, 2.05), (15.6, 3.2, 1.85)], [(15.7, 4.95, 2.85), (15.75, 3.2, 2.7)]]), 'plastic', '2f7fc0'); b.patch(np.array([[(15.55, 4.95, 2.05), (15.6, 3.2, 1.85)], [(15.7, 4.95, 2.85), (15.75, 3.2, 2.7)]]), 'plastic', '2a6fa8', flip=True)
    # behind: brick houses, the big hipped tin roof, a painted one
    house(b, 9.6, 15.6, 15.0, 21, 4.2, 'brickr', (1.15, .9, .8), 'far', slabc=(1.2, 1.1, .95)); house(b, -1.5, 12.5, 20, 31, 3.7, 'plaster', 'a79c8c', 'far', roof=1, hip=True, ridge=3.2, rc='a5aaa9', over=.9); house(b, 12.8, 18, 22.5, 28, 3.2, 'paint', '9cc3cf', 'far', roof=1, ridge=1.5, rc='7b5a4a', rm='rustsheet'); house(b, -16, -10.5, 15.5, 20, 2.7, 'paint', 'c9d3cf', 'far', roof=1, ridge=1.3, rc='70655c', rm='rustsheet'); house(b, 24, 33, -3, 5, 3.3, 'paint', 'd9cfb4', 'far', roof=1, ridge=1.7, rc='8b8b86'); house(b, -36, -29, -2, 6, 3.0, 'paint', 'b9c9cc', 'far', roof=1, ridge=1.5, rc='7a5a4a', rm='rustsheet')
    with b.ctx(room='far', grp='vl'):
        b.rod((8.2, 15.5, 2), (8.2, 15.5, 7.4), .03, 'steel', '8d867a'); cl = [('2c4c9a', 0), ('b43a48', .55), ('d9d5cc', 1.0), ('30304a', 1.5), ('c8a040', 2.0)]
        wire(b, (8.2, 14.6, 2.9), (11.2, 14.4, 2.9), .1, .006, '333333', n=8)
    with b.ctx(room='far', grp='ds'):
        for c, d in cl: drape(b, 8.4 + d, 8.85 + d, 2.1, 2.84, 'cloth', c, folds=2, amp=.03, y=14.52, seed=int(d * 10), nz=5)
        cloth(b, lambda U, V: np.stack([8.2 + .85 * U * (1 - .45 * V), 15.5 + .10 * np.sin(U * 6 + V * 2), 6.35 + .95 * V - .28 * U * (1 - .6 * V)], -1), 10, 6, 'cloth', 'e8761f')


def trees(b): trees_w(b); trees_e(b)
def trees_w(b): _trees(b, ('#W',))
def trees_e(b): _trees(b, ('#M', '#E'))


def _trees(b, part):
    CA = dict(bark='5a4e43', card=.50, r0=.034, droop=.42, bend=.42, mix=.42, gnarl=.13)
    A, B_ = 'leafA', 'leafB'
    with b.ctx(room=GD):
        for ch, L in (('#M', ((2.03, -3.63, 4.2, 2.9, 1, 3, 560), (2.75, -2.82, 3.3, 2.3, 22, 3, 450), (1.32, -2.62, 3.6, 2.3, 23, 3, 430), (2.15, -5.7, 4.3, 3.4, 2, 4, 760), (.3, -4.7, 4.5, 3.6, 3, 4, 560), (1.5, -7.9, 4.2, 3.9, 4, 4, 620), (-.9, -7.1, 4.6, 4.1, 5, 4, 480), (-3.1, -6.5, 4.8, 4.1, 6, 4, 460))),
                      ('#W', ((-4.9, -4.6, 4.6, 3.7, 7, 4, 480), (-5.0, -7.6, 4.4, 4.2, 8, 4, 440), (-7.8, -5.4, 4.9, 4.2, 9, 4, 420), (-10.9, -5.6, 5.2, 4.4, 10, 3, 400), (-10.2, -7.6, 4.6, 4.6, 11, 4, 380), (-6.6, -3.7, 4.9, 2.7, 18, 3, 300), (-8.4, -3.9, 5.3, 2.9, 19, 3, 300), (-7.0, -7.4, 5.0, 3.6, 20, 3, 300), (-12.6, -3.6, 5.6, 4.2, 21, 3, 320))),
                      ('#E', ((7.75, -1.9, 4.5, 3.9, 12, 4, 760), (7.6, -4.9, 4.4, 3.6, 13, 4, 760), (7.7, -8.0, 4.4, 3.8, 14, 4, 600), (9.8, -3.6, 4.8, 4.2, 15, 4, 440), (9.3, -7.4, 4.6, 4.2, 16, 4, 460), (9.2, -.9, 3.6, 2.4, 17, 3, 250)))):
            if ch not in part: continue
            with b.ctx(chunk=ch):
                for i, (x, y, H, S, sd, st, n) in enumerate(L): tree(b, x, y, H, S, A, sd, stems=st, n=int(n * .84), page2=B_, tint=(.72, 1.28), fill=9, ft=(.40, .72), fs=.26, **(dict(CA, r0=.066, bark='8b7864', bmat='plaster') if sd == 1 else CA))
        if '#M' in part:
          with b.ctx(chunk='#M'): tree(b, -1.15, -3.7, 7.7, 5.0, 'leafM', 31, stems=1, r0=.115, card=.58, n=1950, bark='463a31', clear=.34, droop=.45, low=2.5, tint=(.66, 1.25), lev=4, gnarl=.12, fill=90, ft=(.34, .6), fs=.22)
        if '#W' in part:
          with b.ctx(chunk='#W'):
            tree(b, -3.9, -4.1, 5.4, 3.4, A, 32, stems=1, r0=.06, card=.54, n=230, bark='5d4e40', clear=.4, page2='leafW', mix=.4); tree(b, -10.9, 3.68, 11.0, 6.6, 'leafC', 33, stems=1, r0=.205, card=.95, n=1150, bark='6a5646', clear=.36, low=3.0, droop=.75, lev=4, tint=(.50, 1.0), fill=34, ft=(.30, .56), fs=.24, tw=1.0); tree(b, -11.1, 4.13, 9.0, 5.6, 'leafC', 39, stems=1, r0=.12, card=.92, n=620, bark='6a5646', clear=.42, low=2.8, droop=.7, lev=3, tint=(.46, .92), fill=20, ft=(.30, .5), fs=.24, tw=1.0); roots(b, -10.93, 3.72, .27, 13, 5); tree(b, -11.4, -1.2, 6.2, 4.8, 'leafF', 34, stems=2, r0=.09, card=.80, n=460, clear=.3, bark='6a5e52', tint=(.7, 1.1), fill=18, ft=(.5, .85), fs=.30)
            tree(b, -12.2, 8.1, 5.0, 4.2, A, 35, stems=5, r0=.055, card=.5, n=560, clear=.2, bark='6a5c4e', page2='leafW', mix=.5, tint=(.9, 1.4), fill=30, ft=(.5, .8)); tree(b, -11.2, 10.4, 5.2, 4.2, 'leafW', 37, stems=4, r0=.05, card=.6, n=420, clear=.2, bark='6a5c4e', tint=(.9, 1.4), fill=30, ft=(.5, .8)); almond(b, -9.4, 12.7, 11.6, 8.5, 36)
        if '#W' in part:
          with b.ctx(chunk='#W'): tree(b, -9.5, -3.6, 10.2, 5.6, 'leafM', 38, stems=1, r0=.12, card=.70, n=900, bark='4c4138', clear=.46, droop=.95, low=3.7, tint=(.66, 1.12), lev=4, gnarl=.15, fill=10, ft=(.36, .6), fs=.22)
    if '#E' not in part: return
    with b.ctx(room=LA, chunk='#E'):
        GU = dict(bark='c4b095', bmat='plaster', card=.50, droop=-.08, bend=.16, gnarl=.14, lev=4, fill=10, ft=(.36, .6), fs=.20)                       # guavas: smooth pale stems, paired oval leaves
        tree(b, 9.20, 1.50, 4.9, 3.6, 'leafR', 44, stems=3, r0=.048, n=430, clear=.16, tint=(.66, 1.12), **GU); tree(b, 8.68, 4.12, 5.4, 5.2, 'leafR', 41, stems=2, r0=.080, n=1180, clear=.10, tint=(.72, 1.25), **GU); tree(b, 10.2, 3.9, 4.4, 3.6, 'leafR', 42, stems=2, r0=.045, n=500, clear=.16, tint=(.78, 1.3), **GU); tree(b, 12.4, 4.3, 4.6, 3.8, 'leafR', 43, stems=2, r0=.05, n=480, clear=.2, tint=(.78, 1.3), **GU); tree(b, 17.9, -4.6, 12.5, 10.5, 'leafF', 45, stems=2, r0=.17, card=1.15, n=760, bark='4d443b', clear=.30, droop=.35, lev=4, tint=(.8, 1.35), fill=26, ft=(.4, .7), fs=.20); tree(b, 14.2, 4.6, 4.6, 3.8, 'leafW', 44, stems=2, r0=.07, card=.55, n=240, tint=(.8, 1.1))
        L = Leaves(); r = np.random.default_rng(15); bo = np.array([(7.75, 3.05, 2.75), (7.15, 3.45, 3.25), (6.55, 3.75, 3.42), (5.95, 3.95, 3.52), (5.55, 3.70, 3.62)]); b.tube(bo, [.026, .021, .016, .011, .006], 'bark2', '6b5a48', seg=6, grp='vl', cap=False)
        for i in range(9): k = r.uniform(.8, 3.9); j = int(k); p = bo[j] + (bo[min(j + 1, 4)] - bo[j]) * (k - j); d = unit(r.normal(0, 1, 3) * [1, 1, .5] + [-.2, 0, .1]); L_ = r.uniform(.5, 1.0); b.tube([p, p + d * L_ * .5 + [0, 0, .06], p + d * L_], [.010, .007, .003], 'bark2', '6b5a48', seg=4, grp='vl', cap=False); m = 17; t = r.uniform(.15, 1, m)[:, None]; L.add(p + d * L_ * t, d * .5 + r.normal(0, .6, (m, 3)) + [0, 0, -.15], .46 * r.uniform(.75, 1.2, m), 'leafR', bo[2] + [0, 0, -.5], seed=70 + i, bend=.16, tint=(.75, 1.25), up=.4, free=True)
        L.emit(b); L = Leaves(); r = np.random.default_rng(5); n = 130; L.add(np.stack([r.uniform(9.9, 10.4, n), r.uniform(-4.4, 3.4, n), r.uniform(3.2, 4.5, n)], 1), np.stack([-.5 + r.normal(0, .4, n), r.normal(0, .5, n), -.6 + r.normal(0, .5, n)], 1), .62, 'leafC', (12, 2, 2.6), seed=9, w=1, bend=.2); L.emit(b)
    # the green belt around the plot
    with b.ctx(room='far'):
        L = Leaves(); r = np.random.default_rng(12); De, Ai, Fe, Bu = (0, 3), (1, 1, 0), (2, 0), (3, 0)
        near = [(-15.2, 1, 6, 6, De), (-15.8, -6, 5.5, 6, Bu), (-14.4, 9, 6.6, 7, De), (-13, 13.4, 7.4, 7.5, Bu), (-8.2, 14.6, 6.2, 5.6, Bu), (-6.2, 13.6, 5.3, 5.2, De), (-4.0, 16.2, 7.4, 5.6, Ai), (-2.2, 15.2, 5.8, 5.6, De), (.8, 15.8, 6.4, 6.2, Fe), (4.2, 16.2, 5.6, 6, Bu), (-10.6, 17.5, 8.4, 8.5, De), (18.6, 1.5, 6.5, 6, De), (14.6, -8.8, 4.6, 5.2, De)]
        ring = [(-19, -1, 8, 8, De), (-19, 6, 9, 8, Fe), (-20, -9, 6, 7, De), (-17, 22, 9, 9, De), (-6, 21, 8, 8, Fe), (20.5, -1.5, 7, 7, De), (17.5, 16, 7, 7, Bu), (21, 20, 8, 8, De), (-24, 12, 9, 9, De), (25, 9, 7, 8, Fe), (-26, -7, 6, 8, Bu), (24, -8, 5, 7, De), (7, 34, 8, 9, De), (0, 36, 9, 10, Fe), (15, 33, 8, 9, De), (-9, 32, 9, 10, De), (30, 17, 8, 9, Bu), (-30, 14, 9, 10, De)]
        for i, (x, y, H, S, c) in enumerate(near): grove(L, x, y, H, S, 200 + i, c, n=26, k=(.26, .42), tint=(.72, 1.22))
        for i, (x, y, H, S, c) in enumerate(ring): grove(L, x, y, H, S, 230 + i, c, n=11, tint=(.70, 1.15))
        far = lambda x, y, H, S, sd: grove(L, x, y, H, S, sd, ((2, 0), (0, 3), (2, 2), (0, 2))[sd % 4], n=2, k=(.40, .60), tint=(.72, 1.05), z0=-.7, face=math.atan2(-y, -x), col=((1, 1, 1), (1.12, 1.02, 1.0), (.95, 1, 1.05))[sd % 3])
        for i in range(84): a = -112 + 224 * i / 83; far(a + r.normal(0, 1.2), -46 - 13 * r.random() - .1 * abs(a), r.uniform(4.5, 8.5), r.uniform(7, 12), 300 + i)
        for i in range(74): a = math.radians(-20 + 220 * i / 73); R_ = r.uniform(48, 68); far(R_ * math.cos(a), 5 + R_ * math.sin(a), r.uniform(6, 11), r.uniform(8, 13), 400 + i)
        for i in range(26): far((-1) ** i * r.uniform(20, 62), r.uniform(-24, -17.8), r.uniform(1.8, 3.6), r.uniform(3, 5.5), 500 + i)
        L.emit(b)


def plants(b):
    r = np.random.default_rng(21); TA = (0, 0, .5, .5); WD = (.5, 0, 1, .5)
    with b.ctx(room=GD, chunk='#W'):                                                         # elephant ear beside the shed
        for q, (x, y, s_, a0) in enumerate(((-3.95, -2.40, 1.15, 0), (-3.45, -3.05, .80, 40), (-4.85, -2.95, .75, 75), (-4.25, -3.55, .80, 20), (-6.0, -2.3, .50, 130))):
            c0 = np.array([x, y, float(T(x, y))])
            for i, (a, h, o, L) in enumerate(((20, 1.75, .62, .80), (75, 1.25, .66, .68), (125, 1.55, .70, .76), (170, 1.05, .68, .64), (215, 1.6, .60, .74), (262, 1.1, .70, .66), (318, 1.35, .66, .76), (350, .70, .72, .58), (50, .55, .74, .54), (150, 1.95, .30, .70))):
                t = math.radians(a + a0); d = np.array([math.cos(t), math.sin(t)]); bigleaf(b, c0 + [d[0] * o * s_, d[1] * o * s_, h * s_], d, L * s_, L * s_ * .92, 'leafT', TA, seed=i + q * 11, droop=-.12 if i == 9 else r.uniform(.25, .75), c=((.88, .70, 1.05), (1.35, 1.02, 1.30), (.62, .54, .80), (.72, .60, .90), (1.9, 1.15, 1.8))[(i * 3 + q) % 5], joint=.78, stem=c0 + [d[0] * .06, d[1] * .06, 0], sr=.015, cup=.06, n=6)
        def sapling(x, y, h, n, sd, L=(.27, .42), c=(1.9, 1.95, 1.05)):
            q = np.random.default_rng(sd); z = float(T(x, y)); lx, ly = q.normal(0, .10, 2); b.tube([(x, y, z - .03), (x + lx * .4, y + ly * .4, z + h * .5), (x + lx, y + ly, z + h)], [.014, .010, .005], 'bark2', '75654f', seg=6, grp='vl')
            for i in range(n): k = .35 + .65 * (i + .5) / n; a = i * 2.4 + q.random(); l = q.uniform(*L) * (1.15 - .4 * k); leafq(b, (x + lx * k, y + ly * k, z + h * k), (math.cos(a), math.sin(a)), l, l * .62, q.integers(4) * .25, q.uniform(.15, .85), np.array(c) * q.uniform(.75, 1.15))
        L = Leaves(); q = np.random.default_rng(76); m = 120; x, y = q.uniform(-9.8, -3.6, m), -1.25 - 3.6 * q.random(m) ** 1.3; P = np.stack([x, y, T(x, y) - .02], 1); L.add(P, np.stack([q.normal(0, .5, m), q.normal(0, .5, m), np.ones(m)], 1), q.uniform(.16, .46, m), 'leafB', (0, 0, -30), cell=(.12, 0, .95, .58), bend=.35, w=1.3, seed=76, tint=(.55, 1.05), up=.8)      # green undergrowth
        m = 28; x, y = q.uniform(-13, -9.6, m), q.uniform(-2.2, 7.5, m); P = np.stack([x, y, T(x, y) - .02], 1); L.add(P, np.stack([q.normal(0, .5, m), q.normal(0, .5, m), np.ones(m)], 1), q.uniform(.2, .6, m), 'leafW', (0, 0, -30), bend=.35, w=1.0, seed=78, tint=(.6, 1.1), up=.8); L.emit(b)
        q = np.random.default_rng(77)
        for i in range(26): x, y = (q.uniform(-13, -10.2), q.uniform(-1.5, 6.4)) if i < 16 else (q.uniform(-10.5, -5.2), q.uniform(-6.5, -2.6)); h = q.uniform(.9, 2.2); z = float(T(x, y)); lx, ly = q.normal(0, .16, 2); b.tube([(x, y, z - .05), (x + lx * .5 + q.normal(0, .03), y + ly * .5, z + h * .5), (x + lx, y + ly, z + h)], [.012, .009, .004], 'bark2', ('6a5b49', '7d6d58', '54483b')[i % 3], seg=5, grp='vl', cap=False); [b.tube([(x + lx * k, y + ly * k, z + h * k), (x + lx * k + .22 * math.cos(a), y + ly * k + .22 * math.sin(a), z + h * k + .16), (x + lx * k + .34 * math.cos(a), y + ly * k + .34 * math.sin(a), z + h * k + .20)], [.005, .004, .002], 'bark2', '75654f', seg=4, grp='vl', cap=False) for k, a in ((.4, q.uniform(0, 6)), (.62, q.uniform(0, 6)), (.8, q.uniform(0, 6)))]
        for i, (x, y, h, n) in enumerate(((-10.35, 1.95, 1.75, 13), (-9.95, 2.95, 1.25, 11), (-10.6, 2.75, 1.5, 12), (-9.6, 7.0, 1.15, 9), (-11.9, 5.4, 1.6, 12), (-9.3, 8.2, 1.7, 13), (-11.0, 6.3, 1.0, 8), (-12.2, 3.2, 2.0, 14), (-12.4, .8, 1.7, 13), (-9.9, .4, 1.3, 10), (-11.8, -2.8, 1.8, 13), (-8.4, -2.6, 1.4, 11), (-7.3, -3.4, 1.7, 13), (-10.3, 9.4, 1.9, 13))): sapling(x, y, h, n, 60 + i)
    with b.ctx(room=FR):                                                                     # seedling at the foot of the gate, small ones along the plinth
        def sprout(x, y, z, s, n, sd, c=(1.15, 1.2, 1.1)):
            q = np.random.default_rng(sd); b.tube([(x, y, z - .02), (x + .01, y, z + .55 * s)], .006, 'plain', '7a8a4a', seg=5, grp='vl')
            for i in range(n): a = i * 2.4 + q.random() * .5; k = i / n; h = z + s * (.10 + .50 * k); L = s * (.62 - .26 * k); d = np.array([math.cos(a), math.sin(a)]); cl = (q.integers(4) * .25, .75); leafq(b, (x, y, h), d, L, L * .52, cl[0], q.uniform(.1, .7), np.array(c) * q.uniform(.85, 1.2))
        sprout(3.72, -.40, .22, .62, 10, 1); sprout(3.95, -.30, .22, .36, 7, 2); sprout(5.72, -.98, .0, .34, 6, 3); sprout(5.80, -1.25, .0, .26, 6, 4); sprout(4.6, -.80, .0, .13, 5, 5)
    for sd, rm, ch, n, f, sz, ce in ((1, GD, '#M', 260, lambda r, n: (r.uniform(-3.8, 3.4, n), r.uniform(-10.8, -2.0, n)), (.12, .34), (0, 1, 2)), (2, GD, '#W', 300, lambda r, n: (r.uniform(-11.5, -3.8, n), r.uniform(-10.8, -1.4, n)), (.12, .34), (0, 1, 2, 3)), (8, GD, '#W', 110, lambda r, n: (r.uniform(-13, -10.0, n), r.uniform(-2, 6.4, n)), (.15, .42), (0, 1, 2, 3)), (9, 'far', '#W', 560, lambda r, n: (-13.1 - 9.5 * r.random(n) ** 1.4, r.uniform(-3, 14, n)), (.45, 1.1), (0, 1)), (3, GD, '#E', 260, lambda r, n: (r.uniform(6.2, 12.5, n), r.uniform(-10.8, -2.6, n)), (.12, .36), (0, 1, 2)), (4, GD, '#R', 420, lambda r, n: (r.uniform(-16, 18, n), np.where(r.random(n) < .5, r.uniform(-11.6, -10.2, n), r.uniform(-19.5, -15.9, n))), (.16, .5), (0, 1)), (7, GD, '#M', 300, lambda r, n: (r.uniform(2.8, 6.6, n), r.uniform(-9.5, -2.2, n)), (.05, .13), (0, 1)), (5, LA, '', 60, lambda r, n: (r.uniform(6.9, 8.6, n), r.uniform(-2.8, 5.0, n)), (.10, .26), (0, 2, 3)), (6, 'far', '', 500, lambda r, n: (r.uniform(-40, 40, n), r.uniform(-34, -17, n)), (.5, 1.1), (0, 1))):
        with b.ctx(chunk=ch): tufts(b, n, f, sd, rm, sz, ce, (.55, .95), (1.0, .92, .84))
    with b.ctx(chunk=''): tufts(b, 900, lambda r, n: (r.uniform(-46, 46, n), -19.5 - 22 * r.random(n) ** 1.3), 30, 'far', (.7, 1.7), (0, 1), (.40, .78), (.95, .77, .88))
    # leaf fall: thick under the hedge and in the corners, thin on the cement
    edge = lambda x: np.interp(x, [-4.0, -1.0, 1.2, 2.4, 6.05], [-1.0, -1.22, -1.38, -1.80, -1.95])
    with b.ctx(chunk='#M'): litter(b, 3000, lambda r, n: (r.uniform(-3.8, 3.6, n), r.uniform(-6.5, -1.45, n)), 1, GD, L=(.045, .095), p=(.62, .33, .05), tone=(.72, .67, .62)); litter(b, 1300, lambda r, n: (r.uniform(3.0, 6.0, n), r.uniform(-9.5, -1.7, n)), 2, GD, L=(.03, .072), p=(.66, .30, .04), tone=(.72, .68, .63))
    with b.ctx(chunk='#W'): litter(b, 2600, lambda r, n: (r.uniform(-10.5, -3.8, n), r.uniform(-6.0, -.75, n)), 3, GD, L=(.06, .15)); litter(b, 2300, lambda r, n: (-8.85 - 4.4 * r.random(n) ** 1.5, r.uniform(-1.4, 7.4, n)), 12, GD, L=(.12, .24), p=(.55, .41, .04)); litter(b, 500, lambda r, n: (r.uniform(-8.8, -4.2, n), -.75 - 1.5 * r.random(n)), 13, GD, L=(.09, .20))
    with b.ctx(chunk='#E'): litter(b, 2300, lambda r, n: (4.3 + 5.2 * r.random(n) ** .7, r.uniform(-8, -1.5, n)), 4, GD, L=(.035, .080), p=(.62, .34, .04), tone=(.74, .69, .63))
    def onap(r, n): x = r.uniform(-3.9, 5.9, n); e = edge(x); y = e + .03 - e * .95 * r.random(n) ** 1.9; k = ~((x > 2.45) & (x < 3.6) & (y > -.98)) & ~((x > 3.5) & (y > -.8)) & ~((np.abs(x) < .5) & (y > -1.02)); return x[k], y[k]
    litter(b, 620, onap, 5, FR, z=lambda x, y: 0 * x + .006, L=(.07, .13)); litter(b, 34, lambda r, n: (r.uniform(3.6, 5.6, n), r.uniform(-.72, -.18, n)), 6, FR, z=lambda x, y: 0 * x + .235)
    def onsh(r, n): x = r.uniform(-8.7, -4.8, n); y = np.where(r.random(n) < .4, -.5 + 1.5 * r.random(n) ** 2.2, r.uniform(-.4, 4.6, n)); k = r.random(n) < np.where(x < -6.6, 1, .35); return x[k], y[k]
    litter(b, 230, onsh, 7, SH, L=(.05, .12), z=lambda x, y: np.maximum(0, soilz(x, y)) + .008)
    def instrip(r, n): y = r.uniform(-.8, 6.2, n); x = np.interp(y, EDGE[:, 1], EDGE[:, 0]) - .02 - 2.2 * r.random(n) ** .9; k = (x > -9.35) & ~((x > -8.5) & (y > 4.95)); return x[k], y[k]
    litter(b, 1900, instrip, 17, SH, L=(.06, .15), p=(.60, .37, .03), z=lambda x, y: soilz(x, y) + .010)
    def inlane(r, n): x = r.uniform(5.95, 7.4, n); y = r.uniform(-1.6, 5.4, n); k = r.random(n) < .022 + .978 * np.clip(np.abs((x - 6.60) / .72), 0, 1) ** 4.2; return x[k], y[k]
    litter(b, 1900, lambda r, n: (6.55 + .62 * r.random(n) ** .8, r.uniform(1.3, 5.3, n)), 21, LA, L=(.035, .085), p=(.40, .56, .04), tone=(1.05, .99, .90))
    drift = lambda x, y: np.clip(1 - (x - 6.02) / .34, 0, 1)                                          # leaves the wind has swept along the foot of the store, round the block and up to the kerb
    def swept(r, n): x = 6.0 + .42 * r.random(n) ** 2.1; y = r.uniform(4.05, 5.46, n); q = r.random(n) < .30; x = np.where(q, 6.46 + .52 * r.random(n) ** 1.5, x); y = np.where(q, 5.95 - .52 * r.random(n) ** 1.3, y); k = ~((x < 6.49) & (y > 5.44) & (y < 5.86)) & ~((x > 6.68) & (y > 5.80)); return x[k], y[k]
    litter(b, 1150, swept, 23, LA, L=(.045, .105), p=(.55, .41, .04), z=lambda x, y: T(x, y) + .035 * drift(x, y) * (.5 + .5 * np.sin(x * 31 + y * 23) ** 2), tone=(1.05, .90, .78))
    litter(b, 4600, inlane, 8, LA, L=(.030, .080), p=(.78, .20, .02), tone=(.66, .62, .57)); litter(b, 900, lambda r, n: (6.86 + .9 * r.random(n) ** 1.7, r.uniform(1.4, 5.2, n)), 19, LA, L=(.04, .09), p=(.72, .26, .02), z=lambda x, y: T(x, y) + .24 * np.clip(1 - ((x - 7.45) / .52) ** 2, 0, 1) + .05, tone=.9); litter(b, 700, lambda r, n: (r.uniform(8.4, 15.2, n), np.where(r.random(n) < .62, 5.48 + .34 * r.random(n) ** 1.5, 6.86 - .55 * r.random(n) ** 1.6)), 9, LA, L=(.040, .095), tone=(.74, .70, .64)); litter(b, 130, lambda r, n: (r.uniform(-4.2, 3.3, n), r.uniform(-.5, 8.7, n)), 10, 'roof', z=lambda x, y: 0 * x + 3.447 + (y > 3.15) * (x > -.2) * -50, L=(.025, .06), p=(.8, .2, 0)); litter(b, 60, lambda r, n: (r.uniform(3.6, 5.5, n), r.uniform(.22, 3.1, n)), 11, 'roof', z=lambda x, y: 0 * x + 2.606, L=(.025, .06), p=(.8, .2, 0))


def leafq(b, p, d, L, W, u0, droop, c):
    """small modelled leaf from the green row of the single-leaf page"""
    d3 = np.array([d[0], d[1], 0.]); s = np.array([d[1], -d[0], 0.]); t = np.linspace(0, 1, 5); V, U = np.meshgrid(t, [-.5, 0, .5]); V, U = V.T, U.T; a = .45 - droop * 1.6 * V; x = L * V; z = np.cumsum(np.concatenate([[0], np.sin(a[1:, 0]) * L / 4]))[:, None]; h = np.cumsum(np.concatenate([[0], np.cos(a[1:, 0]) * L / 4]))[:, None]
    P = np.asarray(p, float) + (h + 0 * U)[..., None] * d3 + (z + np.abs(U) * W * .30)[..., None] * Z + (U * W)[..., None] * s; b.patch(P, 'leafS', c, uv=np.stack([u0 + (.012 + V * .97) * .25, .75 + (.5 + U * .72) * .25], -1), grp='ds', flag=3, rough=.5, alpha=.1 + .15 * V)


def build(b):
    SOIL.clear()
    dig = lambda X_, Y_: ((X_ > -8.6) & (X_ < 5.5) & (Y_ > -.3)) | ((X_ > 6.2) & (X_ < 15.1) & (Y_ > 6.9))
    for x0, x1, ch in ((-13, -4, '#W'), (-4, 5, '#M'), (5, 13, '#E')):
        with b.ctx(chunk=ch): ground(b, x0, x1, -11.9, 0 if ch != '#W' else 6.4, .25, 'dirt', '5f5246', GD, cut=dig, dens=9)
    with b.ctx(chunk='#W'): ground(b, -13, -8.4, 6.4, 13.2, .6, 'dirt', '695b4b', GD, dens=5); ground(b, -8.6, 8.8, 8.9, 13.2, .8, 'dirt', '695b4b', GD, dens=4)
    ground(b, 5.4, 17.2, 0, 6.95, .25, 'dirt', '8b795f', LA, cut=lambda X_, Y_: ((X_ < 5.9) & (Y_ > 4.0)), dens=11); ground(b, 13, 17.2, -11.9, 0, .6, 'dirt', '695c4c', GD, dens=4)
    with b.ctx(chunk='#E'): ground(b, 15.0, 17.2, 6.9, 13.2, .8, 'dirt', '776854', LA, dens=4)
    # litter and dry grass, blended in by height
    n_ = lambda x, y, s, k: wob(np.stack([x, y, 0 * x], -1), s, k); west = lambda x, y: .72 * (1 - ss(-9.1, -8.7, x)) * ss(-1.6, -.6, y); lt = lambda x, y: west(x, y) + .26 + .62 * ss(-1.3, -2.2, y) * (1 - ss(-7.5, -9.5, y)) * (1 - .84 * ss(2.6, 3.4, x) * (1 - ss(5.6, 6.6, x))) + .30 * n_(x, y, 1.3, 3) + .12 * n_(x, y, .4, 5); gr = lambda x, y: .46 + .16 * ss(2.4, 3.2, x) * (1 - ss(5.2, 6.6, x)) * ss(-1.6, -2.3, y) + .22 * n_(x, y, 1.6, 8) + .16 * n_(x, y, .5, 9)
    for x0, x1, ch in ((-13, -4, '#W'), (-4, 5, '#M'), (5, 13, '#E')):
        with b.ctx(chunk=ch):
            over(b, x0, x1, -11.6, -.5 if ch != '#W' else 5.6, .25, 'straw', (1.08, 1.12, 1.18), GD, lambda x, y: gr(x, y) + .14 * ss(2.6, 3.6, x) * (1 - ss(6.0, 7.0, x)) * ss(-2.4, -4.0, y), dig); over(b, x0, x1, -11.6, -.5 if ch != '#W' else 5.6, .25, 'leafbed', (.74, .73, .72) if ch != '#W' else (.65, .63, .62), GD, lambda x, y: lt(x, y) - (.20 if ch != '#W' else .08), dig, dz=.009, us=1.5 if ch != '#W' else 1.15)
    over(b, 5.8, 15.6, -.0, 6.9, .25, 'leafbed', (1.0, .97, .92), LA, lambda x, y: np.where(x < 7.6, .62 * np.abs((x - 6.62) / .85) ** 2.3, 0) * (1 - ss(5.0, 5.5, y)) + np.where(y > 4.9, .66 * np.clip(np.abs(y - 6.05) / .52, 0, 1.4) ** 2.6, 0) * ss(8.2, 8.8, x) * (1 - .55 * ss(6.3, 6.6, y) * (1 - ss(9.7, 10.2, x))) + .24 * n_(x, y, .7, 3) - .10, dig, us=1.55)
    over(b, 7.0, 9.5, 5.25, 6.5, .25, 'plaster', 'b3a48d', LA, lambda x, y: .95 - 1.25 * np.hypot((x - 8.25) / 1.0, np.maximum(6.1 - y, 0) / .62) ** 2 + .30 * n_(x, y, .5, 12), dig, dz=.010, us=1.8)
    over(b, 7.5, 9.0, 5.50, 6.5, .25, 'crackcon', 'cabca4', LA, lambda x, y: 1.05 - 1.1 * np.hypot((x - 8.15) / .62, np.maximum(6.2 - y, 0) / .40) ** 2 + .42 * n_(x, y, .3, 14), dig, dz=.018, us=1.5)
    hard(b); shedsoil(b); fence(b); road(b); neighbours(b); plants(b)
    # where one can walk: the plot, the lane and a stretch of the road
    W_ = [((-14, -17.4, -2), (-13.6, 14, 5)), ((-14, -17.4, -2), (16, -17.0, 5)), ((15.4, -17.4, -2), (15.8, 13, 5)), ((-13.8, 6.2, -2), (-8.5, 6.6, 5)), ((8.6, 1.0, -2), (10.4, 4.9, 4)), ((7.66, -3.0, -2), (15.6, -2.7, 4))]
    for a, e in W_: b.cbox(a, e)
    d = .5; xs, ys = np.arange(-14, 16.01, d), np.arange(-17.5, 8.01, d); X_, Y_ = np.meshgrid(xs, ys); Tz = T(X_, Y_); rd = (Y_ < -11.8) & (Y_ > -15.6); Tz = np.where(rd, np.maximum(Tz, -.18), Tz); b.meta['terrain'] = dict(x0=-14, y0=-17.5, d=d, nx=len(xs), ny=len(ys), z=[round(float(v), 3) for v in Tz.reshape(-1)])


def over(b, x0, x1, y0, y1, d, mat, c, room, alpha, cut, dz=.006, us=1.0):
    """a second ground cover on top of the soil, sharing its height; the shader cuts it out along the texture's relief"""
    ground(b, x0, x1, y0, y1, d, mat, c, room, dz=dz, alpha=alpha, cut=cut, us=us)
