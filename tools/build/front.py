"""Front row under the concrete slab: facade, kitchen, corridor, bedroom, garage, porch, stairs and the roof terraces."""
from common import *
from props import webs
from mb import Face

K, BE, FR, CO, GA, PO, RO, SH = 'kitchen', 'bedroom', 'front', 'corridor', 'garage', 'porch', 'roof', 'shed'
ZF, ZC = .50, 3.18
ZT = 3.25                                            # underside of the big slab


def steelwin(b, w, h, cols, rows, rin, rout, fc='26231f', panes=None, glow='aab0a4', grille=True, gd=.05, t=.028, d=.035, cs=None, k=1.35, gc='171614', gs=.082, lit=2, mw=None, tr=None, fo=None, page=None):
    """steel-section window in the local x-z plane, outside is -y. panes: {(col, row): (glow colour or None, outside colour)}; None = open.
    mw: width of the inner uprights, two casement stiles with a dark joint; tr: height of the glazing bars; fo: their colour outside; page: painted panes page+col+row (hero.py)"""
    P = panes or {}; xs = np.linspace(0, w, cols + 1) if cs is None else np.array(cs); zs = np.linspace(0, h, rows + 1)
    with b.ctx(grp='vl', room=rin):
        for i, x in enumerate(xs):
            if mw and 0 < i < cols:
                for s in (-1, 1): b.box((x + min(s * .003, s * mw / 2), 0, 0), (x + max(s * .003, s * mw / 2), d, h), 'metalpaint', fc, r=.004)
                b.box((x - .004, .010, 0), (x + .004, d - .006, h), 'metalpaint', '0b0a0a', r=0)
            else: b.box((min(max(x - t / 2, 0), w - t), 0, 0), (min(max(x - t / 2, 0), w - t) + t, d, h), 'metalpaint', fc, r=.003)
        for j, z in enumerate(zs): th = tr if tr and 0 < j < rows else t; b.box((0, .002, min(max(z - th / 2, 0), h - th)), (w, d - .002, min(max(z - th / 2, 0), h - th) + th), 'metalpaint', fc, r=.003)
        if grille:
            with b.at((0, d + gd, 0)): diamond(b, w, h, s=gs, c=gc, k=k)
    for i in range(cols):
        for j in range(rows):
            g, o = P.get((i, j), (glow, '3a3f3c'))
            if g is None: continue
            with b.ctx(room=rin): quad(b, xs[i], xs[i + 1], zs[j], zs[j + 1], d * .5 + .002, mat='plastic', c=g, flip=True, flag=lit, rough=.8, us=2.2)
            with b.ctx(room=rout):
                if page and f'{page}{i}{j}' in HR: quad(b, xs[i] + (mw / 2 if i else t / 2) - .004, xs[i + 1] - (mw / 2 if i + 1 < cols else t / 2) + .004, zs[j] + .008, zs[j + 1] - .008, d * .5 - .002, name=f'{page}{i}{j}', flag=5)
                else: quad(b, xs[i], xs[i + 1], zs[j], zs[j + 1], d * .5 - .002, mat='plastic', c=o or '3a3f3c', rough=.35, flag=5)


def wear(b, w, h, xs, rail, knobs=()):
    """the street side of a steel window: old white paint left on the bottom rail, rust along the edges, knuckles of the hinges on the jambs"""
    with b.ctx(room=FR):
        for i in range(len(xs) - 1):
            if rail in HR and (rail == 'wbrail' or i == 0): quad(b, xs[i] + .006 if rail == 'wbrail' else .004, xs[i + 1] - .006 if rail == 'wbrail' else w - .36, .003, .022, -.0012, name=rail, flag=5)
        for k, (s, z) in enumerate(knobs):
            x = .002 if s == 0 else w - .002
            with b.ctx(grp='vl'): b.tube([(x, -.010, z - .024), (x, -.010, z + .024)], .0115, 'plaster', ('8d857a', '7c7063', '948c84')[k % 3], seg=8); b.ball((x, -.012, z), .0145, 'crackcon', '8a7b6c', seg=9, rows=6, sq=(1, .9, 1.1), rel=.25, seed=k)
            with b.ctx(grp='vl'): b.box((x - .003 if s == 0 else x - .012, -.004, z - .12), (x + .012 if s == 0 else x + .003, .001, z + .12), 'rust', .8, r=.0015)


def boxwall(b, x0, x1, y0, y1, z0, z1, mat, c, room, faces='xXyYZ', dens=None, r=.012, shade=None, col=True, us=1.0):
    """free-standing block with relief on every side"""
    g = shade or grime(seed=x0 + y1)
    with b.ctx(room=room, dens=dens or b.dens):
        if 'y' in faces: b.face((x0, y0, z0), X, Z, x1 - x0, z1 - z0, mat, c, shade=g, us=us)
        if 'Y' in faces: b.face((x1, y1, z0), -X, Z, x1 - x0, z1 - z0, mat, c, shade=g, us=us)
        if 'x' in faces: b.face((x0, y1, z0), -Y, Z, y1 - y0, z1 - z0, mat, c, shade=g, us=us)
        if 'X' in faces: b.face((x1, y0, z0), Y, Z, y1 - y0, z1 - z0, mat, c, shade=g, us=us)
        if 'Z' in faces: b.face((x0, y0, z1), X, Y, x1 - x0, y1 - y0, mat, c, rel=.003, us=us)
        if 'z' in faces: b.face((x0, y1, z0), X, -Y, x1 - x0, y1 - y0, mat, c, rel=.003, us=us)
    if col: b.cbox((x0, y0, z0), (x1, y1, z1))


def slab(b, x0, x1, y0, y1, z0, z1, top, tc, room, under=None, uc='8c857b', uroom=None, edge='mossy', ec=.95, edges='xXyY', dens=16, col=True, us=1.0, uh=(), name=None):
    with b.ctx(room=room, dens=dens):
        F[name or f'slab{x0}{y0}'] = b.face((x0, y0, z1), X, Y, x1 - x0, y1 - y0, top, tc, rel=.012, g=.35, us=us, shade=lambda U, V, P: np.repeat(np.clip(1 + .12 * wob(P, 2.2, 8) + .05 * wob(P, .5, 2), .5, 1.3)[..., None], 3, -1))
        e = grime(0.01, 0, var=.12, seed=3)
        for k, o, u, w in (('y', (x0, y0, z0), X, x1 - x0), ('Y', (x1, y1, z0), -X, x1 - x0), ('x', (x0, y1, z0), -Y, y1 - y0), ('X', (x1, y0, z0), Y, y1 - y0)):
            if k in edges: b.face(o, u, Z, w, z1 - z0, edge, ec, rel=.007, g=.2, shade=e, dens=24, edge=.03)
    if under:
        with b.ctx(room=uroom or room): F[under] = b.face((x0, y1, z0), X, -Y, x1 - x0, y1 - y0, 'plaster', uc, rel=.006, dens=24, shade=grime(0.01, 0, var=.2, seed=5), holes=uh)
    if col: b.cbox((x0, y0, z0), (x1, y1, z1))


# ---------------------------------------------------------------------------------------------------------------- facade
def facade(b):
    kw, gd, bw = (-1.92, -.85, 1.55, 2.36), (-.37, .35, .42, 2.40), (1.60, 2.38, 1.27, 2.33); DW = .088                    # so deep the steel windows sit in the wall
    wall(b, 'y', 0, .2, -3.9, 3.5, -.4, ZT,
         neg=[side(FR, 'paint', FAC, a1=2.5, n='fac', dens=34, shade=streaks(1.0, .10, 4, grime(.5, .10, var=.05, seed=2)), rel=.007), side(FR, 'paint', FAC, a0=2.5, z0=2.50, n='facR', dens=26, shade=streaks(1.0, .22, 24, grime(.35, .30, var=.08, seed=22)), rel=.007)],
         pos=[side(K, 'paint', MINT, a0=-2.59, a1=.41, z0=ZF, z1=ZC, n='k_fac'), side(BE, 'paint', BEDC, a0=.55, a1=3.4, z0=ZF, z1=ZC, n='b_fac'), side(K, 'paint', MINT, a0=-3.75, a1=-2.59, z0=2.58, z1=ZC)],
         holes=[hole(*kw, K, sides='', solid=True), hole(*gd, K, 'paint', FAC, sides='LRT'), hole(*bw, BE, sides='', solid=True),
                hole(-3.27, -2.93, 2.0, 2.4, FR, 'paint', '9fb0b0', side='neg', depth=.14, sides='LRTB')])
    for (x0, x1, z0, z1), rm, c in ((kw, K, 'e4e4dc'), (bw, BE, 'e2ded0')):                        # lining: wall paint outside, a mud-coloured sill; indoors its own colour
        with b.ctx(room=FR, dens=60): b.reveal((0, 0, 0), X, Z, (x0, x1, z0, z1), DW + .012, 'paint', FAC, sides='LRT', rb=0, shade=lambda P: np.clip(.90 + .10 * wob(P, .16, 3) - .34 * np.clip((P[..., 1] - .055) / .04, 0, 1) * (.5 + .5 * wob(P, .05, 5)), .3, 1.1)[..., None] * np.ones(3)); b.reveal((0, 0, 0), X, Z, (x0, x1, z0, z1), DW + .012, 'mud', '8b7d6c', sides='B', rb=0)
        with b.ctx(room=rm, dens=44): b.reveal((0, .2, 0), -X, Z, (-x1, -x0, z0, z1), .2 - DW - .012, 'paint', c, sides='LRTB', rb=0)
    with b.ctx(room=FR, dens=34):
        for x0, x1 in ((-3.9, -.44), (.44, 2.5)):                                    # projecting plinth with a crumbling top edge
            F['pl%d' % (x0 > 0)] = b.face((x0, -.035, -.4), X, Z, x1 - x0, .875, 'plaster', FACP, rel=.010, shade=grime(.35, .35, var=.10, seed=6))
            s = lines(x0, x1, .12); e = np.stack([wob(np.stack([s, 0 * s, 0 * s], 1), .22, k) for k in range(2)]) * .008
            b.patch(np.stack([np.stack([s, -.035 - .012 + 0 * s, .475 + e[0] - .004], 1), np.stack([s, -.03 + 0 * s, .492 + e[0]], 1), np.stack([s, 0 * s + .002, .505 + e[1]], 1)]), 'cement', '8f7f6c', dens=20)
        for x_, d_ in ((-.44, 1), (2.5, 1), (.44, -1), (-3.9, -1)): b.face((x_, -.036 if d_ > 0 else .002, -.4), Y * d_, Z, .038, .885, 'plaster', FACP)
        b.cbox((-3.9, -.045, -.4), (2.5, 0, .49))
        # sun shade over door and windows
        b.box((-3.9, -.58, 2.405), (2.48, .01, 2.50), 'plaster', 'c9cfc8', r=.02, skip='Yz', dens=22); F['chz'] = b.face((-3.9, .0, 2.405), X, -Y, 6.38, .58, 'plaster', 'e3e6e0', rel=.006, dens=24); b.cbox((-3.9, -.58, 2.4), (2.48, 0, 2.5))
        s = lines(-3.9, 2.48, .09); r1 = wob(np.stack([s, 0 * s, 0 * s], 1), .16, 3) * .012; r2 = wob(np.stack([s, 0 * s, 0 * s], 1), .13, 7) * .010      # broken lip
        b.patch(np.stack([np.stack([s, 0 * s - .570, 2.4705 + r2 * .5], 1), np.stack([s, -.592 + r1, 2.475 + r2], 1), np.stack([s, -.590 + r2, 2.508 + r1 * .6], 1), np.stack([s, -.50 + r1, 2.512 + r2 * .4], 1)]), 'crackcon', '9a8b78', dens=20)
        b.box((-2.92, -.075, -.1), (-2.68, .0, 2.405), 'paint', FAC, r=.012, skip='Yz')                                                             # pilaster
        with b.ctx(grp='vl'):
            pipe(b, [(-2.50, -.075, 3.2), (-2.50, -.075, .10), (-2.38, -.12, .03), (-1.2, -.16, .01)], .052, 'plaster', 'c2ccc8', seg=12, bend=.09)      # downpipe and the pipe along the foot of the wall
            for z in (.5, 1.45, 2.3): b.tube([(-2.50, -.075, z - .03), (-2.50, -.075, z + .03)], .061, 'plaster', 'b3bdb8', seg=12)
            pipe(b, [(-3.15, -.02, 2.38), (-3.15, -.02, .5)], .013, 'plastic', 'b9c2c0')
            wire(b, (-2.6, -.03, 2.12), (2.3, -.08, 2.28), .16, .003, '26241f', n=22, wig=.02, seed=4); nail(b, (.62, 0, 2.18), 0); nail(b, (-.62, 0, 2.16), 0); b.tube([(.62, -.03, 2.17), (.63, -.05, 2.05), (.61, -.045, 1.95)], .006, 'cloth', 'a9323a', seg=5)
            bulb(b, (-.68, -.03, 2.30), r=.024, holder='d9d4c4', wall=0)
        # steps to the garden door
        for i, (y0, z) in enumerate(((-.38, .335), (-.68, .20), (-.98, .06))):
            b.box((-.46 + .002 * i, y0 - .0, -.4), (.46 - .002 * i, y0 + .36 if i else 0, z), 'plaster', ('a9a59b', 'a09b90', '968f84')[i], r=.018, skip='zY', dens=34); b.cbox((-.46, y0, -.4), (.46, 0, z))
        b.box((-.40, -.05, .36), (.38, .22, .455), 'cement', '8a7c6d', r=.02, skip='zY', dens=40); b.cbox((-.40, -.05, .2), (.38, .22, .455))
    # garden door: frame, leaf, printed paper on the jamb
    with b.ctx(room=K, grp='vl'):
        with b.at((-.37, .10, .44)): frame(b, .72, 1.96, t=.062, d=.10, c='4b2e25')
    def leaf(b):
        panel_leaf(b, .64, 1.90, 'oldwood', '7d5544', [(.13, .30, .47, .94), (.37, .54, .47, .94), (.61, .88, .47, .94), (.13, .88, .25, .40), (.13, .88, .05, .19)], t=.036, inset=.013)
        latch(b, .50, .84, y=0, L=.2, c='6f675c'); latch(b, .56, 1.25, y=0, L=.16, horiz=False, c='6f675c')
        for z in (.2, .95, 1.7): b.box((-.004, -.004, z), (.05, 0, z + .09), 'steel', '6b645a', r=.001)
    door(b, 'd_garden', (.288, .2, .455), 180, -86, -92, K, .64, 1.90, leaf, label='Garden door')
    # kitchen window: bottom-right pane replaced by a drilled sheet, amber film at the top
    am, fr, so = 'd08a45', 'b9c0b6', '3d433f'; pn = {(0, 2): (am, '5b4a36'), (1, 2): (am, '574836'), (2, 2): (am, '5a4936'), (0, 1): ('c79a66', so), (1, 1): (fr, so), (2, 1): (fr, so), (0, 0): (fr, '4b514c'), (1, 0): (fr, '474c48'), (2, 0): ('1c1a18', 'cfcdc6')}
    with b.at((-1.92, DW, 1.55)): steelwin(b, 1.07, .81, 3, 3, K, FR, panes=pn, k=1.5, gd=.012, mw=.052, tr=.020, fo='2d2829', page='wk'); wear(b, 1.07, .81, (0, .3567, .7133, 1.07), 'wkrail', knobs=[(0, .14), (0, .42), (0, .62)])
    with b.ctx(room=FR, grp='vl'):                                                       # a dab of putty holds the sheet, which hangs a little askew in front of its bars
        b.box((-1.222, DW - .006, 1.776), (-1.200, DW + .002, 1.812), 'plaster', '9a8468', r=.002)
    # bedroom window, two tall casements
    with b.at((1.60, DW, 1.27)): steelwin(b, .78, 1.06, 2, 3, BE, FR, panes={(i, j): ('dfe4de', None) for i in range(2) for j in range(3)}, k=1.6, gd=.012, mw=.056, tr=.018, fo='2b2626', cs=(0, .405, .78), page='wb'); wear(b, .78, 1.06, (0, .405, .78), 'wbrail', knobs=[(0, .22), (0, .93), (1, .22), (1, .93)])
    with b.ctx(room=BE, grp='vl'):
        for z in (1.32, 1.36, 1.41): b.rod((1.60, .178, z), (2.38, .178, z + .006), .004, 'steel', '77736a', seg=5)
        b.box((1.985, .120, 1.90), (2.025, .150, 2.02), 'metalpaint', '1c1b1a', r=.004); b.rod((2.005, .158, 1.93), (1.955, .186, 1.70), .006, 'metalpaint', '1c1b1a')
    with b.ctx(room=FR, grp='vl'):                                                       # ventilation louvre of the bathroom
        with b.at((-3.27, .06, 2.0)):
            for i in range(6): b.bar((0, .02, .03 + i * .065), (.34, .02, .03 + i * .065), .045, .005, 'metalpaint', '6f7a78', up=(0, .7, 1))


