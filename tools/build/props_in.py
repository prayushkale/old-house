"""Furnishing of the indoor rooms, placed as seen in the walkthrough video."""
from props import *
from props_store import store
from props_purple import purple
from props_tq import turquoise


# ------------------------------------------------------------------ one-off objects
def stove(b, w=.92, d=.36, h=.075):
    """three-burner steel cooker, knobs towards +y"""
    c = 'c4c3bd'; b.box((-w / 2, -d / 2, .018), (w / 2, d / 2, h), 'steel', c, r=.008); [b.box((sx * (w / 2 - .06) - .02, sy * (d / 2 - .05) - .02, 0), (sx * (w / 2 - .06) + .02, sy * (d / 2 - .05) + .02, .02), 'plastic', '1b1b1a', r=.003) for sx in (-1, 1) for sy in (-1, 1)]
    for x in (-.31, 0, .31):
        spin(b, (x, -.02, h), [(.098, .0), (.092, .006), (.06, .003), (.05, .003)], 'steel', '8f8d86', seg=20); spin(b, (x, -.02, h), [(.045, 0), (.045, .014), (.036, .020), (0, .020)], 'metalpaint', '2a2724', seg=14)
        for k in range(4): q = math.pi / 4 + k * math.pi / 2; b.bar((x + .035 * math.cos(q), -.02 + .035 * math.sin(q), h + .026), (x + .115 * math.cos(q), -.02 + .115 * math.sin(q), h + .026), .006, .010, 'metalpaint', '201e1c', r=0); b.rod((x + .112 * math.cos(q), -.02 + .112 * math.sin(q), h), (x + .112 * math.cos(q), -.02 + .112 * math.sin(q), h + .028), .004, 'metalpaint', '201e1c', seg=5)
        b.tube([(x, d / 2, .045), (x, d / 2 + .022, .045)], .019, 'plastic', '1a1a1a', seg=12); b.box((x - .004, d / 2 + .018, .032), (x + .004, d / 2 + .03, .060), 'plastic', '2a2a2a', r=.001)


def lamp_brass(b, p, s=1.0, c=BRASS): spin(b, p, [(0, 0), (.024, 0), (.0255, .004), (.019, .010), (.0095, .016), (.0080, .026), (.0115, .030), (.0085, .034), (.0135, .040), (.0205, .050), (.0225, .060), (.0215, .061), (.0165, .052), (0, .045)], 'steel', c, seg=16, sc=s, rough=1.3)


def diya(b, p, s=1.0, c='4a4632'):
    """bell-shaped oil lamp stand"""
    spin(b, p, [(0, 0), (.040, 0), (.043, .006), (.040, .014), (.030, .030), (.022, .046), (.016, .056), (.021, .062), (.021, .068), (.012, .074), (.008, .084), (.012, .090), (.008, .098), (0, .102)], 'steel', c, seg=18, sc=s, rough=1.4)


def buddha(b, p, s=1.0, c='77736e'):
    """small cast figure, seated, hands in the lap, a disc behind the head"""
    with b.at(p, sc=s), b.ctx(grp='vl'):
        m = 'steel'; b.lathe([(0, 0), (.044, 0), (.047, .004), (.041, .010), (.046, .016), (.042, .021), (0, .022)], m, c, seg=18, rough=1.3); b.ball((0, -.004, .034), .046, m, c, seg=16, rows=8, sq=(1, .66, .34))
        for k in (-1, 1): b.tube([(k * .010, -.020, .034), (k * .040, -.012, .033), (k * .030, -.030, .036), (-k * .016, -.034, .034)], [.013, .014, .012, .008], m, c, seg=8, rough=1.3); b.tube([(k * .024, .002, .091), (k * .033, -.002, .070), (k * .030, -.014, .055), (k * .006, -.028, .049)], [.0085, .0085, .0075, .006], m, c, seg=7, rough=1.3); b.ball((k * .0125, .001, .124), .0045, m, c, seg=6, rows=4, sq=(.5, .7, 1.5))
        b.lathe([(0, .030), (.024, .034), (.021, .052), (.024, .072), (.027, .088), (.020, .098), (.0085, .103), (.0075, .110)], m, c, seg=14, rough=1.3); b.ball((0, .0, .122), .0145, m, c, seg=12, rows=8, sq=(.86, .92, 1.12)); b.ball((0, .001, .139), .0068, m, c, seg=9, rows=5)
        with b.at((0, .014, .118), R=rx(math.pi / 2)): b.lathe([(.026, 0), (.026, .003), (.021, .0035), (0, .0035)], m, c, seg=20, rough=1.3)
        with b.at((0, .017, .066), R=rx(math.pi / 2) @ np.diag([1, 1.45, 1.])): b.lathe([(.034, 0), (.034, .003), (.029, .0035), (0, .0035)], m, c, seg=20, rough=1.3)


def tablefan(b, p, a=0, c='c98f7a', body='e6e2d8', cage='b9b9b5'):
    with b.at(p, a=a), b.ctx(grp='vl'):
        spin(b, (0, 0, 0), [(0, 0), (.10, 0), (.105, .012), (.05, .03), (.022, .05), (.018, .16), (0, .16)], 'plastic', body, seg=18); b.tube([(0, .04, .26), (0, .13, .26)], .045, 'plastic', body, seg=12); b.rod((0, .05, .14), (0, .05, .26), .015, 'plastic', body)
        for y, r0 in ((-.045, .15), (.045, .15), (0, .165)): b.tube([(r0 * math.cos(t), y, .26 + r0 * math.sin(t)) for t in np.linspace(0, 6.2832, 25)], .0025, 'plastic', cage, seg=4, closed=True)
        for k in range(28): t = k * 2 * math.pi / 28; b.tube([(.03 * math.cos(t), -.06, .26 + .03 * math.sin(t)), (.13 * math.cos(t), -.05, .26 + .13 * math.sin(t)), (.166 * math.cos(t), 0, .26 + .166 * math.sin(t)), (.13 * math.cos(t), .045, .26 + .13 * math.sin(t))], .0011, 'plastic', cage, seg=3, cap=False)
        for k in range(3):
            with b.at((0, -.01, .26), R=ry(k * 2 * math.pi / 3)): s = np.linspace(0, 1, 6); b.patch(np.stack([np.stack([.02 + s * .12, np.full(6, -.012), -.02 - .05 * np.sin(s * 2.6)], 1), np.stack([.02 + s * .12, np.full(6, .014), .02 + .05 * np.sin(s * 2.6)], 1)]), 'plastic', c, grp='ds')
        b.ball((0, -.035, .26), .032, 'plastic', c, seg=12, rows=7)


def backpack(b, p, a=0):
    with b.at(p, a=a), b.ctx(grp='vl'):
        R_, K_ = 'a8161f', '191a1c'
        b.box((-.15, -.15, 0), (.15, -.01, .40), 'cloth', K_, r=.05); b.ball((0, -.08, .38), .15, 'cloth', K_, seg=14, rows=8, sq=(1, .48, .62)); b.box((-.125, -.215, .02), (.125, -.13, .25), 'cloth', R_, r=.038); b.box((-.10, -.235, .05), (.10, -.20, .19), 'cloth', K_, r=.02)
        for s in (-1, 1): b.tube([(s * .145, -.14, .03), (s * .152, -.15, .22), (s * .11, -.155, .43), (s * .03, -.12, .475)], .011, 'cloth', R_, seg=6); b.tube([(s * .08, -.01, .40), (s * .10, .0, .1), (s * .09, -.01, -.16)], .010, 'cloth', '3a3634', seg=5)
        b.tube([(-.03, -.02, .47), (0, -.03, .52), (.03, -.02, .47)], .007, 'cloth', K_, seg=6); b.box((-.02, -.238, .15), (.02, -.233, .17), 'plain', 'b9b4ac', r=0)


def gourd(b, p, r, L, seed=0, a=0, lean=90, ribs=0, neck=.25, dark=1.0):
    """pumpkin or large papaya with a marbled skin: radius r, length L along its own axis; lean 90 = lying down"""
    q = np.random.default_rng(seed); n, m = 13, 21; t = np.linspace(0, np.pi, n)[:, None]; th = np.linspace(0, 2 * np.pi, m); k = np.sin(t) ** .82 * (1 - neck * np.clip(np.cos(t), 0, 1) ** 1.2 + .06 * np.cos(t)); R_ = r * k * (1 + ribs * (np.abs(np.sin(th * 4.5 + seed)) - .6) * np.sin(t)); X_ = np.stack([R_ * np.cos(th), R_ * np.sin(th), np.broadcast_to(-np.cos(t) * L / 2 * (1 - .10 * (ribs > 0) * np.exp(-(np.sin(t) / .3) ** 2) * 2), (n, m))], -1); X_ = X_ * (1 + .035 * wob(X_ + seed, r * .8, seed))[..., None]
    mt, uv = hero('skin'); f = lambda v: 1 - np.abs((v % 2) - 1); T = np.stack([uv[0] + (uv[2] - uv[0]) * f(np.broadcast_to(th / np.pi, (n, m)) + seed * .3), uv[3] + (uv[1] - uv[3]) * np.broadcast_to(t / np.pi, (n, m))], -1)
    with b.at(p, a=a), b.at((0, 0, r * .97 if lean > 45 else L / 2 * .94), R=rx(math.radians(lean))): b.patch(X_, mt, None, uv=T, wrapu=True, grp='vl', rough=.55, mul=np.full((n, m, 3), dark) * (.80 + .25 * np.sin(t))[..., None]); b.tube([(0, 0, L * .47), (.004, .003, L * .5 + .02)], [.012, .008], 'bark2', '5a5230', seg=6)


