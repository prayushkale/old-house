"""What stands and lies in the turquoise room, each thing where the walkthrough video shows it. x, y in house metres."""
from props import *

ZF = .42


def desk(b):
    """steel-legged desk with a laminate top and one closed side, its three drawers pulled out by different amounts"""
    w, d, h = 1.08, .55, .77; f = -d / 2; dk, rd, oc = '2a201c', '482a24', '5f4632'
    with b.at((-3.62, 8.195, ZF)), b.ctx(grp='vl'):
        U, V = np.meshgrid(np.linspace(-w / 2, w / 2, 28), np.linspace(f, d / 2, 15)); q = np.stack([U, V, 0 * U + h], -1); m = 1 + .10 * wob(q, .30, 4) - .16 * np.clip(wob(q, .07, 7) - .2, 0, 1) - .22 * np.clip(1 - (V - f) / .05, 0, 1) * np.clip(.6 + wob(q, .10, 9), 0, 1); b.box((-w / 2, f, h - .026), (w / 2, d / 2, h - .0005), 'plain', '9b9080', r=.003, skip='Z'); b.patch(q, 'plain', 'a9ad98', mul=np.repeat(m[..., None], 3, -1), rough=.8)
        for x in (-w / 2 + .024, w / 2 - .024):
            for y in (f + .026, d / 2 - .026): b.box((x - .022, y - .022, 0), (x + .022, y + .022, h - .026), 'metalpaint', dk, r=.003)
        for y in (f + .026, d / 2 - .026): b.box((-w / 2 + .04, y - .012, h - .062), (w / 2 - .04, y + .012, h - .026), 'metalpaint', dk, r=.002)
        b.box((w / 2 - .020, f + .010, .24), (w / 2 + .001, d / 2, h - .026), 'paint', rd, r=.002); b.box((w / 2 - .022, f + .001, .24), (w / 2 + .002, f + .016, h - .026), 'tabwood', oc, r=.002)
        x0, x1 = -.455, -.115; b.box((x1 + .004, f + .03, .14), (x1 + .020, d / 2 - .02, h - .03), 'paint', '35201b', r=.002); b.box((x0 - .018, f + .16, .14), (x0 - .004, d / 2 - .02, h - .03), 'paint', '35201b', r=.002)
        for z, o, hh in ((.525, .215, .125), (.375, .095, .120), (.225, .060, .120)):                      # dark fronts, raw ochre sides
            y0, y1 = f + .012 - o, d / 2 - .09 - o; b.box((x0, y0, z), (x1, y0 + .016, z + hh), 'paint', '46261f', r=.003); b.box((x0 + .012, y0 + .016, z + .004), (x0 + .024, y1, z + hh - .012), 'tabwood', oc, r=.001); b.box((x1 - .024, y0 + .016, z + .004), (x1 - .012, y1, z + hh - .012), 'tabwood', oc, r=.001); b.box((x0 + .024, y1 - .012, z + .004), (x1 - .024, y1, z + hh - .02), 'tabwood', oc, r=.001); b.box((x0 + .02, y0 + .016, z + .004), (x1 - .02, y1, z + .012), 'tabwood', '6b4a2e', r=0); b.tube([((x0 + x1) / 2, y0, z + .065), ((x0 + x1) / 2, y0 - .020, z + .065)], .010, 'metalpaint', '6a635a', seg=8)
        b.cbox((-w / 2, f - .1, 0), (w / 2, d / 2, h))
        # newspaper folded over the front edge, a printed leaflet on it, a pen and a chip of plaster
        def news(U, V): s = .30 * V; o = np.clip(s - .13, 0, 1); b_ = np.clip(.13 - s, 0, 1); return np.stack([.02 + .29 * U + .05 * (V - .5) + .010 * np.sin(V * 9), f - .006 + o - .022 * np.sin(b_ / .13 * 2.6) - .012 * np.sin(U * 6) * b_ / .13, h + .004 + .006 * np.sin(U * 5 + V * 4) ** 2 - b_ * .98], -1)
        b.patch(news(*np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 12))), 'newsprint', (.80, .78, .72), grp='ds', us=1.4); cloth(b, lambda U, V: np.stack([.17 + .13 * U - .03 * V, f - .016 + .13 * V, h + .012 + .012 * np.sin(np.pi * U) - .10 * np.clip(.42 - V, 0, 1)], -1), 7, 7, 'plain', 'c4cfdb')
        b.rod((-.06, .08, h + .004), (.02, .055, h + .004), .004, 'plastic', '1d1c1c', seg=6); b.box((.01, .10, h), (.055, .118, h + .004), 'plain', '2b2a29', r=.001); crumple(b, (.16, .0, h), .035, .03, .016, '4f9a94', 'plain', seed=3, seg=8, rows=5); crumple(b, (.40, .19, h), .05, .03, .012, 'd8d0c2', 'plain', seed=5, seg=8, rows=5)