def bathblock(b):
    """small wash room built against the front, cracked right across"""
    v = (2.80, 3.23, 1.71, 1.95); x0, x1, y0 = 2.48, 3.52, -.92; sh = streaks(.8, .14, 9, grime(.7, .26, var=.05, seed=12))
    wall(b, 'y', y0, y0 + .1, x0, x1, -.1, 2.5, neg=side(FR, 'paint', FAC, n='bath', dens=46, shade=sh, rel=.008), pos=side(FR, 'plaster', 'b9b7b0', a0=x0 + .1, a1=x1 - .1, z0=.1, z1=2.3, dens=30), holes=[hole(*v, FR, 'plaster', '8d8f8c', sides='LRTB', solid=True, rad=.008)])
    wall(b, 'x', x0, x0 + .1, y0, 0, -.1, 2.5, neg=side(FR, 'paint', FAC, n='bathL', dens=34, shade=sh, rel=.008), pos=side(FR, 'plaster', 'b9b7b0', a0=y0 + .1, z0=.1, z1=2.3, dens=30))
    wall(b, 'x', x1 - .1, x1, y0, 0, -.1, 2.5, neg=side(FR, 'plaster', 'b9b7b0', a0=y0 + .1, z0=.1, z1=2.3, dens=30), pos=side(FR, 'paint', FAC, n='bathR', dens=40, shade=streaks(.8, .2, 3, grime(.9, .35, var=.08, seed=2)), rel=.008), holes=[hole(-.79, -.15, .24, 1.96, FR, 'paint', 'cfd8d6', sides='LRT', solid=True)])
    with b.ctx(room=FR):
        floor(b, x0 + .1, x1 - .1, y0 + .1, 0, .1, 'cement', '6d6860', dens=20, col=False); b.face((x0 + .1, 0, 2.3), X, -Y, .84, .82, 'plaster', 'a9a69e', dens=20)
        b.box((x0 - .02, y0 - .02, 2.5), (x1 + .03, .0, 2.58), 'mossy', .95, r=.02, skip='Y', dens=22); b.cbox((x0, y0, 2.4), (x1, 0, 2.58))
        b.face((x0 + .1, -.004, .1), X, Z, .84, 2.2, 'plaster', 'aeaca4', dens=20, shade=grime(.7, .3, var=.10, seed=31))
        with b.ctx(grp='vl'):
            for i, (xl, xr, dl, dr) in enumerate(((None, 2.868, 0, -.004), (2.885, 2.925, .004, .010), (2.880, 2.995, .006, .006), (2.915, 3.045, .008, .004))):        # the crack runs right through: stubs on the left, the rest hangs askew
                z = v[2] + .022 + i * .058
                if xl: b.bar((v[0] - .01, y0 + .019, z + .012), (xl, y0 + .019, z + .012 + dl), .062, .024, 'plaster', 'd9e2e2', r=.004)
                b.bar((xr, y0 + .019, z + .012 + dr), (v[1] + .01, y0 + .019, z + .010), .062, .024, 'plaster', 'd9e2e2', r=.004)
            # a red lamp holder on a stick, the cable slung across
            b.tube([(3.50, y0 - .05, 2.16), (3.76, y0 - .03, 1.935), (3.93, y0 + .03, 1.79)], .011, 'plastic', 'cbc3b0', seg=8); 
            with b.at((3.495, y0 - .05, 2.165)): b.lathe([(.030, -.070), (.036, -.075), (.034, -.045), (.022, -.020), (.016, .004), (.0, .006)], 'plastic', 'a8202c', seg=14)
            wire(b, (2.46, y0 - .02, 2.08), (3.55, y0 - .05, 1.99), -.05, .004, '201f1c', n=14, seed=8); wire(b, (3.55, y0 - .05, 1.99), (3.80, y0 - .02, 1.90), .02, .004, '201f1c', n=8, seed=9); wire(b, (3.80, y0 - .02, 1.90), (5.30, -.72, 2.12), .10, .004, '201f1c', n=14, seed=10)
        # door beside the gate: ochre frame, glass gone, mouldy lower panel, check cloth on the latch
        with b.at((x1 - .055, -.79, .24), a=90), b.ctx(grp='vl'):
            w, h = .64, 1.72; oc = '9a7a2c'
            b.box((0, 0, 0), (.085, .05, h), 'oldwood', oc, r=.004, rot=1); b.box((w - .085, 0, 0), (w, .05, h), 'oldwood', 'a98a35', r=.004, rot=1); b.box((.085, 0, h - .10), (w - .085, .05, h), 'oldwood', oc, r=.004); b.box((.085, 0, .66), (w - .085, .05, .74), 'oldwood', '94762f', r=.004); b.box((.085, 0, 0), (w - .085, .05, .07), 'oldwood', '7b6636', r=.004)
            quad(b, .085, w - .085, .07, .66, .018, mat='mossy', c=(1.25, 1.22, 1.15), us=1.6); quad(b, .085, w - .085, .07, .66, .03, mat='mossy', c=.9, flip=True)
            b.rod((w - .12, -.02, .73), (w + .05, -.025, .75), .006, 'steel', '9a9284'); cl = '7fc0b0'
            for k, (dx, L) in enumerate(((-.03, .17), (.035, .24), (.0, .13))): drape(b, w - .09 + dx - .03, w - .09 + dx + .035, .74 - L, .745, 'gingham', (.75, 1.35, 1.2), folds=1.5, amp=.012, y=-.03 - .006 * k, seed=k, us=2.2, nz=6)
        boxwall(b, 3.52, 3.57, -.14, .0, .2, 2.31, 'paint', FAC, FR, 'y', dens=30); boxwall(b, 3.52, 3.57, -.14, .0, .2, 2.31, 'paint', FAC, GA, 'X', dens=30, col=False)


def gate(b):
    """rusty yellow sheet gate of the garage"""
    x0, x1, z0, z1 = 3.555, 5.27, .235, 2.09; W, H = x1 - x0, z1 - z0; pg, uv = hero('gate')
    def sub(a, e, fl=False): r = (uv[0] + (uv[2] - uv[0]) * a, uv[1], uv[0] + (uv[2] - uv[0]) * e, uv[3]); return (r[2], r[1], r[0], r[3]) if fl else r
    def leaf(ax0, ax1, mirror):
        def fn(b):
            w = ax1 - ax0; u0, u1 = (ax0 - x0) / W, (ax1 - x0) / W
            with (b.at((0, 0, 0)) if not mirror else b.at((w, .03, 0), a=180)):
                n = max(2, int(w / .2)); s = np.linspace(0, w, n + 1); t = np.linspace(0, H, 11); U, V = np.meshgrid(s, t); P = np.stack([U, .004 * wob(np.stack([U + ax0, 0 * U, V], -1), .8, 3), V], -1); R = sub(u0, u1); T = np.stack([R[0] + (R[2] - R[0]) * U / w, R[3] + (R[1] - R[3]) * V / H], -1)
                b.patch(P, pg, None if 'gate' in HR else 'b59a2f', uv=T if 'gate' in HR else None)
                with b.ctx(room=GA): b.patch(P + [0, .024, 0], 'metalpaint', '3a2622', flip=True)
                for x in ({0, w} | {q - ax0 for q in (4.25,) if ax0 < q < ax1}): b.box((np.clip(x - .018, 0, w - .036), -.010, 0), (np.clip(x - .018, 0, w - .036) + .036, .0, H), 'rust', 1.0, r=.002, rot=1, skip='Y')
                with b.ctx(room=GA):
                    for z in (.02, .62, .95, 1.55, H - .05): b.box((.0, .024, z), (w, .052, z + .035), 'metalpaint', '33211e', r=.002)
                b.box((0, -.006, .93), (w, .0, .955), 'rust', .9, r=.001, skip='Y')
        return fn
    door(b, 'd_gateL', (3.565, -.13, z0), 0, 0, -100, FR, 1.245, H, leaf(3.565, 4.81, False), t=.03, snd='metal', label='Garage gate')
    door(b, 'd_gateR', (5.26, -.13, z0), 180, 0, 100, FR, .446, H, leaf(4.814, 5.26, True), t=.03, snd='metal', label='Garage gate')
    b.nodes['g_slot'] = dict(kind='glow', p=[4.42, -.14, 1.2], room=GA, doors=['d_gateL', 'd_gateR'])        # daylight behind the closed gate as the dark garage sees it; gone as soon as the gate opens
    with b.ctx(node='g_slot', grp='gl', room=GA): quad(b, 3.55, 5.29, z0, z1, -.142, mat='plain', c='ffffff', flip=True, flag=2, grp='gl', rough=2); b.patch(np.array([[(3.55, -.078, z1 - .002), (5.29, -.078, z1 - .002)], [(3.55, .034, 2.301), (5.29, .034, 2.301)]]), 'plain', 'ffffff', flip=True, flag=2, rough=2)
    with b.ctx(room=GA, grp='vl'): b.box((5.263, -.128, z0), (5.292, -.100, z1), 'metalpaint', '2a1c1a', r=.003)
    with b.ctx(room=FR, dens=34):
        boxwall(b, 5.29, 5.60, -.15, -.02, -.1, 2.24, 'paint', FAC, FR, 'Xy', dens=34, shade=streaks(.9, .2, 5, grime(.6, .35, var=.08, seed=5))); boxwall(b, 5.29, 5.60, -.15, .02, -.1, 2.24, 'paint', FAC, GA, 'x', dens=34, col=False)
        s = grime(.2, .4, var=.12, seed=2); b.face((3.52, -.75, -.1), X, Z, 2.12, .32, 'lime', (.80, .75, .66), shade=s, rel=.012, g=.16); b.face((5.64, -.75, -.1), Y, Z, .75, .32, 'lime', (.72, .68, .60), shade=s, rel=.012, g=.16)
        F['gplinth'] = b.face((3.52, -.75, .22), X, Y, 2.12, .78, 'crackcon', '8a7a64', rel=.012, g=.16); b.cbox((3.52, -.75, -.3), (5.64, .02, .22))
        with b.ctx(grp='vl'): b.tube([(3.52, -.752, .215), (4.2, -.756, .221), (4.9, -.75, .214), (5.64, -.752, .219)], .014, 'crackcon', '8a7f70', seg=6)


