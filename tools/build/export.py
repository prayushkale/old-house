"""Quantise scene.npz (+ baked light) into flat streams for pack.mjs.   export.py BUILD_DIR"""
import json, os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import M
from tone import Tone

d = sys.argv[1]; Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); bake = np.load(d + '/light.npz') if os.path.exists(d + '/light.npz') else None
LJ = json.load(open(d + '/light.json')) if os.path.exists(d + '/light.json') else dict(rooms={}, median={}, cast={}); tone = Tone(J, LJ['median'], LJ['cast']); LK = .06          # lamp light is stored as sqrt(x / LK)
# nearest to the start first, so the visitor can walk while the rest is still arriving
ORDER = ['front', 'yard', 'roof', 'garden', 'lane', 'far', 'shed', 'kitchen', 'porch', 'garage', 'corridor', 'bedroom', 'hall', 'store', 'cream', 'tq', 'purple', 'annexA', 'annexB', 'annexC']
LATE = {'lane#B': 'lane', 'lane#E': 'lane', 'roof#A': 'shed', 'roof#N': 'shed', 'roof#S': 'shed'}          # hardly seen from the gate: not waited for, they follow after these
raw = open(d + '/raw.bin', 'wb'); meshes = []; off = 0


def put(a):
    global off
    b = a.tobytes(); raw.write(b); o = off; off += len(b); return o


CUT = 24000          # larger meshes are cut into pieces in space, so that only the part in view is drawn


def pieces(I, c):
    if len(I) <= CUT: return [I]
    ax = int(np.argmax(np.ptp(c, 0))); s = np.argsort(c[:, ax], kind='stable'); h = len(s) // 2; a, b = np.sort(s[:h]), np.sort(s[h:]); return pieces(I[a], c[a]) + pieces(I[b], c[b])


def bits(ext, step): return 2 ** int(np.clip(np.ceil(np.log2(ext / step + 1)), 8, 16)) - 1          # steps needed for this precision


def panelight():
    """The corners of a window pane lie inside the frame, where no light reaches them: they take the light of the frame around them."""
    if bake is None: return {}
    V, own = [], {}
    for i in range(int(Z['n'])):
        name, g = Z[f'{i}/key']; k = f'{name}:{g}'
        if g != 'vl' or k not in bake or len(bake[k]) != len(Z[f'{i}/P']): continue
        P, N, fl, L = Z[f'{i}/P'], Z[f'{i}/N'], Z[f'{i}/A'][:, 1], bake[k]; own[i] = (P, N, fl == 5, L); ok = ~np.isin(fl, (1, 2, 5)) & (L[:, :3].sum(1) > 0); V.append(np.concatenate([P[ok], N[ok], L[ok]], 1))
    V = np.concatenate(V); T = cKDTree(V[:, :3]); out = {}
    for i, (P, N, m, L) in own.items():
        if not m.any(): continue
        L = np.array(L, float)
        for q in np.where(m)[0]:
            j = np.array(T.query_ball_point(P[q], .45), int); j = j[V[j, 3:6] @ N[q] > .85] if len(j) else j
            if not len(j): continue
            s = V[j, 6:9].sum(1); j = j[s >= np.quantile(s, .4)]; w = 1 / (np.linalg.norm(V[j, :3] - P[q], axis=1) + .05) ** 2; L[q] = np.maximum(L[q], (w[:, None] * V[j, 6:]).sum(0) / w.sum())
        out[i] = L
    return out


def borrowed(P, N, _t=[]):
    """What came into the house after the last bake takes its light from the nearest things that face the same way."""
    if bake is None: return np.full((len(P), 4), .25, np.float32)
    if not _t:
        V = []
        for i in range(int(Z['n'])):
            name, g = Z[f'{i}/key']; k = f'{name}:{g}'
            if g == 'vl' and k in bake and len(bake[k]) == len(Z[f'{i}/P']): L = bake[k]; ok = ~np.isin(Z[f'{i}/A'][:, 1], (1, 2, 5)) & (L[:, :3].sum(1) > 0); V.append(np.concatenate([Z[f'{i}/P'][ok], Z[f'{i}/N'][ok], L[ok]], 1))
        _t += [np.concatenate(V)]; _t += [cKDTree(_t[0][:, :3])]
    V, T = _t; r, j = T.query(P, 160); w = np.clip((V[j, 3:6] * N[:, None]).sum(2), .02, 1) ** 2 / (r + .04) ** 2; return ((w[..., None] * V[j, 6:]).sum(1) / w.sum(1, keepdims=True)).astype(np.float32)


