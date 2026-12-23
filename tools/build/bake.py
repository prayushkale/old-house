"""Cycles light bake.   blender -b --factory-startup -P bake.py -- BUILD_DIR RES MODE@SPP [MODE@SPP ...]
MODE  lm:PASS:BASIS   lightmap atlas   PASS sky|sun|lamp  BASIS 0..2 (tilted) or 3 (flat)
      vl:PASS         per-vertex light for everything outside the atlas (three samples of the surface per vertex), PASS also ao: contact shadow
      pv:PASS         light in the air, a grid of points per room (volume.py)
Values are irradiance / pi for the stated light, sun = bounced light only (its direct part is drawn live)."""
import json, math, os, sys, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import M

d, RES, *MODES = sys.argv[sys.argv.index('--') + 1:]; RES = int(RES); t0 = time.time()
Z = np.load(d + '/scene.npz'); J = json.load(open(d + '/scene.json')); avg = {}
for p in ('~/.cache/old-house/tex/avg.json', '~/.cache/old-house/hero/avg.json'):
    p = os.path.expanduser(p); avg.update(json.load(open(p)) if os.path.exists(p) else {})
lay = np.full((256, 3), .5); [lay.__setitem__(v['layer'], avg.get(k, [.5, .5, .5])) for k, v in M.items()]
SUN = np.array([-.552, -.515, .656]); SUN /= np.linalg.norm(SUN); S_SUN = 5.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 10; cy.diffuse_bounces = 8; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.sampling_pattern = 'TABULATED_SOBOL'; sc.render.threads_mode = 'AUTO'


def card():
    """use the graphics card when Cycles finds one (CPU=1 forbids it)"""
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in () if os.environ.get('CPU') else ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: p.compute_device_type = t; p.get_devices()
        except Exception: continue
        if any(x.type == t for x in p.devices): [setattr(x, 'use', x.type == t) for x in p.devices]; return 'GPU'
    return 'CPU'


cy.device = card(); print('device', cy.device, flush=True)


def nodes(m):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return t, t.nodes, t.links


def diffuse(name, normal=None, img=None):
    """albedo from the vertex colour; a constant tangent-space normal is applied to the baked point only"""
    m = bpy.data.materials.new(name); t, N, L = nodes(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; bs = N.new('ShaderNodeBsdfDiffuse'); o = N.new('ShaderNodeOutputMaterial'); L.new(a.outputs['Color'], bs.inputs['Color']); L.new(bs.outputs[0], o.inputs['Surface'])
    if normal is not None:
        nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'uv2'; nm.inputs['Color'].default_value = (*(np.array(normal) * .5 + .5), 1); lp = N.new('ShaderNodeLightPath'); L.new(lp.outputs['Is Camera Ray'], nm.inputs['Strength']); L.new(nm.outputs[0], bs.inputs['Normal'])
    if img is not None: ti = N.new('ShaderNodeTexImage'); ti.image = img; N.active = ti; ti.select = True
    return m


def glass(name):
    m = bpy.data.materials.new(name); t, N, L = nodes(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; b = N.new('ShaderNodeBsdfTransparent'); o = N.new('ShaderNodeOutputMaterial'); L.new(a.outputs['Color'], b.inputs['Color']); L.new(b.outputs[0], o.inputs['Surface']); return m


def leafmat():
    m = bpy.data.materials.new('leaf'); t, N, L = nodes(m); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; u = N.new('ShaderNodeAttribute'); u.attribute_name = 'cov'; b = N.new('ShaderNodeBsdfDiffuse'); tl = N.new('ShaderNodeBsdfTranslucent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; tr = N.new('ShaderNodeBsdfTransparent'); m2 = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial')
    for s in (b, tl): L.new(a.outputs['Color'], s.inputs['Color'])
    L.new(b.outputs[0], mx.inputs[1]); L.new(tl.outputs[0], mx.inputs[2]); L.new(u.outputs['Fac'], m2.inputs[0]); L.new(tr.outputs[0], m2.inputs[1]); L.new(mx.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], o.inputs['Surface']); return m


def emit(name, s, col=(1, .97, .9)):
    m = bpy.data.materials.new(name); t, N, L = nodes(m); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s; o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs['Surface']); return m


