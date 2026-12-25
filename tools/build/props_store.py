"""The storeroom's contents, piece by piece as they lie in the walkthrough video. x, y in house metres, heights above the earth floor."""
from props import *

ZF = .34


# ------------------------------------------------------------------ one-off objects
def openbox(b, q, z, h, c='8a5a38', ci='a06a3c', bulge=.018, name=None, seed=0):
    """carton without a lid; q = its corners, counter-clockwise from above, the sides bellied by what is in it"""
    q = np.asarray(q, float); n = len(q)
    for i in range(n):
        a, e = q[i], q[(i + 1) % n]; u = (e - a) / np.linalg.norm(e - a); nn = np.array([u[1], -u[0], 0]); S, T = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 4))
        P = np.stack([a[0] + (e - a)[0] * S, a[1] + (e - a)[1] * S, z + h * T + .007 * np.sin(S * 8 + i * 2 + seed) * T], -1) + (bulge * np.sin(np.pi * S) * T ** .7)[..., None] * nn; m, uv = hero(name) if name else ('plain', None)
        b.patch(P, m, None if name else c, uv=uv, grp='vl', mul=np.repeat((.72 + .28 * T)[..., None], 3, -1)); b.patch(P - nn * .006, 'plain', ci, flip=True, grp='vl', mul=np.repeat((.40 + .60 * T)[..., None], 3, -1)); b.patch(np.stack([P[-1], P[-1] - nn * .006]), 'plain', 'c49a66', grp='vl')


def tangle(b, p, w, d, h, n=4, r=.0035, c='15130f', seed=0):
    """loops of old cable"""
    q = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 17)
    with b.at(p):
        for _ in range(n): f, g = q.uniform(0, 6.28, 2); b.tube(np.stack([w / 2 * q.uniform(.6, 1) * np.cos(t + f) + .08 * w * np.sin(3 * t + g), d / 2 * q.uniform(.5, 1) * np.sin(t + f) + .08 * d * np.cos(2 * t + g), r + h * q.uniform(.5, 1) * (.5 + .5 * np.sin(t + g))], 1), r, 'plastic', c, seg=4, cap=False, closed=True)


def wireguard(b, p, r=.29, dish=.07, a=0, R=None, c='6d6a62'):
    """front guard of a table fan: rings on radial spokes"""
    with b.at(p, a=a, R=R), b.ctx(grp='vl'):
        t = np.linspace(0, 2 * np.pi, 31); f = lambda q: -dish * (1 - q ** 2.4)
        for q in (1.0, .72, .45, .20): b.tube(np.stack([r * q * np.cos(t), 0 * t + f(q), r * q * np.sin(t)], 1), .0042 if q == 1 else .0022, 'steel', c, seg=4, cap=False, closed=True)
        for k in range(30): s = np.array([.20, .55, .82, 1.0]); g = k * 2 * np.pi / 30; b.tube(np.stack([r * s * math.cos(g), f(s), r * s * math.sin(g)], 1), .0016, 'steel', c, seg=3, cap=False)
        b.tube([(0, f(.2) - .004, 0), (0, f(.2) + .004, 0)], r * .19, 'plastic', '3c4348', seg=14)


def umbrella(b, p, a=0, R=None, L=.44, r=.24, cs=('a32f1c', 'c08a1e'), n=8, seed=1):
    """half-open umbrella lying on its side, tip along local +y; the cloth hangs slack between the ribs"""
    q = np.random.default_rng(seed); t = np.linspace(0, 1, 7)[:, None]
    with b.at(p, a=a, R=R):
        k_ = 1 + .07 * q.normal(size=n); up = lambda G: np.maximum(np.sin(G), -.45)                    # flattened where it rests on the floor
        for k in range(n):
            g0, g1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; s = np.linspace(0, 1, 7); G = g0 + (g1 - g0) * s; K = k_[k] * (1 - s) + k_[(k + 1) % n] * s; m = 1 - .20 * np.sin(np.pi * s) * t ** 1.5; rad = r * np.sin(t * 1.35) / math.sin(1.35) * K * m; P = np.stack(np.broadcast_arrays(rad * np.cos(G), L * np.cos(t * 1.5) + .010 * np.sin(s * 9 + k) * t, rad * up(G)), -1)
            b.patch(P, 'cloth', cs[k % len(cs)], grp='ds', mul=np.repeat(np.broadcast_to(.70 + .42 * (m - .8) / .2, P.shape[:2])[..., None], 3, -1)); e = np.stack([r * np.sin(t[:, 0] * 1.35) / math.sin(1.35) * k_[k] * math.cos(g0) * 1.02, L * np.cos(t[:, 0] * 1.5), r * np.sin(t[:, 0] * 1.35) / math.sin(1.35) * k_[k] * up(g0) * 1.02], 1); b.tube(e, .0022, 'steel', '8a8880', seg=4, cap=False, grp='vl')
        b.tube([(0, L + .05, 0), (0, -.24, 0)], .005, 'steel', '8d8a80', seg=6, grp='vl'); b.tube([(0, -.22, 0), (0, -.30, 0), (.012, -.33, 0), (.035, -.335, 0), (.05, -.315, 0)], .010, 'plastic', '1d1815', seg=7, grp='vl')


def printsack(b, p, w, d, h, a, c, c2, seed=0):
    """tall woven sack with a slanting magenta field on the side turned to the room"""
    T = np.sort(np.concatenate([np.linspace(0, 1, 13), [.185, .845, .52, .70]])); t = T[:, None]; k = np.interp(t, [0, .05, .3, .6, .85, 1], [.86, .97, 1.05, 1.0, .93, .80]); lean = np.stack([.05 * t ** 2, .03 * t ** 2], -1)
    def side(G):
        cs, sn = np.cos(G), np.sin(G); q = (np.abs(cs) ** 2.7 + np.abs(sn) ** 2.7) ** (-1 / 2.7); P = np.stack(np.broadcast_arrays(w / 2 * k * q * cs + lean[..., 0], d / 2 * k * q * sn + lean[..., 1], h * t + 0 * G), -1); f = 1 + .030 * wob(P * [1, 1, .6], .17, seed) + .022 * np.sin(G * 13 + 5 * t) * np.clip((t - .62) / .3, 0, 1) + .012 * np.sin(t * 34 + 3 * np.sin(G)) * np.clip(.3 - t, 0, .3) * 3; P[..., :2] *= f[..., None]
        return P, np.repeat((np.clip(.9 + 2.2 * (f - 1), .55, 1.15) * (1 - .30 * np.clip(1 - t / .22, 0, 1)))[..., None], 3, -1), np.stack(np.broadcast_arrays(G * (w + d) / 4.4, -t * h), -1) / .35 * 1.6
    cut = -np.pi * .5 - .55 + 1.25 * (1 - t); J = lambda lo, hi: (T >= lo - 1e-6) & (T <= hi + 1e-6)
    with b.at(p, a=a):
        def put(G, col, m=slice(None)): P, s, uv = side(G); b.patch(P[m], 'woven', col, uv=uv[m], grp='vl', mul=s[m])
        s = np.linspace(0, 1, 9); q = -.62; R = np.concatenate([cut + (q - cut) * np.linspace(0, 1, 6), 0 * t + q + (0 - q) * np.linspace(0, 1, 4)[1:]], 1); put(-np.pi + (cut + np.pi) * s, c)
        for lo, hi, l, r_ in ((0, .185, c, c), (.185, .52, c2, c2), (.52, .70, c2, 'c3b3a4'), (.70, .845, c2, c2), (.845, 1, c, c)): put(R[:, :6], l, J(lo, hi)); put(R[:, 5:], r_, J(lo, hi))
        put(np.pi * np.linspace(0, 1, 15), c)


