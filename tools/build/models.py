"""CC0 scans (Poly Haven) -> light meshes.   blender -b --factory-startup -P models.py -- MODEL_DIR OUT_DIR
Each model is joined, reduced to its triangle budget and written as NAME.npz (P N T I, z up, standing on the origin) with the paths of its textures."""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
# name: (model, triangles, indices of its objects or None for all)
PICK = {
    'chair': ('plastic_monobloc_chair_01', 1500, None), 'schooldesk': ('SchoolDesk_01', 1400, None), 'schoolchair': ('SchoolChair_01', 1500, None), 'boombox': ('boombox', 2600, None), 'tyre': ('old_tyre', 1200, None),
    'cleaner': ('multi_cleaner_5_litre', 700, None), 'bleach': ('bleach_bottle', 500, None), 'carton': ('cardboard_box_01', 1500, None), 'sackA': ('compost_bag_02', 1300, None), 'sackB': ('compost_bags', 1300, [0]), 'cementbag': ('cement_bag', 700, None),
    'trash': ('trashbag', 1300, None), 'basketA': ('wicker_basket_01', 1700, None), 'basketB': ('wicker_basket_02', 1700, None), 
    'claypot': ('planter_pot_clay', 600, None), 'trunk': ('dead_tree_trunk_02', 1500, None), 'twigs': ('dry_branches_medium_01', 1500, None), 'stone': ('stone_01', 260, None), 'boulder': ('boulder_01', 700, None), 'rock': ('rock_07', 320, None),
    'suitcase': ('vintage_suitcase', 1900, [4, 5, 6, 7]), 'books': ('book_encyclopedia_set_01', 1500, None), 'pillow': ('throw_pillows_01', 700, [0]), 'tins': ('russian_food_cans_01', 420, None), 'oiltin': ('oil_tin', 500, None), 'rustcan': ('can_rusted', 420, None),
    'spade': ('rusted_spade_01', 800, None), 'stool': ('wooden_stool_01', 1100, None), 'lowtable': ('small_wooden_table_01', 900, None), 'table': ('wooden_table_02', 196, None), 'bark': ('bark_debris_01', 700, None),
}
info = {}
for name, (mid, budget, sel) in PICK.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{src}/{mid}/{mid}.gltf'); obs = sorted((o for o in bpy.context.scene.objects if o.type == 'MESH'), key=lambda o: o.name)
    print('objects', name, [o.name for o in obs]) if name == 'suitcase' else None
    if sel is not None: obs = [obs[i] for i in sel if i < len(obs)]
    dg = bpy.context.evaluated_depsgraph_get(); mats = []
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = o.data; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    n0 = len(me.polygons); k = budget / max(n0, 1)
    if k < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(179 if name in ('stone', 'rock', 'boulder', 'trunk', 'bark', 'twigs', 'trash', 'sackA', 'sackB', 'pillow', 'cementbag') else 52)); me = o.data; me.calc_loop_triangles(); L = len(me.loops); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi); N = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', N); T = np.empty(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', T)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi)
    N = N.reshape(-1, 3); T = T.reshape(-1, 2).copy(); T[:, 1] = 1 - T[:, 1]; key = np.concatenate([P[vi].round(5), N.round(3), T.round(5), np.repeat(mi, 3)[np.argsort(tri)][:, None].astype(np.float32)], 1); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    I = inv.reshape(-1)[tri].reshape(-1, 3); P = P[vi][ix]; c = (P.min(0) + P.max(0)) / 2; P = P - [c[0], c[1], P[:, 2].min()]
    tex = []
    for m in me.materials:
        q = {}
        for nd in m.node_tree.nodes:
            if nd.type != 'TEX_IMAGE' or not nd.image: continue
            for l in nd.outputs[0].links:
                t = l.to_node.type; s = l.to_socket.name; q['alb' if s == 'Base Color' or t in ('MIX', 'MIX_RGB') else 'nrm' if t == 'NORMAL_MAP' else 'arm'] = bpy.path.abspath(nd.image.filepath)
        tex.append(q)
    np.savez(f'{out}/{name}.npz', P=P.astype(np.float32), N=N[ix], T=T[ix], I=I.astype(np.int32), M=mi.astype(np.int32)); info[name] = dict(tex=tex, size=(P.max(0) - P.min(0)).round(3).tolist(), tris=len(I), uv=[float(T.min()), float(T.max())])
    print('model', name, n0, '->', len(I), 'verts', len(P), 'size', info[name]['size'], 'uv', [round(x, 2) for x in info[name]['uv']], 'tex', [sorted(t) for t in tex], flush=True)
json.dump(info, open(f'{out}/models.json', 'w'), indent=0)