def mesh(name, P, I, C, U=None, N=None, cov=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); n = len(I); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(n, bool))
    c = me.color_attributes.new('alb', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    if cov is not None: q = me.attributes.new('cov', 'FLOAT', 'POINT'); q.data.foreach_set('value', cov.astype(np.float32))
    if U is not None: u = me.uv_layers.new(name='uv2'); u.data.foreach_set('uv', U[I.ravel()].astype(np.float32).ravel())
    me.update(); me.validate(clean_customdata=False)
    if N is not None: me.normals_split_custom_set_from_vertices(N.astype(np.float32))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


# ---- gather
FLIP = np.load(d + '/flip.npy')                                              # facing.py: loose pieces whose open side is their back
G = {'lm': [], 'vl': [], 'pane': [], 'leaf': [], 'lamp': []}; where = []; nv = 0
for i in range(int(Z['n'])):
    name, g = Z[f'{i}/key']; P, N, U, C, A, I = (Z[f'{i}/{k}'] for k in 'PNUCAI'); alb = np.clip((C[:, :3] / 255.) ** 2 * lay[A[:, 0]] * 2, .02, .88); fl = A[I[:, 0], 1]
    if g in ('dc', 'gl') or not len(I): continue
    if g == 'lm': G['lm'].append((P, I, alb, U, N)); continue
    where.append((i, nv, len(P))); nv += len(P); nd = J.get('nodes', {}).get(str(name), {})
    if 'bake' in nd:                                                          # stands open while the light is computed, as in the footage; its own vertices are still read where the leaf is shown
        w_ = math.radians(nd['bake'] - nd['now']); Rz = np.array([[math.cos(w_), -math.sin(w_), 0], [math.sin(w_), math.cos(w_), 0], [0, 0, 1]]); pv_ = np.array(nd['p']); P, N = (P - pv_) @ Rz.T + pv_, N @ Rz.T
    G['vl'].append((P, I[(fl != 1) & (fl != 2) & (fl != 5) & (fl != 3)], alb, U, N))
    for k, f in (('lamp', (1,)), ('pane', (2, 5)), ('leaf', (3,))):
        q = np.isin(fl, f)
        if not q.any(): continue
        G[k].append((P, I[q], np.sqrt(alb * 1.0) if k == 'pane' else alb, U, N))


def cat(L):
    o = np.cumsum([0] + [len(x[0]) for x in L]); return [np.concatenate([x[0] for x in L]), np.concatenate([x[1] + k for x, k in zip(L, o)]), *(np.concatenate([x[j] for x in L]) for j in (2, 3, 4))]


O = {}
for k, L in G.items():
    if L: P, I, C, U, N = cat(L); O[k] = mesh(k, P, I, C, U if k == 'lm' else None, N, np.full(len(P), .42) if k == 'leaf' else None)
print('geometry', {k: len(v.data.polygons) for k, v in O.items()}, f'{time.time() - t0:.1f}s', flush=True)
if 'pane' in O: O['pane'].data.materials.append(glass('pane'))
if 'leaf' in O: O['leaf'].data.materials.append(leafmat())


def lights(sky, sun, lamp):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); bg = N.new('ShaderNodeBackground'); o = N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = 1.0 if sky else 0.0; bg.inputs[0].default_value = (0, 0, 0, 1)
    if sky:
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (1.10, 1.09, 1.08, 1); e[1].position = 1; e[1].color = (.46, .58, .78, 1)
        for p, c in ((.12, (.98, 1.02, 1.08)), (.35, (.70, .80, .95))): q = e.new(p); q.color = (*c, 1)
        L.new(r.outputs[0], bg.inputs[0]); up = N.new('ShaderNodeMath'); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = -.04; L.new(sp.outputs[2], up.inputs[0]); L.new(up.outputs[0], bg.inputs[1]); from mathutils import Vector      # dark under the ground, or it leaks in along every wall
        for q in J['meta'].get('portals', []):
            l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = q['w'], q['h']; l.cycles.is_portal = True; po = bpy.data.objects.new('p', l); po.location = q['p']; po.rotation_euler = Vector(q['n']).to_track_quat('-Z', 'Z').to_euler(); sc.collection.objects.link(po)
    if sun:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = S_SUN; l.angle = math.radians(.53); l.color = (1, .90, .76); so = bpy.data.objects.new('sun', l); sc.collection.objects.link(so); from mathutils import Vector; so.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler()
    O['lamp'].data.materials.clear(); O['lamp'].data.materials.append(emit('lamp', 1.0 if lamp else 0.0))
    if lamp:                                                                   # lamps as small area sources
        O['lamp'].hide_render = True
        for q in J['meta'].get('lamps', []):
            if q['kind'] == 'tube':
                n = 3; a, e = np.array(q['p']), np.array(q['e'])                    # middle of the tube, half its length
                for i in range(-n, n + 1): l = bpy.data.lights.new('t', 'POINT'); l.energy = q['w'] / (2 * n + 1) * 5.0; l.shadow_soft_size = .02; l.color = q['col']; lo = bpy.data.objects.new('t', l); lo.location = a + e * i / n; sc.collection.objects.link(lo)
            else: l = bpy.data.lights.new('b', 'POINT'); l.energy = q['w'] * 5.0; l.shadow_soft_size = .03; l.color = q['col']; lo = bpy.data.objects.new('b', l); lo.location = q['p']; sc.collection.objects.link(lo)


