"""Things standing and lying about outdoors: shed, roof, yard, road and lane."""
from props import *
from garden import T as ground_z, soilz, northz, litter, Leaves
from front import FR, RO, SH, PO, WX
from back import log
from scooter import scooter

GD = 'garden'; LA = 'lane'
CT = ['c4937c', 'b37e67', 'd3a78f', '9b7261', 'ca9a81', 'a67764']; CREAM_T = ['e2d0a2', 'd8c697', 'e8dab4']          # weathered clay, glazed cream tiles


def scrap(b, n, f, seed, z=0.0, zf=None, L=(.05, .14), cols=('e6e4dc', 'dfe3e4', 'cfd5d8', 'c9b45a', '4a78a8', 'b03a34', '8a9a90', 'd9cfb8', '4c8a58')):
    """crushed wrappers, cups and paper"""
    r = np.random.default_rng(seed); X_, Y_ = f(r, n)
    for i, (x, y) in enumerate(zip(X_, Y_)):
        s = r.uniform(*L); U, V = np.meshgrid(np.linspace(-.5, .5, 4), np.linspace(-.5, .5, 4)); h = s * (.10 + .22 * abs(np.sin(U * r.uniform(4, 9) + V * r.uniform(-6, 6) + i)) + .10 * r.random((4, 4))); P = np.stack([U * s * r.uniform(.8, 1.4), V * s, h], -1); zz = zf(x, y) if zf else z
        with b.at((x, y, zz), a=r.uniform(0, 360)): b.patch(P, 'plastic', cols[int(r.integers(len(cols)) * r.random() ** .7)], grp='ds', rough=.9)


def deadfrond(b, p, a, L=2.2, seed=0, hang_=75):
    """withered coconut leaf hanging from its stalk"""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 9); al = np.radians(-20 - hang_ * np.clip(t * 1.6, 0, 1)); x = np.concatenate([[0], np.cumsum(np.cos(al[1:]) * L / 8)]); z = np.concatenate([[0], np.cumsum(np.sin(al[1:]) * L / 8)]); c = ('5c4b36', '6d5a40', '4b3d2d', '7a6446')
    with b.at(p, a=a):
        b.tube(np.stack([x, 0 * x, z], 1), np.linspace(.022, .006, 9), 'bark2', '66543c', seg=6, grp='vl')
        for k in range(74):
            q = .10 + .88 * k / 74; X_, Z_ = np.interp(q, t, x), np.interp(q, t, z); s = 1 if k % 2 else -1; l = L * .36 * math.sin(math.pi * min(q * .9 + .12, 1)) ** .6 * r.uniform(.8, 1.15); w = r.uniform(.016, .030); g = np.linspace(0, 1, 5); dx = .12 * g * l + r.normal(0, .03) * g; dy = s * l * (.30 * g - .16 * g ** 2) + r.normal(0, .04) * g; dz = -l * (.55 * g + .42 * g ** 2); W = w * (1 - g ** 2 * .9)
            Pm = np.stack([X_ + dx, dy, Z_ + dz], 1); b.patch(np.stack([Pm + [0, 0, 1] * W[:, None] * .4 + [1, 0, 0] * W[:, None], Pm - [1, 0, 0] * W[:, None]]), 'cloth', c[r.integers(4)], grp='ds')


def bark_row(b, items):
    for a_, e_, r_, c in items: b.tube([a_, tuple((np.array(a_) + e_) / 2 + [.02, .03, .01]), e_], r_, 'bark2', c, seg=8, grp='vl')


