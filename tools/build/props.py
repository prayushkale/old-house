"""Household objects. Everything is built in local axes (x right, y away from the viewer, z up) and placed with b.at / the p, a arguments."""
from common import *

_md = os.path.expanduser('~/.cache/old-house/mod'); _uv = json.load(open(_md + '/uv.json')) if os.path.exists(_md + '/uv.json') else {}; _mc = {}
SS, BRASS = 'b7b6b0', '7d5f2e'                         # stainless steel, brass


def model(b, name, p=(0, 0, 0), a=0, sc=1.0, c=1.0, R=None, mat=None, rough=1.0, us=1.0, col=False, mul=None):
    """reduced scan; mat repaints it with one of the shared materials"""
    if name not in _mc: z = np.load(f'{_md}/{name}.npz'); _mc[name] = {k: z[k] for k in 'PNTIM'}
    q = _mc[name]; S = np.diag(np.broadcast_to(np.asarray(sc, float), 3)) if np.ndim(sc) else np.eye(3) * sc
    with b.at(p, a=a, R=(np.eye(3) if R is None else R) @ S):
        for i in np.unique(q['M']):
            m = q['I'][q['M'] == i]; u = np.unique(m); k = np.zeros(len(q['P']), int); k[u] = np.arange(len(u)); T = q['T'][u]; N = q['N'][u] @ np.linalg.inv(S) if np.ndim(sc) else q['N'][u]
            if mat: pg = mat; T = T * us
            else: e = _uv[name].get(str(i)) or next(iter(_uv[name].values())); pg = e[0]; T = np.array(e[1:3]) + T * e[3]
            b.tri(q['P'][u], N, T, k[m], pg, c, rough=rough, grp='vl', mul=None if mul is None else mul(q['P'][u]))
        if col: b.cbox(q['P'].min(0), q['P'].max(0))


# ------------------------------------------------------------------ vessels
def spin(b, p, prof, mat, c=None, seg=16, a=0, R=None, sc=1.0, **k):
    with b.at(p, a=a, R=R, sc=sc): b.lathe(prof, mat, c, seg=seg, grp=k.pop('grp', 'vl'), **k)


def ghada(b, p, s=1.0, c=SS): spin(b, p, [(0, 0), (.080, 0), (.112, .008), (.131, .026), (.137, .048), (.1375, .128), (.141, .133), (.1375, .138), (.121, .160), (.1155, .162), (.096, .184), (.064, .199), (.057, .206), (.056, .224), (.064, .236), (.078, .248), (.081, .254), (.074, .256), (.052, .240), (.047, .20)], 'steel', c, seg=26, sc=s)
def tumbler(b, p, r=.036, h=.11, c=SS, up=True, seg=12): q = [(0, 0), (r * .78, 0), (r * .86, h * .04), (r * .98, h * .97), (r, h), (r * .94, h * .985), (r * .82, h * .08), (0, h * .06)]; spin(b, p if up else np.add(p, (0, 0, h)), q, 'steel', c, seg=seg, R=None if up else rx(math.pi))
def plate(b, p, r=.13, a=None, c=SS, seg=20, R=None): spin(b, p, [(0, 0), (r * .66, 0), (r * .9, r * .11), (r, r * .13), (r * 1.005, r * .15), (r * .9, r * .14), (r * .65, r * .035), (0, r * .03)], 'steel', c, seg=seg, R=R)
def bowl(b, p, r=.08, h=.05, mat='steel', c=SS, up=True, seg=16): spin(b, p if up else np.add(p, (0, 0, h)), [(0, 0), (r * .5, 0), (r * .78, h * .3), (r * .96, h * .85), (r, h), (r * .95, h * .98), (r * .74, h * .36), (r * .45, h * .08), (0, h * .07)], mat, c, seg=seg, R=None if up else rx(math.pi))
def handi(b, p, r=.10, h=.10, c=SS, lid=False, mat='steel', seg=18, up=True):
    spin(b, p if up else np.add(p, (0, 0, h)), [(0, 0), (r * .7, 0), (r * .95, h * .16), (r, h * .5), (r * .93, h * .88), (r * .95, h * .93), (r * 1.1, h * .97), (r * 1.11, h), (r * .92, h * .985), (r * .9, h * .85), (r * .9, h * .2), (0, h * .08)], mat, c, seg=seg, R=None if up else rx(math.pi))
    if lid: spin(b, np.add(p, (0, 0, h)), [(r * 1.05, 0), (r * 1.0, h * .05), (r * .6, h * .17), (r * .12, h * .2), (r * .11, h * .3), (r * .16, h * .35), (0, h * .37)], mat, c, seg=seg)
def pan(b, p, a=0, r=.10, L=.17, c='2b2a28'):
    with b.at(p, a=a): bowl(b, (0, 0, 0), r, .045, 'steel', c); b.tube([(r * .95, 0, .038), (r + .03, 0, .046), (r + L, 0, .052)], .009, 'plastic', '1c1b1a', seg=6)


def kettle(b, p, r=.075, h=.17, c=SS):
    """milk can with a domed lid, black knob and bail"""
    spin(b, p, [(0, 0), (r * .92, 0), (r, h * .04), (r, h * .74), (r * .94, h * .80), (r * 1.03, h * .82), (r * 1.03, h * .86), (r * .82, h * .97), (r * .3, h * 1.05), (0, h * 1.06)], 'steel', c, seg=20)
    with b.at(p): b.ball((0, 0, h * 1.12), .013, 'plastic', '171615', seg=9, rows=6); b.tube([(-r, 0, h * .7), (-r * 1.18, 0, h * .85), (-r * .8, 0, h * 1.22), (0, 0, h * 1.36), (r * .8, 0, h * 1.22), (r * 1.18, 0, h * .85), (r, 0, h * .7)], .0035, 'steel', c, seg=5)


def jar(b, p, r=.045, h=.12, c='c9b27a', lid='d8a33a', lh=.02, label=None, neck=.86, rough=.6, seg=14, lr=None):
    """screw-top jar; label = page rectangle wrapped round the middle"""
    L = lr or r * (neck + .06); spin(b, p, [(0, 0), (r * .9, 0), (r, h * .04), (r, h * .84), (r * .97, h * .9), (r * neck, h * .955), (r * neck, h)], 'plastic', c, seg=seg, rough=rough)
    spin(b, np.add(p, (0, 0, h - .004)), [(L * .98, 0), (L, .002), (L, lh * .85), (L * .93, lh), (0, lh)], 'plastic', lid, seg=seg, rough=.8)
    if label: m, uv = hero(label); spin(b, p, [(r * 1.012, h * .2), (r * 1.012, h * .72)], m, None, seg=seg, uv=(uv[0], uv[1], uv[0] + (uv[2] - uv[0]), uv[3]))


def bottle(b, p, r=.035, h=.2, c='2c5f9e', cap='e8e6dc', nk=.38, sh=.62, mat='plastic', rough=.6, seg=12, label=None, R=None, grp='vl', alpha=1.0):
    with b.at(p, R=R):
        b.lathe([(0, 0), (r * .92, 0), (r, h * .02), (r, h * sh), (r * .92, h * (sh + .06)), (r * nk, h * (sh + .22)), (r * nk, h * .92)], mat, c, seg=seg, rough=rough, grp=grp); b.lathe([(r * nk * 1.2, h * .91), (r * nk * 1.2, h * .99), (0, h)], 'plastic', cap, seg=seg, grp='vl')
        if label: m, uv = hero(label); b.lathe([(r * 1.012, h * .18), (r * 1.012, h * .5)], m, None, seg=seg, uv=uv, grp='vl')


def glass(b, p, r=.034, h=.105, c='dfe9e4', al=.26, seg=12):
    """transparent tumbler: only walls, so that it stays cheap to blend"""
    th = np.linspace(0, 2 * np.pi, seg + 1); pr = np.array([(r * .8, 0), (r * .84, h * .06), (r, h)])
    for q, f in ((pr, False), (pr * [.93, 1] + [0, .004], True)):
        P = np.stack([q[:, :1] * np.cos(th), q[:, :1] * np.sin(th), np.broadcast_to(q[:, 1:], (3, seg + 1))], -1) + np.asarray(p, float); b.patch(P, 'plastic', c, flip=f, grp='gl', alpha=al, rough=.3, wrapu=True)
    spin(b, p, [(0, .003), (r * .78, .003)][::1], 'plastic', 'c4cfca', seg=seg, rough=.3); spin(b, np.add(p, (0, 0, h)), [(r * .93, -.001), (r * .965, .0012), (r, -.001)][::-1], 'plastic', 'e6eeea', seg=seg, rough=.25)


def bucket(b, p, r0=.12, r1=.155, h=.28, c='3f9fb4', flip=False, bail=True, a=0, lid=None, rough=.75, seg=22, R=None):
    with b.at(np.add(p, (0, 0, h if flip else 0)), a=a, R=rx(math.pi) if flip else R):
        k = lambda t: r0 + (r1 - r0) * t
        b.lathe([(0, .006), (r0 * .9, .006), (r0 * .93, 0), (r0, 0), (r0 * 1.01, .01), (k(.30), h * .30), (k(.31) + .003, h * .31), (k(.33) + .003, h * .33), (k(.34), h * .34), (k(.90), h * .9), (k(.90) + .008, h * .905), (k(1) + .011, h * .985), (k(1) + .008, h), (k(1) - .003, h), (k(.5) - .003, h * .5), (r0 - .004, .02), (0, .018)], 'plastic', c, seg=seg, rough=rough, grp='vl')
        if bail: b.tube([(k(.9) * math.cos(t) * 1.06, -k(.9) * 1.0 * math.sin(t), h * .92 - .02 * math.sin(t)) for t in np.linspace(0, math.pi, 11)], .0035, 'steel', '9a9890', seg=5); b.tube([(math.cos(t) * k(.9) * 1.06, -k(.9) * math.sin(t), h * .92 - .02 * math.sin(t)) for t in np.linspace(1.2, 1.94, 4)], .009, 'plastic', c, seg=6)
        if lid: b.lathe([(r1 + .014, h - .012), (r1 + .016, h), (r1 * .9, h + .012), (0, h + .010)], 'plastic', lid, seg=seg, rough=rough, grp='vl')