def mats(b):
    """round braided mat with one side folded over, dark oval one by the broken doorway"""
    nr, nt = 15, 57; r, t = np.meshgrid(np.linspace(.001, .275, nr), np.linspace(0, 2 * np.pi, nt), indexing='ij'); c = np.array([-1.72, 7.47]); n = np.array([-.72, -.695]); Q0 = np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], -1); s = (Q0 - c) @ n - .150
    for fold in (0, 1):                                                                   # flat part up to the crease, then the flap lying on it with its own upper side
        Q = Q0 - (np.maximum(s, 0) if not fold else 2 * np.maximum(s, 0) + np.minimum(s, 0))[..., None] * n; e = np.maximum(s, 0) if fold else 0 * s; z = ZF + .013 + .0015 * wob(np.stack([Q0[..., 0], Q0[..., 1], 0 * r], -1), .1, 3) + .010 * np.exp(-(((Q - c) @ n - .150) / .02) ** 2) + (.004 + .009 * np.clip(e / .02, 0, 1) if fold else 0)
        P = np.stack([Q[..., 0], Q[..., 1], z], -1); lum = 1 + .10 * np.sin(r * 520) + .10 * wob(P, .12, 5); col = np.where((r > .252)[..., None], np.array([.80, .62, .42]), np.array([1, 1, 1.0])) * lum[..., None] * (.80 if fold else 1.0) * (1 - .35 * np.exp(-(np.maximum(-s, 0) / .015)) * (not fold))[..., None]
        if fold: cell = np.maximum(s[1:, 1:], np.maximum(s[:-1, 1:], np.maximum(s[1:, :-1], s[:-1, :-1]))) > 0; b.patch(P, 'woven', '647f4e', wrapu=True, grp='ds', us=1.8, mul=col, mask=cell)
        else: P = np.concatenate([P, [np.stack([Q[-1, :, 0], Q[-1, :, 1], z[-1] - .007], -1)]]); b.patch(P[::-1], 'woven', '647f4e', wrapu=True, grp='ds', us=1.8, mul=np.concatenate([col, col[-1:] * .6])[::-1])
    r, t = np.meshgrid(np.array([.001, .4, .8, .97, 1.0]), np.linspace(0, 2 * np.pi, 41), indexing='ij'); k = 1 + .035 * np.sin(t * 3 + 1) + .02 * np.sin(t * 7); P = np.stack([-3.55 + .275 * r * k * np.cos(t), 7.45 + .245 * r * k * np.sin(t), np.array([.011, .011, .011, .010, .0])[:, None] + ZF + 0 * t], -1); m = np.array([1, 1, 1, .72, .5])[:, None] * (1 + .06 * wob(P, .2, 3)); b.patch(P[::-1], 'concrete', '4e524a', wrapu=True, mul=np.repeat(m[::-1][..., None], 3, -1), grp='vl')


