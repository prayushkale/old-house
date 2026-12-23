"""Paints the leaf pages (RGBA, 512 px) used for trees, plants and litter.   foliage.py HERO_DIR [PAGE ...]"""
import json, math, multiprocessing as mp, os, sys
import cv2, numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
S = 1024
s2l = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def smooth(n, m, r, s=6):
    g = gaussian_filter(r.normal(size=(n, m)), s, mode='nearest'); return g / max(g.std(), 1e-6)


def leaf(r, L=300, W=100, col=(.42, .50, .24), vein=(.62, .66, .40), tip=.80, base=.50, nv=11, fold=.13, spots=.0, edge=None, wave=.03, dry=0.0, yellow=0.0, gloss=.16):
    """one leaf, base on the left, tip on the right -> float RGBA"""
    pad = 6; H, Wd = W + 2 * pad, L + 2 * pad; X, Y = np.meshgrid(np.arange(Wd), np.arange(H)); t = np.clip((X - pad) / L, 0, 1); bend = wave * W * np.sin(t * 5 + r.random() * 6); y = (Y - H / 2 - bend) / (W / 2)
    k = np.maximum(t, 1e-4) ** base * np.maximum(1 - t, 1e-4) ** tip; k = k / k.max() * (1 + .035 * np.sin(t * 40 + r.random() * 6) * (1 if dry else .5)); d = np.abs(y) / np.maximum(k, 1e-3); a = np.clip((1 - d) * k * W / 2 + .5, 0, 1) * (t > 0) * (t < 1)
    c = np.ones((H, Wd, 3)) * np.array(col); c *= (1 + .07 * smooth(H, Wd, r, 14))[..., None]; c *= np.where(y < 0, 1 + fold, 1 - fold)[..., None]
    ph = (t * nv - np.abs(y) * 1.1 * (.6 + .4 * t)) % 1; v = np.clip(1 - np.abs(ph - .5) / .10, 0, 1) * np.clip(1.1 - np.abs(y) * .8, 0, 1) * .42; mr = np.clip(1.15 - np.abs(y) * W / 2 / (3.6 * (1 - .7 * t) + .8), 0, 1); quilt = np.sin((ph) * 2 * np.pi) * .045; c *= (1 + quilt)[..., None]
    m = np.maximum(v * .26, mr * .60)[..., None]; c = c * (1 - m) + np.array(vein) * m; c *= (1 - .22 * np.clip((d - .8) / .2, 0, 1))[..., None]
    if gloss: g = np.clip(smooth(H, Wd, r, 26) - .3, 0, 1.6) * gloss; c = c + g[..., None] * np.array([.55, .62, .62]) * (y < .1)[..., None]
    if yellow: q = np.clip((t - .55 + .25 * smooth(H, Wd, r, 18)) * 1.6, 0, 1)[..., None] * yellow; c = c * (1 - q) + np.array([.70, .60, .22]) * q
    if spots:
        n = smooth(H, Wd, r, 5); q = np.clip((n - 1.6 + spots) * 2.5, 0, 1)[..., None]; c = c * (1 - q * .7) + np.array([.26, .19, .11]) * q * .7
    if edge is not None: q = np.clip((d - .72 + .1 * smooth(H, Wd, r, 9)) * 3.5, 0, 1)[..., None]; c = c * (1 - q) + np.array(edge) * q
    return np.dstack([np.clip(c, 0, 1), a])