# ------------------------------------------------------------------ kitchen
def kitchen(b):
    with b.ctx(room='kitchen', grp='vl'):
        zt = 1.28
        with b.at((-1.30, .47, zt)): stove(b)
        plate(b, (-.70, .60, zt), .115); mug(b, (-2.16, .60, zt), a=60, c='d63a86'); heap(b, (-2.42, .38, zt), .22, .18, .09, '1c1d1f', seed=5, mat='plastic', n=9); bottle(b, (-1.00, .13, 1.555), .028, .16, 'd9d3bd', 'c9b98a')
        with b.at((-1.20, .73, .50), R=rx(math.radians(7))): b.box((-.22, -.012, 0), (.17, .006, .62), 'doorwood', '2e2a28', r=.004)                                  # dark panel leaning under the worktop
        # worktop along the side wall
        bucket(b, (-2.27, 1.00, zt), .130, .160, .40, '2fb5bd', flip=True, a=20); ghada(b, (-2.30, 1.315, zt), 1.05); ghada(b, (-2.30, 1.315, zt + .250), .80); kettle(b, (-2.42, 1.635, zt), .076, .175)
        plate(b, (-2.13, 1.575, zt), .115); heap(b, (-2.13, 1.58, zt + .006), .10, .07, .015, 'c98a50', seed=3, n=7); heap(b, (-2.27, 1.635, zt), .14, .10, .065, 'd8c6b6', seed=8, mat='newsprint', n=9); heap(b, (-2.29, 1.62, zt + .02), .07, .06, .05, 'c0603a', seed=11, mat='plain')
        for k in range(6): plate(b, (-2.19 + .003 * k, 1.915, zt + .004 + k * .012), .092 - .001 * (k % 3), seg=18)
        [plate(b, (-2.41, 1.925, zt + .004 + k * .014), .118 - .003 * (k % 2), seg=20) for k in range(3)]; spin(b, (-2.41, 1.925, zt + .062), [(.112, 0), (.116, .004), (.114, .012), (.060, .022), (0, .024)], 'steel', SS, seg=20, R=rx(.12) @ ry(.06))
        for x, y in ((-2.30, 1.76), (-2.21, 1.75)): [b.tube([(x + .045 * math.cos(t) + .05 * k, y + .045 * math.sin(t), zt + .004) for t in np.linspace(0, 6.2832, 15)], .0025, 'steel', SS, seg=4, closed=True) for k in (0, 1)]
        # under it: two shelves and the corner behind the pier
        zs, zb = .935, .62; mound(b, (-2.20, .54, .50), .60, .52, .11, '55524a', 4, 0, 'cement', n=13); mound(b, (-2.36, .42, .50), .34, .36, .19, '3a3732', 9, 0, 'cement', n=11); [b.patch(q_, 'crackcon', '0f0e0c', grp='vl') for q_ in (np.array([[(-2.584, .30, .50), (-2.584, .84, .50)], [(-2.584, .30, 1.10), (-2.584, .84, 1.08)]]), np.array([[(-1.56, .206, .50), (-2.585, .206, .50)], [(-1.56, .206, 1.04), (-2.585, .206, 1.10)]]))]
        for x, y, r_ in ((-2.17, 1.03, .066), (-2.16, 1.175, .066)): spin(b, (x, y, zs), [(r_ * .98, 0), (r_, .004), (r_ * .97, .028), (r_ * 1.03, .031), (r_ * .98, .036), (r_ * .93, .058), (r_ * .70, .082), (r_ * .3, .092), (0, .093)], 'steel', SS, seg=18)
        [bowl(b, (-2.17, 1.345, zs + .016 * k), .098 - .006 * k, .048) for k in range(4)]; bowl(b, (-2.18, 1.345, zs + .066), .072, .042, 'plastic', 'b7cf3e'); liner_x(b, -2.55, -2.068, 1.475, 1.915, zs, .02, 3)
        mug(b, (-2.27, 1.655, zs), a=200, r=.046, h=.105, c='131316'); handi(b, (-2.27, 1.755, zs), .044, .058); jar(b, (-2.27, 1.865, zs), .042, .095, 'e9e6de', 'e9e6de', .004, label='label6'); heap(b, (-2.27, 1.865, zs + .10), .085, .075, .03, 'e6e0d8', seed=5, mat='plain'); handi(b, (-2.16, 1.885, zs), .040, .062); tumbler(b, (-2.12, 1.825, zs), .032, .078, c='8d8791'); spin(b, (-2.17, 1.745, zs + .002), [(0, .006), (.056, .006), (.060, .003), (.058, 0)], 'plastic', 'e6e6e0', seg=18); b.bar((-2.24, 1.64, zs + .020), (-2.12, 1.80, zs + .014), .020, .003, 'steel', '55585a', r=0); b.tube([(-2.14, 1.775, zs + .015), (-2.09, 1.835, zs + .012)], .009, 'plastic', '2f64b8', seg=7)
        liner_x(b, -2.55, -2.05, .98, 1.90, zb, .0, 5); handi(b, (-2.13, 1.035, zb), .068, .075, up=False); spin(b, (-2.27, 1.115, zb), [(0, 0), (.050, 0), (.052, .006), (.052, .098), (.045, .112), (.041, .118), (.041, .128), (.050, .134), (.047, .135), (.036, .12)], 'steel', 'a4a49e', seg=16); handi(b, (-2.33, 1.235, zb), .062, .075, up=False); handi(b, (-2.12, 1.21, zb), .064, .075, up=False)
        spin(b, (-2.16, 1.50, zb), [(.082, 0), (.086, .010), (.100, .085), (.112, .098), (.110, .104), (.094, .100), (.082, .030), (0, .026)], 'plastic', 'b81f2c', seg=20); [b.box((-2.16 + .095 * math.cos(q) - .022, 1.50 + .095 * math.sin(q) - .022, zb), (-2.16 + .095 * math.cos(q) + .022, 1.50 + .095 * math.sin(q) + .022, zb + .060), 'plastic', 'b81f2c', r=.008) for q in np.arange(4) * math.pi / 2 + .6]
        pan(b, (-2.13, 1.80, zb), a=128, r=.085, L=.26)
        # shelves: newspaper, jars, tumblers, prayer corner
        xa, xb, yf = -2.42, -1.38, 2.59
        for z, d, s in ((2.12, .004, 1), (1.62, .012, 2), (1.12, .010, 4), (.555, .03, 6)): liner(b, xa + .01, xb - .01, yf + .015, 3.04, z, d, s)
        z = 2.12; b.box((-2.39, 2.68, z), (-2.21, 2.90, z + .135), 'plastic', 'c3cfcf', r=.012, rough=.35); b.box((-2.40, 2.67, z + .135), (-2.20, 2.91, z + .160), 'plastic', '3446b4', r=.006); b.box((-2.26, 2.74, z + .160), (-2.215, 2.82, z + .195), 'plastic', '3446b4', r=.012); bowl(b, (-2.16, 2.69, z), .034, .055)
        b.box((-2.09, 2.68, z), (-1.96, 2.78, z + .060), 'steel', 'b4b4ae', r=.008); b.box((-2.075, 2.69, z + .060), (-1.975, 2.77, z + .125), 'plastic', 'e7e4d6', r=.016); jar(b, (-1.96, 2.79, z), .040, .13, 'c9c36a', 'e6e3d6', .02); spin(b, (-2.02, 2.90, z), [(0, 0), (.062, 0), (.066, .02), (.056, .13), (.048, .15), (.050, .156), (.030, .172), (.010, .178), (.012, .19), (0, .194)], 'steel', SS, seg=16); b.tube([(-1.965, 2.90, z + .13), (-1.925, 2.90, z + .11), (-1.93, 2.90, z + .05), (-1.962, 2.90, z + .03)], .005, 'plastic', 'e6e3da', seg=6)
        heap(b, (-1.80, 2.76, z), .15, .14, .15, 'd8c4b0', seed=4, mat='newsprint', n=10); heap(b, (-1.80, 2.77, z + .02), .13, .12, .10, 'b98f72', seed=14, mat='plain'); heap(b, (-1.56, 2.88, z), .40, .22, .15, '86704a', seed=9, mat='plain', n=10); spin(b, (-1.63, 2.72, z), [(0, 0), (.10, 0), (.128, .022), (.123, .024), (.098, .006), (0, .006)], 'plastic', '27409e', seg=20); spin(b, (-1.485, 2.735, z), [(0, 0), (.088, 0), (.100, .034), (.104, .036), (.098, .036), (.084, .006), (0, .006)], 'steel', SS, seg=22)
        z = 1.62; heap(b, (-2.33, 2.76, z), .16, .17, .10, 'cfc3bd', seed=1, mat='newsprint', n=9); heap(b, (-2.36, 2.72, z + .02), .06, .05, .06, 'a8323a', seed=15, mat='plain'); bowl(b, (-2.27, 2.90, z), .058, .075, 'plastic', '55b3ae'); [spin(b, (-2.14, 2.73, z + .040 * k), [(0, 0), (.052, 0), (.055, .003), (.055, .034), (.058, .037), (.055, .040), (0, .040)], 'steel', SS, seg=20) for k in range(2)]; jar(b, (-2.165, 2.905, z), .044, .165, 'b8391e', '1b1f33', .028, 'label0', neck=.95); crumple(b, (-2.00, 2.79, z), .15, .13, .12, '0d0e10', seed=6, k=.20); b.tube([(-2.00, 2.78, z + .09), (-2.045, 2.79, z + .145), (-2.10, 2.80, z + .15), (-2.135, 2.80, z + .115)], [.030, .026, .022, .012], 'poly', '0d0e10', seg=9, up=(0, 1, 0)); plate(b, (-2.01, 2.66, z), .042, seg=14); plate(b, (-1.945, 2.66, z), .030, seg=12)
        jar(b, (-1.905, 2.80, z), .037, .14, '9c5a36', 'c99a3e', .020, 'label6'); jar(b, (-1.83, 2.695, z), .040, .098, '1f8a44', '1f7a3a', .022, 'label5', neck=.95); jar(b, (-1.855, 2.925, z), .046, .175, '7a3a2c', 'c99a3e', .022)
        for x, y, r_, h_ in ((-1.765, 2.775, .058, .150), (-1.635, 2.86, .058, .125)): spin(b, (x, y, z), [(0, 0), (r_ * .80, 0), (r_ * .82, .004), (r_ * .97, h_ * .93), (r_ * 1.04, h_ * .94), (r_ * 1.05, h_), (r_ * .98, h_), (0, h_ * .985)], 'plastic', 'd2d63c', seg=20, rough=.7)
        jar(b, (-1.69, 2.755, z), .034, .108, 'a8642e', 'dfb21e', .020, 'label6'); bowl(b, (-1.665, 2.67, z), .046, .038); jar(b, (-1.545, 2.765, z), .049, .118, 'c8792a', SS, .020, neck=.98); jar(b, (-1.505, 2.90, z), .046, .115, 'b5702c', 'd8961e', .020, neck=.98); jar(b, (-1.435, 2.745, z), .044, .128, 'b98a5a', 'c99a3e', .020, neck=.96); [b.tube([(-1.545, 2.765, z + .03 + .024 * k), (-1.545, 2.765, z + .036 + .024 * k)], .0498, 'plastic', 'd89a4a', seg=14, cap=False) for k in range(3)]
        z = 1.12; T = lambda x, y, r_=.031, h=.105: spin(b, (x, y, z), [(r_, 0), (r_ * 1.0, .003), (r_ * .80, h), (r_ * .74, h + .002), (0, h - .002)], 'steel', SS, seg=16)
        for k in range(8): b.tube([(-2.375 + .002 * (k % 2), 2.665, z + .026 * k), (-2.375, 2.665, z + .026 * k + .022)], .028, 'steel', SS, seg=14)
        [T(*q) for q in ((-2.255, 2.655), (-2.165, 2.665), (-1.915, 2.665, .034, .135), (-1.765, 2.705, .033, .108), (-2.30, 2.77), (-2.205, 2.79, .028, .10))]
        for x, y, h in ((-2.315, 2.665, .10), (-2.35, 2.80, .11), (-2.085, 2.67, .10), (-1.845, 2.70, .115), (-2.26, 2.86, .10), (-2.13, 2.80, .10)): glass(b, (x, y, z), .033, h)
        mug(b, (-2.065, 2.795, z), a=30, r=.040, h=.105, c='c4c4c0'); mug(b, (-2.005, 2.715, z), a=210, r=.031, h=.075, c='c0c0bc'); b.tube([(-2.005, 2.715, z + .024), (-2.005, 2.715, z + .046)], .0305, 'plain', '26262a', seg=14, cap=False); [mug(b, (x_, 2.905, z), a=40, r=.034, h=.070, c='c6c5c0') for x_ in (-1.87, -1.775)]
        with b.at((-1.92, 3.035, z), R=rx(-.10)): quad(b, -.40, .28, .0, .125, -.004, mat='newsprint', c=1.0)
        for x_, r_, a_ in ((-2.34, .066, 12), (-2.20, .074, -8), (-2.06, .070, 5), (-1.95, .060, -12), (-1.86, .056, 9), (-1.70, .060, 0)): spin(b, (x_, 2.985, z + r_ * .96), [(0, .006), (r_ * .55, .010), (r_ * .72, .003), (r_ * .97, .004), (r_, .0), (r_ * .96, -.002)][::-1], 'steel', '8f8f8a', seg=18, a=a_, R=rx(math.radians(76)))
        jar(b, (-1.625, 2.715, z), .082, .165, 'c08a5a', 'd68c22', .024, neck=.98, rough=.35, lr=.088); lattice(b, (-1.505, 2.945, z), .050, .060, .10, '1f58a8', 12, handle=False); b.tube([(-1.51, 2.94, z + .03), (-1.50, 2.95, z + .06)], .040, 'plastic', '1b7f94', seg=12); b.bar((-1.50, 2.95, z + .05), (-1.445, 2.96, z + .20), .022, .004, 'plastic', 'b01f2e', r=0); b.bar((-1.53, 2.93, z + .05), (-1.56, 2.96, z + .17), .012, .004, 'plastic', '1b1b1e', r=0); b.rod((-1.47, 2.93, z + .05), (-1.41, 2.90, z + .16), .004, 'steel', SS, seg=6)
        handi(b, (-1.435, 2.815, z), .042, .062); bowl(b, (-1.435, 2.815, z + .062), .050, .030, 'steel', '3c3c3a'); bowl(b, (-1.435, 2.815, z + .085), .048, .024); b.bar((-1.55, 2.645, z + .008), (-1.45, 2.625, z + .008), .018, .003, 'steel', '8b8d8c', r=0); b.tube([(-1.455, 2.626, z + .008), (-1.395, 2.614, z + .008)], .0085, 'plastic', '22457c', seg=7)
        z = .555; b.box((-2.02, 2.78, z), (-1.64, 3.005, z + .044), 'plain', '6a1a1a', r=.004)
        with b.at((-1.83, 2.89, z)): spread(b, .42, .25, .057, None, 'cloth', 'b3101f', .058, 3, .004)
        with b.at((-1.955, 2.965, z + .165)): framed(b, .150, .195, 'deity', fr='3a1410', t=.012, lean=8)
        buddha(b, (-1.745, 2.950, z + .058), 1.28)
        with b.at((-1.505, 2.955, z + .130), a=-14): framed(b, .165, .25, None, c='ddd5bf', fr='d5ccb4', t=.003, d=.006, lean=12); [b.bar((s_ * .034, -.010, -.0 + .0), (0, -.010, t_ * .038), .003, .001, 'plain', 'a8894a', up=(0, 1, 0), r=0) for s_ in (-1, 1) for t_ in (-1, 1)]; quad(b, -.045, .045, .078, .084, -.012, mat='plain', c='8a7a5a'); quad(b, -.032, .032, .064, .069, -.012, mat='plain', c='8a7a5a')
        with b.at((-1.425, 2.985, z + .115), a=-10): framed(b, .12, .20, None, c='6d6a62', fr='1c1512', t=.012, lean=6)
        plate(b, (-1.845, 2.845, z + .062), .042, seg=16); heap(b, (-1.845, 2.845, z + .066), .05, .05, .010, '8a5a30', seed=3, mat='litter'); heap(b, (-1.68, 2.825, z + .060), .10, .07, .022, 'cfc9d4', seed=12, mat='poly'); plate(b, (-1.875, 2.665, z), .078, seg=22, c='7d7a72'); lamp_brass(b, (-1.875, 2.665, z + .008), 1.45); b.ball((-1.835, 2.655, z + .016), .008, 'cloth', '8a3a4a', seg=7, rows=5); diya(b, (-1.78, 2.37, .50), 1.15)
        b.box((-1.685, 2.725, z), (-1.635, 2.755, z + .014), 'plain', 'c9903a', r=0); b.bar((-1.62, 2.76, z + .006), (-1.535, 2.62, z + .006), .012, .010, 'plain', 'c8b48c', r=0); heap(b, (-1.62, 2.655, z + .002), .055, .05, .025, 'ee5a28', seed=8, mat='cloth'); [heap(b, (x_, y_, z + .002), .09, .06, .025, 'e2d8cc', seed=s_, mat='plain') for x_, y_, s_ in ((-2.05, 2.70, 4), (-2.10, 2.66, 5))]; sheetp(b, (-2.13, 2.86, z + .003), .20, .11, -8, 'dfe0d6', seed=2); flatq(b, -2.16, -2.07, 2.835, 2.875, z + .012, mat='plain', c='5f9a2a', a=-8)
        tin(b, (-1.425, 2.775, z), .026, .10, '3c2f26'); jar(b, (-1.435, 2.70, z), .024, .075, '5a4334', '7a6a58', .012)
        # ledge and loft
        heap(b, (-1.98, .47, 2.55), .72, .30, .17, 'b3a184', seed=7, n=15); heap(b, (-1.75, .44, 2.55), .38, .28, .12, 1.0, seed=3, mat='newsprint', n=11); model(b, 'trash', (-2.86, .98, 2.58), a=40, sc=.55)
        cloth_band = [(-2.5, .62, 2.57), (-2.2, .60, 2.60), (-1.9, .66, 2.57)]; b.tube(cloth_band, .02, 'cloth', '8d7a60', seg=6)


def liner_x(b, x0, x1, y0, y1, z, drop, seed):
    """newspaper on a shelf whose front edge faces +x"""
    with b.at((x1, y0, z), a=90): liner(b, 0, y1 - y0, 0, x1 - x0, 0, drop, seed)


# ------------------------------------------------------------------ corridor
def corridor(b):
    with b.ctx(room='corridor', grp='vl'):
        with b.at((-2.6, 3.085, 0), a=-90):
            with b.at((-.05, 0, 1.83)): b.box((-.05, -.045, -.035), (.05, 0, -.028), 'rust', .8, r=.001); b.box((-.05, -.004, -.04), (.05, 0, .05), 'rust', .75, r=.001); [b.box((s * .05 - .003, -.045, -.035), (s * .05 + .003, 0, .0), 'rust', .8, r=0) for s in (-1, 1)]
            lattice(b, (.03, -.085, 1.53), .050, .072, .105, 'c22a5e', 14); [b.bar((.02 + .02 * k, -.085, 1.55), (.0 + .045 * k, -.085 + .02 * (k % 2), 1.70), .011, .006, 'plastic', c, r=.002) for k, c in enumerate(('d9d4c8', '3f6fb8', 'e6e3dc'))]; b.rod((.03, 0, 1.72), (.03, -.04, 1.725), .003, 'steel', '6b655a', seg=5)
            for q in ((.0, 0, 2.2),): b.tube([(q[0], 0, q[2]), (q[0], -.03, q[2])], .035, 'oldwood', '5a4334', seg=14); b.tube([(q[0], -.03, q[2]), (q[0], -.075, q[2] - .01)], .02, 'plastic', '2a2522', seg=10)
            heap(b, (.03, -.20, 1.165), .30, .24, .07, 'a51525', seed=3, n=11); heap(b, (-.07, -.16, 1.18), .15, .14, .07, '1c1c20', seed=8, n=8); heap(b, (.08, -.24, 1.20), .10, .09, .04, 'd9d9d6', seed=2, n=7, mat='plain')
            cloth(b, lambda U, V: np.stack([.10 + .11 * U + .02 * np.sin(V * 5), -.36 - .025 * np.sin(U * 6 + V * 2) - .03 * (1 - V), .74 + .45 * V - .02 * np.sin(U * 9)], -1), 9, 9, 'cloth', 'b01524')
            tub(b, (.0, -.25, .84), .17, .10, 'a9c4a6'); b.rod((-.02, -.02, .82), (-.02, -.40, .82), .012, 'rust', .7); b.rod((.10, -.02, .82), (.10, -.40, .82), .012, 'rust', .7); handi(b, (.02, -.24, .50), .12, .16, '6d6a62'); bucket(b, (-.26, -.18, .50), .09, .115, .22, '3a3f44', bail=True)
        bucket(b, (-3.60, 3.74, .505), .13, .165, .29, '1c1d1f'); slippers(b, (-3.36, 3.12, .505), a=170, c='27303f'); slippers(b, (-2.95, 3.80, .505), a=80, c='5a2c24', gap=.13)


