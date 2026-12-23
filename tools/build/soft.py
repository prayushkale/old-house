"""Filled carrier bags, tied and open sacks, shelves full of clothes and hanging cloth, each settled by a cloth simulation.
blender -b --factory-startup -P soft.py -- OUT_DIR NAME...      names: bagH0-3 (hanging) bagS0-2 (standing) bagK0-3 (tied, lying) sackO0-1 (open) pile0-3 wad0-5 (single crumpled garments) drape0-2 sheet0-1
Writes NAME.npz with P, N, T, A (soft occlusion), S (piece), I for two levels of detail; metres, z up, origin at the knot / floor."""
import math, os, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; os.makedirs(out, exist_ok=True)
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def solid(kind, loc, sc, rot=(0, 0, 0), fr=15):
    if kind == 'ball': bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cube_add(size=2, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = sc
    if kind == 'box': m = o.modifiers.new('b', 'BEVEL'); m.width = .012; m.segments = 2
    bpy.ops.object.modifier_add(type='COLLISION'); o.collision.cloth_friction = fr; o.collision.thickness_outer = .004; return o


def noise(r, n=5):
    k = r.normal(0, 1, (n, 2)) * r.uniform(2, 7, (n, 1)); p = r.uniform(0, 6.3, n); w = r.uniform(.4, 1, n); return lambda u, v: sum(w[i] * np.sin(k[i, 0] * u + k[i, 1] * v + p[i]) for i in range(n)) / n ** .5


def settle(V, F, UV, rest=None, pin=None, frames=60, thin=False, shrink=0.0, bend=1.0, drag=2.0, sheets=None, budget=(1500, 520), name='x', smooth=2):
    sc = bpy.context.scene; me = bpy.data.meshes.new('c'); me.from_pydata([tuple(map(float, p)) for p in V], [], F); ob = bpy.data.objects.new('c', me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if rest is not None:
        ob.shape_key_add(name='Basis'); k = ob.shape_key_add(name='rest'); k.data.foreach_set('co', np.asarray(rest, np.float32).ravel()); k.value = 0
    if pin is not None: g = ob.vertex_groups.new(name='pin'); [g.add([int(i)], float(w), 'REPLACE') for i, w in pin]
    bpy.ops.object.modifier_add(type='CLOTH'); cl = ob.modifiers[-1]; s = cl.settings; s.quality = 8; s.mass = .12 if thin else .25; s.tension_stiffness = 28 if thin else 14; s.compression_stiffness = 28 if thin else 14; s.shear_stiffness = 9 if thin else 4; s.bending_stiffness = (.5 if thin else 2.2) * bend; s.bending_damping = 1; s.air_damping = drag; s.shrink_min = shrink
    if rest is not None: s.rest_shape_key = ob.data.shape_keys.key_blocks['rest']
    if pin is not None: s.vertex_group_mass = 'pin'; s.pin_stiffness = 6
    c = cl.collision_settings; c.use_self_collision = True; c.self_distance_min = .0055 if thin else .010; c.self_friction = 8; c.distance_min = .004 if thin else .007; c.collision_quality = 4
    sc.frame_end = frames; cl.point_cache.frame_end = frames
    for i in range(1, frames + 1): sc.frame_set(i)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); src = bpy.data.meshes.new_from_object(ev); bpy.data.objects.remove(ob); uv = src.uv_layers.new(name='u'); vi = np.empty(len(src.loops), int); src.loops.foreach_get('vertex_index', vi); uv.data.foreach_set('uv', np.array(UV)[vi].ravel().astype(np.float32)); ob = bpy.data.objects.new('h', src); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    sh = np.zeros(len(V), int) if sheets is None else np.asarray(sheets); at = src.attributes.new('sheet', 'FLOAT', 'POINT'); at.data.foreach_set('value', sh.astype(np.float32))
    if smooth: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.vertices_smooth(factor=.5, repeat=smooth); bpy.ops.object.mode_set(mode='OBJECT')
    sb = ob.modifiers.new('s', 'SUBSURF'); sb.levels = 1; bpy.ops.object.modifier_apply(modifier='s'); src = ob.data; src.polygons.foreach_set('use_smooth', [True] * len(src.polygons)); nv = len(src.vertices); SH = np.empty(nv, np.float32); src.attributes['sheet'].data.foreach_get('value', SH); hv = np.array([v.normal for v in src.vertices]); kd = KDTree(nv); [kd.insert(v.co, v.index) for v in src.vertices]; kd.balance()
    bv = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get()); r = np.random.default_rng(7); d = r.normal(size=(48, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; res = {}
    for l, bud in enumerate(budget):
        o = ob.copy(); o.data = ob.data.copy(); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, bud / (len(src.polygons) * 2)); md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); w = o.data; w.calc_loop_triangles()
        P = np.array([v.co for v in w.vertices]); N = np.array([v.normal for v in w.vertices]); Q = []; Sx = []
        for p_, n_ in zip(P, N):
            f = kd.find_n(Vector(p_), 6); q = [hv[j] for _, j, _ in f if hv[j] @ n_ > .2] or [n_]; Q.append(np.mean(q, 0)); Sx.append(round(float(SH[f[0][1]])))
        N = np.array(Q); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); T = np.zeros((len(P), 2)); ly = w.uv_layers[0].data
        for lp in w.loops: T[lp.vertex_index] = ly[lp.index].uv
        occ = lambda p, q: sum(bv.ray_cast(Vector(p) + Vector(q) * .007 + Vector(e) * .003, Vector(e), .28)[0] is None and (e[2] > -.2 or p[2] + e[2] * .28 > -9) for e in (d * np.sign(d @ q)[:, None])) / len(d)
        A = np.array([occ(p, q) for p, q in zip(P, N)]); I = np.array([t.vertices for t in w.loop_triangles])
        res.update({f'P{l}': P.astype(np.float32), f'N{l}': N.astype(np.float32), f'T{l}': T.astype(np.float32), f'A{l}': A.astype(np.float32), f'S{l}': np.array(Sx, np.int32), f'I{l}': I.astype(np.int32)})
    lo, hi = P.min(0), P.max(0); np.savez(f'{out}/{name}.npz', **res); print(name, 'size', np.round(hi - lo, 3), 'low', np.round(lo, 3), 'tris', [len(res[f'I{l}']) for l in (0, 1)], 'ao', round(float(res['A0'].mean()), 2), flush=True)