# ---------------------------------------------------------------------------------------------------------------- kitchen
def kitchen(b):
    x0, x1, y0, y1 = -2.59, .41, .2, 3.05
    with b.ctx(room=K):
        floor(b, x0, .55, .2, 3.2, ZF + .004, 'terrazzo', 1.0, name='k_floor'); b.cbox((-3.9, 0, .1), (3.55, 3.4, ZF))
        ceil(b, -3.75, x1, .2, 3.05, ZC, 'paint', 'd9cfc6', name='k_ceil', shade=grime(.01, 0, var=.10, seed=4))
    wall(b, 'x', -2.72, x0, .2, 3.05, .4, 2.58, pos=side(K, 'paint', MINT, z0=ZF, n='k_xm'))
    wall(b, 'x', .41, .55, .2, 3.4, .4, 3.2, neg=side(K, 'paint', MINT, a1=3.05, z0=ZF, z1=ZC, n='k_xp'), pos=side(BE, 'paint', BEDT, a1=3.27, z0=ZF, z1=ZC, n='b_xm'))
    wall(b, 'y', 3.05, 3.2, -2.6, .41, .4, 3.2, neg=side(K, 'paint', MINT, a0=x0, z0=ZF, z1=ZC, n='k_back'), pos=[side(CO, 'paint', TEAL, a1=-.24, z0=ZF, z1=3.1, n='c_front'), side('hall', 'paint', HTQ, a0=-.24, z0=.4, n='h_front')], holes=[hole(-.35, .39, ZF, 2.46, K, 'paint', MINT)])
    with b.ctx(room=K):                                                                  # storage loft over the wash rooms
        b.face((-3.75, .2, 2.58), X, Y, 1.16, 2.85, 'plaster', 'a9b7a4', dens=24); b.face((-3.75, 3.05, 2.58), X, Z, 1.16, .6, 'paint', MINT, dens=24)
        b.box((-3.2, .2, 2.58), (-2.9, .5, ZC), 'paint', MINT, skip='yzZ', dens=24); b.box((-2.73, .7, 2.555), (x0 + .004, 3.05, 2.60), 'paint', MINT, r=.012, skip='xzyY', dens=30)
        # ledge over the window wall
        b.box((x0, .2, 2.44), (x1, .72, 2.55), 'paint', MINT, r=.012, skip='xXyz', dens=36); b.face((x0, .72, 2.44), X, -Y, 3.0, .52, 'paint', 'cfd2b8', rel=.003, dens=36)
        # glazed tiles
        k = lambda q: dict(rel=.0015, us=1.0, **q)
        F['k_tile'] = b.face((x1 - .70, .2155, 1.30), -X, Z, 2.30, 1.135, 'ktile', 1.0, holes=[(-.29 + .85 - .03, -.29 + 1.92 + .03, .22, 1.09)], rel=.0012, shade=lambda U, V, P: 1 - .16 * np.clip(wob(P, .5, 3), 0, 1.4)[..., None] * [1, 1.1, 1.35])
        F['k_tile2'] = b.face((x0 + .0155, .2, 1.30), Y, Z, 1.80, .57, 'ktile', 1.0, rel=.0012, shade=lambda U, V, P: 1 - .14 * np.clip(wob(P, .5, 5), 0, 1.4)[..., None] * [1, 1.1, 1.35]); b.box((x0, 2.0, 1.30), (x0 + .0165, 2.006, 1.87), 'ktile', .8, r=0, skip='x', grp='vl'); b.box((x0, .2, 1.868), (x0 + .0165, 2.003, 1.873), 'ktile', .8, r=0, skip='x', grp='vl')
        # worktop on masonry piers
        W = dict(mat='blackstone', c='3a3836'); zt, zu = 1.28, 1.235
        b.box((x0, .2, zu), (-.52, .80, zt), r=.006, skip='xy', dens=50, **W); b.box((x0, .80, zu), (-1.99, 2.03, zt), r=.006, skip='xy', dens=50, **W)
        for (a0, c0, a1, c1, sk) in ((-.62, .2, -.52, .76, 'yzZ'), (-1.55, .2, -1.45, .76, 'yzZ'), (x0, .84, -2.03, .94, 'xzZ'), (x0, 1.92, -2.03, 2.02, 'xzZ')): b.box((a0, c0, ZF), (a1, c1, zu), 'paint', MINT, r=.01, skip=sk, dens=40, mul=.96)
        b.box((x0, .94, ZF), (-2.03, 1.92, .62), 'paint', MINT, r=.01, skip='xyYz', dens=40); b.box((x0, .94, .905), (-2.06, 1.92, .935), r=.004, skip='xyY', dens=40, **W); b.box((-1.45, .2, ZF), (-.62, .74, .60), 'paint', MINT, r=.01, skip='xXyz', dens=40)
        b.cbox((x0, .2, ZF), (-.52, .80, zt)); b.cbox((x0, .2, ZF), (-1.99, 2.03, zt))
        # built-in shelves
        yf, xa, xb = 2.59, -2.42, -1.38
        for a0, a1, sk in ((x0, xa, 'xYz'), (xb, -1.25, 'Yz')): b.box((a0, yf, ZF), (a1, y1, 2.62), 'paint', MINT, r=.012, skip=sk, dens=44)
        b.box((xa, yf, 2.50), (xb, y1, 2.62), 'paint', MINT, r=.008, skip='xXY', dens=44); b.box((xa, yf + .04, 2.485), (xb, y1, 2.50), skip='xXY', r=.002, dens=30, **W)
        r_ = np.random.default_rng(12)                                                        # the soffit has lost its plaster: pale broken rim along both edges
        for y_, n_, s_ in ((yf + .046, 15, 1), (y1 - .05, 11, -1)): [blob(b, [(x + rr * w_ * math.cos(t), y_ + s_ * rr * .022 * math.sin(t), 2.4842) for t, rr in zip(np.linspace(0, 6.283, 10)[:-1], r_.uniform(.55, 1.2, 9))], (0, 0, -1), 'plaster', ('d8c3a4', 'cbb08e', 'e3d6c2')[k % 3], grp='vl') for k, (x, w_) in enumerate(zip(r_.uniform(xa + .05, xb - .05, n_), r_.uniform(.02, .075, n_)))]
        for z in (2.12, 1.62, 1.12): b.box((xa - .0, yf + .010, z - .048), (xb, y1, z), r=.007, skip='xXY', dens=44, mat='blackstone', c='262423'); b.face((xa, y1, z - .0485), X, -Y, xb - xa, y1 - yf - .025, 'paint', 'b9c4b4', rel=.0, dens=60, g=.03, shade=lambda U, V, P, z=z: 1 - np.array([.86, .88, .90]) * np.clip((V - .045 - .05 * wob(P * 7 + z, 1, 4) - .02 * wob(P * 31 + z, 1, 5)) / .022, 0, 1)[..., None])
        b.box((xa, yf, ZF), (xb, y1, .555), 'terrazzo', (.46, .33, .30), r=.008, skip='xXYz', dens=40); b.cbox((x0, yf, ZF), (-1.25, y1, 2.62))
        # skirting
        def sk(xa_, ya_, xb_, yb_): b.box((min(xa_, xb_), min(ya_, yb_), ZF), (max(xa_, xb_), max(ya_, yb_), ZF + .115), 'terrazzo', (.52, .37, .34), r=.004, skip='z', grp='vl')
        sk(x1 - .012, .2, x1, y1); sk(-1.25, y1 - .012, -.36, y1); sk(-1.25, yf, -1.238, y1); sk(x0, yf - .012, -1.25, yf); sk(x0, 2.02, x0 + .012, yf); sk(x0, 2.02, -2.02, 2.034); sk(-2.03, .84, -2.018, 1.98); sk(-.52, .2, -.508, .77); sk(-1.5, .752, -.52, .764); sk(-2.0, .94, -1.99, 1.0)
        # hall door frame + leaf
        with b.ctx(grp='vl'):
            with b.at((-.35, 3.07, ZF)): frame(b, .74, 1.95, t=.045, d=.11, c='3d2822')
            with b.at((-.67, y1, 1.925), R=ry(.02)): oldboard(b)
            with b.at((-1.15, y1, 2.80)): b.box((-.026, -.012, -.030), (.026, .002, .030), 'paint', '9fd6c2', r=.011); b.box((-.014, -.024, -.016), (.016, -.010, .018), 'paint', 'b4c9b4', r=.008)
            with b.at((-.70, y1, 2.64), R=ry(.12)): b.box((-.026, -.020, -.016), (.022, .002, .016), 'paint', '8cc9b4', r=.006); b.rod((.022, -.010, .004), (.036, -.012, .010), .005, 'paint', '8cc9b4', seg=6)
            wire(b, (-1.15, y1 - .024, 2.80), (-2.585, 1.62, 3.13), .19, .0042, '1d1d1a', n=17, wig=.012, seed=3)
            with b.at((-.62, .207, 1.86)): b.box((-.16, 0, -.065), (.0, .012, .065), 'plastic', '6a4a3a', r=.003); b.box((-.135, .010, -.04), (-.03, .017, .04), 'plastic', '9c7f63', r=.002)
            b.rod((x0 + .0, .62, 1.56), (x0 + .09, .62, 1.55), .012, 'steel', '8f8b80'); b.rod((x0 + .085, .62, 1.56), (x0 + .085, .62, 1.50), .009, 'steel', '8f8b80')
    def leaf(b):
        panel_leaf(b, .655, 1.875, 'doorwood', '4d2a21', [(.14, .86, .54, .93), (.14, .86, .06, .46)], t=.034, inset=.006, bead=.012); latch(b, .55, .98, y=0, L=.22, c='8f887a'); latch(b, .575, 1.18, y=0, L=.14, horiz=False, c='8f887a'); b.box((.50, -.022, .90), (.545, -.004, .955), 'steel', '9a9280', r=.004)
        for z in (.2, 1.0, 1.7): b.box((-.002, -.004, z), (.045, 0, z + .09), 'steel', '6b645a', r=.001)
    door(b, 'd_khall', (.332, 3.07, ZF + .015), 180, 84, 90, K, .655, 1.875, leaf, label='Hall door')


