"""Separate gabled house on the lane: three plain rooms, plus the lane side of its wall.
Heights in here are measured from the same zero as before the survey of the lane; LIFT (common.py) raises the whole building to
where the lane frames put it: door foot .81, eave 2.8, ridge 3.55."""
from back import *
from props import wad

A, BB, C_ = 'annexA', 'annexB', 'annexC'
SL = .203
RZ = lambda y: 3.07 - SL * np.abs(np.asarray(y, float) - 9.82)               # underside of the roof
RG = lambda y: 3.30 - .235 * np.abs(np.asarray(y, float) - 9.90)             # top of the gable wall towards the yard, which stands up above the sheets


def under(P, N):
    """walls are built too high and cut off here, where they meet the sheets"""
    P = P.copy(); P[:, 2] = np.minimum(P[:, 2], LIFT + RZ(P[:, 1]) + .012); return P, N


def swin(b, w, h, rin, rout, t=.04, c='b0b5b4', glow='dce5e9', net='c6d1d8', panes=None, bars=True, dark=None):
    """aluminium slider, outside at -y. panes = (from, to, track); what they leave uncovered is open. The iron grille outside shows through the frosted glass as a faint net"""
    m = w / 2; panes = panes or ((t, m + .02, 0), (m - .02, w - t, 1))
    with b.ctx(room=rin, grp='vl'):
        frame(b, w, h, t=t, d=.07, mat='plastic', c=c, sill=True)
        for x0, x1, i in panes:
            y = .015 + .022 * i; [b.box(p, q, 'plastic', c, r=.002) for p, q in (((x0, y, t), (x0 + .034, y + .018, h - t)), ((x1 - .034, y, t), (x1, y + .018, h - t)), ((x0, y, t), (x1, y + .018, t + .034)), ((x0, y, h - t - .034), (x1, y + .018, h - t)))]
            quad(b, x0 + .03, x1 - .03, t + .03, h - t - .03, y + .010, mat='plastic', c=glow, flip=True, flag=2, rough=.6)
            if dark and not i: a_ = np.linspace(0, np.pi, 11); blob(b, [(x0 + .034 + dark[0] * (.5 - .5 * math.cos(q)), y + .0118, t + .034 + dark[1] * math.sin(q) ** .6 * (.8 + .2 * math.sin(q * 5))) for q in a_], (0, -1, 0), 'plastic', '2c353b', flag=2)
            if bars: [quad(b, x - .005, x + .005, t + .03, h - t - .03, y + .0112, mat='plastic', c=net, flip=True, flag=2, rough=.6) for x in np.linspace(0, w, 9)[1:-1] if x0 + .04 < x < x1 - .04]; [quad(b, x0 + .03, x1 - .03, z - .005, z + .005, y + .0112, mat='plastic', c=net, flip=True, flag=2, rough=.6) for z in np.linspace(0, h, 11)[1:-1]]
    with b.ctx(room=rout, grp='vl'):
        for x0, x1, i in panes: quad(b, x0, x1, t, h - t, .012 + .022 * i, mat='plastic', c='59645f', rough=.25, flag=5)
        if bars:
            with b.at((0, -.05, 0)): grille(b, w, h, 7, 9, .004, c='4a3a33')