def mug(b, p, a=0, r=.055, h=.105, c='d9468f', R=None):
    with b.at(p, a=a, R=R): b.lathe([(0, 0), (r * .8, 0), (r * .84, h * .04), (r, h * .97), (r * 1.06, h), (r * .94, h * .99), (r * .78, h * .07), (0, h * .06)], 'plastic', c, seg=16, rough=.7, grp='vl'); b.tube([(r * .96, 0, h * .86), (r * 1.45, 0, h * .84), (r * 1.6, 0, h * .66), (r * 1.5, 0, h * .3)], .006, 'plastic', c, seg=6)


def tub(b, p, r=.19, h=.12, c='7aa06e', a=0, mat='plastic', rough=.75): spin(b, p, [(0, 0), (r * .72, 0), (r * .78, .006), (r * .96, h * .93), (r * 1.06, h * .97), (r * 1.06, h), (r * .95, h * .99), (r * .74, .014), (0, .012)], mat, c, seg=24, rough=rough)


def lattice(b, p, r0=.075, r1=.10, h=.12, c='c2296a', n=16, handle=True, a=0):
    """little plastic basket with slotted sides"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        spin(b, (0, 0, 0), [(0, .003), (r0, .003), (r0 * 1.02, .012), (r0 * 1.02, .018)], 'plastic', c, seg=n)
        for t in (0, .45, .95): r = r0 + (r1 - r0) * t; b.lathe([(r - .002, h * t), (r + .003, h * t), (r + .004, h * (t + .09)), (r - .001, h * (t + .09)), (r - .002, h * t)], 'plastic', c, seg=n, crease=20)
        for k in range(n): q = 2 * math.pi * k / n; b.bar((r0 * math.cos(q), r0 * math.sin(q), .01), (r1 * math.cos(q), r1 * math.sin(q), h * .97), .010, .002, 'plastic', c, up=(math.cos(q), math.sin(q), 0), r=0)
        if handle: b.tube([(r1 * math.cos(t), 0, h + r1 * 1.05 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .0045, 'plastic', c, seg=5)


def crate(b, p, a=0, w=.5, d=.34, h=.26, c='2d5fae', t=.012, R=None):
    with b.at(p, a=a, R=R), b.ctx(grp='vl'):
        b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, t), 'plastic', c, r=.002)
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((sx * (w / 2 - .035), sy * (d / 2 - .035), 0), (sx * w / 2, sy * d / 2, h), 'plastic', c, r=.004)
        for z in (.05, .115, .18, h - .035):
            for sy in (-1, 1): b.box((-w / 2 + .03, sy * (d / 2 - t), z), (w / 2 - .03, sy * d / 2, z + .03), 'plastic', c, r=.002)
            for sx in (-1, 1): b.box((sx * (w / 2 - t), -d / 2 + .03, z), (sx * w / 2, d / 2 - .03, z + .03), 'plastic', c, r=.002)
        for k in np.linspace(-w * .3, w * .3, 4): [b.box((k - .009, sy * (d / 2 - t * .8), .02), (k + .009, sy * d / 2 - sy * .001, h - .01), 'plastic', c, r=.001) for sy in (-1, 1)]


# ------------------------------------------------------------------ paper, boxes, books
def sheetp(b, p, w=.21, h=.3, a=0, c='e9e6db', mat='plain', name=None, bump=.006, seed=0, n=5, uv=None, two=False):
    """a sheet of paper lying about, slightly crumpled"""
    if name: mat, uv = hero(name); c = None
    U, V = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n)); t = math.radians(a); x, y = U * w, V * h; z = bump * (np.abs(wob(np.stack([U * w * 6 + seed, V * h * 6, 0 * U], -1), 1, seed)) + 1.4 * (U ** 2 + V ** 2) * np.abs(np.sin(seed + 3 * U)))
    P = np.stack([p[0] + x * math.cos(t) - y * math.sin(t), p[1] + x * math.sin(t) + y * math.cos(t), p[2] + .0015 + z], -1); b.patch(P, mat, c, uv=uv, grp='ds' if two else 'vl')


def papers(b, area, z, n, seed=0, cols=('ebe8de', 'e3dfd0', 'd9d2bb', 'f0eee6'), news=.35, size=(.15, .30), dz=.004, bump=.008):
    r = np.random.default_rng(seed)
    for i in range(n):
        w = r.uniform(*size); h = w * r.uniform(1.1, 1.45); m = r.random() < news; sheetp(b, (r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), z + dz * i), w, h, r.uniform(0, 360), 1.0 if m else cols[r.integers(len(cols))], 'newsprint' if m else 'plain', bump=bump, seed=seed * 7 + i, n=4)


def liner(b, x0, x1, y0, y1, z, drop=0.0, seed=0, c=1.0):
    """newspaper spread on a shelf, hanging a little over the front edge"""
    nx = max(4, int((x1 - x0) / .09)); s = np.linspace(x0, x1, nx); e = .012 * wob(np.stack([s, 0 * s, 0 * s], 1), .15, seed); y = np.array([y1, (y0 + y1) / 2, y0 + .01, y0 - .004, y0 - .008]); zz = np.array([.0015, .003, .003, 0, -drop])
    P = np.stack([np.stack([s, np.full(nx, y_) + (0 if k < 3 else e * .2), z + z_ + (e * (k == 4)) + .0015 * wob(np.stack([s, 0 * s + y_, 0 * s], 1), .1, seed + 2)], 1) for k, (y_, z_) in enumerate(zip(y, zz))])[::-1]
    if not drop: P = P[2:]
    b.patch(P, 'newsprint', c, grp='vl', uo=(seed * .31, seed * .17))


def carton(b, p, w, d, h, a=0, name=None, c='a98660', flaps=False, R=None, tape=True, inner=None, col=False):
    """cardboard box; name = printed side"""
    with b.at(p, a=a, R=R), b.ctx(grp='vl'):
        if name: m, uv = hero(name)
        if not flaps:
            if name: b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), m, None, r=.002, uvf={k: uv for k in 'xXyYZz'})
            else: b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'plain', c, r=.003); tape and b.box((-w / 2 - .0008, -.03, -.0005), (w / 2 + .0008, .03, h + .001), 'plain', 'b59a6e', r=0, rough=.4)
        else:
            t = .004
            for (x0, x1, y0, y1, fc) in ((-w / 2, w / 2, -d / 2, -d / 2 + t, 'y'), (-w / 2, w / 2, d / 2 - t, d / 2, 'Y'), (-w / 2, -w / 2 + t, -d / 2, d / 2, 'x'), (w / 2 - t, w / 2, -d / 2, d / 2, 'X')): b.box((x0, y0, 0), (x1, y1, h), m if name else 'plain', None if name else c, r=.001, uvf={fc: uv} if name else None)
            b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, t), 'plain', c, r=0)
            for (o, u, v, L, D) in (((-w / 2, -d / 2, h), (1, 0, 0), (0, -.75, .55), w, d * .45), ((w / 2, d / 2, h), (-1, 0, 0), (0, .8, .35), w, d * .45), ((-w / 2, d / 2, h), (0, -1, 0), (-.8, 0, .45), d, w * .3), ((w / 2, -d / 2, h), (0, 1, 0), (.85, 0, -.35), d, w * .3)):
                o, u, v = map(np.array, (o, u, unit(v))); q = np.array([[o, o + u * L], [o + v * D, o + u * L + v * D]], float); b.patch(q, 'plain', c, grp='ds')
            if inner: b.box((-w / 2 + t, -d / 2 + t, h * .55), (w / 2 - t, d / 2 - t, h * .6), 'plain', inner, r=0)
        if col: b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, h))


def book(b, p, w=.15, h=.21, t=.02, a=0, c='7a2f2a', R=None):
    with b.at(p, a=a, R=R), b.ctx(grp='vl'): b.box((-w / 2, -h / 2, .0), (w / 2, h / 2, .0018), 'plain', c, r=0); b.box((-w / 2, -h / 2, t - .0018), (w / 2, h / 2, t), 'plain', c, r=0); b.box((-w / 2, -h / 2, 0), (-w / 2 + .002, h / 2, t), 'plain', c, r=0); b.box((-w / 2 + .002, -h / 2 + .003, .0018), (w / 2 - .004, h / 2 - .003, t - .0018), 'plain', 'd8cfb4', r=0)


def tin(b, p, r=.05, h=.1, c='a03a2c', name=None, lid=SS, seg=16, R=None, rough=.6):
    with b.at(p, R=R), b.ctx(grp='vl'):
        if name: m, uv = hero(name); b.lathe([(r, .004), (r, h - .004)], m, None, seg=seg, uv=uv, rough=rough)
        else: b.lathe([(r, .004), (r, h - .004)], 'metalpaint', c, seg=seg, rough=rough)
        b.lathe([(0, 0), (r * 1.02, 0), (r * 1.025, .005), (r, .006)], 'steel', lid, seg=seg); b.lathe([(r, h - .006), (r * 1.025, h - .005), (r * 1.02, h), (r * .94, h - .002), (0, h - .004)], 'steel', lid, seg=seg)


# ------------------------------------------------------------------ cloth
def heap(b, p, w, d, h, c, seed=0, a=0, mat='cloth', uv=None, n=None, us=1.0, fold=1.0, grp='vl', k=2.2):
    """pile of crumpled cloth, plastic or paper: one of the simulated piles; loose matter gets a plain low mound"""
    if mat == 'plastic': mat = 'poly'
    if mat in ('litter2', 'litter', 'mud', 'dirt') or uv is not None: return mound(b, p, w, d, h, c, seed, a, mat, uv, n or 13, us, grp, k)
    k_ = (4, 1, 2, 4, 1, 5)[seed % 6] if h / max(w, d) < .32 else (0, 2, 3, 5, 1, 0)[seed % 6]; wad(b, (p[0], p[1], p[2] - .004), w * 1.08, d * 1.08, h * 1.05, c, k=k_, a=a + seed * 67, mat=mat, lv=0 if max(w, d) > .30 else 1, us=us)


def flop(b, p, w, L, h, c, mat='poly', a=0, seed=0, nu=25, nv=19, us=1.0, crease=.5, s=.15, k=3.2, R=None, col=None):
    """limp sack, sheet or coat lying where it fell: uneven outline, creases running through; col(u, v) tints it, u and v from -1 to 1"""
    U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv)); g = lambda t, i: .5 * np.sin(t * 2.3 + seed * 3.7 + i * 2.1) + .3 * np.sin(t * 5.1 + seed * 6.3 + i) + .2 * np.sin(t * 9.7 + seed * 1.9 + i * 3)
    X_ = w / 2 * (U + .16 * U ** 2 * np.where(U > 0, g(V, 0), g(V, 1))) * (1 - .10 * U ** 2 * V ** 2); Y_ = L / 2 * (V + .16 * V ** 2 * np.where(V > 0, g(U, 2), g(U, 3))) * (1 - .10 * U ** 2 * V ** 2); e = np.clip((1 - np.abs(U) ** k) * (1 - np.abs(V) ** k), 0, 1) ** .55; q = np.stack([X_, Y_, 0 * X_], -1); r = ridge(q, s, seed + 1)
    P = np.stack([X_, Y_, .003 + h * e * np.clip(.62 + .55 * crease * r + .16 * wob(q, .4, seed + 2), .10, 1.25)], -1); m = np.clip(.80 + .30 * r * crease * 2 - .34 * (1 - e), .30, 1.12)[..., None] * (1 if col is None else col(U, V))
    with b.at(p, a=a, R=R): b.patch(P, mat, c, grp='vl', us=us, mul=np.broadcast_to(m, P.shape))


def folded(b, p, w, d, h, n, c, mat='cloth', a=0, seed=0, R=None, us=1.0, nx=15, jig=.014, crease=.007, sag=.02, dark=.42):
    """cloth or an empty sack folded flat: one sheet going to and fro n times, its rounded edges to the front (local -y)"""
    r = np.random.default_rng(seed); t = h / n; Q = []; m = 7
    for k in range(n):
        f_, g_ = -d / 2 + r.normal(0, jig), d / 2 + r.normal(0, jig); s = np.linspace(0, 1, m); ys = g_ + (f_ - g_) * s if k % 2 == 0 else f_ + (g_ - f_) * s; Q += [(y, t * (k + .5), k) for y in ys]; sg = -1 if k % 2 == 0 else 1
        if k < n - 1: Q += [(ys[-1] + sg * t * .62 * math.sin(q), t * (k + 1 - .5 * math.cos(q)), k + .5) for q in np.linspace(0, math.pi, 7)[1:-1]]
    Q = np.array(Q); x = np.linspace(-.5, .5, nx); X_, Y_ = np.meshgrid(x * w, Q[:, 0]); Z_ = Q[:, 1:2] + 0 * X_; k_ = Q[:, 2:3]; q = np.stack([X_, Y_ + k_ * .013, .3 * k_ * t + 0 * X_], -1)
    X_ = X_ * (1 + .05 * wob(np.stack([k_ * .37 + 0 * X_, 0 * X_, 0 * X_], -1), 1, seed)) + .012 * wob(q, .25, seed + 3); Y_ = Y_ + .012 * wob(q * [1, .2, 1], .16, seed + 1); Z_ = np.maximum(Z_ + crease * np.clip(ridge(q, .11, seed), -1, 1) * np.minimum(1, k_ + .4) - sag * (Z_ / h) * (2 * np.abs(X_) / w) ** 3, .002)
    e = np.minimum(np.abs(Y_ + d / 2), 1) ; mu = dark + (1.05 - dark) * np.maximum(np.exp(-np.clip(e, 0, 1) / .05), (k_ > n - 1.4) * 1.0) * np.clip(.90 + .16 * ridge(q, .11, seed), .6, 1.1)
    with b.at(p, a=a, R=R): b.patch(np.stack([X_, Y_, Z_], -1), mat, c, grp='ds', us=us, mul=np.repeat(mu[..., None], 3, -1))


def limpsack(b, p, L, W, t, c, mat='woven', a=0, R=None, seed=0, bend=None, us=2.0, nx=29, ns=20, ear=.05, amp=.012, col=None):
    """empty sack lying along local x: two skins sewn together at the ends, stiff corners, creases running in from them; bend(x, y) lays it over what is underneath"""
    u, th = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(2 * np.pi, 0, ns + 1)); y = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .55; z = np.sin(th); e = np.clip(1 - np.abs(u) ** 5, 0, 1) ** .6
    X_ = L / 2 * u * (1 + ear * np.abs(y) ** 3); Y_ = W / 2 * y * (1 - .07 * (1 - u ** 2) + .03 * np.sin(5 * u + seed)); q = np.stack([X_, Y_, 0 * X_], -1); w_ = np.clip(ridge(q, .15, seed), -1.2, 1); Z_ = t / 2 * z * e * (1 + .25 * wob(q, .30, seed)) + amp * w_ * (.5 + .5 * np.abs(u))
    if bend is not None: Z_ = Z_ + bend(X_, Y_)
    m = np.repeat(np.clip(.92 + .16 * w_, .6, 1.1)[..., None], 3, -1)
    with b.at(p, a=a, R=R): b.patch(np.stack([X_, Y_, Z_], -1), mat, c, grp='ds', us=us, mul=m if col is None else m * col(u, y))


def crumple(b, p, w, d, h, c, mat='poly', a=0, seed=0, seg=20, rows=12, us=1.0, k=.30, s=.55):
    """screwed-up ball of plastic or paper"""
    t = np.linspace(0, 2 * np.pi, seg + 1); f = np.linspace(-.40 * np.pi, .5 * np.pi, rows)[:, None]; D = np.stack(np.broadcast_arrays(np.cos(f) * np.cos(t), np.cos(f) * np.sin(t), np.sin(f)), -1); r = ridge(D + seed, s, seed); P = D * (1 + k * r)[..., None] * [w / 2, d / 2, h * .56] + [0, 0, h * .46]; P[..., 2] = np.maximum(P[..., 2], .002)
    with b.at(p, a=a): b.patch(P, mat, c, wrapu=True, grp='vl', us=us, mul=np.repeat(np.clip(.78 + .34 * r - .25 * np.clip(-D[..., 2], 0, 1), .3, 1.12)[..., None], 3, -1))


def mound(b, p, w, d, h, c, seed=0, a=0, mat='litter2', uv=None, n=13, us=1.0, grp='vl', k=2.2):
    U, V = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); X_ = U * np.sqrt(1 - .5 * V * V); Y_ = V * np.sqrt(1 - .5 * U * U); r = np.sqrt(X_ ** 2 + Y_ ** 2); th = np.arctan2(V, U); e = 1 + .14 * np.sin(th * 3 + seed) + .09 * np.sin(th * 5 + seed * 2.3); q = np.clip(1 - np.clip(r, 0, 1) ** k, 0, 1); f = wob(np.stack([U * w * 1.3 + seed, V * d * 1.3, 0 * U], -1), .3, seed)
    P = np.stack([X_ * w / 2 * e, Y_ * d / 2 * e, np.maximum(h * q ** .8 * (1 + .18 * f), .002)], -1)
    with b.at(p, a=a): b.patch(P, mat, c, uv=uv, grp=grp, us=us, mul=np.repeat(np.clip(.86 + .12 * f + .1 * q, .5, 1.15)[..., None], 3, -1))


def _soft(name):
    key = ('soft', name)
    if key not in _mc: z = np.load(f'{_md}/{name}.npz'); _mc[key] = {k_: z[k_] for k_ in z.files}
    return _mc[key]


def ridge(P, s, seed=0, n=3):
    """creased noise, about -1 .. 1, sharp along the lines where folds meet"""
    P = np.asarray(P, float) * [1, 1, .55]; q = np.stack([wob(P, s * 2.2, seed + 40 + i) for i in range(3)], -1) * s * .35; return sum(.45 ** i * (1 - 1.7 * np.sqrt(wob(P + q, s * .55 ** i * 1.6, seed + 7 * i) ** 2 + .012)) for i in range(n)) / 1.4


def _crush(P, N, T, A, S_, I, k, s, seed, fine):
    """press sharp creases into a simulated bag; fine halves its edges first"""
    if fine:
        E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); n, t = len(P), len(I); m = [n + inv[i * t:(i + 1) * t] for i in range(3)]; h = lambda q: np.concatenate([q, (q[u[:, 0]] + q[u[:, 1]]) / 2])
        L = P[u[:, 1]] - P[u[:, 0]]; bend = ((L * N[u[:, 0]]).sum(1) - (L * N[u[:, 1]]).sum(1))[:, None] * (N[u[:, 0]] + N[u[:, 1]]) / 16; P2 = h(P); P2[n:] += bend; P, N, T, A, S_ = P2, h(N), h(T), h(A), np.concatenate([S_, S_[u[:, 0]]]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        I = np.concatenate([np.stack([I[:, 0], m[0], m[2]], 1), np.stack([m[0], I[:, 1], m[1]], 1), np.stack([m[2], m[1], I[:, 2]], 1), np.stack(m, 1)])
    r = ridge(P, s, seed); key = np.unique(np.round(P * 1500).astype(int), axis=0, return_inverse=True)[1].ravel(); P = P + N * (k * r)[:, None]; fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); M_ = np.zeros((key.max() + 1, 3)); [np.add.at(M_, key[I[:, j]], fn) for j in range(3)]; N = M_[key]; return P, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12), T, np.clip(A + .28 * r, 0, 1), S_, I


def soft(b, name, p, size=None, a=0, mat='poly', c='dcdcd6', us=1.0, lv=1, rough=1.0, sh=(.40, .66), grp='ds', R=None, cs=None, front=0.0, print_=None, mul=None, crush=0.0, cr=.13, seed=0, fine=False):
    """simulated bag, sack, pile or drape (soft.py). size = (width, depth, height), 0 keeps a proportion; cs = colours or fabric names of the pieces; print_ = fabric wrapped round the front;
    front pushes a hanging bag clear of the wall behind it"""
    H = _soft(name); P, N, T, A, S_, I = (H[k + str(lv)] for k in 'PNTASI'); P = P.astype(float); N = N.astype(float); lo, hi = H['P0'].min(0), H['P0'].max(0); e = hi - lo
    if name.startswith(('bagH', 'drape', 'sheet')): e = np.array([e[0], e[1], -lo[2]])
    s = np.ones(3) if size is None else np.array([q / e_ if q else 0 for q, e_ in zip(size, e)], float)
    s[s == 0] = s[s > 0].mean() if (s > 0).any() else 1
    P = P * s; N = N / s; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    if crush or fine: P, N, T, A, S_, I = _crush(P, N, T, A, S_, I, crush, cr, seed, fine)
    if front: P[:, 1] -= front * np.clip(-P[:, 2] / (.22 * max(-P[:, 2].min(), .01)), 0, 1) ** .8
    m = np.repeat((sh[0] + sh[1] * A)[:, None], 3, 1) if mul is None else np.repeat((sh[0] + sh[1] * A)[:, None], 3, 1) * mul(P); T = T.astype(float)
    with b.at(p, a=a, R=R):
        for k in range(int(S_.max()) + 1):
            t = I[S_[I[:, 0]] == k]
            if not len(t): continue
            u = np.unique(t); q = np.zeros(len(P), int); q[u] = np.arange(len(u)); c_ = c if cs is None else cs[k % len(cs)]; pg = print_ or (c_ if isinstance(c_, str) and c_ in HR else None)
            if pg:
                mt, uv = hero(pg); W = T[:, 0].max() / 2 if print_ else 1
                if print_: x_ = np.where(T[u, 0] >= W, (T[u, 0] - W) / W, 1 - T[u, 0] / W); y_ = np.clip(T[u, 1] / max(T[:, 1].max(), 1e-6), 0, 1)
                else: q0, q1 = T[u].min(0), T[u].max(0); x_, y_ = ((T[u] - q0) / np.maximum(q1 - q0, 1e-6)).T
                Q = np.stack([uv[0] + (uv[2] - uv[0]) * np.clip(x_, 0, 1), uv[3] + (uv[1] - uv[3]) * y_], 1); b.tri(P[u], N[u], Q, q[t], mt, None, rough=rough, grp=grp, mul=m[u])
            else: b.tri(P[u], N[u], T[u] * s[:2].mean() / np.array(M[mat]['tile']) * us + .13 * k, q[t], mat, c_, rough=rough, grp=grp, mul=m[u])


def pbag(b, p, w, L, c, seed=0, a=0, mat='plastic', d=.6, c2=None, name=None, print_=None, **k):
    """full carrier bag hanging from the point p"""
    n = name or f'bagH{seed % 4}'; soft(b, n, p, (w, w * d * 1.15, L), a, 'poly' if mat == 'plastic' else mat, c, lv=0 if w * L > .11 or k else 1, front=w * d * .5, print_=print_, seed=seed, **k)
    with b.at(p, a=a):
        for s_ in (-1, 1): b.tube([(s_ * w * .03, -.012, .012), (s_ * w * .10, -.012, .05), (s_ * .010, -.003, .085)], [.009, .006, .004], 'poly' if mat == 'plastic' else mat, c, seg=5, grp='vl')
    if c2:
        with b.at(p, a=a): t = np.linspace(-.5, .5, 6); b.patch(np.stack([np.stack([t * w * .55, -w * d * 1.02 + w * .16 * (2 * t) ** 2, 0 * t + z], 1) for z in (-L * .72, -L * .60, -L * .48)]), 'poly', c2, grp='ds')


def standbag(b, p, w, d, h, c, seed=0, a=0, print_=None, lv=0):
    """carrier bag standing on its own contents, closed at the top, with a cut-out handle"""
    n = f'bagS{seed % 3}'; soft(b, n, p, (w, d, h), a, 'poly', c, lv=lv, print_=print_, mul=lambda P: np.stack([1 - .0 * P[:, 2]] * 3, 1)); r = np.random.default_rng(seed + 5); th = np.linspace(0, 2 * np.pi, 23); s = lambda v, q: np.sign(v) * np.abs(v) ** q
    O = np.stack([.36 * w * s(np.cos(th), .55), 0 * th, .018 + np.where(np.sin(th) > 0, .085, .075) * s(np.sin(th), .60)], 1); H_ = np.stack([.052 * s(np.cos(th), .8), 0 * th, .052 + .016 * np.sin(th)], 1); O[:, 1] = .012 * np.sin(O[:, 0] / w * 9 + seed) - .02 * O[:, 2]; H_[:, 1] = .010 * np.sin(H_[:, 0] / w * 9 + seed)
    with b.at(p, a=a), b.at((0, 0, h * .955), R=rx(r.normal(0, .12))): b.patch(np.stack([O, (O + H_) / 2 + [0, .004, 0], H_]), 'poly', c, grp='ds')


def pile(b, p, w, d, h, cs, k=0, a=0, lv=0):
    """a shelf compartment stuffed with clothes; cs = colours or fabric names, one per piece"""
    soft(b, f'pile{k % 4}', p, (w, d, h), a, 'cloth', None, us=1.0, lv=lv, cs=cs, sh=(.30, .95))


def wad(b, p, w, d, h, c, k=0, a=0, mat='cloth', lv=0, us=1.0, sh=(.34, .84), **kw):
    """one crumpled garment, quilt or plastic sheet, w x d x h, lying at p"""
    soft(b, f'wad{k % 6}', p, (w, d, h), a, mat, c, us=us, lv=lv, sh=sh, **kw)


def hang(b, x, z, w, L, c, mat='cloth', y=0.0, seed=0, uv=None, folds=2.5, amp=.022, top=.35, us=1.0, nz=10, hook=True, grp='ds', flare=1.25):
    """garment hanging from a hook at (x, z), in front of the wall plane y = 0"""
    r = np.random.default_rng(seed); lean = r.normal(0, .03); w1 = w * flare
    n = int(folds * 7) + 2; s = np.linspace(-.5, .5, n); t = np.linspace(0, 1, nz)[:, None]; k = top + (1 - top) * np.clip(1 - t, 0, 1) ** .55; wd = w * k + (w1 - w) * (1 - t); ph = s * folds * 2 * np.pi + seed; am = amp * (.55 + .7 * (1 - t)); X_ = x + s * wd + lean * (1 - t); hem = .03 * np.sin(ph * .7 + seed) + .05 * (np.abs(s) * 2) ** 2 * np.sin(seed * 3.1)
    Y_ = y - .02 - am * (1 + np.sin(ph + .6 * np.sin(3 * t + seed))) ; Z_ = z - L * (1 - t) + hem * (1 - t) - .035 * (2 * np.abs(s)) ** 1.5 * t; P = np.stack(np.broadcast_arrays(X_, Y_, Z_), -1); T = None
    if uv is not None: T = np.stack(np.broadcast_arrays(uv[0] + (uv[2] - uv[0]) * (s + .5), uv[3] + (uv[1] - uv[3]) * t), -1)
    b.patch(P, mat, c, uv=T, grp=grp, us=us)
    if hook: b.rod((x, y, z + .01), (x, y - .045, z + .02), .003, 'steel', '4a453d', seg=5)


def garment(b, x, z, c, kind='shirt', y=0.0, seed=0, L=None, w=.38, mat='cloth', hook=True):
    """shirt or pair of trousers on a peg at (x, z) in front of the wall plane y = 0, put together from simulated hanging cloth"""
    r = np.random.default_rng(seed + 900); L = L or (.72 if kind == 'shirt' else .98); c_ = np.array(hexc(c)) if isinstance(c, str) else c
    def part(dx, dz, w_, l, tilt=0.0, dy=0.0, d=.12, k=1.0, flip=0):
        with b.at((x + dx, y - .012 - d / 2 + dy, z + dz), R=ry(math.radians(tilt))): soft(b, 'sheet0', (0, 0, 0), (w_, d, l), 180 * flip, mat, tuple(c_ * k), lv=1, sh=(.34, .84))
    g = 1 if r.random() < .5 else -1; fl = int(r.integers(0, 2))
    if kind == 'shirt':
        part(0, .01, w, L, r.normal(0, 1.5), 0, .13, flip=fl); part(g * w * .16, -.03, w * .46, L * r.uniform(.70, .86), -g * r.uniform(4, 9), -.05, .075, .95, 1 - fl); part(-g * w * .20, -.05, w * .36, L * r.uniform(.50, .66), g * r.uniform(2, 7), -.035, .065, .97, fl)
    else:
        part(0, .01, w * .92, L * .96, r.normal(0, 2) + 2 * g, 0, .13, flip=fl); part(g * w * .14, -.06, w * .60, L * .94, -g * r.uniform(3, 6), -.045, .09, .95, 1 - fl)
    crumple(b, (x, y - .055, z - .045), .13, .09, .09, c, mat, seed=seed, seg=14, rows=8)
    if hook: b.rod((x, y, z + .012), (x, y - .065, z + .026), .0035, 'steel', '4a453d', seg=5)


def sack(b, p, w=.42, d=.34, h=.6, c='dcd8cc', seed=0, a=0, mat='woven', tie=True, name=None, neck=.32, slump=.14, col=False, **k):
    if not name and w > .20:
        soft(b, f'bagK{seed % 4}' if tie else f'sackO{seed % 2}', p, (w, d, h), a + seed * 40, mat, c, lv=0 if h > .42 else 1)
        if col:
            with b.at(p, a=a): b.cbox((-w * .42, -d * .42, 0), (w * .42, d * .42, h * .8))
        return
    with b.at(p, a=a): bag(b, w, d, h, mat if not name else hero(name)[0], c if not name else None, seed=seed, neck=neck, tie=tie, slump=slump, uv=hero(name)[1] if name else None, **k); col and b.cbox((-w * .42, -d * .42, 0), (w * .42, d * .42, h * .8))


# ------------------------------------------------------------------ furniture
def legs(b, w, d, h, t=.045, mat='doorwood', c='4a2c22', inset=.02, taper=0):
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * (w / 2 - t / 2 - inset), sy * (d / 2 - t / 2 - inset); b.box((x - t / 2, y - t / 2, 0), (x + t / 2, y + t / 2, h), mat, c, r=.004, skip='Z', rot=1)


def table(b, p, w=1.2, d=.6, h=.76, a=0, top='tabwood', tc='8a5a3c', leg='doorwood', lc='4a2c22', t=.03, lt=.05, apron=.09, col=True, edge=None):
    with b.at(p, a=a), b.ctx(grp='vl'):
        b.box((-w / 2, -d / 2, h - t), (w / 2, d / 2, h), top, tc, r=.004); edge and b.box((-w / 2 - .003, -d / 2 - .003, h - t + .002), (w / 2 + .003, d / 2 + .003, h - .004), 'doorwood', edge, r=.002, skip='Zz'); legs(b, w, d, h - t, lt, leg, lc)
        if apron: [b.box((-w / 2 + .04, sy * (d / 2 - .04) - .01, h - t - apron), (w / 2 - .04, sy * (d / 2 - .04) + .01, h - t), leg, lc, r=.002) for sy in (-1, 1)]; [b.box((sx * (w / 2 - .04) - .01, -d / 2 + .04, h - t - apron), (sx * (w / 2 - .04) + .01, d / 2 - .04, h - t), leg, lc, r=.002) for sx in (-1, 1)]
        if col: b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, h))


def strap(b, P, S, w, t, mat, c, mul=None, **k):
    """flat bar with rounded edges along the points P; S = direction of its width, w and t may change along it"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.broadcast_to(np.asarray(S, float), (n, 3)); S = S - (S * T).sum(1, keepdims=True) * T; S = S / np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(T, S)
    x, y = np.array([1, 1, .84, -.84, -1, -1, -.84, .84, 1]), np.array([-.42, .42, 1, 1, .42, -.42, -1, -1, -.42]); w = np.broadcast_to(np.asarray(w, float), n)[:, None, None] / 2; t = np.broadcast_to(np.asarray(t, float), n)[:, None, None] / 2
    Q = P[:, None] + S[:, None] * x[None, :, None] * w + N[:, None] * y[None, :, None] * t; b.patch(Q, mat, c, wrapu=True, grp='vl', mul=None if mul is None else mul(Q), **k)
    for e, fl in ((0, False), (-1, True)): q = Q[e][[1, 2, 3, 4, 0, 7, 6, 5]].reshape(2, 4, 3); b.patch(q, mat, c, flip=fl, grp='vl', mul=None if mul is None else mul(q), **k)


