"""Per-vertex bakes -> light.npz (physical units).   vmerge.py BUILD_DIR
A vertex in a dim corner sees the window only a few times: its own reading is mostly noise. There the light comes from the volume of the room (volume.py)
times the vertex's own contact shadow; where the reading is sound, or clearly brighter than the volume knows, the reading stays."""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
from volume import GROUND, OPEN, Volume

d = sys.argv[1]; Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); W = np.array([.2126, .7152, .0722]); L = lambda n: np.load(f'{d}/{n}.npy'); o = 0; out = {}; where = []
acc = np.concatenate([L('vl_sky') + L('vl_sun'), (L('vl_lamp') @ W)[:, None]], 1).astype(np.float32); sd = np.hypot(L('vl_sky_sd'), L('vl_sun_sd')); ao = np.clip(L('vl_ao').mean(1), .03, 1).astype(np.float32)
for i in range(int(Z['n'])):
    g = str(Z[f'{i}/key'][1])
    if g in ('dc', 'gl', 'lm') or not len(Z[f'{i}/I']): continue
    where.append((i, o, len(Z[f'{i}/P']))); o += len(Z[f'{i}/P'])
assert o == len(acc), f'light for {len(acc)} vertices, geometry has {o}: bake again'
cat = lambda k: np.concatenate([Z[f'{i}/{k}'] for i, _, _ in where]); P, N, R = cat('P').astype(np.float32), cat('N').astype(np.float32), cat('A')[:, 3].astype(int); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); N[np.load(d + '/flip.npy')] *= -1          # the side the light was read on

V = Volume(J, L('pv_sky') + L('pv_sun'), L('pv_lamp')); v, inside = V.at(P, N); v *= ao[:, None]; own = np.array([r in OPEN for r in J['rooms']] + [False] * 256)[R]; doors = np.zeros(len(P), bool)
for i, o, m in where: doors[o:o + m] = str(Z[f'{i}/key'][0]) in J['nodes']
use = inside & (~own | doors); room = V.room(P + N * .11); sunk = use & (P[:, 2] < np.array([GROUND[k] for k, *_ in V.g] + [-9.])[room] + .004); acc[sunk, :3] = v[sunk]; sd[sunk] = .1 * (v[sunk] @ W)          # feet below the floor see the light under the house

# readings: outdoors, what is buried in masonry borrows from its neighbours; then everything is smoothed in a small like-facing neighbourhood
for i, o, m in where:
    I = Z[f'{i}/I']; E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); x = acc[o:o + m]; wild = ~use[o:o + m]
    for _ in range(3):
        l = x[:, :3] @ W + x[:, 3]; s = np.stack([np.bincount(E[:, 0], x[E[:, 1], c], m) for c in range(4)], 1); c = np.bincount(E[:, 0], minlength=m); av = s / np.maximum(c, 1)[:, None]; dk = wild & (l < .06 * (av[:, :3] @ W + av[:, 3])); x[dk] = av[dk] * .8
    p, n = P[o:o + m], N[o:o + m]; k = min(16, m); r, j = cKDTree(p).query(p, k, distance_upper_bound=.07, workers=-1); ok = j < m; j = np.where(ok, j, 0)
    w = np.where(ok, np.exp(-(np.where(ok, r, 0) / .03) ** 2), 0) * np.clip((n[:, None] * n[j]).sum(-1), 0, 1) ** 3 + 1e-9 * ok; w[:, 0] += .15; w /= w.sum(1, keepdims=True); acc[o:o + m] = (x[j] * w[..., None]).sum(1); sd[o:o + m] = np.sqrt((sd[o:o + m][j] ** 2 * w).sum(1))

lv, lr = np.maximum(v @ W, 1e-9), acc[:, :3] @ W; keep = np.ones(len(P), np.float32)
for r, (name, *_) in enumerate(V.g):
    q = np.where(use & (room == r))[0]
    if not len(q): continue
    b = np.round(np.log2(lv[q]) * 1.5).astype(int); b -= b.min(); fair = lr[q] < 4 * lv[q]; c = np.maximum(np.bincount(b, fair), 1e-9); noise = np.sqrt(np.bincount(b, sd[q] ** 2 * fair) / c) / np.maximum(np.bincount(b, lv[q] * fair) / c, 1e-9)      # typical error of a reading at this light level
    e = np.maximum(sd[q], noise[b] * lv[q]); t = .22 ** 2 / (.22 ** 2 + (e / lv[q]) ** 2); z = (lr[q] - lv[q]) / (e + .1 * lv[q]); keep[q] = np.maximum(t, np.clip((z - 2.5) / 2.5, 0, 1)); acc[q, :3] = acc[q, :3] * keep[q, None] + v[q] * (1 - keep[q, None])
    print(f'{name:9s} {len(q):7d} vertices  readings {lr[q].mean():.5f}  volume {lv[q].mean():.5f}  -> {(acc[q, :3] @ W).mean():.5f}   readings kept {keep[q].mean():.0%}')
for i, o, m in where: out[':'.join(map(str, Z[f'{i}/key']))] = acc[o:o + m].astype(np.float32)
for i in range(int(Z['n'])):                                  # glass: whichever side has more light shines through
    name, g = map(str, Z[f'{i}/key'])
    if g != 'gl' or not len(Z[f'{i}/P']): continue
    p, n = Z[f'{i}/P'].astype(np.float32), Z[f'{i}/N'].astype(np.float32); a, q = V.at(p, n); c, w = V.at(p, -n); e = np.where(((a @ W) > (c @ W))[:, None], a, c); e[~(q | w)] = .3; out[f'{name}:gl'] = np.concatenate([e, 0 * e[:, :1]], 1).astype(np.float32)
np.savez(d + '/light.npz', **out); print('vertex light mean', acc.mean(0), len(acc), 'vertices')
