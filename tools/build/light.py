"""Raw bakes -> web lightmaps.   light.py BUILD_DIR OUT_DIR
lm.webp  daylight, sqrt of the brightness per room     lc.webp  its colour       ld.webp  brightness ratios of the three tilted bases
lp.webp  lamps, the same way                           lq.webp  their colour      (apart, because WebP is coarse with colour in dark places)
The level comes from the plain pass, the three tilted ones only say where the light comes from."""
import json, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oidn import denoise
from tone import Tone

d, out = sys.argv[1:3]; Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); os.makedirs(out, exist_ok=True)
ld = lambda n: np.load(f'{d}/lm_{n}.npy').astype(np.float32) if os.path.exists(f'{d}/lm_{n}.npy') else None
L = [ld(f'sky_{i}') + ld(f'sun_{i}') for i in range(4)]; R = L[0].shape[0]; k = R / 2048.
pos, wh, sw = Z['pos'], Z['wh'], Z['sw']; n = len(pos); room = np.zeros(n, int); AF, NC = np.zeros((n, 3, 3), np.float32), np.zeros((n, 3), np.float32)     # chart: atlas position -> place in the house
for i in range(int(Z['n'])):
    if str(Z[f'{i}/key'][1]) != 'lm': continue
    c = Z[f'{i}/L'][:, 0].astype(int); room[c] = Z[f'{i}/A'][:, 3]; p, u, nn = Z[f'{i}/P'].astype(np.float64), Z[f'{i}/U'].astype(np.float64), Z[f'{i}/N']; o = np.argsort(c, kind='stable'); cu, st = np.unique(c[o], return_index=True)
    for k0, a, b in zip(cu, st, [*st[1:], len(o)]): j = o[a:b]; AF[k0] = np.linalg.lstsq(np.c_[u[j], np.ones(len(j))], p[j], rcond=None)[0]; NC[k0] = nn[j].mean(0)
size = np.where(sw[:, None], wh[:, ::-1], wh)
# chart index image; one texel of padding belongs to its chart so filtering stays inside
idx = np.full((R, R), -1, np.int32)
for i in np.argsort(-size.prod(1)): (x, y), (w, h) = pos[i] * k, size[i] * k; idx[int(y) - 1 if y >= 1 else 0:int(np.ceil(y + h)) + 1, int(x) - 1 if x >= 1 else 0:int(np.ceil(x + w)) + 1] = i
rng = np.random.default_rng(1); col = rng.uniform(.15, .95, (n + 1, 3)).astype(np.float32); nr = rng.normal(size=(n + 1, 3)).astype(np.float32); nr /= np.linalg.norm(nr, axis=1, keepdims=True); A, N = col[idx], nr[idx]


def fill(im, hit, it=5):
    """grow valid texels outward, never across charts"""
    im = im * hit[..., None]; h = hit.astype(np.float32)
    for _ in range(it):
        s = np.zeros_like(im); w = np.zeros_like(h)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): q = np.roll(h, (dy, dx), (0, 1)) * (np.roll(idx, (dy, dx), (0, 1)) == idx); s += np.roll(im, (dy, dx), (0, 1)) * q[..., None]; w += q
        g = (h == 0) & (w > 0); im[g] = s[g] / w[g][:, None]; h[g] = 1
    return im


def even(im, it):
    """mean colour of the neighbourhood, never across charts: the hue of the light changes slowly, what looks like stains in it is noise"""
    for _ in range(it):
        s = im.copy(); w = np.ones(im.shape[:2], np.float32)
        for q in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): g = np.roll(idx, q, (0, 1)) == idx; s += np.roll(im, q, (0, 1)) * g[..., None]; w += g
        im = s / w[..., None]
    return im


P = ld('lamp_3'); P = np.zeros_like(L[0]) if P is None else P
hit = np.load(d + '/lm_cover.npy') if os.path.exists(d + '/lm_cover.npy') else L[0].max(2) > 0
hit = hit & (sum(L, P).max(2) > 0)                 # texels buried in masonry never see light: fill them from beside


def clean(im): m = np.percentile(im[hit], 99.9) if hit.any() else 1; return np.maximum(denoise(np.minimum(fill(im, hit), m * 4), b'RT', A, N), 0)