# ------------------------------------------------------------------ hall and loft
def jerry(b, p, a=0, c='e0b41c', cap='c02a22', w=.155, h=.27, label=None, lc='f2f0e6', c2=None):
    """two-litre-and-more plastic can with a moulded handle"""
    with b.at(p, a=a), b.ctx(grp='vl'):
        r = w / 2; S = np.diag([1, .72, 1.])
        with b.at((0, 0, 0), R=S): b.lathe([(0, 0), (r * .9, 0), (r, h * .03), (r, h * .24), (r * .95, h * .27), (r, h * .30), (r, h * .58), (r * .93, h * .66), (r * .60, h * .80), (r * .30, h * .87), (r * .28, h * .93)], 'plastic', c, seg=16, rough=.6)
        if c2:
            with b.at((0, 0, 0), R=S): b.lathe([(r * 1.012, h * .30), (r * 1.012, h * .55), (r * .95, h * .655)], 'plastic', c2, seg=16, rough=.6)
        with b.at((0, 0, 0), R=S): b.lathe([(r * .36, h * .92), (r * .37, h * .995), (r * .30, h), (0, h)], 'plastic', cap, seg=12, rough=.7)
        b.tube([(r * .22, 0, h * .90), (r * .62, 0, h * .97), (r * .95, 0, h * .90), (r * 1.0, 0, h * .74), (r * .92, 0, h * .60)], [.011, .013, .013, .013, .012], 'plastic', c2 or c, seg=7)
        if label: m, uv = hero(label); th = np.linspace(-1.05, 1.05, 7); b.patch(np.stack([np.stack([r * 1.016 * np.sin(th), -r * .72 * 1.02 * np.cos(th), 0 * th + z], 1) for z in (h * .10, h * .50)]), m, None, uv=uv, rough=.7)


def racket(b, p, a=0, c='a83a3a', g='e6e8e0', L=.66, sc=1.0):
    with b.at(p, a=a, sc=sc), b.ctx(grp='vl'):
        b.tube([(.10 * math.cos(t), .135 * math.sin(t), .012) for t in np.linspace(0, 6.2832, 21)], .008, 'plastic', c, seg=6, closed=True); b.rod((0, -.135, .012), (0, -.34, .014), .008, 'plastic', c, seg=6); b.tube([(0, -.33, .015), (0, -.47, .016)], .017, 'plastic', g, seg=8); b.box((-.022, -.50, .0), (.022, -.465, .034), 'plastic', g, r=.008)
        for i in range(7): x = -.081 + .027 * i; e = .13 * math.sqrt(max(1 - (x / .098) ** 2, 0)); b.rod((x, -e, .012), (x, e, .012), .0009, 'plain', 'cfcab8', seg=3, cap=False)
        for i in range(9): y = -.108 + .027 * i; e = .096 * math.sqrt(max(1 - (y / .132) ** 2, 0)); b.rod((-e, y, .013), (e, y, .013), .0009, 'plain', 'cfcab8', seg=3, cap=False)


def straws(b, p, n, L, spread, down=.8, c='9a865c', seed=0, a=0, r0=.0022):
    """bunch of loose straw drooping over an edge; local -y is the free side"""
    r = np.random.default_rng(seed)
    with b.at(p, a=a), b.ctx(grp='vl'):
        for i in range(n):
            x = r.normal(0, spread * .4); l = L * r.uniform(.5, 1.15); d = r.uniform(.5, 1) * down; q = r.normal(0, .35); P = np.array([[x * .7, .10, .02 + r.uniform(0, .03)], [x, 0, .025 + r.uniform(0, .02)], [x + q * l * .3, -l * (1 - d) * .8 - .02, -l * d * .35], [x + q * l * .6, -l * (1 - d) - .02, -l * d]]); b.tube(P, [r0, r0, r0 * .9, r0 * .5], 'hessian', np.array(hexc(c)) * r.uniform(.6, 1.35), seg=3, cap=False)


def bench(b):
    """carved bench: turned posts, three arched panels in the back, a flat arm at the left"""
    w, d, c = 1.36, .50, '3f2b26'; post = [(.020, 0), (.028, .03), (.020, .06), (.032, .10), (.036, .16), (.024, .20), (.030, .24), (.034, .33), (.034, .40)]; fin = [(.022, 0), (.027, .035), (.018, .06), (.028, .10), (.024, .16), (.030, .205), (.016, .235), (.028, .26), (.018, .285), (.024, .31), (.010, .335), (0, .35)]
    b.box((-w / 2, -d / 2, .385), (w / 2, d / 2, .425), 'doorwood', c, r=.006); b.box((-w / 2, -d / 2 + .01, .31), (w / 2, -d / 2 + .035, .385), 'doorwood', c, r=.003); b.box((-w / 2, d / 2 - .05, .31), (w / 2, d / 2 - .03, .385), 'doorwood', c, r=.003)
    for sx in (-1, 1):
        for sy in (-1, 1): spin(b, (sx * (w / 2 - .045), sy * (d / 2 - .045), 0), post, 'doorwood', '4b352d', seg=10)
        spin(b, (sx * (w / 2 - .045), d / 2 - .035, .42), fin, 'doorwood', c, seg=10)
    spin(b, (-w / 2 + .045, -d / 2 + .05, .42), [(.026, 0), (.030, .04), (.020, .07), (.032, .11), (.026, .16), (.020, .19), (.030, .215)], 'doorwood', c, seg=10); b.tube([(-w / 2 + .045, -d / 2 - .02, .625), (-w / 2 + .045, -d / 2 + .06, .650), (-w / 2 + .045, 0, .640), (-w / 2 + .045, d / 2 - .03, .66)], [.026, .036, .028, .024], 'doorwood', c, seg=8)
    b.box((-w / 2 + .06, d / 2 - .05, .46), (w / 2 - .06, d / 2 - .02, .49), 'doorwood', c, r=.004)
    n = 3; pw = (w - .16) / n
    for k in range(n):
        xc = -w / 2 + .08 + pw * (k + .5); t = np.linspace(0, 1, 13); xs = xc + (t - .5) * (pw - .05); zt = .600 + .065 * np.sin(np.pi * t) ** .7
        for y_, f_ in ((d / 2 - .046, False), (d / 2 - .024, True)): b.patch(np.stack([np.stack([xs, 0 * t + y_, 0 * t + .485], 1), np.stack([xs, 0 * t + y_, zt], 1)]), 'tabwood', '96582c', flip=f_)
        b.patch(np.stack([np.stack([xs, 0 * t + d / 2 - .046, zt], 1), np.stack([xs, 0 * t + d / 2 - .024, zt], 1)]), 'tabwood', '7c4522')
        for x_ in ([xc - pw / 2] if k else []): b.box((x_ - .026, d / 2 - .05, .485), (x_ + .026, d / 2 - .02, .625), 'doorwood', c, r=.006, rot=1); spin(b, (x_, d / 2 - .035, .62), [(.030, 0), (.036, .012), (.022, .03), (.012, .05), (0, .058)], 'doorwood', '2e201c', seg=9)
    with b.at((0, 0, 0)): spread(b, w - .10, d - .10, .422, None, 'cloth', '6a3134', .0, 5, .0, sides=(0, 0, 0, 0))
    b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, .45)); b.cbox((-w / 2, d / 2 - .06, 0), (w / 2, d / 2, .74))


def xstool(b, h=.42, w=.38, d=.34, top='6a5242', c='17181a'):
    """little iron stool with crossed legs"""
    b.box((-w / 2 - .02, -d / 2 - .02, h - .022), (w / 2 + .02, d / 2 + .02, h), 'tabwood', top, r=.004)
    for sy in (-1, 1):
        y = sy * (d / 2 - .012); b.bar((-w / 2, y, 0), (w / 2 - .02, y, h - .03), .022, .012, 'metalpaint', c, r=0); b.bar((w / 2, y, 0), (-w / 2 + .02, y, h - .03), .022, .012, 'metalpaint', c, r=0); [b.box((x - .010, y - .010, 0), (x + .010, y + .010, h - .02), 'metalpaint', c, r=0) for x in (-w / 2 + .01, w / 2 - .01)]; b.box((-w / 2, y - .008, h - .045), (w / 2, y + .008, h - .02), 'metalpaint', c, r=0)
    for sx in (-1, 1): b.rod((sx * (w / 2 - .01), -d / 2, .10), (sx * (w / 2 - .01), d / 2, .10), .008, 'metalpaint', c, seg=6)


def hall(b):
    zf = .40
    with b.ctx(room='hall', grp='vl'):
        rings(b, (.02, 3.52, .503), ['8a5f7e', '7d5a74', '6f7a72', '7a8a80', '66746d', '7f8f86', '5f6c66', '76857c', '59655f'], .27); rings(b, (1.24, 3.58, .503), ['5c6c6e', '516063', '627174', '4f5e61', '647477', '536265', '5f6f72', '4c5a5d'], .205)
        # slotted-angle rack: jars, bundles of cloth, two cans; bricks underneath
        zs = (.20, .68, 1.02, 1.28, 1.58); rack(b, (.61, 8.41, zf), 0, .70, .40, 1.62, zs, c='4c5450'); z = zf
        jar(b, (0.73, 8.33, z + zs[3]), .056, .19, '4f6a2e', 'c0842c', .026, neck=.8, rough=.35, label='label5'); jar(b, (0.87, 8.36, z + zs[3]), .052, .19, '5b4636', '3d2f28', .024, neck=.8, rough=.35)
        heap(b, (0.47, 8.36, z + zs[2]), .26, .24, .13, '8c2f88', seed=2); heap(b, (0.69, 8.38, z + zs[2]), .26, .24, .07, '3b444e', seed=5); heap(b, (0.79, 8.31, z + zs[2]), .14, .12, .05, 'aeb6c4', seed=9); heap(b, (0.35, 8.31, z + zs[2]), .10, .12, .06, '6a4a42', seed=11)
        liner(b, .29, .93, 8.22, 8.59, z + zs[1], .05, 7); heap(b, (0.53, 8.35, z + zs[1]), .32, .26, .12, '6b5a2c', seed=4); heap(b, (0.77, 8.35, z + zs[1]), .26, .26, .15, '6a2038', seed=12); heap(b, (0.83, 8.28, z + zs[1]), .12, .12, .07, 'b99c34', seed=9); heap(b, (0.65, 8.30, z + zs[1]), .14, .10, .08, '5a2030', seed=22)
        jerry(b, (0.69, 8.32, z + zs[0]), a=-8, c='e2b51a', cap='c8302a', w=.155, h=.29); jerry(b, (0.86, 8.33, z + zs[0]), a=12, c='e6e8e2', cap='14704a', w=.15, h=.275, c2='1c6a48', label='label5')
        r = np.random.default_rng(23)
        for i in range(17):
            x, y, s = r.uniform(.05, 1.12), r.uniform(8.00, 8.60), r.uniform(.8, 1.05)
            with b.at((x, y, zf + .03 + (.045 if .3 < x < .92 and y > 8.24 else 0) * r.random()), a=r.uniform(0, 360), R=rx(r.normal(0, .16)) @ ry(r.normal(0, .14))): L = r.choice([.22, .16, .12]) * s; b.box((-L / 2, -.05 * s, -.033), (L / 2, .05 * s, .033), 'crackcon', ('4d3a33', '473630', '55504b', '7a7268', '4a3831')[i % 5], r=.012)
        stonepile(b, 6, (.05, 1.15, 7.98, 8.5), (.05, .09), zf, 3, np.array(hexc('8d8a82')), mat='crackcon'); heap(b, (.6, 8.52, zf), .6, .22, .10, '3c332b', seed=17)
        # carved bench with carrier bags, a red cloth over papers on a stool at its end
        with b.at((1.935, 7.47, zf)):
            bench(b); s = .425
            soft(b, 'bagK2', (-.45, .05, s), (.34, .27, .42), 20, 'poly', 'dddcd2', lv=0); standbag(b, (-.21, .13, s), .20, .10, .27, 'e4e5e1', 1, 4, lv=1); standbag(b, (-.055, .03, s), .25, .17, .42, '18171a', 0, -6, print_='blackbag', lv=0); soft(b, 'bagS1', (.215, .06, s), (.24, .15, .37), 12, 'poly', 'e6e7e2', lv=0, R=ry(math.radians(17))); standbag(b, (.40, .12, s), .26, .13, .38, '1c1c20', 2, -10, lv=1)
            b.tube([(.13, -.03, s + .30), (.18, -.05, s + .39), (.25, -.04, s + .36), (.33, -.02, s + .22), (.37, -.05, s + .10)], .008, 'plastic', '161618', seg=6); heap(b, (.36, -.09, s), .24, .15, .12, '1b1b1e', seed=62, mat='poly'); soft(b, 'bagK1', (.13, -.12, s), (.15, .14, .13), 60, 'poly', '3aa392', lv=1)
            heap(b, (-.24, -.12, s), .34, .20, .14, 'c58f94', seed=61); heap(b, (-.45, -.13, s), .30, .16, .08, '4a4e58', seed=63); heap(b, (.52, -.10, s), .20, .20, .06, '7a6a60', seed=64, mat='newsprint')
        with b.at((2.66, 7.15, zf), a=-6): xstool(b); papers(b, (-.14, .14, -.12, .12), .425, 8, 3, news=.6, size=(.22, .28), dz=.010); [flatq(b, -.15 + .01 * k, .15, -.12, .13 - .01 * k, .43 + .016 * k, mat='plain', c=('d9cdb4', 'c9b795', 'e2dccb')[k % 3], a=7 * k) for k in range(5)]; heap(b, (.01, .05, .455), .54, .40, .25, '8c1529', seed=21); heap(b, (.17, -.05, .44), .22, .22, .12, '86142a', seed=22)
        with b.at((2.90, 7.32, zf)): b.lathe([(.17, 0), (.155, .014), (0, .018)], 'cement', 'b3b1a6', seg=14)
        # back wall: a strip of white cloth on its nail
        with b.at((2.28, 8.635, 0)):
            s_ = np.linspace(-.5, .5, 7); t_ = np.linspace(0, 1, 7)[:, None]; w_ = .045 + .055 * (1 - t_); b.patch(np.stack(np.broadcast_arrays(s_ * w_ + .012 * np.sin(t_ * 4), -.030 - .012 * np.sin(s_ * 15 + 2 * t_) * (1.2 - t_), 2.10 - .40 * (1 - t_) + .015 * s_), -1), 'cloth', 'e9ebe8', grp='ds'); b.rod((0, 0, 2.105), (0, -.045, 2.115), .003, 'steel', '4a453d', seg=5)
        # nylon line along the store wall: towel and a black cloth
        wire(b, (2.74, 7.93, 2.27), (2.70, 4.02, 2.285), .035, .0032, 'a9b23c', n=13); wire(b, (2.74, 7.93, 2.27), (2.745, 7.90, 2.05), 0, .0028, 'a9b23c', n=4)
        soft(b, 'drape0', (2.715, 4.60, 2.262), (.46, .16, .80), 90, 'cloth', 'towel', lv=0, sh=(.62, .42)); soft(b, 'drape1', (2.71, 4.20, 2.268), (.30, .15, .58), 90, 'cloth', '1b1c22', lv=1)
        # bed at the store wall: maroon cloth, over it the printed one with gourds; tray, plate and folded cloths at the far end
        with b.at((2.36, 4.94, zf)):
            cot(b, (0, 0, 0), 1.20, 1.72, .47, sheet=False, iron='7fb3c6')
            t_ = np.linspace(-.80, .42, 15); b.patch(np.stack([np.stack([-.582 - .012 * v + .012 * np.sin(t_ * 17 + 3 * v), t_, .462 - .30 * v * (1 - .55 * np.clip((t_ - .05) / .37, 0, 1)) + .012 * np.sin(t_ * 9)], 1) for v in (1, .66, .33, 0)]), 'cloth', '4a1522', grp='ds', flip=True)
            b.patch(np.stack([np.stack([.50 + .11 * v + 0 * t_, np.linspace(-.84, .84, 15), .476 + .035 * v ** 2 + .010 * np.sin(t_ * 14)], 1) for v in (0, .5, 1)]), 'cloth', '3f1420', grp='ds')
            with b.at((-.04, .0, 0)): spread(b, 1.12, 1.70, .474, 'fruit', drop=.16, seed=4, mt=.03, sides=(1, .0, .4, .35))
            gourd(b, (.34, .52, .490), .112, .23, 1, a=100, dark=.62); gourd(b, (.10, .36, .490), .128, .35, 2, a=-72, neck=.50, dark=.66); gourd(b, (-.17, .50, .490), .114, .22, 3, a=20, dark=.70); gourd(b, (.33, .10, .490), .178, .235, 5, a=0, lean=16, ribs=.16, neck=.0, dark=.62); b.ball((.19, .16, .675), .040, 'plastic', 'e9e6da', seg=11, rows=8, sq=(1, .9, 1.25)); b.tube([(.195, .16, .715), (.202, .162, .748)], [.010, .004], 'plastic', 'd9cfa8', seg=6)
            tub(b, (.16, -.62, .488), .20, .075, '6f9450'); plate(b, (.16, -.62, .546), .185, seg=24, c='a9aaa4'); heap(b, (.38, -.44, .488), .30, .26, .11, '8a1a3c', seed=5, n=13); heap(b, (-.03, -.52, .488), .16, .18, .06, 'b9bcd0', seed=13)
            soft(b, 'pile1', (.44, -.66, .485), (.24, .22, .10), 20, 'cloth', None, lv=1, cs=['7c1734', '8a1a3c', '701530'])
            q = lambda U, V: np.stack([-.66 + .60 * U + .05 * np.sin(V * 5), -.44 + .34 * V + .10 * (U - .5) + .03 * np.sin(U * 9), .497 + .012 * np.abs(np.sin(U * 11 + V * 7)) + .008 * np.sin(V * 13) - np.clip(-.595 - (-.62 + .56 * U), 0, 1) * 1.2], -1); m, uv = hero('lace'); U, V = np.meshgrid(np.linspace(0, 1, 10), np.linspace(0, 1, 7)); b.patch(q(U, V), m, None, uv=uv, grp='ds')
            q = lambda U, V: np.stack([-.71 + .92 * U + .05 * np.sin(V * 4) * (U < .3), -.99 + .92 * V + .06 * U, .494 + .004 * np.sin(V * 60) + .008 * np.sin(V * 9 + U * 5) - .95 * np.clip(.20 - U, 0, 1) ** .9 * (1 + .12 * np.sin(V * 13)) - .9 * np.clip(.16 - V, 0, 1)], -1); U, V = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 41)); b.patch(q(U, V), 'cloth', 'd6dacf', grp='ds', us=.8, mul=np.repeat((.90 + .12 * np.sin(V * 60 + .8))[..., None], 3, -1))
        # chair, two dark sticks, gunny bag and grass broom beside the bed; crumpled white bag at the store door
        chair(b, (.70, 6.68, zf), a=86, c='171b1c', dirt=.2, dust=.8)
        b.tube([(2.72, 6.08, zf), (2.84, 5.93, 1.00), (2.96, 5.76, 1.60), (3.02, 5.66, 2.03)], [.012, .013, .012, .008], 'oldwood', '6a5138', seg=7); b.tube([(2.62, 5.90, zf), (2.80, 5.83, 1.10), (2.95, 5.75, 1.72), (3.025, 5.70, 2.00)], [.011, .012, .011, .008], 'oldwood', '5a4632', seg=7)
        sack(b, (2.84, 6.02, zf), .32, .25, .36, '9a8262', 1, a=30, mat='hessian', tie=False); broom(b, (2.60, 5.96, zf), a=-70, L=.72, lean=9, c='a08a58', soft=False, seed=8, n=34); standbag(b, (2.90, 6.33, zf + .05), .24, .17, .34, 'dfe1dc', 1, 70, lv=1); heap(b, (2.62, 6.16, zf), .20, .16, .07, '463a30', seed=3)
        broom(b, (2.10, 3.66, .50), a=150, L=.62, lean=20, c='b09a68', seed=5, soft=False, n=34); broom(b, (.015, 4.46, .462), a=176, L=.86, lean=9, c='a8945f', seed=15, soft=False, n=34); slippers(b, (.35, 3.95, .455), a=20, c='1c1b1b')
        with b.ctx(dens=30): b.box((1.525, 3.395, .50), (2.30, 3.455, .585), 'mud', 'c3cbc8', r=.010, skip='yz'); b.box((.42, 3.395, .50), (.715, 3.455, .58), 'mud', 'c3cbc8', r=.010, skip='yz')
        # poles over the sheet-iron corner
        for k, (p, q, r) in enumerate((((2.36, 3.95, 2.32), (2.98, 4.02, 3.02), .020), ((2.40, 3.6, 2.30), (2.46, 3.5, 3.35), .024), ((2.85, 3.5, 2.30), (2.80, 3.5, 3.4), .022), ((2.32, 3.55, 2.62), (3.02, 3.75, 2.70), .018), ((2.35, 3.60, 2.85), (3.0, 3.52, 2.98), .014))): log_(b, p, q, r, '4d3e31', k + 20)
        loft(b)