BAS = [(math.sqrt(2 / 3), 0, 1 / math.sqrt(3)), (-1 / math.sqrt(6), 1 / math.sqrt(2), 1 / math.sqrt(3)), (-1 / math.sqrt(6), -1 / math.sqrt(2), 1 / math.sqrt(3)), None]
b = sc.render.bake; b.use_pass_color = False; b.margin = 0; b.use_clear = True; b.use_selected_to_active = False


def go(ob, target, direct, indirect, kind='DIFFUSE'):
    b.use_pass_direct, b.use_pass_indirect, b.target = direct, indirect, target; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; t = time.time(); bpy.ops.object.bake(type=kind); print('bake', f'{time.time() - t:.1f}s', flush=True)


def run(mode, spp):
    cy.samples = spp; O['lamp'].hide_render = False
    for o in [o for o in sc.collection.objects if o.type == 'LIGHT' or o.name.startswith('probe')]: bpy.data.objects.remove(o, do_unlink=True)
    for k in ('lm', 'vl'): O[k].data.materials.clear()
    if mode.startswith('lm'):
        _, ps, bi = mode.split(':'); im = bpy.data.images.new('L', RES, RES, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); O['lm'].data.materials.append(diffuse('lm', BAS[int(bi)], im)); O['vl'].data.materials.append(diffuse('vl')); lights(ps == 'sky', ps == 'sun', ps == 'lamp'); go(O['lm'], 'IMAGE_TEXTURES', ps != 'sun', True)
        a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(RES, RES, 4); np.save(f'{d}/lm_{ps}_{bi}.npy', a[..., :3].astype(np.float16)); np.save(f'{d}/lm_cover.npy', a[..., 3] > 0) if ps == 'lamp' else None; print(mode, 'mean', a[a[..., 3] > 0][:, :3].mean(0), 'cover', (a[..., 3] > 0).mean())
    else:
        O['lm'].data.materials.append(diffuse('lm')); O['vl'].data.materials.append(diffuse('vl')); PP, NN = [], []
        if mode[0] == 'p':
            from volume import FACE, grids, points
            for g in grids(J): p = points(g); PP.append(np.repeat(p, 6, 0)); NN.append(np.tile(FACE, (len(p), 1)))
        for i, o, n in where if mode[0] == 'v' else []:
            P, N, I = (Z[f'{i}/{k}'] for k in 'PNI'); P = P.astype(np.float64); N = N.astype(np.float64); N[FLIP[o:o + n]] *= -1; c = P[I].mean(1); s_ = np.zeros_like(P); w = np.zeros(n); ar = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) + 1e-12
            for k in range(3): np.add.at(s_, I[:, k], c * ar[:, None]); np.add.at(w, I[:, k], ar)
            g = s_ / np.maximum(w, 1e-12)[:, None] - P; g[w == 0] = 0; L = np.linalg.norm(g, axis=1, keepdims=True); PP.append(P + g * np.minimum(.22, .02 / np.maximum(L, 1e-6)) + N * .0035); NN.append(N)
        P, N = np.concatenate(PP), np.concatenate(NN); a = np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); t = np.cross(a, N); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.cross(N, t); e = .0022
        V = np.stack([P + t * e, P - t * e * .5 + q * e * .87, P - t * e * .5 - q * e * .87], 1).reshape(-1, 3); n = len(P); pr = mesh('probe', V, np.arange(3 * n).reshape(-1, 3), np.full((3 * n, 3), .5), None, np.repeat(N, 3, 0)); pr.data.materials.append(diffuse('probe'))
        for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(pr, k, False)
        ca = pr.data.color_attributes.new('out', 'FLOAT_COLOR', 'POINT'); pr.data.color_attributes.active_color = ca; ps = mode.split(':')[1]
        lights(ps in ('sky', 'ao'), ps == 'sun', ps == 'lamp')
        if ps == 'ao': sc.world.light_settings.distance = .2
        go(pr, 'VERTEX_COLORS', ps != 'sun', True, 'AO' if ps == 'ao' else 'DIFFUSE'); a = np.empty(12 * n, np.float32); pr.data.color_attributes['out'].data.foreach_get('color', a); v = a.reshape(n, 3, 4)[..., :3]
        np.save(f'{d}/{mode[:2]}_{ps}.npy', v.mean(1).astype(np.float32)); np.save(f'{d}/{mode[:2]}_{ps}_sd.npy', ((v @ np.array([.2126, .7152, .0722])).std(1) / math.sqrt(2)).astype(np.float32)); print(mode, 'mean', v.mean((0, 1)), n, 'probes')     # sd: standard error from the three samples


for m in MODES: k, n = m.split('@'); run(k, int(n))
print('total', f'{time.time() - t0:.1f}s')