def tube(nu, nv): return [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)]


def bag(name, seed, W, H, kind, dp=.55, n=6, boxy=.3):
    """a bag of flat width W and height H around hidden contents. row 0 = bottom seam, last row = mouth"""
    r = np.random.default_rng(seed); nu, nv = 56, 46; th = np.linspace(0, 2 * np.pi, nu, endpoint=False); t = np.linspace(0, 1, nv)[:, None]; per = 2 * W; ax = W * .40; by = ax * dp; q = (np.abs(np.cos(th)) ** 2.6 + np.abs(np.sin(th)) ** 2.6) ** (-1 / 2.6); f = noise(r); hang = kind == 'H'; Hb = H * {'H': .80, 'S': .80, 'K': .74, 'O': .84}[kind]
    # contents
    zf = 0; hc = Hb * {'H': .74, 'S': .62, 'K': .72, 'O': .60}[kind]
    for i in range(n):
        s = np.array([r.uniform(.26, .46) * ax, r.uniform(.40, .62) * by, r.uniform(.16, .30) * hc]); p = np.array([r.uniform(-1, 1) * (ax * .84 - s[0]), r.uniform(-1, 1) * (by * .80 - s[1]), s[2] + .012 + (hc - 2 * s[2]) * (i + r.uniform(0, .6)) / n]); k = 1 - .35 * (p[2] / hc) ** 2; solid('box' if r.random() < boxy else 'ball', (p[0] * k, p[1] * k, p[2]), s * (1 if r.random() > .3 else .9), (r.normal(0, .3), r.normal(0, .3), r.uniform(0, 3)))
    solid('ball', (0, 0, hc * .42), (ax * .66, by * .64, hc * .40))
    if not hang: solid('box', (0, 0, -.05), (2, 2, .05), fr=30)
    s_ = t * H; body = sm(t / .16); mouth = {'H': .84, 'K': .80, 'S': 1.01, 'O': 1.01}[kind]
    k = np.where(t < mouth, sm((mouth - t) / .34), 0); g = .05 if kind in 'HK' else {'S': .72, 'O': .92}[kind]; gx = g + (1 - g) * k; gy = (.05 if kind in 'HK' else {'S': .10, 'O': .86}[kind]); gy = gy + (1 - gy) * k; fr = np.clip((t - mouth) / (1 - mouth + 1e-6), 0, 1) * (.34 if kind in 'HK' else 0)
    wr = 1 + .05 * f(th[None] * 1.3, t * 3); X = ax * q * np.cos(th) * (gx + fr) * wr * (1 + .06 * (1 - body)); Y = by * q * np.sin(th) * (np.maximum(gy, 0) + fr) * wr * (.12 + .88 * body); Z = .006 + s_ * (Hb / (H * mouth)) * 1
    P = np.stack([X, Y, np.broadcast_to(Z, X.shape)], -1).reshape(-1, 3); u = (np.arange(nu) + .5) / nu; cx, cy = ax * q * np.cos(th), by * q * np.sin(th); k = per / np.hypot(np.diff(np.append(cx, cx[0])), np.diff(np.append(cy, cy[0]))).sum()      # cut pattern: a straight tube as wide as the sheet
    R = np.stack(np.broadcast_arrays(cx * k, cy * k, s_), -1).reshape(-1, 3)
    F = tube(nu, nv); c = len(P); P = np.concatenate([P, [[0, 0, .006]]]); R = np.concatenate([R, [[0, 0, 0]]]); F += [(c, (i + 1) % nu, i) for i in range(nu)]
    UV = np.stack([np.broadcast_to(u * per, (nv, nu)), np.broadcast_to(s_, (nv, nu))], -1).reshape(-1, 2); UV = np.concatenate([UV, [[W / 2, -W * .3]]])
    jm = int(round(mouth * (nv - 1))) if kind in 'HK' else nv - 1; ring = [jm * nu + i for i in range(nu)]; pin = [(i, 1.0) for i in ring] if kind in 'HS' else None
    if kind == 'K': pin = [(i, .35) for i in ring]
    settle(P, F, UV, rest=R, pin=pin, frames=46 if kind != 'O' else 60, thin=True, shrink=.05 if kind != 'O' else .02, bend=1.0, name=name, budget=(1700, 620), smooth=1)
    if hang or kind == 'K':                                                                                          # origin at the knot for hanging bags
        z = dict(np.load(f'{out}/{name}.npz')); zk = float(Z[jm, 0])
        if hang:
            for l in (0, 1): z[f'P{l}'][:, 2] -= zk
        np.savez(f'{out}/{name}.npz', **z)