# ------------------------------------------------------------------ open shed
def shed(b):
    sz = lambda x, y: float(max(0, soilz(x, y))); nz_ = lambda x, y: float(max(0, northz(x, y)))
    with b.ctx(room=SH, grp='vl'):
        # tank by the kitchen wall: boards and rubbish over its north half, green tray, cup, bottle, yellow stick
        z = .885; yy = lambda y: 1.98 + (y - 1.72) * .62
        for k, (a_, e_, w, c) in enumerate((((-4.80, 1.74), (-3.98, 1.86), .15, '6b5f52'), ((-4.74, 2.00), (-3.96, 2.04), .17, '5a4d42'), ((-4.84, 2.30), (-3.95, 2.24), .19, '74685a'), ((-4.70, 2.56), (-3.97, 2.58), .18, '51463c'), ((-4.78, 2.86), (-3.96, 2.84), .19, '665a4d'), ((-4.60, 2.95), (-4.20, 1.95), .12, '7a6c5a'))): plank(b, (a_[0], yy(a_[1]), z + .004 * k), (e_[0], yy(e_[1]), z + .012 + .005 * k), w, .02, c)
        with b.at((-4.52, 2.34, z + .05), a=12, R=ry(.05)): [b.box(q0, q1, 'plastic', '5f7f6d', r=.004, rough=1.1) for q0, q1 in (((-.17, -.12, 0), (.17, .12, .008)), ((-.17, -.12, 0), (.17, -.108, .085)), ((-.17, .108, 0), (.17, .12, .085)), ((-.17, -.12, 0), (-.158, .12, .085)), ((.158, -.12, 0), (.17, .12, .085)))]
        with b.at((-4.30, 2.62, z + .09), R=rx(1.2)): spin(b, (0, 0, 0), [(0, 0), (.028, 0), (.040, .09), (.037, .09), (.026, .006), (0, .006)], 'plastic', 'dcd9cf', seg=14)
        b.rod((-3.99, 3.02, z + .045), (-4.04, 2.24, z + .07), .010, 'plastic', 'c9a83c', seg=8); heap(b, (-4.40, 2.16, z + .04), .24, .16, .10, 'cfccc4', seed=4, mat='plastic'); heap(b, (-4.14, 2.34, z + .04), .22, .18, .08, '4a423a', seed=6); heap(b, (-4.60, 2.66, z + .04), .2, .16, .06, 'b3aa9c', seed=9, mat='plain')
        bottle(b, (-3.99, 1.60, z), .034, .15, '2a5aa8', 'c03a30', .45, .68); b.box((-4.02, 1.76, z), (-3.93, 1.90, z + .035), 'crackcon', '8d8578', r=.008)
        twigs(b, 40, (-4.75, -3.98, 2.02, 2.70), (.10, .36), z + .035, 3, '4a3b2e', .005, up=.13); [b.ball((x, y, z + .035), .04, 'bark2', '4a3a2c', seg=7, rows=5, sq=(1, .7, .6), rel=.3, seed=k) for k, (x, y) in enumerate(((-4.3, 2.08), (-4.12, 2.2), (-4.58, 2.16), (-4.2, 2.68)))]; model(b, 'bark', (-4.22, 2.46, z + .03), a=70, sc=(.36, .22, .30), c=(.8, .72, .64))
        # maroon cloths on the line in front of it, small purple bundle and slippers at the post
        wire(b, (-7.0, 3.35, 2.06), (-6.22, 2.42, 1.955), .01, .005, 'a48a58', n=5, seg=5); wire(b, (-6.22, 2.42, 1.955), (-6.90, .02, 2.10), .05, .005, 'a48a58', n=12, seg=5); wire(b, (-6.98, 3.4, 2.12), (-4.7, -.10, 2.42), .05, .006, 'a48a58', n=12, seg=5)
        with b.at((-6.25, 2.34, 1.95), a=38):
            nx, nz = 25, 15; s = np.linspace(-.5, .5, nx); t = np.linspace(0, 1, nz)[:, None]; q = 1 - t; w = .25 + .27 * q ** 1.2; ph = s * 4.3 * 2 * np.pi + .5 * np.sin(4 * t); P = np.stack(np.broadcast_arrays(s * w + .05 * q * q, .027 * (1 + .9 * q) * np.sin(ph) + .012 * np.sin(s * 9 + 3 * t), -(.80 + .20 * (s + .5)) * q - .015 * np.sin(np.pi * (s + .5)) * t + .03 * q * np.sin(ph * .5)), -1); b.patch(P, 'cloth', '541420', grp='ds', us=1.3, mul=np.clip(.86 + .26 * np.sin(ph + .4) - .30 * (abs(q - .93) < .018), .35, 1.2)[..., None] * np.ones(3))
            for x, y, r_ in ((.10, -.01, .5), (.24, -.02, .1), (.33, -.03, -.2)):
                with b.at((x, y, .0), R=ry(r_)): [b.box((dx - .006, -.006, -.055), (dx + .006, .006, .025), 'oldwood', '5a3427', r=.002) for dx in (-.008, .008)]
        with b.at((-7.0, 3.35, 1.50), a=20): b.ball((0, 0, 0), .060, 'cloth', '3f2440', seg=12, rows=8, sq=(1, .95, 1.4), rel=.35, seed=4); hang(b, .02, .02, .13, .24, '3a1f3a', y=-.045, seed=6, folds=2, amp=.022, top=.35, hook=False); b.tube([(.05, -.05, .03), (.12, -.07, .05), (.17, -.07, -.02)], [.026, .030, .016], 'cloth', '3a2430', seg=7)
        hang(b, -6.95, 2.12, .12, .20, '7c1a30', y=5.90, seed=16, folds=2, amp=.02, top=.4, hook=False)
        heap(b, (-7.10, 3.46, .004), .24, .17, .05, '8a1c44', seed=5); slippers(b, (-7.02, 3.62, .0), a=70, c='7a2c4a'); heap(b, (-7.23, .75, sz(-7.23, .75)), .22, .17, .06, '6a3f8a', seed=5)
        # green pipe stuck between the stones and bent over at the rafters, its hose looped on the floor
        b.tube([(-6.39, 1.68, 0), (-6.42, 1.70, .9), (-6.52, 1.76, 1.65), (-6.63, 1.90, 2.02), (-6.80, 2.14, 2.20), (-7.0, 2.42, 2.22)], .019, 'plastic', '1f3f31', seg=8, rough=.9)
        h_ = [(-6.39, 1.68, .06), (-6.22, 1.50, .03), (-5.95, 1.32, .02), (-5.62, 1.15, .02), (-5.38, 1.05, .02), (-5.24, .86, .02), (-5.24, .66, .02), (-5.36, .48, .02), (-5.60, .38, .02), (-5.92, .42, .02), (-6.25, .62, .02), (-6.45, .93, .02), (-6.52, 1.25, .025), (-6.52, 1.62, .03), (-6.50, 2.02, .03), (-6.60, 2.42, .03)]
        def spl(p, m=5): p = np.array(p, float); q = np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); t = np.linspace(0, 1, m, endpoint=False)[:, None]; return np.concatenate([.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3) for i in range(1, len(q) - 2)] + [p[-1:]])
        b.tube(spl(h_), .018, 'plastic', '8a7066', seg=8, rough=1.2); b.tube([(-5.27, .59, .02), (-5.32, .53, .02), (-5.38, .465, .02)], .0225, 'plastic', '1c1b1a', seg=8, rough=1.3); b.tube([(-5.29, .56, .035), (-5.24, .52, .06), (-5.20, .53, .03)], .006, 'plastic', '3f7a58', seg=5)
        # broken concrete blocks round the pipe: boxes with a knocked-about surface
        for k, (x, y, L_, D_, h, a, tl) in enumerate(((-6.15, .52, .46, .34, .33, 25, .22), (-6.42, 1.46, .40, .30, .17, 62, .05), (-6.36, 1.93, .30, .23, .19, 15, -.08), (-6.80, 2.0, .26, .20, .17, 48, .06))):
            with b.at((x, y, 0), a=a, R=rx(tl)):
                n = 7; G = []
                for ax_, sg in ((0, -1), (0, 1), (1, -1), (1, 1), (2, 1)): U, V = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); q = np.zeros((n, n, 3)); q[..., ax_] = sg; q[..., (ax_ + 1) % 3] = U * sg; q[..., (ax_ + 2) % 3] = V; l = np.linalg.norm(q, axis=-1, keepdims=True); G.append(q * (1 - .13 * (l - 1)))
                for q in G: b.patch(q * np.array([L_, D_, h]) / 2 * (1 + .035 * wob(q * .9 + k * 3, .8, k))[..., None] + [0, 0, h * .46], 'crackcon', ('a8a498', '9b958a', '8f887c', '99958c')[k], us=1.6)
                b.cbox((-L_ / 2, -D_ / 2, 0), (L_ / 2, D_ / 2, h))
        # kerb between the inner cement and the sunny strip
        K = np.array([(-6.76, .10), (-6.70, .62), (-6.63, 1.14), (-6.62, 1.70), (-6.68, 2.24), (-6.80, 2.78), (-6.94, 3.28)])
        for k, (p, q) in enumerate(zip(K[:-1], K[1:])): d = (q - p) / np.linalg.norm(q - p) * .012; b.bar((*(p + d), .020), (*(q - d), .022 + .006 * (k % 2)), .13, .055, 'crackcon', ('a49c8e', '978f81', 'aaa294')[k % 3], r=.012)
        pipe(b, [(-4.12, -.35, .0), (-4.12, -.35, .36), (-4.42, -.22, .31)], .012, 'plastic', 'd9d8d2', seg=8, bend=.04)
        # on the soil of the strip: slabs, bricks, clay pot, rusty tin, driftwood, a pale tile with a green scrap
        for k, (x, y, s, a) in enumerate(((-7.90, 1.40, .40, 12), (-7.55, .55, .46, -20), (-8.55, 1.15, .36, 40), (-7.36, -.10, .40, 8), (-9.05, 4.35, .44, 65), (-7.0, -.12, .40, 5), (-4.75, .10, .40, 25), (-8.95, 3.60, .34, 80))):
            r_ = np.random.default_rng(k + 5); t = np.sort(r_.uniform(0, 6.283, 7)); q = np.stack([np.cos(t), np.sin(t)], 1) * r_.uniform(.36, .56, (7, 1)) * s
            with b.at((x, y, sz(x, y) + .004), a=a, R=rx(r_.normal(0, .06)) @ ry(r_.normal(0, .06))): loft(b, [np.c_[q, 0 * q[:, 0] - .02], np.c_[q * .97, 0 * q[:, 0] + .035]], 'crackcon', ('a59d90', '998f82', 'b0a899')[k % 3])
        r_ = np.random.default_rng(12); cols = ('83786b', '8f8478', '94705f', '9a9184')
        for k in range(26):
            x, y = (r_.uniform(-9.3, -8.62), r_.uniform(1.95, 3.15)) if k < 19 else (r_.uniform(-9.2, -8.4), r_.uniform(.0, 1.7)); c = cols[k % 4]
            with b.at((x, y, sz(x, y) + r_.uniform(.0, .035)), a=r_.uniform(0, 180), R=rx(r_.normal(0, .28)) @ ry(r_.normal(0, .22))): w_ = r_.uniform(.12, .23); b.box((-w_ / 2, -.052, 0), (w_ / 2, .052, .068), 'crackcon', c, r=.012)
        x, y = -9.25, .95
        with b.at((x, y, sz(x, y) + .15), a=-28, R=rx(1.32)): b.lathe([(0, -.17), (.09, -.155), (.155, -.08), (.170, .0), (.150, .08), (.095, .135), (.078, .155), (.098, .180), (.090, .186), (.068, .155), (.08, .12), (.12, .06), (.10, -.10), (0, -.13)], 'crackcon', '8a6b55', seg=20)
        x, y = -8.42, 1.80
        with b.at((x, y, sz(x, y) - .01), a=20, R=ry(.12)): b.tube([(0, 0, 0), (0, 0, .30)], .095, 'rust', .75, seg=14, cap=False); b.tube([(0, 0, .30), (0, 0, .02)], .090, 'rust', .35, seg=14, cap=False); heap(b, (0, 0, .20), .15, .15, .08, 'b5a68e', seed=8, mat='plain')
        for x, y, a, s, zz in ((-8.05, 1.72, 20, .52, 0), (-8.75, .75, 80, .60, .02), (-9.10, .35, 130, .46, 0)): model(b, 'bark', (x, y, sz(x, y) + zz), a=a, sc=(s, s * .5, s * .8), c=(.70, .64, .58))
        log(b, (-8.28, 1.62, sz(-8.28, 1.62) + .05), (-7.86, 1.86, sz(-7.86, 1.86) + .03), .045, '4d443a', 71, seg=8); heap(b, (-8.10, 1.52, sz(-8.1, 1.52)), .24, .18, .08, 'cfd2cf', seed=13, mat='plastic'); heap(b, (-8.44, .72, sz(-8.44, .72)), .34, .22, .10, '5f7d6b', seed=14); heap(b, (-9.18, 1.62, sz(-9.18, 1.62)), .26, .2, .07, '7d705e', seed=15, mat='hessian')
        # brushwood, long pale pole, rags and sacks before the back wall
        for k, (x, y, a, s) in enumerate(((-6.80, 4.55, 20, .58), (-6.55, 4.78, 160, .56), (-6.98, 4.82, 85, .52), (-6.40, 4.62, 250, .50), (-6.62, 5.05, 310, .48))): model(b, 'twigs', (x, y, nz_(x, y) + .03 * (k % 2)), a=a, sc=s, c=(.62, .57, .53))
        mound(b, (-6.66, 4.74, 0), .95, .66, .15, '2e2822', 3, 10, 'dirt'); twigs(b, 300, (-7.05, -6.20, 4.38, 5.05), (.35, .95), .04, 5, '4d443a', .0030, up=.26, seg=3); twigs(b, 80, (-6.95, -6.3, 4.45, 5.0), (.3, .7), .12, 25, '7b7165', .0025, up=.32, seg=3); twigs(b, 60, (-6.9, -5.85, 5.45, 5.95), (.25, .8), .015, 9, '4a4037', .004, up=.12)
        b.tube([(-7.42, 4.97, .06), (-6.95, 5.02, .20), (-6.5, 5.05, .26), (-6.05, 5.12, .19), (-5.50, 5.29, .03)], [.021, .020, .019, .017, .013], 'bark2', 'b3a68e', seg=8)
        sack(b, (-5.76, 5.84, 0), .36, .24, .20, 'b3a052', 33, neck=.8, tie=False); heap(b, (-5.54, 5.74, .02), .40, .24, .20, 'cfd2d0', seed=12, mat='plastic'); heap(b, (-5.86, 5.46, 0), .56, .42, .13, '4c524f', seed=14); heap(b, (-5.62, 5.56, 0), .30, .24, .10, '7b8578', seed=17); heap(b, (-6.10, 5.62, 0), .32, .24, .08, '6a5f52', seed=15, mat='hessian'); slippers(b, (-5.30, 5.66, .0), a=70, c='6f7d74')
        b.tube([(-5.98 + .26 * math.cos(t) * (1 - t / 30), 5.34 + .15 * math.sin(t), .03 + .012 * t / 3) for t in np.linspace(0, 11, 34)], .010, 'plastic', '39433f', seg=6)
        for k, (x, y, s, h, c) in enumerate(((-7.0, 5.14, .22, .16, '5e3f3e'), (-6.90, 5.40, .20, .14, '6b4a45'), (-6.98, 5.62, .16, .11, '4e3b36'))): sack(b, (x, y, nz_(x, y)), s, s * .85, h, c, 41 + k, neck=.5, tie=False)
        spin(b, (-6.76, 5.30, nz_(-6.76, 5.30)), [(0, 0), (.045, 0), (.058, .07), (.053, .07), (.042, .006), (0, .006)], 'plastic', 'b9b8b0', seg=14); heap(b, (-6.82, 5.80, nz_(-6.82, 5.8)), .36, .22, .12, '9a836a', seed=16, mat='plain'); slippers(b, (-6.2, 4.02, .0), a=40, c='2c2a28')
        # at the back door: board, bottle and tins on the step, tile, pipe and bamboo in the corner, blocks
        with b.at((-5.25, 5.795, .305), R=rx(math.radians(-7.5))): b.box((-.175, -.014, 0), (.175, .004, 1.07), 'cement', '8a867e', r=.004)
        with b.at((-4.83, 5.90, .305), R=ry(math.radians(16)) @ rx(math.radians(-14))): b.box((-.14, -.012, 0), (.15, .002, .33), 'plaster', 'b9b2a6', r=.003)
        jar(b, (-5.15, 5.70, .305), .038, .19, '2f62ae', '27508f', .025, neck=.62); tin(b, (-5.05, 5.71, .305), .042, .12, 'b04a34', name='label3'); bottle(b, (-4.965, 5.68, .305), .028, .15, 'cbb995', 'b9a98c', .4, .7); tin(b, (-4.875, 5.70, .305), .042, .11, 'a8503c', name='label2'); jar(b, (-4.78, 5.72, .305), .044, .15, 'b5472e', 'd9d4c8', .025, 'label0')
        pipe(b, [(-4.90, 5.36, .02), (-4.70, 5.62, 1.36)], .019, 'plastic', 'd9d6cc', seg=9); b.rod((-4.70, 5.92, .30), (-4.67, 5.985, 2.10), .016, 'bark2', '8f7a5a', seg=8)
        for k, (z0, c, m_) in enumerate(((.0, 'bdb6aa', 'crackcon'), (.105, 'c4bdb0', 'crackcon'), (.21, (.72, .45, .38), 'brickr'))):
            with b.at((-4.96, 5.14 + .015 * k, z0), a=-28 + 7 * k): b.box((-.15 + .02 * k, -.10, 0), (.15 - .02 * k, .10, .10 - .015 * (k == 2)), m_, c, r=.012)
        with b.at((-4.96, 4.62, 0), a=18): b.box((-.16, -.10, 0), (.16, .10, .10), 'crackcon', '8d8578', r=.014)
        # second tank: rags hanging over the front edge, split wood, bark and long boards on top, bag at the corner
        z = .925
        def rag(x0, x1, y1, dz, c, sd, mat='cloth', us=1.0):
            def f(U, V): q = np.clip(V * 1.25 - .25, 0, 1); f_ = .030 * np.sin(U * 9 + sd + 2 * V) + .018 * np.sin(U * 17 + sd * 2 + 3 * V); down = np.clip(1 - V * 4, 0, 1); return np.stack([x0 + (x1 - x0) * U + .05 * np.sin(V * 5 + sd) * (1 - down) + .05 * down * np.sin(sd * 1.7 + V * 6), 5.005 - .030 * down + (y1 - 5.005) * q + .018 * np.sin(U * 9 + sd) * down, z + .012 + abs(f_) * np.minimum(q * 5, 1) * 1.5 - dz * down * (.72 + .40 * np.sin(U * 4 + sd))], -1)
            cloth(b, f, 15, 13, mat, c, us=us)
        for x0, x1, y1, dz, c, sd in ((-8.42, -8.10, 5.34, .13, '66614f', 1), (-8.24, -8.02, 5.26, .24, '48626e', 4), (-8.06, -7.80, 5.36, .10, '4c4054', 2), (-7.92, -7.58, 5.30, .19, '5b5852', 6), (-7.66, -7.44, 5.24, .09, '4d4a47', 3)): rag(x0, x1, y1, dz, c, sd)
        for x, y, w, d, h, c, sd in ((-7.98, 5.24, .36, .26, .12, '51445b', 21), (-8.26, 5.26, .30, .26, .10, '6b6653', 22), (-7.70, 5.22, .30, .22, .09, '5a5753', 23), (-7.84, 5.16, .14, .10, .05, '6a2a3e', 25), (-7.62, 5.34, .20, .14, .06, 'a8a79f', 24)): heap(b, (x, y, z), w, d, h, c, seed=sd, mat='cloth' if sd != 24 else 'plastic')
        with b.at((-8.475, 4.985, 0), a=6): pbag(b, (0, -.02, .66), .16, .34, '8f988a', 12); b.patch(np.array([[(-.075 + .15 * u, -.105 - .03 * math.sin(math.pi * u), v) for u in np.linspace(0, 1, 7)] for v in (.33, .42)]), 'plastic', '2f86a0', grp='ds'); b.tube([(0, -.02, .70), (.0, .0, .93), (.06, .10, .95)], .006, 'plastic', '3f7a58', seg=5)
        plank(b, (-7.70, 4.72, .69), (-7.24, 5.82, 1.05), .14, .03, '46382e'); plank(b, (-8.32, 5.52, 1.03), (-7.30, 5.44, 1.01), .12, .035, 'a98a66'); plank(b, (-8.40, 5.40, z + .03), (-7.22, 5.62, z + .06), .14, .04, '55463a'); plank(b, (-8.40, 5.80, z + .05), (-7.22, 5.76, z + .08), .15, .035, '4f4032'); plank(b, (-7.95, 5.02, z + .02), (-7.24, 5.12, z + .03), .10, .025, '3d342c'); twigs(b, 34, (-8.4, -7.25, 5.2, 5.92), (.2, .55), z + .08, 13, '4f4438', .006, up=.22)
        for k, (x, y, s, h, a) in enumerate(((-8.16, 5.72, .44, .30, 20), (-7.70, 5.74, .36, .24, 100), (-8.34, 5.70, .30, .26, 60), (-7.46, 5.72, .32, .20, 150), (-7.92, 5.60, .34, .18, 200))): model(b, 'bark', (x, y, z + .04), a=a, sc=(s * 1.25, s, h * 2.0), c=(.72, .65, .59)); heap(b, (x, y, z), s * 1.15, s, h * .7, '3f372f', seed=k + 50, mat='bark2')
        heap(b, (-8.18, 5.70, z + .12), .30, .24, .26, '5b524a', seed=61)
        with b.at((-7.165, 5.70, 0), a=90): pbag(b, (0, .0, .80), .15, .30, '6b5a48', 15); b.box((-.02, -.045, .78), (.03, -.02, .90), 'plastic', '8d7430', r=.006); b.box((-.02, -.05, .88), (.03, -.02, .95), 'plastic', '7a2a2a', r=.006); twigs(b, 9, (-.12, .12, -.05, -.02), (.10, .3), .62, 14, '4f4438', .004, up=.3)
        b.tube([(-8.25, 5.95, 2.02), (-8.22, 5.95, 1.6), (-8.24, 5.94, 1.22)], [.007, .010, .012], 'hessian', '3a2f26', seg=5); b.tube([(-8.02, 5.985, 1.75), (-7.98, 5.98, 1.62), (-7.97, 5.975, 1.50)], [.003, .005, .012], 'hessian', '4a3a2c', seg=5)
        with b.at((-6.95, 5.915, 0)): b.ball((0, -.02, 1.42), .055, 'hessian', '8a6b50', seg=9, rows=7, sq=(1, .7, 1.7), rel=.3, seed=5); b.tube([(0, -.02, 1.52), (0, -.01, 2.0)], .006, 'hessian', '4c3b2c', seg=5)
        # rafters: rope, bamboo stays, rolled wire
        wire(b, (-9.2, 4.0, 1.86), (-4.7, 4.1, 2.45), .06, .007, 'b0a27e', n=14, seg=5); b.rod((-4.75, .1, 2.38), (-7.3, 1.7, 1.98), .012, 'bark2', '9a8058', seg=6); wire(b, (-5.1, .5, 2.42), (-6.4, 3.4, 2.10), .05, .006, 'a08f68', n=9, seg=5)
        for k in range(3): b.tube([(-8.22 + .025 * k + (.030 + .008 * k) * math.sin(q), 3.36 + .012 * k, 2.05 - .085 * (1 - math.cos(q)) * (1 + .15 * k)) for q in np.linspace(0, 6.28, 16)], .0045, 'hessian', '33291f', seg=5, cap=False)
        litter_ = np.random.default_rng(4); [b.ball((litter_.uniform(-7.6, -4.9), litter_.uniform(-.3, 4.0), .012), litter_.uniform(.012, .03), 'crackcon', '8a8274', seg=6, rows=4, rel=.3, seed=k) for k in range(26)]
    # just outside: stake with a leaning pole, slab on the soil, sacking, bricks, logs, dead palm leaves
    g = lambda x, y: float(ground_z(x, y))
    with b.ctx(room=GD, grp='vl', chunk='#W'):
        b.tube([(-9.46, 3.52, 1.86), (-9.50, 1.7, 1.55), (-9.55, -.4, 1.18)], .035, 'bark2', '7d725f', seg=8); wire(b, (-9.39, 3.4, 1.82), (-9.8, 7.8, 2.2), .15, .004, '2b2724', n=9)
        x, y = -9.90, 1.95
        with b.at((x, y, g(x, y) + .02), a=24, R=rx(.10)): b.box((-.20, -.20, 0), (.20, .20, .032), 'cement', 'b9b4a6', r=.004); heap(b, (-.02, .03, .033), .11, .08, .04, '4f8a68', seed=3)
        x, y = -9.12, 5.12; heap(b, (x, y, g(x, y)), .8, .55, .10, '8d8a80', seed=41, mat='hessian', us=1); heap(b, (x - .35, y + .5, g(x, y)), .5, .4, .12, '8a867a', seed=42, mat='hessian')
        for k, (x, y) in enumerate(((-9.52, 2.3), (-9.6, 2.75), (-9.75, 2.5), (-9.5, 2.05))): b.ball((x, y, g(x, y) + .06), .13 - .008 * k, 'crackcon', ('8f8576', 'a1978a', '7f7567')[k % 3], seg=9, rows=6, sq=(1, .75, .7), rel=.2, seed=k + 60)
        bark_row(b, [((-10.4, 2.55, g(-10.4, 2.55) + .06), np.array([-9.5, 3.15, g(-9.5, 3.15) + .07]), .052, '6f6254'), ((-10.35, 4.05, g(-10.35, 4.05) + .30), np.array([-9.5, 4.55, g(-9.5, 4.55) + .05]), .05, '5a4d42'), ((-9.3, 6.5, g(-9.3, 6.5) + .08), np.array([-8.95, 5.7, g(-9, 5.7) + .10]), .085, '6d5f50'), ((-9.6, 6.1, g(-9.6, 6.1) + .06), np.array([-8.9, 6.4, .10]), .05, '7a6b5a'), ((-9.05, 5.9, -.2), np.array([-9.15, 6.5, .35]), .06, '6b5d4e')])
        twigs(b, 46, (-11.5, -8.9, .4, 6.4), (.3, 1.1), 0, 31, '7a6b58', .007, zf=g, up=.10)
    with b.ctx(room=GD, chunk='#W'):
        deadfrond(b, (-9.62, 4.62, 2.06), 186, 2.7, 1, 84); deadfrond(b, (-9.90, 4.98, 2.02), 160, 2.3, 2, 78); deadfrond(b, (-9.6, 3.1, .25), 215, 2.2, 4, 12)
    with b.ctx(room=GD, chunk='#W', grp='vl'):
        with b.at((-8.65, -1.0, 0), a=20): hang(b, -.10, 1.08, .20, 1.0, '223228', seed=8, folds=1.6, amp=.03, top=.85, hook=False); hang(b, .10, 1.07, .20, 1.03, '5d5348', seed=9, folds=1.6, amp=.03, top=.85, hook=False); wire(b, (-.92, .55, 1.32), (0, 0, 1.08), .02, .005, 'a48a58', n=5, seg=5); wire(b, (0, 0, 1.08), (-1.7, -2.15, 1.75), .05, .005, 'a48a58', n=7, seg=5)
        with b.at((-5.32, -.46, 0), a=-25): hang(b, .0, 2.08, .30, .70, '6b5a40', seed=11, folds=2.4, amp=.05, top=.75, hook=False); hang(b, -.16, 2.06, .14, .34, '75634a', seed=12, folds=1.4, amp=.03, top=.8, hook=False); hang(b, .17, 2.07, .13, .40, '5f4f39', seed=13, folds=1.4, amp=.03, top=.8, hook=False)
        wire(b, (-6.9, .02, 2.10), (-5.32, -.44, 2.09), .03, .005, 'a48a58', n=8, seg=5); wire(b, (-5.32, -.44, 2.09), (-1.6, -3.1, 2.5), .10, .005, 'a48a58', n=9, seg=5)
        scrap(b, 7, lambda r, n: (r.uniform(-11, -9.0, n), r.uniform(-1, 5.5, n)), 4, zf=g); scrap(b, 8, lambda r, n: (r.uniform(-8.5, -4.2, n), r.uniform(-3.6, -1.3, n)), 5, zf=g)