# ---------------------------------------------------------------------------------------------------------------- corridor
def corridor(b):
    with b.ctx(room=CO):
        floor(b, -3.9, -.3, 2.97, 3.9, ZF + .002, 'terrazzo', (.72, .70, .66), dens=38); b.cbox((-3.9, 3.2, .1), (-.3, 4.1, ZF))
        ceil(b, -3.75, -.24, 3.2, 3.9, 3.1, 'plaster', '9db3ab', dens=36)
        # recess in front of the bathroom: lower soffit, pier with the basin
        b.face((-3.75, 3.2, 2.42), X, -Y, 1.15, .23, 'paint', TEAL, dens=36, rel=.002); b.face((-2.6, 3.2, 2.42), -X, Z, 1.15, .70, 'paint', TEAL, dens=36)
        F['pier'] = b.face((-2.6, 3.2, ZF), -Y, Z, .23, 1.92, 'paint', '86c4b8', dens=60, rel=.003); b.box((-2.6, 2.98, 2.40), (-2.595, 3.2, 2.43), 'paint', TEAL, r=0, grp='vl')
    wall(b, 'y', 2.85, 2.97, -3.75, -2.6, .4, 2.46, pos=side(CO, 'paint', TEAL, z0=ZF, z1=2.42, n='c_bath'), holes=[hole(-3.66, -2.98, ZF, 2.32, CO, 'paint', TEAL, side='pos', depth=.06, sides='LRTB')])
    # closed bathroom door: dark laminate with strips torn away, orange and cream boards below
    with b.at((-3.02 + .02, 2.935, ZF), a=180), b.ctx(room=CO, grp='vl'):
        w, h = .64, 1.80
        b.box((0, 0, 0), (w, .02, h), 'tabwood', '43372f', r=.003, rot=1); r = np.random.default_rng(6)
        for x, wd, z, z2, n_ in ((.085, .058, 1.03, h - .01, 5), (.150, .010, 1.22, 1.66, 2), (.335, .016, 1.06, 1.70, 2), (.365, .007, 1.18, h - .02, 1), (.440, .012, 1.01, 1.55, 2), (.545, .022, 1.10, h - .01, 3)):          # the plywood shows, its edges splintered
            t = np.linspace(z, z2, 44); q = np.stack([t * 0 + x, t * 0, t], 1); lo, hi = x + .006 * wob(q * 9 + x, 1, 3) + .003 * wob(q * 40, 1, 4), x + wd + .006 * wob(q * 9 + x + 5, 1, 5) + .003 * wob(q * 40, 1, 6)
            b.patch(np.stack([np.stack([lo, 0 * t - .0015, t], 1), np.stack([np.maximum(hi, lo + .003), 0 * t - .0015, t], 1)], 1), 'oldwood', 'a0714b', rot=1, mul=np.clip(.85 + .35 * wob(q * 6, 1, 7), .5, 1.2)[:, None, None] * np.ones((44, 2, 3)))
            for k in range(n_ * 2): u = x + wd * r.random(); s = r.uniform(.05, .17); e = -1 if k % 2 or z2 > h - .05 else 1; y0 = z + .01 if e < 0 else z2 - .01; g_ = r.uniform(.003, .008); P_ = np.array([[(u - g_, -.0016, y0), (u + g_, -.0016, y0)], [(u + .004 * r.normal() - .0006, -.0016, y0 + e * s), (u + .004 * r.normal() + .0006, -.0016, y0 + e * s)]]); b.patch(P_ if e > 0 else P_[::-1], 'oldwood', ('a0714b', '8a5f3e')[k % 2], rot=1)
        b.box((.0, -.004, .80), (w, .0, .955), 'tabwood', '3a2f29', r=.002, skip='Y'); b.box((.012, -.007, .425), (w - .012, .0, .795), 'oldwood', '99704c', r=.002, skip='Y'); b.box((.004, -.006, .015), (w - .004, .0, .418), 'plastic', 'd3c5b0', r=.002, skip='Y', mul=.94)
        for a, e in (((-.05, -.012, -.0), (.0, .03, h + .05)), ((w, -.012, 0), (w + .05, .03, h + .05)), ((-.05, -.012, h), (w + .05, .03, h + .05))): b.box(a, e, 'doorwood', '33231f', r=.003)
        latch(b, w - .10, 1.02, y=-.006, L=.16, c='8f887a')
    wall(b, 'y', 3.9, 4.1, -4.62, -.24, .0, 3.2, neg=[side(CO, 'paint', TEAL, a0=-3.75, a1=-.36, z0=ZF, z1=3.1, n='c_back'), side(SH, 'brickw', SHW, a0=-4.62, a1=-3.9, z1=2.62, n='s_ret')], pos=side('cream', 'paint', CREAM, a0=-4.42, a1=-.52, z0=.43, n='cr_front'))
    wall(b, 'x', -.36, -.24, 3.2, 3.9, 2.35, 3.2, neg=side(CO, 'paint', TEAL, z1=3.1), pos=side('hall', 'paint', HTQ))
    with b.ctx(room=CO): b.face((-.36, 3.9, 2.35), X, -Y, .12, .7, 'paint', 'a9c9be', dens=36); b.face((-.36, 3.9, ZF), X, Z, .12, 1.86, 'paint', TEAL, dens=40); b.face((-3.75, 2.97, 2.35), Y, Z, .23, .11, 'paint', '9cc7bf', dens=40)
    # basin on the pier
    with b.at((-2.6, 3.085, 1.13), a=-90), b.ctx(room=CO, grp='vl'):
        c = 'd9d6c8'; n = 25; th = np.linspace(0, np.pi, n)
        def ring(rx_, ry_, z, y0=0.0): return np.stack([rx_ * np.cos(th), -y0 - ry_ * np.sin(th) ** .8, np.full(n, z)], 1)
        A = [ring(.10, .16, -.17), ring(.17, .27, -.10), ring(.215, .37, -.01), ring(.225, .40, .035), ring(.215, .39, .05), ring(.185, .345, .045), ring(.155, .29, -.02), ring(.10, .18, -.085), ring(.001, .02, -.10)]
        b.patch(np.array(A)[:, ::1], 'plastic', c, flip=True, rough=.35); b.box((-.225, -.075, .0), (.225, 0, .085), 'plastic', c, r=.02, rough=.35)
        for x in (-.09, .09): b.tube([(x, -.045, .085), (x, -.045, .088)], .012, 'plain', '2a2723', seg=8)
        b.tube([(0, -.16, -.15), (0, -.15, -.28), (0, -.02, -.34)], .017, 'plastic', 'c9c5b8', seg=8)
        b.cbox((-.2, -.38, -.1), (.2, 0, .08))
    # shed door: masonry head, frame, panelled leaf turned back against the wall
    wall(b, 'x', -3.9, -3.75, 3.2, 3.9, 2.35, 3.2, neg=side(SH, 'brickw', SHW, z1=2.62), pos=side(CO, 'paint', TEAL, z1=3.1)); wall(b, 'x', -3.9, -3.75, 2.97, 3.27, ZF, 2.35, pos=side(CO, 'paint', '9cc7bf', dens=46), col=True)
    with b.ctx(room=CO, dens=40):
        b.face((-3.9, 3.9, ZF - .1), X, Z, .15, 1.97, 'paint', '9cc7bf'); b.face((-3.9, 3.275, .3), -Y, Z, .08, 2.06, 'brickw', SHW); b.patch(np.array([[(-3.75, 3.27, ZF), (-3.9, 3.27, ZF)], [(-3.75, 3.27, 2.35), (-3.9, 3.27, 2.35)]]), 'paint', '9cc7bf'); b.patch(np.array([[(-3.9, 3.9, 2.35), (-3.75, 3.9, 2.35)], [(-3.9, 3.27, 2.35), (-3.75, 3.27, 2.35)]]), 'paint', TEAL)
        with b.ctx(grp='vl', room=SH):
            for y in (3.25, 3.868): b.box((-3.915, y, .46), (-3.868, y + .04, 2.40), 'oldwood', '3d2a23', r=.004, rot=1)
            b.box((-3.915, 3.25, 2.36), (-3.868, 3.908, 2.41), 'oldwood', '34241e', r=.004); b.box((-3.93, 3.24, .42), (-3.76, 3.90, .50), 'crackcon', '8a7f73', r=.012, skip='z')
    with b.ctx(room=SH, dens=34): b.face((-3.9, 3.92, -.1), -Y, Z, .74, .56, 'brickw', 'd6cfc2', shade=grime(.4, .45, var=.12, seed=4))
    def leaf(b):
        P = [(.12, .46, .53, .94), (.54, .88, .53, .94), (.12, .88, .38, .46), (.12, .46, .05, .32), (.54, .88, .05, .32)]
        panel_leaf(b, .585, 1.84, 'doorwood', '5b2a22', P, t=.036); latch(b, .47, .92, y=0, L=.2, c='7d776b'); latch(b, .47, .92, y=.04, L=.2, c='7d776b')
    door(b, 'd_shed', (-3.765, 3.862, ZF + .008), -90, 84, 92, CO, .585, 1.84, leaf, label='Shed door')


# ---------------------------------------------------------------------------------------------------------------- bedroom
def bedroom(b):
    x0, x1, y0, y1 = .55, 3.4, .2, 3.27; gw = (.74, 1.62, 1.42, 2.36); pd = (2.65, 3.25, ZF, 2.40)
    with b.ctx(room=BE):
        floor(b, x0, 3.55, y0, 3.4, ZF + .004, 'terrazzo2', (.98, .91, .83), name='b_floor', rough=.8, col=False)
        ceil(b, x0, x1, y0, y1, ZC, 'paint', 'bdb6ab', name='b_ceil', shade=grime(.01, 0, var=.14, seed=17))
        b.box((x0, y0, 2.43), (x1, .76, 2.55), 'paint', BEDC, r=.012, skip='xXyz', dens=36); b.face((x0, .76, 2.43), X, -Y, 2.85, .56, 'paint', BEDC, rel=.003, dens=36)
    wall(b, 'y', 3.27, 3.4, .55, 3.55, .4, 3.2, neg=side(BE, 'paint', BEDC, a1=x1, z0=ZF, z1=ZC, n='b_back'), pos=[side('hall', 'paint', HTQ, a0=.41, a1=2.35, z0=.4, n='h_front2'), side('hall', 'mud', 'cfcac0', a0=2.35, a1=3.05, z0=.4)], holes=[hole(.72, 1.46, ZF, 2.37, BE, 'paint', HTQ)])
    wall(b, 'x', x1, 3.55, .2, 3.4, .23, 3.2, neg=side(BE, 'paint', BEDC, a1=y1, z0=ZF, z1=ZC, n='b_xp'), pos=[side(GA, 'paint', GAR, a1=2.5, z0=.25, z1=2.46, n='g_xm'), side(PO, 'paint', FAC, a0=2.62, z0=.23, z1=2.45, n='p_bed')], holes=[hole(*gw, BE, 'paint', 'd9d5c4', sides='LRTB', solid=True), hole(*pd, BE, 'paint', 'd0ccbe')])
    with b.ctx(room='hall'):
        b.face((.41, 3.4, .4), -Y, Z, .2, 2.8, 'paint', HTQ, dens=40)
    with b.ctx(room=BE, grp='vl'):
        with b.at((.72, 3.285, ZF)): frame(b, .74, 1.86, t=.042, d=.10, c='3a2520')
        with b.at((3.515, 2.65, ZF), a=90): frame(b, .60, 1.89, t=.045, d=.09, c='6a4030')
        def sk(a0, c0, a1, c1): b.box((a0, c0, ZF), (a1, c1, ZF + .10), 'cement', '7b756d', r=.004, skip='z')
        sk(x0, .2, x0 + .012, y1); sk(x0, .2, x1, .212); sk(x1 - .012, .2, x1, 2.65); sk(1.46, y1 - .012, x1, y1)
        with b.at((1.32, .2, 1.98), a=180): board(b, .20, .13, 2, c='e6e2d6', plate='cfcab9')
        with b.at((1.95, y1, 1.70)): board(b, .24, .16, 2, c='7d4336', plate='d6d2c4')
        with b.at((x1, 2.42, 1.75), a=90 - 180): board(b, .22, .12, 3, plate='cfcab9')
        with b.at((2.1, y1, 2.62)): tubelight(b, (0, 0, 0), 0)
        with b.at((2.35, y1 - .0, 2.80)): bulb(b, (0, -.02, 0), r=.022, wall=0)
        with b.at((x1, 2.45, 2.72)): b.rod((0, 0, 0), (-.03, 0, 0), .02, 'plastic', 'd9d5c6', seg=8); b.ball((-.05, 0, 0), .022, 'plastic', '3f9f93')
    # grilled window into the garage: two casements of figured glass, green on the garage side
    with b.at((3.515, gw[1], gw[2]), a=-90): pass
    with b.at((3.50, gw[0], gw[2]), a=90):
        steelwin(b, gw[1] - gw[0], gw[3] - gw[2], 2, 3, BE, GA, panes={(i, j): (('4a4a44', '53544c', '45463f')[(i + 2 * j) % 3], '6f8f7c') for i in range(2) for j in range(3)}, k=1.55, lit=0)
    from props import soft
    def door_things(b):                                                                      # a cloth thrown over the corner, a checked bag on the handle
        with b.ctx(grp='vl'):
            for dx, y_, w_, L_, fl, k_ in ((.585, .052, .25, .84, 0, 1.0), (.655, -.022, .22, .78, 180, .92)): soft(b, 'sheet0', (dx, y_, 1.812), (w_, .085, L_), fl, 'cloth', 'mustard', lv=1, sh=(.40 * k_, .84 * k_))
            q = np.array([[(.46, -.045, 1.800), (.70, -.045, 1.800)], [(.46, .0, 1.818), (.70, .0, 1.818)], [(.46, .034, 1.818), (.70, .034, 1.818)], [(.46, .075, 1.800), (.70, .075, 1.800)]]); mt, uv = hero('mustard'); u_, v_ = np.meshgrid(np.linspace(uv[0], uv[2], 2), np.linspace(uv[1], uv[1] + .2 * (uv[3] - uv[1]), 4)); b.patch(q, mt, None, uv=np.stack([u_, v_], -1), grp='ds')
            soft(b, 'sheet0', (.618, .050, 1.055), (.13, .075, .55), 0, 'cloth', 'checkbw', lv=1, sh=(.40, .80)); soft(b, 'sheet0', (.640, -.006, 1.045), (.10, .06, .47), 180, 'cloth', 'checkbw', lv=1, sh=(.38, .74)); from props import crumple; crumple(b, (.625, .035, 1.01), .09, .07, .07, '4c4c48', 'cloth', seed=4, seg=12, rows=7)
    def leaf(b):
        panel_leaf(b, .635, 1.80, 'paint', '8a4c36', [(.10, .90, .54, .955), (.10, .90, .045, .47)], t=.034, inset=.005, bead=.010, back=True); door_things(b); latch(b, .53, .96, y=.034 + .004, L=.2, c='8f887a')
        for z in (.2, .95, 1.62): b.box((-.002, -.003, z), (.045, 0, z + .09), 'steel', '6b645a', r=.001)
    door(b, 'd_bed', (.775, 3.285, ZF + .015), 0, -80, -92, BE, .635, 1.80, leaf, label='Bedroom door')
    def leaf2(b):
        P_ = [(x_, x_ + .115, .475, .945) for x_ in (.125, .325, .525, .725)] + [q_ for i in range(5) for q_ in ((.125, .215, .050 + .076 * i, .104 + .076 * i), (.285, .875, .050 + .076 * i, .104 + .076 * i))]          # five deep flutes above, bevelled boards below
        panel_leaf(b, .505, 1.83, 'paint', '5e352e', P_, t=.034, inset=.009, bead=.012); b.box((.405, -.030, .745), (.440, -.006, .800), 'steel', 'b9b7ae', r=.006); b.tube([(.411, -.018, .800), (.411, -.018, .822), (.423, -.018, .830), (.434, -.018, .822), (.434, -.018, .800)], .0035, 'steel', 'b9b7ae', seg=6); latch(b, .40, .80, y=0, L=.18, c='7d776b'); latch(b, .44, 1.62, y=.034 + .012, L=.20, horiz=False, c='7d776b')
    door(b, 'd_porch', (3.44, 3.203, ZF + .012), -90, -80, -86, BE, .505, 1.83, leaf2, label='Porch door')