def chair(b, p, a=0, c='4b2c20', rough=.8, dirt=.25, sc=1.0, dust=0.0, dc=(.42, .41, .38), arch=False):
    """moulded plastic armchair: dished seat, low back with cross slots, arms running into splayed legs. The back is at local +y; dust settles on whatever faces up"""
    base = s2l(np.array(hexc(c))); dc = np.asarray(dc) / np.maximum(base, .004)
    def shade(up=0.0):
        def f(P):
            z = P[..., 2]; w_ = wob(P, .16, 3); d = np.clip(dust * (up * np.ones_like(z) + .9 * np.exp(-((z - .665) / .022) ** 2) + .7 * np.exp(-((z - .81) / .022) ** 2)) * (.62 + .5 * wob(P, .10, 7)), 0, .85)[..., None]; k = (1 - dirt * np.clip(1 - z / .5, 0, 1) - dirt * .5 * np.clip(w_, 0, 1.4))[..., None]; return k * (1 - d) + dc * d
        return f
    k = dict(rough=rough, us=2.5); s = lambda t: t * t * (3 - 2 * t)
    with b.at(p, a=a, sc=sc), b.ctx(grp='vl'):
        U, V = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9)); hw = .222 - .018 * (V + 1) / 2; X_ = hw * U * (1 - .03 * V ** 4); Y_ = -.215 + .43 * (V + 1) / 2 - .012 * (1 - U ** 2) * (V < -.9); Z_ = .437 - .016 * (1 - U ** 2) * (1 - V ** 2) - .010 * np.clip(-V - .6, 0, 1) + .012 * np.clip(V - .5, 0, 1); q = np.stack([X_, Y_, Z_], -1); b.patch(q, 'plastic', c, mul=shade(.55)(q), **k); b.patch(q - [0, 0, .007], 'plastic', c, flip=True, mul=shade()(q), **k)
        rim = np.concatenate([q[0], q[1:, -1], q[-1, :-1][::-1], q[1:-1, 0][::-1]]); m = len(rim); lip = np.stack([np.concatenate([rim, rim[:1]]) * [1.012, 1.012, 1] - [0, 0, .056], np.concatenate([rim, rim[:1]]) * [1.012, 1.012, 1] - [0, 0, .004], np.concatenate([rim, rim[:1]])]); b.patch(lip, 'plastic', c, mul=shade(.15)(lip), **k)
        # back: leans, wraps round the sitter, five cross slots
        us = np.array([-1, -.95, -.84, -.72, -.36, 0, .36, .72, .84, .95, 1]); sl = [z for i in range(7) for z in (.500 + .034 * i, .5115 + .034 * i)]; zs = np.array([.432, .470] + sl + [.738, .765, .788, .803, .812]); U, Z_ = np.meshgrid(us, zs); h_ = (Z_ - .432) / .380; w_ = .190 + .040 * h_; rd = np.clip((h_ - .86) / .14, 0, 1); w_ = w_ * (1 - .10 * rd ** 2.2); Y_ = .205 + .090 * h_ - .046 * U ** 2 * (.35 + .65 * h_)
        q = np.stack([w_ * U, Y_, Z_ + .016 * U ** 2 * np.sin(np.pi * np.clip(h_, 0, .86) / .86) - .020 * np.abs(U) ** 6 * rd], -1); mk = np.ones((len(zs) - 1, len(us) - 1), bool)
        for i in range(0 if arch else 7): mk[2 + 2 * i, 3:7] = False
        if arch: q = np.stack([.212 * U * np.sqrt(np.clip(1 - .80 * np.clip(h_, 0, 1) ** 3.2, .05, 1)), Y_ + .012, .432 + .400 * h_ - .030 * U ** 2 * h_ ** 2], -1)          # round-headed back with a moulded basket pattern
        bm = 'woven' if arch else 'plastic'; b.patch(q, bm, c, mask=mk, mul=shade()(q), **k); b.patch(q + [0, .010, 0], bm, c, flip=True, mask=mk, mul=shade()(q), **k)
        e_ = np.concatenate([q[:, 0], q[-1, 1:-1], q[::-1, -1]]) + [0, .005, 0]; b.tube(e_, .0095, 'plastic', c, seg=6, mul=None, **k)
        for g in (-1, 1):
            # front leg, arm support and arm in one piece
            t = np.linspace(0, 1, 6)[:, None]; A = np.array([g * .262, -.262, 0]) * (1 - t) + np.array([g * .236, -.208, .43]) * t; B_ = np.array([(g * .240, -.196, .50), (g * .248, -.186, .565), (g * .253, -.166, .610), (g * .255, -.125, .634), (g * .255, -.06, .642), (g * .252, .03, .640), (g * .245, .12, .634), (g * .230, .19, .626), (g * .212, .236, .618)]); L = np.concatenate([A, B_]); w = np.r_[np.linspace(.048, .072, 6), .064, .060, .060, .064, .066, .066, .062, .054, .044]; th = np.r_[np.linspace(.040, .056, 6), .048, .040, .034, .027, .023, .022, .022, .022, .022]
            b_ = L; strap(b, b_, (1, 0, 0), w, th, 'plastic', c, mul=shade(), **k)
            t = np.linspace(0, 1, 5)[:, None]; L = np.array([g * .236, .305, 0]) * (1 - t) + np.array([g * .180, .196, .425]) * t; strap(b, L, (1, 0, 0), np.linspace(.046, .064, 5), np.linspace(.040, .052, 5), 'plastic', c, mul=shade(), **k)
    with b.at(p, a=a): b.cbox((-.29, -.27, 0), (.29, .27, .46)); b.cbox((-.29, .18, 0), (.29, .30, .82))