PL = panelight(); items = []
for i in range(int(Z['n'])):
    name, g = Z[f'{i}/key']; items.append((ORDER.index(LATE[name]) + .5 if name in LATE else ORDER.index(name.split('#')[0]) if name.split('#')[0] in ORDER else (ORDER.index(J['nodes'][name]['room']) if name in J['nodes'] and J['nodes'][name]['room'] in ORDER else 50), 'lm vl ds dc gl'.split().index(g), str(name), str(g), i))
for _, _, name, g, i in sorted(items):
    P, N, T, U, C, A, I = (Z[f'{i}/{k}'] for k in 'PNTUCAI')
    if not len(I): continue
    wild = name.split('#')[0] in ('garden', 'far', 'lane', 'yard') and g in ('ds', 'vl'); lo, hi = P.min(0), P.max(0); ex = np.maximum(hi - lo, 1e-4); qp = bits(ex.max(), .003 if name == 'far' else .0008) if wild else 65535; p = np.zeros((len(P), 4), np.uint16); p[:, :3] = np.round((P - lo) / ex * qp)
    # shift each triangle island's texture coordinates by whole repeats so that 16 bits are plenty
    tl, th = T.min(0), T.max(0); te = np.maximum(th - tl, 1e-4); qt = bits(te.max(), 1 / 2048) if wild and g == 'ds' else 65535; t = np.round((T - tl) / te * qt).astype(np.uint16)
    n = np.zeros((len(N), 4), np.int8); n[:, :3] = np.round(np.clip(N, -1, 1) * 127)
    if g in ('lm', 'dc'): u = np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16)
    else:
        k = f'{name}:{g}'; L = bake[k] if bake is not None and k in bake and len(bake[k]) == len(P) else borrowed(P, N); L = PL.get(i, L); L = np.concatenate([tone(L[:, :3], P, N, A[:, 3].astype(int)), tone.lamp(L[:, 3:], P, N, A[:, 3].astype(int))], 1); leaf = A[:, 1] == 3; L[leaf, :3] *= 1.5               # the shade inside a tree is not as deep in the video as the light between flat cards
        if leaf.any(): c = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), (len(P), len(P))), False)[1]; w = np.bincount(c); few = leaf & (w[c] <= 16); L[few] = np.stack([np.bincount(c, L[:, k]) / w for k in range(4)], 1)[c][few]                          # one light per leaf: calmer and four times smaller
        m = np.clip(np.sqrt(np.clip(L[:, :3], 0, None).max(1) / 4), 1 / 255, 1); m = np.ceil(m * 255) / 255; rgb = np.sqrt(np.clip(L[:, :3] / (4 * m * m)[:, None], 0, 1)); u = np.empty((len(P), 4), np.uint8); u[:, :3] = np.round(rgb * 255); u[:, 3] = np.round(m * 255); u = u.view(np.uint16)
        if L.shape[1] > 3: n[:, 3] = np.round(np.sqrt(np.clip(L[:, 3] / LK, 0, 1)) * 127)
    cut = pieces(I, P[I].mean(1)); base = name if '#' in name else name + '#'
    for q, Q in enumerate(cut):          # the pieces keep the same grid of positions, so no gaps open between them
        o, K = np.unique(Q, return_inverse=True); W = P[o]
        meshes.append(dict(name=name if len(cut) == 1 else f'{base}~{q}', g=g, nv=len(o), ni=int(Q.size), lo=lo.round(5).tolist(), ex=ex.round(6).tolist(), bb=[W.min(0).round(3).tolist(), W.max(0).round(3).tolist()], tl=tl.round(5).tolist(), te=te.round(6).tolist(), qp=round(65535 / qp, 6), qt=round(65535 / qt, 6), pos=put(p[o]), nrm=put(n[o]), uv=put(t[o]), uv2=put(u[o]), col=put(C[o].astype(np.uint8)), mat=put(A[o].astype(np.uint8)), idx=put(K.astype(np.uint32).reshape(-1))))
raw.close(); J['meta']['light'] = LJ['rooms']; J['meta']['late'] = list(LATE)
mt = [dict(n=k, layer=v['layer'], metal=v['metal'], nrm=v['nrm'], spec=v['spec'], norm=int(v['norm'])) for k, v in M.items() if not v['dec']]
json.dump(dict(meshes=meshes, mats=mt, nodes=J['nodes'], rooms=J['rooms'], meta=J['meta'], col=J['col'], ramps=J['ramps']), open(d + '/raw.json', 'w')); print(len(meshes), 'meshes', round(off / 1e6, 1), 'MB raw')
