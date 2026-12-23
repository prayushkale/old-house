"""What stands and lies in the purple room, each thing where the walkthrough video shows it. x, y in house metres, heights from the floor at .30."""
from props import *
from garden import litter

ZF = .30


def holed(b, W, x0, H, cx, cz, r, mat, c, mul, z0=0.0, y=0.0, n=88, rows=13, us=1.0):
    """upright panel in the x-z plane with one round opening; the texture lies flat on it"""
    cr = [math.atan2(v - cz, u - cx) for u, v in ((x0, z0), (x0 + W, z0), (x0 + W, z0 + H), (x0, z0 + H))]; th = np.sort(np.r_[np.linspace(-np.pi, np.pi, n, endpoint=False), cr]); th = np.r_[th, th[0] + 2 * np.pi]; C, S = np.cos(th), np.sin(th)
    k = np.minimum(np.where(C > 0, x0 + W - cx, cx - x0) / np.maximum(abs(C), 1e-6), np.where(S > 0, z0 + H - cz, cz - z0) / np.maximum(abs(S), 1e-6)); t = np.linspace(0, 1, rows)[:, None]; R = k + (r - k) * t; X_, Z_ = cx + R * C, cz + R * S; P = np.stack([X_, np.full(X_.shape, y), Z_], -1)
    b.patch(P, mat, c, uv=np.stack([X_, -Z_], -1) / M[mat]['tile'] * us, mul=mul(X_, Z_, P), grp='vl')