class Card:
    def __init__(s, size=S): s.rgb = np.zeros((size, size, 3)); s.a = np.zeros((size, size)); s.n = size

    def put(s, im, x, y, ang, sx=1.0, sy=1.0, shade=.42, off=9):
        """draw im with its left-middle at (x, y), turned ang (0 = right, 90 = down)"""
        h, w = im.shape[:2]; c, q = math.cos(ang), math.sin(ang); A = np.array([[c * sx, -q * sy, x + q * sy * h / 2], [q * sx, c * sy, y - c * sy * h / 2]], np.float32)
        k = A[:, :2] @ np.array([[0, w, w, 0], [0, 0, h, h]]) + A[:, 2:]; m = 24 + off; x0, y0 = np.maximum(np.floor(k.min(1)).astype(int) - m, 0); x1, y1 = np.minimum(np.ceil(k.max(1)).astype(int) + m, s.n)
        if x1 - x0 < 2 or y1 - y0 < 2: return
        A[:, 2] -= (x0, y0); f = im.astype(np.float32).copy(); f[..., :3] *= f[..., 3:]; o = cv2.warpAffine(f, A, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if min(sx, sy) < .6 else cv2.INTER_LINEAR); a = o[..., 3]; R, K = s.rgb[y0:y1, x0:x1], s.a[y0:y1, x0:x1]
        if shade: sh = cv2.GaussianBlur(np.roll(a, (off, off // 3), (0, 1)), (0, 0), 7) * shade; R *= (1 - sh)[..., None]
        R[:] = R * (1 - a[..., None]) + o[..., :3]; K[:] = K * (1 - a) + a

    def line(s, P, w0, w1, col):
        P = np.array(P); n = len(P)
        for i in range(n - 1):
            m = np.zeros((s.n, s.n), np.float32); w = max(1, int(round(w0 + (w1 - w0) * i / max(n - 2, 1)))); cv2.line(m, tuple(int(v) for v in P[i]), tuple(int(v) for v in P[i + 1]), 1.0, w, cv2.LINE_AA); k = np.array(col) * (.85 + .3 * (i % 2)); s.rgb = s.rgb * (1 - m[..., None]) + m[..., None] * k; s.a = np.maximum(s.a, m)

    def out(s, n=512):
        a = s.a; rgb = s.rgb / np.maximum(a, 1e-3)[..., None]; bad = a < .5; i = distance_transform_edt(bad, return_distances=False, return_indices=True); f = rgb[i[0], i[1]]; f = np.where(bad[..., None], cv2.GaussianBlur(f.astype(np.float32), (0, 0), 3), rgb)
        return cv2.resize(np.dstack([f, a]).astype(np.float32), (n, n), interpolation=cv2.INTER_AREA)


def twig(seed, n, L, W, cols, vein, spread=(35, 75), droop=.0, bend=.12, y0=1010, y1=120, kw={}, pair=False, wood=(.36, .29, .19), curl=.45, top=3, tw=9, shoots=2):
    """leaves along a forked stem rising from the bottom centre"""
    r = np.random.default_rng(seed); c = Card(); t = np.linspace(0, 1, 14); stems = []; b0 = r.random() * 2; xs = 512 + bend * 512 * np.sin(t * 2.6 + b0) * t; ys = y0 + (y1 + L * .55 - y0) * t; stems.append((xs, ys, n))
    for k in range(shoots):
        q = .18 + .30 * k + r.uniform(-.05, .05); x, y = np.interp(q, t, xs), np.interp(q, t, ys); sd = (-1) ** (k + seed); a = math.radians(-90 + sd * r.uniform(34, 52)); ln = (640 - 330 * q) * r.uniform(.8, 1); stems.append((x + math.cos(a) * ln * t + sd * 30 * t * t, y + math.sin(a) * ln * t + 60 * t * t, max(3, int(n * .55))))
    items = []
    for xs, ys, m in stems:
        c.line(np.stack([xs, ys], 1), tw if m == n else tw * .6, 3, wood)
        for i in range(m): q = min(max(.12 + .88 * (i + r.uniform(-.3, .3)) / m, .08), 1.0); items.append((q, np.interp(q, t, xs), np.interp(q, t, ys), (-1) ** i, math.degrees(math.atan2(ys[-1] - ys[-4], xs[-1] - xs[-4]))))
        for k in range(top if m == n else 2): items.append((1.02, xs[-1], ys[-1], (k - .5 * ((top if m == n else 2) - 1)), math.degrees(math.atan2(ys[-1] - ys[-4], xs[-1] - xs[-4]))))
    for j in r.permutation(len(items)):
        q, x, y, sd, h = items[j]; a = (spread[1] + (spread[0] - spread[1]) * min(q, 1) + r.normal(0, 15)) * (np.sign(sd) if q < 1.01 else sd * .55); ang = h + a; ang += droop * 70 * math.cos(math.radians(ang)) * (.5 + .8 * r.random()); s = (.66 + .5 * r.random()) * (1 - .18 * q ** 3); col = np.array(cols[r.integers(len(cols))]) * r.uniform(.80, 1.18)
        im = leaf(r, int(L), int(W), col, vein, **{**kw, 'yellow': kw.get('yellow', 0) * (r.random() < .35), 'spots': kw.get('spots', 0) * r.random()}); c.put(im, x, y, math.radians(ang), s * r.uniform(.72, 1), s * r.uniform(1 - curl, 1.0))
    return c.out()


def shoots(seed, cols, vein, n=6, m=15, L=172, W=60, turn=.0, old=(.66, .47, .16), wood=(.27, .22, .17), kw={}, y1=170, light=(1.28, 1.24, 1.05), pair=False):
    """arching shoots with two ranks of overlapping leaves (custard apple); pair=True sets them opposite each other (guava)"""
    r = np.random.default_rng(seed); c = Card(); t = np.linspace(0, 1, 14); b0 = r.random() * 3; xs = 512 + 70 * np.sin(t * 2.2 + b0) * t; ys = 1012 + (y1 - 1012) * t; stems = [(xs, ys, m + 3, 1.0)]
    for k in range(n - 1):
        q = .10 + .74 * k / max(n - 2, 1) + r.uniform(-.03, .03); sd = (-1) ** (k + seed); a = math.radians(-90 + sd * r.uniform(46, 64) * (1 - .30 * q)); ln = 500 * (1 - .42 * q) * r.uniform(.82, 1.08); stems.append((np.interp(q, t, xs) + math.cos(a) * ln * t, np.interp(q, t, ys) + math.sin(a) * ln * t + 130 * t * t * (1 - .5 * q), max(6, int(m * (1 - .25 * q))), .94))
    for j in r.permutation(len(stems)):
        xs, ys, k, z = stems[j]; c.line(np.stack([xs, ys], 1), 8 if z == 1 else 5, 2, wood); base = np.array(cols[r.integers(len(cols))]) * r.uniform(.84, 1.12); o = r.random() < turn
        for i in range(k):
            q = (i // 2 * 2 + 1.2) / (k + .4) if pair else (i + .6) / k; q = .06 + .94 * q; h = math.degrees(math.atan2(np.interp(min(q + .06, 1), t, ys) - np.interp(q - .06, t, ys), np.interp(min(q + .06, 1), t, xs) - np.interp(q - .06, t, xs))); sd = (-1) ** i; ang = h + sd * (r.uniform(44, 64) * (1 - .42 * q ** 2)) + r.normal(0, 6); ang += 16 * math.cos(math.radians(ang)); s = z * (.62 + .46 * math.sin(math.pi * min(.16 + q * .80, 1))) * r.uniform(.88, 1.1)
            col = base * np.exp(np.clip(r.normal(-.04, .30), -.62, .55)) * (np.array(light) if q > .84 else 1); f = np.clip(r.random() * 1.4 - .4, 0, 1) if o else 0; col = col * (1 - f) + np.array(old) * f * r.uniform(.8, 1.15); c.put(leaf(r, int(L), int(W), col, np.array(vein) * (.75 + .25 * f), **{**dict(tip=.72, base=.55, nv=9, gloss=.10, fold=.11), **kw}), np.interp(q, t, xs), np.interp(q, t, ys), math.radians(ang), s, s * r.uniform(.60, 1.0), shade=.46, off=7)
    return c.out()


def sprays(seed, cols, n=5, L=240, W=108, dust=(.10, .38), old=.05, turn=.16, wood=(.34, .29, .24), step=80, tip=.74, base_=.52):
    """loose sprays with two ranks of broad pointed leaves, each turned its own way, dusty, a few going yellow: the custard apples of the front garden"""
    r = np.random.default_rng(seed); c = Card(); t = np.linspace(0, 1, 16); b0 = r.random() * 3; xs = 512 + 60 * np.sin(t * 2.4 + b0) * t; ys = 1014 + (236 - 1014) * t; stems = [(xs, ys, 1.0)]
    for k in range(n):
        q = .16 + .60 * k / max(n - 1, 1) + r.uniform(-.04, .04); sd = (-1) ** (k + seed); a = math.radians(-90 + sd * r.uniform(42, 66)); ln = 430 * (1 - .34 * q) * r.uniform(.85, 1.1); stems.append((np.interp(q, t, xs) + math.cos(a) * ln * t, np.interp(q, t, ys) + math.sin(a) * ln * t + 90 * t * t, .8))
    for j in list(1 + r.permutation(len(stems) - 1)) + [0]:
        xs, ys, z = stems[j]; c.line(np.stack([xs, ys], 1), 9 * z, 3, wood); ln = float(np.hypot(np.diff(xs), np.diff(ys)).sum()); m = max(3, int(ln / step)); base = np.array(cols[r.integers(len(cols))]) * r.uniform(.86, 1.12); o = []
        for i in range(m + 1):
            q = (i + .75 + r.uniform(-.22, .22)) / (m + .75); q = min(q, 1.0); h = math.degrees(math.atan2(np.interp(min(q + .06, 1), t, ys) - np.interp(q - .06, t, ys), np.interp(min(q + .06, 1), t, xs) - np.interp(q - .06, t, xs))); o.append((q, h, (-1) ** i if i < m else r.uniform(-.25, .25)))
        for q, h, sd in o:
            u = r.random(); col = base * np.exp(np.clip(r.normal(-.02, .24), -.60, .34)); g = r.uniform(*dust); col = col * (1 - g) + np.array([.47, .48, .41]) * g * (.6 + .8 * col.mean() / .4); under = r.random() < turn
            if under: col = col * .62 + np.array([.50, .53, .40]) * .42
            if u < old: k = r.uniform(.5, 1); col = col * (1 - k) + np.array((.64, .55, .23) if u < old * .7 else (.46, .33, .19)) * k
            s = (.62 + .46 * r.random()) * (.80 + .34 * math.sin(math.pi * min(q, .96))); sy = s * (r.uniform(.74, 1.05) if r.random() < .62 else r.uniform(.34, .70)); ang = h + sd * r.uniform(38, 72) * (1 - .35 * q) + r.normal(0, 9); ang += 16 * math.cos(math.radians(ang)) * r.random()
            c.put(leaf(r, int(L), int(W), col, np.array((.60, .64, .42)) * (.8 + .5 * col.mean()), tip=tip, base=base_, nv=9, fold=.15, wave=.05, gloss=.0 if under else .10, spots=-.55 + .45 * r.random()), np.interp(q, t, xs), np.interp(q, t, ys), math.radians(ang), s, sy, shade=.46, off=12)
    return c.out()


def crown(seed, n=230, m=17, L=15, W=6, cols=((.24, .34, .17),), dark=.42, hi=2.0, asp=1.0, holes=.0, trunk=None, warm=(1.10, 1.06, .80), base=.10):
    """a tree or bush seen from the side: clumps of small leaves, each lit from above, against the light at the rim"""
    r = np.random.default_rng(seed); c = Card(512); cl = []
    for i in range(n):
        a = r.uniform(0, 6.283); k = math.sqrt(r.random()); w = 1 + .16 * math.sin(a * 3 + seed) + .10 * math.sin(a * 5 + seed * 2.3) + .06 * math.sin(a * 9 + seed); cl.append((256 + 184 * k * w * math.cos(a), 250 + 190 * asp * k * w * math.sin(a), k, r.uniform(15, 36) * (1.12 - .35 * k)))
    if trunk: [c.line(np.array(p), w0, w1, (.30, .25, .20)) for p, w0, w1 in trunk]
    H_ = [(r.uniform(90, 420), r.uniform(90, 400), r.uniform(18, 46)) for _ in range(int(holes * 20))]
    cl = [q for q in cl if not any(math.hypot(q[0] - x, q[1] - y) < s for x, y, s in H_)]
    cl.sort(key=lambda q: q[2] * -1 + r.normal(0, .30)); N = len(cl)
    for j, (x, y, k, R_) in enumerate(cl):
        d = j / N; b0 = np.array(cols[r.integers(len(cols))]) * (dark + (1 - dark) * d ** .8) * r.uniform(.82, 1.18) * (1.30 - .42 * np.clip((y - 60) / 400, 0, 1)); u = r.normal(size=(m, 2)) * [.50, .40]; u = u[np.argsort(-u[:, 1] + r.normal(0, .25, m))]
        for ux, uy in u:
            lt = np.clip(.95 - 1.05 * uy + r.normal(0, .26), .30, hi); col = b0 * lt * (np.array(warm) if lt > 1.0 else 1); a = r.normal(80, 48) * (1 if r.random() < .5 else -1) + 90; s = r.uniform(.7, 1.25); c.put(np.dstack([np.ones((W + 4, L + 4, 3)) * np.clip(col, 0, 1), LF(L, W)]), x + ux * R_, y + uy * R_, math.radians(a), s, s * r.uniform(.5, 1), shade=0, off=1)
    return c.out(512)


LFC = {}


def LF(L, W):
    if (L, W) not in LFC: Y, X = np.mgrid[0:W + 4, 0:L + 4]; t = np.clip((X - 2) / L, 0, 1); k = (4 * t * (1 - t)) ** .6 * W / 2; LFC[L, W] = np.clip(k - np.abs(Y - (W + 3) / 2) + .5, 0, 1) * (X > 1) * (X < L + 2)
    return LFC[L, W]


def pinnate(seed, n=17, m=15, col=((.33, .43, .17), (.42, .50, .20), (.27, .37, .15))):
    """fine compound foliage (neem / feathery trees)"""
    r = np.random.default_rng(seed); c = Card(); c.line([(512, 1010), (505, 700), (520, 380), (515, 200)], 8, 3, (.36, .30, .2))
    for i in range(n):
        q = i / (n - 1); x, y = 512 + 10 * math.sin(q * 6), 960 - 800 * q; sd = (-1) ** i; a = math.radians(-90 + sd * (72 - 40 * q) + r.normal(0, 6)); ln = 400 * (1 - .45 * q) * r.uniform(.8, 1.05); e = np.array([math.cos(a), math.sin(a)]); s = np.linspace(0, 1, 9); P = np.array([[x, y]]) + e * (s * ln)[:, None] + np.array([0, 1]) * (s ** 2 * 60)[:, None]; c.line(P, 4, 2, (.40, .40, .2))
        for j in range(m):
            w = .1 + .9 * j / (m - 1); p = np.array([np.interp(w, s, P[:, 0]), np.interp(w, s, P[:, 1])]); s2 = (-1) ** j; im = leaf(r, 96, 30, np.array(col[r.integers(3)]) * r.uniform(.85, 1.15), (.5, .55, .3), nv=5, gloss=.08, tip=.8); c.put(im, p[0], p[1], a + s2 * math.radians(55 - 20 * w) + r.normal(0, .12), r.uniform(.8, 1.1), r.uniform(.6, 1), shade=.25, off=4)
    return c.out()


def singles(seed=5):
    """4 x 4 sheet: rows 0-1 dry leaves, row 2 yellow and olive, row 3 fresh green"""
    r = np.random.default_rng(seed); big = np.zeros((1024, 1024, 4), np.float32); dry = [(.42, .30, .18), (.52, .39, .24), (.35, .24, .15), (.60, .48, .32), (.46, .36, .27), (.56, .42, .24), (.38, .29, .21), (.64, .54, .39)]; mid = [(.70, .58, .20), (.62, .55, .26), (.52, .50, .25), (.74, .66, .34)]; gr = [(.34, .46, .18), (.42, .52, .24), (.28, .40, .16), (.46, .54, .28)]
    for i in range(16):
        c = Card(256); rw = i // 4; col = dry[i] if rw < 2 else mid[i % 4] if rw == 2 else gr[i % 4]; im = leaf(r, 224, int(r.integers(54, 80)), col, np.array(col) * (1.25 if rw < 2 else 1.3), nv=9, dry=1 if rw < 2 else 0, spots=.9 if rw < 3 else .2, edge=np.array(col) * .6 if rw < 2 else None, gloss=.05, wave=.12); c.put(im, 14, 128, r.normal(0, .06), 1, 1, shade=0); big[rw * 256:(rw + 1) * 256, (i % 4) * 256:(i % 4 + 1) * 256] = c.out(256)
    return cv2.resize(big, (512, 512), interpolation=cv2.INTER_AREA)


def taro(r, col=(.26, .40, .20)):
    """arrow-shaped elephant-ear leaf, 512 px, stem joins at (0.5, 0.80)"""
    n = 512; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); y = Y - .55; th = np.arctan2(X, -y); rd = np.hypot(X, y); A_ = np.abs(th); R = np.interp(A_, [0, .12, .3, .6, 1.0, 1.5, 2.0, 2.4, 2.75, 3.0, 3.1416], [1.48, 1.36, 1.17, .99, .84, .73, .68, .66, .56, .30, .05]); R *= 1 + .018 * np.sin(th * 17); a = np.clip((R - rd) * n / 2 * .8, 0, 1)
    c = np.ones((n, n, 3)) * np.array(col) * (1 + .06 * smooth(n, n, r, 20))[..., None]; m = np.zeros((n, n))
    for q in np.radians([0, 17, -17, 34, -34, 53, -53, 76, -76, 104, -104, 135, -135]): d = np.abs(np.sin(th - q)) * rd * n / 2; m = np.maximum(m, np.clip(1.6 - d / (2.6 if q else 3.6) * (1 + rd), 0, 1) * (np.cos(th - q) > 0))
    c = c * (1 + .05 * np.cos(th * 21))[..., None]; c = c * (1 - .36 * m[..., None]) + np.array([.60, .68, .36]) * .36 * m[..., None]; c *= np.where(X > 0, 1.08, .92)[..., None]; return np.dstack([np.clip(c, 0, 1), a]).astype(np.float32)


def frond(seed, dry=False):
    r = np.random.default_rng(seed); c = Card(512); col = (.52, .42, .26) if dry else (.34, .42, .18); xs = 256 + 40 * np.sin(np.linspace(0, 2, 12)); ys = np.linspace(505, 30, 12); c.line(np.stack([xs, ys], 1), 6, 2, (.5, .42, .26))
    for i in range(54):
        q = i / 54; x, y = np.interp(q, np.linspace(0, 1, 12), xs), np.interp(q, np.linspace(0, 1, 12), ys); sd = (-1) ** i; L = 215 * math.sin(math.pi * min(.12 + q * .9, .97)) ** .6; im = leaf(r, 220, 14, np.array(col) * r.uniform(.8, 1.2), np.array(col) * 1.3, nv=1, tip=.9, gloss=0); c.put(im, x, y, math.radians(-90 + sd * (62 - 30 * q) + r.normal(0, 4 if not dry else 13)), L / 220, 1, shade=.2, off=3)
    return c.out(512)


def tuft(seed, n=70, dry=True):
    r = np.random.default_rng(seed); c = Card(512); pal = [(.62, .53, .33), (.55, .46, .28), (.70, .62, .42), (.45, .42, .22)] if dry else [(.36, .46, .18), (.44, .52, .24), (.30, .40, .16), (.55, .52, .28)]
    for i in range(n):
        x = 256 + r.normal(0, 46); a = math.radians(-90 + r.normal(0, 24) + (x - 256) * .25); L = r.uniform(.45, 1.0); im = leaf(r, 440, 15, np.array(pal[r.integers(4)]) * r.uniform(.75, 1.15), (.7, .64, .45), nv=1, tip=1.0, base=.12, gloss=0, wave=1.6 * r.random()); c.put(im, x, 508, a, L, r.uniform(.5, 1), shade=.18, off=2)
    return c.out(512)


def weed(seed, col=((.36, .47, .22), (.30, .42, .18))):
    """broad-leaved seedling as in front of the gate"""
    r = np.random.default_rng(seed); c = Card(512); c.line([(256, 508), (250, 380), (258, 250), (256, 170)], 6, 3, (.42, .48, .26)); 
    for i, (y, L, s) in enumerate(((455, 190, -1), (430, 205, 1), (375, 215, 1), (350, 200, -1), (290, 190, -1), (262, 185, 1), (205, 160, 1), (190, 150, -1), (165, 135, .15), (170, 120, -.4))): im = leaf(r, 220, 104, np.array(col[i % 2]) * r.uniform(.9, 1.15), (.62, .70, .44), nv=8, tip=.6, base=.45); c.put(im, 254, y, math.radians(-90 + s * (74 - i * 2) + r.normal(0, 5)), L / 220, L / 220 * r.uniform(.75, 1), shade=.35, off=5)
    return c.out(512)


def grid(ims, n=2):
    s = 512 // n; o = np.zeros((512, 512, 4), np.float32)
    for i, im in enumerate(ims): o[(i // n) * s:(i // n + 1) * s, (i % n) * s:(i % n + 1) * s] = cv2.resize(im, (s, s), interpolation=cv2.INTER_AREA)
    return o


def creeper(seed, n=96):
    r = np.random.default_rng(seed); c = Card(); cols = ((.25, .36, .23), (.30, .41, .26), (.35, .45, .28), (.22, .32, .21), (.42, .49, .27))
    for k in range(5): x0 = 180 + 165 * k; c.line([(x0 + 60 * math.sin(i * .8 + k), 1010 - i * 84) for i in range(12)], 6, 2, (.27, .22, .17))
    for i in range(n):
        im = np.zeros((130, 150, 4), np.float32); q = i / n; t = cv2.resize(taro(r, np.array(cols[r.integers(5)]) * (.62 + .50 * q) * r.uniform(.88, 1.12)), (112, 128)); x, y = 512 + r.normal(0, 235), r.uniform(70, 900); s = r.uniform(.62, 1.0); c.line([(x, y - 46 * s), (x + r.normal(0, 8), y - 4)], 2, 2, (.42, .44, .26)); c.put(np.rot90(t, -1).copy(), x, y - 14, math.radians(90 + r.normal(0, 24)), s, s * r.uniform(.45, 1.0), shade=.40, off=7)
    return c.out()


def job_(k): return JOB(k)


if __name__ == '__main__':
    out = sys.argv[1]; r = np.random.default_rng(3); only = sys.argv[2:]
    P = dict(leafR=lambda: sprays(7, [(.430, .505, .245), (.480, .550, .265), (.380, .465, .225), (.530, .585, .290)], n=5, L=232, W=122, dust=(.04, .22), old=.03, turn=.20, step=84, tip=.52, base_=.50),
        leafA=lambda: sprays(1, [(.345, .440, .215), (.395, .480, .230), (.300, .400, .205), (.450, .520, .250)]),
        leafB=lambda: sprays(4, [(.400, .465, .225), (.455, .510, .245), (.340, .425, .215), (.520, .550, .265)], n=6, L=216, W=94, old=.10, step=74),
        leafM=lambda: twig(3, 15, 330, 74, [(.250, .365, .185), (.305, .420, .205), (.225, .325, .165), (.365, .455, .225)], (.50, .56, .33), spread=(30, 80), droop=.5, top=5, kw=dict(tip=.95, base=.6, spots=-.2)),
        leafW=lambda: twig(4, 8, 330, 180, [(.375, .475, .240), (.440, .530, .260), (.330, .435, .225), (.520, .555, .290)], (.66, .70, .44), spread=(30, 85), droop=.2, kw=dict(tip=.6, base=.7, spots=.12, yellow=.4, nv=8)),
        leafF=lambda: pinnate(5), leafS=lambda: singles(), leafC=lambda: creeper(8),
        leafH=lambda: grid([crown(31, 300, 18, cols=((.27, .34, .19), (.32, .39, .21), (.23, .30, .17)), asp=.92), crown(32, 250, 17, 13, 5, cols=((.30, .37, .20), (.35, .41, .22), (.26, .33, .18)), asp=1.0, holes=.55, trunk=[([(256, 505), (250, 400), (262, 280), (240, 150)], 9, 3), ([(254, 380), (330, 280), (360, 200)], 5, 2), ([(256, 330), (180, 250), (150, 170)], 5, 2)]),
                    crown(33, 330, 16, 11, 4, cols=((.36, .40, .26), (.41, .44, .29), (.31, .36, .23)), asp=.80, holes=.10, dark=.55, hi=1.8, trunk=[([(256, 508), (240, 430), (190, 330)], 6, 3), ([(256, 508), (280, 420), (340, 330)], 6, 3)]), crown(34, 260, 17, 19, 8, cols=((.32, .38, .20), (.38, .42, .23), (.26, .33, .18)), asp=1.02, holes=.2)]),
        leafT=lambda: grid([taro(r), weed(6), frond(7), frond(9, True)]), leafG=lambda: grid([tuft(1), tuft(2, 60), tuft(3, 60, False), weed(11, ((.42, .52, .26), (.36, .46, .2)))]))
    f = out + '/avg.json'; avg = json.load(open(f)) if os.path.exists(f) else {}; ks = [k for k in P if not only or k in only]

    def job(k):
        v = np.clip(P[k](), 0, 1); cv2.imwrite(f'{out}/dec/{k}.png', (v[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8)); w = v[..., 3] > .5; return k, float(w.mean()), [float(x) for x in s2l(v[..., :3][w]).mean(0)]
    globals()['JOB'] = job; cv2.setNumThreads(1)
    with mp.get_context('fork').Pool(8) as pool:
        for k, w, a in pool.imap_unordered(job_, ks): avg[k] = a; print(k, 'cover', round(w, 2), [round(x, 3) for x in a])
    json.dump(avg, open(f, 'w'), indent=0)