# ------------------------------------------------------------------ roof
def roof(b):
    hz = lambda x: 3.47 + .116 * (x + .34) + .012          # rusty sheet roof of the hall
    lay = lambda a: rx(-.115 * math.sin(math.radians(a))) @ ry(-.115 * math.cos(math.radians(a)))          # a tile turned by a, flat on that slope
    with b.ctx(room=RO, grp='vl'):
        z = 3.445
        # clay pipe with a broken end, half tiles and brick bits on the terrace
        with b.at((-1.66, .20, z + .075), a=68): spin(b, (-.26, 0, 0), [(.066, 0), (.066, .42), (.088, .43), (.088, .52), (.074, .52), (.074, .43), (.054, .42), (.054, .0)], 'plaster', 'b9745a', seg=18, R=ry(math.pi / 2))
        tile(b, (-1.68, .66, z), a=80, c=CT[0], broken=1); tile(b, (-.62, .36, z), a=20, c=CT[1], broken=2)
        r = np.random.default_rng(5)
        for k in range(150): x, y = (r.uniform(2.2, 3.4), r.uniform(-.5, 1.4)) if k % 3 == 0 else (r.uniform(-4.4, 3.3), r.uniform(-.6, 2.9)); s = r.uniform(.004, .012) * (1.9 if k % 17 == 0 else 1); b.ball((x, y, z + s * .3), s, ('plaster', 'crackcon', 'crackcon')[k % 3], ('8a5443', '6f665a', '4d4238')[k % 3], seg=5, rows=3, sq=(1, .8, .6), rel=.3, seed=k)
        for k in range(30): x, y = r.uniform(-4.7, -.5), r.uniform(3.3, 8.7); s = r.uniform(.006, .017); b.ball((x, y, z + s * .3), s, 'crackcon', '8d8272', seg=6, rows=4, sq=(1, .8, .6), rel=.3, seed=k + 90)
        # west edge: brushwood, stacked and broken tiles, leaves
        hp = lambda x, y: z + .25 * max(0., 1 - ((x + 4.02) / .50) ** 2 - ((y + .02) / .56) ** 2) ** .8; mound(b, (-4.10, -.06, z), .50, .62, .17, (.42, .36, .29), 7, 0, 'drygrass', us=2.6, k=1.4)
        twigs(b, 420, (-4.46, -3.50, -.54, .52), (.16, .50), 0, 8, '9c8a70', .0032, zf=hp, up=.10, seg=3); twigs(b, 170, (-4.40, -3.66, -.36, .34), (.14, .42), 0, 28, 'b8a486', .0024, zf=hp, up=.22, seg=3); twigs(b, 26, (-4.3, -3.75, -.3, .4), (.4, .8), 0, 29, '6b5a48', .007, zf=hp, up=.20, seg=4); litter(b, 300, lambda r, n: (-4.42 + 1.0 * r.random(n) ** 3, r.uniform(-.55, 3.1, n)), 41, RO, L=(.035, .075), p=(.68, .30, .02), z=lambda x, y: 0 * x + z + .006, lift=.004); twigs(b, 60, (-4.5, -4.0, .7, 3.0), (.15, .45), z, 9, '7a6955', .0035, up=.08)
        L_ = Leaves(); q = np.random.default_rng(71); n = 130; ph = q.uniform(0, 6.283, n); e = q.random(n) ** .6; P = np.stack([-4.04 + .46 * e * np.cos(ph), -.02 + .56 * e * np.sin(ph), 0 * ph], 1); P[:, 2] = [hp(x, y) * .85 + z * .15 for x, y, _ in P]; a = q.uniform(0, 6.283, n)
        for i, c in enumerate(((0, 0, .5, .5), (.5, 0, 1, .5))): L_.add(P[i::2], np.stack([np.cos(a), np.sin(a), q.uniform(-.1, .55, n)], 1)[i::2], q.uniform(.22, .48, n)[i::2], 'leafG', (-4.04, 0, z - 1), cell=c, bend=.35, w=.9, seed=72 + i, tint=(.42, .86), sway=(0, .02), up=.8, free=True, col=(1, .93, .86))
        n = 90; y_ = q.uniform(.6, 8.6, n); a = q.uniform(0, 6.283, n); L_.add(np.stack([WX(y_) + q.uniform(.10, .32, n), y_, 0 * y_ + z + .02], 1), np.stack([np.cos(a), np.sin(a), q.uniform(.0, .7, n)], 1), q.uniform(.14, .34, n), 'leafG', (-4.8, 4, z - 3), cell=(0, 0, .5, .5), bend=.3, w=.9, seed=75, tint=(.5, .95), sway=(0, .05), up=.8, free=True, col=(1, .93, .86)); L_.emit(b, .95)
        for k, (y, n, a, dx) in enumerate(((1.28, 4, 96, .02), (1.62, 5, 84, .0), (1.98, 6, 92, -.03), (2.36, 5, 99, .03), (2.70, 6, 86, .0), (3.02, 3, 94, .05))):                       # neat stacks along the edge
            for j in range(n): tile(b, (-4.42 - .05 * y + .05 + dx + .008 * math.sin(j * 2.1 + k), y + .010 * math.cos(j * 3 + k), z + .030 * j), a=a + 2.5 * math.sin(j * 1.7 + k), c=CT[(k + j) % 6])
            tile(b, (-4.26 - .05 * y + .05 + dx, y + .04, z + .030 * n * .55), a=a + 6, R=rx(math.radians(-38)), c=CT[(k + 2) % 6])
        # broken tiles, dry grass and leaves all along the parapet
        for k in range(190):
            y = .85 + 7.9 * r.random() if k % 5 else r.uniform(3.2, 8.6); d = .19 + .56 * r.random() ** 1.5 * (.55 if y < 3.2 else 1); lie = r.random(); shard(b, (float(WX(y)) + d, y, z + .010 + .035 * max(0, 1 - (d - .15) / .35) * r.random()), r.uniform(0, 360), r.uniform(.05, .15), r.uniform(.10, .32), CT[r.integers(6)] if lie < .72 else ('c9b58c', '8a7a68', '6b6056')[k % 3], k, (r.normal(0, .22), r.normal(0, .22)))
        rubble(b, 90, (-4.92, -4.05, .8, 8.6), (.010, .04), [('plaster', 'a5705c'), ('crackcon', '8d8272'), ('plaster', '6a5a50')], 6, z)
        twigs(b, 210, (-4.98, -4.45, .8, 8.7), (.08, .34), z + .01, 49, 'a08f74', .0024, up=.10, seg=3); litter(b, 620, lambda r, n: ((y_ := r.uniform(.7, 8.75, n)) * 0 + WX(y_) + .15 + .75 * r.random(n) ** 2.6, y_), 42, RO, L=(.03, .075), p=(.70, .28, .02), z=lambda x, y: 0 * x + z + .006, lift=.004)
        tile(b, (-3.72, 5.75, z + .002), a=64, c='a85a48'); tile(b, (-3.70, 5.76, z + .032), a=66, c='b06450')
        # rubbish on the lower slab and the sheets over the back room, an old asbestos sheet across them
        zl = lambda x, y: np.where(x > -6.12, 3.265, 2.50 + .14 * (x + 8.65))
        for k in range(64): x, y = r.uniform(-8.4, -5.15), r.uniform(6.3, 8.7); shard(b, (x, y, float(zl(x, y)) + .012), r.uniform(0, 360), r.uniform(.10, .24), r.uniform(.12, .34), CT[r.integers(6)], 300 + k, (r.normal(0, .14), r.normal(0, .14)))
        litter(b, 900, lambda r, n: (r.uniform(-8.6, -5.1, n), r.uniform(6.2, 8.8, n)), 43, RO, L=(.06, .15), p=(.66, .30, .04), z=zl, lift=.012); twigs(b, 90, (-8.4, -5.2, 6.3, 8.7), (.2, .7), 0, 50, '7a6a55', .004, zf=lambda x, y: float(zl(x, y)), up=.10)
        U, V = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 11)); q = lambda i: (np.array([-7.35, 6.30, 3.06])[i] * (1 - U) + np.array([-5.45, 6.34, 3.28])[i] * U) * (1 - V) + (np.array([-6.95, 7.55, 2.84])[i] * (1 - U) + np.array([-5.30, 7.95, 3.33])[i] * U) * V; P = np.stack([q(0), q(1), q(2) + .022 * np.sin(U * 15) - .05 * np.sin(np.pi * V) + .02 * np.sin(V * 9 + U * 4)], -1); b.patch(P, 'dirtycon', (.42, .47, .49)); b.patch(P - [0, 0, .008], 'dirtycon', (.3, .32, .33), flip=True)
        # junction of terrace, sheets and tiles: the big heap
        P = lambda x, y, dz=0.0: (x, y, (3.47 if y < 3.1 else 3.47 + (hz(x) - 3.47) * min((y - 3.1) / .25, 1)) + dz)
        with b.at((1.15, 3.02, 3.475), a=0): sheet(b, (0, 0, 0), (0, 1, .55), (1, 0, 0), .52, 2.35, 'rust', (1.25, 1.35, 1.4), two=True)
        for k, (x, y, a, t, cr, m_, br, dz) in enumerate((
                (1.52, 3.30, 12, -.42, CT[0], 'brickr', 0, .05), (1.60, 3.36, 22, -.40, CT[1], 'brickr', 0, .10), (1.70, 3.40, 18, -.36, CT[2], 'brickr', 0, .14), (1.86, 3.24, -30, -.30, CT[0], 'brickr', 0, .05), (1.95, 3.30, -24, -.28, CT[3], 'brickr', 0, .09), (2.06, 3.62, 6, -.12, CREAM_T[0], 'plaster', 0, .07), (2.28, 3.66, -10, -.10, 'd8d0b4', 'plaster', 0, .08), (2.10, 3.12, 58, -.18, 'c9bf98', 'plaster', 0, .05), (2.42, 3.16, -36, -.30, CT[1], 'brickr', 0, .05), (2.38, 3.44, -70, -.34, CT[0], 'brickr', 0, .06), (2.50, 3.50, -80, -.42, CT[3], 'brickr', 0, .10), (2.34, 3.86, 30, -.05, 'd3cbb0', 'plaster', 1, .04), (2.12, 3.98, 84, -.05, 'dad3bb', 'plaster', 0, .03), (1.62, 3.88, 60, -.08, CT[2], 'brickr', 1, .03), (2.68, 2.92, 3, -.14, 'd2c9a6', 'plaster', 0, .02), (2.70, 2.98, 5, -.12, 'c8be9a', 'plaster', 0, .05), (3.06, 2.90, 2, -.24, CT[0], 'brickr', 0, .04), (3.24, 2.92, -4, -.20, 'd6ceb0', 'plaster', 0, .03), (3.40, 2.88, -10, -.26, CT[1], 'brickr', 0, .05), (2.62, 3.24, 80, -.35, CT[2], 'brickr', 0, .10), (2.95, 3.10, 8, -.50, CT[3], 'brickr', 0, .22), (2.98, 3.14, 16, -.48, CT[1], 'brickr', 1, .26), (3.62, 3.02, -30, -.2, CT[2], 'brickr', 1, .0))): tile(b, P(x, y, dz), a=a, R=rx(-t), c=cr, broken=br)
        mound(b, (.52, 3.42, 3.52), 1.35, .74, .17, '4a4037', 31, 0, 'dirt')
        for x, y, zt, a, tl, c_, br in ((.26, 3.26, 3.745, -20, .10, CT[1], 0), (.47, 3.22, 3.765, 2, .08, CT[3], 0), (.66, 3.27, 3.770, 9, .05, CT[0], 0), (.27, 3.24, 3.785, -25, .11, '5c524b', 0), (.44, 3.21, 3.805, -9, .08, '564c46', 0), (.60, 3.23, 3.815, 3, .06, '50473f', 0), (.80, 3.26, 3.815, 18, .05, CREAM_T[2], 0), (.42, 2.98, 3.70, 14, -.28, CT[4], 1), (.66, 2.98, 3.68, -30, -.30, CT[5], 2), (1.02, 3.10, 3.68, 40, -.20, CT[1], 1), (.98, 3.34, 3.70, -12, .02, '6b5b51', 0), (1.14, 3.42, 3.70, 22, .04, CT[2], 1), (.10, 3.10, 3.62, -50, -.12, CT[4], 2)): tile(b, (x, y + .05, zt - .075), a=a, R=rx(tl), c=c_, broken=br)
        for x, y, a, n, cs, br in ((.44, 3.76, 86, 1, CREAM_T, 0), (-.17, 4.05, -83, 1, CREAM_T[1:], 0), (.98, 3.86, -85, 1, CREAM_T, 0), (.88, 4.80, 17, 3, ('6b5a50', '5e534c', '574c45'), 0), (.95, 4.86, -60, 1, CT[4:], 1), (.81, 5.79, -88, 4, ('a2715c', 'b07a60', '6e5f56', '655850'), 0), (.80, 7.42, -90, 3, ('a2715c', '6e5f56', '7b6a5f'), 0), (.05, 6.95, 30, 1, CT[2:], 2), (.22, 6.55, -70, 1, CT[1:], 1), (-.18, 7.40, 12, 1, CT[3:], 2), (-.10, 5.62, 60, 1, CREAM_T, 2), (-.02, 3.86, 40, 1, CT[4:], 1)):
            for j in range(n): tile(b, (x + .008 * math.sin(j * 2 + x), y + .01 * math.cos(j * 3), hz(x) + .012 + .030 * j), a=a + 2.5 * math.sin(j * 1.9), R=lay(a), c=cs[j % len(cs)], broken=br)
        model(b, 'tyre', (-.10, 3.24 + .25, 3.68), a=8, sc=.84, R=rx(math.radians(97))); rubble(b, 34, (-.25, 1.3, 2.98, 3.75), (.012, .05), [('plaster', 'a5705c'), ('crackcon', '8d8272'), ('plaster', '6a5a50')], 46, 3.66)
        twigs(b, 60, (-.42, .9, 4.3, 7.8), (.06, .30), 0, 44, '6d6050', .0055, zf=lambda x, y: hz(x), up=.03); [plank(b, (x, y, hz(x) + .022), (x + .16 * math.cos(q), y + .16 * math.sin(q), hz(x + .16 * math.cos(q)) + .020), .03, .012, '5e5347') for x, y, q in ((-.36, 4.66, .3), (-.28, 4.76, .7), (-.22, 4.70, .1), (-.10, 4.78, .5), (.05, 4.72, -.2), (.12, 6.66, 1.0), (.02, 6.75, .2), (-.2, 7.5, .6))]
        def tin_(o, a, tl, w, h, mat, c, sd):
            with b.at(o, a=a, R=rx(tl)): U, V = np.meshgrid(np.linspace(-.5, .5, 12), np.linspace(-.5, .5, 9)); e = 1 + .05 * np.sin(U * 17 + sd) * (abs(V) > .45) + .05 * np.sin(V * 19 + sd); Q = np.stack([U * w * e, V * h * (1 + .06 * np.sin(U * 13 + sd)), .012 * np.sin(U * 8 + V * 5 + sd) + .010 * np.sin(V * 13)], -1); b.patch(Q, mat, c, grp='ds', dens=None)
        tin_((3.22, 3.30, 3.80), -24, .40, .92, .66, 'cement', '84695c', 1); tin_((2.92, 3.62, 3.96), 12, .12, .66, .52, 'dirtycon', (1.75, 1.6, 1.4), 2)
        for k in range(3): b.ball((2.98 + .21 * k - .3 * (k == 2), 2.62 - .05 * k, z + .03), .05 - .01 * k, 'crackcon', '6f665a', seg=8, rows=5, sq=(1, .8, .7), rel=.2, seed=k + 5)
        b.tube([(3.28 + .05 * math.sin(t * 2.2), 2.50 + .03 * t, z + .012) for t in np.linspace(0, 7, 24)], .006, 'plain', 'd9d2c4', seg=4); twigs(b, 14, (2.4, 3.5, 2.5, 3.0), (.1, .3), z, 21, '8a7a62', .003)
        # burnt timber, stacks and loose tiles on the brown sheets
        for a_, e_, w, t in (((1.75, 4.20), (2.92, 3.98), .07, .05), ((2.66, 5.78), (2.82, 6.72), .10, .06), ((.16, 4.59), (.19, 6.21), .115, .09), ((-.30, 8.85), (.61, 6.93), .10, .085), ((2.75, 7.35), (2.25, 7.45), .06, .04)): plank(b, (*a_, hz(a_[0]) + .035), (*e_, hz(e_[0]) + .035), w, t, '3b332c' if t != .085 else '857c6e')
        for k in range(6): tile(b, (1.10 + .03 * k, 5.10 + .015 * k, hz(1.1 + .03 * k) + .122), a=4 + 4 * (k % 3 - 1), R=ry(math.radians(62)), c=CT[k % 6])
        for k in range(4): tile(b, (2.02 + .02 * k, 6.12 + .01 * k, hz(2.0) + .012 + .030 * k), a=6 + 4 * (k % 2), R=ry(-.11), c=('6d5a4e', 'a2715c', '7a6558', 'b58570')[k])
        for k, (x, y) in enumerate(((1.42, 5.02), (1.5, 6.32), (1.32, 6.42), (1.9, 7.7), (2.55, 7.9), (2.7, 8.3), (2.4, 5.2), (1.7, 8.2), (2.2, 6.9))): tile(b, (x, y, hz(x) + .012), a=r.uniform(0, 360), R=ry(-.11), c=CT[k % 6] if k % 3 else CREAM_T[0], broken=k % 3)
        # lower terrace: tile, cable, rag, bits
        z = 2.605; tile(b, (3.86, 1.92, z), a=62, c='6d5f58'); b.tube([(3.70, 1.05, z + .01), (3.78, 1.35, z + .01), (3.95, 1.50, z + .012), (4.02, 1.78, z + .01)], .009, 'plastic', 'd9dcdb', seg=5); heap(b, (3.82, 1.34, z), .20, .12, .05, 'dcdcd6', seed=3, mat='plastic'); heap(b, (4.45, 1.9, z), .16, .10, .05, 'cbb9a4', seed=5, mat='plastic')
        for k in range(22): x, y = r.uniform(3.6, 5.5), r.uniform(.22, 3.1); s = r.uniform(.010, .028); b.ball((x, y, z + s * .3), s, 'crackcon', '8d8272', seg=6, rows=4, sq=(1, .8, .6), rel=.3, seed=k + 190)