def shelf_things(b):
    x = -.80; crumple(b, (x, 7.72, 1.66), .20, .14, .10, 'a5708c', 'poly', a=20, seed=4, k=.36); crumple(b, (x + .05, 7.84, 1.66), .10, .09, .06, 'b27f98', 'poly', a=70, seed=8, k=.4)
    z = 1.28; tb = lambda a, e, r_, c, cap, lab=None: (b.tube([a, e], r_, 'plastic', c, seg=12), b.tube([np.add(a, np.subtract(a, e) * .10), a], r_ * .92, 'plastic', cap, seg=12), lab and b.tube([np.add(a, np.subtract(e, a) * .22), np.add(a, np.subtract(e, a) * .80)], r_ * 1.03, 'plain', lab, seg=12, cap=False))
    tb((-.76, 8.30, z + .019), (-.68, 8.14, z + .019), .019, '22336f', '1a2650'); tb((-.82, 8.06, z + .016), (-.78, 7.93, z + .016), .016, '5a3a94', '4a2f80', 'e3dfe6'); tb((-.90, 7.78, z + .014), (-.87, 7.65, z + .014), .014, 'd9d8b4', '6fae3c', 'e8e6d8')
    spin(b, (-.88, 8.36, z), [(.018, .0), (.024, .038), (.026, .040), (.022, .036), (0, .034)], 'plastic', 'd8d6cf', seg=14); spin(b, (-.88, 8.36, z), [(.0195, .008), (.0232, .028)], 'plain', 'b03527', seg=14); crumple(b, (-.80, 8.37, z), .05, .04, .035, 'd08a34', 'plain', seed=6, seg=9, rows=6); crumple(b, (-.83, 8.22, z), .07, .05, .025, '8f7356', 'plain', seed=9, seg=10, rows=6); b.tube([(-.84, 8.20, .866), (-.80, 8.16, .866)], .006, 'plastic', 'c9713a', seg=7)
    b.box((-.985, 8.425, 1.955), (-.56, 8.482, 1.985), 'cement', '5d564c', r=.004)          # stub of a further shelf


def turquoise(b):
    zf = ZF
    with b.ctx(room='tq', grp='vl'):
        with b.at((-2.40, 6.4, 1.944), a=180): framed(b, .215, .325, 'print1', fr='5a2a1c', t=.022)
        desk(b); mats(b); shelf_things(b); chair(b, (-2.56, 8.10, zf), a=-10, c='312d2c', dirt=.25, sc=.97, dust=.85, dc=(.20, .185, .18)); b.cbox((-2.85, 7.83, zf), (-2.28, 8.40, zf + .45))
        # at the broken doorway: rags, scraps, earth carried in on feet
        flop(b, (-4.05, 6.86, zf), .34, .22, .06, 'b2a68c', 'cloth', a=35, seed=3, crease=.9, s=.09); flop(b, (-4.18, 6.98, zf), .20, .14, .05, 'a39880', 'cloth', a=-20, seed=7, crease=.9, s=.08); crumple(b, (-3.93, 7.88, zf), .10, .07, .05, 'b9c9cc', 'poly', a=30, seed=2, seg=12, rows=7); crumple(b, (-3.22, 7.78, zf), .13, .08, .045, 'c3d2d6', 'poly', a=80, seed=5, seg=12, rows=7)
        b.tube([(-3.86, 7.23, zf + .008), (-3.80, 7.28, zf + .010)], .008, 'bark2', '3a3028', seg=6); b.tube([(-1.395, 7.62, zf + .013), (-1.36, 7.585, zf + .013)], .013, 'plastic', 'b9adc0', seg=10); b.tube([(-1.36, 7.585, zf + .013), (-1.35, 7.575, zf + .013)], .0115, 'plastic', '7a5a62', seg=10)
        twigs(b, 9, (-4.2, -3.2, 6.75, 7.7), (.06, .22), zf, 3, '5b4f41', .003, up=.02); stonepile(b, 26, (-4.25, -3.1, 6.75, 7.75), (.008, .028), zf, 5, .60)
        with b.at((-1.70, 8.48, 2.36)): b.tube([(0, 0, 0), (0, -.045, 0)], .15, 'plastic', '15161a', seg=28); quad(b, -.118, .118, -.118, .118, -.0462, 'clockA'); b.tube([(.137 * math.cos(t), -.046, .137 * math.sin(t)) for t in np.linspace(0, 6.2832, 29)], .012, 'plastic', '15161a', seg=6, closed=True)
