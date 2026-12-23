"""Builds the albedo and normal/roughness layers. usage: textures.py <polyhaven_dir> <out_dir> [names...]"""
import sys, os, json, math, numpy as np, cv2
from scipy.ndimage import gaussian_filter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import M
S = 1024
s2l = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
l2s = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - 0.055)


def rd(p):
    im = cv2.imread(p, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255
    return cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA) if im.shape[0] != S else im


def noise(oct_=5, base=4, seed=0, pers=0.55):
    r = np.random.default_rng(seed); out = np.zeros((S, S), np.float32); a = 1; tot = 0
    for o in range(oct_):
        n = base * 2 ** o
        if n > S: break
        g = r.normal(size=(n, n)).astype(np.float32); g = np.pad(g, 2, mode='wrap')
        k = cv2.resize(g, None, fx=S / n, fy=S / n, interpolation=cv2.INTER_CUBIC); p = int(2 * S / n)
        out += a * k[p:p + S, p:p + S]; tot += a * a; a *= pers
    return out / np.sqrt(tot)


def h2n(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def chips(seed, count, rmin, rmax, palette, base, seedpow=1.0):
    """wrap-around angular stone chips -> colour + chip mask"""
    r = np.random.default_rng(seed); im = np.zeros((S, S, 3), np.float32) + np.array(base, np.float32); m = np.zeros((S, S), np.float32)
    for _ in range(count):
        cx, cy = r.uniform(0, S, 2); rad = rmin + (rmax - rmin) * r.random() ** 2.2; k = r.integers(5, 9)
        a = np.sort(r.uniform(0, 2 * np.pi, k)); q = rad * r.uniform(0.6, 1.1, k); asp = r.uniform(0.6, 1)
        pts = np.stack([np.cos(a) * q, np.sin(a) * q * asp], 1); t = r.uniform(0, np.pi); R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); pts = pts @ R
        c = np.array(palette[r.integers(len(palette))], np.float32) * r.uniform(0.75, 1.12)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                p = pts + [cx + ox, cy + oy]
                if p.max() < 0 or p.min() > S or p[:, 0].min() > S or p[:, 1].min() > S or p[:, 0].max() < 0 or p[:, 1].max() < 0: continue
                P = (p * 16).astype(np.int32); cv2.fillPoly(im, [P], c.tolist(), cv2.LINE_AA, 4); cv2.fillPoly(m, [P], 1.0, cv2.LINE_AA, 4)
    return im, m


def leafbed(r, n, size, asp, cols, base, H=None, im=None, z=0., dz=.05, lift=7., shadow=.62):
    """dry leaves dropped one after the other on a tile that wraps round -> colour, height"""
    from foliage import leaf
    im = np.zeros((S, S, 3), np.float32) + base if im is None else im; H = np.zeros((S, S), np.float32) if H is None else H
    for i in range(n):
        L = r.uniform(*size); W = L * r.uniform(*asp); col = np.array(cols[r.integers(len(cols))]) * r.uniform(.78, 1.2); q = leaf(r, int(L), max(8, int(W)), np.clip(col, 0, .95), np.clip(col * 1.22, 0, 1), nv=8, dry=1, spots=.75, edge=col * .62, gloss=0, wave=.22, tip=r.uniform(.6, .95), base=r.uniform(.45, .75)).astype(np.float32); h, w = q.shape[:2]
        Y, X = np.mgrid[0:h, 0:w]; t = X / w * 2 - 1; y = (Y - h / 2) / (W / 2); cu = r.uniform(.2, 1.0); be = r.uniform(-.7, 1.0); hh = lift * (cu * np.abs(y) ** 1.6 + be * t * t + r.normal(0, .35) * t + r.normal(0, .35) * y); q[..., :3] *= np.clip(1 + (.15 * (1 - np.abs(y)) * -cu + .10 * be * t * t), .6, 1.3)[..., None]
        a = r.uniform(0, 6.283); m = int(math.hypot(h, w)) + 16; A = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0]], np.float32); A[:, 2] = m / 2 - A[:, :2] @ [w / 2, h / 2]; al = q[..., 3]; pre = np.dstack([q[..., :3] * al[..., None], al, hh.astype(np.float32) * al]); o = cv2.warpAffine(pre, A, (m, m), flags=cv2.INTER_LINEAR); al = o[..., 3]
        ys, xs = (int(r.integers(S)) + np.arange(m)) % S, (int(r.integers(S)) + np.arange(m)) % S; ix = np.ix_(ys, xs); sh = cv2.GaussianBlur(np.roll(al, (5, 4), (0, 1)), (0, 0), 4) * shadow; im[ix] = im[ix] * (1 - sh * (1 - al))[..., None] * (1 - al)[..., None] + o[..., :3]; H[ix] = H[ix] * (1 - al) + o[..., 4] + al * (z + i * dz)
    return im, H