def loft(b):
    """what has been put away on the poles over the hall: seen past the edge of the deck and from the raised view"""
    z = 2.392; W = lambda *q: np.array(q, float)
    # cane mats, dirt and dead leaves
    for k, (x, y, w, d, a, c) in enumerate(((.95, 4.52, 1.5, .85, 6, '8c8160'), (2.3, 4.55, 1.2, .8, -9, '7a7055'), (.75, 5.55, 1.1, 1.0, 14, '8a8068'), (.80, 6.75, 1.2, 1.1, -5, '7f7866'), (1.9, 7.9, 1.6, .9, 4, '6f6650'))): flatq(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + .003 * k, mat='woven', c=c, a=a, n=9, bump=.025, seed=k, us=.30)
    for k, (x, y, w, d, h) in enumerate(((.45, 5.0, .8, .7, .05), (.50, 6.1, .85, .9, .06), (.42, 7.05, .75, .8, .06), (1.6, 4.35, 1.3, .45, .03), (.5, 7.95, .8, .8, .05))): mound(b, (x, y, z + .004), w, d, h, (.95, .90, .82) if k != 3 else (1.05, 1.0, .9), k + 3, 0, 'litter', n=11, us=1.7)
    twigs(b, 34, (.12, 1.5, 4.2, 8.3), (.12, .55), z + .02, 5, '7a6750', .005, up=.05); papers(b, (.45, 1.4, 5.2, 8.2), z + .045, 12, 4, news=.35, size=(.10, .19), dz=.002, cols=('b8ac90', '9c8260', 'a9976f', 'c6bfa9'), bump=.045); r = np.random.default_rng(12)
    for i in range(26): x, y = r.uniform(.15, 1.4), r.uniform(4.9, 8.2); sheetp(b, (x, y, z + .03 + .02 * r.random()), r.uniform(.05, .13), r.uniform(.10, .22), r.uniform(0, 360), ('9a7f5a', '7d6a4e', 'a48a62', '6a5a44')[i % 4], bump=.05, seed=i + 60, n=4, two=True)
    # front row, seen from the kitchen side
    carton(b, (.98, 4.50, z), .43, .22, .165, a=-7, name='zebra2'); carton(b, (.70, 4.98, z), .27, .32, .23, a=-12, c='7d6a56', flaps=True, inner='2a231d'); broom(b, (1.52, 4.42, z + .035), a=58, L=.80, R=rx(math.radians(-86)), c='8a7648', seed=12, soft=True, n=40)
    racket(b, (1.86, 4.62, z + .02), a=14, c='a02c34'); racket(b, (2.06, 4.52, z + .035), a=-10, c='a89a4a', g='c9c6ae'); heap(b, (1.62, 4.92, z), .26, .18, .15, '14643c', seed=34, mat='poly'); heap(b, (1.70, 4.80, z), .18, .12, .06, 'c5cfe2', seed=35, mat='poly'); b.tube([(1.58, 5.02, z + .17), (1.98, 4.62, z + .10), (2.62, 4.02, z + .03)], .0135, 'plastic', 'c8bb52', seg=8); b.rod((1.55, 5.05, z + .172), (1.72, 4.88, z + .148), .017, 'plastic', '1f8a52', seg=8)
    soft(b, 'bagK3', (2.55, 4.62, z), (.36, .31, .25), 40, 'poly', 'c9c24e', lv=0, sh=(.55, .55)); b.box((2.22, 4.86, z), (2.46, 4.92, z + .05), 'oldwood', 'a08a68', r=.003); b.rod((2.1, 4.95, z + .03), (2.95, 4.80, z + .05), .016, 'oldwood', '9a7a52', seg=7); b.rod((2.3, 4.14, z + .02), (3.0, 4.36, z + .03), .020, 'oldwood', '8a7250', seg=7)
    with b.at((2.28, 5.34, z), a=-7): b.box((-.50, -.11, 0), (.50, .11, .20), 'plastic', '20282a', r=.006); b.box((-.505, -.115, .09), (.505, .115, .10), 'plastic', '12181a', r=0); [b.box((x - .03, -.118, .08), (x + .03, -.11, .12), 'steel', '8d8a80', r=.002) for x in (-.3, .3)]
    for k, (x, y, L, rr, a, c) in enumerate(((1.62, 5.62, .86, .105, 8, '8f7c64'), (1.74, 5.86, .80, .095, 15, '7a6a58'), (1.55, 5.78, .74, .08, 2, 'a08c70'))):
        with b.at((x, y, z + rr * .9 + (.15 if k == 2 else 0)), a=a):
            th = np.linspace(0, 2 * np.pi, 19); t = np.linspace(-.5, .5, 11)[:, None]; R_ = rr * (1 + .10 * wob(np.stack(np.broadcast_arrays(t * 6, np.cos(th), np.sin(th)), -1), .7, k) + .04 * np.sin(th * 3 + t * 9)) * (1 - .18 * np.exp(-((np.abs(t) - .32) / .03) ** 2)); b.patch(np.stack(np.broadcast_arrays(t * L, R_ * np.cos(th), .82 * R_ * np.sin(th)), -1), 'hessian', c, wrapu=True, grp='ds', us=1.2)
            for sx in (-1, 1): b.tube([(sx * L * .32, rr * .88 * math.cos(q), .72 * rr * math.sin(q)) for q in np.linspace(0, 6.2832, 13)], .005, 'cloth', '5c4f3c', seg=4, closed=True)
    # timber, frames, trunks and cartons heaped up towards the store wall
    r = np.random.default_rng(31); up = lambda x, y: z + 1.02 * np.clip((x - .9) / 2.0, 0, 1) ** 1.1 * np.clip((y - 5.6) / 1.4, 0, 1)
    for k, (x, y, w, d, h, a, R, c, m) in enumerate(((2.55, 6.25, .80, .48, .38, 8, None, '53514a', 'metalpaint'), (1.75, 6.92, .62, .38, .30, -4, None, '5b4436', 'plain'), (2.45, 7.15, .70, .46, .34, 22, ry(.16), '6a5442', 'plain'), (2.62, 8.05, .72, .50, .46, 4, None, '4b4a46', 'metalpaint'), (1.72, 8.10, .56, .42, .34, -14, None, '7a5f46', 'plain'), (2.62, 6.95, .52, .40, .30, 34, rx(.22), '6f5946', 'plain'), (1.15, 8.22, .50, .36, .26, 10, None, '6b5340', 'plain'), (2.55, 7.72, .54, .34, .24, -30, ry(-.3), '8b7560', 'plain'))):
        zz = z + (0 if k in (0, 1, 3, 4, 6) else (.34, .30, .42)[(2, 5, 7).index(k)])
        with b.at((x, y, zz), a=a, R=R):
            if m == 'metalpaint':
                b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), m, c, r=.008); b.box((-w / 2 - .006, -d / 2 - .006, h * .74), (w / 2 + .006, d / 2 + .006, h * .78), m, '3a3833', r=.002); b.box((-.03, -d / 2 - .012, h * .68), (.03, -d / 2, h * .82), 'steel', '7d7a70', r=.002)
                for sx in (-1, 1): b.box((sx * w * .36 - .012, -d / 2 - .003, 0), (sx * w * .36 + .012, -d / 2, h), 'rust', .6, r=0)
            else: carton(b, (0, 0, 0), w, d, h, 0, c=c, flaps=k in (1, 5), inner='1d1813' if k in (1, 5) else None)
    for i in range(46):                                                              # planks, battens, chair legs
        t = r.random(); x, y = 1.15 + 1.75 * t ** .8, r.uniform(5.75, 8.45); L = r.uniform(.5, 1.7); q = r.normal(-22 if i % 3 else 60, 24) * math.pi / 180; zz = up(x, y) * r.uniform(.96, 1.02) + r.uniform(.02, .14); e = W(math.cos(q), math.sin(q), r.normal(.06, .22)); p0, p1 = W(x, y, zz) - e * L / 2, W(x, y, zz) + e * L / 2; lo, hi = W(.75, 5.45, z + .015), W(3.0, 8.6, 3.55); p0, p1 = np.clip(p0, lo, hi), np.clip(p1, lo, hi); top = 3.47 + .116 * (np.array([p0[0], p1[0]]) + .34) - .10; p0[2], p1[2] = min(p0[2], top[0]), min(p1[2], top[1]); c = np.array(hexc(('6f5a44', '8a7258', '54473a', '9a8068', '5f5348', '7d6350', 'a58f76')[i % 7])) * r.uniform(.8, 1.15)
        if i % 4: b.bar(p0, p1, r.uniform(.03, .13), r.uniform(.014, .03), 'oldwood', c, r=.002)
        else: b.tube([p0, (p0 + p1) / 2 + W(0, 0, .01), p1], r.uniform(.012, .022), 'oldwood', c, seg=6)
    for k, (x, y, w, h, a, R) in enumerate(((2.35, 6.55, .56, .72, 30, rx(-.55)), (2.75, 7.45, .50, .66, -40, rx(.45)), (1.95, 7.35, .46, .80, 80, rx(-.95)))):          # window frame, chair backs
        with b.at((x, y, z + .42), a=a, R=R):
            c = ('9c958a', 'c9c8c2', '6a5444')[k]
            for q in (((-w / 2, -.018, 0), (-w / 2 + .04, .018, h)), ((w / 2 - .04, -.018, 0), (w / 2, .018, h)), ((-w / 2, -.018, 0), (w / 2, .018, .04)), ((-w / 2, -.018, h - .04), (w / 2, .018, h)), ((-w / 2, -.012, h * .48), (w / 2, .012, h * .48 + .03))): b.box(*q, 'oldwood', c, r=.003)
    for k, (x, y, w, d, h, c, m) in enumerate(((2.75, 5.75, .55, .5, .22, '3b3530', 'cloth'), (2.2, 6.72, .7, .5, .26, '332d2b', 'cloth'), (2.0, 7.62, .6, .55, .30, '4a4038', 'cloth'), (2.85, 6.6, .4, .5, .3, '57493f', 'hessian'), (1.45, 7.5, .55, .5, .20, '6a5a4a', 'hessian'), (1.35, 5.35, .42, .30, .12, '5d5044', 'hessian'), (2.75, 8.35, .5, .4, .30, '3a3633', 'cloth'))): heap(b, (x, y, up(x, y) - .03 if k else z), w, d, h, c, seed=k + 30, mat=m)
    for k, p in enumerate((((2.2, 6.0, 2.62), (2.95, 7.5, 3.20)), ((2.45, 6.3, 2.85), (2.95, 6.9, 3.42)))): b.tube([p[0], p[1]], .011, 'steel', 'a7a8a6', seg=7)
    # west side: long board, two laminated ones with a white edge, open case, pink sheet, papers, slanting planks
    b.bar((.94, 5.35, z + .10), (.88, 7.55, z + .105), .11, .05, 'oldwood', '857c6e', r=.004); b.bar((1.2, 5.6, z + .055), (1.24, 7.4, z + .06), .16, .03, 'oldwood', '6e6254', r=.004)
    with b.at((1.02, 6.28, z + .135), a=4): b.box((-.17, -.42, 0), (.19, .42, .040), 'plain', '9c938a', r=.002); [b.box((-.172, -.422, .004 + .009 * k), (.192, .422, .0085 + .009 * k), 'tabwood', ('c08a58', 'e0b483')[k % 2], r=0, skip='zZ') for k in range(4)]; b.box((.10, -.42, .040), (.135, .42, .052), 'plastic', 'dfe3e2', r=.003); b.box((-.15, -.36, .040), (.09, .40, .070), 'plain', '8a8178', r=.002)
    for k, (p, q, w, c) in enumerate((((1.05, 7.35, z + .08), (2.35, 8.25, z + .78), .17, 'b08a7c'), ((.95, 7.72, z + .06), (2.15, 8.42, z + .55), .14, '9c7a6c'), ((.75, 8.05, z + .10), (2.0, 7.35, z + .46), .12, '8d7466'))): b.bar(p, q, w, .022, 'oldwood', c, r=.003)
    heap(b, (.40, 7.22, z + .02), .52, .34, .09, 'd23f86', seed=71, mat='poly'); heap(b, (.72, 7.42, z + .02), .40, .30, .12, 'cfa98e', seed=72, mat='poly'); heap(b, (.34, 7.62, z + .02), .32, .26, .10, 'e2dfd2', seed=73, mat='plain'); heap(b, (.62, 6.95, z + .03), .30, .26, .08, 'b4936a', seed=74, mat='plain'); heap(b, (.30, 6.72, z + .03), .24, .2, .06, 'd8d3c4', seed=75, mat='plain')
    straws(b, (.06, 7.72, z), 90, .26, .22, c='9c8a62', seed=3, a=-90); straws(b, (.05, 5.25, z), 34, .16, .14, c='8a7a58', seed=4, a=-90); straws(b, (.05, 6.55, z), 26, .13, .20, c='7d6e50', seed=5, a=-90)
    # poles leaning on the store wall
    b.tube([(2.86, 5.42, z), (2.95, 5.16, 2.95), (3.0, 4.84, 3.66)], [.034, .030, .026], 'oldwood', '352c26', seg=8); b.tube([(2.93, 4.62, z), (2.97, 4.20, 2.95), (3.0, 3.82, 3.45)], [.016, .015, .013], 'oldwood', '80694b', seg=7); b.box((2.98, 4.40, z), (3.045, 4.50, 3.74), 'oldwood', '4f3c2c', r=.006, rot=1)
    b.cbox((.9, 5.55, z), (3.05, 8.65, 3.2))