def ribbed(b, p, w, d, h, c, seed=0, a=0):
    """knitted cloth stuffed into a box: a dome with ribs that wander"""
    U, V = np.meshgrid(np.linspace(-1, 1, 43), np.linspace(-1, 1, 13)); r = np.hypot(U, V); g = U * 13 + .8 * np.sin(V * 2.4 + seed) + .5 * np.sin(U * 3.1); z = h * np.clip(1 - .62 * r ** 2.2, .0, 1) + .010 * np.sin(g * 2) + .02 * wob(np.stack([U, V, 0 * U], -1), .5, seed); P = np.stack([U * w / 2, V * d / 2, z], -1)
    with b.at(p, a=a): b.patch(P, 'cloth', c, grp='vl', us=1.4, mul=np.repeat(np.clip(.72 + .34 * np.sin(g * 2) - .22 * r, .25, 1.1)[..., None], 3, -1))


def stripe(b, p, w, L, a, cols, seed=0):
    """limp shopping bag with upright stripes"""
    n = len(cols); s = np.linspace(-.5, .5, n * 3 + 1); t = np.linspace(0, 1, 7)[:, None]; k = .55 + .45 * (1 - t) ** .6; Y_ = -.03 - .022 * np.sin(s * 14 + seed) * (1.1 - t) - .02 * (1 - t)
    P = np.stack(np.broadcast_arrays(s * w * k, Y_, -L * (1 - t) + .02 * np.sin(s * 9) * (1 - t)), -1)
    with b.at(p, a=a): [b.patch(P[:, i * 3:i * 3 + 4], 'poly', cols[i], grp='ds') for i in range(n)]


def hood(b, p, w, L, c, a=0, seed=0, d=.62):
    """carrier bag pulled over the head of a post, its mouth hanging open below"""
    t = np.linspace(0, 1, 15)[:, None]; g = np.linspace(0, 2 * np.pi, 41); q = np.sign(np.cos(g)) * np.abs(np.cos(g)) ** .8; r = np.interp(t, [0, .05, .16, .45, 1], [.10, .26, .52, .84, 1.0]); f = 1 + t ** .6 * (.10 * np.sin(5 * g + seed) + .065 * np.sin(9 * g + 2 * t + seed * 2)) + .05 * ridge(np.stack(np.broadcast_arrays(np.cos(g) * .5, t * 1.4, np.sin(g) * .5), -1), .5, seed)
    P = np.stack(np.broadcast_arrays(w / 2 * r * q * f, w / 2 * d * r * np.sin(g) * f, -L * t * (1 + .05 * np.sin(2 * g + 1) + .025 * np.sin(7 * g)) + .02 * (1 - t) * np.abs(np.cos(g))), -1)
    with b.at(p, a=a): b.patch(P[::-1], 'poly', c, wrapu=True, grp='ds', us=.8, mul=np.repeat(np.clip(.86 + 1.3 * (f - 1) - .10 * t, .45, 1.12)[::-1][..., None], 3, -1)); [b.tube([(s_ * w * .05, 0, .0), (s_ * w * .10, -.01, .035), (s_ * w * .02, -.005, .055)], [.010, .006, .004], 'poly', c, seg=5) for s_ in (-1, 1)]


