"""Builds the whole scene and writes it to disk.  build.py OUT_DIR [module ...]"""
import importlib, json, multiprocessing, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mb import B, Buf

WALLS = ['front', 'back', 'annex']                                            # named wall faces come from here, everything else only reads them
MODS = WALLS + ['garden', 'garden:trees_w', 'garden:trees_e', 'decals', 'props_in', 'props_out', 'layout']
ROOMS = ['front', 'kitchen', 'bedroom', 'garage', 'corridor', 'hall', 'shed', 'cream', 'porch', 'lane', 'store', 'roof', 'purple', 'tq', 'annexA', 'annexB', 'annexC', 'yard', 'garden', 'far']


def call(m): n, _, f = m.partition(':'); return getattr(importlib.import_module(n), f or 'build')          # 'module' or 'module:function'
def mark(b): return dict(buf={k: (len(q.d['P']), q.n) for k, q in b.buf.items()}, charts=len(b.charts), col=len(b.col), ramps=len(b.ramps), nodes=set(b.nodes), meta={k: len(v) for k, v in b.meta.items()})


def part(m, b, pipe):
    """build one module on a copy of the walls and send back only what it added"""
    try:
        t = time.time(); o = mark(b); call(m)(b); D = {}
        for k, q in b.buf.items():
            i, n = o['buf'].get(k, (0, 0))
            if len(q.d['P']) > i: D[k] = {c: np.concatenate(v[i:]) for c, v in q.d.items()}; D[k]['I'] = D[k]['I'] - n
        assert b.rooms == ROOMS; pipe.send(dict(buf=D, charts=b.charts[o['charts']:], col=b.col[o['col']:], ramps=b.ramps[o['ramps']:], nodes={k: v for k, v in b.nodes.items() if k not in o['nodes']}, meta={k: v if k not in o['meta'] else v[o['meta'][k]:] for k, v in b.meta.items() if k not in o['meta'] or len(v) > o['meta'][k]}, t=time.time() - t))
    except BaseException: import traceback; pipe.send(traceback.format_exc())


def merge(b, d, base):
    off = len(b.charts) - base
    for k, q in d['buf'].items(): L = q['L']; L[L[:, 0] >= base, 0] += off; b.buf.setdefault(k, Buf()).add(q['P'], q['N'], q['T'], L, q['C'], q['A'], q['I'])
    b.charts += d['charts']; b.col += d['col']; b.ramps += d['ramps']; b.nodes.update(d['nodes'])
    for k, v in d['meta'].items(): b.meta[k] = b.meta[k] + v if isinstance(b.meta.get(k), list) else v


def split(d, most):
    """halve edges longer than `most` metres until none is left: light is stored per vertex and has to be able to change along a beam"""
    P = {k: v for k, v in d.items() if k != 'I'}; I = d['I'].astype(np.int64); kind = {k: v.dtype for k, v in P.items()}; P = {k: v.astype(np.float64) for k, v in P.items()}
    for _ in range(7):
        n = len(P['P']); E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); key = E[:, 0] * n + E[:, 1]; u, inv = np.unique(key, return_inverse=True); a, b = u // n, u % n; L = np.linalg.norm(P['P'][a] - P['P'][b], axis=1); cut = L > most
        if not cut.any(): break
        new = np.full(len(u), -1); new[cut] = n + np.arange(cut.sum())
        for k, v in P.items(): m = (v[a[cut]] + v[b[cut]]) / 2; m = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9) if k == 'N' else m; P[k] = np.concatenate([v, np.where(np.abs(v[a[cut]] - v[b[cut]]) > 0, m, v[a[cut]])])
        t = len(I); m = np.stack([new[inv[:t]], new[inv[t:2 * t]], new[inv[2 * t:]]], 1); out = []; c = (m >= 0) @ [1, 2, 4]; q = I[c == 0]; out.append(q)
        for r in range(3):                                      # rotate so that the first edge is the interesting one
            R = [(r + i) % 3 for i in range(3)]; v, e = I[:, R], m[:, R]; h = (e >= 0) @ [1, 2, 4]
            j = h == 1; out += [np.stack([v[j, 0], e[j, 0], v[j, 2]], 1), np.stack([e[j, 0], v[j, 1], v[j, 2]], 1)]
            j = h == 3; out += [np.stack([e[j, 0], v[j, 1], e[j, 1]], 1), np.stack([v[j, 0], e[j, 0], e[j, 1]], 1), np.stack([v[j, 0], e[j, 1], v[j, 2]], 1)]
        j = c == 7; v, e = I[j], m[j]; out += [np.stack([v[:, 0], e[:, 0], e[:, 2]], 1), np.stack([e[:, 0], v[:, 1], e[:, 1]], 1), np.stack([e[:, 2], e[:, 1], v[:, 2]], 1), e]; I = np.concatenate(out)
    r = {k: (np.round(v) if np.issubdtype(kind[k], np.integer) else v).astype(kind[k]) for k, v in P.items()}; r['I'] = I.astype(d['I'].dtype); return r