def log_(b, a, e, r, c, seed=0):
    from back import log
    log(b, a, e, r, c, seed, seg=7)


# ------------------------------------------------------------------ cream room
def cream(b):
    zf = .43
    with b.ctx(room='cream', grp='vl'):
        almirah(b, (-2.50, 4.395, zf), a=180, c='5a5038', mat='paint', rough=.55); b.rod((-2.30, 4.16, 2.56), (-1.86, 4.74, 2.35), .010, 'bark2', '4a3a30', seg=6); b.rod((-2.34, 4.14, 2.44), (-1.92, 4.62, 2.33), .010, 'bark2', '54443a', seg=6)
        with b.at((-3.64, 4.105, 1.93), a=180):
            cabinet(b, .56, .25, .50, div=.36); [book(b, (.10 + .012 * k, -.13, .03 + .022 * k), .13, .19, .02, 90 + 4 * k, c) for k, c in enumerate(('c9b23a', 'b99a4a', '8a7a3a', 'd3c27a'))]; jar(b, (.27, -.10, .03), .034, .10, 'b9a23a', '5a4a22'); b.box((.03, -.12, .27), (.07, -.03, .42), 'plain', '3f74b8', r=.002); b.box((.08, -.13, .27), (.13, -.04, .38), 'plain', 'dcd8cc', r=.002); b.box((.40, -.14, .03), (.52, -.03, .10), 'plain', '6b5a3a', r=.002)
        with b.at((-4.42, 4.60, 2.565), a=90): curtain(b, .935, 1.03, 'waves', folds=8, amp=.022, seed=3, rod='8a5a3a', zoom=1.6)
        with b.at((-4.42, 4.60, 1.60), a=90): curtain(b, .945, .42, 'waves', folds=7, amp=.024, seed=9, rod=None, rings=False, y=-.066, top=.0, zoom=(1.6, 3.2))          # the lower third is doubled up over a string
        for z_, r_ in ((1.06, .075), (1.12, .088), (1.18, .098)): b.tube([(-4.31 + r_ * math.cos(t), 4.79 + r_ * 1.15 * math.sin(t), z_) for t in np.linspace(0, 2 * np.pi, 19)], .0028, 'metalpaint', '3a3632', seg=5, closed=True)          # wire basket on a nail beside the window
        for t in np.linspace(0, 2 * np.pi, 11)[:-1]: b.rod((-4.31 + .072 * math.cos(t), 4.79 + .083 * math.sin(t), 1.055), (-4.31 + .098 * math.cos(t), 4.79 + .113 * math.sin(t), 1.18), .0018, 'metalpaint', '3a3632', seg=4)
        b.tube([(-4.40, 4.72, 1.18), (-4.415, 4.79, 1.33), (-4.40, 4.86, 1.18)], .0022, 'metalpaint', '3a3632', seg=4); [crumple(b, (-4.31 + dx, 4.79 + dy, 1.07 + dz), .09, .08, .07, c, 'cloth', a=40 * k, seed=k, seg=12, rows=7) for k, (dx, dy, dz, c) in enumerate(((-.02, -.03, 0, 'c98f1e'), (.02, .04, .01, 'd9a52a'), (0, .0, .06, 'b9781c')))]
        # desk
        with b.at((-2.57, 5.99, zf)):
            table(b, (0, 0, 0), .94, .55, .75, top='tabwood', tc='a98a70', leg='metalpaint', lc='232120', t=.026, lt=.028, apron=.035, edge='6b4a3a'); b.box((.08, -.235, .06), (.43, .22, .70), 'metalpaint', '2d2a28', r=.006); b.box((.10, -.243, .09), (.41, -.235, .46), 'metalpaint', '35312e', r=.003); b.box((.10, -.243, .48), (.41, -.235, .68), 'metalpaint', '35312e', r=.003); b.rod((-.44, -.25, .16), (.10, -.25, .16), .010, 'metalpaint', '232120'); b.tube([(.16, -.245, .58), (.16, -.268, .58)], .016, 'plastic', '6a7a4a', seg=8); z = .752
            papers(b, (-.10, .22, .08, .24), z, 8, 3, news=.1, size=(.20, .30), dz=.0025, bump=.012); papers(b, (-.38, .10, -.16, .14), z, 9, 8, news=.1, size=(.07, .14), dz=.002, bump=.008)
            with b.at((-.36, .16, z + .012), a=24, R=rx(math.radians(5))): b.box((-.14, -.10, 0), (.14, .10, .006), 'plain', 'cdb291', r=.001); b.box((-.12, -.13, -.012), (.17, .06, -.002), 'plain', 'dfe0de', r=.001)
            with b.at((-.20, .12, z + .05), a=-12, R=rx(math.radians(12))): [b.box((-.13, -.045 + .03 * k, 0), (.10, -.015 + .03 * k, .003), 'plain', c, r=0) for k, c in enumerate(('2f7a4c', 'eceae2', 'c96a3c'))]
            wad(b, (-.04, .10, z), .36, .19, .115, '1b2130', 1, 10); [b.tube(q_, .0055, 'cloth', '10131b', seg=6) for q_ in ([(-.18, .06, z + .05), (-.08, .0, z + .115), (.03, .01, z + .125), (.12, .09, z + .08)], [(-.16, .16, z + .05), (-.05, .06, z + .13), (.06, .03, z + .12), (.15, .06, z + .05), (.19, .02, z + .008)])]
            wad(b, (-.17, -.04, z), .19, .13, .07, 'cfd2d8', 4, 20, 'poly', lv=1, sh=(.46, .72)); wad(b, (-.03, -.07, z), .15, .11, .055, 'dadbdd', 2, 70, 'poly', lv=1, sh=(.46, .72)); wad(b, (-.25, .06, z), .15, .12, .06, '9a4238', 0, 30, lv=1); wad(b, (-.31, .00, z), .12, .10, .055, 'cfd6cd', 5, -30, 'poly', lv=1, sh=(.46, .72)); b.tube([(-.06, -.09, z + .02), (.02, -.12, z + .006), (.09, -.07, z + .005), (.20, -.10, z + .005), (.26, -.05, z + .006)], .0022, 'plastic', '17181b', seg=5)
            with b.at((-.08, -.17, z), a=-14): b.box((-.055, -.05, 0), (.055, .05, .075), 'plain', 'cfae8d', r=.004); b.box((-.056, -.052, 0), (.056, .051, .026), 'plain', 'b2383a', r=.003)
            with b.at((.12, -.10, z), a=8): b.box((-.028, -.02, 0), (.028, .02, .15), 'plain', 'c79a84', r=.002); b.box((-.029, -.021, .05), (.029, .021, .10), 'plain', '8a4a40', r=.001)
            spin(b, (.17, -.15, z), [(0, 0), (.022, 0), (.024, .11), (.022, .112), (0, .112)], 'plain', '1b1c1e', seg=12); spin(b, (.17, -.15, z + .035), [(.0245, 0), (.0248, .04)], 'plain', 'e9e7df', seg=12); glass(b, (.11, -.175, z), .024, .10)
            b.ball((.30, -.04, z + .016), .036, 'plastic', '2f3338', seg=12, rows=7, sq=(1.4, .8, .45)); b.box((.24, .12, z), (.34, .16, z + .02), 'plastic', 'c9c9c4', r=.006); flop(b, (.17, .07, z), .13, .07, .022, 'a82c3a', 'cloth', a=20, seed=21, crease=.9, s=.05); [b.box((x_ - .02, y_ - .012, z), (x_ + .02, y_ + .012, z + .012), 'plastic', '3f93c4', r=.003) for x_, y_ in ((.02, -.12), (.05, -.10), (.03, -.075), (.06, -.13))]
            bottle(b, (-.20, -.20, z + .018), .018, .10, 'e6ead6', 'f0efe6', .7, .75, R=ry(math.pi / 2)); bottle(b, (-.24, -.06, z + .02), .020, .12, 'cfe0a8', '9fc46a', .7, .75, R=ry(math.pi / 2)); b.box((-.40, -.17, z), (-.27, -.09, z + .03), 'plain', 'e6e4de', r=.006); b.box((-.38, -.08, z), (-.30, -.05, z + .025), 'plain', '9fc48a', r=.004)
        # clothes on the pegs
        with b.at((0, 6.28, 0)):
            b.bar((-2.24, -.012, 2.40), (-1.14, -.012, 2.40), .055, .018, 'oldwood', '6b5038', up=(0, 1, 0))
            for k, (x, y, c, kd, L, w) in enumerate(((-1.56, 0, '2b303b', 'trousers', 1.10, .27), (-2.12, -.01, '5a6a80', 'trousers', 1.08, .34), (-1.82, -.02, 'c2b0ae', 'shirt', .80, .30), (-1.52, -.045, '9aa6b0', 'shirt', .78, .32), (-1.31, -.02, 'c9ccca', 'shirt', .72, .27))): garment(b, x, 2.39, c, kd, y=y, seed=k + 2, L=L, w=w)
        # cupboard in the corner; dark pleated curtain pushed to the hinge side of the door
        with b.at((-.335, 4.475, 2.37), a=-90): drape(b, 0, .185, -1.86, 0, 'cloth', '40302f', folds=6, amp=.030, y=-.03, seed=4, nz=10, flare=1.1); drape(b, -.004, .189, -.40, .004, 'cloth', '9a7d5e', folds=6, amp=.030, y=-.034, seed=4, nz=4, flare=1.02); b.rod((-.42, -.03, 0), (.21, -.03, 0), .008, 'metalpaint', '4a3a34', seg=6)
        # the open cupboard: quilt and prints, cosmetics between plastic and washing, a shelf of clothes, dark things at the bottom
        S = -90; q = 1.722; wad(b, (-.79, 5.81, q), .38, .36, .25, 'quilt', 3, S + 8); wad(b, (-.80, 6.05, q), .34, .32, .15, 'quilt', 5, S - 20); wad(b, (-.88, 6.17, q), .20, .20, .075, 'quilt', 1, S + 30, lv=1); wad(b, (-.94, 5.99, q), .13, .14, .085, '7f97b8', 4, S + 60, lv=1); wad(b, (-.76, 5.56, q), .24, .30, .185, 'a9bcae', 0, S); wad(b, (-.90, 5.50, q), .15, .17, .15, '8b8a88', 2, S + 40); flop(b, (-.93, 5.70, q), .20, .12, .02, 'd6d8d8', 'cloth', a=S, seed=3, crease=.7, s=.08)
        for y_, z_, c_ in ((5.60, .12, 'cdbd8a'), (5.52, .16, '7fa39a'), (5.57, .165, 'cdbd8a'), (5.52, .10, 'c58aa0'), (5.48, .13, 'c58aa0')): b.ball((-.905 + .06 * (y_ > 5.55), y_, q + z_), .014, 'cloth', c_, seg=6, rows=4, sq=(.5, 1, 1))
        cloth(b, lambda U, V: np.stack([-1.035 + .30 * V - .004 * np.sin(U * 40), 5.44 + .80 * U, 1.7238 - .030 * np.clip(.12 - V, 0, 1) / .12 * (.7 + .5 * np.sin(U * 23) + .4 * np.sin(U * 51)) + .001 * np.sin(U * 31 + V * 9)], -1), 34, 7, 'newsprint', (.78, .66, .56))
        q = 1.342; wad(b, (-.70, 6.10, q), .30, .28, .21, '858c90', 2, S + 15, 'poly', sh=(.42, .80)); wad(b, (-.66, 5.92, q), .22, .22, .16, '6f777a', 0, S + 70, 'poly', sh=(.42, .80)); wad(b, (-.84, 6.03, q), .24, .22, .165, 'c9ccd0', 1, S - 25, 'poly', sh=(.46, .72)); wad(b, (-.92, 6.18, q), .17, .17, .075, 'cfd1d4', 4, S + 10, lv=1); wad(b, (-.92, 5.99, q), .22, .18, .105, 'd9dadb', 5, S - 40); wad(b, (-.95, 5.875, q), .165, .16, .10, '8f2f74', 0, S + 20); wad(b, (-.74, 5.80, q), .20, .20, .13, '2f7a6b', 4, S + 5); wad(b, (-.80, 5.90, q), .16, .16, .07, '1d1c22', 1, S + 80, lv=1)
        cloth(b, lambda U, V: np.stack([-1.028 + .24 * V, 5.46 + .78 * U, 1.3435 + .001 * np.sin(U * 31 + V * 9)], -1), 12, 3, 'newsprint', (.74, .64, .54)); b.ball((-.945, 5.785, q + .046), .016, 'plastic', 'a8232c', seg=9, rows=6)
        bottle(b, (-.84, 5.80, 1.341), .024, .195, '1c2a66', '202c5c', .85, .80); b.box((-.8655, 5.788, 1.375), (-.8640, 5.812, 1.42), 'plain', 'c9d0dc', r=0); tin(b, (-.74, 5.77, 1.341), .022, .075, 'c9a428', lid='8a3a2a'); bottle(b, (-.70, 5.69, 1.341), .021, .115, '5a3318', 'd8d4c6', .5, .72); jar(b, (-.66, 5.58, 1.341), .031, .125, '7f8a80', '2f4f42', neck=.80); jar(b, (-.68, 5.50, 1.341), .029, .10, '9aa39a', 'b9b3a4', neck=.82); bottle(b, (-.78, 5.63, 1.341), .019, .10, '7a4a20', 'e0dccc', .5, .72); bottle(b, (-.92, 5.53, 1.341), .021, .125, '2f66b0', '2a55a0', .62, .74); b.box((-.9418, 5.523, 1.36), (-.9405, 5.537, 1.40), 'plain', 'c7d3e2', r=0)
        with b.at((-.91, 5.68, 1.341), a=-68): b.box((-.065, -.024, 0), (.065, .024, .095), 'plain', 'cfb793', r=.002); b.box((-.050, -.0252, .02), (.005, -.0238, .07), 'plain', 'c2602c', r=0); b.box((.015, -.0252, .055), (.055, -.0238, .08), 'plain', '3f6a48', r=0)
        for z_, r_, c_ in ((1.343, .036, 'b8a02c'), (1.356, .032, '3f7a3c'), (1.369, .026, 'b8a02c')): spin(b, (-.95, 5.80, z_), [(r_, 0), (r_, .012), (r_ * .5, .013)], 'plastic', c_, seg=14)
        q = .922; wad(b, (-.72, 6.10, q), .34, .36, .30, '1d1a22', 5, S + 10); wad(b, (-.74, 5.70, q), .44, .38, .17, '3a1f22', 3, S); wad(b, (-.91, 6.16, q), .25, .24, .135, '7d1428', 1, S - 15); wad(b, (-.90, 5.92, q + .02), .27, .24, .18, 'c06a9c', 0, S + 25); wad(b, (-.88, 5.99, q), .20, .22, .15, 'a98a5a', 4, S + 60, lv=1); wad(b, (-.94, 5.90, q), .22, .15, .065, 'c4434a', 4, S - 5, lv=1); wad(b, (-.74, 5.88, q + .15), .21, .22, .15, 'a6904a', 2, S + 45, 'poly', sh=(.40, .85)); wad(b, (-.68, 5.99, q + .16), .16, .20, .12, '8d9296', 1, S)
        wad(b, (-.80, 5.655, q + .10), .20, .28, .20, 'c5622c', 1, S + 62); wad(b, (-.86, 5.75, q + .03), .17, .20, .15, '8a2430', 4, S + 30); wad(b, (-.84, 5.57, q + .06), .16, .20, .13, '15141a', 0, S); wad(b, (-.80, 5.475, q), .13, .30, .23, '8fa3a0', 2, S + 12); wad(b, (-.93, 5.60, q), .20, .20, .13, '2f9079', 5, S + 48); wad(b, (-.95, 5.74, q), .20, .16, .095, 'cfd4de', 1, S - 10); wad(b, (-.93, 5.80, q), .14, .14, .10, 'a8442f', 4, S + 75, lv=1)
        for y_, w_, l_, c_, a_ in ((5.715, .17, .135, 'ccd1dc', 6), (5.555, .13, .165, '2f9079', -10), (5.885, .15, .055, 'c4434a', 4)): soft(b, 'drape2', (-1.022, y_, q + .035), (w_, .05, l_ + .03), S + a_, 'cloth', c_, lv=1, sh=(.40, .74))
        cloth(b, lambda U, V: np.stack([-1.034 + .20 * V, 5.46 + .80 * U, .9238 - .020 * np.clip(.15 - V, 0, 1) / .15 * (.7 + .5 * np.sin(U * 19 + 1) + .4 * np.sin(U * 44))], -1), 30, 6, 'newsprint', (.74, .62, .54))
        q = .532; wad(b, (-.74, 6.12, q + .06), .28, .30, .22, '9a8d80', 1, S); wad(b, (-.86, 6.10, q), .30, .30, .20, '16151b', 5, S - 12); wad(b, (-.76, 5.74, q + .03), .46, .40, .27, '5a1026', 3, S + 6); wad(b, (-.86, 5.56, q + .02), .24, .30, .22, '6b1a34', 0, S - 30); wad(b, (-.90, 5.86, q), .28, .24, .15, '4b0f20', 2, S + 40); wad(b, (-.95, 5.63, q), .22, .15, .085, 'aeb7c6', 4, S + 10); wad(b, (-.97, 5.78, q), .28, .15, .085, '14131a', 1, S - 5); wad(b, (-.95, 5.51, q), .14, .16, .09, '9fa9b3', 5, S + 70, lv=1)
        b.box((-1.015, 5.98, .5325), (-.80, 6.22, .536), 'plain', 'a08a6c', r=.001); [b.tube([(-.95, y_, .585), (-1.022, y_ - .012, .575), (-1.045, y_ - .02, .525), (-1.048, y_ - .03, .485)], [.030, .028, .024, .016], 'cloth', '17161d', seg=8) for y_ in (5.80, 5.72)]
        with b.at((-.94, 5.93, 2.655), a=-90): framed(b, .17, .165, 'deity', fr='c9762a', t=.012, lean=10)
        with b.at((-1.035, 6.275, 2.555), a=-90): curtain(b, .165, 2.07, 'purgold', folds=4, amp=.028, seed=5, rod=None, rings=False, y=-.028)
        b.tube([(-1.02, 5.36, 2.50), (-1.055, 5.36, 2.505), (-1.07, 5.36, 2.53), (-1.055, 5.36, 2.555)], .007, 'metalpaint', '6a655c', seg=7)
        nR, nT = 10, 41; rr, tt = np.meshgrid(np.linspace(.001, .275, nR), np.linspace(0, 2 * np.pi, nT), indexing='ij'); Q = np.stack([-1.885 + rr * np.cos(tt), 5.045 + rr * np.sin(tt)], -1)                                    # braided mat with two sides folded under
        for a_, e_ in (((-1.74, 4.79), (-2.13, 5.01)), ((-1.90, 5.31), (-1.64, 4.99))): a_, e_ = np.array(a_), np.array(e_); n_ = np.array([(e_ - a_)[1], -(e_ - a_)[0]]); n_ /= np.linalg.norm(n_); n_ = n_ * np.sign((a_ - [-1.885, 5.045]) @ n_); s_ = np.maximum((Q - a_) @ n_, 0); Q = Q - s_[..., None] * n_
        k_ = (np.arange(nR) % 2)[:, None, None]; lum = (.88 + .13 * k_) * np.where(k_ > 0, [1.14, .90, 1.02], [.96, 1.03, .96]) * np.ones((nR, nT, 3)); lum[-2:] *= [1.25, .85, .95]; b.patch(np.concatenate([np.stack([Q[..., 0], Q[..., 1], np.full((nR, nT), zf + .012) + .003 * np.sin(rr * 160)], -1), np.stack([Q[-1:, :, 0], Q[-1:, :, 1], np.full((1, nT), zf)], -1)])[::-1], 'woven', '585152', wrapu=True, grp='vl', us=1.6, mul=np.concatenate([lum, lum[-1:] * .6])[::-1])