# ------------------------------------------------------------------ the heaps, from the hall door inwards
def doorway(b):
    zf = ZF; Q = [(3.76, 7.04), (4.20, 7.17), (4.18, 7.41), (3.65, 7.42)]; openbox(b, Q, zf, .38, name=None, seed=1); b.cbox((3.76, 7.15, zf), (4.16, 7.42, zf + .38))
    flop(b, (3.96, 7.26, zf + .16), .46, .34, .17, 'd6d4be', a=6, seed=3, s=.10, crease=.8, nu=31, nv=23); crumple(b, (3.83, 7.19, zf + .16), .20, .18, .20, 'cbc9b4', seed=4); crumple(b, (4.08, 7.21, zf + .16), .18, .16, .17, 'a9ada3', seed=17)
    soft(b, 'bagS1', (3.80, 7.335, zf + .27), (.28, .15, .37), a=-26, c='d8d5c6', lv=0, crush=.012, cr=.10, fine=True, mul=lambda P: np.where(((np.abs(P[:, 0] - .045 + .10 * (P[:, 2] - .2)) < .030) & (P[:, 2] > .06) & (P[:, 2] < .31))[:, None], np.array([.42, .24, .38]), 1.0))
    with b.at((3.885, 7.205, zf + .325), a=-47, R=rx(-.24) @ ry(.13)): b.box((-.125, 0, 0), (.125, .17, .10), 'plain', 'a31b20', r=.003); b.box((-.127, -.002, .070), (.127, .172, .1015), 'plain', 'b32025', r=.002); quad(b, -.124, .124, .002, .098, -.0032, 'redbox')
    with b.at((3.935, 7.285, zf + .44), a=-36, R=rx(-.55)): b.box((-.085, 0, 0), (.055, .035, .10), 'plain', 'd3dad6', r=.002); [b.box((-.080 + .034 * k, -.0008, .012), (-.062 + .034 * k, 0, .088), 'plain', '3d86a3', r=0) for k in range(4)]; b.box((.0, -.02, .015), (.115, .012, .105), 'poly', 'cbb63a', r=.006); quad(b, .02, .095, .045, .062, -.0212, c='e9e6d2')
    crumple(b, (4.045, 7.20, zf + .36), .23, .15, .15, '265474', a=-38, seed=12); crumple(b, (3.985, 7.255, zf + .43), .13, .09, .07, 'c8b43c', a=-30, seed=2)
    with b.at((4.065, 7.255, zf + .345), a=-28, R=rx(-1.15)): b.box((-.075, 0, 0), (.075, .003, .115), 'plain', '962a29', r=0)
    with b.at((4.00, 7.395, zf + .20), a=-1, R=rx(.10)): b.box((-.14, -.004, 0), (.14, 0, .245), 'plain', '6d5038', r=0); b.box((.10, -.0065, .13), (.165, -.0045, .21), 'plain', 'c9c6b8', r=0)
    # terracotta drum with a dusty lid, tall carton behind it, gift carton leaning in the corner
    spin(b, (3.72, 7.68, zf), [(0, 0), (.126, 0), (.133, .012), (.140, .20), (.144, .375)], 'plastic', '85452a', seg=30); spin(b, (3.72, 7.68, zf), [(.150, .368), (.152, .425), (.150, .452), (.142, .464), (.090, .458), (.024, .452), (.017, .440), (.015, .425), (0, .425)], 'plastic', '7e5f48', seg=30, rough=1.2); b.tube([(3.72, 7.68, zf + .4255), (3.72, 7.68, zf + .4275)], .0152, 'plain', '070605', seg=12); b.cbox((3.59, 7.55, zf), (3.85, 7.81, zf + .46))
    carton(b, (3.465, 7.52, zf), .19, .27, .46, a=8, c='7c4d2b'); heap(b, (3.52, 8.02, zf), .34, .42, .24, '243134', seed=21); heap(b, (3.80, 8.24, zf), .72, .44, .17, '4d3e31', seed=9, mat='hessian')
    with b.at((3.775, 8.13, zf + .15), a=-38, R=rx(math.radians(-27)) @ ry(math.radians(3))): b.box((-.255, 0, 0), (.255, .12, .27), 'plain', 'aaa38e', r=.004); quad(b, -.253, .253, .002, .268, -.0016, 'gift'); b.box((-.256, .001, .2695), (.256, .119, .2715), 'dirt', '7a6850', r=0)
    # slab-like sack, brown sacks, the old radio and the soap carton in their loops of cable
    model(b, 'cementbag', (4.47, 8.05, zf + .02), a=-62, sc=(.80, .56, .50), mat='hessian', c='6f614f'); heap(b, (4.12, 8.00, zf), .46, .52, .16, '5d4735', seed=31, mat='hessian'); heap(b, (4.27, 7.70, zf), .36, .34, .12, '54402f', seed=32, mat='hessian'); heap(b, (4.62, 8.32, zf), .50, .26, .12, '3b332b', seed=33)
    with b.at((4.88, 8.04, zf), a=-34):
        w, d, h = .385, .29, .30; b.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'plain', '161b1a', r=.006); quad(b, -w / 2 + .014, w / 2 - .014, .045, h - .018, -d / 2 - .0012, mat='cloth', c='1b2523'); b.box((-w / 2 + .004, -d / 2 - .004, .006), (w / 2 - .004, -d / 2, .036), 'plastic', '0f1312', r=.002); [b.box((sx * w / 2 - .016, -d / 2 - .003, z), (sx * w / 2 + .016, -d / 2 + .02, z + .03), 'steel', '4a4b45', r=.002) for sx in (-1, 1) for z in (.0, h - .031)]; flatq(b, -w / 2 + .003, w / 2 - .003, -d / 2 + .003, d / 2 - .003, h + .0014, mat='dirt', c='918770', n=3); b.box((-.05, -.012, h), (.05, .012, h + .014), 'plastic', '26241f', r=.004); b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, h))
    b.tube([(4.60, 7.78, zf + .02), (4.66, 7.80, zf + .17), (4.765, 7.875, zf + .306), (4.88, 8.03, zf + .322), (4.965, 8.165, zf + .306), (5.02, 8.24, zf + .15), (5.10, 8.26, zf + .01)], .0045, 'plastic', '15130f', seg=5, cap=False)
    with b.at((4.52, 7.575, zf), a=-30, R=rx(-.07)): b.box((-.0875, 0, 0), (.0875, .10, .27), 'plain', '4c8523', r=.003); quad(b, -.0865, .0865, .002, .268, -.0012, 'greenpack'); b.box((-.088, -.001, .2685), (.088, .101, .2705), 'plain', 'b3b096', r=0)
    tangle(b, (4.63, 7.63, zf), .26, .24, .34, 4, seed=3); tangle(b, (4.44, 7.68, zf), .22, .26, .26, 3, seed=8); flop(b, (4.88, 7.46, zf), .42, .30, .07, '1b191c', 'cloth', a=30, seed=35); flop(b, (4.46, 7.10, zf), .50, .26, .05, '1d1a1b', 'cloth', a=-15, seed=36)
    # left of the door: brown carton with a knitted cloth, a white carrier bag against it, a loose flap
    openbox(b, [(3.60, 6.20), (3.97, 6.12), (4.02, 6.42), (3.66, 6.50)], zf, .44, c='85582f', ci='7c5230', seed=5); ribbed(b, (3.81, 6.31, zf + .26), .35, .30, .22, '8d8b78', a=-10); b.cbox((3.62, 6.18, zf), (3.92, 6.44, zf + .44)); soft(b, 'bagS2', (3.60, 6.45, zf), (.32, .17, .58), a=64, c='d2d8bd', lv=0, crush=.017, fine=True, seed=2); soft(b, 'bagS0', (4.00, 6.22, zf + .12), (.20, .14, .42), a=70, c='c9ccb8', lv=0, crush=.012, seed=6)
    b.patch(np.array([[(4.00, 6.42, zf + .43), (4.02, 6.10, zf + .43)], [(4.16, 6.42, zf + .42), (4.17, 6.10, zf + .40)], [(4.30, 6.40, zf + .30), (4.31, 6.08, zf + .27)]])[:, ::-1], 'plain', '8f6431', grp='ds')