def cot(b, p, w, L, h, a=0, name=None, mat='cloth', c='b0502c', drop=.28, seed=0, mt=.05, legc='4d2a20', sheet=True, iron=None):
    """bedstead with a cloth thrown over it; local x across, y along"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        if iron:
            for sx in (-1, 1):
                for sy in (-1, 1): x, y = sx * (w / 2 - .02), sy * (L / 2 - .02); b.box((min(x, x - sx * .035), y - .003, 0), (max(x, x - sx * .035), y + .003, h - .06), 'metalpaint', iron, r=.001); b.box((x - .003, min(y, y - sy * .035), 0), (x + .003, max(y, y - sy * .035), h - .06), 'metalpaint', iron, r=.001)
            for sx in (-1, 1): b.box((sx * (w / 2 - .02) - .003, -L / 2, h - .10), (sx * (w / 2 - .02) + .003, L / 2, h - .055), 'metalpaint', iron, r=.001)
            for sy in (-1, 1): b.box((-w / 2, sy * (L / 2 - .02) - .003, h - .10), (w / 2, sy * (L / 2 - .02) + .003, h - .055), 'metalpaint', iron, r=.001)
        else: legs(b, w, L, h - .06, .055, 'doorwood', legc, 0); [b.box((sx * (w / 2 - .03) - .02, -L / 2, h - .13), (sx * (w / 2 - .03) + .02, L / 2, h - .05), 'doorwood', legc, r=.004) for sx in (-1, 1)]; [b.box((-w / 2, sy * (L / 2 - .03) - .02, h - .13), (w / 2, sy * (L / 2 - .03) + .02, h - .05), 'doorwood', legc, r=.004) for sy in (-1, 1)]
        b.box((-w / 2 + .01, -L / 2 + .01, h - .06), (w / 2 - .01, L / 2 - .01, h - .01), 'woven', 'b9a888', r=.01)
        if sheet: spread(b, w, L, h, name, mat, c, drop, seed, mt)
        b.cbox((-w / 2, -L / 2, 0), (w / 2, L / 2, h + mt * .4))


def spread(b, w, L, h, name=None, mat='cloth', c='b0502c', drop=.28, seed=0, mt=.05, sides=(1, 1, 1, 1), tile=None):
    """cloth covering a rectangle and falling over its edges; sides = -x +x -y +y"""
    if name: mat, uv = hero(name); c = None
    r = .035; dl, dr, df, dk = (drop * s for s in sides); q = lambda w0, d0, d1, n: np.concatenate([[-w0 / 2 - d0], np.linspace(-w0 / 2 - d0 * .5, -w0 / 2 - .02, 2) if d0 else [], np.linspace(-w0 / 2 + .02, w0 / 2 - .02, n), np.linspace(w0 / 2 + .02, w0 / 2 + d1 * .5, 2) if d1 else [], [w0 / 2 + d1]])
    sx, sy = q(w, dl, dr, max(5, int(w / .11))), q(L, df, dk, max(6, int(L / .12)))
    if name in ('fruit', 'bedsheet'): sx, sy = (np.sort(np.append(s_, m_)) if np.abs(s_ - m_).min() > 1e-4 else s_ for s_, m_ in ((s_, (s_[0] + s_[-1]) / 2) for s_ in (sx, sy)))        # the pattern is painted for one quarter
    U, V = np.meshgrid(sx, sy)
    ox = np.maximum(np.abs(U) - w / 2, 0); oy = np.maximum(np.abs(V) - L / 2, 0); X_ = np.clip(U, -w / 2, w / 2); Y_ = np.clip(V, -L / 2, L / 2); o = np.maximum(ox, oy); f = wob(np.stack([U * 1.3, V * 1.3, 0 * U + seed], -1), .35, seed); wv = np.sin((U + V) * 23 + seed) * .012 * np.clip(o / .1, 0, 1)
    X2 = X_ + np.sign(U) * np.clip(ox, 0, 1) * .10 + np.sign(U) * (ox > 0) * (.012 + wv) + np.sign(U) * np.minimum(ox, oy) * .35; Y2 = Y_ + np.sign(V) * np.clip(oy, 0, 1) * .10 + np.sign(V) * (oy > 0) * (.012 + wv) + np.sign(V) * np.minimum(ox, oy) * .35
    Z_ = h + mt * .25 + .006 * f + .012 * np.clip(f, 0, 2) - o * .985 - .01 * (o > 0) + .012 * f * np.clip(o / .1, 0, 1)
    if name: tri_ = (lambda q_: 1 - np.abs(2 * q_ - 1)) if name in ('fruit', 'bedsheet') else (lambda q_: q_); T = np.stack([uv[0] + (uv[2] - uv[0]) * tri_((U - sx[0]) / (sx[-1] - sx[0])), uv[3] + (uv[1] - uv[3]) * tri_((V - sy[0]) / (sy[-1] - sy[0]))], -1)
    else: T = np.stack([U, -V], -1) / M[mat]['tile']
    b.patch(np.stack([X2, Y2, Z_], -1), mat, c, uv=T, grp='ds')


def curtain(b, w, h, name, folds=7, amp=.03, seed=0, rod='7a3a22', y=-.05, rep=1.0, c=None, rings=True, top=0.0, drift=0.0, tie=None, over=.05, zoom=1.0):
    """eyelet curtain with its rod, local x-z plane hanging below z = 0; zoom enlarges the pattern (across, down)"""
    m, uv = hero(name); zu, zv = zoom if isinstance(zoom, tuple) else (zoom, zoom); uv = (uv[0], uv[1], uv[0] + (uv[2] - uv[0]) / zu, uv[1] + (uv[3] - uv[1]) / zv); drape(b, 0, w, -h, top, m, c, uv=uv, folds=folds, amp=amp, y=y, seed=seed, nz=12, flare=1.15, tie=tie, drift=drift)
    if rod: b.rod((-over, y, -.035), (w + over, y, -.035), .011, 'metalpaint', rod, seg=8); [b.ball((x, y, -.035), .02, 'metalpaint', rod, seg=8, rows=6) for x in (-over, w + over)]
    if rings:
        for k in range(folds): x = w * (k + .5) / folds; b.tube([(x + .001, y - .021 * math.cos(t), -.035 + .021 * math.sin(t)) for t in np.linspace(0, 6.2832, 9)], .0035, 'steel', '9b8a5e', seg=4, closed=True)


def framed(b, w, h, name=None, c='17130f', fr='2a211b', t=.018, d=.016, mat='plain', lean=0):
    """picture frame, centred, facing -y"""
    with b.at((0, 0, 0), R=rx(math.radians(-lean))), b.ctx(grp='vl'):
        for q in (((-w / 2, -d, -h / 2), (-w / 2 + t, 0, h / 2)), ((w / 2 - t, -d, -h / 2), (w / 2, 0, h / 2)), ((-w / 2, -d, -h / 2), (w / 2, 0, -h / 2 + t)), ((-w / 2, -d, h / 2 - t), (w / 2, 0, h / 2))): b.box(*q, 'doorwood', fr, r=.003)
        quad(b, -w / 2 + t * .8, w / 2 - t * .8, -h / 2 + t * .8, h / 2 - t * .8, -d * .45, name if name in HR else None, mat=mat, c=None if name in HR else c, rough=.35)


def almirah(b, p, a=0, w=.91, d=.55, h=1.88, c='5d584b', mat='metalpaint', rough=1.0):
    """steel cupboard on bricks"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        dk = '47433a'; z0 = .12; [b.box((sx * (w / 2 - .12) - .055, sy * (d / 2 - .09) - .05, 0), (sx * (w / 2 - .12) + .055, sy * (d / 2 - .09) + .05, .075), 'brickr', .9, r=.006) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((sx * (w / 2 - .06) - .025, sy * (d / 2 - .05) - .025, .07), (sx * (w / 2 - .06) + .025, sy * (d / 2 - .05) + .025, z0), 'metalpaint', dk, r=.002) for sx in (-1, 1) for sy in (-1, 1)]
        g = lambda U, V, P: np.repeat(np.clip(1 + .10 * wob(P, .5, 4) - .35 * np.clip(wob(P, .10, 8) - 1.5, 0, 1) - .25 * np.clip(1 - V / .35, 0, 1), .35, 1.2)[..., None], 3, -1)
        for (o, u, W) in (((-w / 2, -d / 2, z0), X, w), ((w / 2, d / 2, z0), -X, w), ((-w / 2, d / 2, z0), -Y, d), ((w / 2, -d / 2, z0), Y, d)): b.face(o, u, Z, W, h, mat, c, rel=.0025, g=.16, shade=g, edge=.05, rough=rough)
        b.box((-w / 2, -d / 2, z0 + h - .001), (w / 2, d / 2, z0 + h + .004), 'metalpaint', dk, r=.002); b.box((-w / 2, -d / 2, z0 - .02), (w / 2, d / 2, z0), 'metalpaint', dk, r=.002)
        b.box((-.0025, -d / 2 - .0025, z0 + .05), (.0025, -d / 2, z0 + h - .05), 'plain', '14130f', r=0); b.box((-w / 2 + .012, -d / 2 - .002, z0 + .045), (w / 2 - .012, -d / 2, z0 + .051), 'plain', '1c1b15', r=0); b.box((-w / 2 + .012, -d / 2 - .002, z0 + h - .051), (w / 2 - .012, -d / 2, z0 + h - .045), 'plain', '1c1b15', r=0)
        b.box((.035, -d / 2 - .010, z0 + .90), (.085, -d / 2, z0 + 1.04), 'steel', 'a8a59a', r=.003); b.tube([(.06, -d / 2 - .012, z0 + 1.01), (.06, -d / 2 - .04, z0 + 1.0), (.06, -d / 2 - .042, z0 + .93), (.10, -d / 2 - .042, z0 + .925)], .007, 'steel', 'b9b6ab', seg=6)
        b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, z0 + h))