# ------------------------------------------------------------------ tiled store


# ------------------------------------------------------------------ bedroom
def bedroom(b):
    zf = .50
    with b.ctx(room='bedroom', grp='vl'):
        # bed
        with b.at((2.76, 1.36, zf)):
            w, L, h = 1.22, 1.78, .44; c = '4b2a20'; legs(b, w, L, h - .06, .06, 'doorwood', c, 0); [b.box((sx * (w / 2 - .02) - .018, -L / 2, .20), (sx * (w / 2 - .02) + .018, L / 2, .36), 'doorwood', c, r=.004) for sx in (-1, 1)]; [b.box((-w / 2, sy * (L / 2 - .02) - .018, .20), (w / 2, sy * (L / 2 - .02) + .018, .36), 'doorwood', c, r=.004) for sy in (-1, 1)]; b.box((-w / 2 + .01, -L / 2 + .01, .34), (w / 2 - .01, L / 2 - .01, .444), 'cloth', 'b9a89a', r=.03)
            spread(b, w, L, .46, 'bedsheet', drop=.27, seed=6, mt=.03, sides=(1, .12, .5, 1)); b.cbox((-w / 2, -L / 2, 0), (w / 2, L / 2, .5))
            wad(b, (-.30, -.66, .468), .40, .32, .17, '2b5296', 3, 15); wad(b, (-.10, -.72, .468), .24, .22, .11, '34609f', 1, 70); wad(b, (-.43, -.50, .468), .25, .22, .085, '7fa83c', 4, -20); wad(b, (-.34, -.42, .468), .16, .14, .05, '8cb548', 0, 40, lv=1); model(b, 'pillow', (.25, -.66, .46), a=8, sc=(.95, .85, .34), mat='cloth', c='a8707a')
        with b.at((2.62, .27, 2.40), a=180): drape(b, .06, .36, -1.35, 0, hero('stripes')[0], None, uv=hero('stripes')[1], folds=5, amp=.030, y=-.05, seed=4, nz=12, tie=(.42, .55, .15)); b.rod((-.04, -.05, .0), (1.10, -.05, .0), .008, 'metalpaint', '5a4a3f', seg=6)
        # wall with the grilled window: striped shirt, scalloped clock
        with b.at((3.40, 1.12, 0), a=-90): soft(b, 'sheet0', (.0, -.050, 1.735), (.44, .10, .70), 0, 'cloth', 'stripes', lv=0, sh=(.42, .72), R=ry(math.pi)); soft(b, 'sheet0', (.10, -.085, 2.43), (.17, .06, .58), 0, 'cloth', 'stripes', lv=1, sh=(.42, .72)); b.tube([(-.21, -.045, 2.432), (-.05, -.052, 2.428), (.12, -.048, 2.430), (.20, -.044, 2.434)], .022, 'cloth', '9a8a82', seg=7); wire(b, (-.62, -.03, 2.42), (.60, -.03, 2.43), .03, .003, '4a443c', n=7)
        with b.at((3.40, 2.02, 2.16), a=-90): [b.ball((.128 * math.cos(t), -.012, .128 * math.sin(t)), .019, 'plastic', '55565e', seg=7, rows=5) for t in np.linspace(0, 6.2832, 21)[:-1]]; b.tube([(0, 0, 0), (0, -.02, 0)], .128, 'plastic', '55565e', seg=24); quad(b, -.116, .116, -.116, .116, -.0215, 'clockA')
        # ledge: two dark frames, odds and ends
        for x, lean in ((1.00, 9), (1.33, 12)):
            with b.at((x, .275, 2.55 + .165), a=180): framed(b, .30, .33, None, c='2c2622', fr='2b211a', t=.022, lean=lean)
        b.box((.62, .40, 2.55), (.80, .60, 2.58), 'plain', '5a4a3a', r=.003); carton(b, (1.8, .42, 2.55), .3, .24, .16, a=8, c='8d6c48'); heap(b, (2.25, .45, 2.55), .4, .3, .14, '8f8678', seed=6)
        # corner table with black cloth and vessels
        with b.at((.93, .56, zf)):
            table(b, (0, 0, 0), .62, .50, .70, lt=.04, lc='3a241c'); spread(b, .64, .52, .713, None, 'cloth', '1d1d20', .16, 5, .008); z = .7175
            handi(b, (-.20, -.02, z), .060, .085, lid=True); tumbler(b, (-.10, -.10, z), .034, .095); tumbler(b, (-.03, -.13, z), .030, .085); [bowl(b, (.08, -.13, z + .014 * k), .055, .032) for k in range(3)]; tumbler(b, (-.12, .06, z), .030, .10); jar(b, (-.02, .09, z), .034, .10, 'c9b48a', 'b5452c'); bottle(b, (.05, .10, z), .022, .15, '8a4a2a', 'd9d3c4'); plate(b, (.0, -.01, z), .070, seg=16); bowl(b, (.17, -.06, z), .045, .030)
            with b.at((.20, .13, z)): spin(b, (0, 0, 0), [(0, 0), (.040, 0), (.046, .105), (.048, .108), (.044, .106), (.038, .010), (0, .010)], 'plastic', 'e3e1da', seg=16); [b.rod((.012 * math.cos(k * 2.1), .012 * math.sin(k * 2.1), .012), (.034 * math.cos(k * 2.1), .034 * math.sin(k * 2.1), .135 + .02 * (k % 3)), .0035, 'plastic', c_, seg=5) for k, c_ in enumerate(('7c4a30', 'b5452c', 'd8d3c5', '3f6a8a', 'c9a24a'))]
            carton(b, (.10, .06, z), .09, .06, .05, a=20, c='c9a98a', tape=False); crumple(b, (.12, .0, z), .09, .07, .035, 'c9c3b4', 'plain', seed=3, seg=12, rows=6); b.rod((-.16, -.17, z + .004), (-.04, -.19, z + .004), .003, 'steel', 'a9a59a', seg=5); b.rod((-.02, .02, z + .006), (.13, .05, z + .004), .0035, 'tabwood', '8a6a4a', seg=5)
        chair(b, (1.02, 1.32, zf), a=96, c='7a4a34', dirt=.10, rough=.55, arch=True); model(b, 'schoolchair', (1.86, .74, zf), a=172, sc=.86, c=(1.25, 1.35, .95)); b.cbox((1.62, .5, zf), (2.1, 1.0, zf + .42))
        with b.at((1.44, .62, zf), a=8):                                                    # cane stool with a checked cloth over it
            spin(b, (0, 0, 0), [(.150, .010), (.146, .18), (.150, .35)], 'woven', '5b3a33', seg=20); [b.rod((.158 * math.cos(t), .158 * math.sin(t), .0), (.154 * math.cos(t), .154 * math.sin(t), .352), .0075, 'bark2', '6b4a40', seg=5) for t in np.linspace(0, 6.2832, 23)[:-1]]; [b.tube([(.163 * math.cos(t), .163 * math.sin(t), z_) for t in np.linspace(0, 6.2832, 23)], .009, 'woven', '5b3a33', seg=5, closed=True) for z_ in (.022, .345)]
            spread(b, .30, .30, .368, 'checkbw', drop=.13, seed=3, mt=.004); b.cbox((-.17, -.17, 0), (.17, .17, .36))
        with b.at((2.26, 3.27, 1.98)), b.at((0, -.012, 0), R=ry(math.radians(-4))): framed(b, .46, .36, 'battle', fr='191513', t=.018, lean=-5)
        with b.at((.62, 3.262, 0)): hang(b, 0, 2.18, .10, 1.05, None, hero('mustard')[0], seed=5, uv=hero('mustard')[1], folds=1.6, amp=.03, top=.8); hang(b, .03, 2.02, .09, .7, None, hero('checkbw')[0], y=-.05, seed=8, uv=hero('checkbw')[1], folds=1.4, amp=.02, top=.8, hook=False)
        soft(b, 'sackO1', (.80, 2.18, zf), (.33, .29, .36), a=35, mat='plain', c='bluebag', lv=0, sh=(.45, .66)); [crumple(b, (.80 + dx, 2.18 + dy, zf + .235), .15, .13, .08, c_, 'cloth', a=50 * k, seed=k + 3, seg=12, rows=7) for k, (dx, dy, c_) in enumerate(((-.04, .03, '3a5426'), (.05, -.03, '4a6a2c'), (.01, .06, '2f4a22')))]; b.cbox((.64, 2.03, zf), (.96, 2.34, zf + .33))          # printed rice bag with greens in it
        with b.at((3.40, 3.19, 2.44), a=-90): drape(b, .02, .25, -1.89, 0, hero('waves')[0], (.62, .5, .56), uv=hero('waves')[1], folds=5, amp=.036, y=-.055, seed=6, nz=12, flare=1.15); b.rod((-.01, -.05, .0), (.78, -.05, .0), .008, 'metalpaint', '5a4a3f', seg=6)
        slippers(b, (1.68, 2.92, zf), a=20, c='3a2f6a'); b.rod((.60, 1.95, zf), (.60, 2.12, 2.45), .014, 'bark2', 'a08a5a', seg=7)
        fan(b, 'fan_bed', (1.95, 1.75, 3.18), a0=10, c='e2dfd4', room='bedroom')