# ---------------------------------------------------------------------------------------------------------------- garage, porch, stairs
def garage(b):
    x0, x1, y1, z0, zc = 3.55, 5.45, 2.5, .25, 2.46; sh = streaks(.7, .22, 7, grime(.5, .30, var=.09, seed=8))
    wall(b, 'x', x1, 5.6, -.02, 2.62, -.1, 2.46, neg=side(GA, 'paint', GAR, a0=0, a1=y1, z0=z0, n='g_xp', shade=sh), pos=side('lane', 'paint', FAC, n='gar_out', dens=32, shade=streaks(1.2, .2, 3, grime(.9, .38, var=.08, seed=3))))
    wall(b, 'y', y1, 2.62, x0, 5.6, .1, 2.46, neg=side(GA, 'paint', GAR, a1=x1, z0=z0, n='g_back', shade=sh), pos=side(PO, 'paint', 'e6e8e6', z0=.23, n='p_gar'), holes=[hole(3.62, 4.30, z0, 2.04, PO, 'paint', 'dcdcd6')])
    with b.ctx(room=GA):
        floor(b, x0, x1, 0, 2.62, z0, 'cement', '7d776c', name='g_floor', dens=36); b.cbox((3.55, -.13, -.2), (5.6, 2.62, z0)); F['g_ceil'] = b.face((x0, y1, zc), X, -Y, 1.9, y1 + .13, 'plaster', 'b9b4a6', dens=30, shade=grime(.01, 0, var=.16, seed=6)); b.face((x0, -.02, z0 - .02), Y, Z, .23, 2.24, 'paint', GAR); b.face((x1, .01, z0 - .02), -Y, Z, .17, 2.24, 'paint', GAR); b.face((5.46, -.02, z0 - .02), -X, Z, .17, 1.9, 'paint', GAR); b.face((x0, -.02, 2.32), X, -Y, 1.95, .22, 'plaster', 'a59e90')
        b.box((x0, -.16, .2), (5.3, .02, z0), 'cement', '857d70', r=.004, skip='zxX', dens=24)
        for q in (((x0, .02, 2.12), (x0 + .05, y1, zc), 'xyYZ'), ((x1 - .05, .02, 2.12), (x1, y1, zc), 'XyYZ'), ((x0, y1 - .05, 2.12), (x1, y1, zc), 'xXYZ')): b.box(q[0], q[1], 'plaster', GARW, r=.01, skip=q[2], dens=36)
        with b.ctx(grp='vl'):
            b.box((x0, -.012, 2.30), (x1, .10, 2.46), 'plaster', 'a59e90', r=.01)
            with b.at((x0 + .002, .42, 1.55), a=90): b.box((-.05, -.03, -.08), (.05, 0, .08), 'metalpaint', '8d867c', r=.004)
            pipe(b, [(x0 + .012, .42, 1.63), (x0 + .012, .42, 2.03)], .009, 'plastic', 'a8a096')
            # where the mains came in: a taped bundle out of the ceiling, a bakelite connector, thin wires hanging from it in loops
            for q, rr, c_ in (([(.058, .49, 2.46), (.078, .455, 2.37), (.103, .41, 2.29), (.092, .375, 2.225)], .0105, '1a1917'), ([(.058, .445, 2.46), (.098, .425, 2.34), (.116, .385, 2.25)], .0075, '211f1c'), ([(.060, .52, 2.46), (.085, .50, 2.39), (.110, .445, 2.31), (.105, .39, 2.24)], .0045, '8b867b'), ([(.062, .47, 2.46), (.120, .45, 2.38), (.125, .405, 2.30), (.100, .36, 2.23)], .0045, '26241f')): b.tube(smooth(np.array(q) + [x0, 0, 0], 5), rr, 'plastic', c_, seg=7)
            b.ball((x0 + .097, .378, 2.228), .021, 'plastic', '1a1917', seg=10, rows=7, sq=(1, 1.25, .9))
            with b.at((x0 + .108, .335, 2.262), a=70), b.at((0, 0, 0), R=ry(math.radians(28))): b.box((-.034, -.013, -.015), (.034, .013, .015), 'plastic', '3a2a22', r=.004)
            for q, rr, c_ in (([(.095, .37, 2.22), (.108, .30, 2.16), (.088, .205, 2.125), (.066, .150, 2.075), (.040, .070, 2.115)], .0030, '1b1a18'), ([(.110, .40, 2.27), (.150, .37, 2.13), (.130, .325, 1.985), (.070, .335, 1.872), (.034, .385, 1.842), (.026, .432, 1.905), (.044, .438, 2.03), (.090, .415, 2.13), (.104, .40, 2.25)], .0026, '2c2a26'),
                              ([(.087, .36, 2.21), (.066, .255, 2.155), (.055, .165, 2.055), (.040, .150, 1.935), (.042, .195, 1.862), (.050, .262, 1.880), (.058, .290, 1.985), (.056, .240, 2.075), (.062, .180, 2.065)], .0024, '4b4f46'), ([(.110, .43, 2.30), (.150, .455, 2.19), (.092, .452, 2.075), (.012, .424, 1.99)], .0028, '8b867b'), ([(.096, .395, 2.225), (.132, .415, 2.12), (.076, .412, 2.045), (.013, .417, 1.98)], .0028, '1f1e1b'),
                              ([(.083, .345, 2.205), (.078, .235, 2.09), (.055, .118, 2.02), (.046, .082, 1.915), (.052, .100, 1.858), (.064, .088, 1.822), (.060, .070, 1.838)], .0028, '1b1a18'), ([(.094, .40, 2.24), (.142, .30, 2.19), (.126, .19, 2.10), (.070, .195, 2.005), (.060, .275, 1.965), (.068, .345, 2.03), (.058, .39, 2.09), (.050, .36, 2.03), (.056, .30, 1.93)], .0021, '33302b'), ([(.060, .135, 2.085), (.12, .045, 2.105), (.23, .015, 2.125), (.34, .020, 2.10)], .0018, '35322c')): b.tube(smooth(np.array(q) + [x0, 0, 0], 6), rr, 'plastic', c_, seg=5, cap=True)
            webs(b, [(x0 + .02, .03, 2.10), (x0 + .16, .015, 2.115), (x0 + .52, .010, 2.115)], [(x0 + .012, .025, 1.80), (x0 + .012, .20, 2.02), (x0 + .07, .26, 2.12), (x0 + .20, .012, 1.92)], 46, 3); webs(b, [(x0 + .30, .012, 2.115), (x0 + .60, .010, 2.115)], [(x0 + .20, .012, 1.98), (x0 + .46, .012, 1.96)], 20, 4, sag=(.005, .03))
            b.rod((4.4, 1.3, zc), (4.4, 1.3, zc - .06), .006, 'rust', .9, seg=5); b.tube([(4.4, 1.3, zc - .06), (4.42, 1.3, zc - .09), (4.40, 1.3, zc - .11), (4.38, 1.3, zc - .09)], .005, 'rust', .9, seg=5)
    with b.ctx(room=PO, grp='vl'):
        with b.at((3.62, 2.505, z0)): frame(b, .68, 1.80, t=.045, d=.10, c='6a4030')
    def leaf(b):
        panel_leaf(b, .575, 1.74, 'oldwood', '7a5236', [(.13, .87, .06, .42), (.13, .87, .50, .93)], t=.034, inset=.008); latch(b, .46, .92, y=.034 + .012, L=.18, c='a39b8c'); latch(b, .50, 1.05, y=0, L=.24, horiz=False, c='a39b8c'); b.box((.44, -.03, .80), (.49, -.012, .87), 'steel', 'a9a190', r=.006); b.ball((.465, -.03, .93), .026, 'steel', 'b5ad9c')
    door(b, 'd_garage', (3.673, 2.515, z0 + .012), 0, 0, -95, GA, .575, 1.74, leaf, label='Garage door')


def oldboard(b):
    """two bakelite plates with sockets and switches from long ago in a painted-over plate, local: faces -y"""
    b.meta.setdefault('boards', []).append(dict(p=(b.R @ np.array([0, -.02, 0]) + b.t).round(3).tolist(), room=b.room, n=2)); hole = lambda x, z, r=.0042, y=-.0135: b.tube([(x, y, z), (x, y + .002, z)], r, 'plastic', '14100d', seg=7)
    b.box((-.125, -.009, -.098), (.125, 0, .098), 'paint', '96d3bf', r=.003); b.box((-.082, -.0096, -.066), (.072, -.006, .062), 'plastic', '2a1d15', r=.001, skip='Y')
    b.box((-.080, -.013, .006), (-.018, -.006, .056), 'plastic', '9c7a58', r=.002, skip='Y'); b.box((-.012, -.012, .008), (.052, -.006, .052), 'plastic', '4a3627', r=.003, skip='Y'); b.box((.052, -.013, .012), (.066, -.006, .036), 'plastic', 'e2ddcd', r=.002, skip='Y'); [hole(x, z, .0036) for x, z in ((-.066, .042), (-.050, .034), (-.034, .042), (-.050, .018), (-.070, .014))]
    b.box((-.078, -.013, -.064), (.050, -.006, .001), 'plastic', '96714d', r=.002, skip='Y'); b.box((.006, -.016, -.048), (.024, -.012, -.012), 'plastic', '3a2a1d', r=.002, skip='Y'); [hole(x, z, .0048) for x, z in ((-.044, -.014), (-.042, -.030), (-.056, -.044), (-.030, -.046), (-.050, -.054))]; [b.ball((x, -.010, z), .0035, 'steel', '5d6a5e', seg=6, rows=4) for x in (-.112, .112) for z in (-.085, .085)]


def cover(b, w, h, d, c, mul, mask=None, mat='plastic', seed=0):
    """domed cover of an electricity meter, clouded with age, local: faces -y, foot at y = 0"""
    U, V = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-1, 1, 23)); hw = 1 - .58 * np.clip((V - .42) / .58, 0, 1) ** 2.6; k = (1 - np.abs(U) ** 7) ** .5 * (1 - np.abs(V) ** 9) ** .5
    P = np.stack([w / 2 * U * hw, -d * k * (1 + .03 * wob(np.stack([U, V, 0 * U], -1), .8, seed)), h / 2 * V], -1); b.patch(P, mat, c, grp='ds', mul=mul(U, V)[..., None] * np.ones(3) if mul(U, V).ndim == 2 else mul(U, V), mask=None if mask is None else mask((U[:-1, :-1] + U[1:, 1:]) / 2, (V[:-1, :-1] + V[1:, 1:]) / 2))
    b.box((-w / 2 - .006, -.012, -h / 2 - .006), (w / 2 + .006, 0, h * .24), mat, c, r=.005, skip='Y', mul=.7)