def rack(b, p, a=0, w=.72, d=.38, h=2.0, zs=(.32, .75, 1.10, 1.45, 1.85), c='6f716c'):
    """slotted-angle rack"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * w / 2, sy * d / 2; b.box((x, y, .0), (x - sx * .036, y - sy * .003, h), 'metalpaint', c, r=0); b.box((x, y, .0), (x - sx * .003, y - sy * .036, h), 'metalpaint', c, r=0)
                for z in np.arange(.06, h - .03, .05): b.box((x - sx * .024, y + sy * .0006, z), (x - sx * .014, y, z + .02), 'plain', '161614', r=0, skip='xXzZ')
        for z in zs:
            b.box((-w / 2 + .004, -d / 2 + .004, z - .002), (w / 2 - .004, d / 2 - .004, z), 'metalpaint', '83857f', r=0)
            for sy in (-1, 1): b.box((-w / 2 + .004, sy * d / 2 - sy * .004, z - .03), (w / 2 - .004, sy * d / 2 - sy * .008, z), 'metalpaint', '83857f', r=0)
            for sx in (-1, 1): b.box((sx * w / 2 - sx * .004, -d / 2 + .004, z - .03), (sx * w / 2 - sx * .008, d / 2 - .004, z), 'metalpaint', '83857f', r=0)
        b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, h))


def cabinet(b, w=.52, d=.26, h=.52, c='5a3d2a', shelf=1, back='4a3323', div=None):
    """open wooden wall cabinet, back at y = 0, front at y = -d"""
    t = .016
    with b.ctx(grp='vl'):
        for q in (((0, -d, 0), (t, 0, h)), ((w - t, -d, 0), (w, 0, h)), ((0, -d, 0), (w, 0, t)), ((0, -d, h - t), (w, 0, h))): b.box(*q, 'oldwood', c, r=.002, rot=1)
        b.box((t, -.008, t), (w - t, 0, h - t), 'oldwood', back, r=0)
        for k in range(shelf): z = h * (k + 1) / (shelf + 1); b.box((t, -d + .01, z), (w - t, 0, z + .012), 'oldwood', c, r=.001)
        if div: b.box((div, -d + .004, t), (div + .014, 0, h - t), 'oldwood', c, r=.001, rot=1)


# ------------------------------------------------------------------ small things
def slippers(b, p, a=0, c='1f1d1c', sole='2b2927', gap=.11, L=.25, spread=6):
    for s in (-1, 1):
        with b.at((p[0], p[1], p[2])), b.at((0, 0, 0), a=a), b.at((s * gap / 2, .02 * s, 0), a=-s * spread), b.ctx(grp='vl'):
            t = np.linspace(0, 1, 9); w = .036 + .012 * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** .8 * (1 + .5 * t) - .02 * np.clip(np.abs(t - .5) * 2 - .82, 0, 1) * 4; w = np.clip(w, .012, .06); y = (t - .5) * L; cx = s * -.008 * np.sin(t * np.pi)
            top = np.stack([np.stack([cx - w, y, np.full(9, .018) + .008 * (1 - t)], 1), np.stack([cx, y, np.full(9, .015) + .008 * (1 - t)], 1), np.stack([cx + w, y, np.full(9, .018) + .008 * (1 - t)], 1)], 1); b.patch(top, 'plastic', c, rough=1.1); ring = np.concatenate([top[:, 0], top[::-1, 2], top[:1, 0]]); lo = ring * [1.03, 1.02, 0]; b.patch(np.stack([lo, ring]), 'plastic', sole, flip=True)
            for q in (-1, 1): b.tube([(cx[6] - s * .004, y[6] + .01, .016), (cx[5] + q * .022, y[5] + .005, .046), (cx[3] + q * w[3] * .98, y[3] + .01, .02)], [.006, .008, .007], 'plastic', c, seg=5)


def broom(b, p, a=0, L=1.0, lean=12, c='8a6a3c', soft=True, seed=0, hc='6d4a2a', R=None, n=26):
    """grass broom: bristles down, handle up, leaning back by lean degrees"""
    r = np.random.default_rng(seed)
    with b.at(p, a=a), b.at((0, 0, 0), R=rx(math.radians(-lean)) if R is None else R), b.ctx(grp='vl'):
        H_ = L * .46; b.tube([(0, 0, H_ * .92), (0, 0, L)], [.016, .011], 'oldwood', hc, seg=7); b.tube([(0, 0, H_ * .80), (0, 0, H_ * 1.05)], .021, 'cloth', '7a2c26' if soft else '6b5a3c', seg=8)
        for i in range(n): u = r.uniform(-1, 1); v = r.uniform(-1, 1); w = .15 if soft else .06; e = (u * w, v * .035, r.uniform(0, .05)); b.tube([(u * .012, v * .01, H_ * .9), (u * w * .45, v * .02, H_ * .5), e], [.0045, .006, .0025], 'hessian', np.array(hexc(c)) * r.uniform(.7, 1.15), seg=3, cap=False)
        s = np.linspace(0, 1, 6); wd = np.array([.014, .03, .06, .09, .12, .14]) if soft else np.array([.014, .02, .03, .04, .05, .055])
        for sg in (-1, 1): b.patch(np.stack([np.stack([sg * -wd * k, sg * np.full(6, -.012 - .01 * s) * (1 - abs(k)) , H_ * .9 - s * H_ * .86 + .01 * np.abs(np.sin(k * 7 + s * 3))], 1) for k in (-1, -.5, 0, .5, 1)], 1), 'hessian', c, us=.8, grp='ds')


def rings(b, p, cols, r=.27, t=.012, seg=30, a0=0, a1=360, a=0):
    """braided mat made of concentric colours, flat on the floor"""
    n = len(cols)
    with b.at(p, a=a):
        for i, c in enumerate(cols):
            r0, r1 = r * i / n, r * (i + 1) / n; m = (r0 + r1) / 2; b.lathe([(r1, t * .55 if i < n - 1 else 0), ((r1 + m) / 2, t), (m, t * 1.1), ((r0 + m) / 2, t), (max(r0, 1e-4), t * .55)], 'woven', c, seg=seg, a0=a0, a1=a1, grp='vl', crease=170, us=1.6)


def stonepile(b, n, area, size, z=0.0, seed=0, c=1.0, names=('rock', 'stone'), zf=None, mat=None):
    r = np.random.default_rng(seed)
    for i in range(n): m = names[r.integers(len(names))]; s = r.uniform(*size) / (.32 if m == 'rock' else .145 if m == 'stone' else 1.8); x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); model(b, m, (x, y, (zf(x, y) if zf else z) - .01), a=r.uniform(0, 360), sc=s, c=np.array([1, .97, .93]) * r.uniform(.8, 1.15) * c, mat=mat)


def nest(b, p, R=.10, h=.055, seed=0, n=130, c='7d6c50'):
    """bird's nest: grass and thin twigs wound round a hollow, some ends sticking out"""
    r = np.random.default_rng(seed); col = np.array(hexc(c))
    with b.at(p, a=seed * 40):
        b.lathe([(.001, .007), (R * .42, .010), (R * .60, h * .55), (R * .74, h * .80), (R * .90, h * .45), (R * .98, .0)][::-1], 'bark2', '4b3e2c', seg=18, grp='vl')
        for i in range(n):
            q = r.random(); m = R * (.44 + .56 * q ** .75); t = np.linspace(-.5, .5, 8); a = r.uniform(0, 6.283) + t * r.uniform(.7, 2.6); top = h * np.clip(1.05 - ((m / R - .70) / .40) ** 2, .12, 1.1)
            rr = m * (1 + r.uniform(-.34, .34) * t + r.uniform(-.10, .16) * (2 * t) ** 2 * (i % 5 == 0)); z = np.maximum(top * r.uniform(.45, 1.05) + r.uniform(-.022, .022) * t + (.016 * r.random() * (2 * t) ** 2 if i % 6 == 0 else 0), .002); b.tube(np.stack([rr * np.cos(a), rr * np.sin(a) * .92, z], 1), np.linspace(1, .55, 8) * r.uniform(.0007, .0016), 'bark2', col * r.uniform(.55, 1.5), seg=3, cap=False, grp='vl')
        for i in range(n // 5):
            a = r.uniform(0, 6.283); m = R * r.uniform(.6, 1.0); o = np.array([m * np.cos(a), m * np.sin(a), h * r.uniform(.2, .9)]); d = np.array([np.cos(a + r.uniform(.6, 1.6)), np.sin(a + r.uniform(.6, 1.6)), r.uniform(-.25, .35)]); L = r.uniform(.04, .09); s = np.linspace(-.4, .6, 5)[:, None]; P = o + d * L * s; P[:, 2] = np.maximum(P[:, 2] + .25 * L * s[:, 0] ** 2, .001); b.tube(P, r.uniform(.0007, .0014), 'bark2', col * r.uniform(.6, 1.5), seg=3, cap=False, grp='vl')


def webs(b, A, E, n=40, seed=0, sag=(.01, .06), c='8a857b', r0=.0008, cross=.5):
    """dusty cobweb: threads from points on the path A to points on the path E, sagging, with shorter ones strung between them"""
    r = np.random.default_rng(seed); A, E = np.asarray(A, float), np.asarray(E, float); at = lambda Q, t: np.array([np.interp(t * (len(Q) - 1), np.arange(len(Q)), Q[:, k]) for k in range(3)]); L = []
    for i in range(n):
        p, q = at(A, r.random()), at(E, r.random()); t = np.linspace(0, 1, 8)[:, None]; P = p + (q - p) * t; P[:, 2] -= r.uniform(*sag) * 4 * (t * (1 - t))[:, 0]; L.append(P); b.tube(P, r.uniform(.6, 1.4) * r0, 'cloth', np.array(hexc(c)) * r.uniform(.6, 1.2), seg=3, cap=False, grp='vl')
    for i in range(int(n * cross)):
        P, Q = L[r.integers(n)], L[r.integers(n)]; p, q = P[r.integers(1, 7)], Q[r.integers(1, 7)]
        if np.linalg.norm(p - q) < .16: t = np.linspace(0, 1, 5)[:, None]; S = p + (q - p) * t; S[:, 2] -= .012 * 4 * (t * (1 - t))[:, 0]; b.tube(S, r.uniform(.5, 1.1) * r0, 'cloth', np.array(hexc(c)) * r.uniform(.6, 1.2), seg=3, cap=False, grp='vl')


def twigs(b, n, area, L=(.3, .9), z=0.0, seed=0, c='6b5a45', r0=.006, zf=None, up=.12, dirn=None, seg=4):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); l = r.uniform(*L); t = r.uniform(0, 6.28) if dirn is None else math.radians(dirn) + r.normal(0, .35); d = np.array([math.cos(t), math.sin(t), 0]); zz = (zf(x, y) if zf else z) + .01; h = r.uniform(0, up); k = r.uniform(.4, 1.3) * r0
        P = np.array([x, y, zz]) + np.linspace(0, 1, 5)[:, None] * d * l; P[:, 2] += h * np.linspace(0, 1, 5); P += np.cross(d, Z) * (.05 * l * np.sin(np.linspace(0, 3, 5) + i))[:, None]; b.tube(P, np.linspace(1, .35, 5) * k, 'bark2', np.array(hexc(c)) * r.uniform(.6, 1.3), seg=seg, cap=False, grp='vl')