# ------------------------------------------------------------------ garage
def garage(b):
    zf = .25
    with b.ctx(room='garage', grp='vl'):
        with b.at((3.86, -.055, 1.32), a=180), b.at((0, 0, 0), R=ry(math.radians(37))): quad(b, -.17, .17, -.17, .17, -.004, 'poster'); b.box((-.17, -.003, -.17), (.17, 0, .17), 'plain', 'd9d3c2', r=0)
        for (x, z, w, h, a) in ((4.74, 1.62, .16, .40, 2), (4.77, .95, .10, .50, -3)):
            with b.at((x, -.052, z), a=180), b.at((0, 0, 0), R=ry(math.radians(a))): quad(b, -w / 2, w / 2, -h / 2, h / 2, -.003, mat='newsprint', c=(.42, .285, .185), flag=2)
        # old desk by the gate, thick with dust, two birds' nests on it; its low rack stands against the wall
        with b.at((5.03, .52, zf), a=-90):
            hw, y0_, y1_, zt = .39, -.285, .235, .775; U, V = np.meshgrid(np.linspace(0, 1, 27), np.linspace(0, 1, 19)); X_, Y_ = -hw + 2 * hw * U, y0_ + (y1_ - y0_) * V; q = np.stack([X_, Y_, 0 * U], -1); e_ = np.minimum(np.minimum(U, 1 - U) * 2 * hw, np.minimum(V, 1 - V) * (y1_ - y0_)); f_ = wob(q, .11, 4); k_ = np.clip(1 - e_ / .02, 0, 1)
            P = np.stack([X_ + .005 * wob(q, .05, 7) * k_, Y_ + .006 * wob(q, .05, 8) * k_, zt + .004 + .003 * np.clip(f_, -1, 1) - .010 * k_ ** 2 + .010 * np.exp(-((X_ - .20) ** 2 + (Y_ - .13) ** 2) / .006)], -1); b.patch(P, 'dirt', '94866f', mul=np.repeat((.92 + .10 * f_ + .06 * wob(q, .03, 9))[..., None], 3, -1)); b.box((-hw + .004, y0_ + .012, zt - .05), (hw - .004, y1_ - .004, zt - .012), 'tabwood', '6b4a35', r=.004)
            U, V = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 6)); drip = np.clip(1 - np.abs(((U * 40 * 7) % 40) / 40 - .5) * 9, 0, 1) * np.clip(1.15 - V * 1.1, 0, 1) * (np.sin(U * 57) > -.1); foot = np.clip(1 - V * 4, 0, 1) * (.5 + .5 * np.sin(U * 31 + 1)); m_ = np.repeat(np.clip(1.0 - .62 * drip - .45 * foot + .04 * np.sin(U * 90), .2, 1.05)[..., None], 3, -1)
            for s_, L_ in ((0, 2 * hw), (1, .16)):                                               # its white painted edge, stained from below
                O = (lambda U, V: np.stack([-hw - .001 + 2 * (hw + .001) * U, 0 * U + y0_ - .002, zt - .072 + .076 * V], -1)) if s_ == 0 else (lambda U, V: np.stack([0 * U - hw - .002, y0_ + .16 * (1 - U), zt - .072 + .076 * V - .030 * (1 - U) * (1 - V)], -1)); b.patch(O(U, V), 'paint', 'd6d3c8', mul=m_)
            b.rod((-.345, -.235, zt - .085), (.345, -.235, zt - .085), .014, 'metalpaint', '7d4428', seg=9); b.rod((-.345, .19, zt - .085), (.345, .19, zt - .085), .014, 'metalpaint', '7d4428', seg=9); [b.rod((s_ * .345, -.235, zt - .085), (s_ * .345, .19, zt - .085), .012, 'metalpaint', '6d3c26', seg=8) for s_ in (-1, 1)]
            for s_ in (-1, 1): b.rod((s_ * .335, -.235, zt - .08), (s_ * .345, -.262, .0), .0125, 'metalpaint', '35343a', seg=9); b.rod((s_ * .335, .19, zt - .08), (s_ * .345, .215, .0), .0125, 'metalpaint', '35343a', seg=9); b.rod((s_ * .342, -.252, .16), (s_ * .342, .208, .16), .009, 'metalpaint', '35343a', seg=7)
            b.rod((-.342, .19, .16), (.342, .19, .16), .009, 'metalpaint', '35343a', seg=7); b.rod((-.02, -.20, zt - .09), (.11, .10, .012), .009, 'metalpaint', '3d3a3a', seg=7)
            for s_ in (-1, 1): b.box((s_ * .165 - .010, .285, .02), (s_ * .165 + .010, .305, .955), 'metalpaint', '3a3b3e', r=.003)
            b.box((-.235, .215, .955), (.235, .375, .972), 'oldwood', '8f7f66', r=.003); b.tube(smooth([(-.150, .352, .970), (-.150, .352, 1.022), (-.140, .352, 1.036), (-.120, .352, 1.040), (0, .352, 1.041), (.120, .352, 1.040), (.140, .352, 1.036), (.150, .352, 1.022), (.150, .352, .970)], 3), .0062, 'metalpaint', '77797b', seg=7); b.ball((-.055, .335, .980), .012, 'metalpaint', '6d6350', seg=8, rows=5)
            nest(b, (-.115, -.115, zt + .004), .108, .058, 3, 170); nest(b, (.115, -.035, zt + .004), .088, .050, 6, 120, '867657'); nest(b, (.045, .045, zt + .004), .058, .030, 9, 50); twigs(b, 34, (-.26, .28, -.20, .12), (.03, .11), zt + .002, 4, '8d7b58', .0014, up=.03, seg=3)
            b.cbox((-hw, y0_, 0), (hw, y1_, zt + .02)); b.cbox((-.24, .21, 0), (.24, .38, 1.05))
        # glazed cabinet
        with b.at((5.45, 1.80, 1.36), a=-90):
            w, h, d = .78, .72, .17; cabinet(b, w, d, h, '5d4030', 1, '9a8f80'); [quad(b, x0, x1, z0, z1, -d - .001, mat='plastic', c='a9b3ad', grp='gl', alpha=.22, rough=.25) for x0, x1, z0, z1 in ((.02, w - .02, .02, h * .5 - .01), (.02, w - .02, h * .5 + .012, h - .02))]; b.box((-.02, -d - .012, h - .006), (w + .02, 0, h + .02), 'oldwood', '5d4030', r=.003)
            [b.box((x, -.13, z), (x + s, -.02, z + t), 'plain', c, r=.001) for x, z, s, t, c in ((.08, .02, .16, .05, '6b5a4a'), (.30, .02, .10, .16, '8a4a5a'), (.44, .02, .2, .04, 'b9b09c'), (.10, .375, .22, .03, 'c9c0ac'), (.42, .375, .12, .05, '5a6a7a'), (.6, .375, .1, .03, 'd9d3c4'))]; tin(b, (.68, -.08, .02), .03, .06, 'a39a8a'); jar(b, (.62, -.08, .375), .025, .07, 'd9d6cc', 'e6e3da')
        with b.at((5.45, .98, 1.44), a=-90): backpack(b, (0, 0, 0)); nail(b, (0, 0, .54), 0)
        # open cabinet on the back wall, stuffed with papers
        with b.at((4.66, 2.5, 1.52)): cabinet(b, .60, .22, .40, '6a5038', 0, '7a6a55'); [b.box((.03 + .004 * (k % 3), -.20 + .006 * (k % 2), .02 + .017 * k), (.27 - .005 * (k % 4), -.03, .034 + .017 * k), 'plain', ('dcd8ca', 'c9c2ae', 'e6e3da', 'b9b09a')[k % 4], r=0) for k in range(9)]; [b.box((.30, -.21 + .01 * (k % 2), .02 + .024 * k), (.56, -.03, .04 + .024 * k), 'plain', ('b9ae98', 'd9d3c2', '9a8a6a')[k % 3], r=0) for k in range(5)]; b.box((.33, -.235, .14), (.52, -.05, .155), 'plain', '8f9a86', r=0)
        model(b, 'boombox', (4.72, 2.33, zf + .01), a=8, sc=.82, c=(.95, .82, .62)); b.cbox((4.42, 2.22, zf), (5.02, 2.45, zf + .3))
        heap(b, (5.08, 1.72, zf), .72, 1.05, .52, '7d6a4c', seed=4, mat='hessian', n=19, k=2.8); heap(b, (5.12, 1.45, zf + .34), .42, .40, .26, '1d1c1e', seed=6, n=11); heap(b, (5.0, 2.02, zf + .20), .5, .4, .24, '5a4a3a', seed=9, n=11); b.cbox((4.76, 1.28, zf), (5.45, 2.2, zf + .55)); b.box((4.70, 1.52, zf + .42), (4.98, 1.60, zf + .62), 'plain', '7a4a4a', r=.004) if False else None
        papers(b, (4.0, 4.6, 1.5, 2.2), zf + .002, 5, 3, cols=('a08a68', '8d7a5c'), news=.2, size=(.2, .4), dz=.002, bump=.02); twigs(b, 10, (3.7, 5.2, .1, 1.2), (.1, .4), zf, 5, '6b5f50', .003, up=.02); stonepile(b, 10, (3.7, 4.8, .1, 2.2), (.015, .04), zf, 8, .8)


# ------------------------------------------------------------------ annex
def treadmill(b):
    """manual treadmill seen from its foot end: chromed uprights and hand bars, grey roller, black belt running away along +y; somebody's shirt over the rail"""
    c, g = '868b8b', '4d5557'
    with b.ctx(grp='vl'):
        for s in (-1, 1):
            b.rod((s * .235, 0, .02), (s * .235, 0, 1.0), .019, 'metalpaint', c, seg=10); pipe(b, [(s * .235, -.02, 1.0), (s * .235, .30, 1.0), (s * .262, .40, 1.035)], .017, 'metalpaint', c, seg=9, bend=.05); b.tube([(s * .255, .345, 1.018), (s * .270, .47, 1.065)], .023, 'plastic', '1b1b1c', seg=9); b.tube([(s * .235, -.035, 1.0), (s * .235, .10, 1.0)], .023, 'plastic', '1b1b1c', seg=9)
            pipe(b, [(s * .235, .30, .99), (s * .235, .28, .80), (s * .235, .01, .70)], .013, 'metalpaint', c, seg=8, bend=.12); b.bar((s * .205, .02, .13), (s * .205, 1.14, .085), .035, .05, 'metalpaint', 'a4a8a6'); b.ball((s * .235, 0, .022), .026, 'plastic', 'd8d8d2', seg=8, rows=5)
            b.tube([(s * .165, .13, .12), (s * .215, .13, .12)], .075, 'plastic', '8d9190', seg=18); b.tube([(s * .160, .13, .12), (s * .22, .13, .12)], .028, 'plastic', '3a3d3e', seg=10)
        pipe(b, [(-.235, 0, .03), (-.235, -.20, .03), (.235, -.20, .03), (.235, 0, .03)], .019, 'metalpaint', c, seg=9, bend=.11); b.rod((-.235, 0, .985), (.235, 0, .985), .014, 'metalpaint', c, seg=8); b.rod((-.235, .30, .66), (.235, .30, .66), .012, 'metalpaint', c, seg=8)
        b.tube([(-.17, .13, .12), (.17, .13, .12)], .055, 'plastic', '222326', seg=14); [b.tube([(x_, .26, .175), (x_ + .055, .26, .175)], .078, 'plastic', '8a8e8c', seg=20) for x_ in (-.10, .05)]; b.rod((-.18, .26, .175), (.18, .26, .175), .016, 'plastic', '2a2c2e', seg=8); b.box((-.19, .12, .088), (.19, 1.12, .125), 'plastic', '1d1e20', r=.012); b.tube([(-.2, 1.13, .095), (.2, 1.13, .095)], .035, 'plastic', '5c6060', seg=12); b.bar((-.06, .16, .16), (-.10, .74, .42), .06, .02, 'metalpaint', '9b9489')
        pipe(b, [(.05, .06, .98), (.05, .09, 1.37), (.26, .09, 1.37), (.26, .06, .60)], .017, 'metalpaint', g, seg=10, bend=.07); b.rod((.262, .055, .05), (.262, .055, .98), .018, 'metalpaint', '7b8283', seg=9); b.rod((.03, .06, .985), (.29, .06, .985), .015, 'metalpaint', g, seg=8)
        for x_ in (.03, .30): b.tube([(x_, .06, .985), (x_ + .03 * (1 if x_ > .1 else -1), .06, .985)], .022, 'plastic', '1b1b1c', seg=8)
    chk = lambda k: (lambda m: np.repeat(m[..., None], 3, -1))(np.outer(1 - .38 * (np.sin(np.linspace(0, 1, 21) * 34 + k) > .35), 1 - .34 * (np.sin(np.linspace(0, 1, 13) * 19 + k) > .3)))
    sh = lambda x0, w, L, y, k: (lambda U, V: np.stack([x0 + (U - .5) * (w * (1 - .45 * V) + .02 * np.sin(5 * V + k)) + .05 * V * np.sin(2.2 * V + k), y * (.022 + .045 * np.sin(np.pi * np.clip(V * 1.2, 0, 1)) ** .5) - .014 * np.sin(U * 15 + 3 * V + k), 1.004 - L * V - .012 * np.cos(U * 9 + k)], -1))
    for x0, w, L, y, k in ((-.055, .20, .50, -1, 0), (.035, .15, .62, -1.35, 2.2), (-.10, .10, .33, -1.6, 4), (-.02, .24, .36, 1, 1)): cloth(b, sh(x0, w, L, y, k), 13, 21, 'cloth', ('a58d80', 'b49c8f', '8e766b', '806a60')[int(k) % 4], mul=chk(k))
    b.cbox((-.30, -.22, 0), (.30, 1.16, 1.0))