def mains(b):
    """the two boards with the electricity meters, the wires between them and the pole they hang from"""
    red, blk, wht = '6b3026', '1b1a18', 'dedad0'; W_ = lambda p, r=.0042, c='26241f', seg=5: b.tube(smooth(p, 4), r, 'plastic', c, seg=seg, cap=False)
    with b.at((5.12, 2.62, 2.13), a=180):                                                    # on the garage wall: seen from the front the meter is on the left
        b.box((-.22, -.024, -.17), (.22, 0, .15), 'doorwood', red, r=.004, rot=1, mul=.95); b.box((-.225, -.028, -.176), (.225, .0, -.158), 'oldwood', '8d8371', r=.003)
        with b.at((-.10, -.024, .035)): cover(b, .225, .33, .125, 'b0a89c', lambda U, V: np.clip(.80 + .22 * V * 0 + .30 * np.exp(-((V + .22) / .07) ** 2) + .24 * np.exp(-((V + .62) / .05) ** 2) - .26 * np.clip(V - .1, 0, 1) - .22 * (np.abs(U) > .82) + .07 * wob(np.stack([U, V, 0 * U], -1), .35, 4), .3, 1.25)[..., None] * np.array([1.0, .955, .90]))
        for x in (-.155, -.075): b.rod((x, -.055, -.125), (x, -.055, -.160), .014, 'plastic', wht, seg=9)
        b.box((.055, -.078, -.085), (.165, -.022, .085), 'plastic', blk, r=.006)                 # iron switch, its lid gone: two porcelain fuses
        for x in (.090, .131): b.box((x - .015, -.092, -.008), (x + .015, -.074, .066), 'plastic', wht, r=.005); b.box((x - .006, -.095, .008), (x + .006, -.090, .024), 'plastic', '5b5348', r=.001); b.box((x - .006, -.095, .038), (x + .006, -.090, .052), 'plastic', '5b5348', r=.001); b.box((x - .013, -.086, -.044), (x + .013, -.074, -.020), 'plastic', 'b9b4a8', r=.003)
        b.rod((.163, -.050, -.050), (.190, -.066, -.010), .006, 'rust', .7, seg=6); b.box((.182, -.076, -.014), (.198, -.060, .012), 'rust', .8, r=.003)
        with b.at((.085, -.024, -.130), R=ry(.07)): b.box((-.070, -.036, -.022), (.070, 0, .022), 'plastic', 'e4e0d6', r=.007); [b.ball((x, -.036, 0), .007, 'plastic', '1d1b18', seg=7, rows=5, sq=(1, .4, 1)) for x in (-.050, .050)]
        for p in ([(-.155, -.055, -.158), (-.15, -.05, -.20), (-.06, -.04, -.19), (.0, -.035, -.15), (.018, -.04, -.128)], [(-.075, -.055, -.158), (-.06, -.05, -.185), (-.01, -.04, -.165), (.018, -.04, -.135)], [(.155, -.035, -.128), (.178, -.04, -.10), (.150, -.05, -.082)], [(.03, -.03, -.115), (.05, -.04, -.095), (.09, -.05, -.088)]): W_(p, .0032, '5a4a40')
    H1, H2, T1, T2 = np.array([4.98, 2.640, 2.372]), np.array([5.07, 2.652, 2.352]), np.array([5.06, 3.19, 2.385]), np.array([5.15, 2.94, 2.372])
    b.rod((4.98, 2.622, 2.385), (4.98, 2.655, 2.360), .004, 'rust', .8, seg=5); b.tube([H1 + [.020 * math.cos(q), .012, .022 * math.sin(q)] for q in np.linspace(0, 6.28, 11)], .005, 'plastic', 'e0ddd2', seg=5, cap=False)      # porcelain ring under the ceiling
    # a bamboo pole tied under the slab, the white pipe that comes down beside the stairs pushed over its end
    bam = smooth([(5.20, 2.84, 2.368), (5.14, 3.02, 2.374), (5.07, 3.24, 2.376), (5.02, 3.42, 2.372)], 4); b.tube(bam, .0135, 'oldwood', 'b3a78c', seg=8); [b.tube([p - unit(q - p) * .004, p + unit(q - p) * .004], .0155, 'oldwood', '8d8068', seg=8) for p, q in ((bam[3], bam[4]), (bam[7], bam[8]), (bam[10], bam[11]))]
    pipe(b, [(5.045, 3.33, 2.374), (5.00, 3.473, 2.385), (4.88, 3.474, 2.44), (3.72, 3.474, 3.40), (3.70, 3.474, 3.62)], .0165, 'plastic', 'c5cbc4', bend=.12); wire(b, (3.70, 3.474, 3.61), (3.60, 3.44, 3.80), -.03, .005, '4a453c', n=7, wig=.01)
    for T in (T1, T2):
        for k in range(3): b.tube([T + [.003 * k - .004, .018 * math.cos(q) + .004 * k, .022 * math.sin(q) + .004] for q in np.linspace(0, 6.28, 10)], .0022, 'plastic', '4b443a', seg=4, cap=False)
        b.rod(T + [0, 0, .02], T + [.004, .004, .048], .003, 'rust', .8, seg=4)
    r = np.random.default_rng(5)
    for k, (s, c) in enumerate(((.075, '2b2823'), (.085, '3a2f26'), (.060, '26241f'), (.115, '24221e'))): wire(b, T1 + [.01 * k, -.01, -.012], H1 + [.004 * k, .012, .004 * k - .01], s, .0042, c, n=13, wig=.018, seed=k + 2, seg=5)
    thick = [T1 + [.01, 0, -.02], (5.13, 3.10, 2.28), (5.22, 2.98, 2.20), (5.31, 2.87, 2.14), (5.37, 2.80, 2.05), (5.41, 2.75, 1.94), (5.44, 2.71, 1.84), (5.445, 2.70, 1.79)]; W_(thick, .0075, '1f1d1a', 6); W_([(x + .006 * math.sin(i * 2), y + .010, z + .006) for i, (x, y, z) in enumerate(thick[:-1])], .0045, '2e2923')
    W_([(5.24, 2.955, 2.19), (5.20, 2.90, 2.13), (5.12, 2.83, 2.17), (5.06, 2.76, 2.235), (5.02, 2.70, 2.225), (5.01, 2.675, 2.19)], .0038, '3b2320'); W_([(5.22, 2.96, 2.20), (5.17, 2.86, 2.16), (5.10, 2.78, 2.25), (5.04, 2.70, 2.31), H2 - [.05, 0, 0]], .0038, '4a2a24'); W_([H1 + [0, .01, -.02], (4.99, 2.68, 2.29), (5.00, 2.69, 2.24), (5.025, 2.69, 2.205)], .0042, '26241f'); W_([H1 + [.01, .01, -.02], (5.03, 2.70, 2.30), (4.96, 2.71, 2.25), (4.975, 2.69, 2.20)], .0038, '3a201c')
    # beyond the store window: a second meter, violet behind the window of its dirty case
    with b.at((5.47, 4.0, 2.10), R=ry(.05)):
        b.box((-.06, -.024, -.18), (.30, 0, .17), 'doorwood', red, r=.004, rot=1, mul=.8)
        with b.at((-.14, -.026, .015)):
            cover(b, .43, .40, .16, 'a8957f', lambda U, V: np.clip(.80 - .30 * np.clip(np.abs(V + .05) - .35, 0, 1) - .20 * (np.abs(U) > .80) + .16 * wob(np.stack([U, V, 0 * U], -1), .42, 9), .3, 1.15), mask=lambda U, V: (np.abs(U + .10) > .46) | (np.abs(V + .06) > .52), seed=6)
            b.box((-.205, -.012, -.19), (.205, .002, .12), 'plastic', '5d5146', r=.004); b.box((-.115, -.118, -.115), (.070, -.02, .085), 'plastic', '8d5f86', r=.012); b.box((-.090, -.121, .020), (.040, -.116, .062), 'plastic', '6f8a5e', r=.002); b.box((-.090, -.121, -.050), (.040, -.116, .008), 'plastic', 'c9b6c4', r=.002); b.rod((.030, -.116, -.080), (.030, -.123, -.080), .020, 'plastic', 'b9a9b6', seg=12)
        with b.at((.175, -.024, .055), R=ry(-.04)): b.box((-.030, -.030, -.066), (.030, 0, .066), 'plastic', 'e2dfd6', r=.006); b.box((-.012, -.038, -.018), (.012, -.028, .020), 'plastic', 'f1efe6', r=.003)
        W_([(-.33, -.04, -.17), (-.335, -.025, -.34), (-.33, -.016, -.50), (-.332, -.016, -.60)], .0036, '7a6d58'); b.ball((-.332, -.018, -.61), .009, 'plastic', '9b8a6c', seg=6, rows=4)
        kn = np.array([-.06, -.03, -.36]); b.ball(kn, .017, 'plastic', '4c4338', seg=7, rows=5, rel=.25); W_([(-.14, -.05, -.18), (-.12, -.04, -.27), kn], .0040, '3a342c'); W_([(-.06, -.05, -.18), (-.045, -.035, -.27), kn], .0040, '6b5a44'); W_([kn, (.02, -.03, -.405), (.10, -.03, -.395), (.19, -.03, -.40), (.27, -.035, -.33), (.325, -.03, -.20), (.33, -.02, -.02), (.29, -.03, .10)], .0052, '2b2822'); W_([(.02, -.03, -.40), (.10, -.03, -.42), (.14, -.03, -.33), (.19, -.03, -.22), (.21, -.03, -.10), (.19, -.05, -.01)], .0044, '55483a')
        wire(b, (-.075, -.012, -.40), (-.15, -.010, -1.80), .0, .003, '2b2926', n=14, wig=.02, seed=9)