def cooler(b, p, a, w=.62, d=.50, zf=.91, zt=.77):
    """old desert cooler: sheet body rusting from the floor up, wire guard in front of the fan, straw pads, the lid slid into the open top"""
    c = '4b433d'; z0 = .07; r = .195; cx, cz = -.012, .55; rust = np.array([.50, .78, .88])
    def tone(x, z, P):
        lo = np.exp(-np.clip(z - z0, 0, 9) / .15); e = np.minimum(np.minimum(x + w / 2, w / 2 - x), z - z0); q = np.stack([x, 0 * x, z], -1); k = np.clip(.72 * lo + .38 * np.exp(-np.clip(e, 0, 9) / .018) + .10 * wob(q, .25, 5), 0, 1)[..., None]; return np.clip((1 - k * rust) * (.90 + .10 * np.clip(z / zf, 0, 1))[..., None], .08, 1.3)
    def specks(n, seed, mats, lo, size, inside=None):                                     # flaked paint: small irregular spots, crowding towards the foot and the edges
        r_ = np.random.default_rng(seed)
        for i in range(n):
            for _ in range(20):
                x, z = r_.uniform(-w / 2 + .012, w / 2 - .012), z0 + .01 + (zf - z0 - .03) * r_.random() ** lo
                if math.hypot(x - cx, z - cz) > r + .03: break
            if r_.random() < .35: x = -w / 2 + .012 + .05 * r_.random() ** 2
            s = r_.uniform(*size) * (1.35 - .6 * (z - z0) / (zf - z0)); t = np.linspace(0, 2 * np.pi, 9)[:-1] + r_.random(); rr = s * r_.uniform(.45, 1.25, 8); m, c_ = mats[i % len(mats)]; blob(b, np.stack([np.clip(x + rr * np.cos(t), -w / 2 + .003, w / 2 - .003), np.full(8, y0 - .0008), np.maximum(z + rr * np.sin(t) * r_.uniform(.5, 1.5), z0 + .002)], 1), (0, -1, 0), m, c_, None)
    with b.at(p, a=a), b.ctx(room='purple', grp='vl'):
        y0 = -d / 2; holed(b, w, -w / 2, zf - z0, cx, cz, r, 'metalpaint', c, tone, z0, y0); specks(90, 3, (('metalpaint', '3a2a22'), ('rust', (.34, .28, .25)), ('metalpaint', '46332a')), 2.4, (.004, .017)); specks(46, 8, (('metalpaint', '6d665c'), ('metalpaint', '5d564d'), ('metalpaint', '79736a')), 3.0, (.003, .010))
        for x in (-w / 2, w / 2): b.bar((x, y0 + .006, z0), (x, y0 + .006, zf), .012, .010, 'metalpaint', '5c4a40', r=.002)
        b.box((-w / 2 - .003, y0 - .003, zf - .012), (w / 2 + .003, y0 + .022, zf + .003), 'metalpaint', '94796a', r=.003); b.box((-w / 2, y0 + .003, zt - .05), (w / 2, y0 + .008, zf - .01), 'metalpaint', '4b4038', r=0)
        th = np.linspace(0, 2 * np.pi, 41); ring = lambda rr, y: np.stack([cx + rr * np.cos(th), np.full(41, y), cz + rr * np.sin(th)], 1)
        b.patch(np.stack([ring(r, y0), ring(r, y0 + .085)]), 'metalpaint', '2f2723', mul=np.array([1.0, .35])[:, None, None] * np.ones((2, 41, 3))); b.patch(np.stack([ring(r, y0 + .085), ring(.01, y0 + .085)]), 'metalpaint', '0f0d0c')
        for k in range(5):                                                                 # broad pressed blades, dust on the ones that catch the light
            f0 = k * 2 * math.pi / 5 + 1.95; s = np.linspace(.03, .178, 6)[:, None]; g = np.linspace(-.46, .46, 7)[None]; half = np.clip(.55 + 3.2 * (s - .03), .55, 1.0); f = f0 + g * half * (1 - .25 * np.clip((s - .15) / .03, 0, 1)); P = np.stack([cx + s * np.cos(f), y0 + .045 + .028 * g * half, cz + s * np.sin(f)], -1)
            b.patch(P, 'metalpaint', '554e46', grp='ds', mul=np.repeat((np.clip(.85 + .30 * math.sin(f0) + .25 * g, .55, 1.3) * np.ones(P.shape[:2]))[..., None], 3, -1))
        with b.at((cx, y0 + .042, cz), R=rx(math.pi / 2)): b.lathe([(0, .040), (.022, .036), (.032, .022), (.034, .0)][::-1], 'metalpaint', '4a443e', seg=14)
        n = 27
        for i in range(1, n):
            k = -r + 2 * r * i / n; e = math.sqrt(max(r * r - k * k, 0)); t = .0008
            for A, B_, s in (((cx + k, cz - e), (cx + k, cz + e), (t, 0)), ((cx - e, cz + k), (cx + e, cz + k), (0, -t))): A, B_, s = map(np.array, (A, B_, s)); y = y0 - .002; b.patch(np.array([[(A - s)[0], y, (A - s)[1]], [(A + s)[0], y, (A + s)[1]], [(B_ - s)[0], y, (B_ - s)[1]], [(B_ + s)[0], y, (B_ + s)[1]]]).reshape(2, 2, 3), 'plain', '3a3029', grp='vl', N=np.tile([0, -1., 0], (2, 2, 1)))
        b.tube([(cx + (r + .004) * math.cos(t), y0 - .003, cz + (r + .004) * math.sin(t)) for t in th], .0045, 'metalpaint', '5a463a', seg=5, closed=True)
        for sx in (-1, 1):                                                                 # side frames with the straw of the pads pressing out
            for y, e in ((-d / 2, .05), (d / 2 - .04, .04)): b.box((sx * w / 2 - (.012 if sx > 0 else 0), y, z0), (sx * w / 2 + (.012 if sx < 0 else 0), y + e, zt), 'metalpaint', '443b36', r=.002)
            for z, e in ((z0, .07), (zt - .04, .04)): b.box((sx * w / 2 - (.012 if sx > 0 else 0), -d / 2, z), (sx * w / 2 + (.012 if sx < 0 else 0), d / 2, z + e), 'metalpaint', '443b36', r=.002)
            Q, T_ = np.meshgrid(np.linspace(-d / 2 + .03, d / 2 - .03, 12), np.linspace(z0 + .05, zt - .02, 14)); q = np.stack([0 * Q + sx, Q, T_], -1); P = np.stack([sx * (w / 2 - .010 + .008 * wob(q, .05, 3)), Q, T_], -1); b.patch(P, 'litter', (.62, .47, .36), flip=sx < 0, uv=np.stack([Q, -T_], -1) / M['litter']['tile'] * 2.2, mul=np.repeat(np.clip(.8 + .35 * wob(q, .06, 7), .4, 1.3)[..., None], 3, -1))
            r_ = np.random.default_rng(3 + sx)
            for k in range(20): y, z = r_.uniform(-d / 2 + .05, d / 2 - .05), r_.uniform(.12, .66); v = r_.normal(0, .06, 2); s = np.linspace(0, 1, 4); b.tube(np.stack([sx * (w / 2 + .003 + .012 * np.sin(s * 3.1)), y + v[0] * s, z + (v[1] + .03) * s * 1.4], 1), .0016, 'plain', ('a07c50', '7d5a38', 'b9945f')[k % 3], seg=4, cap=False)
        b.box((-w / 2, d / 2 - .004, z0), (w / 2, d / 2, zt), 'metalpaint', '3f3733', r=0)
        for (x0, x1, y1, y2) in ((-w / 2, w / 2, d / 2 - .022, d / 2 + .002), (-w / 2 - .002, -w / 2 + .022, y0, d / 2), (w / 2 - .022, w / 2 + .002, y0, d / 2)): b.box((x0, y1, zt - .018), (x1, y2, zt + .004), 'metalpaint', '8c7466', r=.003)
        for (o, u, W) in (((-w / 2 + .012, d / 2 - .012, .30), X, w - .024), ((-w / 2 + .012, y0 + .02, .30), Y, d - .03), ((w / 2 - .012, d / 2 - .01, .30), -Y, d - .03), ((w / 2 - .012, y0 + .009, .30), -X, w - .024)):           # matted straw on the inner sides
            Q, T_ = np.meshgrid(np.linspace(0, W, 11), np.linspace(0, zt - .31, 8)); nn = np.cross(u, Z); P = np.array(o) + Q[..., None] * u + T_[..., None] * Z; P = P + ((.006 + .008 * wob(P, .06, 5)) * np.clip((zt - .31 - T_) / .05, .15, 1))[..., None] * nn; b.patch(P, 'litter', (.80, .68, .55), uv=np.stack([Q, -T_], -1) / M['litter']['tile'] * 2.0, mul=np.repeat(np.clip(.45 + .75 * T_ / (zt - .31), .3, 1.1)[..., None], 3, -1))
        hay(b, (-.03, .0, .30), w - .08, d - .08, .15, n=70, c=(.80, .66, .52), seed=5, size=(.07, .15))
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((sx * w / 2, sy * d / 2, 0), (sx * w / 2 - sx * .032, sy * d / 2 - sy * .032, z0 + .01), 'rust', (.62, .55, .52), r=.002)
        # two amber rocker switches in a brown surround
        for k, x in enumerate((.166, .214)): b.box((x - .021, y0 - .006, .815), (x + .021, y0, .885), 'metalpaint', '4a3426', r=.002); b.box((x - .014, y0 - .014, .824), (x + .014, y0 - .004, .876), 'plastic', ('a8783a', 'c39a55')[k], r=.004, rough=.6)
        # lid: a shallow tray, one corner propped on the back right, the opposite edge down in the straw
        T0, e1, e2 = np.array([.262, .196, .935]), np.array([-.758, .038, -.651]), np.array([.082, -.985, -.153]); e2 = e2 - e1 * (e1 @ e2); e2 /= np.linalg.norm(e2); L1, L2 = .50, .35
        with b.at(T0, R=np.stack([e1, e2, np.cross(e1, e2)], 1)):
            b.box((0, 0, -.003), (L1, L2, 0), 'metalpaint', 'b7a6ab', r=0)
            for q in (((0, 0, 0), (L1, .008, .028)), ((0, L2 - .008, 0), (L1, L2, .028)), ((0, 0, 0), (.008, L2, .028)), ((L1 - .008, 0, 0), (L1, L2, .028))): b.box(*q, 'metalpaint', 'a7969a', r=.002)
            spin(b, (.27, .20, 0), [(0, .056), (.010, .055), (.019, .048), (.022, .036), (.018, .024), (.012, .016), (.013, 0)][::-1], 'plastic', 'dfe3e0', seg=14)
            for x, y in ((.18, .17), (.13, .26)): b.tube([(x, y, 0), (x, y, .020)], .007, 'rust', (.8, .75, .72), seg=8); b.tube([(x, y, 0), (x, y, .007)], .013, 'metalpaint', '8a7f82', seg=6)
        b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, zf))