def annex(b):
    """heights from the same zero as annex.shell: call inside the lift"""
    zf = .33; P_ = lambda x, y, z: (x, y, zf + z)
    with b.ctx(room='annexA', grp='vl'):
        with b.at((10.24, 7.04, 2.02), a=180): framed(b, .48, .36, 'sunset', fr='2b1e18', t=.022, lean=-6)
        # table in the red corner: olive cloth with a wavy mustard hem
        T_ = (14.82, 9.33, zf); table(b, T_, .82, .48, .71, a=-90, tc='3a3029', lc='2a1f1b', lt=.035)
        with b.at(T_, a=-90):
            spread(b, .84, .50, .71, None, 'cloth', '46443a', .115, 3, .01, sides=(1, 1, 1, 0)); hem = lambda U, V: np.stack([-.445 + .89 * U, -.291 - .006 * np.sin(23 * U), .632 - .030 * V + .016 * np.sin(12 * U + .6) + .004 * np.sin(31 * U)], -1); cloth(b, hem, 27, 3, 'cloth', 'c08f22')
            for s in (-1, 1): cloth(b, lambda U, V, s=s: np.stack([s * (.460 + .005 * np.sin(19 * U)), -.27 + .50 * U, .632 - .030 * V + .014 * np.sin(8 * U + s)], -1), 11, 3, 'cloth', 'c08f22')
            wad(b, (-.27, -.03, .715), .30, .26, .15, '19181b', k=2, a=25, mat='poly'); standbag(b, (-.11, .10, .715), .34, .18, .27, 'c4161f', seed=4, a=12); wad(b, (-.12, .03, .715), .38, .24, .17, 'bd1c26', k=4, a=70, mat='poly'); wad(b, (-.395, -.09, .718), .07, .06, .04, 'e6e3dc', k=1, mat='poly', lv=1)
            for x_, y_, a_, w_, h_, z_, c_ in ((.10, -.10, 14, .21, .15, .003, 'dfd3d2'), (.29, -.05, -22, .20, .15, .004, 'eadfdd'), (.19, .02, 40, .19, .14, .012, 'd6c9c8'), (.33, .08, 8, .16, .22, .010, 'e8e1db'), (.12, .12, -8, .15, .21, .008, 'cfc4bf')): sheetp(b, (x_, y_, .716 + z_), w_, h_, a=a_, c=c_, bump=.022, seed=int(a_) + 50)
            book(b, (.24, -.09, .722), .13, .19, .018, a=62, c='d9cfc9')
        # armchair with the big table fan and two enamel bowls on it
        with b.at((13.39, 8.69, zf)): chair(b, (0, 0, 0), a=-113, c='8a4f3a', dirt=.12); b.cbox((-.27, -.27, 0), (.27, .27, .8))
        with b.at((13.39, 8.69, zf), a=-113):
            with b.at((.055, .02, .440), a=-6, sc=1.27): tablefan(b, (0, 0, 0), c='b4bfae', body='d9dbd2', cage='aeb8ac')
            with b.at((-.105, -.075, .474), R=rx(.24) @ ry(.16)): bowl(b, (0, 0, 0), .112, .088, 'plastic', '8fa3a8'); bowl(b, (0, 0, .040), .101, .058, 'plastic', 'a8562a')
            with b.at((-.12, .03, .447), R=rx(-.30)): bowl(b, (0, 0, 0), .118, .07, 'plastic', '9db0b0')
            b.tube([(.07, .10, .60), (.19, .06, .67), (.265, -.03, .655), (.270, -.09, .585), (.215, -.12, .52), (.13, -.12, .465)], .0036, 'plastic', 'b4b9a6', seg=5)
        with b.at((13.28, 8.0, zf), a=-90): treadmill(b)
        soft(b, 'sackO0', P_(13.66, 7.40, 0), (.38, .33, .55), 30, 'woven', 'a8937f', lv=0); b.cbox((13.47, 7.2, zf), (13.85, 7.6, zf + .45))
        # what is left of the shop: folded sacks and cloth in a leaning pile under the window, a long empty sack thrown over it
        for p, w, d, h, c, k, a, m_ in (((12.10, 7.30, 0), .50, .44, .46, '5d554c', 0, 10, 'cloth'), ((12.52, 7.32, 0), .56, .46, .40, '222a36', 3, 80, 'cloth'), ((12.76, 7.50, 0), .46, .42, .26, '2c3237', 2, 40, 'poly'), ((12.30, 7.56, 0), .56, .46, .22, '252e3b', 5, 20, 'cloth'), ((12.62, 7.82, 0), .56, .44, .20, '46535c', 3, 150, 'poly'), ((11.93, 7.86, 0), .40, .42, .17, '4d7078', 2, 60, 'poly'), ((11.84, 8.06, 0), .32, .30, .10, '5b8790', 5, 160, 'poly')): wad(b, P_(*p), w, d, h, c, k=k, a=a, mat=m_)
        for x_, y_, z_, w, d, h, n, c, m_, a, tl, sd in ((12.50, 7.68, .17, .52, .46, .075, 4, '39465a', 'cloth', -26, .20, 1), (12.12, 7.76, .155, .50, .42, .070, 3, 'a88a2e', 'cloth', 18, .30, 2), (12.02, 7.80, .215, .46, .42, .095, 4, 'd3b03c', 'cloth', 30, .34, 3), (12.40, 7.66, .245, .50, .44, .050, 2, '5a74a6', 'cloth', -20, .16, 4), (12.36, 7.65, .295, .48, .42, .030, 2, 'd9d8d4', 'cloth', -17, .18, 5), (12.30, 7.66, .325, .44, .42, .085, 4, 'a3832f', 'cloth', -10, .20, 6), (12.34, 7.62, .405, .46, .40, .040, 2, '7d838e', 'cloth', -14, .14, 7), (12.06, 7.68, .325, .42, .42, .085, 4, 'b8962f', 'cloth', 14, .22, 8), (12.14, 7.62, .405, .50, .40, .040, 2, 'b59a92', 'woven', 8, .12, 9)): folded(b, P_(x_, y_, z_), w, d, h, n, c, m_, a=180 + a, R=rx(tl), seed=sd)
        limpsack(b, P_(12.20, 7.15, .60), .50, .46, .10, 'a5978a', a=178, R=rx(1.28) @ rz(.10), seed=3, amp=.010, ear=.0); limpsack(b, P_(12.36, 7.50, .51), 1.02, .46, .11, 'c6b09a', a=186, seed=7, R=ry(-.13), bend=lambda x, y: -.05 * (np.abs(x) / .5) ** 2.2 - .05 * np.clip(-y / .23, 0, 1) ** 1.6 + .03 * np.sin(5 * x), amp=.014)
        cs_ = lambda U, V: np.stack([12.40 - .56 * U - .10 * V + .02 * np.sin(6 * V), 7.96 + .30 * V + .05 * np.sin(4 * U + 1), zf + .20 * (1 - V) ** 1.5 + .055 * np.sin(np.pi * V) + .014 + .020 * (1 + ridge(np.stack([U * .56, V * .4, 0 * U], -1), .10, 4)) * (.4 + .6 * V)], -1); cloth(b, cs_, 27, 17, 'poly', 'd2c8ba')
        limpsack(b, P_(12.20, 8.24, .030), .34, .20, .05, '35205e', 'poly', a=24, seed=5, amp=.012, us=1); limpsack(b, P_(12.62, 8.02, .05), .46, .40, .07, '3f4c55', 'poly', a=-20, seed=8, amp=.018, us=1)
        cloth(b, lambda U, V: np.stack([11.90 - .24 * U + .03 * np.sin(5 * V), 7.24 + .34 * V + .16 * U + .020 * np.sin(17 * U + 3 * V), zf + .56 * (1 - V) * (1 - .30 * U) + .012 + .012 * np.sin(9 * U)], -1), 21, 11, 'poly', '6a9a34')
        for p, w, d, h, c, k, a in (((12.99, 7.72, 0), .44, .38, .20, '32100f', 0, 20), ((13.10, 7.86, 0), .40, .34, .18, '3a251d', 2, 75), ((12.94, 7.90, 0), .40, .28, .13, '452e21', 5, 130), ((13.16, 7.66, .03), .34, .28, .18, '3d1417', 3, 10), ((13.04, 7.74, .15), .34, .20, .07, '7a2440', 4, 160)): wad(b, P_(*p), w, d, h, c, k=k, a=a)
        b.cbox((11.93, 7.05, zf), (12.95, 7.95, zf + .5)); b.cbox((12.9, 7.5, zf), (13.3, 8.0, zf + .2))
        # one half of a hand mill, leaning on the wall by the pier
        with b.at(P_(11.535, 7.105, .197), R=rx(-math.pi / 2 + .20) @ rz(.6)): b.lathe([(0, 0), (.192, 0), (.200, .010), (.200, .040), (.193, .050), (.030, .046), (.024, .030), (0, .030)], 'crackcon', '86705b', seg=30, us=2); b.bar((-.10, 0, .049), (.10, 0, .049), .016, .006, 'plain', '3f3229', up=(0, 0, 1))
        mound(b, P_(12.86, 9.665, 0), .50, .15, .055, '4a3b33', seed=3, mat='dirt'); b.ball(P_(12.60, 9.672, .036), .052, 'crackcon', '86503e', seg=11, rows=8, sq=(1.25, .8, .8), rel=.24, seed=4); b.ball(P_(12.69, 9.69, .020), .026, 'crackcon', '7a4a3a', seg=8, rows=6, rel=.3, seed=9)
        stonepile(b, 6, (9.4, 13.0, 7.6, 9.6), (.008, .018), zf, 5, .9)
    with b.ctx(room='annexB', grp='vl'):
        # white carrier sack by the opening, a twist of plastic in the far corner, a stick against the pier
        wad(b, P_(11.68, 11.10, 0), .36, .30, .32, 'd3ccc6', k=3, a=100, mat='poly'); flop(b, P_(11.70, 11.24, .27), .10, .07, .02, '2f8a4c', 'poly', a=60, R=rx(.5), seed=2, nu=9, nv=7); b.cbox((11.52, 10.95, zf), (11.84, 11.26, zf + .3))
        wad(b, P_(11.70, 12.72, 0), .26, .22, .10, 'd8cdb9', k=1, a=30, mat='poly'); wad(b, P_(11.50, 12.78, 0), .14, .11, .05, 'cfc6b6', k=4, a=80, mat='poly', lv=1); b.rod((9.06, 12.74, zf), (8.95, 12.62, 1.74), .011, 'oldwood', '6d5a45', seg=6); stonepile(b, 9, (9.2, 11.7, 10.2, 12.8), (.008, .022), zf, 6, 1.15)
    with b.ctx(room='annexC', grp='vl'):
        # everything that was swept out of the way, piled against the back door: something bulky in clouded plastic, a deep basket with a box in it, sacks
        soft(b, 'bagS1', P_(14.34, 12.62, -.02), (.88, .46, .92), 4, 'poly', 'aa9f96', lv=0, crush=.012, cr=.16, seed=2); soft(b, 'bagS0', P_(14.80, 12.60, -.02), (.54, .42, .80), -24, 'poly', 'bfb0a5', lv=0, crush=.012, cr=.16, seed=3); wad(b, P_(14.56, 12.42, 0), .62, .46, .36, '94867d', k=5, a=25, mat='poly')
        with b.at(P_(14.52, 12.20, .30), a=-40, R=rx(.66)):                                        # the basket tipped towards the room
            b.lathe([(0, 0), (.165, 0), (.205, .10), (.236, .22), (.250, .226), (.246, .238), (.226, .228), (.192, .10), (.155, .015), (0, .015)], 'woven', '4a231f', seg=30, us=3); [b.box(p, q, 'plain', c_, r=.002) for p, q, c_ in (((-.135, -.110, .05), (.160, -.102, .275), '8a6853'), ((-.135, .085, .05), (.160, .093, .285), '7a5a47'), ((-.139, -.110, .05), (-.131, .093, .28), '80604c'), ((.156, -.110, .05), (.164, .093, .28), '80604c'), ((-.135, -.105, .055), (.160, .090, .06), '24150f'))]
            for x_, s_ in ((-.10, 1), (.07, -1)): b.tube([(x_, -.235, .20), (x_ + .02 * s_, -.262, .262), (x_ + .05 * s_, -.285, .225), (x_ + .055 * s_, -.290, .12), (x_ + .02 * s_, -.300, .02), (x_ - .03 * s_, -.32, -.05)], [.010, .008, .006, .007, .008, .010], 'poly', 'd8d0cf', seg=5)
        soft(b, 'sackO0', P_(14.06, 12.10, 0), (.32, .30, .50), 150, 'woven', 'd8cdae', us=2, R=ry(-.16), crush=.010, seed=4); soft(b, 'bagK1', P_(14.26, 11.84, 0), (.42, .34, .50), 200, 'woven', 'dfe3e6', lv=0, us=2, crush=.008, seed=5)
        wad(b, P_(14.54, 11.98, 0), .36, .32, .34, 'c3cdcc', k=2, a=15, mat='poly'); wad(b, P_(14.50, 11.92, .20), .22, .18, .14, '4aa0ab', k=1, a=60, mat='poly', lv=1); wad(b, P_(14.42, 11.98, .30), .24, .16, .09, 'd3a9a4', k=4, a=10, mat='poly', lv=1)
        soft(b, 'wad3', P_(14.80, 11.92, 0), (1.06, .52, .40), 68, 'poly', 'b3a582', lv=0, sh=(.40, .80), crush=.016, seed=6); soft(b, 'wad1', P_(14.88, 12.26, .12), (.50, .44, .36), 20, 'poly', 'a69772', lv=0, sh=(.40, .80), crush=.012, seed=7); soft(b, 'wad5', P_(14.78, 11.46, 0), (.50, .38, .19), 100, 'poly', 'b9ab8a', lv=0, sh=(.40, .80), crush=.012, seed=8)
        b.bar((13.93, 12.80, zf), (13.90, 12.86, zf + .42), .11, .022, 'oldwood', '3a2d28', up=(0, 1, 0)); b.cbox((13.9, 11.75, zf), (15.1, 12.9, zf + .45)); b.cbox((14.6, 11.4, zf), (15.1, 11.8, zf + .2))
        r = np.random.default_rng(3)
        for k in range(16): x, y = 12.05 + abs(r.normal(0, .3)), 9.98 + abs(r.normal(0, .4)) + (k % 2) * r.uniform(0, 1.2); s = r.uniform(.008, .022); b.ball((x, y, zf + s * .4), s, 'plaster', 'dcd9d0', seg=6, rows=4, sq=(1, .8, .6), rel=.25, seed=k)
        for k in range(15): x, y = r.uniform(12.5, 14.7), r.uniform(10.2, 11.7); s = r.uniform(.016, .034); b.ball((x, y, zf + s * .45), s, 'crackcon', ('d0c9bf', 'bdb4a8', 'c9beb0')[k % 3], seg=8, rows=6, sq=(1, .8, .65), rel=.3, seed=k + 40)


# ------------------------------------------------------------------ porch
def porch(b):
    zf = .23
    with b.ctx(room='porch', grp='vl'):
        slippers(b, (3.99, 2.94, zf + .004), a=92, c='1f1f22'); slippers(b, (4.95, 2.76, zf + .004), a=60, c='4a2c22', gap=.14)
        A, Bn = np.array([5.46, 0, .30]), np.array([3.66, 0, 2.62]); q = A + (Bn - A) * 1.75 / 11; m_ = np.array([q[0] - .1, 3.62, q[2] + .066])
        [cloth(b, lambda U, V, k=k: np.stack([m_[0] + .02 + (.10 + .05 * k) * np.sin(2.6 * U) * np.cos(.5 + k) + .16 * V * np.cos(.35 + .9 * k), m_[1] + .06 + .15 * k + .05 * np.cos(3.0 * U) + .10 * V * np.sin(.6 * k), m_[2] + .008 + .055 * np.sin(np.pi * U) * (.4 + .6 * V)], -1), 9, 6, 'crackcon', ('6e4636', '623e30')[k]) for k in (0, 1)]          # sherds of a clay pot on a tread
        for p_, q_, w_, c_ in (((5.86, 3.94, .16), (6.06, 3.72, .44), .12, 'b09672'), ((5.90, 3.76, .15), (6.10, 3.92, .40), .10, '9c8160'), ((6.14, 3.92, .15), (5.96, 3.70, .32), .13, 'a88c68'), ((5.88, 3.62, .155), (6.20, 3.86, .175), .09, '8a7152')): b.bar(p_, q_, w_, .016, 'oldwood', c_, up=(.3, -.5, .8))
        rubble(b, 34, (3.62, 5.6, 3.54, 3.98), (.03, .10), [('brickr', .8), ('crackcon', '8d8272'), ('mossy', .8), ('dirtycon', .9)], 4, .05); heap(b, (4.55, 3.74, .04), .7, .4, .16, '5a4a3c', seed=6, mat='hessian'); bricks(b, 7, (3.7, 5.3, 3.56, 3.9), 5, .06, heap=.06)
        b.rod((3.63, 3.38, zf), (3.60, 3.42, 1.25), .011, 'oldwood', '6d563e', seg=6); broom(b, (3.70, 3.34, zf), a=20, L=.8, lean=8, c='8f7340', seed=3)


def lifted(b):
    with b.at((0, 0, LIFT)): annex(b)


def build(b): kitchen(b); corridor(b); hall(b); cream(b); turquoise(b); purple(b); store(b); bedroom(b); garage(b); porch(b); lifted(b)