def plank(b, a, e, w=.12, t=.022, c='7d6a55', mat='oldwood', up=(0, 0, 1)): b.bar(a, e, w, t, mat, c, up=up, r=.004, grp='vl', rot=0)


def shard(b, p, a, w, L, c, seed=0, tilt=(0, 0), mat='plaster'):
    """a piece of a broken roof tile"""
    r = np.random.default_rng(seed); s = np.array([0, .22, .45, .7, 1.0]); h = np.array([(.010, .026, .012, .010, .024), (.024, .010, .012, .027, .013), (.012, .011, .025, .012, .010)][seed % 3]); lo = -.5 + .04 * np.sin(np.arange(5) * 2.4 + seed) + r.normal(0, .015, 5); hi = .5 + r.uniform(-.25, .25) * (s - .5) + r.normal(0, .03, 5); P = np.stack([np.stack([(s - .5) * w * (1 + .10 * k), (lo * (1 - v) + hi * v) * L, h + .003 * k], 1) for k, v in enumerate((0, .5, 1))]); c = np.array(hexc(c) if isinstance(c, str) else c, float); d = [0, 0, .013]
    with b.at(p, a=a, R=rx(tilt[0]) @ ry(tilt[1])), b.ctx(grp='vl'):
        b.patch(P, mat, c, us=1.6, mul=r.uniform(.50, 1.08) * np.ones((3, 5, 3))); b.patch(P - d, mat, c * .6, flip=True, us=1.6)
        for q, fl in ((P[0], False), (P[-1], True)): b.patch(np.stack([q - d, q]), mat, c * .85, flip=fl, us=1.6)