def tray(b, x0=-6.16, x1=-5.77, y0=7.63, y1=8.23, zt=.69):
    """the cooler's old water box standing open on the floor, leaves blown into it"""
    c, t = '3b332c', .005
    with b.ctx(grp='vl'):
        for q in (((x0, y0, ZF), (x0 + t, y1, zt)), ((x1 - t, y0, ZF), (x1, y1, zt)), ((x0, y0, ZF), (x1, y0 + t, zt)), ((x0, y1 - t, ZF), (x1, y1, zt))): b.box(*q, 'metalpaint', c, r=0)
        for q in (((x0 - .006, y0 - .006, zt - .014), (x0 + .016, y1 + .006, zt + .003)), ((x1 - .016, y0 - .006, zt - .014), (x1 + .006, y1 + .006, zt + .003)), ((x0 - .006, y0 - .006, zt - .014), (x1 + .006, y0 + .016, zt + .003)), ((x0 - .006, y1 - .016, zt - .014), (x1 + .006, y1 + .006, zt + .003))): b.box(*q, 'metalpaint', '967d5b', r=.003)
        b.face((x0 + t, y0 + t, ZF + .05), X, Y, x1 - x0 - 2 * t, y1 - y0 - 2 * t, 'dirt', '3a332b', rel=.012, g=.08, grp='vl')
    litter(b, 46, lambda r, n: (r.uniform(x0 + .06, x1 - .06, n), r.uniform(y0 + .06, y1 - .06, n)), 61, 'purple', L=(.07, .13), z=lambda x, y: ZF + .075 + .09 * np.abs(np.sin(x * 37 + y * 23)), lift=0); b.cbox((x0, y0, ZF), (x1, y1, zt))


