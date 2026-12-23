"""Shared material table: one texture-array layer per entry.

norm=True  -> texture is normalised to a neutral mean, the vertex tint *is* the paint colour
norm=False -> texture keeps its own colour, the tint is a multiplier (1 = unchanged)
"""
from collections import OrderedDict

M = OrderedDict()


def mat(name, src, tile, norm=False, rough=1.0, metal=0.0, nrm=1.0, gain=1.0, sat=1.0, spec=0.5, hero=False, hue=None, dec=False):
    n = sum(1 for v in M.values() if v['dec'] == dec); M[name] = dict(name=name, src=src, tile=tile, norm=norm, rough=rough, metal=metal, nrm=nrm,
                   gain=gain, sat=sat, spec=spec, hero=hero, layer=n + (128 if dec else 0), hue=hue, dec=dec)


# ---- plaster and masonry
mat('paint', 'painted_plaster_wall', 1.7, True, rough=0.82, nrm=0.8)
mat('plaster', 'white_plaster_02', 1.5, True, rough=0.95, nrm=1.2)
mat('mud', 'white_rough_plaster', 2.4, True, rough=1.0, nrm=1.2)
mat('lime', 'white_rough_plaster', 2.1, False, nrm=1.1)
mat('mossy', 'worn_mossy_plasterwall', 2.3, False, gain=1.0, nrm=1.1)
mat('brickw', 'painted_brick', 1.45, True, rough=0.95, nrm=1.4)
mat('brickr', 'medieval_red_brick', 1.9, False, nrm=1.3, gain=0.95)
mat('oldbrick', 'damaged_plaster', 2.4, False, nrm=1.2)
# ---- floors, concrete
mat('hallfloor', 'concrete_floor_damaged_01', 2.6, False, gain=1.0, rough=0.8, sat=0.25)
mat('concrete', 'concrete_floor_worn_001', 2.2, True, rough=0.9)
mat('crackcon', 'cracked_concrete_02', 2.6, True, rough=0.95, nrm=1.3)
mat('cement', 'scuffed_cement', 2.4, True, rough=0.95, nrm=1.2)
mat('dirtycon', 'dirty_concrete', 2.6, False, rough=0.95)
mat('terrazzo', 'proc:terrazzo_brown', 1.0, False, rough=1.0, nrm=0.35)
mat('terrazzo2', 'proc:terrazzo_grey', 1.0, False, rough=1.0, nrm=0.3)
mat('ktile', 'proc:kitchen_tile', 0.62, False, rough=1.0, nrm=0.8)
mat('blackstone', 'proc:blackstone', 0.9, True, rough=1.0, nrm=0.5)
# ---- wood
mat('doorwood', 'dark_wood', 1.3, True, rough=0.75, nrm=0.7)
mat('oldwood', 'rough_wood', 1.1, True, rough=0.95, nrm=1.3)
mat('tabwood', 'wood_table_worn', 1.3, True, rough=0.85, nrm=0.8)
mat('planks', 'weathered_brown_planks', 1.7, False, rough=1.0)
# ---- metal
mat('metalpaint', 'green_metal_rust', 1.4, True, rough=0.95, nrm=0.9)
mat('rust', 'rusty_metal_04', 1.4, False, rough=1.0, sat=0.9)
mat('zinc', 'corrugated_iron', 1.6, True, rough=0.8, nrm=0.8)
mat('rustsheet', 'rusty_corrugated_iron', 1.8, True, rough=0.95, nrm=0.8)
mat('steel', 'proc:steel', 0.5, True, rough=1.0, metal=1.0, nrm=0.4)
# ---- ground
mat('dirt', 'dirt_floor', 2.2, True, rough=1.0, nrm=1.2)
mat('stony', 'dry_ground_rocks', 2.6, False, rough=1.0, nrm=1.3, sat=0.65, gain=0.9)
mat('litter', 'forest_leaves_04', 2.3, False, rough=1.0, nrm=1.2, sat=0.48)
mat('litter2', 'leaves_forest_ground', 1.9, False, rough=1.0, nrm=1.3, sat=0.42)
mat('drygrass', 'withered_grass', 2.4, False, rough=1.0, sat=0.85)
mat('leafbed', 'proc:leafbed', 1.8, False, rough=1.0, nrm=1.0)
mat('straw', 'proc:straw', 1.8, False, rough=1.0, nrm=1.0)
mat('asphalt', 'asphalt_02', 3.2, False, rough=1.0, gain=1.15)
mat('rubble', 'rubble', 1.6, False, rough=1.0, nrm=1.4)
# ---- organic
mat('bark2', 'bark_willow', 1.0, True, rough=1.0, nrm=1.4)
# ---- soft goods and plastics
mat('cloth', 'rough_linen', 0.42, True, rough=1.0, nrm=0.9)
mat('hessian', 'hessian_230', 0.4, True, rough=1.0, nrm=1.0)
mat('gingham', 'gingham_check', 0.34, False, rough=1.0, nrm=0.6)
mat('plastic', 'proc:plastic', 0.6, True, rough=1.0, nrm=0.35)
mat('newsprint', 'proc:newsprint', 0.62, False, rough=1.0, nrm=0.15)
mat('woven', 'proc:woven', 0.35, True, rough=1.0, nrm=1.2)
mat('plain', 'proc:plain', 1.0, True, rough=1.0, nrm=0.2)
mat('poly', 'proc:poly', 0.42, True, rough=1.0, nrm=1.0)
# ---- hero pages, photographed surfaces rectified from the walkthrough video
for h in ('h_gate', 'h_items', 'h_fabric', 'h_curtain', 'h_modA', 'h_modB', 'h_win'):
    mat(h, 'hero:' + h, 1.0, False, hero=True, nrm=0.6)
# ---- pages with an alpha channel: foliage, cracks, stains
for h in ('leafA', 'leafB', 'leafM', 'leafW', 'leafF', 'leafS', 'leafC', 'leafT', 'leafG', 'leafR', 'leafH', 'mould', 'scuff'):
    mat(h, 'hero:' + h, 1.0, False, hero=True, dec=True)