# ------------------------------------------------------------------ yard, road, lane
def yard(b):
    g = lambda x, y: float(ground_z(x, y))
    with b.ctx(room=GD, grp='vl', chunk='#M'):
        x, y = 3.66, -6.50; scooter(b, (x, y, g(x, y) + .005), 187); x, y = 2.84, -3.90; soft(b, 'sackO0', (x, y, g(x, y) - .03), (.46, .42, .40), 35, 'hessian', 'a89c86', lv=0); wad(b, (x + .16, y - .27, g(x + .16, y - .27) - .01), .36, .22, .19, 'cfd0cb', 2, -30, 'poly', lv=0); wad(b, (x + .02, y - .04, g(x, y) + .33), .20, .16, .10, 'b8a98f', 4, 10, 'hessian', lv=1)
        for k, (x, y, s) in enumerate(((4.35, -2.55, .10), (5.1, -2.6, .07), (3.9, -3.1, .08), (5.45, -3.6, .06), (5.13, -4.2, .07), (3.5, -4.6, .09), (2.6, -3.4, .10), (-1.2, -2.6, .12), (1.5, -5.2, .10), (.2, -3.6, .08))): b.ball((x, y, g(x, y) + s * .3), s, 'crackcon', ('a39a8b', '8e8474', '9a8f80')[k % 3], seg=9, rows=6, sq=(1, .8, .6), rel=.22, seed=k + 9)
        scrap(b, 24, lambda r, n: (r.uniform(3.4, 6.4, n), r.uniform(-10.2, -2.6, n)), 1, zf=g, L=(.03, .10)); scrap(b, 20, lambda r, n: (r.uniform(-3.8, 3.4, n), r.uniform(-9.8, -2.0, n)), 2, zf=g)
        x, y = 5.35, -5.75; heap(b, (x, y, g(x, y)), .34, .16, .10, '2f8f55', seed=5, mat='plastic'); x, y = 5.3, -6.4; heap(b, (x, y, g(x, y)), .20, .14, .06, 'e4e4de', seed=6, mat='plastic'); x, y = 5.0, -4.3; heap(b, (x, y, g(x, y)), .22, .17, .08, 'dedcd4', seed=7, mat='plain')
        plank(b, (5.75, -5.25, g(5.75, -5.25) + .03), (6.15, -5.62, g(6.15, -5.6) + .03), .09, .025, 'b59a78'); plank(b, (3.6, -7.2, g(3.6, -7.2) + .02), (3.95, -7.05, g(3.95, -7) + .02), .05, .03, '5a4634')
        twigs(b, 60, (-3.8, 3.4, -6.5, -1.9), (.2, .8), 0, 17, '7a6b58', .006, zf=g, up=.08); twigs(b, 26, (3.4, 6.2, -9.8, -2.4), (.15, .5), 0, 18, '8a7a62', .005, zf=g, up=.05)
        for k, (x, y, h, r_) in enumerate(((-1.55, -1.62, .95, .055), (-1.30, -1.78, .70, .045), (-1.86, -1.74, .60, .05))): log(b, (x, y, g(x, y) - .1), (x + .05 * (-1) ** k, y - .04, g(x, y) + h), r_, '332b25', 210 + k, seg=9, k=.35)
        r_ = np.random.default_rng(8); [log(b, (x0, y0, g(x0, y0) + z0), (x0 + math.cos(a) * l, y0 + math.sin(a) * l * .5, g(x0, y0) + z0 + dz), q, ('5a5046', '71665a', '40372f')[i % 3], 230 + i, seg=5, k=.3) for i, (x0, y0, z0, a, l, dz, q) in enumerate(zip(r_.uniform(-2.4, -1.1, 58), r_.uniform(-2.3, -1.6, 58), r_.uniform(.02, .42, 58), r_.uniform(-.7, .7, 58), r_.uniform(.6, 1.5, 58), r_.uniform(-.1, .38, 58), r_.uniform(.005, .017, 58)))]
        # by the big tree on the left: leaning stick, boulder, sacking
        x, y = -.6, -3.2; b.ball((x, y, g(x, y) + .10), .20, 'crackcon', '8f8678', seg=11, rows=8, sq=(1, .8, .7), rel=.2, seed=77); b.rod((x - .35, y - .1, g(x, y)), (x - .75, y - .55, g(x, y) + 1.25), .016, 'bark2', '7d6c56', seg=7)
    with b.ctx(room=GD, grp='vl', chunk='#E'):
        x, y = 7.75, -3.55
        with b.at((x, y, g(x, y)), a=20): [b.box(q0, q1, 'plastic', '7d3f30', r=.008, rough=1.3) for q0, q1 in (((-.26, -.14, 0), (.26, .14, .02)), ((-.26, -.14, 0), (.26, -.12, .20)), ((-.26, .12, 0), (.26, .14, .20)), ((-.26, -.14, 0), (-.24, .14, .20)), ((.24, -.14, 0), (.26, .14, .20)))]; heap(b, (0, 0, .05), .44, .22, .22, 'c9ccc9', seed=8, mat='plastic')
        scrap(b, 34, lambda r, n: (r.uniform(6.3, 11.5, n), r.uniform(-9.5, -3.2, n)), 3, zf=g); twigs(b, 30, (6.4, 11, -8.5, -3.2), (.2, .8), 0, 19, '7a6b58', .006, zf=g, up=.08)
    with b.ctx(room=GD, grp='vl', chunk='#R'): scrap(b, 70, lambda r, n: (r.uniform(-12, 14, n), np.where(r.random(n) < .55, r.uniform(-11.6, -10.3, n), r.uniform(-17.0, -15.7, n))), 6, zf=g, L=(.06, .16))
    with b.ctx(room=LA, grp='vl'):
        scrap(b, 7, lambda r, n: (r.uniform(5.9, 7.3, n), r.uniform(-1.8, 5.6, n)), 7, zf=g, L=(.03, .08), cols=('cfcdc4', '8a9a90', 'b9b4a4')); scrap(b, 12, lambda r, n: (r.uniform(7.0, 15.0, n), r.uniform(5.1, 6.3, n)), 8, zf=g, L=(.03, .09), cols=('cfcdc4', '8a9a90', 'b9b4a4', '4a78a8')); heap(b, (6.92, 3.42, .10), .16, .10, .05, '2f9a55', seed=6, mat='plastic')
        plank(b, (8.15, 1.35, .47), (8.62, 3.95, .50), .17, .035, '8d7a64'); plank(b, (8.36, 1.45, .43), (8.80, 3.6, .46), .14, .03, '6d5c4a'); twigs(b, 24, (7.2, 8.5, 1.4, 4.9), (.2, .7), .34, 23, '7a6a56', .006, up=.15)
        # by the store and the annex: tins, clay pot, broom, bucket
        tin(b, (6.40, 6.02 - .15, g(6.4, 5.9)), .06, .13, '8a5a3a')


def build(b): shed(b); roof(b); yard(b)