def black_strip(b):
    """torn sheet of black plastic hanging out of the slit in the roof: matt outside to the left, the wet-looking inner side folded over to the right"""
    o = np.array([-6.15, 7.95, 0]); rt, to = np.array([.375, .927, 0]), np.array([.927, -.375, 0]); z = np.array([2.70, 2.63, 2.50, 2.35, 2.18, 2.0, 1.83, 1.65, 1.48, 1.38, 1.335]); lf = np.array([-.006, -.010, -.045, -.077, -.106, -.108, -.087, -.048, .020, .072, .120]); fo = np.array([.0, .0, -.006, -.010, .0, .028, .040, .058, .078, .112, .140]); rg = np.array([.008, .014, .030, .044, .058, .080, .100, .136, .168, .178, .176])
    zz = np.linspace(2.70, 1.335, 34); f = lambda v: np.interp(-zz, -z, v)
    def side(a, e, n, da, de, mat, c, m, seed, k=.35, **kw):
        s = np.linspace(0, 1, n)[None]; T_ = a[:, None] + (e - a)[:, None] * s; D = da + (de - da) * s + .020 * np.sin(np.pi * s) * np.clip((2.7 - zz) / .5, 0, 1)[:, None]; q = np.stack([T_, 0 * T_, np.broadcast_to(zz[:, None], T_.shape)], -1); D = D + .010 * wob(q, .10, seed) + .005 * wob(q, .04, seed + 1); P = o + T_[..., None] * rt + D[..., None] * to + zz[:, None, None] * Z; b.patch(P[::-1], mat, c, grp='ds', mul=np.repeat(np.clip(m + k * wob(q, .07, seed + 2), .3, 1.8)[::-1][..., None], 3, -1), **kw)
    side(f(lf), f(fo), 9, -.028, .022, 'cloth', '141416', 1.0, 3); side(f(fo), f(rg), 9, .022, -.012, 'plastic', '4c5563', 1.0, 8, rough=.55, k=.14)
    e = np.array([[.040, 1.445], [.075, 1.375], [.110, 1.345], [.145, 1.328], [.176, 1.330], [.186, 1.342]]); b.tube([o + rt * u + to * .012 + Z * v for u, v in e], .0085, 'plastic', '101012', seg=7)
    r = np.random.default_rng(5)
    for k in range(9): u = r.uniform(-.05, .15); v = np.interp(u, e[:, 0], e[:, 1], left=1.62); b.tube([o + rt * u + Z * v, o + rt * (u + r.normal(0, .012)) + Z * (v - r.uniform(.02, .06))], .0012, 'plain', '1a1918', seg=3, cap=False)
    for k in range(5): a = r.uniform(-.05, .06); b.tube([o + rt * a * .2 + Z * 2.66, o + rt * a + Z * 2.80 + to * r.normal(0, .02), o + rt * a * 1.5 + Z * 2.97 - to * .02], .0022, 'plastic', 'e9ebee', seg=4, cap=False)
    U, V = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, 1, 9)); q = np.stack([U * .5, V * .25, 0 * U], -1); g = ridge(q, .11, 4); P = np.stack([-6.14 - .20 * (1 - V) * (1 + .12 * np.sin(U * 6 + 1)) * (1 - .45 * U) + .010 * g, 8.00 + .50 * U + .02 * np.sin(V * 5) - .05 * (1 - V), 2.975 - (.235 - .03 * U) * (1 - V) ** .8 + .012 * g], -1)      # clear sheet, gone white and creased, stuck under the slit: the sky shines through its edge
    mk = np.ones((8, 16), bool); mk[2:4, 3:5] = mk[4:6, 8:9] = mk[1:3, 12:13] = False; m_ = np.repeat(np.clip(.86 + .45 * g, .45, 1.15)[..., None], 3, -1); lit = U[:-1, :-1] < .20; b.patch(P, 'plastic', 'e4e8ea', mask=mk & lit, mul=m_, flag=2, grp='vl'); b.patch(P, 'plastic', 'a9ada6', mask=mk & ~lit & (np.random.default_rng(4).random(lit.shape) < .72), mul=m_, grp='ds')