def middle(b):
    zf = ZF
    with b.at((5.27, 8.01, zf + .115), a=-53, R=rx(math.radians(74))): b.lathe([(0, -.115), (.065, -.108), (.108, -.060), (.122, .0), (.110, .048), (.088, .068), (.084, .078), (.100, .094), (.094, .096), (.078, .080), (.082, .062), (.098, .030), (.104, -.02), (.06, -.09), (0, -.10)], 'metalpaint', '131110', seg=26, grp='vl')
    soft(b, 'bagK1', (5.14, 7.69, zf), (.60, .50, .40), a=40, c='a7a493', lv=0, crush=.030, cr=.17, fine=True, seed=3); crumple(b, (4.98, 7.86, zf + .05), .28, .20, .24, 'a9a798', a=30, seed=31); soft(b, 'bagK2', (5.47, 7.48, zf), (.36, .34, .26), a=20, c='3b3936', lv=0, crush=.017, seed=5); stonepile(b, 5, (4.98, 5.12, 7.84, 7.96), (.02, .035), zf, 4, 1.7)
    with b.at((5.87, 7.35, zf), a=-58):
        b.box((-.22, -.14, 0), (.22, .15, .10), 'plain', '15110e', r=.003); b.box((-.24, -.17, .10), (.24, .17, .24), 'plain', 'a87c4e', r=.003); b.box((-.2408, -.022, .0995), (.2408, .022, .241), 'plain', '8f6a42', r=0, rough=.5); quad(b, .02, .175, .118, .188, -.1712, c='cfd6da'); quad(b, .135, .165, .130, .176, -.1718, c='3a4046'); [quad(b, .032, .032 + L_, z, z + .006, -.1718, c='69727a') for z, L_ in ((.135, .07), (.150, .05), (.165, .08))]
    heap(b, (5.50, 7.24, zf), .32, .24, .15, 1.0, seed=8, mat='newsprint', us=1.6); flatq(b, 5.66, 6.12, 6.76, 7.10, zf + .014, c='6d4c37', a=-24, n=5, bump=.012)
    flop(b, (4.84, 7.27, zf), .60, .25, .055, 'cfca9f', a=28, seed=51, s=.22, crease=.45, k=9, nu=31, col=lambda U, V: np.where((np.hypot((U - .34) * 1.0, V * .55) < .20)[..., None], np.array([.62, .42, .33]), 1.0) * np.where((np.abs(U + .05) < .025)[..., None], .62, 1.0)); flop(b, (4.99, 7.38, zf + .02), .20, .22, .09, '6f7672', a=28, seed=52); crumple(b, (4.86, 7.03, zf), .17, .15, .12, 'b8c6cd', seed=4)
    # the big heap: dusty sheet, green and yellow plastic, dark clothes, ochre sack, long grey cloth
    flop(b, (5.42, 6.62, zf), 1.04, .82, .36, '6f675b', 'cloth', a=22, seed=11, s=.20, crease=.80, nu=41, nv=31, k=2.4); flop(b, (5.60, 6.40, zf + .12),   .52, .46, .18, '857a6a', 'cloth', a=60, seed=12, s=.2, nu=27, nv=23); crumple(b, (5.58, 6.50, zf + .30), .11, .09, .06, 'c3c8c6', seed=5); crumple(b, (5.51, 6.55, zf + .29), .08, .07, .04, '8a5a40', seed=6)
    flop(b, (4.70, 6.80, zf), .42, .40, .16, '1e4d41', a=20, seed=56, s=.13, crease=.7); flop(b, (4.93, 6.86, zf + .02), .30, .22, .14, '8f4a20', a=-20, seed=57, mat='cloth'); flop(b, (5.08, 6.74, zf + .06), .32, .24, .15, 'b7a22c', a=35, seed=58, s=.11, crease=.7)
    heap(b, (4.86, 6.42, zf), .92, .64, .25, '1c1920', seed=41, a=15); heap(b, (5.20, 6.26, zf + .06), .56, .42, .24, '17151b', seed=42); flop(b, (4.50, 6.62, zf), .26, .22, .09, '9b968a', seed=59, s=.1); flop(b, (4.46, 6.24, zf + .03), .44, .36, .15, 'b3a22f', a=-24, seed=60, s=.13, crease=.7)
    flop(b, (4.40, 5.88, zf), .46, .86, .15, '85682f', a=-26, seed=63, s=.24, crease=.5, nu=23, nv=33, k=5); flop(b, (4.84, 5.96, zf), .34, .98, .08, '5b544c', 'hessian', a=-52, seed=61, s=.2, nu=17, nv=35, k=5); flop(b, (4.18, 6.64, zf), .26, .22, .045, '74726a', seed=62, s=.1)
    for x, y in ((4.33, 6.52), (4.42, 6.57)): spin(b, (x, y, zf), [(0, .004), (.026, .004), (.030, .0), (.034, .006), (.034, .030), (.029, .032), (.028, .010)], 'plastic', '6f716b', seg=14)


def post_near(b):
    """bags and clothes on the post at the end of the white wall"""
    with b.at((5.86, 7.96, 0), a=-61):
        hood(b, (-.02, -.015, 2.31), .33, .46, 'ced8b8', seed=1); pbag(b, (.15, -.04, 1.90), .24, .31, '121a28', 2, crush=.011); quad(b, .125, .165, 1.71, 1.75, -.172, c='b4bfc6'); hang(b, .185, 1.66, .20, .66, '24544b', y=-.01, seed=3, folds=1.7, amp=.020, top=.8, hook=False, flare=1.0); hang(b, .115, 1.42, .15, .62, '8f231f', y=-.04, seed=6, folds=1.4, amp=.018, top=.6, hook=False, flare=1.15); hang(b, .235, 1.30, .10, .21, 'c5a51d', y=-.07, seed=8, folds=1.2, amp=.014, top=.7, hook=False)
        stripe(b, (.30, -.03, 1.22), .20, .44, 0, ('8c1f22', 'c9c3b6', '1d2440', 'a32a28', 'c9c3b6', '1d2440'), 2); soft(b, 'bagH3', (.03, -.045, 1.17), (.15, .14, .40), mat='hessian', c='a08e6d', lv=0, crush=.007); b.ball((.085, -.085, 1.50), .045, 'plain', '2a1d16', seg=12, rows=8, sq=(.62, .22, 1.7)); b.rod((.085, -.085, 1.56), (.09, -.05, 1.72), .006, 'plain', '2a1d16', seg=5)
        [b.rod((x, -.03, z), (x + .01, -.085, z + .015), .0028, 'steel', '4a453d', seg=4) for x, z in ((-.02, 2.28), (.15, 1.93), (.20, 1.64), (.03, 1.19))]