def porch(b):
    x0, z0, zc = 3.55, .23, 2.424; W = 'store'
    with b.ctx(room=PO):
        F['p_floor'] = b.face((x0, 2.62, z0), X, Y, 2.12, .86, 'cement', '94826d', rel=.008, dens=36, g=.2); skirt(b, x0, x0 + 2.12, 2.62, 3.48, z0); b.patch(np.array([[(x0 - .03, y_, z0 - .004) for y_ in (2.59, 3.5)], [(x0 + .02, y_, z0 - .004) for y_ in (2.59, 3.5)]])[:, ::-1], 'cement', '867a68', grp='vl'); b.patch(np.array([[(x_, 2.59, z0 - .004) for x_ in (x0, 4.6, x0 + 2.12)], [(x_, 2.64, z0 - .004) for x_ in (x0, 4.6, x0 + 2.12)]]), 'cement', '867a68', grp='vl')
        b.box((x0, 3.46, -.12), (5.67, 3.51, z0 + .012), 'crackcon', 'a99c84', r=.012, skip='zx', dens=30); b.cbox((x0, 3.45, -.12), (5.67, 3.51, z0 + .012)); b.cbox((x0, 2.5, -.2), (5.68, 3.45, z0))
        # the slab: level as far as the board, then its free end hangs towards the lane; the lip is broken and mossy
        xs, xe, ze = 5.0, 5.84, 2.165; s_ = np.array([xe - xs, 0, ze - zc]); Ls = float(np.linalg.norm(s_)); g_ = grime(.01, 0, var=.14, seed=2)
        F['p_ceil'] = b.face((x0, 3.45, zc), X, -Y, xs - x0, .83, 'plaster', 'dcdbd3', dens=36, shade=g_)
        F['p_ceil2'] = b.face((xs, 3.45, zc), s_ / Ls, -Y, Ls, .83, 'plaster', 'd6d3c9', dens=36, shade=lambda U, V, P: g_(U, V, P) * (1 - np.clip((U - Ls + .10 + .05 * wob(P, .14, 3)) / .10, 0, 1)[..., None] * np.array([.50, .52, .60])))
        y_ = np.linspace(2.605, 3.468, 30); q_ = np.stack([y_, 0 * y_, 0 * y_], 1); lip = np.stack([np.stack([xe + dx + a_ * wob(q_, .09, 31 + k), y_, z + a_ * .8 * wob(q_, .11, 41 + k)], 1) for k, (dx, z, a_) in enumerate(((-.03, ze + .006, .004), (.006, ze + .012, .012), (.012, ze + .05, .012), (.006, ze + .10, .012), (-.03, ze + .135, .012), (-.10, ze + .25, .008), (5.672 - xe, 2.597, .001)))])
        b.patch(lip, 'mossy', .95, mul=np.clip(.92 + .22 * wob(lip, .12, 3), .4, 1.2)[..., None] * np.array([1.0, .98, .90]))
        top = lambda x: np.where(x < 5.70, 2.405, np.interp(x, (5.70, xe - .02, xe), (2.405, ze + .13, ze + .08))); low = lambda x: zc + (ze - zc) * (x - xs) / (xe - xs) - .002; x_ = np.linspace(xs, xe, 12)
        b.patch(np.stack([np.stack([x_[::-1], 0 * x_ + 3.452, low(x_[::-1])], 1), np.stack([x_[::-1], 0 * x_ + 3.452, top(x_[::-1])], 1)]), 'mossy', .76); x_ = np.linspace(5.6, xe, 6); b.patch(np.stack([np.stack([x_, 0 * x_ + 2.618, low(x_)], 1), np.stack([x_, 0 * x_ + 2.618, top(x_) + .19 * np.clip((5.76 - x_) / .1, 0, 1)], 1)]), 'mossy', .76)
        F['p_side'] = b.face((x0, 3.40, -.1), Y, Z, .61, 3.36, 'paint', 'dfeae3', dens=34, rel=.012, g=.10, shade=streaks(.9, .2, 9, grime(.7, .32, var=.08, seed=8)))                 # the wall the stair climbs to
        with b.ctx(dens=30):
            xs_, xe_ = 3.078, 3.556; q4 = lambda *p: np.array([[p[0], p[1]], [p[2], p[3]]]); b.face((3.5, 3.402, 2.55), X, Z, .054, .71, 'paint', 'd6ddd8'); b.patch(q4((xs_, 3.392, 3.10), (xe_, 3.392, 3.262), (xs_, 3.757, 3.10), (xe_, 3.757, 3.262)), 'crackcon', '857b6c'); b.patch(q4((xs_, 3.757, 3.335), (xe_, 3.757, 3.262), (xs_, 4.002, 3.335), (xe_, 4.002, 3.262)), 'crackcon', '857b6c'); b.patch(q4((xs_, 3.757, 3.10), (xe_, 3.757, 3.2615), (xs_, 3.757, 3.335), (xe_, 3.757, 3.262)), 'crackcon', '857b6c')
            b.face((3.556, 3.403, 3.0), -X, Z, .51, .215, 'mud', 'b3aa9b'); b.face((3.05, 3.998, 3.20), X, Z, .506, .31, 'mud', 'b9b0a2')
        b.face((3.56, 3.5, .06), X, Y, 2.35, .5, 'rubble', .75, rel=.05, g=.12, dens=26); b.cbox((3.55, 3.5, -.1), (5.7, 4.0, .02))
        b.box((3.58, 2.66, z0), (3.90, 3.26, .385), 'crackcon', 'cbc4b4', r=.016, skip='zx', dens=40); b.box((3.55, 2.62, z0), (3.62, 3.35, .42), 'plaster', 'b5b1a5', r=.01, skip='zx', dens=40); b.cbox((3.55, 2.66, z0), (3.90, 3.26, .385))
        with b.ctx(grp='vl'): b.patch((lambda U, V: np.stack([3.64 + .205 * U + .008 * np.sin(9 * V), 2.76 + .40 * V + .010 * np.sin(7 * U + 2), .391 + .004 * np.sin(11 * V + 5 * U) + .003], -1))(*np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 13))), 'cloth', '232327')      # a black rag to wipe one's feet on
        mossblock(b, (5.47, 3.50, -.1), (5.83, 3.985, .47), 'b3a88f', '5a5a45', .38, 12); b.cbox((5.47, 3.50, -.1), (5.83, 3.985, .47))
        with b.ctx(grp='vl'):
            bulb(b, (4.05, 3.02, zc), r=.03, hang=0); pipe(b, [(3.565, 3.32, 2.44), (3.565, 3.32, 2.0), (3.565, 3.40, 1.98)], .012, 'plastic', 'd8d4c6')
    # store front with the big grille; sky blue above the steps, plain limewash towards the lane
    st = lambda lo, hi, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - lo) / (hi - lo), 0, 1))
    def blue(f_, z0=.9):
        def g_(U, V, P): k = (st(5.15, 4.35, P[..., 0]) * (.25 + .75 * st(z0, z0 + 1.1, P[..., 2])))[..., None]; w = (st(1.35, 1.05, P[..., 2]) * st(5.75, 5.35, P[..., 0]) * .8)[..., None] if z0 > .5 else 0; return f_(U, V, P) * (1 - k + k * np.array([.36, .70, .86])) * (1 - w * np.array([.02, .13, .32]))
        return g_
    xa, xb, g = 3.55, 5.92, (3.70, 5.07, 1.25, 2.05); top = lambda x: 2.13 + .557 * (5.78 - np.asarray(x, float)); zt = 2.12
    wall(b, 'y', 4.0, 4.12, 3.30, xb, -.1, zt, neg=side(PO, 'paint', FAC, a0=xa, n='st_front', dens=36, shade=blue(streaks(1.2, .22, 11, grime(.8, .34, var=.08, seed=4)))), pos=side(W, 'mud', STW, a1=5.77, z0=.34, n='st_y0'), holes=[hole(*g, PO, 'paint', 'cfd6d2', sides='LRTB', solid=True)])
    rag = lambda x: float(max(top(x) - zt + .018 * math.sin(x * 11) + .012 * math.sin(x * 29), .006))                # the wall ends a hand below the tiles, daylight comes in over it
    with b.ctx(room=PO, dens=30): F['st_top'] = Face(cid=gable(b, (xa, 4.0, zt), X, xb - xa, lambda s: rag(xa + s), 'paint', FAC, shade=blue(streaks(1.0, .25, 5), .2), n=25), o=np.array([xa, 4.0, zt]), u=X, v=Z, n=-Y, W=xb - xa, H=1.25, R=np.eye(3), t=np.zeros(3), gu=np.array([0, xb - xa]), gv=np.array([0, 1.25]), D=np.full((2, 2), .003), room=PO, holes=[], top=lambda u: np.interp(u, np.linspace(0, xb - xa, 40), [rag(xa + q) for q in np.linspace(0, xb - xa, 40)]))
    with b.ctx(room=W, dens=30): gable(b, (5.77, 4.12, zt), -X, 5.77 - 3.30, lambda s: rag(5.77 - s), 'mud', STW, shade=streaks(.6, .4, 23, grime(.2, .1, var=.12, seed=6)), n=27, rel=.012); x = np.linspace(3.30, xb, 28); z = np.array([zt + rag(q) for q in x]); b.patch(np.stack([np.stack([x, 0 * x + 4.0, z], 1), np.stack([x, 0 * x + 4.06, z + .012], 1), np.stack([x, 0 * x + 4.12, z], 1)]), 'mud', 'a39c8e')
    b.cbox((3.3, 4.0, 2.35), (5.9, 4.12, 3.6))
    with b.at((g[0], 4.03, g[2])), b.ctx(room=PO, grp='vl'): grille(b, g[1] - g[0], g[3] - g[2], 13, 9, .006, c='5b4238')
    # one flowered cloth sags across the window, nailed to the log at both ends: grey-brown from the porch, faded roses from inside, lit through by the day
    xt, zt_ = zip(*((3.62, 1.99), (3.66, 1.99), (3.80, 1.96), (3.92, 1.91), (4.05, 1.80), (4.20, 1.69), (4.42, 1.61), (4.70, 1.64), (4.95, 1.77), (5.08, 1.87), (5.16, 1.92), (5.24, 1.95), (5.27, 1.94))); zl = 1.14; cw = 5.26 - 3.64
    xo, zo = (3.62, 3.80, 3.92, 4.05, 4.20, 4.42, 4.55, 4.65, 4.71, 4.77, 4.83, 4.90, 5.00, 5.27), (1.99, 1.96, 1.91, 1.82, 1.73, 1.68, 1.68, 1.72, 1.79, 1.88, 1.97, 2.02, 2.05, 2.06)     # a thinner one outside it reaches the top of the window on the right
    def hangs(x, t, off, X_=None, Z_=None):
        z = zl + .02 * np.sin(x * 9) + (np.interp(x, xt if X_ is None else X_, zt_ if Z_ is None else Z_) - zl) * t; y = 4.158 + off; r1, r2 = np.hypot(x - 3.64, z - 2.0), np.hypot(x - 5.26, z - 1.87); a1, a2 = np.arctan2(2.0 - z, x - 3.64), np.arctan2(1.87 - z, 5.26 - x)
        y = y + .020 * np.sin(a1 * 19) * np.clip(r1 / .30, 0, 1) * np.exp(-r1 / .75) + .018 * np.sin(a2 * 17 + 1) * np.clip(r2 / .25, 0, 1) * np.exp(-r2 / .6) + .010 * np.sin(x * 7 + z * 5) * (1 - t) + .012 * np.exp(-((1 - t) / .06) ** 2) * np.sin(x * 23); return np.stack([x, np.maximum(y, 4.142 + off), z], -1)
    def folds(P):
        x, z = P[..., 0], P[..., 2]; r1, r2 = np.hypot(x - 3.64, z - 2.0), np.hypot(x - 5.26, z - 1.90); a1, a2 = np.arctan2(2.0 - z, x - 3.64), np.arctan2(1.90 - z, 5.26 - x)
        return ((1 + .46 * np.sin(a2 * 17 + 1.9) * np.exp(-r2 / .95) * np.clip(r2 / .2, 0, 1) + .36 * np.sin(a1 * 19 + .9) * np.exp(-r1 / .7) * np.clip(r1 / .2, 0, 1)) * (.55 + .50 * np.clip((z - 1.2) / .7, 0, 1)))[..., None]
    with b.ctx(room=PO): tiled(b, lambda U_, V_: hangs(3.64 + U_, V_ / .74, -.004, xo, zo), cw, .74, 56, 22, 'backcloth', cell=.62, shade=lambda U_, V_, P: folds(P))
    with b.ctx(room=PO): U, V = np.meshgrid(np.linspace(g[0], g[1], 29), np.linspace(g[2], g[3], 19)); n_ = U.size; m_ = U.shape[1]; i_ = (np.arange(U.shape[0] - 1)[:, None] * m_ + np.arange(m_ - 1)).ravel(); b.tri(np.stack([U, 0 * U + 4.123, V], -1).reshape(-1, 3), np.tile([0, -1., 0], (n_, 1)), np.zeros((n_, 2)), np.concatenate([np.stack([i_, i_ + 1, i_ + m_ + 1], 1), np.stack([i_, i_ + m_ + 1, i_ + m_], 1)]), 'plain', '0a0b0e', grp='dc', L=np.stack([np.full(n_, float(F['p_side' if 'p_side' in F else 'st_front'].cid)), np.full(n_, .5), np.full(n_, .5)], 1), alpha=.66 * np.clip((V - np.interp(U, xo, zo) + .015) / .035, 0, 1).ravel())
    ins = lambda P: (np.clip((P[..., 0] - g[0]) / .04, 0, 1) * np.clip((g[1] - P[..., 0]) / .04, 0, 1) * np.clip((P[..., 2] - g[2]) / .05, 0, 1))[..., None]                            # only the part before the opening glows
    with b.ctx(room=W): tiled(b, lambda U_, V_: hangs(5.26 - U_, V_ / .72, .004), cw, .72, 46, 16, 'redfloral', cell=.52, uo=.1, vo=.0, flag=2, shade=lambda U_, V_, P: (.26 + .36 * ins(P)) * (.86 + .5 * (P[..., 1:2] - 4.158) / .02 * .4))
    with b.ctx(room=W, grp='vl'): U, V = np.meshgrid(np.linspace(5.20, 4.50, 22), np.linspace(0, 1, 6)); lo = np.interp(U, xt, zt_) - .03; P_ = np.stack([U, 4.158 + .006 * np.sin(np.hypot(U - 5.2, V) * 40) * V, lo + np.maximum(np.interp(U, xo, zo) - lo, .004) * V], -1); b.patch(P_, 'cloth', 'cfc6ba', us=.8, flag=2, mul=(.10 + .90 * ins(P_)[..., 0]) * (.86 + .14 * np.sin(np.arctan2(2.05 - P_[..., 2], 5.12 - P_[..., 0]) * 21)))
    with b.ctx(room=W, grp='vl'):                                                         # paper pom-poms and a string of leaves left from some feast
        def cluster(p, r, seed): q = np.random.default_rng(seed); D = q.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); [b.ball(np.array(p) + d * r * [.8, .5, 1.0], r * q.uniform(.36, .5), 'cloth', ('2b2a24', '37352c', '23221d')[k % 3], seg=7, rows=5) for k, d in enumerate(D)]
        [cluster((x, 4.18, z), r, k) for k, (x, z, r) in enumerate(((5.05, 1.755, .040), (5.07, 1.70, .030), (4.68, 1.605, .036), (4.86, 1.585, .030), (4.47, 1.565, .026)))]
        for p in ([(4.90, 1.80), (4.83, 1.755), (4.77, 1.68), (4.70, 1.625)], [(4.68, 1.61), (4.56, 1.68), (4.43, 1.795), (4.38, 1.71), (4.33, 1.63)]): b.tube([(x, 4.178, z) for x, z in p], .0035, 'cloth', '2b2820', seg=4, cap=False)
        q = np.random.default_rng(2)
        for k in range(16): t = q.random(); x, z = 4.90 - .20 * t, 1.80 - .19 * t ** 1.2; a_ = q.uniform(-2.6, .2); L = q.uniform(.022, .040); u_ = np.array([math.cos(a_), .3 * q.normal(), math.sin(a_)]); s_ = np.array([-u_[2], .4, u_[0]]) * L * .32; c_ = np.array([x, 4.182, z]); b.patch(np.array([[c_ - s_ * .1, c_ + s_ * .1], [c_ + u_ * L * .5 - s_, c_ + u_ * L * .5 + s_], [c_ + u_ * L - s_ * .1, c_ + u_ * L + s_ * .1]]), 'cloth', '33342a', grp='ds')
        b.tube([(3.66, 4.17, 2.0), (4.4, 4.175, 1.93), (5.24, 4.17, 1.90)], .003, 'cloth', '6b665a', seg=4, cap=False)
    with b.ctx(room=PO, grp='vl'): mains(b)
    # slatted iron stair
    with b.ctx(room=PO, grp='vl'):
        A, Bn = np.array([5.46, 0, .30]), np.array([3.66, 0, 2.62]); n = 11; rc, st_, tr = 'metalpaint', '5f4236', '7b5a49'
        for y in (3.50, 3.965): b.bar(A + [0, y, 0] + (A - Bn) * [.05, 0, .05], Bn + [0, y, 0] + (Bn - A) * [.04, 0, .04], .006, .06, rc, st_, up=(1, 0, .8), r=.001)
        for i in range(n):
            q = A + (Bn - A) * (i + .75) / n; zt = q[2] + .06; w = .125
            for k in range(5): b.box((q[0] - w + .054 * k - .01, 3.49, zt - .006), (q[0] - w + .054 * k + .026, 3.975, zt), rc, tr, r=.001)
            for y in (3.49, 3.955): b.box((q[0] - w - .012, y, zt - .03), (q[0] + w + .012, y + .022, zt - .006), rc, st_, r=.001); b.box((q[0] + w - .01, y, zt - .22), (q[0] + w + .012, y + .022, zt - .02), rc, st_, r=.001)
            for x in (-w - .012, w - .01): b.box((q[0] + x, 3.49, zt - .03), (q[0] + x + .022, 3.975, zt - .006), rc, st_, r=.001)
        lo, hi = A + (Bn - A) * .28 / n, Bn + (Bn - A) * .5 / n
        b.cquad([(5.66, 3.42, .12), (5.66, 4.0, .12), (3.62, 4.0, 2.70), (3.62, 3.42, 2.70)]); b.cquad([(3.62, 3.2, 2.70), (3.62, 4.0, 2.70), (3.5, 4.0, 2.70), (3.5, 3.2, 2.70)])
    # threshold slab from the stair head to the terrace
    with b.ctx(room=RO): b.box((3.50, 3.18, 2.56), (3.98, 3.47, 2.655), 'crackcon', '867b6d', r=.02, dens=20, skip='x'); b.cbox((3.50, 3.1, 2.5), (3.98, 3.47, 2.655))