def window(b):
    """ochre curtain hung by the brass eyelets of its two top corners, so that the folds fan out below them"""
    y0 = 6.2; K, K2 = np.array([-6.435, 1.875]), np.array([-7.215, 1.88]); U, V = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 40)); zt = 1.925 - .085 * np.sin(np.pi * U) ** .75; zb = .50 + .02 * U + .20 * np.clip(U - .28, 0, 1) ** 1.15; xl = -6.392 - .085 * (1 - V) ** 1.2; xr = -7.262 - .05 * (1 - V) + .07 * np.sin(np.pi * V); X_ = xl + (xr - xl) * U; Z_ = zb + (zt - zb) * V
    def fan(k, sgn, n, ph): dx, dz = sgn * (X_ - k[0]) + .02, np.maximum(k[1] - Z_, 0) + .01; t = np.arctan2(dx, dz); q = np.hypot(dx, dz); return t, q, np.sin(t * n + ph + .7 * np.sin(q * 3.1 + ph))
    t, q, s = fan(K, -1, 19, .4); t2, q2, s2 = fan(K2, 1, 15, 2.0); w = np.clip(1.25 - 1.6 * U, 0, 1); s = s * w + s2 * (1 - w); q = q * w + q2 * (1 - w); A = .021 * np.clip(q / .22, 0, 1) * (1 - .35 * np.clip(q - .7, 0, 1)); s = np.sign(s) * np.abs(s) ** .8; Y_ = y0 + .030 + A * (1 + s) + .010 * np.sin(U * 5 + V * 3) + .020 * np.clip(.35 - V, 0, 1)
    ed = .26 + .13 * U - .02 * np.sin(U * 7); bd = np.clip((V - ed) / .012, 0, 1); hot = bd * np.clip((ed + .34 - V) / .30, 0, 1) * np.clip((U - .10) / .12, 0, 1); col = np.array([.52, .55, .40]) * (1 - bd)[..., None] + bd[..., None] * (np.array([1.0, .97, .88]) * (1 - hot)[..., None] + hot[..., None] * [1.22, .74, .46]); col = col * (1 - .35 * np.clip((U - .955) / .01, 0, 1))[..., None]
    P = np.stack([X_, Y_, Z_], -1)
    with b.ctx(grp='ds'): b.patch(P, 'cloth', '9c855a', mul=col * np.clip(.74 + .34 * s * np.clip(q / .15, 0, 1), .3, 1.12)[..., None], us=1.2)
    cloth(b, lambda U, V: np.stack([-7.245 - .045 * U - .03 * (1 - V), 6.222 + .010 * np.sin(U * 6 + V * 2), .70 + 1.10 * V + .05 * U], -1), 5, 10, 'cloth', '6b5a38'); th = np.linspace(0, 2 * np.pi, 21)
    for k in (K, K2): b.tube(np.stack([k[0] + .027 * np.cos(th), 0 * th + y0 + .056, k[1] - .012 + .027 * np.sin(th)], 1), .0055, 'metalpaint', '8a836c', seg=6, closed=True); b.patch(np.stack([np.stack([k[0] + r_ * np.cos(th[::-1]), 0 * th + y0 + .054, k[1] - .012 + r_ * np.sin(th)[::-1]], 1) for r_ in (.026, .001)]), 'plain', '1b1815'); b.tube([(k[0], y0, k[1] + .012), (k[0], y0 + .075, k[1] + .014)], .004, 'rust', .8, seg=6)
    b.tube([(-6.36, y0 + .012, 1.90), (-6.8, y0 + .020, 1.885), (-7.30, y0 + .012, 1.90)], .0022, 'plain', '4a4034', seg=4)