def low(b):
    """under the tin roof: grain bin, cabinet with the red bundle, bed frame, fan guards"""
    zf = ZF
    with b.at((6.15, 8.55, zf)):                                                         # sheet-metal bin
        for o, u, w in (((0, 0, 0), (1, 0, 0), .80), ((0, .43, 0), (0, -1, 0), .43), ((.80, 0, 0), (0, 1, 0), .43)): b.face(o, u, (0, 0, 1), w, 1.17, 'metalpaint', '565b5c', rel=.010, g=.13, dens=24, shade=grime(.5, .45, var=.16, seed=w * 9), rough=.8)
        b.box((-.012, -.014, 1.16), (.812, .43, 1.25), 'metalpaint', '2d2f2f', r=.006, skip='z'); b.box((-.004, -.006, .735), (.804, .43, .752), 'metalpaint', '4a4f50', r=.002, skip='zZ'); [b.box((x, -.010, .82), (x + .05, 0, .87), 'steel', '5b5e5c', r=.002) for x in (.18, .56)]; b.cbox((0, 0, 0), (.80, .45, 1.25))
        heap(b, (.42, .20, 1.25), .62, .36, .14, '25262a', seed=63); heap(b, (.70, .10, 1.24), .26, .22, .09, '4c4a48', seed=64)
    b.patch(np.array([[(5.99, 8.80, zf + .02), (6.10, 8.62, zf + .02)], [(5.97, 8.82, zf + 1.05), (6.09, 8.64, zf + 1.02)]]), 'plastic', '5f7080', grp='ds')
    carton(b, (6.22, 8.40, zf), .21, .17, .28, a=-24, c='28475c', tape=False)
    with b.at((6.22, 8.40, zf), a=-24): quad(b, -.10, .10, .015, .11, -.0862, c='8a7626'); quad(b, -.085, .02, .15, .25, -.0862, c='8f918e'); blob(b, [(-.07, -.0875, .15), (-.01, -.0875, .14), (.03, -.0875, .17), (.02, -.0875, .21), (-.03, -.0875, .225), (-.075, -.0875, .20)], (0, -1, 0), flag=2, mul=1.1); blob(b, [(.045, -.0875, .11), (.085, -.0875, .12), (.08, -.0875, .15), (.05, -.0875, .145)], (0, -1, 0), flag=2, mul=.8)
    b.box((6.36, 8.24, zf), (6.72, 8.46, zf + .07), 'plain', '5b4433', r=.004); heap(b, (6.02, 8.30, zf), .30, .26, .10, '6a4a38', seed=65); heap(b, (6.30, 8.05, zf), .34, .28, .11, '3d3632', seed=66)
    umbrella(b, (7.12, 7.80, zf + .13), a=-62, R=rx(.35), L=.20, r=.25); heap(b, (7.42, 8.06, zf), .40, .34, .14, '5a4a3a', seed=67); heap(b, (6.86, 7.74, zf), .34, .24, .09, '7d2a22', seed=68)
    spin(b, (6.48, 7.60, zf), [(0, .012), (.15, .012), (.19, .03), (.235, .080), (.250, .086), (.250, .080), (.20, .022), (.16, 0), (0, 0)], 'metalpaint', '33312e', seg=26); b.tube([(6.13, 7.86, zf + .02), (6.18, 7.74, zf + .22), (6.27, 7.58, zf + .12), (6.30, 7.44, zf + .02)], .006, 'steel', '2f2c29', seg=5)
    crate(b, (6.66, 7.03, zf), a=-78, w=.42, d=.30, h=.17, c='6e1a1c')
    with b.at((6.66, 7.03, zf + .165), a=-78): [b.box(p, q, 'oldwood', '4a2a20', r=.003) for p, q in (((-.21, -.15, 0), (.21, .15, .012)), ((-.21, -.15, 0), (.21, -.136, .17)), ((-.21, .136, 0), (.21, .15, .17)), ((-.21, -.15, 0), (-.196, .15, .17)), ((.196, -.15, 0), (.21, .15, .17)))]; heap(b, (0, 0, .06), .36, .25, .12, '6a5a4a', seed=69); heap(b, (.08, -.02, .10), .16, .14, .08, 'a89b86', seed=70, mat='plastic'); b.rod((-.12, -.06, .10), (.10, .05, .19), .007, 'steel', '5d5a54', seg=5)
    soft(b, 'bagK0', (6.36, 6.54, zf), (.40, .36, .44), a=-60, c='a59c86', lv=0, crush=.022, cr=.15, fine=True, seed=8); heap(b, (6.70, 6.62, zf), .36, .28, .12, '4a2f28', seed=71); heap(b, (6.98, 6.72, zf), .34, .30, .13, '2c2726', seed=72)
    # white cabinet, on it a drawer full of red clothes, straw towards the window
    with b.at((7.32, 7.13, zf), a=-90):                                                   # local x runs along the front to the right, -y into the room
        W, D, H = .71, .56, .66; b.box((0, 0, 0), (W, D, H), 'metalpaint', 'd6dcdf', r=.010, dens=30); b.cbox((0, 0, 0), (W, D, H)); b.box((.02, -.004, .02), (W - .02, 0, H - .03), 'metalpaint', 'dde2e4', r=.003, skip='Y'); b.box((W - .10, -.012, .34), (W - .06, -.004, .40), 'steel', '8d9094', r=.002)
        b.box((.02, .02, H), (.17, .12, H + .075), 'plain', 'c4ad3a', r=.003); quad(b, .10, .168, H + .01, H + .066, .0190, c='3f97a5'); quad(b, .03, .09, H + .02, H + .055, .0190, c='d9d3ae')
        [b.box(p, q, 'oldwood', '5a2f20', r=.003) for p, q in (((.10, .02, H + .08), (.68, .034, H + .215)), ((.10, .02, H + .08), (.114, .46, H + .215)), ((.666, .02, H + .08), (.68, .46, H + .215)), ((.10, .02, H + .08), (.68, .46, H + .094)))]; b.box((.16, .06, H), (.64, .44, H + .08), 'plain', '2a201b', r=.003)
        pile(b, (.39, .24, H + .10), .58, .42, .27, ['7e3325', '95392a', '57231d', '8a3a2c', '6b241d', '7a4a3a'], 1); [wad(b, (x_, y_, H + z_), w_, d_, h_, c_, k_, 50 * k_) for k_, (x_, y_, z_, w_, d_, h_, c_) in enumerate(((.24, .20, .22, .28, .26, .17, '8c3526'), (.44, .16, .20, .26, .22, .16, '6b241d'), (.36, .32, .24, .30, .22, .16, '94402c'), (.56, .28, .20, .22, .24, .14, '5a2a22')))]; soft(b, 'drape2', (.30, -.004, H + .24), (.26, 0, .20), mat='cloth', c='7e3325'); [b.tube([(x, .03, H + .22), (x + .02, -.004, H + .20), (x + .05, -.010, H + .13 - .03 * k), (x + .10, -.006, H + .17), (x + .13, .05, H + .26)], .009, 'cloth', c, seg=5) for k, (x, c) in enumerate(((.10, '8a2f22'), (.19, '6b241d'), (.29, '94402c')))]
        hay(b, (.60, .22, H + .33), .26, .30, .10, n=46, c=(1.75, 1.72, 1.62), seed=4, size=(.12, .26)); hay(b, (.66, .10, H + .30), .16, .20, .08, n=30, c=(1.95, 1.9, 1.75), seed=9, size=(.12, .28))
        soft(b, 'drape2', (.50, -.008, H + .10), (.28, 0, .30), mat='cloth', c='7d7078'); b.tube([(.50, -.03, H - .18), (.49, -.032, H - .27), (.52, -.034, H - .33), (.56, -.032, H - .28), (.545, -.028, H - .18)], .006, 'cloth', '7d7078', seg=5); wire(b, (.62, -.006, H + .02), (.60, -.008, .02), .0, .0030, '1d1c1b', n=12, wig=.03, seed=4)
    # bed frame on end against the orange wall, two fan guards, a pink and white bag
    with b.at((8.60, 8.40, zf), a=-90), b.at((0, 0, 0), R=rx(math.radians(4))):
        c = '3a332d'; [b.rod((-.485, -.02, z), (.485, -.02, z), .010 if z in (1.60, .06) else .006, 'metalpaint', c, seg=6) for z in np.linspace(.06, 1.60, 11)]; [b.rod((x, -.02, 0), (x, -.02, h_), r_, 'metalpaint', c, seg=8) for x, h_, r_ in ((-.485, 1.60, .011), (.10, 1.60, .005), (.485, 1.68, .017))]; [b.ball((x, -.02, z), .020, 'metalpaint', c, seg=8, rows=5) for x, z in ((.485, 1.69), (-.485, 1.61))]
    wireguard(b, (8.54, 7.90, 1.46), .29, .07, a=-90, R=rx(math.radians(5))); wireguard(b, (8.52, 8.00, .66), .29, .07, a=-90, R=rx(math.radians(9)), c='55524c'); b.cbox((8.40, 7.55, zf), (8.65, 8.95, zf + 1.6))
    with b.at((8.50, 7.86, 1.80), a=-90): soft(b, 'bagH0', (0, -.05, 0), (.30, .18, .66), c='d8bdb4', lv=0, crush=.012, seed=4, mul=lambda P: np.where((ridge(P * [1, 1, .6], .22, 9) + np.clip(-P[:, 2] - .30, 0, .3) * 3 > .55)[:, None], np.array([.62, .16, .12]), 1.0)); b.rod((0, 0, .03), (0, -.05, .02), .003, 'steel', '4a453d', seg=4)
    model(b, 'spade', (7.86, 7.66, zf), a=-60, R=rx(math.radians(-14)), sc=.86); [bottle(b, (x, y, zf), r_, h_, c_, seg=10) for x, y, r_, h_, c_ in ((8.16, 7.50, .045, .27, '1c2420'), (8.05, 7.42, .04, .24, '2b1d14'), (8.24, 7.38, .038, .25, '1a1c1a'), (7.98, 7.56, .036, .20, '3a3f3c'))]
    for k, (x, y, w, d, h, c, m_) in enumerate(((8.10, 7.90, .56, .50, .20, '2f2b2a', 'cloth'), (8.28, 7.20, .52, .44, .30, '3c3431', 'cloth'), (8.36, 6.80, .44, .46, .36, '564a40', 'hessian'), (7.70, 7.42, .44, .30, .11, '6d5645', 'cloth'), (7.62, 8.36, .60, .44, .16, '39322e', 'cloth'), (7.20, 8.62, .52, .40, .24, '443a33', 'hessian'), (7.98, 8.64, .60, .44, .26, '2c2a2d', 'cloth'))): heap(b, (x, y, zf), w, d, h, c, seed=k + 80, mat=m_)
    b.box((8.42, 6.46, zf), (8.62, 6.60, zf + 1.05), 'oldwood', '5b4433', r=.006); plank(b, (8.40, 6.48, zf), (8.58, 6.44, 1.95), .09, .02, '4d3b2e')