def shell(b):
    x0, x1, x2, zf = 8.85, 15.10, 11.92, .33; y0, y1, y2 = 7.03, 9.75, 12.9; g = grime(.35, .13, var=.05, seed=41); up = 3.09
    md, wl = (8.97, 9.69, zf, 2.24), (11.92, 12.87, 1.18, 2.25); od, cw, cd = (8.95, 9.72, zf, 2.33), (12.55, 13.45, 1.30, 2.20), (14.05, 14.80, zf, 2.21); bw = (9.75, 10.6, 1.32, 2.18); oc = (10.0, 10.86, zf, 2.35); f_ = float
    # lane wall, whitewashed brick outside
    wall(b, 'y', 6.88, y0, 8.30, x1 + .15, -.1, f_(RZ(y0)) + .012, neg=[side(LA, 'brickw', 'dbd7ce', a0=md[1], n='aA_out', dens=38, shade=grime(.6, .30, var=.10, seed=6), rel=.012), side(LA, 'paint', 'd6e6e2', a0=8.645, a1=md[1], dens=38, shade=grime(.6, .30, var=.08, seed=7)), side(LA, 'paint', 'd6e6e2', a1=8.645, z1=1.93, dens=38, shade=grime(.6, .30, var=.08, seed=7))], pos=side(A, 'paint', AOR, a0=x0, a1=x1, z0=zf, n='aA_front', shade=g), holes=[hole(*md, A, 'paint', 'd6d2c6'), hole(*wl, A, 'paint', AOR, sides='LRTB', solid=True)])
    wall(b, 'y', y1, 9.9, x0, x1, .1, f_(RZ(y1)) + .010, neg=side(A, 'paint', AWH, z0=zf, n='aA_back', shade=g), pos=[side(BB, 'paint', AWH, a1=x2 - .07, z0=zf, n='aB_front', shade=g), side(C_, 'paint', AWH, a0=x2 + .08, z0=zf, n='aC_front', shade=g)], holes=[hole(*od, BB, 'paint', AWH)])
    with b.ctx(warpf=under):
        wall(b, 'x', x1, x1 + .15, 6.88, y2 + .15, .0, up, neg=[side(A, 'paint', ARED, a0=y0, a1=y1, z0=zf, n='aA_red', shade=g), side(C_, 'paint', AWH, a0=9.9, a1=y2, z0=zf, n='aC_xp', shade=g)])
        wall(b, 'x', x2 - .07, x2 + .08, 9.9, y2, .1, up, neg=side(BB, 'paint', AWH, z0=zf, n='aB_xp', shade=g), pos=side(C_, 'paint', AWH, z0=zf, n='aC_xm', shade=g), holes=[hole(*oc, BB, 'paint', AWH)])
        wall(b, 'x', 8.65, x0, 6.88, y2, -.1, up, pos=[side(A, 'paint', AOR, a0=y0, a1=y1, z0=zf, n='aA_xm', shade=g), side(BB, 'paint', AWH, a0=9.9, z0=zf, n='aB_xm', shade=g)])
    wall(b, 'y', y2, y2 + .15, x0 - .2, x1 + .15, .0, f_(RZ(y2)) + .012, neg=[side(BB, 'paint', AWH, a0=x0, a1=x2 - .07, z0=zf, n='aB_back', shade=g), side(C_, 'paint', AWH, a0=x2 + .08, a1=x1, z0=zf, n='aC_back', shade=g)], holes=[hole(*bw, BB, 'paint', AWH, sides='LRTB', solid=True), hole(*cw, C_, 'paint', AWH, sides='LRTB', solid=True)])
    for r, xa, xb, c in ((A, x0, x1, '6c625a'), (BB, x0, x2 - .07, '6e6b6a'), (C_, x2 + .08, x1, '6e6b6a')):
        q = (y0, y1) if r == A else (9.9, y2)
        with b.ctx(room=r): F['fl_' + r] = floor(b, xa, xb, *q, zf, 'cement', c, name='fl_' + r, rel=.003, rough=.75, thick=.5, col=False)
    b.cbox((8.7, 6.9, -.7), (x1 + .2, y2 + .2, zf)); b.cbox((8.7, 6.9, 2.6), (x1 + .2, y2, 3.5))
    with b.ctx(room=LA, dens=30): b.box((8.30, 6.872, 1.915), (8.655, 7.06, 1.955), 'crackcon', 'b9b2a4', r=.010, dens=30); b.box((md[0], 6.87, zf - .16), (md[1], y0 + .02, zf + .003), 'cement', '8b867b', r=.004, skip='z')
    # mortar smeared along the top of the partition walls, where they meet the sheets
    r_ = np.random.default_rng(12)
    with b.ctx(grp='vl'):
        for r, xa, xb, y, s in ((A, x0, x1, y1 - .004, 1), (BB, x0, x2, 9.904, -1), (C_, x2 + .08, x1, 9.904, -1)):
            n = int((xb - xa) / .055); x = np.linspace(xa, xb, n); k = np.clip(.4 + .9 * wob(np.stack([x, 0 * x, 0 * x], 1), .14, 3), 0, 1)
            with b.ctx(room=r): b.tube(np.stack([x, y + 0 * x, RZ(y) - .006 - .014 * k], 1), .004 + .014 * k, 'plaster', 'd2cdc3', seg=5, cap=False)
    # west gable towards the yard: brick, a coping of concrete, plaster at the corner of the lane
    ys, yb = 13.05, 6.90
    with b.ctx(room='roof', dens=30):
        F['aA_gab'] = b.face((8.645, ys, 1.32), -Y, Z, ys - yb, 1.10, 'brickr', (1.72, 1.58, 1.52), rel=.010); gable(b, (8.645, ys, 2.42), -Y, ys - yb, lambda s: max(f_(RG(ys - s)) - 2.42, .01), 'brickr', (1.72, 1.58, 1.52), rel=.008, n=43); b.face((8.640, 7.13, 1.32), -Y, Z, .24, f_(RG(7.0)) - 1.34, 'crackcon', 'd3cec2', rel=.006)
        b.face((8.645, ys, -.60), -Y, Z, ys - 9.05, 1.94, 'brickr', (1.25, 1.12, 1.06), rel=.008, dens=14); b.box((x0 - .1, 9.76, f_(RZ(9.82)) - .05), (x1 + .2, 9.88, f_(RZ(9.82)) + .004), 'zinc', '6f6b64', r=.002, grp='vl'); y = lines(yb, ys, .4, [9.90]); b.patch(np.stack([np.stack([0 * y + x0, y, RZ(y) + .01], 1), np.stack([0 * y + x0, y, RG(y)], 1)]), 'crackcon', '9a9284')
        for a, e in ((ys + .06, 9.90), (yb - .04, 9.90)): b.bar((8.725, a, f_(RG(a)) + .03), (8.725, e, f_(RG(e)) + .03), .33, .085, 'crackcon', 'a8a294'); b.bar((8.60, a, f_(RG(a)) - .035), (8.60, e, f_(RG(e)) - .035), .07, .045, 'crackcon', '8f887b')
    # sheet roof, two slopes, running on over the lane; steel under it
    n = 1 / math.hypot(1, SL)
    for r, xa, xb, ys_, s in ((A, x0 - .15, x1 + .3, (6.98, 9.82), 1), (BB, x0 - .15, x2, (13.35, 9.82), -1), (C_, x2, x1 + .3, (13.35, 9.82), -1)):
        L = abs(ys_[1] - ys_[0]) / n; o = (xb if s > 0 else xa, ys_[0], f_(RZ(ys_[0])) + .02); u = (0, s * n, SL * n); v = (-1, 0, 0) if s > 0 else (1, 0, 0); ribs(b, o, u, v, L, xb - xa, 'zinc', '646a69', 'zinc', '9a958c', r, rows=9, pitch=.078, amp=.0165, seg=6, tseg=4)
        with b.ctx(room=r, grp='vl'):
            for y in ((7.32, 9.50) if s > 0 else (10.15, 12.48)): b.box((xa + .16, y - .022, f_(RZ(y)) - .085), (xb - .30, y + .022, f_(RZ(y)) - .016), 'metalpaint', '4a3b35', r=.003)
    ribs(b, (x1 + .3, 6.12, f_(RZ(6.12)) + .02), (0, n, SL * n), (-1, 0, 0), .90 / n, x1 + .3 - (x0 - .28), 'zinc', '4f534f', 'zinc', '9a958c', LA, rows=4, pitch=.078, amp=.0165)
    with b.ctx(room=LA, grp='vl'): b.rod((8.58, 6.22, f_(RZ(6.22)) - .034), (x1 + .32, 6.22, f_(RZ(6.22)) - .034), .034, 'metalpaint', 'a79f8e', seg=9); [b.bar((x, 6.20, f_(RZ(6.20)) - .03), (x, 6.95, f_(RZ(6.95)) - .03), .045, .04, 'oldwood', '3f3128') for x in np.arange(8.75, 15.4, 1.55)]
    with b.ctx(grp='vl'):
        with b.ctx(room=A):
            b.box((11.72, y0, zf), (11.92, y0 + .10, 2.50), 'paint', AOR, r=.01, skip='zy', grp='lm', dens=44); b.bar((11.82, y0, f_(RZ(y0)) - .118), (11.82, 9.75, f_(RZ(9.75)) - .118), .045, .06, 'metalpaint', '4f332b')
            pipe(b, [(11.862, 9.73, f_(RZ(9.73)) - .118), (11.862, 7.15, f_(RZ(7.15)) - .118), (11.56, 7.06, 2.42), (11.56, 7.045, 2.36)], .012, 'plastic', 'd9d6c8'); pipe(b, [(11.56, y0 + .012, 2.30), (11.56, y0 + .012, 1.90)], .009, 'plastic', 'd9d6c8')
            with b.at((11.56, y0, 2.33), a=180): b.box((-.028, -.012, -.035), (.028, 0, .035), 'plastic', '26221f', r=.006); bulb(b, (0, -.01, 0), r=.026, wall=0, holder='2a2623')
            with b.at((11.545, y0, 1.86), a=180): board(b, .16, .085, 2)
            with b.at((9.875, y0, 1.82), a=180): board(b, .21, .19, 4, plate='c9cdd3', c='e9edf0')
            pipe(b, [(9.94, y0 + .012, 1.92), (9.94, y0 + .012, 2.46)], .009, 'plastic', 'c9bfa8'); wire(b, (9.94, y0 + .012, 2.32), (9.78, y0 + .012, 2.29), .02, .003, '4a4038', n=7)
            # back wall: tube light on its batten, the cable run above it
            with b.at((11.77, y1, 2.535)): tubelight(b, (0, 0, 0), 0, L=1.06); b.bar((-.95, -.007, .14), (1.50, -.007, .155), .016, .012, 'plastic', 'c9c4ba'); wire(b, (.11, -.012, .15), (.11, -.012, f_(RZ(y1)) - 2.56), 0, .005, 'c9c4ba', n=4); wire(b, (.13, -.014, .15), (.10, -.03, -.0), .03, .004, '8b857a', n=7, wig=.02); b.ball((.12, -.02, .13), .022, 'cloth', 'a49a8c', seg=8, rows=5, rel=.3)
            wire(b, (9.75, y1 - .012, 2.98), (9.68, y1 - .010, 2.36), .0, .005, '34322e', n=11, wig=.03); wire(b, (9.75, y1 - .10, 2.98), (11.8, 8.2, 2.72), .10, .005, '34322e', n=12)
            # red wall: oval clock, two sheets of paper, an iron bracket, the cable painted over with the wall
            t = np.linspace(0, 2 * np.pi, 33); W_ = x1 - .009
            with b.at((x1, 8.21, 2.19), a=-90):
                b.tube(np.stack([.119 * np.cos(t), 0 * t - .018, .159 * np.sin(t)], 1), .013, 'plastic', '8c3a26', seg=8, cap=False, closed=True); blob(b, np.stack([.112 * np.cos(t), 0 * t - .014, .152 * np.sin(t)], 1)[:-1], (0, -1, 0), 'plain', 'f0ede4')
                for k in range(12): q = k * math.pi / 6; b.bar((.086 * math.sin(q), -.0155, .118 * math.cos(q)), (.098 * math.sin(q), -.0155, .134 * math.cos(q)), .005 if k % 3 == 0 else .003, .002, 'plain', '1d1a18', up=(0, 1, 0))
                b.bar((.012, -.0175, .001), (-.052, -.0175, -.006), .007, .002, 'plain', '15120f', up=(0, 1, 0)); b.bar((-.012, -.0195, -.002), (.078, -.0195, .012), .005, .002, 'plain', '15120f', up=(0, 1, 0))
            with b.at((x1 - .004, 8.25, 1.80), a=-90): quad(b, -.085, .085, -.10, .06, -.002, mat='plain', c='e4dfd3')
            with b.at((x1 - .004, 8.23, 1.725), a=-90, R=ry(math.radians(27))): quad(b, -.082, .082, -.105, .105, -.006, mat='plain', c='ece7da'); quad(b, -.05, .05, -.03, .055, -.0075, mat='plain', c='c9c2b4')
            pipe(b, [(W_, 8.21, 2.35), (W_, 8.21, 2.66), (W_, 7.24, 2.475), (W_, 7.20, 2.10), (W_, 7.20, 1.30)], .007, 'paint', '9f1a34')
            for y in (8.695, 8.935): b.box((x1 - .022, y - .015, 1.705), (x1, y + .015, 1.875), 'plain', '1c1a1a', r=.003)
            for z in (1.760, 1.820): b.box((x1 - .020, 8.70, z - .010), (x1 - .004, 8.93, z + .010), 'plain', '1c1a1a', r=.003)
            b.box((x1 - .018, 8.79, 1.745), (x1 - .002, 8.84, 1.835), 'plain', '1c1a1a', r=.003)
            # plain door in the red wall with a printed calendar
            with b.at((x1 - .005, 7.98, zf), a=-90):
                frame(b, .77, 1.76, t=.03, d=.04, mat='paint', c='a99f92', y0=-.02); b.box((.03, -.012, 0), (.74, .02, 1.73), 'paint', 'b6ab9d', r=.003); q = np.linspace(0, 1, 9); s_, t_ = np.meshgrid(q, np.linspace(0, 1, 7)); b.patch(np.stack([.03 + .71 * s_, 0 * s_ - .0126, .002 + .5 * t_], -1), 'dirtycon', 'a08f7c', grp='dc', alpha=.55 * np.clip(1 - t_ * 1.2 + .3 * wob(np.stack([s_, t_, 0 * s_], -1), .2, 4), 0, 1), us=1.4)
                with b.at((.34, -.013, 1.20)): quad(b, -.135, .135, -.20, .20, -.001, mat='plain', c='e7e3dc'); quad(b, -.135, .135, .13, .20, -.0022, mat='plain', c='b9cbd6'); quad(b, -.135, .135, .115, .13, -.0022, mat='plain', c='c8785c'); quad(b, -.11, .11, .075, .10, -.0022, mat='plain', c='5a4a40'); quad(b, -.012, .012, -.10, .08, -.0022, mat='plain', c='6a5648'); [quad(b, -.115, .115, z, z + .004, -.0022, mat='plain', c='b8b0a6') for z in np.arange(-.17, .06, .032)]; b.rod((0, 0, .235), (0, -.012, .235), .009, 'steel', '4a4038', seg=8); b.tube([(-.05, -.001, .20), (0, -.004, .235), (.05, -.001, .20)], .002, 'plastic', '3a322c', seg=4)
                latch(b, .13, .80, y=-.012, L=.12); b.box((.06, -.024, .98), (.085, -.012, 1.12), 'steel', 'a9a196', r=.004)
            b.nodes['x_annexred'] = dict(kind='door', p=[x1, 7.98, zf + LIFT], ac=-90, now=0, opn=0, w=.77, h=1.76, t=.03, room=A, snd='wood', lock='Kept locked', label='Side door', side=1)
        with b.at((wl[0], 6.93, wl[2])): swin(b, wl[1] - wl[0], wl[3] - wl[2], A, LA, panes=((.19, .59, 0), (.55, .91, 1)), dark=(.20, .08)); wad(b, (.10, -.02, .045), .20, .09, .12, '141518', k=2, a=10)
        with b.at((bw[1], y2 + .13, bw[2]), a=180): swin(b, bw[1] - bw[0], bw[3] - bw[2], BB, 'yard', bars=False)
        with b.at((cw[1], y2 + .13, cw[2]), a=180): swin(b, cw[1] - cw[0], cw[3] - cw[2], C_, 'yard', bars=False)
        with b.ctx(room=A):                                                                       # splashes of whitewash and mortar on the sheets
            q = np.random.default_rng(77)
            for i in range(46): x, y = q.uniform(9.0, 15.0), q.uniform(7.2, 9.7); s = q.uniform(.008, .026) * (1.6 if i % 9 == 0 else 1); a_ = np.linspace(0, 2 * np.pi, 8)[:-1]; r_ = s * q.uniform(.6, 1.25, 7); blob(b, np.stack([x + r_ * np.cos(a_), y + .6 * r_ * np.sin(a_), RZ(y + .6 * r_ * np.sin(a_)) - .0035], 1), (0, 0, -1), 'plaster', 'd9d8d0')
        with b.ctx(room=BB):
            with b.at((10.05, 9.9, 1.72), a=180): board(b, .24, .20, 4, plate='c9cdd3', c='e9edf0')
            pipe(b, [(10.05, 9.915, 1.83), (10.05, 9.915, 2.45), (10.9, 9.915, 2.47)], .010, 'plastic', 'd9d6c8')
            with b.at((11.0, 9.9, 2.62), a=180): tubelight(b, (0, 0, 0), 0)
            with b.at((9.4, 9.9, 2.72), a=180): bulb(b, (0, 0, 0), r=.026, wall=0)
            wire(b, (9.70, 9.905, 2.95), (9.66, 9.905, 2.34), .0, .004, '3a3a37', n=9, wig=.02)
            with b.at((x2 - .07, 11.35, 2.45), a=-90): bulb(b, (0, 0, 0), r=.026, wall=0); pipe(b, [(0, -.01, .05), (0, -.01, .14), (1.2, -.01, -.06)], .009, 'plastic', 'd9d6c8')
        with b.ctx(room=C_):
            with b.at((x2 + .08, 11.25, 1.72), a=90): board(b, .24, .20, 4, plate='c9cdd3', c='e9edf0'); pipe(b, [(0, -.012, .11), (0, -.012, .92)], .010, 'plastic', 'd9d6c8')
            b.rod((x2 + .16, y2 - .07, zf), (x2 + .16, y2 - .07, 2.42), .035, 'plastic', 'cfcdc4', seg=12); b.rod((x2 + .25, y2 - .05, zf), (x2 + .25, y2 - .05, 2.42), .022, 'plastic', 'cfcdc4', seg=10); pipe(b, [(12.28, y2 - .02, 2.36), (12.42, y2 - .02, 2.36), (12.42, y2 - .02, 1.60)], .011, 'plastic', '8f9490'); b.box((12.39, y2 - .05, 1.42), (12.45, y2, 1.60), 'plastic', 'd9d6c8', r=.01)
            with b.at((cd[0], y2 - .005, zf)):
                b.box((.012, -.026, .0), (.738, .01, 1.868), 'metalpaint', '7a6b68', r=.004, rot=1); quad(b, .0, .75, 1.869, 1.88, -.004, mat='plain', c='ffe9d2', flag=2); quad(b, .738, .75, .2, 1.6, -.004, mat='plain', c='4a4038'); [b.box((.70, -.034, z), (.745, -.026, z + .10), 'steel', '5f5a52', r=.001) for z in (.35, .95, 1.55)]; latch(b, .12, .80, y=-.026, L=.16); b.box((.10, -.040, .98), (.125, -.026, 1.12), 'steel', 'c9c4ba', r=.004)
            b.nodes['x_annexback'] = dict(kind='door', p=[cd[0], y2, zf + LIFT], ac=0, now=0, opn=0, w=.75, h=1.88, t=.03, room=C_, snd='wood', lock='Kept locked', label='Back door', side=1)
    # doors
    with b.ctx(grp='vl'):
        with b.ctx(room=LA):
            with b.at((md[0], 6.90, zf)): frame(b, md[1] - md[0], md[3] - zf, t=.045, d=.10, c='d9d5c8')
            b.box((md[1] - .004, 6.862, zf - .1), (md[1] + .10, 6.884, md[3] + .10), 'plaster', 'd9d5cb', r=.006); b.box((md[0] - .02, 6.862, md[3] - .004), (md[1] + .02, 6.884, md[3] + .10), 'plaster', 'd9d5cb', r=.006)
        with b.ctx(room=A):
            with b.at((od[0], 9.77, zf)): frame(b, od[1] - od[0], 2.0, t=.045, d=.12, mat='paint', c='cfc8bd')
    def emb(b):                                                                       # brown moulded door
        w, h, k = md[1] - md[0] - .096, md[3] - zf - .06, (md[1] - md[0] - .096) / .605; b.box((0, 0, 0), (w, .034, h), 'tabwood', '6f4a24', r=.003, rot=1)
        for y in (-.001, .035):
            for z0, z1 in ((.10, .32), (.38, .60), (.66, .88), (.94, 1.16), (1.22, 1.42)):
                for x0_, x1_ in ((.07 * k, .28 * k), (.325 * k, .535 * k)): b.tube([(x, y, z) for x, z in ((x0_, z0), (x1_, z0), (x1_, z1), (x0_, z1), (x0_, z0))], .006, 'tabwood', '6e4d24', seg=5, cap=False)
            for q_ in (.232, .11): b.tube([(.3025 * k + q_ * k * math.cos(t), y, 1.49 + 1.25 * q_ * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .006, 'tabwood', '6e4d24', seg=5)
            b.tube([(.07 * k, y, 1.49), (.535 * k, y, 1.49)], .006, 'tabwood', '6e4d24', seg=5)
        latch(b, w - .10, 1.06, y=0, L=.18, c='c9c4b6'); latch(b, w - .10, 1.06, y=.046, L=.2, c='c9c4b6'); b.box((w - .12, .034, .80), (w - .07, .055, .87), 'steel', 'b9b4a6', r=.005); b.box((w - .125, .034, 1.18), (w - .10, .050, 1.31), 'steel', 'cfcac0', r=.004)
    door(b, 'd_annex', (md[0] + .048, 6.915, zf + .012), 0, 0, 95, A, md[1] - md[0] - .096, md[3] - zf - .06, emb, t=.034, label='Annex door', bake=95)
    def flush(b): b.box((0, 0, 0), (.675, .034, 1.93), 'paint', 'b9aca4', r=.003); latch(b, .57, .96, y=0, L=.16); latch(b, .57, .96, y=.046, L=.16); b.box((.55, -.02, .84), (.60, 0, .91), 'steel', 'a9a496', r=.004); b.box((.585, .034, 1.06), (.612, .048, 1.20), 'steel', '6b635a', r=.004)
    door(b, 'd_annexin', (od[0] + .048, 9.89, zf + .012), 0, 84, 92, BB, .675, 1.93, flush, t=.034, label='Inner door')


def build(b):
    with b.at((0, 0, LIFT)): shell(b)
    for k in ('aA_red', 'aA_xm', 'aB_xm', 'aB_xp', 'aC_xm', 'aC_xp'): F[k].warpf = under             # wear on these walls ends at the sheets as well
    with b.ctx(room=LA, grp='vl'): pipe(b, [(8.70, 6.855, 2.72), (8.70, 6.855, 1.98), (8.62, 6.80, 1.93), (8.31, 6.24, 1.90)], .017, 'plastic', 'd8d3c6')
    # two rough steps up from the lane
    with b.ctx(room=LA, dens=34): mossblock(b, (8.44, 6.44, .15), (9.86, 6.90, .675), 'a69b8b', '6f6858', .12, 5); mossblock(b, (8.86, 6.70, .5), (9.78, 6.90, .755), 'ada293', '7f7767', .0, 6)
    b.cbox((8.44, 6.44, -.1), (9.86, 6.90, .675)); b.cbox((8.86, 6.70, .1), (9.78, 6.90, .755))