def proc(name):
    r = np.random.default_rng(sum(map(ord, name)))
    n1 = noise(6, 3, 1); n2 = noise(5, 24, 2)
    if name == 'leafbed':                                                                 # deep bed of long curled leaves, as under the mango tree and round the shed
        base = np.array([.24, .19, .145], np.float32) * (1 + .22 * n1 + .10 * n2)[..., None]; C = [(.60, .47, .33), (.52, .39, .27), (.68, .56, .41), (.44, .33, .235), (.57, .49, .39), (.73, .63, .48), (.49, .42, .34), (.38, .285, .21), (.64, .51, .34)]
        im, H = leafbed(r, 1500, (12, 40), (.35, .8), [tuple(.72 * v for v in c) for c in C], base, dz=.004, lift=3., shadow=.4); im, H = leafbed(r, 380, (60, 118), (.24, .50), [tuple(.80 * v for v in c) for c in C], None, H, im, 5.); im, H = leafbed(r, 420, (10, 34), (.35, .8), C, None, H, im, 22., .004, 3., .4); im, H = leafbed(r, 620, (44, 112), (.22, .46), C, None, H, im, 24.); n3 = noise(3, 160, 9); im = im * (1 + .07 * n3)[..., None]; g = cv2.GaussianBlur(np.pad(H, 32, mode='wrap'), (0, 0), 9)[32:-32, 32:-32]; ao = np.clip(1 - (g - H) * .028, .45, 1.12); h = H - g; h = np.clip(h, -14, 14)
        return im * ao[..., None], h2n(h, .16), .92 + .05 * n1
    if name == 'straw':                                                                   # trodden earth with chopped dry grass and small leaves
        base = np.array([.40, .325, .25], np.float32) * (1 + .13 * n1 + .09 * n2)[..., None]; im = base; H = (n2 * 1.2 + n1).astype(np.float32); C = [(.72, .62, .43), (.62, .51, .35), (.52, .41, .28), (.79, .70, .52), (.46, .37, .26)]
        for i in range(7600):
            x, y = r.uniform(0, S, 2); a = r.normal(.4, .9) if r.random() < .5 else r.uniform(0, 6.28); L = r.uniform(14, 78) * (.5 + .5 * r.random()); c = np.array(C[r.integers(5)]) * r.uniform(.72, 1.15); k = r.uniform(-.35, .35); t = np.linspace(0, 1, 5); P = np.stack([x + L * t * np.cos(a + k * t), y + L * t * np.sin(a + k * t)], 1); w = 1 if r.random() < .55 else 2
            for ox in (-S, 0, S):
                for oy in (-S, 0, S):
                    p = P + [ox, oy]
                    if p[:, 0].max() < 0 or p[:, 0].min() > S or p[:, 1].max() < 0 or p[:, 1].min() > S: continue
                    q = (p * 16).astype(np.int32)[None]; cv2.polylines(im, [q + [[24, 32]]], False, (np.array([.22, .17, .12]) * r.uniform(.8, 1.2)).tolist(), w, cv2.LINE_AA, 4); cv2.polylines(im, [q], False, c.tolist(), w, cv2.LINE_AA, 4); cv2.polylines(H, [q], False, float(3 + i * .0006), w, cv2.LINE_AA, 4)
        im, H = leafbed(r, 230, (28, 66), (.30, .46), [(.58, .45, .31), (.48, .36, .25), (.66, .54, .40), (.41, .31, .22), (.55, .47, .37)], None, H, im, 4., .01, 4., .45)
        return im, h2n(np.clip(H, -8, 12), .22), .94 + .04 * n1
    if name == 'terrazzo_brown':
        im, m = chips(3, 9800, 2.4, 10, [(.82, .78, .71), (.74, .69, .61), (.87, .83, .76), (.56, .48, .41), (.27, .23, .19), (.66, .57, .48)], (.40, .345, .29))
        im *= (1 + .10 * n1 + .05 * n2)[..., None]; rough = .46 + .10 * n1 + .06 * (1 - m); return im, h2n(m * .5 + n2 * .1, .6), rough
    if name == 'terrazzo_grey':
        im, m = chips(5, 15500, 2.6, 11, [(.80, .75, .66), (.73, .67, .57), (.86, .82, .74), (.62, .53, .43), (.34, .28, .24), (.70, .60, .48), (.78, .72, .62)], (.50, .435, .36))
        g = np.zeros((S, S), np.float32); g[:3] = 1; g[:, :3] = 1
        im = im * (1 - .45 * g[..., None]) * (1 + .07 * n1)[..., None]; rough = .30 + .10 * n1 + .05 * (1 - m); return im, h2n(m * .3 - g * 1.5, .6), rough
    if name == 'kitchen_tile':
        # 4 columns x 3 rows of 155x207 mm tiles; a nest of cream and rose diamonds on each, the corners closing to further ones, as in the footage
        im = np.zeros((S, S, 3), np.float32); X, Y = np.meshgrid(np.arange(S) + .5, np.arange(S) + .5); tw, th = S / 4, S / 3
        u = (X / tw) % 1; v = (Y / th) % 1; d = np.abs(u - .5) * 2 + np.abs(v - .5) * 2; q = np.abs((d * 3 + .5) % 1 - .5) * 2; k = np.clip((q - .40) / .16, 0, 1); k = k * k * (3 - 2 * k)
        cream = np.array([.86, .81, .755]); rose = np.array([.70, .595, .535]); taupe = np.array([.655, .59, .54]); w = np.clip(.5 + .5 * np.sin(np.floor(d * 3 + .5) * 2.4 + 1), 0, 1)[..., None]
        fine = .5 + .5 * np.sin((X * np.where(u > .5, 1, -1) / tw + Y * np.where(v > .5, 1, -1) / th) * 2 * np.pi * 14)
        im = cream * (1 - k[..., None]) + (rose * w + taupe * (1 - w)) * k[..., None]; im = im * (1 - .07 * fine[..., None] * k[..., None])
        gx = np.minimum(X % tw, tw - X % tw); gy = np.minimum(Y % th, th - Y % th); g = np.maximum(np.clip(1 - gy / 2.2, 0, 1), .55 * np.clip(1 - gx / 2.0, 0, 1))
        tid = (X // tw).astype(int) * 7 + (Y // th).astype(int) * 3; tv = r.uniform(.94, 1.04, 40)[tid % 40]
        grime = np.clip(1 - np.minimum(gx, gy) / 26, 0, 1) * .10
        im = im * (tv * (1 + .03 * n1) * (1 - grime))[..., None]; im = im * (1 - g[..., None]) + np.array([.40, .34, .29]) * g[..., None]
        return im, h2n(-np.clip(g, 0, 1) * 2 + n1 * .15, .7), .22 + .10 * np.clip(n1, -1, 1) + .55 * g
    if name == 'blackstone':
        s = np.clip(noise(3, 220, 7), -2, 3); im = np.ones((S, S, 3), np.float32) * (.5 * (1 + .16 * n1 + .22 * np.clip(s - 1, 0, 2)))[..., None]; return im, h2n(n2 * .4 + n1 * .5, .35), .42 + .16 * n1
    if name == 'steel':
        st = gaussian_filter(r.normal(size=(S, S)).astype(np.float32), (.7, 38), mode='wrap'); st /= st.std(); im = np.ones((S, S, 3), np.float32) * (.5 * (1 + .06 * st + .08 * n1))[..., None]; return im, h2n(st * .12 + n1 * .3, .3), .27 + .06 * n1 + .04 * st
    if name == 'plastic':
        sc = np.zeros((S, S), np.float32)
        for _ in range(260):
            p = r.uniform(0, S, 2); a = r.uniform(0, 6.28); l = r.uniform(10, 90); q = p + l * np.array([np.cos(a), np.sin(a)]); cv2.line(sc, tuple(map(int, p)), tuple(map(int, q)), float(r.uniform(.2, .9)), 1, cv2.LINE_AA)
        im = np.ones((S, S, 3), np.float32) * (.5 * (1 + .05 * n1 + .10 * sc))[..., None]; return im, h2n(n2 * .2 + sc * .4, .3), .42 + .07 * n1 + .15 * sc
    if name == 'woven':
        X, Y = np.meshgrid(np.arange(S), np.arange(S)); k = 2 * np.pi * 26 / S; a = np.sin(X * k); b = np.sin(Y * k); ch = ((np.floor(X * 26 / S) + np.floor(Y * 26 / S)) % 2); h = np.where(ch > 0, np.abs(np.sin(X * k / 2)), np.abs(np.sin(Y * k / 2)))
        im = np.ones((S, S, 3), np.float32) * (.5 * (.72 + .42 * h) * (1 + .06 * n1))[..., None]; return im, h2n(h * 2, .5), .7 + .1 * n1
    if name == 'poly':                                                                                              # crumpled plastic film: many sharp folds, smaller and smaller
        from scipy.interpolate import LinearNDInterpolator
        X, Y = np.meshgrid((np.arange(S) + .5) / S, (np.arange(S) + .5) / S); X, Y = X + noise(3, 3, 11) * .006, Y + noise(3, 3, 12) * .006; h = np.zeros((S, S), np.float32); sh = np.array([(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
        for n, am in ((34, 1.0), (150, .52), (620, .22)):                                                                # flat facets meeting in sharp creases
            p = r.random((n, 2)); z = r.normal(size=n); h += am * LinearNDInterpolator((p[None] + sh[:, None]).reshape(-1, 2), np.tile(z, 9))(X, Y).astype(np.float32)
        h = gaussian_filter(h, .8, mode='wrap'); h = (h - h.mean()) / h.std(); g = h - gaussian_filter(h, 9, mode='wrap'); im = np.ones((S, S, 3), np.float32) * (.5 * (1 + .05 * h + .42 * np.clip(g, -.5, .5)))[..., None]; return im, h2n(h, 5.2), .34 + .05 * n1
    if name == 'plain':
        im = np.ones((S, S, 3), np.float32) * (.5 * (1 + .03 * n1))[..., None]; return im, h2n(n1 * .2, .2), .55 + .05 * n1
    if name == 'newsprint':
        im = np.ones((S, S, 3), np.float32) * np.array([.70, .67, .60]); cols = 5; cw = S // cols
        for c in range(cols):
            y = r.integers(6, 30)
            while y < S - 20:
                t = r.random(); x0 = c * cw + 8; x1 = (c + 1) * cw - 8
                if t < .12:
                    h = int(r.integers(50, 130)); k = np.array([.42, .37, .33]) * r.uniform(.7, 1.2); blk = cv2.resize((r.uniform(.35, 1.5, (7, 7, 1)) * r.uniform(.8, 1.25, (7, 7, 3))).astype(np.float32), (x1 - x0, h), interpolation=cv2.INTER_CUBIC) * k; im[y:y + h, x0:x1] = blk[:im[y:y + h].shape[0]]; y += h + 10
                elif t < .26:
                    h = int(r.integers(10, 20)); x = x0
                    while x < x1 - 14: w = int(r.integers(12, 34)); cv2.rectangle(im, (x, y), (min(x + w, x1), min(y + h, S)), (.13, .12, .12), -1); x += w + 6
                    y += h + 9
                else:
                    for _ in range(int(r.integers(6, 22))):
                        x = x0
                        if y > S - 12: break
                        while x < x1 - 4: w = int(r.integers(4, 15)); im[y:y + 3, x:min(x + w, x1)] = (.34, .33, .31); x += w + 3
                        y += 7
                    y += 6
        im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), .7) * (1 + .05 * n1 + .02 * n2)[..., None]; return im, h2n(n1 * .6, .4), .9 + 0 * n1
    raise KeyError(name)


def build(args):
    name, ph, out = args; m = M[name]; src = m['src']
    if src.startswith('hero:'): return name, None
    if src.startswith('proc:'):
        alb, n, rough = proc(src[5:]); alb = np.clip(alb, 0, 1)
        lin = np.clip(alb, 0, 1) if m['norm'] else s2l(alb)
        if m['norm']: lin = np.clip(alb, 0, 1)
        nx, ny = n[..., 0], n[..., 1]
    else:
        d = os.path.join(ph, 'tex', src); f = lambda k: next(os.path.join(d, k + e) for e in ('.jpg', '.png') if os.path.exists(os.path.join(d, k + e)))
        lin = s2l(rd(f('diff'))); arm = rd(f('arm')); nn = rd(f('nor')) * 2 - 1; rough = arm[..., 1]; nx, ny = nn[..., 0], nn[..., 1]
        lin = lin * (0.55 + 0.45 * arm[..., :1]); L = lin @ np.array([.2126, .7152, .0722], np.float32)
        if m['norm']:
            keep = {'oldwood': .4, 'doorwood': .14, 'tabwood': .22, 'rustsheet': .75, 'metalpaint': .5, 'dirt': .5, 'cement': .2, 'crackcon': .2, 'bark2': .4, 'brickw': .6}.get(name, 0)          # paints stay strictly grey: compression turns a faint hue into blotches
            mean = lin.reshape(-1, 3).mean(0); c = lin / mean; g = (L / L.mean())[..., None]; q = c * keep + g * (1 - keep)
            con = {'paint': .9, 'metalpaint': 1.0, 'brickw': 1.2, 'mud': .26, 'doorwood': .8, 'rustsheet': .7}.get(name, 1.0); q = np.clip(1 + (q - 1) * con, 0.02, 1.98)
            if name == 'brickw': q = np.where(q < 1, 1 - (1 - q) * np.array([.58, .68, .75], np.float32), q); q = q / q.mean()          # whitewash has run into the joints, what is left of them is brown
            lin = q * .5
        else:
            lin = L[..., None] + (lin - L[..., None]) * m['sat']; lin = lin * m['gain']
    lin = np.clip(lin, 0, 1); alb8 = (l2s(lin) * 255 + .5).clip(0, 255).astype(np.uint8)
    nr = np.stack([nx * .5 + .5, ny * .5 + .5, np.clip(rough * m['rough'], .04, 1)], -1); nr8 = (nr * 255 + .5).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f'{out}/alb/{name}.png', alb8[..., ::-1]); cv2.imwrite(f'{out}/nrm/{name}.png', nr8[..., ::-1])
    return name, [float(x) for x in lin.reshape(-1, 3).mean(0)]


if __name__ == '__main__':
    ph, out = sys.argv[1:3]; os.makedirs(out + '/alb', exist_ok=True); os.makedirs(out + '/nrm', exist_ok=True); names = sys.argv[3:] or list(M)
    avgf = out + '/avg.json'; avg = json.load(open(avgf)) if os.path.exists(avgf) else {}
    with ProcessPoolExecutor(10) as ex:
        for n, a in ex.map(build, [(n, ph, out) for n in names]):
            if a: avg[n] = a
    json.dump(avg, open(avgf, 'w'), indent=0); print(len(avg), 'layers')