def pile(name, seed, w=.92, d=.40, m=9, core=.0):
    """clothes stuffed into a shelf compartment, one coloured piece on top of the other"""
    r = np.random.default_rng(seed); solid('box', (0, 0, -.05), (2, 2, .05), fr=30); [solid('box', (s * (w / 2 + .1), 0, .6), (.1, d, .7), fr=2) for s in (-1, 1)]; [solid('box', (0, s * (d / 2 + .1), .6), (w, .1, .7), fr=2) for s in (-1, 1)]
    if core: solid('ball', (r.uniform(-.1, .1), .04, core * .4), (w * .34, d * .30, core * .5))
    n = 24; V = []; Fc = []; UV = []; Sh = []
    for q in range(m):
        u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n)); f, g, h = noise(r), noise(r), noise(r); s = r.uniform(.38, .56); asp = r.uniform(.6, 1); k = .60; x, y = u * s * k, v * s * asp * k; z = .10 * f(u * 1.6, v * 1.6) + .06 * g(u * 3, v * 3); t = r.uniform(0, 6.28); x, y = x + .05 * h(u, v), y + .05 * f(v, u); X = x * math.cos(t) - y * math.sin(t); Y = x * math.sin(t) + y * math.cos(t); X = X + r.uniform(-1, 1) * (w / 2 - np.abs(X).max() * .8); Y = np.clip(Y * .9 + r.uniform(-1, 1) * .05, -d / 2 + .02, d / 2 - .02); X = np.clip(X, -w / 2 + .02, w / 2 - .02); b = len(V)
        V += list(np.stack([X.ravel(), Y.ravel(), (z - z.min()).ravel() + core + .03 + (q // 2) * .13], 1)); UV += list(np.stack([(u.ravel() + .5) * s + q * .37, (v.ravel() + .5) * s * asp + q * .21], 1)); Sh += [q] * (n * n)
        for j in range(n - 1):
            for i in range(n - 1): c = b + j * n + i; Fc.append((c, c + 1, c + n + 1, c + n))
    settle(np.array(V), Fc, UV, frames=95, shrink=-.26, bend=.32, drag=1.2, sheets=Sh, budget=(3600, 1500), name=name)


def wad(name, seed, w=.26, d=.20, h=.15, grow=.34, lumps=4, bend=.4):
    """one garment or quilt scrunched up into a soft heap: a closed skin with far too much cloth for what it covers"""
    r = np.random.default_rng(seed); solid('box', (0, 0, -.05), (2, 2, .05), fr=30); nu, nv = 50, 34; th = np.linspace(0, 2 * np.pi, nu, endpoint=False)[None]; ph = np.linspace(0, np.pi, nv)[:, None]
    for i in range(lumps): s = np.array([r.uniform(.20, .34) * w, r.uniform(.22, .36) * d, r.uniform(.24, .40) * h]); solid('ball', (r.uniform(-1, 1) * (w * .40 - s[0]), r.uniform(-1, 1) * (d * .40 - s[1]), min(s[2] + r.uniform(0, .35) * h, h * .92 - s[2])), s, (0, r.normal(0, .3), r.uniform(0, 3)), fr=8)
    f, g, q = noise(r, 6), noise(r, 6), noise(r, 7); k = 1 + .10 * f(np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph) + np.cos(ph)) + .07 * g(np.cos(th) * 1.8, np.sin(th) * 1.8 + 2 * np.cos(ph)) + .05 * q(np.cos(th) * 3 + np.cos(ph) * 2, np.sin(th) * 3)
    X = w * .5 * np.sin(ph) * np.cos(th) * k; Y = d * .5 * np.sin(ph) * np.sin(th) * k; Z = h * .55 * (1 - np.cos(ph) * np.ones_like(th)) * (.8 + .2 * k) + .012; P = np.stack([X, Y, Z], -1).reshape(-1, 3); P[:, 2] = np.maximum(P[:, 2], .010); UV = np.stack([np.broadcast_to(th / 6.283 * np.pi * (w + d) / 2, X.shape), np.broadcast_to(ph / np.pi * (h + (w + d) / 4) * 1.4, X.shape)], -1).reshape(-1, 2)
    settle(P, tube(nu, nv), UV, frames=64, shrink=-grow, bend=bend, drag=1.6, name=name, budget=(1100, 420), smooth=1)


def grid(nu, nv): return [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]


def drape(name, seed, W, L, squeeze=.62, off=.52, thin=False):
    """cloth thrown over a line along x at z = 0"""
    r = np.random.default_rng(seed); nu, nv = 40, 64; u, v = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(0, 1, nv)); f, g = noise(r), noise(r); s = (v - off) * L; y = np.where(s > 0, 1, -1) * (.008 + .035 * np.minimum(np.abs(s) / .3, 1)); amp = .5 * W * (1 - squeeze) ** .5 / 5; X = u * W * squeeze + .012 * g(u * 2, v * 2); Y = y + amp * .5 * np.sin(u * 5.2 * np.pi * 2 + r.uniform(0, 6) + .8 * np.sin(v * 5)) * np.minimum(np.abs(s) / .12, 1) + .006 * f(u, v); Z = -np.abs(s)
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); R = np.stack([u * W, 0 * u, s], -1).reshape(-1, 3); UV = np.stack([u + .5, v], -1).reshape(-1, 2); pin = [(i, 1.0) for i in np.nonzero((np.abs(s) < L / nv * .8).ravel())[0]]
    settle(P, grid(nu, nv), UV, rest=R, pin=pin, frames=80, bend=.03, name=name, budget=(1500, 560), thin=thin)


def sheet(name, seed, W, L, top=.22, thin=True):
    """plastic sheet bunched together at the top edge, hanging free"""
    r = np.random.default_rng(seed); nu, nv = 54, 60; u, v = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(0, 1, nv)); f, g = noise(r), noise(r); k = top + (.55 - top) * np.sqrt(v); X = u * W * k + .02 * g(u * 2, v * 2); Y = .055 * np.sin(u * 3.4 * np.pi * 2 + 1 + .9 * np.sin(v * 4)) * (.35 + .65 * v) + .02 * f(u * 2, v * 3); Z = -v * L
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); R = np.stack([u * W, 0 * u, -v * L * (1 + .12 * u)], -1).reshape(-1, 3); UV = np.stack([(u + .5) * W, v * L], -1).reshape(-1, 2); pin = [(i, 1.0) for i in range(nu)]
    settle(P, grid(nu, nv), UV, rest=R, pin=pin, frames=70, bend=2.0, name=name, budget=(1600, 600), thin=thin)