def post_far(b):
    """post by the lane door, bags on the white wall, dark coat, blue crate"""
    zf = ZF
    with b.at((5.63, 5.94, 0), a=-74):
        pbag(b, (0, -.04, 2.10), .27, .40, 'dbd8cf', 15, crush=.008, fine=True, mul=lambda P: np.where(((np.abs(P[:, 0] - .012) < .046) & (P[:, 2] < -.05) & (P[:, 2] > -.365))[:, None], np.array([.62, .035, .05]), 1.0))
    for k, (y, z, w, L, c, r_) in enumerate(((6.35, 1.97, .20, .30, 'b3b8b2', 0), (6.26, 1.62, .25, .34, 'c6cac5', 1), (6.07, 1.76, .24, .38, 'c2c7c3', 0), (6.17, 1.99, .19, .27, 'a9afa9', 0))):
        with b.at((5.895, y, z), a=-90):
            pbag(b, (0, -.012, 0), w, L, c, k + 30, a=(0, 7, -8, 4)[k], d=.42, crush=.019, cr=.11, fine=True, mul=None if not r_ else lambda P: np.where(((np.hypot(P[:, 0] + .01, (P[:, 2] + .20) * .8) < .055) & (np.hypot(P[:, 0] + .01, (P[:, 2] + .20) * .8) > .026))[:, None], np.array([.70, .20, .22]), 1.0)); b.rod((0, 0, .05), (0, -.03, .07), .0028, 'steel', '4a453d', seg=4)
    b.tube([(5.888, 6.38, 1.94), (5.870, 6.37, 1.97), (5.868, 6.30, 1.985), (5.870, 6.22, 1.95), (5.880, 6.19, 1.92)], .0028, 'steel', '2b2825', seg=4, cap=False)
    soft(b, 'bagK3', (5.52, 6.10, zf), (.46, .42, .68), a=35, mat='cloth', c='1c161a', lv=0); b.patch(np.array([[(5.40, 6.16, zf + .57), (5.46, 6.20, zf + .65)], [(5.36, 6.11, zf + .60), (5.44, 6.14, zf + .69)], [(5.38, 6.05, zf + .58), (5.44, 6.08, zf + .65)]]), 'plain', '6d4a3b', grp='ds'); flop(b, (5.40, 5.90, zf), .42, .40, .44, '283524', 'cloth', a=30, seed=87, s=.2, crease=.6, k=2.2); heap(b, (5.34, 5.86, zf), .44, .36, .20, '262f22', seed=88)
    crate(b, (5.07, 5.74, zf), a=73, w=.56, d=.36, h=.27, c='10182e'); soft(b, 'bagK3', (5.10, 5.82, zf + .02), (.36, .30, .47), a=-40, c='bcc5bc', lv=0, crush=.022, fine=True, seed=7); heap(b, (5.04, 5.62, zf + .03), .30, .26, .16, '8d9790', seed=89, mat='plastic'); b.cbox((4.92, 5.50, zf), (5.24, 5.98, zf + .27))