def cupboard(b):
    """plywood cupboard across the walled-up back door: right leaf ajar, the left bay open on its shelves"""
    oc, ol, dk = '77663f', '5f5a46', '37342a'
    with b.at((-5.22, 6.405, ZF), a=180), b.ctx(grp='vl'):
        w, d, h = .86, .385, 1.63; f = -d / 2; mx = -.23
        for q, c in ((((-w / 2, f, 0), (-w / 2 + .018, d / 2, h)), ol), (((w / 2 - .018, f, 0), (w / 2, d / 2, h)), ol), (((-w / 2, d / 2 - .010, .05), (w / 2, d / 2, h)), '646a58'), (((-w / 2, f, h - .020), (w / 2, d / 2, h)), '6a5232')): b.box(*q, 'paint', c, r=.002)
        b.box((-w / 2, f - .006, h - .060), (w / 2, f + .012, h + .002), 'tabwood', '5f4a30', r=.003); b.box((-w / 2, f - .004, 0), (-w / 2 + .036, f + .016, h - .05), 'paint', oc, r=.003); b.box((mx - .018, f - .004, .46), (mx + .018, f + .016, h - .05), 'paint', oc, r=.003); b.box((mx - .008, f, .02), (mx + .008, d / 2, h - .04), 'paint', dk, r=.001)
        for z in (1.005, .455, .05): b.box((-w / 2 + .018, f + .01, z), (w / 2 - .018, d / 2 - .01, z + .014), 'paint', ol, r=.001); b.box((-w / 2 + .03, f - .003, z - .030), (.10, f + .016, z + .016), 'paint', oc, r=.003)
        for z in (.70, 1.28): b.box((mx, f + .02, z), (w / 2 - .018, d / 2 - .01, z + .012), 'paint', ol, r=.001)
        with b.at((-w / 2 + .03, f - .012, .955), a=-9, R=rx(math.radians(-8))): b.box((0, -.007, -.30), (.215, .007, 0), 'paint', '7d6a42', r=.003)                         # inner flap hanging on one hinge
        with b.at((w / 2 - .006, f - .012, .035), a=11):                                       # the leaf, hinged at its right edge: flat paint, thumbed dark round the lever
            W, H = .475, 1.575; U, V = np.meshgrid(np.linspace(0, W, 25), np.linspace(0, H, 60)); q = np.stack([U, 0 * U, V], -1); k = 1 + .10 * wob(q, .30, 3) + .06 * wob(q, .07, 5) - .55 * np.exp(-(((U - .095) / .055) ** 2 + ((V - .83) / .075) ** 2)) * (1 + .4 * wob(q, .04, 8)) - .40 * np.exp(-(((U - .10) / .05) ** 2 + ((V - .70) / .06) ** 2)) - .30 * np.clip(1 - V / .12, 0, 1) - .25 * np.clip(1 - (W - U) / .02, 0, 1)
            m_ = np.clip(k, .22, 1.2)[..., None] * (1 - np.clip(.8 - V / .10 - (W - U) / .3, 0, 1)[..., None] * np.array([.05, .35, .5])); b.box((-W, -.009, 0), (0, .010, H), 'paint', '7a6b46', r=.003, skip='y'); b.patch(np.stack([U - W, 0 * U - .010, V], -1), 'paint', '7b7048', mul=m_, uv=np.stack([U, -V], -1) / M['paint']['tile']); r = np.random.default_rng(8)
            for u, v, s, c, asp in ((.12, 1.40, .030, '4a4230', .25), (.21, 1.47, .035, '564c36', .18), (.30, 1.46, .030, '564c36', .18), (.09, 1.17, .013, '4d402b', 1.2), (.11, 1.06, .016, '51442e', 1.4), (.07, 1.13, .010, '4d402b', 1.0), (.26, 1.16, .012, '5a4c34', .3), (.30, 1.12, .012, '5a4c34', .3), (.20, 1.29, .012, 'cfc9b2', .7), (.225, 1.265, .014, 'd6d1bc', 1.6), (.33, .98, .010, 'cdc6ae', 1.5), (.34, .80, .011, 'cdc6ae', .5)): t = np.linspace(0, 2 * np.pi, 10)[:-1]; e = s * r.uniform(.6, 1.2, 9); blob(b, np.stack([u - W + e * np.cos(t), np.full(9, -.0114), v + e * np.sin(t) * asp], 1), (0, -1, 0), 'paint', c, None)
            b.tube([(-W + .062, -.010, .846), (-W + .062, -.046, .846)], .008, 'plastic', 'b9b8b0', seg=8); strap(b, [(-W + .044, -.049, .862), (-W + .075, -.051, .850), (-W + .115, -.050, .832), (-W + .152, -.046, .812)], (0, 0, 1), [.018, .021, .017, .012], .009, 'plastic', 'd3d4cf', rough=.45)
        b.cbox((-w / 2, -d / 2, 0), (w / 2, d / 2, h))
        # clothes: orange over the leaf's top, sea green falling over the front rail, navy bundle and a shopping bag on the lower deck
        wad(b, (-.045, f + .10, h - .010), .22, .19, .095, 'a9502f', k=1, a=20, mat='cloth', lv=1); wad(b, (.085, f + .10, h - .010), .17, .16, .070, 'a5633f', k=3, a=140, mat='cloth', lv=1); wad(b, (-.165, f + .085, h - .006), .13, .13, .060, 'c4b490', k=2, a=75, mat='cloth', lv=1)
        cloth(b, lambda U, V: np.stack([-.40 + .235 * U + .012 * np.sin(V * 5), f - .012 - .016 * np.sin(np.pi * U) - .009 * np.sin(U * 17 + V * 4), h + .006 - (1 - V) * (.16 * np.sin(np.pi * np.clip(U * .86 + .10, 0, 1)) ** .8 + .01)], -1), 17, 9, 'cloth', '6b9684'); wad(b, (-.285, f + .11, h - .006), .24, .22, .075, '6b9684', k=4, a=30, mat='cloth', lv=1)
        pile(b, (-.325, .0, .470), .19, .32, .22, ['1c2436', '20293c', '2a3346', '2f6468', '1a2030'], k=1, a=4); soft(b, 'bagK3', (-.185, f + .06, .472), (.20, .16, .17), 25, 'poly', 'cfccbe', lv=1); flop(b, (-.20, f + .02, .585), .12, .08, .02, 'c8662f', 'cloth', a=30, seed=5, crease=.8, s=.06)
        pile(b, (-.33, .02, .066), .19, .30, .26, ['4a4038', '3d3a36', '5a4a3c', '2f3336'], k=2, a=-4); pile(b, (.12, .02, .73), .44, .30, .30, ['3a4a5c', '6a3a3a', '2f3a3c'], k=3); pile(b, (-.33, .04, 1.02), .18, .26, .10, ['3f5a5c', '5a5a52'], k=0)
        for k, (x, z, c, s) in enumerate(((-.10, .73, 'a9c0c0', .11), (-.06, .78, 'c8ccc6', .10), (-.12, .82, 'b08a80', .08))): crumple(b, (x, f + .07, z), s, .07, s * .8, c, 'poly', a=40 * k, seed=k + 2, seg=12, rows=8)
    U, V = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 11)); a_ = -.35 + 1.75 * U; r_ = .05 + .27 * V; q = np.stack([U, V, 0 * U], -1); P = np.stack([-5.19 + r_ * np.cos(a_ + .6) * 1.0, 6.63 + r_ * np.sin(a_ + .6) * .82, ZF + .034 + .085 * np.clip(1 - V * 1.25, 0, 1) + .010 * np.sin(a_ * 5 + V * 2) * V + .006 * wob(q, .2, 3)], -1); b.patch(P[::-1] if np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0])[2] < 0 else P, 'cloth', '9a6b69', grp='ds')          # pink cloth trapped under the leaf