# the biggest meshes are cut up by place, so that less has to be loaded before the walk and less is drawn at once
CUT = dict(roof=lambda x, y: np.select([x > 8.4, (x > 3.05) & (y > 3.4), y > 4.2], ['#A', '#S', '#N'], ''), lane=lambda x, y: np.where(y > 3, '#B', ''), shed=lambda x, y: np.where(y > 2.6, '#B', ''))


def pieces(n, g, d):
    if n not in CUT or g not in ('vl', 'ds'): return [(n, d)]
    c = d['P'][d['I']].mean(1); t = CUT[n](c[:, 0], c[:, 1]); out = []
    for k in np.unique(t): u, j = np.unique(d['I'][t == k], return_inverse=True); out.append((n + str(k), {**{a: v[u] for a, v in d.items() if a != 'I'}, 'I': j.reshape(-1, 3).astype(d['I'].dtype)}))
    return out


LONG = dict(garden=9, far=9, yard=1.2, lane=.9, roof=1.2, front=.7)          # elsewhere .45 m


def main(out, mods):
    os.makedirs(out, exist_ok=True); b = B(); t0 = time.time()
    [b.rid(r) for r in ROOMS]; walls = [m for m in mods if m in WALLS or os.environ.get('SERIAL')]; rest = [m for m in mods if m not in walls]
    for m in walls: t = time.time(); n0 = sum(q.n for q in b.buf.values()); call(m)(b); print(f'{m:15s} {sum(q.n for q in b.buf.values()) - n0:8d} verts  {time.time() - t:5.1f} s')
    X = multiprocessing.get_context('fork'); base = len(b.charts); job = []
    for m in rest: r, w = X.Pipe(False); p = X.Process(target=part, args=(m, b, w), daemon=True); p.start(); w.close(); job.append((m, r, p))
    for m, r, p in job:
        d = r.recv(); p.join()
        if isinstance(d, str): sys.exit(f'{m} failed\n{d}')
        merge(b, d, base); print(f'{m:15s} {sum(len(q["P"]) for q in d["buf"].values()):8d} verts  {d["t"]:5.1f} s')
    k = b.pack(2048); pl = b.place; print(f'lightmap: {len(b.charts)} charts, scale {k:.3f}, use {pl["use"]:.2f}')
    D = {}; tot = {}; i = 0
    for (n0, g), q in sorted(b.buf.items()):
        d = q.cat(); d = split(d, LONG.get(str(n0).split('#')[0], .45)) if g in ('vl', 'ds') else d
        for n, d in pieces(str(n0), g, d): d['U'] = b.uv2(d['L']) if g in ('lm', 'dc') else np.zeros((len(d['P']), 2), np.float32); D.update({f'{i}/{k_}': v for k_, v in d.items()}); D[f'{i}/key'] = np.array([n, g]); tot[g] = tot.get(g, 0) + len(d['I']); i += 1
    np.savez(os.path.join(out, 'scene.npz'), n=i, charts=np.array(b.charts), pos=pl['pos'], wh=pl['wh'], sw=pl['sw'], k=pl['k'], **D)
    json.dump(dict(nodes=b.nodes, rooms=b.rooms, meta=b.meta, col=[c.round(4).tolist() for c in b.col], ramps=[c.round(4).tolist() for c in b.ramps]), open(os.path.join(out, 'scene.json'), 'w'))
    print('triangles', tot, 'total', sum(tot.values()), f'{time.time() - t0:.1f} s, {i} meshes, {len(b.col)} boxes')


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:] or MODS)