def front(b):
    """below the window: white drum with a crate and a blue tub on it, sacks, printed sack turned to the room"""
    zf = ZF; prof = [(0, 0), (.225, 0), (.238, .015)]; h = .02
    while h < .84: r_ = .240 + .022 * math.sin(math.pi * min(h / .84, 1)) + (.012 if .27 < h < .31 or .55 < h < .59 else 0); prof += [(r_, h), (r_ + .0035, h + .008), (r_, h + .016)]; h += .030
    prof += [(.222, .845), (.212, .860), (0, .860)]; spin(b, (4.55, 4.51, zf), prof, 'plastic', 'b3b0a2', seg=28, rough=1.1); b.cbox((4.32, 4.29, zf), (4.78, 4.73, zf + .86))
    with b.at((4.545, 4.53, zf + .862), a=5): c = '37302b'; [b.box(p, q, 'oldwood', c, r=.003) for p, q in (((-.295, -.17, 0), (.295, .17, .016)), ((-.295, .154, 0), (.295, .17, .175)), ((-.295, -.17, 0), (.295, -.154, .175)), ((-.295, -.17, 0), (-.279, .17, .175)), ((.279, -.17, 0), (.295, .17, .175)))]; b.box((-.292, .1705, .082), (.292, .1720, .090), 'plain', '0e0c0a', r=0); b.box((-.25, -.14, .016), (.25, .14, .15), 'plain', '1b1613', r=.004); b.box((-.300, -.175, .175), (.300, .175, .190), 'oldwood', '4a423b', r=.003)
    with b.at((4.455, 4.54, zf + 1.054), a=6): W, D, H = .245, .165, .145; q = .035; b.box((-W, -D, 0), (W, D, .022), 'plastic', '163055', r=.010); b.box((-W + q * .4, -D + q * .4, .02), (W - q * .4, D - q * .4, H), 'plastic', '1b3c6b', r=.022); [b.box((-W + .05 + .11 * k, D - q * .4, .03), (-W + .062 + .11 * k, D - q * .4 + .006, H - .02), 'plastic', '1b3c6b', r=.002) for k in range(4)]
    # sacks: the printed one stands in front, gunny and plastic sheets lie over the others
    printsack(b, (4.00, 5.06, zf), .56, .46, .93, a=168, c='a4897c', c2='7d1f48', seed=4); b.cbox((3.76, 4.86, zf), (4.24, 5.26, zf + .93)); flop(b, (3.98, 5.02, zf + .80), .62, .50, .24, '8d7d6d', 'hessian', a=-10, seed=90, s=.2, crease=.6); soft(b, 'bagK1', (3.60, 5.00, zf), (.56, .54, .96), a=30, mat='hessian', c='564c42', lv=0, crush=.017); b.cbox((3.36, 4.80, zf), (3.80, 5.24, zf + .95))
    flop(b, (3.72, 4.86, zf + .86), .56, .44, .20, '26302a', a=20, seed=91, s=.18, crease=.7); flop(b, (3.58, 4.74, zf + .90), .44, .38, .28, '7f927c', a=-15, seed=92, s=.13, crease=.7); flop(b, (3.86, 4.74, zf + .80), .34, .30, .20, '1b1d1c', 'cloth', a=30, seed=93); soft(b, 'bagK0', (3.62, 4.52, zf), (.50, .48, .84), a=10, mat='hessian', c='6c5d4e', lv=0, crush=.011); flop(b, (3.62, 4.50, zf + .72), .46, .42, .22, '4b5a4c', a=40, seed=94, s=.15)
    soft(b, 'bagK2', (4.92, 5.10, zf), (.36, .32, .31), a=15, mat='poly', c='1d3a3e', lv=0, crush=.011, seed=9); b.box((4.985, 5.245, zf + .10), (5.045, 5.258, zf + .125), 'plain', 'a8272a', r=.002); b.box((4.985, 5.245, zf + .125), (5.045, 5.258, zf + .150), 'plain', 'cfcac0', r=.002); heap(b, (5.02, 4.90, zf), .34, .30, .12, '211e1c', seed=95)
    # tools by the lane door
    b.bar((5.66, 4.36, zf), (5.72, 4.20, zf + .90), .055, .022, 'oldwood', '16110e', up=(1, 0, 0), r=.004); b.rod((5.54, 4.24, zf), (5.60, 4.17, 2.02), .017, 'bark2', '5d5144', seg=8); b.rod((5.46, 4.28, zf), (5.49, 4.17, 1.62), .013, 'bark2', '4b4035', seg=7); b.bar((5.56, 4.40, zf), (5.70, 4.24, zf + .52), .10, .012, 'metalpaint', '1f1b18', up=(1, .4, 0), r=.003); heap(b, (5.44, 4.34, zf), .30, .24, .16, '1e1b19', seed=96)
    b.tube([(5.10, 4.42, zf + .02), (5.04, 4.36, zf + .24), (5.05, 4.30, zf + .44), (5.12, 4.25, zf + .30), (5.16, 4.30, zf + .03)], .008, 'plastic', '6b5a24', seg=6)


def litter(b):
    zf = ZF; stonepile(b, 26, (3.45, 5.7, 4.3, 8.3), (.008, .030), zf, 3, .85); stonepile(b, 14, (5.95, 8.4, 6.5, 8.6), (.008, .028), zf, 5, .8); twigs(b, 26, (3.5, 5.6, 4.4, 8.3), (.05, .32), zf, 6, '5d4d3b', .0032); twigs(b, 16, (6.0, 8.2, 6.6, 8.4), (.05, .28), zf, 7, '5a4a39', .003)
    q = np.random.default_rng(3)
    for k in range(20):                                                                    # scraps of paper, foil and bark trodden into the earth
        x, y = q.uniform(3.6, 5.7), q.uniform(4.6, 8.2); s = q.uniform(.012, .045); flatq(b, x - s, x + s, y - s * q.uniform(.3, .9), y + s * q.uniform(.3, .9), zf + .006 + .004 * q.random(), c=('6f6a5e', '5d4c3b', '7f7d73', '3f3329', '633026', '46543f')[q.integers(6)], a=q.uniform(0, 180), n=3, bump=.006, seed=k)