JOB = dict(bagH0=lambda n: bag(n, 11, .32, .46, 'H'), bagH1=lambda n: bag(n, 12, .36, .56, 'H', dp=.62, n=8), bagH2=lambda n: bag(n, 13, .28, .50, 'H', dp=.5, n=6, boxy=.6), bagH3=lambda n: bag(n, 14, .40, .54, 'H', dp=.66, n=9, boxy=.1),
           bagS0=lambda n: bag(n, 21, .30, .44, 'S', dp=.46, n=6), bagS1=lambda n: bag(n, 22, .34, .42, 'S', dp=.6, n=7), bagS2=lambda n: bag(n, 23, .27, .46, 'S', dp=.42, n=6, boxy=.7),
           bagK0=lambda n: bag(n, 31, .44, .56, 'K', dp=.8, n=9, boxy=.1), bagK1=lambda n: bag(n, 32, .52, .60, 'K', dp=.72, n=10, boxy=.2), bagK2=lambda n: bag(n, 33, .36, .52, 'K', dp=.8, n=8), bagK3=lambda n: bag(n, 34, .30, .40, 'K', dp=.7, n=6, boxy=.5),
           sackO0=lambda n: bag(n, 41, .42, .58, 'O', dp=.82, n=9, boxy=.1), sackO1=lambda n: bag(n, 42, .36, .46, 'O', dp=.7, n=7, boxy=.3),
           pile0=lambda n: pile(n, 51, m=8), pile1=lambda n: pile(n, 52, m=9, core=.09), pile2=lambda n: pile(n, 53, m=10, core=.14), pile3=lambda n: pile(n, 54, w=.55, d=.45, m=6),
           wad0=lambda n: wad(n, 81, .30, .22, .16, .30, 3, .9), wad1=lambda n: wad(n, 82, .34, .22, .14, .34, 4, .8), wad2=lambda n: wad(n, 83, .27, .24, .18, .32, 3, .9), wad3=lambda n: wad(n, 84, .36, .30, .21, .30, 6, .8), wad4=lambda n: wad(n, 85, .30, .22, .12, .40, 3, .7), wad5=lambda n: wad(n, 86, .32, .24, .17, .36, 5),
           drape0=lambda n: drape(n, 61, .58, 1.15), drape1=lambda n: drape(n, 62, .50, .95, squeeze=.5, off=.42), drape2=lambda n: drape(n, 63, .9, 1.3, squeeze=.75, off=.55),
           sheet0=lambda n: sheet(n, 71, 1.15, 1.55), sheet1=lambda n: sheet(n, 72, 1.5, 1.2, top=.5))
for n in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: JOB[n](n)
    except Exception as e: import traceback; traceback.print_exc(); print(n, 'FAILED', e, flush=True)