WX = lambda y: -4.6 - .0516 * (np.asarray(y, float) + .78)                                  # west edge of the terrace


def roof(b):
    """two concrete terraces, three rough steps between them"""
    slab(b, -4.6, 3.5, -.78, 3.15, 3.24, 3.44, 'concrete', '80735c', RO, under=None, edges='yX', dens=17, name='roofA'); slab(b, -4.80, -.2, 3.15, 9.0, 3.24, 3.44, 'concrete', '7f725d', RO, edges='XY', dens=17, name='roofB')
    with b.ctx(room=RO, dens=20): b.box((-.2, 3.13, 3.195), (3.5, 3.404, 3.436), 'mossy', .95, r=.022, skip='y')                       # its back edge on the bedroom wall, under the eaves of the hall roof
    wx = WX; ys = lines(-.78, 9.0, .33, [3.15])                                         # the west edge runs 3 degrees out of square
    with b.ctx(room=RO, dens=17):
        for a, e, xe in ((-.78, 3.15, -4.6), (3.15, 9.0, -4.80)): q = ys[(ys >= a - 1e-6) & (ys <= e + 1e-6)]; b.patch(np.stack([np.stack([wx(q), q, 0 * q + 3.44], 1), np.stack([0 * q + xe, q, 0 * q + 3.44], 1)], 1), 'concrete', '82786b')
        q = ys[::-1]; b.patch(np.stack([np.stack([wx(q), q, 0 * q + z] , 1) for z in (3.24, 3.34, 3.44)]), 'mossy', .95); q = lines(0, 3.9, .3)[::-1]
        b.patch(np.stack([np.stack([wx(q), q, 0 * q + 3.24], 1), np.stack([0 * q - 3.9, q, 0 * q + 3.24], 1)], 1), 'plaster', '7d766f')
        with b.at((-4.6, -.78, 0), a=2.955): b.box((.004, .014, 3.40), (.15, 9.776, 3.55), 'mossy', .95, r=.03, skip='z', dens=20)
        for y in np.arange(-.78, 8.9, 1.22): b.cbox((wx(y + 1.22) - .01, y, 3.2), (wx(y) + .15, y + 1.22, 3.555))
        b.cbox((-5.08, 5.0, 3.24), (-4.7, 9.0, 3.44)); b.cbox((-4.84, 1.5, 3.24), (-4.5, 5.0, 3.44))
    with b.ctx(room=FR, dens=24):
        F['eave'] = b.face((-4.6, 0, 3.24), X, -Y, 8.1, .78, 'plaster', '6d6663', rel=.008, shade=grime(.01, 0, var=.22, seed=8))
    with b.ctx(room=RO, dens=20):
        # parapets
        for a, e, sk in (((-4.586, -.766, 3.40), (3.486, -.635, 3.565), 'z'), ((-4.966, 8.82, 3.40), (-.214, 8.986, 3.55), 'z'), ((3.40, 1.2, 3.40), (3.486, 3.15, 3.51), 'z')): b.box(a, e, 'mossy', .95, r=.025, skip=sk); b.cbox(a, (e[0], e[1], e[2]))
        # rough steps
        for (a0, a1, z) in ((3.5, 3.80, 3.24), (3.80, 4.05, 3.05), (4.05, 4.32, 2.87)): mossblock(b, (a0 - .02, .2, 2.58), (a1, 1.17, z), 'a39884', '4b4336', z - 2.58 - .05, int(z * 100)); b.cbox((a0, .2, 2.5), (a1, 1.17, z))
        b.face((3.5, .0 - .78, 2.6), Y, Z, 4.185, .64, 'oldbrick', .8, rel=.02, g=.18, shade=grime(.3, .3, var=.12)); b.face((3.5, -.78, 2.30), Y, Z, .78, .30, 'oldbrick', .75, rel=.01, g=.18, shade=grime(.3, .3, var=.12)); b.cbox((3.3, -.78, 2.5), (3.5, 3.2, 3.44))
        # lower terrace over garage and porch
    slab(b, 3.5, 5.68, -.02, 3.45, 2.40, 2.60, 'crackcon', '857a68', RO, edges='yYX', dens=20, name='roofC')
    with b.ctx(room=RO, dens=24): b.face((5.56, 2.64, 2.4005), X, -Y, .12, 2.66, 'plaster', '8c857b'); b.face((3.55, 3.4485, 2.396), X, Z, 1.47, .032, 'plaster', 'b9b3a6')
    with b.ctx(room=FR, dens=30):
        # canopy over the gate: a thin slab sloping down to the front, its broken edge a hand's breadth thick
        cw, cd, t_ = 2.18, .70, .13; zb = lambda x: 2.035 - .035 * (x - 3.5); g_ = lines(3.5, 5.68, .22); e_ = lambda s, k: wob(np.stack([s, 0 * s, 0 * s], 1), .20, k); q = np.linspace(0, 1, 5)
        top = np.stack([np.stack([g_, -cd + cd * v + 0 * g_, zb(g_) + t_ + .30 * v + .006 * e_(g_, 5 + v)], 1) for v in q]); un = np.stack([np.stack([g_, -cd * v + 0 * g_, zb(g_) + .27 * (1 - v)], 1) for v in q])
        F['canopy'] = Face(cid=b.patch(un, 'plaster', '7d776d', mul=np.array([.62, .74, .86, .96, 1.0])[:, None, None] * np.ones((5, len(g_), 3))))
        with b.ctx(room=RO): b.patch(top, 'crackcon', '8d806f', mul=np.clip(1 + .16 * wob(top, .5, 6) - .10 * q[:, None], .6, 1.3)[..., None] * np.array([1.0, .98, .94]))
        v = np.linspace(0, 1, 5); fa = np.stack([np.stack([g_, -cd - .010 * np.sin(np.pi * k) - .008 * e_(g_, 11 + k * 3), zb(g_) + t_ * k + .010 * e_(g_, 3) * (k == 0) + .006 * e_(g_, 5) * (k == 1)], 1) for k in v]); b.patch(fa, 'plaster', 'b9b6aa', mul=np.clip(np.array([.50, .92, 1.0, .95, .66])[:, None] + .22 * wob(fa, .30, 3) + .16 * wob(fa * [1, 1, .3], .09, 5), .24, 1.1)[..., None] * np.array([1, .97, .92]), dens=34)
        for x, fl in ((5.68, False), (3.5, True)): b.patch(np.array([[(x, -cd, zb(x)), (x, 0, zb(x) + .27)], [(x, -cd, zb(x) + t_), (x, 0, zb(x) + t_ + .30)]]), 'plaster', '97917f', flip=fl)
        with b.ctx(room=RO): b.box((5.555, -.055, 2.25), (5.677, .10, 2.405), 'plaster', '97917f', r=.004)                                         # filling between its raised back edge and the terrace slab, where the wall behind has ended
        b.cbox((3.5, -cd, 2.03), (5.68, 0, 2.5))
    with b.ctx(room=RO, dens=24):
        for a, e in (((4.0, 3.2, 2.56), (5.45, 3.436, 2.90)), ((3.514, -.006, 2.56), (5.666, .17, 2.70)), ((5.54, .17, 2.56), (5.666, 1.4, 2.65))): b.box(a, e, 'crackcon', '8a8274', r=.03, skip='z'); b.cbox(a, e)
    # dish aerial
    with b.at((4.92, .62, 2.6), a=-90), b.ctx(room=RO, grp='vl'):
        fr = 'metalpaint', '8f959a'; b.rod((0, .10, 0), (0, .02, .44), .019, *fr); b.rod((-.16, .20, .01), (0, .04, .30), .010, *fr); b.rod((.16, .20, .01), (0, .04, .30), .010, *fr); b.box((-.10, .06, 0), (.10, .14, .012), *fr, r=.002)
        th = np.linspace(0, 2 * np.pi, 29); r = np.linspace(.001, .335, 7)
        with b.at((0, -.02, .47), R=rx(math.radians(52))):
            P = np.stack([r[:, None] * np.cos(th), r[:, None] * np.sin(th) * 1.06, np.broadcast_to((r[:, None] ** 2) * .50, (7, 29))], -1); b.patch(P, 'plastic', 'e2e3df', wrapu=True, rough=.9, flip=True); b.patch(P - [0, 0, .006], 'metalpaint', 'a4a7a6', wrapu=True); b.tube([(.336 * math.cos(q), .356 * math.sin(q), .054) for q in th], .005, 'plastic', 'c9cac6', seg=5, cap=False, closed=False)
            b.box((-.07, -.07, -.05), (.07, .07, -.006), *fr, r=.004); b.rod((0, -.33, .03), (0, -.10, .40), .009, *fr); b.rod((0, -.12, .36), (0, -.02, .42), .028, 'plastic', 'd8d6cd', seg=10); b.ball((0, -.01, .425), .032, 'plastic', 'e4e2da', seg=10, rows=6); b.patch(np.array([[(-.23, -.20, .052), (-.17, -.23, .052)], [(-.20, -.14, .038), (-.14, -.17, .038)]]), 'plastic', 'a8402c')
        for k in range(6): b.tube([(.02 + .10 * math.sin(q) * (1 + .10 * k), .06 - .012 * k, .20 + .15 * math.cos(q) * (1 + .06 * k)) for q in np.linspace(0, 6.3, 18)], .004, 'plastic', '1f1e1c', seg=5, cap=False)
        b.tube([(.05, .06, .06), (.12, .20, .01), (.35, .32, .008), (.6, .30, .008), (.9, .5, .01)], .004, 'plastic', '1f1e1c', seg=5)

def build(b):
    facade(b); bathblock(b); gate(b); kitchen(b); corridor(b); bedroom(b); garage(b); porch(b); roof(b)