def tile(b, p, a=0, R=None, c='b07f69', broken=0, mat='plaster', L=.40, w=.24):
    """one loose Mangalore tile: two channels between three ribs, a lip at either end"""
    s = np.array([0, .035, .08, .115, .40, .44, .50, .56, .60, .885, .92, .965, 1.0]); h = np.array([.014, .028, .028, .012, .010, .021, .025, .021, .010, .012, .028, .028, .012]); e = np.array([0, .05, .075, .5, .93, 1.0]); lip = np.array([.007, .007, 0, 0, 0, .005]); c = np.array(hexc(c) if isinstance(c, str) else c, float)
    cut = 1 - ((.34 + .07 * (broken % 2)) + .22 * (s - .5) * (-1) ** broken + .045 * np.sin(s * 23 + broken + a) + .03 * np.sin(s * 57) if broken else 0 * s); P = np.stack([np.stack([(s - .5) * w, (t * cut - .5) * L, h + lp], 1) for t, lp in zip(e, lip)]); sh = .86 + .16 * wob(P * 3 + a, .5, 3)[..., None] - .22 * (h < .013)[None, :, None] + .05
    with b.at(p, a=a, R=R), b.ctx(grp='vl'):
        b.patch(P, mat, c, us=1.6, mul=np.clip(sh, .5, 1.3) * np.ones(3)); q = P[[0, -1]].copy(); q[..., 2] = .0; b.patch(q[:, [0, 6, 12]], mat, c * .75, flip=True, us=1.6)
        for k, f in ((0, False), (-1, True)): lo = P[k].copy(); lo[:, 2] = 0; b.patch(np.stack([lo, P[k]]), mat, c * .82, flip=f, us=1.6)
        for k, f in ((0, True), (-1, False)): lo = P[:, k].copy(); lo[:, 2] = 0; b.patch(np.stack([lo, P[:, k]]), mat, c * .82, flip=f, us=1.6)