def cobra(b, p, a=0, s=1.0):
    """small spectacled cobra, coiled, its head up and the hood spread; looks along local -y. A mesh of its own, so that the last bake still fits everything else"""
    h = lambda c: np.array(hexc(c)); n0, n1 = 90, 74; t = np.linspace(0, 1, n0); an = -math.pi / 2 - 2 * math.pi * 2.35 * (1 - t); q = .101 - .062 * t ** 1.1
    coil = np.stack([q * np.cos(an), q * np.sin(an), .012 + .020 * np.clip((t - .45) / .55, 0, 1) ** 1.5 + .0015 * np.sin(an * 3)], 1)
    key = np.array([coil[-1], (.016, -.030, .040), (.017, -.012, .062), (.006, .006, .092), (0, .008, .125), (0, .003, .158), (0, -.006, .184), (0, -.019, .1985), (0, -.036, .2005), (0, -.053, .1950)]); k = np.linspace(0, len(key) - 1, n1); i = np.clip(k.astype(int), 0, len(key) - 2); f = (k - i)[:, None]; K = np.concatenate([[coil[-6]], key, [2 * key[-1] - key[-2]]]); A, B_, C_, D_ = K[i], K[i + 1], K[i + 2], K[i + 3]
    neck = .5 * (2 * B_ + (C_ - A) * f + (2 * A - 5 * B_ + 4 * C_ - D_) * f ** 2 + (3 * B_ - A - 3 * C_ + D_) * f ** 3); P0 = np.concatenate([coil[:-1], neck]); m = len(P0); v = np.concatenate([np.full(n0 - 1, -1.), k])          # v: place along the raised part, in key points
    T = np.gradient(P0, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.zeros((m, 3)); W[-1] = (1, 0, 0)
    for j in range(m - 2, -1, -1): w = W[j + 1] - T[j] * (W[j + 1] @ T[j]); W[j] = w / np.linalg.norm(w)
    D = np.cross(T, W); L = np.linspace(0, 1, n0 - 1); r = np.concatenate([.0022 + .0113 * np.clip(L / .42, 0, 1) ** .8, np.full(n1, .0135)]); up = v >= 0; x = np.clip(v, 0, 9)
    wd = np.where(up, np.interp(x, [0, 2, 3, 3.6, 4.2, 5, 5.6, 6.2, 6.8, 7.4, 8, 8.6, 9], [.0135, .0122, .0150, .0225, .0300, .0320, .0275, .0180, .0112, .0118, .0112, .0080, .0030]), r); dp = np.where(up, np.interp(x, [0, 2, 3, 4.2, 5, 6, 6.8, 7.4, 8, 8.6, 9], [.0135, .0118, .0095, .0062, .0058, .0070, .0088, .0092, .0082, .0058, .0022]), r)
    g = np.linspace(0, 2 * np.pi, 33); cs, sn = np.cos(g), np.sin(g); bend = np.where(up, np.clip((wd - .014) * .55, 0, 1), 0)
    P = P0[:, None] + (wd[:, None] * cs)[..., None] * W[:, None] + (dp[:, None] * sn - bend[:, None] * cs ** 2)[..., None] * D[:, None]                                     # the rims of the hood reach forward
    back, side, belly, dark, pale = h('54432f'), h('443627'), h('978767'), h('1c1510'), h('b3a583'); mix = lambda c, e, w: c * (1 - w[..., None]) + e * w[..., None]; st = lambda a_, b_, q_: np.clip((q_ - a_) / (b_ - a_), 0, 1); V_, S = np.broadcast_to(v[:, None], P.shape[:2]), np.broadcast_to(sn, P.shape[:2])
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))])[:, None]; col = mix(np.broadcast_to(back, P.shape), side, .5 + .5 * np.sin(g * 2 + 1)[None] * np.ones((m, 1))); col = mix(col, h('6b593f'), .55 * st(.55, .95, np.sin(ln / .021 * 2 * np.pi)) * (V_ < 3)); col = mix(col, belly, st(.05, -.35, S) * st(.6, 2.4, V_))
    for c_, w_ in ((3.15, .20), (3.85, .26)): col = mix(col, dark, .85 * st(-.10, -.40, S) * st(w_, w_ * .5, abs(V_ - c_)))                                                    # two dark bands across the throat
    X = wd[:, None] * cs; e1 = np.hypot(abs(X) - .0125, (V_ - 5.0) * .030); u_ = np.where(V_ < 5, abs(np.hypot(X / .0125, (V_ - 4.75) / .62) - 1) * .0125, 1); on = st(.10, .35, S) * (V_ > 3); col = mix(col, pale, on * np.maximum(st(.0082, .0060, e1), st(.0030, .0016, u_))); col = mix(col, dark, on * st(.0050, .0034, e1))           # the spectacles on the back of the hood
    col = col * (1 - .10 * (st(.0, 1.0, np.sin(ln / .0046 * 2 * np.pi) * np.sin(g * 8)[None])))[..., None]; lo = np.clip(.50 + .50 * st(.0, .030, P[..., 2]), 0, 1)
    with b.ctx(chunk='#Z', warpf=None, grp='vl'), b.at(p, a=a, sc=s):
        b.patch(P, 'woven', col, uv=np.stack([np.broadcast_to(g / (2 * np.pi) * .26, P.shape[:2]), np.broadcast_to(ln * 3, P.shape[:2])], -1), wrapu=True, rough=.42, mul=np.repeat(lo[..., None], 3, -1))
        for sx in (-1, 1): b.ball((sx * .0094, -.0385, .2030), .0024, 'plastic', '080605', seg=10, rows=7, rough=.12); b.tube([(sx * .0004, -.0535, .1938), (sx * .0006, -.0610, .1905), (sx * .0036, -.0685, .1880)], [.0007, .0006, .0003], 'plain', '6d1a1c', seg=5, cap=False)


def store(b):
    """everything in here has years of dust on it: colours lose a third of their strength"""
    t = b.tint; b.tint = lambda mat, c, n: (lambda C: (C * .64 + (C @ np.array([.21, .72, .07]))[:, None] * np.array([.40, .365, .325])) * .84)(t(mat, c, n))
    try:
        from back import squeeze
        with b.ctx(room='store', grp='vl', warpf=squeeze): doorway(b); middle(b); post_near(b); low(b); post_far(b); front(b); litter(b)
    finally: del b.tint
    with b.ctx(room='store'): cobra(b, (7.695, 6.605, ZF), a=172)