L = [clean(x) for x in L]; W = lambda x: x @ np.array([.2126, .7152, .0722], np.float32); E = L[3]; b3 = np.maximum(W(L[0] + L[1] + L[2]) / 3, 1e-5)
rat = np.clip(np.stack([W(x) for x in L[:3]], -1) / b3[..., None] / 2, 0, 1); P = clean(P); e = W(E)
used = np.where(idx.ravel() >= 0)[0]; ci = idx.ravel()[used]; uv = np.stack([(used % R + .5) / R, (used // R + .5) / R, np.ones(len(used))], 1).astype(np.float32); at = np.einsum('ni,nij->nj', uv, AF[ci])
med, cast = {}, {}
for r, k in enumerate(J['rooms']):
    m = np.isin(idx, np.where(room == r)[0]) & hit
    if m.any(): med[k] = float(np.median(e[m])); c = (E[m] + 2e-5) / (e[m] + 2e-5)[:, None]; cast[k] = [float(x) for x in c.mean(0) / W(c.mean(0))]
tone = Tone(J, med, cast); E.reshape(-1, 3)[used] = tone(E.reshape(-1, 3)[used], at, NC[ci], room[ci]); P.reshape(-1, 3)[used] = tone.lamp(P.reshape(-1, 3)[used], at, NC[ci], room[ci]); e = W(E)
nrm = len(J['rooms']); sc = {}; S = np.ones((n + 1, 2), np.float32)
for r in range(nrm):
    m = np.isin(idx, np.where(room == r)[0]) & (idx >= 0)
    if not m.any(): continue
    a = float(np.clip(np.percentile(e[m], 99.7) * 1.1, .004, 6)); q = float(np.clip(np.percentile(W(P[m]), 99.8) * 1.1, 1e-5, 40)); sc[J['rooms'][r]] = [round(a, 6), round(q, 7), round(float(np.median(e[m])), 6)]; S[:-1][room == r] = a, q
s = S[idx]; enc = lambda x, t: (np.sqrt(np.clip(x / t, 0, 1)) * 255 + .5).astype(np.uint8); free = idx < 0
def hue(x, it=5):
    h = np.clip((x + 1e-7) / (x.max(2, keepdims=True) + 1e-7), 0, 1); y = even(even(h * np.sqrt(np.maximum(W(x), 1e-7))[..., None], 1), it); h = y / np.maximum(y.max(2, keepdims=True), 1e-9); v = ~free; h[free] = 0          # weighted towards the lighter texels; gaps take the colour of the nearest chart so that nothing white creeps in at the seams
    for _ in range(3): w = cv2.blur(v.astype(np.float32), (3, 3)); q = cv2.blur((h * v[..., None]).astype(np.float32), (3, 3)); g = ~v & (w > .01); h[g] = q[g] / w[g][:, None]; v = v | g
    h[~v] = 1; return h.astype(np.float32)
small = lambda x, n: cv2.resize(x, (R // n, R // n), interpolation=cv2.INTER_AREA)
save = lambda f, x, q: cv2.imwrite(f'{out}/{f}.webp', x if x.ndim == 2 else x[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q]); u8 = lambda x: (x * 255 + .5).astype(np.uint8)
save('lm', enc(e, s[..., 0]), 93); save('lc', u8(small(hue(E), 2)), 95); save('ld', u8(small(rat, 2)), 92); save('lp', enc(small(W(P), 2), small(s, 2)[..., 1]), 93); save('lq', u8(small(hue(P), 4)), 95)
json.dump(dict(rooms=sc, median=med, cast=cast), open(d + '/light.json', 'w'), indent=0); print('\n'.join(f'{k:9s} raw median {med[k]:.6f}  cast {np.round(cast[k], 2)}  -> scale {v[0]:.4f}  lamp scale {v[1]:.4f}  median {v[2]:.4f}' for k, v in sc.items())); print('lightmap', [round(os.path.getsize(f'{out}/{f}.webp') / 1e3) for f in ('lm', 'lc', 'ld', 'lp', 'lq')], 'kB')