def purple(b):
    zf = ZF; floor_z = lambda x, y: 0 * x + zf + .008
    with b.ctx(room='purple', grp='vl'):
        cooler(b, (-5.0, 7.97, zf), 50); tray(b); black_strip(b); window(b); cupboard(b); chair(b, (-6.62, 7.40, zf), a=12, c='1a1f1d', dirt=.2, dust=.16)
        def hung(u, v): s = u / .44; t = v / 1.52; g = .55 + .45 * (1 - t); return np.stack([-4.578 - (.205 + .035 * (1 - t) ** 2) * s + .004 * np.sin(t * 9), 6.735 + .024 * g * np.sin(s * 19 + 1.2 * np.sin(t * 2.6)) + .012 * np.sin(s * 7 + t * 4), .60 + 1.50 * t + .018 * np.sin(s * 9) * (1 - t)], -1)          # bird curtain pushed aside behind the door jamb
        tiled(b, hung, .44, 1.52, 40, 22, 'birds', cell=(.60, .866), uo=.10, vo=.2, grp='ds', shade=lambda U, V, P: np.repeat(np.clip(.80 + 9 * (P[..., 1:2] - 6.735), .5, 1.15), 3, -1)); wad(b, (-4.68, 6.70, 2.070), .25, .13, .085, '8fb8aa', k=5, a=10, mat='cloth', lv=1)
        # half-round mouldings tied together, standing in the corner of the recess
        for k in range(5):
            y = 6.42 + .0405 * k; t = np.linspace(-np.pi / 2, np.pi / 2, 9); v = np.linspace(0, 1, 9)[:, None]; zt = 2.175 - .010 * ((k * 3) % 4); P = np.stack([-7.86 + .021 * np.cos(t) - .07 * v + .003 * np.sin(v * 5 + k), y + .0190 * np.sin(t) + .005 * np.sin(v * 3.1 + k), zf + .01 + (zt - zf - .01) * v + 0 * t], -1); g = np.clip(.16 + .92 * np.cos(t) ** .7, .16, 1.08)[None] * (1 + .10 * wob(P * [1, 1, .25], .06, k)); b.patch(P, 'plain', ('ad9159', 'a58850', 'b4985f')[k % 3], mul=np.repeat(g[..., None], 3, -1))
        for k in range(4): crumple(b, (-7.80 + .05 * k, 6.40 + .06 * k, zf), .05, .04, .025, 'b3ac9c', 'plain', seed=k, seg=8, rows=5)
        # back wall: rusty rail on two stand-offs, a waste pipe with a hook coming out of the slab, dead rootlets
        y1 = 8.7; b.tube([(-6.36, y1 - .055, 2.315), (-5.9, y1 - .06, 2.385), (-5.38, y1 - .058, 2.462)], .0115, 'rust', (.95, .86, .84), seg=8)
        for x, z in ((-6.34, 2.318), (-5.62, 2.427)): b.tube([(x, y1, z - .075), (x, y1 - .055, z)], .006, 'rust', (.7, .6, .58), seg=6)
        b.tube([(-5.76, y1 - .055, 2.99), (-5.755, y1 - .055, 2.70), (-5.77, y1 - .058, 2.60)], .021, 'plastic', '9d8f8d', seg=10); b.tube([(-5.765, y1 - .058, 2.66), (-5.77, y1 - .06, 2.58)], .029, 'plastic', '93827c', seg=10); q = np.linspace(-.6, 2.9, 12); b.tube([(-5.835 + .068 * math.cos(t), y1 - .06, 2.575 + .068 * math.sin(t)) for t in q[::-1]], .0065, 'metalpaint', '8a7670', seg=7)
        r = np.random.default_rng(21)
        def web(q, w=.0017, hairs=26, c='4d463c'):                                          # sooty cobweb: a slack thread, thickened in places, with short barbs
            q = np.array(q, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n = max(6, int(s[-1] / .022)); t = np.linspace(0, s[-1], n); Q = np.stack([np.interp(t, s, q[:, 0]) + np.cumsum(r.normal(0, .0022, n)), np.full(n, y1 - .007), np.interp(t, s, q[:, 1]) + r.normal(0, .002, n)], 1); b.tube(Q, w * np.clip(1 + .8 * wob(Q, .05, 7), .4, 2.2), 'plain', c, seg=4, cap=False)
            for k in range(int(hairs * s[-1] / .5)): i = r.integers(0, n); a = r.uniform(0, 6.28); l = r.uniform(.006, .030); b.tube([Q[i], Q[i] + [l * .6 * math.cos(a), .001, l * .6 * math.sin(a)], Q[i] + [l * math.cos(a + .5), .001, l * math.sin(a + .5) - .004]], .0007, 'plain', c, seg=3, cap=False)
        for q in ([(-6.35, 2.30), (-6.24, 2.20), (-6.10, 2.13), (-5.96, 2.17), (-5.88, 2.27), (-5.82, 2.38)], [(-6.14, 2.13), (-6.16, 1.98), (-6.19, 1.86), (-6.26, 1.80)], [(-6.10, 2.14), (-6.115, 2.02), (-6.10, 1.93)], [(-5.98, 2.17), (-6.0, 2.03), (-6.07, 1.94)], [(-6.30, 2.33), (-6.44, 2.28), (-6.50, 2.33)], [(-5.80, 2.40), (-5.77, 2.30), (-5.83, 2.22)], [(-6.27, 1.80), (-6.275, 1.71)], [(-5.60, 2.42), (-5.55, 2.31), (-5.58, 2.22)], [(-5.45, 2.44), (-5.30, 2.38), (-5.16, 2.46)]): web(q)
        for x, z in ((-6.70, 1.70), (-6.66, 1.52), (-6.58, 1.40)): web([(x, z), (x + .015, z - .04), (x + .010, z - .09)], .0032, 40)
        for P in (((-6.30, 8.12, 2.62), (-6.48, 7.72, .34)), ((-6.62, 8.36, 2.60), (-6.52, 8.16, .34))): wire(b, *P, -.03, .0016, '2a2723', n=10)
        b.bar((-7.17, y1 - .008, 2.27), (-7.17, y1 - .008, 2.72), .02, .02, 'oldwood', 'a09c84', r=.002); b.bar((-7.17, y1 - .02, 2.285), (-7.9, y1 - .02, 2.285), .02, .02, 'oldwood', '75715c', r=.002)
        # on top of the lime wall: a few rags and a flat tin
        for k, (y, c, w_) in enumerate(((7.26, 'a8502c', .12), (7.38, '6b4a38', .16), (7.62, '8a5a3a', .10), (8.2, '54483c', .2))): crumple(b, (-7.23, y, 2.262), w_, .08, .045, c, 'cloth', seed=k + 3, seg=12, rows=7)
        # floor: trodden mud under blown-in leaves
        def some(r, n): x, y = r.uniform(-8.35, -4.5, n), r.uniform(6.30, 8.62, n); k = ~((x > -5.6) & (y < 6.72)) & ~((x < -7.12) & (y > 7.05)); return x[k], y[k]
        litter(b, 360, some, 31, 'purple', L=(.035, .09), p=(.62, .37, .01), z=floor_z, lift=.006, tone=(.40, .40, .37)); litter(b, 120, lambda r, n: (-5.05 + r.normal(0, .42, n), 7.12 + r.normal(0, .22, n)), 32, 'purple', L=(.05, .10), p=(.60, .39, .01), z=lambda x, y: floor_z(x, y) + .010 * np.abs(np.sin(x * 31)), lift=.006, tone=(.45, .43, .38))
        twigs(b, 30, (-7.9, -4.7, 6.75, 8.5), (.12, .5), zf + .004, 8, '564b3c', .0042, up=.04); b.tube([(-5.65, 6.98, zf + .022), (-5.1, 7.02, zf + .030), (-4.62, 7.10, zf + .024)], .007, 'bark2', '66583f', seg=6); stonepile(b, 26, (-7.6, -4.7, 6.75, 8.5), (.02, .06), zf, 9, .62)
        for k, (x, y, a) in enumerate(((-5.44, 7.56, 62), (-5.56, 7.62, 48), (-5.33, 7.47, 75))): t = math.radians(a); v = np.array([math.cos(t), math.sin(t), 0]) * .17; plank(b, np.array([x, y, zf + .018 + .006 * k]) - v, np.array([x, y, zf + .024]) + v, .085, .016, '4c372e', up=(0, 0, 1))
        flop(b, (-6.02, 8.46, zf), .34, .22, .07, '6a4038', 'cloth', a=20, seed=12, crease=.9, s=.09); flop(b, (-7.0, 6.62, zf), .5, .3, .05, '37332c', 'hessian', a=-12, seed=6, crease=.8, s=.12); pile(b, (-8.05, 7.55, zf), .75, .8, .34, ['3f3a32', '4a4236', '35322c', '5a4f42'], k=2, a=80)
        t = np.linspace(0, 2 * np.pi, 15)
        with b.at((-4.82, 7.68, zf + .034), a=38):                                            # twin-wheel castor broken off the cooler
            for g in (-1, 1): b.tube([(g * .010, 0, 0), (g * .023, 0, 0)], .034, 'plastic', 'c9c8c0', seg=16); b.tube([(g * .0232, 0, 0), (g * .0245, 0, 0)], .020, 'plastic', '8f8d86', seg=12)
            b.tube([(-.010, 0, 0), (.010, 0, 0)], .022, 'plastic', '1d1c1b', seg=10); b.box((-.009, -.020, .010), (.009, .020, .046), 'plastic', '24211f', r=.004); b.rod((0, 0, .044), (.004, .010, .070), .0055, 'steel', '8a857a', seg=6)