def hay(b, p, w, d, h, n=90, c=(1.25, 1.1, .95), seed=0, size=(.22, .42), a=0):
    """heap of dry stalks: low mound bristling with tufts of straw"""
    mound(b, p, w, d, h, tuple(.62 * v for v in c), seed, a, 'litter', k=2.0); r = np.random.default_rng(seed); t = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)) * .96; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = q * np.cos(t) * w / 2, q * np.sin(t) * d / 2; z = h * np.clip(1 - q ** 2, 0, 1) ** .8 - .03; t2 = t + r.normal(0, 1.2, n); D = np.stack([np.cos(t2), np.sin(t2), r.uniform(.0, .75, n)], 1); W_ = np.stack([x * ca - y * sa + p[0], x * sa + y * ca + p[1], z + p[2]], 1)
    from garden import Leaves
    K = Leaves(); m = r.random(n) < .5
    for k, cell in ((m, (0, 0, .5, .5)), (~m, (.5, 0, 1, .5))): K.add(W_[k], D[k], r.uniform(*size, n)[k], 'leafG', np.asarray(p, float) - [0, 0, h], cell=cell, bend=.25, seed=seed + int(cell[0] * 2), tint=(.55 * c[0], 1.0 * c[0]), sway=(0, 0), hue=.04, up=.8, free=True, col=(1.08, .86, .74))
    K.emit(b, .95, 0)


# ------------------------------------------------------------------ bodies made of cross-sections
def loft(b, S, mat, c, cap=(True, True), **k):
    """skin over closed cross-sections, S[i] = (n, 3); works out by itself which side is the outside"""
    S = np.asarray(S, float); P = np.concatenate([S, S[:, :1]], 1); n = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]); o = S[:-1] - S[:-1].mean(1, keepdims=True); b.patch(P, mat, c, wrapu=True, grp='vl', flip=bool((n * o).sum() < 0), **k)
    for q, on, s in ((S[0], cap[0], -1), (S[-1], cap[1], 1)):
        if on: m = q.mean(0); n = len(q); d = unit(np.cross(q[1] - q[0], q[n // 2] - q[0])); i = np.arange(n); I = np.stack([0 * i, 1 + i, 1 + (i + 1) % n], 1); w = unit(S[-1].mean(0) - S[0].mean(0)) * s; I = I if d @ w > 0 else I[:, ::-1]; b.tri(np.concatenate([m[None], q]), np.tile(w, (n + 1, 1)), np.zeros((n + 1, 2)), I, mat, c, grp='vl', rough=k.get('rough', 1.0))


def oval(w, z0, z1, y, n=14, p=2.6, dy=0.0):
    """rounded-square section across y"""
    t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; q = (abs(np.cos(t)) ** p + abs(np.sin(t)) ** p) ** (-1 / p); x, z = w / 2 * q * np.cos(t), (z0 + z1) / 2 + (z1 - z0) / 2 * q * np.sin(t); return np.stack([x, y + dy * np.sin(t) * q, z], 1)
