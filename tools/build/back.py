"""Rooms behind the front row: open shed, mud-walled hall with its loft, cream, turquoise and purple rooms, tiled store."""
from front import *
from props import soft

HA, CR, T, PU, ST, LA = 'hall', 'cream', 'tq', 'purple', 'store', 'lane'


def ribs(b, o, u, v, L, W, under, uc, top, tc, room, **k):
    """sheet roof: the visible underside belongs to the room, the weathered top to the roof"""
    n = np.cross(unit(u), unit(v))
    with b.ctx(room='roof'): sheet(b, o, u, v, L, W, top, tc, two=False, rows=k.get('rows', 6), pitch=k.get('pitch', .076), amp=k.get('amp', .009), prof=k.get('prof', 'sin'), seg=k.get('seg', 4), sag=k.get('sag', 0))
    with b.ctx(room=room): under_sheet(b, np.array(o, float) - n * .003, u, v, L, W, under, uc, **k)


def under_sheet(b, o, u, v, L, W, mat, c, pitch=.076, amp=.009, prof='sin', seg=4, rows=6, sag=0, mul=None, **_):
    u = unit(u); v = unit(v); n = np.cross(u, v)
    if prof == 'sin': N = max(1, int(round(W / pitch))); s = np.linspace(0, W, N * seg + 1); h = amp * np.sin(s / pitch * 2 * np.pi)
    else: N = max(1, int(round(W / pitch))); k = np.array([0, .30, .38, .62, .70]); q = np.array([0, 0, 1, 1, 0.]) * amp * 2; s = np.concatenate([(i + k) * W / N for i in range(N)] + [[W]]); h = np.concatenate([np.tile(q, N), [0]])
    t = np.linspace(0, L, rows); T_, S = np.meshgrid(t, s, indexing='ij'); P = o + T_[..., None] * u + S[..., None] * v + (np.broadcast_to(h, T_.shape) - sag * np.sin(T_ / L * np.pi) + .006 * wob(o + T_[..., None] * u + S[..., None] * v, 1.2))[..., None] * n
    uv = np.stack([S, -T_], -1) / M[mat]['tile']; b.patch(P, mat, c, uv=uv, grp='vl', mul=None if mul is None else mul(P))


# ---------------------------------------------------------------------------------------------------------------- shed
SR = lambda x: 2.57 + .2 * (x + 6.15)                    # tin roof height


def shed(b):
    sh = grime(.6, .30, var=.09, seed=21)
    wall(b, 'x', -3.9, -3.75, 0, 3.2, -.1, ZT, neg=[side(SH, 'brickw', SHW, n='s_wall', z0=.42, z1=2.63, dens=42, shade=streaks(.8, .16, 21, sh), rel=.010), side(FR, 'brickw', 'cfcfc8', z0=2.72, dens=18), side(SH, 'brickw', 'd6cfc2', z0=-.1, z1=.42, dens=34, shade=grime(.4, .45, var=.12, seed=4))], pos=side(K, 'paint', MINT, z0=2.58, z1=ZC, a0=.2, a1=3.05, dens=20),
         holes=[hole(.35, .95, .46, 2.30, SH, 'brickw', SHW, side='neg', depth=.10, sides='LRTB'), hole(1.95, 2.40, 1.95, 2.50, SH, 'brickw', 'b9b2a6', side='neg', depth=.13, sides='LRTB'), hole(1.24, 1.33, 1.17, 1.31, SH, 'brickr', .5, side='neg', depth=.12, sides='LRTB', rad=.004)])
    with b.ctx(room=SH):
        with b.ctx(grp='vl'):
            for i in range(8): b.bar((-3.86, 1.95, 1.985 + i * .068), (-3.86, 2.40, 1.985 + i * .068), .055, .006, 'oldwood', '5a4334', up=(-.75, 0, .66))          # louvre
            b.patch(np.array([[(-3.79, 2.40, 1.95), (-3.79, 1.95, 1.95)], [(-3.79, 2.40, 2.5), (-3.79, 1.95, 2.5)]]), 'plain', '14110f')
            # toilet door: three white planks on a bolt, dark gap above
            with b.at((-3.815, .95, .47), a=-90):
                b.patch(np.array([[(0, .008, 0), (.6, .008, 0)], [(0, .008, 1.83), (.6, .008, 1.83)]]), 'plain', '17130f')
                for i in range(3): b.box((.03 + i * .182, -.03, .0), (.03 + i * .182 + .175, .0, 1.62 - .015 * i), 'oldwood', ('d3cfc4', 'cbc7bb', 'd6d2c8')[i], r=.004, rot=1)
                b.box((0, -.045, 0), (.03, .01, 1.84), 'oldwood', '4b352a', r=.003); b.box((.575, -.045, 0), (.60, .01, 1.84), 'oldwood', '4b352a', r=.003); b.rod((-.08, -.05, .80), (.60, -.05, .815), .010, 'rust', .7); b.box((-.10, -.045, .775), (-.04, -.02, .83), 'steel', '7a7265', r=.003)
            with b.at((-3.9, 1.06, 1.86), a=-90): board(b, .15, .11, 1, c='d9cfae', plate='6e4a37')
            # bulb holder on the wall
            with b.at((-3.9, 2.77, 2.37), a=-90): b.tube([(0, 0, 0), (0, -.03, 0)], .036, 'oldwood', '6a5545', seg=14); b.tube([(0, -.03, 0), (0, -.13, -.03)], .020, 'plastic', '4a4037', seg=10); b.ball((0, -.17, -.045), .034, 'plastic', '9a8f7e', rough=.5)
            # pump starter box: two dials, buttons, cable loops
            with b.at((-3.9, 2.78, 2.00), a=-90):
                b.box((-.145, -.085, -.125), (.145, 0, .125), 'metalpaint', 'b89a5a', r=.006, uvf=None); quad(b, -.138, .138, -.118, .118, -.0865, 'gauge') if 'gauge' in HR else [b.tube([(x, -.085, .05), (x, -.094, .05)], .046, 'plastic', '1a1917', seg=16) for x in (-.066, .066)]
            r = np.random.default_rng(3)
            for i in range(4): wire(b, (-3.915, 3.06 + .02 * i, 2.62), (-3.915, 2.94 - .03 * i, 1.90 - .01 * i), -.10 - .05 * i, .0045, '1c1a18', n=14, wig=.03, seed=i)
            wire(b, (-3.92, 2.86, 1.88), (-3.92, 2.05, 1.25), .10, .004, '1c1a18', n=12, wig=.02, seed=7); wire(b, (-3.92, 2.05, 1.25), (-3.92, 1.95, 1.95), .02, .004, '1c1a18', n=8, wig=.02, seed=8); wire(b, (-3.92, 1.72, 1.80), (-3.92, 1.66, 1.18), .03, .004, '1c1a18', n=8, wig=.03, seed=9)
            for k in range(2): b.tube([(-3.918, 1.62 + (.10 + .008 * k) * math.cos(q), 1.18 + (.12 + .006 * k) * math.sin(q)) for q in np.linspace(.3, 6.4, 22)], .004, 'plastic', '1c1a18', seg=5, cap=False)
            b.tube([(-3.905, 1.60, 1.15), (-3.915, 1.60, 1.15)], .022, 'plastic', '8a6b4d', seg=12)
        # ledge slabs over the walls (broken edge) and the porch steps
        for (x0, x1, y0, y1) in ((-4.55, -3.9, -.35, 3.92), (-5.20, -4.62, 3.92, 6.0)):
            F[f'sof{x0}'] = b.face((x0, y1, 2.63), X, -Y, x1 - x0, y1 - y0, 'plaster', 'b9b0a4', rel=.010, shade=grime(.01, 0, var=.22, seed=6), dens=36, g=.16)
            b.box((x0, y0, 2.63), (x1, y1, 2.735), 'crackcon', '8b7c6b', r=.018, skip='zX', dens=24); s = lines(y0, y1, .1); q = np.stack([s * 0, s, s * 0], 1); r1 = wob(q, .15, 3) * .018; b.patch(np.stack([np.stack([x0 + .020 + 0 * s, y1 + y0 - s, 2.6275 + 0 * s], 1), np.stack([x0 - .012 + r1, y1 + y0 - s, 2.622 + r1 * .5], 1), np.stack([x0 - .016 - r1 * .6, y1 + y0 - s, 2.68 + 0 * s], 1), np.stack([x0 + .02 + r1, y1 + y0 - s, 2.742 + 0 * s], 1)]), 'brickr', .62, dens=20)
        for (x0, z) in ((-4.42, .33), (-4.80, .165)): b.box((x0, 3.08, -.05), (-3.9 if x0 > -4.5 else -4.41, 4.02, z), 'cement', '7c756b', r=.014, skip='zX', dens=36); b.cbox((x0, 3.08, -.1), (-3.9, 4.02, z)); b.box((x0 - .003, 3.08, z - .14), (x0 + .004, 4.02, z - .055), 'lime', .95, r=.0, skip='XzZyY', grp='vl')
        b.box((-5.75, 5.52, -.05), (-4.64, 6.0, .30), 'cement', '8b8478', r=.02, skip='zY', dens=36); b.cbox((-5.75, 5.52, -.1), (-4.62, 6.0, .30)); b.box((-4.86, 4.03, -.05), (-4.62, 5.55, .13), 'crackcon', '93897b', r=.02, skip='zX', dens=30)
    wall(b, 'x', -4.62, -4.42, 3.9, 6.2, -.1, ZT, neg=[side(SH, 'brickw', 'e2e4de', a0=3.9, a1=6.0, z1=2.63, n='s_cream', dens=42, shade=sh, rel=.010), side(FR, 'brickw', 'cfcfc8', a1=6.0, z0=2.72, dens=18)], pos=side(CR, 'paint', CREAM, a0=4.1, a1=6.28, z0=.43, z1=3.2, n='cr_xm'), holes=[hole(4.73, 5.50, 1.23, 2.53, CR, 'paint', CREAM, sides='LRTB', solid=True)])
    with b.at((-4.60, 5.50, 1.23), a=-90):                                                  # boarded window
        g = ('b9a37f', '6f5a45'); steelwin(b, .77, 1.30, 2, 4, CR, SH, fc='3a2d26', grille=False, panes={(i, j): (('8d5a34', 'a86f45') if j < 1 else ('30261f', '5a4b3e') if j < 2 else ('c98f58' if j == 3 else '8f7a5c', '4a3f36')) for i in range(2) for j in range(4)})
        with b.ctx(room=SH, grp='vl'): b.box((.30, -.03, -.28), (.62, -.02, .14), 'oldwood', '8d6b55', r=.004); b.box((.38, -.045, -.05), (.41, -.03, .75), 'oldwood', 'a5815f', r=.004)
    with b.ctx(room=SH, dens=36):
        b.face((-4.634, 4.66, 1.32), -Y, Z, .76, 1.31, 'mud', 'dfe3dc', rel=.030, g=.11, edge=.05, us=1.6, shade=lambda U, V, P: np.clip(.94 + .16 * wob(P, .16, 7) + .10 * wob(P, .05, 3), .4, 1.2)[..., None] * np.array([1, .98, .94]))
        with b.ctx(grp='vl'):
            b.tube([(-4.64, 4.33, 1.44), (-4.72, 4.33, 1.45), (-4.75, 4.33, 1.40)], .014, 'rust', .8, seg=7); b.ball((-4.73, 4.33, 1.36), .055, 'bark2', '6b5138', seg=8, rows=6, sq=(.8, 1, 1.5), rel=.4, seed=3); [b.tube([(-4.70, 4.33 + d, 1.40), (-4.71, 4.33 + 1.6 * d, 1.28), (-4.69, 4.33 + 1.9 * d, 1.15 + abs(d))], [.012, .010, .004], 'bark2', '7a5f42', seg=5) for d in (-.03, .0, .035)]
    # back wall with the closed two-tone door and the figured-glass window
    dw, ww, wp = (-5.44, -4.66, .30, 2.25), (-6.84, -6.02, 1.10, 2.25), (-7.24, -6.35, .92, 2.08); top = lambda x: SR(x) - .015
    wall(b, 'y', 6.0, 6.2, -8.5, -4.42, -.1, 2.08, neg=side(SH, 'plaster', SHB, a1=-4.62, n='s_back', dens=42, shade=grime(.75, .42, var=.09, seed=31), rel=.012), holes=[hole(*dw[:2], dw[2], 2.08, SH, 'plaster', 'cfc6b8', solid=True, sides='LRB'), hole(*ww[:2], ww[2], 2.08, SH, 'plaster', 'cfc6b8', solid=True, sides='LRB')])
    wall(b, 'y', 6.0, 6.2, -8.5, -4.42, -.1, 2.08, pos=side(PU, 'paint', PUR, z0=.3, n='pu_front', shade=grime(.6, .2, var=.12, seed=6)), holes=[hole(*dw[:2], dw[2], 2.08, PU, sides=''), hole(*wp, PU, sides='')], col=False)
    with b.ctx(room=SH, dens=36):
        for a0, a1 in ((-8.5, ww[0]), (ww[1], dw[0]), (dw[1], -4.62)): gable(b, (a0, 6.0, 2.08), X, a1 - a0, lambda s, a0=a0: top(a0 + s) - 2.08, 'plaster', SHB, shade=streaks(.6, .3, 4), rel=.0)
        for q in (ww, dw): gable(b, (q[0], 6.0, q[3]), X, q[1] - q[0], lambda s, q=q: top(q[0] + s) - q[3], 'plaster', SHB, shade=streaks(.6, .3, 4), rel=.0); b.patch(np.array([[(q[0], 6.2, q[3]), (q[1], 6.2, q[3])], [(q[0], 6.0, q[3]), (q[1], 6.0, q[3])]]), 'plaster', 'cfc6b8'); [b.patch(np.array([[(x, y0, 2.08), (x, y1, 2.08)], [(x, y0, q[3]), (x, y1, q[3])]]), 'plaster', 'cfc6b8') for x, y0, y1 in ((q[0], 6.0, 6.2), (q[1], 6.2, 6.0))]
    b.cbox((-8.5, 6.0, 2.0), (-4.4, 6.2, 3.0))
    with b.ctx(room='roof', dens=20):                                                         # the same wall stands up above the shed roof, pale blue, a blue pipe along its top
        q = lines(-8.5, -4.75, .25); zt = 3.05 + .055 * (q + 8.5) + .012 * wob(np.stack([q, 0 * q, 0 * q], 1), .4, 3); P = np.stack([np.stack([q, 0 * q + 5.99, (SR(q) + .035) * (1 - v) + zt * v], 1) for v in (0, .35, .7, 1)]); b.patch(P, 'paint', '9fb2b6', mul=np.clip(np.array([.55, .8, .95, .9])[:, None] + .16 * wob(P, .4, 5), .3, 1.1)[..., None] * np.ones(3)); b.patch(np.stack([np.stack([q, 0 * q + 5.99, zt], 1), np.stack([q, 0 * q + 6.21, zt], 1)]), 'cement', '7f7a70'); b.patch(np.stack([np.stack([q[::-1], 0 * q + 6.21, np.where(q < -6.1, 2.475 + .14 * (q + 8.65), 3.262)[::-1]], 1), np.stack([q[::-1], 0 * q + 6.21, np.where(q < -6.1, zt, 3.272)[::-1]], 1)]), 'cement', '6f695f'); k_ = q > -6.12; b.patch(np.stack([np.stack([q[k_], 0 * q[k_] + 6.209, zt[k_] - .004], 1), np.stack([q[k_], 0 * q[k_] + 6.209, 0 * q[k_] + 3.274], 1)]), 'cement', '6f695f')
        with b.ctx(grp='vl'): b.tube(np.stack([q[::2], 0 * q[::2] + 6.0, zt[::2] + .022], 1), .023, 'plastic', '2787c4', seg=8)
        q = lines(-8.6, -6.05, .3); r_ = lambda x: np.minimum(2.50 + .14 * (x + 8.65), 3.2); b.patch(np.stack([np.stack([q, 0 * q + 8.692, r_(q)], 1), np.stack([q, 0 * q + 8.690, 0 * q + 3.05 + .03 * np.sin(q * 5)], 1), np.stack([q, 0 * q + 8.86, 0 * q + 3.055 + .03 * np.sin(q * 5)], 1)]), 'brickr', (.62, .56, .50))
        b.face((-6.12, 6.2, 3.26), X, Y, 1.30, 2.66, 'crackcon', '6f675a', rel=.015); b.cbox((-6.12, 6.2, 3.0), (-4.9, 8.86, 3.26))
    with b.ctx(room=PU, dens=30):
        for a0, a1, hh in ((-8.5, -6.12, .95), (-6.12, -4.42, 1.16)): b.face((a1, 6.2, 2.08), -X, Z, a1 - a0, hh, 'paint', PUR)
        b.reveal(np.array([0, 6.2, 0]), -X, Z, (-wp[1], -wp[0], wp[2], wp[3]), .08, 'paint', PUR, r=.014, sides='LRTB', rb=0)
        with b.ctx(grp='vl'):                                                                 # steel bars and a diamond grille against the bright shed
            for j in range(3): quad(b, wp[0], wp[1], wp[2] + (wp[3] - wp[2]) * j / 3, wp[2] + (wp[3] - wp[2]) * (j + 1) / 3, 6.125, mat='plastic', c=('a9a294', 'b7b4a8', 'c6c4b9')[j], flip=True, flag=2, rough=.8, us=2.2)
            quad(b, ww[0] - .02, ww[1] + .02, ww[2] - .02, ww[3] + .02, 6.095, mat='plastic', c='8f8a7c', flag=5, rough=.8, us=2.2)          # the same sheet from the shed
            for x in (wp[0] + .012, wp[0] + .30, wp[0] + .42, wp[1] - .012): b.box((x - .012, 6.128, wp[2]), (x + .012, 6.150, wp[3]), 'metalpaint', '2d2a28', r=.002)
            for z in (wp[2] + .012, wp[2] + .58, wp[3] - .012): b.box((wp[0], 6.130, z - .010), (wp[1], 6.148, z + .010), 'metalpaint', '2d2a28', r=.002)
            with b.at((wp[1], 6.165, wp[2]), a=180): diamond(b, wp[1] - wp[0], wp[3] - wp[2], s=.082, c='1d1a18')
    with b.ctx(room=SH, grp='vl'):
        with b.at((dw[0], 6.02, dw[2])):
            w, h = dw[1] - dw[0], 1.95; frame(b, w, h, t=.05, d=.09, c='6f756d')
            with b.at((.05, .015, .0)):
                w, h = dw[1] - dw[0] - .10, 1.90; m_ = '4f302a'
                panel_leaf(b, w, h, 'doorwood', m_, [(.16, .84, .48, .94, ('plastic', 'dccfa6')), (.16, .84, .05, .40, ('plastic', 'cddccb'))], t=.034, inset=.008, bead=.014)
                for sx in (-1, 1):
                    for z in (.48, .94): b.box((w / 2 + sx * (.34 * w) - (.05 if sx > 0 else 0), -.002, z * h - (.05 if z > .9 else 0)), (w / 2 + sx * (.34 * w) + (0 if sx > 0 else .05), .010, z * h + (0 if z > .9 else .05)), 'doorwood', m_, r=.001)
                b.box((.055, -.02, .92), (.075, .0, 1.12), 'steel', '9a9285', r=.004)
        b.nodes['x_shedback'] = dict(kind='door', p=[dw[0], 6.0, .3], ac=0, now=0, opn=0, w=.78, h=1.95, t=.05, room=SH, snd='wood', lock='Blocked from inside by a cupboard', label='Back door', side=1)
        b.tube([(-4.95, 5.90, 2.68), (-4.945, 5.90, 1.9), (-4.95, 5.90, 1.55)], .008, 'hessian', '4c3b2c', seg=6); b.tube([(-4.95 + .045 * math.sin(q), 5.89, 1.40 + .15 * math.cos(q)) for q in np.linspace(0, 6.28, 16)], .009, 'hessian', '4c3b2c', seg=6, cap=False)
    with b.at((ww[0], 6.05, ww[2])): steelwin(b, .82, 1.15, 3, 3, SH, SH, fc='2d3130', grille=False, cs=[0, .26, .37, .82], panes={**{(i, j): ('7f8379', '4a5350') for i in range(3) for j in range(3)}, (1, 0): (None, None), (1, 1): (None, None), (1, 2): (None, None), (0, 0): ('4a3f36', '7b5f48'), (0, 1): ('8a7a68', '7d6650'), (0, 2): ('85766a', '75604c')}, gc='2a2623')
    # floor slab, cracks are decals
    with b.ctx(room=SH): F['s_floor'] = b.face((-8.75, -.55, 0), X, Y, 4.85, 6.55, 'cement', '8d867b', rel=.010, dens=30, g=.28, shade=lambda U, V, P: np.repeat(np.clip(1 + .10 * wob(P, 1.6, 5) + .05 * wob(P, .4, 2), .4, 1.3)[..., None], 3, -1)); b.cbox((-8.75, -.55, -.4), (-3.9, 6.0, 0))
    # tin roof on brown steel: overlapping sheets, each with its own weathering; finer dark ones over the south-east part
    def streak(k, lo=.16):
        def m(P): y, x = P[..., 1], P[..., 0]; q = lambda s, t, d: wob(np.stack([y * s, x * t, 0 * y + k * 3.7 + d], -1), 1, k); return np.clip(1 + lo * q(7, .5, 0) + .6 * lo * q(19, .9, 5) + .10 * q(1.2, 1.1, 9), .35, 1.5)[..., None] * np.ones(3)
        return m
    sl = lambda x0, x1: (x0 - x1) * math.hypot(1, .2)
    for k, (x0, x1, y0, y1, dz, c, pf, pt, am, mt) in enumerate(((-4.64, -7.15, 6.10, 3.85, 0, '6a4a3a', 'trap', .19, .016, 'metalpaint'), (-7.02, -9.52, 6.10, 3.85, -.012, '5e4234', 'trap', .19, .016, 'metalpaint'), (-3.97, -6.75, 3.93, 1.22, -.006, '5c4132', 'trap', .19, .016, 'metalpaint'), (-6.62, -9.50, 3.93, 1.22, -.018, '66483a', 'trap', .19, .016, 'metalpaint'), (-3.97, -6.85, 1.32, -.18, -.022, '3f3a39', 'sin', .076, .010, 'metalpaint'), (-6.70, -9.50, 1.32, -.18, -.030, '573d30', 'trap', .19, .014, 'metalpaint'))):
        ribs(b, (x0, y0, SR(x0) + dz), (-1, 0, -.2), (0, -1, 0), sl(x0, x1), y0 - y1, mt, c, 'rustsheet', ('9a8f86', '8f8378', '968a80', 'a0958a', '7d7a78', '94887e')[k], SH, prof=pf, pitch=pt, amp=am, rows=6, mul=streak(k), us=.8)
    with b.ctx(room=SH, grp='vl'):
        st = 'metalpaint', '3a2c27'
        for x in (-4.35, -5.60, -6.93, -8.20, -9.42): b.box((x - .025, -.12, SR(x) - .092), (x + .025, 6.0 if x < -4.6 else 3.9, SR(x) - .038), *st, r=.003)
        for y in (.0, 3.38, 5.955):
            xs = -3.98 if y < 3.9 else -4.66; b.bar((xs, y, SR(xs) - .125), (-9.45, y, SR(-9.45) - .125), .05, .06, *st)
        for (x, y, r_) in ((-7.0, 3.35, .030), (-6.90, .0, .024), (-9.40, .0, .024), (-9.39, 3.40, .026), (-6.95, 5.95, .026)): b.box((x - r_, y - r_, -.30 if x < -9 else -.02), (x + r_, y + r_, SR(x) - .10), *st, r=.004); b.cbox((x - r_, y - r_, -.3), (x + r_, y + r_, 2))
        for x, y0, y1, z in ((-9.25, -.1, 5.9, 1.90), (-6.3, -.1, 1.9, 2.05), (-8.05, .0, 5.9, 2.09)): wire(b, (x, y0, z), (x, y1, z), .06, .004, '2b2724', n=12)
    # water tank 1, half covered with boards
    with b.ctx(room=SH):
        x0, x1, y0, y1, h = -4.70, -3.92, 1.08, 2.76, .88; m_, c = 'plaster', 'd2cfc6'; g = grime(.45, .36, var=.10, seed=9)
        F['tank1'] = b.face((x0, y1, 0), -Y, Z, y1 - y0, h, m_, c, rel=.012, dens=46, shade=g); b.face((x0, y0, 0), X, Z, x1 - x0, h, m_, c, rel=.012, dens=46, shade=g); b.face((x1, y1, 0), -X, Z, x1 - x0, h, m_, c, rel=.012, dens=46, shade=g)
        b.face((x0, y0, h), X, Y, x1 - x0, y1 - y0, 'cement', '948b7e', rel=.006, dens=40, holes=[(.12, .68, .12, 1.0)]); b.reveal((x0, y0, h), X, Y, (.12, .68, .12, 1.0), .62, 'cement', '46423c', r=.02, rb=0, dens=30)
        with b.ctx(grp='vl'): b.patch(np.array([[(x0 + .05, y0 + .05, .34), (x1 - .05, y0 + .05, .34)], [(x0 + .05, y1 - .3, .34), (x1 - .05, y1 - .3, .34)]]), 'plain', '0c0f10', flag=4, rough=.12)
        b.cbox((x0, y0, 0), (x1, y1, h))
        x0, x1, y0, y1, h = -8.45, -7.18, 5.02, 5.99, .92; F['tank2'] = b.face((x0, y0, 0), X, Z, x1 - x0, h, m_, c, rel=.012, dens=42, shade=g); b.face((x1, y0, 0), Y, Z, y1 - y0, h, m_, 'b9b2a6', rel=.012, dens=42, shade=g); b.face((x0, y1, 0), -Y, Z, y1 - y0, h, m_, c, rel=.012, dens=30, shade=g); b.face((x0, y0, h), X, Y, x1 - x0, y1 - y0, 'cement', '8a8174', rel=.008, dens=36); b.cbox((x0, y0, 0), (x1, y1, h))
        with b.ctx(grp='vl'): pipe(b, [(-7.48, 4.985, -.02), (-7.48, 4.985, .86), (-7.48, 5.08, .90)], .021, 'plastic', 'd6d0c0', seg=10); b.tube([(-7.48, 4.985, .66), (-7.48, 4.985, .73)], .031, 'plastic', 'c9c2b0', seg=10)


# ---------------------------------------------------------------------------------------------------------------- hall
def log(b, a, e, r, c='8b8a6c', seed=0, seg=12, mat='bark2', k=.10):
    """hand-hewn beam or pole, slightly crooked"""
    a, e = np.array(a, float), np.array(e, float); L = np.linalg.norm(e - a); n = max(3, int(L / .22)); t = np.linspace(0, 1, n)[:, None]; w = np.stack([wob(np.concatenate([t * L, 0 * t + seed, 0 * t], 1), 1.1, i) for i in range(3)], 1) * r * k * 2.2 * np.sin(np.pi * np.clip(t, .02, .98)); b.tube(a + (e - a) * t + w, r * (1 + k * wob(np.concatenate([t * L, 0 * t + 9 + seed, 0 * t], 1), .7, 2)), mat, c, seg=seg, us=.8)


def hall(b):
    zf = .40; gm = streaks(.6, .22, 13, grime(.55, .36, var=.08, seed=14)); xw, xe, yb = -.24, 3.05, 8.65
    cd, td, sd = (4.26, 4.92, .43, 2.42), (6.50, 7.30, .42, 2.40), (6.40, 7.20, .42, 2.38)
    wall(b, 'x', -.52, xw, 3.9, 8.85, 0, 2.62, neg=[side(CR, 'paint', CREAM, a0=4.1, a1=6.28, z0=.43, n='cr_xp'), side(T, 'paint', TQD, a0=6.4, a1=8.48, z0=.42, n='tq_xp')], pos=side(HA, 'mud', HW, a0=4.0, a1=yb, z0=zf, n='h_xm', shade=gm, rel=.012), holes=[hole(*cd, CR, 'paint', 'd9d5c0'), hole(*td, T, 'paint', TQD)])
    with b.ctx(dens=36):
        with b.ctx(room=CR): b.face((-.52, 6.28, 2.62), -Y, Z, 2.18, .58, 'paint', CREAM)
        with b.ctx(room=T): b.face((-.52, 8.48, 2.62), -Y, Z, 2.08, .58, 'paint', TQD)
        with b.ctx(room=HA): F['h_brick'] = b.face((xw - .006, 3.2, 2.62), Y, Z, yb - 3.2, .86, 'brickr', .85, rel=.012)
    b.cbox((-.52, 3.9, 2.4), (xw, 8.85, 3.4))
    with b.ctx(room=HA):
        floor(b, xw, xe, 3.4, yb, zf, 'hallfloor', (1.85, 1.98, 1.80), name='h_floor', dens=44, thick=.6, us=.8)
        b.box((xw, 3.2, zf - .05), (2.28, 3.86, ZF), 'cement', '6c675f', r=.02, skip='zxy', dens=44); b.cbox((-.36, 3.2, .1), (2.28, 3.86, ZF)); b.box((-.36, 3.2, .3), (xw, 3.9, ZF), 'cement', '6c675f', r=.004, skip='zxyYX', dens=40)
        # masonry stubs and the pier carrying the lamp; hand-smoothed white kerbs
        with b.ctx(dens=50):
            q = dict(shade=grime(.4, .30, var=.07, seed=3)); s = lambda x0, x1, y0, y1, z1, c, cf: (b.face((x0, y0, zf), X, Z, x1 - x0, z1 - zf, 'paint', cf, **q), b.face((x1, y0, zf), Y, Z, y1 - y0, z1 - zf, 'plaster', c, **q), b.face((x1, y1, zf), -X, Z, x1 - x0, z1 - zf, 'plaster', c, **q), b.face((x0, y0, z1), X, Y, x1 - x0, y1 - y0, 'mud', 'a59a88', dens=20), b.cbox((x0, y0, zf), (x1, y1, z1)))
            s(xw, .15, 3.9, 4.26, 2.24, 'b3b1a7', HTQ); s(xw, .04, 5.62, 6.02, 2.24, HW, HW); s(xw, .29, 7.42, 7.72, 2.24, HW, HW)
        for a, e in (((xw, 3.86, zf), (.30, 4.36, .455)), ((xw, 4.3, zf), (-.02, 5.05, .462)), ((xw, 5.05, zf), (.0, 5.6, .43)), ((xw, 5.55, zf), (.17, 6.12, .445)), ((xw, 7.35, zf), (.38, 7.82, .44))): b.box(a, e, 'cement', '9f9b91', r=.024, skip='zx', dens=40, mul=.95)
    # wall to the store, broken panels between posts higher up
    wall(b, 'x', xe, 3.3, 4.0, 8.65, 0, 2.55, neg=side(HA, 'mud', HW, z0=zf, n='h_xp', shade=gm, rel=.014), pos=side(ST, 'mud', STW, a0=4.12, a1=8.5, z0=.34, n='st_xm', shade=gm, rel=.014), holes=[hole(*sd, HA, 'mud', 'cfcdc4', rad=.02)])
    b.cbox((xe, 3.4, 2.5), (3.3, 8.65, 3.8))
    with b.ctx(room=HA, dens=36):
        ys = [(3.75, 4.35), (4.43, 5.35), (5.42, 6.7), (6.78, 7.6), (7.68, 8.65)]; ht = [.78, 1.235, 1.245, 1.215, 1.13]                                   # the nearest piece is lower: a grille above it
        for (y0, y1), h in zip(ys, ht): gable(b, (xe + .03, y1, 2.55), -Y, y1 - y0, lambda s, h=h, y0=y0: h + .03 * math.sin(s * 7 + y0) + .015 * math.sin(s * 23), 'mud', 'd3d0c6', shade=grime(.3, .3, var=.12, seed=5))
        for (y0, y1), h in list(zip(ys, ht))[1:]:                                              # daylight between the wall and the waves of the sheet
            y = np.arange(y0, y1 + .01, .019); lo = 2.55 + h + .012 * np.sin(y * 31) - .010; hi = 3.853 + .009 * np.sin(y / .076 * 2 * np.pi); k = np.clip(.62 + .5 * wob(np.stack([y, 0 * y, 0 * y + 2], -1), .22, 4), .10, 1.1); b.patch(np.stack([np.stack([0 * y + xe + .022, y, hi], -1), np.stack([0 * y + xe + .022, y, lo], -1)]), 'plain', 'ffffff', flag=2, grp='vl', mul=np.stack([k, k * .92, k * .80], -1)[None] * np.ones((2, 1, 1)))
        b.face((xe, 4.0, zf), -Y, Z, .6, 2.15, 'mud', 'c9c4b8', dens=40); b.face((xe + .03, 3.75, 2.55), -Y, Z, .35, .55, 'mud', 'c2bdb0')
        with b.ctx(grp='vl'):
            for y in (3.75, 4.39, 5.385, 6.74, 7.64): log(b, (xe + .02, y, 2.5), (xe + .02, y + .02, 3.74), .042, '43352a', seed=int(y * 9), seg=8)
            for i in range(5): b.box((xe + .02, 3.42 + i * .075, 3.10), (xe + .03, 3.43 + i * .075, 3.62), 'metalpaint', '2b2522', r=0)
            for z in (3.2, 3.42): b.box((xe + .02, 3.40, z), (xe + .03, 3.75, z + .012), 'metalpaint', '2b2522', r=0)
    with b.ctx(room=ST, dens=28):
        gable(b, (3.3, 4.12, 2.55), Y, 4.38, lambda s: 1.02 + .03 * math.sin(s * 7), 'mud', 'c9c4b8')
    wall(b, 'y', yb, 8.85, xw - .28, 3.3, 0, 3.55, neg=side(HA, 'mud', HW, a0=xw, a1=xe, z0=zf, n='h_backw', shade=gm, rel=.014))
    # sheet-iron partition closing the corner beside the bedroom wall, deck on top
    with b.ctx(room=HA):
        P0, P1 = np.array([2.27, 3.40]), np.array([2.36, 3.98]); d = P1 - P0; L = np.linalg.norm(d); a = math.degrees(math.atan2(d[1], d[0]))
        with b.at((P1[0], P1[1], zf), a=a + 180), b.ctx(dens=46):
            for i in range(2): b.box((i * L / 2 + .0008, 0, .0), ((i + 1) * L / 2 - .0008, .012, 1.84), 'metalpaint', '4a4037', r=.003, skip='Yz')
            b.box((-.03, -.02, 1.83), (L + .02, .04, 1.89), 'oldwood', '6a5947', r=.006, grp='vl'); b.cbox((0, 0, 0), (L, .05, 1.9))
        b.box((2.34, 3.98, zf), (xe, 4.02, 2.26), 'metalpaint', '463c34', r=.003, skip='zXy', dens=40); b.cbox((2.3, 3.4, zf), (xe, 4.0, 2.3)); b.face((2.25, 3.40, 2.28), X, Y, .80, .66, 'oldwood', '6d6255', dens=30)
    # three limed beams; thin crooked poles laid across them; old mats and dirt on top. The deck stops short of the west wall: one looks up past its edge into the roof
    with b.ctx(room=HA, grp='vl'):
        gb = '8f9c86'; [log(b, (-.28, y, 2.215), (3.12, y + .03, 2.205), .105, gb, k + 1, seg=16, mat='oldwood', k=.075) for k, y in enumerate((4.09, 5.88, 7.55))]
        [log(b, (-.27, y - .075, 2.262), (3.12, y - .045, 2.250), .030, '4c5a45', k + 61, seg=7, mat='oldwood') for k, y in enumerate((4.09, 5.88, 7.55))]
        r = np.random.default_rng(5); cs = ('9c8566', '85705a', 'a8906f', '735f4b', '8f7a5d', '625142')
        def stick(x0, y0, x1, y1, rad, c, sd, z=2.336):
            n = max(5, int(abs(y1 - y0) / .26)); t = np.linspace(0, 1, n)[:, None]; w = np.stack([wob(np.concatenate([t * 3, 0 * t + sd * 1.7, 0 * t], 1), .42, i) for i in range(2)], 1); P = np.concatenate([[x0, y0] + (np.array([x1 - x0, y1 - y0])) * t + w * [.024, 0], z + .006 * w[:, 1:]], 1); b.tube(P, rad * (1.10 - .30 * t[:, 0] * (1 if sd % 2 else -1) - .30 * (0 if sd % 2 else 1)) * (1 + .07 * wob(np.concatenate([t * 5, 0 * t + sd, 0 * t], 1), .3, 3)), 'oldwood', c, seg=6, us=.7)
        for i in range(24): x = .10 + i * .124 + r.normal(0, .016); stick(x, 3.99 + r.uniform(-.05, .03), x + r.normal(0, .05), 6.02 + r.uniform(-.04, .08), r.uniform(.015, .024), cs[int(r.integers(6))], i)
        for i in range(27): x = .09 + i * .110 + r.normal(0, .018); stick(x, 5.74 + r.uniform(-.06, .03), x + r.normal(0, .07), 8.66 + r.uniform(-.05, .03), r.uniform(.014, .024), cs[int(r.integers(6))], i + 40)
        log(b, (-.1, 6.78, 2.297), (3.08, 6.98, 2.290), .021, '947d60', 40, seg=7, mat='oldwood', k=.05); log(b, (-.2, 8.56, 2.27), (3.1, 8.53, 2.27), .045, '4a4035', 41, seg=8)
        # edge towards the west wall: heavy poles, a light bamboo tied underneath, cords
        log(b, (.055, 3.95, 2.345), (.03, 8.68, 2.350), .040, '6f6350', 51, seg=8, mat='oldwood'); log(b, (.115, 4.3, 2.405), (.10, 8.4, 2.415), .034, '7d705a', 52, seg=8, mat='oldwood'); log(b, (-.02, 5.3, 2.262), (-.03, 8.62, 2.255), .020, 'c3b184', 53, seg=8, mat='oldwood', k=.04)
        for y, l in ((5.42, .10), (6.31, .22), (6.36, .13), (7.62, .16), (8.3, .09)): b.tube([(.10, y, 2.45), (-.045, y + .01, 2.36), (-.05, y - .01, 2.24), (.02, y, 2.225), (.03, y + .01, 2.30)], .0045, 'cloth', '9a8c6c', seg=4); b.tube([(-.04, y, 2.25), (-.03 + .02 * math.sin(y * 9), y + .02, 2.25 - l * .5), (-.045, y + .01, 2.25 - l)], .0035, 'cloth', '8d7f62', seg=4)
        b.tube([(-.03, 6.62, 2.26), (-.025, 6.625, 2.05), (-.03, 6.62, 1.80), (-.02, 6.615, 1.74)], .0022, 'cloth', 'aba48f', seg=4); b.ball((-.02, 6.614, 1.72), .008, 'cloth', 'aba48f', seg=7, rows=5, sq=(1, 1, 1.7))
    with b.ctx(room=HA, grp='ds'):
        # dark cotton sheet slung under the front bay, magenta border
        def sag(U, V): return np.stack([.02 + 3.0 * U, 4.17 + .86 * V, 2.31 - .015 * V - (.115 + .03 * np.sin(U * 6 + 1)) * np.sin(np.pi * V) ** .8 + .020 * wob(np.stack([U * 3.2, V * 1.6, 0 * U + 1], -1), .5, 1)], -1)
        cloth(b, sag, 26, 10, 'cloth', '3d3230', us=.8, flip=True); cloth(b, lambda U, V: sag(U, 1 - .055 * (1 - V)) - np.array([0, 0, .004]), 26, 3, 'cloth', '7c2350', us=.8, flip=True)
    with b.ctx(room=HA):
        with b.ctx(dens=20): b.face((.03, yb, 2.362), X, -Y, 3.02, 4.62, 'hessian', '3b3027', rel=.0, us=1.6); F['loft'] = b.face((.02, 4.03, 2.375), X, Y, 3.03, 4.62, 'mud', '5f5242', rel=.022)
    [b.cbox((xw, y - .09, 2.11), (xe, y + .12, 2.33)) for y in (4.09, 5.88, 7.55)]; b.cbox((.0, 3.98, 2.30), (xe, 8.65, 2.40))
    # corrugated roof, rafters
    ribs(b, (-.34, 3.12, 3.47), (1, 0, .116), (0, 1, 0), 3.42, 5.9, 'rustsheet', '1d1917', 'rustsheet', '857265', HA, rows=8, amp=.0115)
    with b.ctx(room=HA, grp='vl'):
        for y in (3.3, 4.6, 5.9, 7.2, 8.5): log(b, (-.3, y, 3.43), (3.1, y + .03, 3.81), .032, '211a15', int(y * 7), seg=7)
        for x in (.5, 1.7, 2.95): log(b, (x, 3.15, 3.47 + .116 * (x + .34) - .075), (x, 8.8, 3.47 + .116 * (x + .34) - .075), .030, ('1f1814', '3d2f24', '1f1814')[int(x)], int(x * 9), seg=7)
        # door linings
        with b.at((-.30, cd[0], cd[2]), a=90): frame(b, .66, 1.98, t=.045, d=.10, c='3b2a26'); b.box((-.003, -.003, 1.56), (.048, .103, 1.982), 'doorwood', 'c4a274', r=.002, rot=1); [b.box((.0475, .018 + .028 * i, 1.56), (.052, .030 + .028 * i, 1.98), 'doorwood', 'b08e62', r=.002, rot=1) for i in range(3)]      # the head of the jamb never got its paint
        with b.at((-.28, td[0], td[2]), a=90): frame(b, .80, 1.97, t=.05, d=.12, c='5a3b2c')
        log(b, (xe + .035, sd[0] - .10, 2.245), (xe + .045, sd[1] + .12, 2.262), .036, 'b9b7ac', 71, seg=8, mat='oldwood'); log(b, (xe + .15, sd[0] - .06, 2.262), (xe + .14, sd[1] + .08, 2.252), .040, '8f8b7e', 72, seg=8, mat='oldwood'); b.bar((xe + .02, sd[0] - .12, 2.40), (xe + .03, sd[1] + .14, 2.415), .16, .05, 'oldwood', 'a8a598', r=.01); b.bar((xe + .19, sd[0] - .1, 2.40), (xe + .19, sd[1] + .1, 2.40), .14, .05, 'oldwood', '5a5146', r=.01)
        with b.at((.075, 6.03, 2.06), a=0): bulb(b, (0, 0, 0), on=True, r=.034, wall=180, w=16, col=(1, .99, .95)); b.rod((0, .0, -.0), (0, -.05, 0), .02, 'plastic', 'dedbd0')
        with b.at((xe, 6.22, 2.05), a=-90): b.box((-.045, -.04, -.10), (.045, 0, .10), 'plastic', '3b362f', r=.006); pipe(b, [(0, -.01, .1), (0, -.01, .42)], .010, 'plastic', 'c9c5b8')
    with b.ctx(room=HA, dens=40):
        b.box((2.86, 6.42, zf), (3.08, 7.18, .52), 'cement', 'a39e92', r=.03, skip='zX'); b.cbox((2.86, 6.42, zf), (3.3, 7.18, .46)); b.box((3.04, 6.4, .30), (3.34, 7.2, .425), 'mud', '8c8272', r=.01, skip='z'); b.cbox((3.04, 6.4, .1), (3.34, 7.2, .425))
    # two narrow plank leaves at the store door, strap hinges on the hall side
    def leaf(b): [b.box((i * .126, 0, 0), (i * .126 + .123, .028, 1.80), 'oldwood', ('2b2f2a', '30332d', '282c28')[i], r=.004, rot=1) for i in range(3)]; [b.box((.0, .028, z), (.375, .048, z + .08), 'oldwood', '33332c', r=.004) for z in (.22, .85, 1.5)]; [(b.box((-.055, -.008, z), (.20, 0, z + .034), 'rust', .35, r=.002), b.tube([(-.045, -.004, z - .02), (-.045, -.004, z + .055)], .012, 'rust', .35, seg=8)) for z in (.26, .92, 1.56)]
    door(b, 'd_store', (3.115, sd[1] - .032, .435), -90, 86, 91, ST, .378, 1.80, leaf, t=.028, label='Store door')
    def leafb(b): leaf(b); b.box((.30, -.02, .96), (.36, 0, 1.0), 'rust', .5, r=.002); b.tube([(.33, -.01, .98), (.33, -.03, .93), (.33, -.02, .88)], .005, 'rust', .5, seg=5)
    door(b, 'd_store2', (3.115, sd[0] + .032, .435), 90, -90, -91, ST, .378, 1.80, leafb, t=.028, label='Store door')
    def lc(b): panel_leaf(b, .565, 1.90, 'paint', '4a3634', [(.10, .90, .545, .955), (.10, .90, .05, .47)], t=.034, inset=.005, bead=.010); latch(b, .47, .98, y=0, L=.2, c='a39c8e'); latch(b, .47, .98, y=.040, L=.2, c='a39c8e'); b.box((.50, .034, 1.25), (.52, .05, 1.40), 'steel', 'a39c8e', r=.003)
    door(b, 'd_cream', (-.475, cd[0] + .05, .445), 90, 80, 92, CR, .565, 1.90, lc, label='Cream room door')
    def lt(b): panel_leaf(b, .695, 1.90, 'paint', '453a31', [(.09, .91, .545, .955), (.09, .91, .05, .47)], t=.034, inset=.004, bead=.010); latch(b, .60, .98, y=0, L=.2, c='a39c8e'); latch(b, .66, .10, y=0, L=.10, horiz=False, c='a39c8e'); b.box((.62, -.03, 1.15), (.64, -.0, 1.30), 'steel', 'a39c8e', r=.003)
    door(b, 'd_tq', (-.475, td[0] + .055, .435), 90, 94, 96, T, .695, 1.90, lt, label='Turquoise room door')


# ---------------------------------------------------------------------------------------------------------------- cream and turquoise rooms
def shelves(b, x0, x1, y0, y1, zf, zt, zs, jamb, wc, room, jw=.12, slabc='6d6357', edge='7d6f60'):
    """open cupboard built against the hall wall: opening faces -x"""
    with b.ctx(room=room):
        j0, j1 = (y0 - jw, y0) if jamb < 0 else (y1, y1 + jw); b.box((x0, j0, zf), (x1, j1, zt + .04), 'paint', wc, r=.012, skip='zX', dens=44); b.box((x0, y1 - .05, zf), (x0 + .05, y1, zt), 'paint', wc, r=.01, skip='zY', dens=40)
        b.box((x0, min(j0, y0), zt), (x1, y1, zt + .05), 'paint', wc, r=.006, skip='XY', dens=40); b.box((x0 - .003, y0 + .002, zt + .001), (x0 + .012, y1, zt + .046), 'crackcon', edge, r=.005, skip='XY', dens=40)
        q = np.random.default_rng(int(zt * 100)); t = np.linspace(0, 1, 9)[:-1]; e = lambda k: q.uniform(.02, .055, 8) * k; C_ = np.concatenate([np.stack([x0 + .02 + e(1), y0 + .03 + (y1 - y0 - .06) * t], 1), np.stack([x0 + .04 + (x1 - x0 - .06) * t, y1 - e(1)], 1), np.stack([x1 - .01 - e(.4), y1 - .03 - (y1 - y0 - .06) * t], 1), np.stack([x1 - .03 - (x1 - x0 - .06) * t, y0 + e(1)], 1)]); b.box((x0 + .006, y0, zt - .003), (x1, y1, zt), 'paint', wc, r=0, skip='xXyYZ', dens=24); m = len(C_); c0 = C_.mean(0); P = np.concatenate([[[*c0, zt - .006]], np.concatenate([C_, np.full((m, 1), zt - .006)], 1)]); k = np.arange(m)
        with b.ctx(grp='vl'): b.tri(P, np.tile([0, 0, -1.], (m + 1, 1)), P[:, :2] * 1.5, np.stack([0 * k, 1 + k, 1 + (k + 1) % m], 1), 'blackstone', '1b1a18')
        b.box((x0 + .02, y0, zf), (x1, y1, zf + .10), 'cement', '8b8373', r=.012, skip='zXyY', dens=36)
        for z in zs: b.box((x0 + .015, y0, z - .035), (x1, y1, z), 'cement', slabc, r=.005, skip='XyY', dens=40)
        b.face((x1 - .004, y1, zf + .10), -Y, Z, y1 - y0, zt - zf - .10, 'paint', 'f3f1ea', dens=44)                      # its back was whitened once more
    b.cbox((x0, min(j0, y0), zf), (x1, max(j1, y1), zt + .05))


def cream(b):
    zf, zc, x0, x1, y0, y1 = .43, 3.2, -4.42, -.52, 4.1, 6.28
    with b.ctx(room=CR):
        floor(b, x0, x1 + .28, y0, y1, zf, 'terrazzo2', (1.0, 1.07, 1.30), name='cr_floor', thick=.5); ceil(b, x0, x1, y0, y1, zc, 'paint', 'd6d8d3', name='cr_ceil')
        b.box((x0, y0, 2.62), (x0 + .46, y1, 2.75), 'paint', 'e2ddc2', r=.012, skip='xyYz', dens=40); b.face((x0, y1, 2.622), X, -Y, .455, y1 - y0, 'paint', 'cfc6ae', rel=.002, dens=36, shade=grime(.01, 0, var=.10, seed=12)); b.box((x0 + .012, 4.66, 2.603), (x0 + .44, 5.42, 2.621), 'tabwood', '6d4934', r=.003, skip='x', grp='vl', rough=.5)
        for a, e in (((x0, y1 - .012, zf), (x1, y1, zf + .11)), ((x0, y0, zf), (x0 + .012, y1, zf + .11)), ((x0, y0, zf), (x1, y0 + .012, zf + .11)), ((x1 - .012, 4.94, zf), (x1, 5.28, zf + .11))): b.box(a, e, 'terrazzo2', (.72, .68, .66), r=.004, skip='z', grp='vl')
        with b.at((-1.35, y1, 2.38), a=0): tubelight(b, (-.9, 0, 0), 0, on=True)
        fan(b, 'fan_cream', (-2.35, 5.2, zc), a0=35, c='cfc3a4')
        with b.ctx(grp='vl'):
            with b.at((x0, 5.835, 1.98), a=90): board(b, .15, .10, 2, c='d4cfc0', plate='c9c8bd')
            with b.at((x1, 5.195, 1.83), a=-90): board(b, .20, .12, 3, name='sockets' if 'sockets' in HR else None)
            with b.at((x1, 5.06, 2.72), a=-90): b.tube([(0, 0, 0), (0, -.05, 0)], .018, 'plastic', 'cfccbd', seg=10); b.ball((0, -.075, -.01), .02, 'plastic', '3f9f93')
            b.rod((-3.95, y0 + .07, 2.42), (-1.2, y0 + .09, 2.50), .012, 'bark2', '5a4a34'); wire(b, (-4.35, y0 + .05, 2.62), (-1.0, y0 + .04, 2.72), .05, .004, '3a352e', n=12)
            wire(b, (x0 + .05, 4.12, 2.60), (x0 + .05, 6.25, 2.52), .02, .003, '55504a', n=10)
    wall(b, 'y', y1, 6.4, x0, x1, .2, zc, neg=side(CR, 'paint', CREAM, z0=zf, n='cr_back'), pos=side(T, 'paint', TQ, a0=-4.28, z0=.42, n='tq_front'))
    shelves(b, -1.02, x1, 5.42, 6.28, zf, 2.52, (.92, 1.34, 1.72), -1, CREAM, CR, slabc='5a5148', edge='4f6066')


def turquoise(b):
    zf, zc, x0, x1, y0, y1 = .42, 3.2, -4.28, -.52, 6.4, 8.48; op = (6.93, 7.72, .30, 2.36)
    wall(b, 'x', -4.426, x0, 6.2, 8.7, .1, ZT, neg=side(PU, 'paint', PALE, z0=.3, n='pu_xp', shade=streaks(1.0, .22, 15, grime(.5, .34, var=.07, seed=21))), pos=side(T, 'paint', TQ, a0=y0, a1=y1, z0=zf, z1=zc, n='tq_xm'), holes=[hole(*op, T, 'paint', TQ)])
    wall(b, 'y', y1, 8.65, x0, x1, .1, zc, neg=side(T, 'paint', '5fbdc0', z0=zf, n='tq_back', rel=.009))
    with b.ctx(room=T):
        floor(b, x0, x1 + .28, y0, y1, zf, 'terrazzo2', (.92, .90, .84), name='tq_floor', thick=.5, shade=lambda U, V, P: np.repeat(np.clip(1 + .10 * wob(P, .9, 5) - .14 * np.exp(-((P[..., 1] - 7.25 - .25 * np.sin(P[..., 0] * 1.5)) / .32) ** 2) * np.clip((-P[..., 0] - 1.6) / 2.2, 0, 1), .2, 1.2)[..., None], 3, -1)); ceil(b, x0, x1, y0, y1, zc, 'paint', 'c3c8c4', name='tq_ceil', shade=grime(.01, 0, var=.12, seed=9))
        b.box((x0, y0, 2.66), (x0 + .42, y1, 2.79), 'paint', TQ, r=.012, skip='xyY', dens=40); b.box((x0, op[0] - .22, 2.38), (x0 + .10, op[1] + .22, 2.49), 'plastic', 'cfc7a8', r=.004, skip='x', dens=40)
        for a, e in (((x0, y1 - .014, zf), (x1, y1, zf + .11)), ((x0, y0, zf), (x1, y0 + .012, zf + .11)), ((x0, y0, zf), (x0 + .012, op[0], zf + .11)), ((x0, op[1], zf), (x0 + .012, y1, zf + .11))): b.box(a, e, 'terrazzo2', (.62, .55, .52), r=.004, skip='z', grp='vl')
        with b.at((-2.55, y1, 2.32)): tubelight(b, (0, 0, 0), 0, on=True)
        fan(b, 'fan_tq', (-2.3, 7.45, zc), a0=70, c='5a5347')
        with b.ctx(grp='vl'):
            pipe(b, [(x0 + .02, y1 - .02, 3.12), (x1 - .05, y1 - .02, 3.12)], .014, 'plastic', 'a9bdbd'); pipe(b, [(-1.0, y1 - .02, 3.12), (x1 - .03, y1 - .25, 3.10), (x1 - .02, 7.36, 3.10), (x1 - .02, 7.36, 1.75)], .013, 'plastic', 'b9b0a0')
            for k in range(3): b.tube([(x1 - .03, 7.30 + (.06 + .008 * k) * math.cos(q), 2.80 + (.07 + .006 * k) * math.sin(q)) for q in np.linspace(0, 6.3, 16)], .003, 'plastic', '1c1a18', seg=4, cap=False)
            with b.at((x1, 7.24, 2.72), a=-90): b.tube([(0, 0, 0), (0, -.05, 0)], .018, 'plastic', '2f8f85', seg=10); b.ball((0, -.08, -.01), .026, 'plastic', '2f9f93')
            with b.at((x1, 7.38 - .02, 1.62), a=-90): board(b, .24, .15, 3, name='tqboard' if 'tqboard' in HR else None, plate='b9b5a0', c='a8a48e')
            wire(b, (x1 - .02, 7.32, 2.05), (x1 - .02, 7.36, 1.70), .0, .004, '20201d', n=5); wire(b, (x1 - .02, 7.32, 2.05), (x1 - .02, 6.45, 1.98), .04, .003, 'cfd0b0', n=9)
            with b.at((x0, 6.685, 1.795), a=90): board(b, .13, .085, 2, c='a48f70', plate='d6d8d0')
            b.tube([(x0 + .012, 6.70, 2.385), (x0 + .022, 6.698, 2.24)], .0022, 'cloth', '1f2c3a', seg=4); [b.ball((x0 + .024, 6.697, z_), .0085, 'plastic', c_, seg=7, rows=5) for z_, c_ in ((2.345, '2a3f5c'), (2.315, 'cfd3cc'), (2.285, '2a3f5c'), (2.258, 'cfd3cc'))]
            for z_ in (2.222, 2.168, 2.114):
                with b.at((x0 + .026, 6.695, z_ - .024)): b.lathe([(.020, 0), (.0235, .010), (.0215, .024), (.013, .036), (.004, .044)], 'plastic', 'c99a34', seg=10)
            b.tube([(x0 + .025, 6.694, 2.092), (x0 + .025, 6.694, 2.066), (x0 + .024, 6.693, 2.02), (x0 + .024, 6.692, 1.928)], [.008, .014, .017, .021], 'cloth', '1d4a86', seg=9)
            b.rod((x0, 6.775, 2.375), (x0 + .03, 6.775, 2.37), .003, 'steel', '4a453d', seg=4); [b.tube([(x0 + .028, 6.775, 2.36 - .012 * k), (x0 + .030, 6.775 + .035 * math.cos(k * 1.9), 2.352 - .014 * k - .020 * abs(math.sin(k * 1.3)))], [.007, .003], 'plain', c_, seg=5) for k, c_ in enumerate(('1c1712', '2a2016', '1a1712', '332416', '1c1914'))]          # dried lime and chillies against the evil eye
            b.box((-4.415, op[0] + .002, 2.322), (x0 - .004, op[1] - .002, 2.40), 'paint', 'c3aba7', r=.004, skip='xyYZ'); [b.box((x0 - .125 + .02 * k, op[0] + y_, 2.322 - h_), (x0 - .012, op[0] + y_ + w_, 2.33), 'crackcon', 'b39c96', r=.006) for k, (y_, w_, h_) in enumerate(((.44, .12, .012), (.56, .12, .026), (.66, .10, .016)))]          # raw plaster over the opening
            wire(b, (-1.0, y0 + .02, 2.75), (-4.2, y0 + .02, 2.62), .08, .004, '3c4a4a', n=14, wig=.03)
    shelves(b, -1.0, x1, 7.55, y1, zf, 2.38, (.86, 1.28, 1.66), -1, TQ, T, slabc='5d574d', edge='7a6856')


# ---------------------------------------------------------------------------------------------------------------- purple room
def purple(b):
    zf, x0, x1, y0, y1 = .30, -8.5, -4.42, 6.2, 8.7
    with b.ctx(room=PU):
        floor(b, x0, x1 + .14, y0, y1, zf, 'dirt', '4a473b', name='pu_floor', rel=.014, g=.2, thick=.5)
        with b.ctx(dens=36):
            F['pu_slab'] = b.face((-6.12, y1, 2.985), X, -Y, 1.70, y1 - y0, 'plaster', 'b7aaa6', rel=.010, shade=grime(.01, 0, var=.16, seed=9)); s = lines(y0, y1, .09); q = np.stack([s * 0, s, s * 0], 1); r1 = wob(q, .16, 3) * .022; r2 = wob(q, .1, 5) * .014
            b.patch(np.stack([np.stack([-6.13 + r1, y1 + y0 - s, 2.975 + r2], 1), np.stack([-6.145 - r1 * .5, y1 + y0 - s, 3.12 + 0 * s], 1), np.stack([-6.12 + r2, y1 + y0 - s, 3.26 + 0 * s], 1)]), 'brickr', (.7, .62, .56), dens=24)
            b.face((x0, y0, zf), Y, Z, y1 - y0, 2.4, 'paint', '435334', shade=grime(.6, .3, var=.12))
        F['lime'] = b.face((-7.18, 7.12, zf), Y, Z, y1 - 7.12, 1.96, 'paint', LIME, shade=grime(.4, .35, var=.10, seed=3), rel=.007, dens=48); b.face((-7.28, 7.12, zf), X, Z, .10, 1.96, 'paint', LIME); b.face((-7.28, y1, zf), -Y, Z, y1 - 7.12, 1.96, 'paint', '7f9a5a', dens=24); b.face((-7.28, 7.12, zf + 1.96), X, Y, .10, y1 - 7.12, 'paint', 'b9c080', dens=30); b.cbox((-7.28, 7.12, zf), (-7.18, y1, 2.2))
    wall(b, 'y', y1, 8.85, x0, x1, .1, 3.04, neg=side(PU, 'paint', PALE, z0=zf, n='pu_back', shade=streaks(1.2, .2, 5, grime(.5, .25, var=.10)))); b.cbox((x0 - .15, y0 - .2, -.4), (x0, y1 + .15, 3))
    with b.ctx(room='garden', dens=26): F['pu_out'] = b.face((x0 - .15, y1 + .15, -.5), -Y, Z, y1 - y0 + .35, 3.02, 'brickr', (.78, .66, .58), rel=.012, shade=streaks(1.0, .25, 41, grime(.8, .4, var=.14, seed=33))); b.face((-8.66, 5.998, -.4), X, Z, .17, 2.92, 'plaster', SHB); b.face((x0 - .12, y1 + .16, 2.4), -Y, Z, .17, .65, 'brickr', (.62, .56, .50))          # west gable towards the garden
    def soot(P):                                                                          # underside: smoke-dark sheets with pale streaks where rain has run along the ribs
        q = np.stack([0 * P[..., 0], P[..., 1], 0 * P[..., 0]], -1); k = np.clip(.62 + .85 * np.clip(wob(q, .085, 3), -.4, 1) + .22 * wob(P, .5, 4), .22, 1.7)[..., None]; return k * np.array([.86, .87, .83])
    for y, w, l, z, sk, uc in ((6.18, 1.80, 2.74, 2.45, 0, '4b473f'), (7.47, .84, 2.81, 2.408, .24, '6b6c62'), (8.14, .82, 2.74, 2.462, 0, '4b473f')): v_ = unit((-sk, 1, 0)); ribs(b, (-8.65, y, z), (1, sk, .14), v_, l, w, 'zinc', uc, 'zinc', 'a9a49a', PU, rows=9, mul=soot)          # the middle sheet lies askew under the two others and leaves a slit by the slab
    with b.ctx(room=PU, grp='vl'): zb = lambda x: 2.462 + .14 * (x + 8.65); b.bar((-8.48, 8.674, zb(-8.48) - .046), (-5.96, 8.674, zb(-5.96) - .046), .045, .062, 'oldwood', '2e2721', r=.003)
    with b.ctx(room=PU, grp='vl'):
        for x in (-6.22, -7.25, -8.3): b.box((x - .02, y0 - .02, 2.45 + .14 * (x + 8.65) - .110), (x + .02, y1 + .1, 2.45 + .14 * (x + 8.65) - .058), 'metalpaint', '2d2623', r=.002)
        with b.at((-5.88, y0, 1.80), a=180): board(b, .10, .12, 1, c='e4dfcf')
        b.tube([(-5.80, y0 + .010, 2.98), (-5.795, y0 + .010, 1.95), (-5.86, y0 + .012, 1.86)], .006, 'plastic', '4a3a5e', seg=6); b.tube([(-5.90, y0 + .02, 2.62), (-5.91, y0 + .035, 2.50), (-5.89, y0 + .03, 2.42)], [.010, .022, .012], 'cloth', '8f9a84', seg=7)


# ---------------------------------------------------------------------------------------------------------------- store
TR = lambda x: 3.87 - .507 * (x - 3.15)                   # tile roof height
YL, YP = 6.25, 6.40                                         # wall closing the lane: outer face, inner face


SQ = .836                                                   # the low part is shorter than it looks from inside: seen from the lane its end wall stops at x 8.3 and leaves the annex door in view


def squeeze(P, N):
    """draws the low part of the store together along x, with everything that stands in it"""
    k = P[:, 0] > 5.92; P, N = P.copy(), N.copy(); P[k, 0] = 5.92 + (P[k, 0] - 5.92) * SQ; N[k, 0] /= SQ; return P, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def store(b):
    with b.ctx(warpf=squeeze): store_(b)


def store_(b):
    zf = .34; gm = streaks(.7, .25, 17, grime(.6, .42, var=.10, seed=18)); st = lambda lo, hi, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - lo) / (hi - lo), 0, 1)); g0 = grime(.35, .22, var=.08, seed=18)
    def white(U, V, P):                                                                   # clean limewash with a band of mould that follows the ragged top, the end strip a warmer coat
        x, z = P[..., 0], P[..., 2]; d = 3.0 - .27 * (x - 3.3) - z; w = np.exp(-((d - .58 + .15 * st(4.3, 5.3, x)) / .18) ** 2 / 2) * st(3.75, 4.15, x) * (1 - st(5.22, 5.45, x)); q = np.clip(w * (.75 + .55 * wob(P, .17, 3) + .45 * wob(P, .07, 5)), 0, 1)[..., None]; e = st(5.27, 5.31, x)[..., None]; t = np.clip(.28 - d, 0, .28)[..., None] * 1.6
        return g0(U, V, P) * (1 - q * np.array([.62, .76, .86]) - t) * (1 - e + e * np.array([1.0, .90, .77]))
    ld = (4.55, 5.20, .30, 1.95); sw = (5.58, 6.04, 1.37, 1.95); dwn = (6.853, 7.714, 1.40, 1.90)
    with b.ctx(room=ST): floor(b, 3.3, 5.92, 4.12, 8.5, zf, 'dirt', '6b6058', name='st_floor', rel=.016, g=.22, thick=.5); floor(b, 5.92, 8.65, YP, 9.02, zf, 'dirt', '675c55', name='st_floor2', rel=.016, g=.22, thick=.5); floor(b, 5.80, 5.92, 8.5, 9.02, zf, 'dirt', '675c55', col=False)
    wall(b, 'x', 5.77, 5.92, 4.0, 5.45, -.1, 2.42, neg=side(ST, 'paint', STW, a0=4.12, z0=zf, n='st_xp', shade=gm, rel=.012), pos=side(LA, 'paint', 'e3dabd', n='ln_store', dens=40, shade=streaks(.8, .16, 2, grime(.7, .45, var=.09, seed=5)), rel=.010), holes=[hole(*ld, LA, 'paint', 'cfcfc6')])
    wall(b, 'x', 5.90, 6.05, 5.45, YP, -.1, 2.36, neg=side(ST, 'paint', STW, z0=zf, n='st_xp2', shade=gm, rel=.012), pos=side(LA, 'paint', 'e6e0ca', a1=YL, n='ln_store2', dens=40, shade=streaks(.8, .16, 2, grime(.7, .45, var=.09, seed=5)), rel=.010), holes=[hole(*sw, LA, 'paint', 'cfcfc6', sides='LRTB', solid=True)])
    with b.ctx(room=LA, dens=40): b.face((5.92, 5.45, -.1), X, Z, .13, 2.4, 'paint', 'd9dad2')
    with b.ctx(room=ST, dens=40): b.face((5.90, 5.45, zf), -X, Z, .13, 2.0, 'paint', STW)
    wall(b, 'y', YL, YP, 5.90, 8.72, -.1, 2.30, neg=side(LA, 'paint', 'd0e6e0', a0=6.05, a1=8.80, n='ln_d', dens=42, shade=streaks(.6, .12, 7, grime(.6, .30, var=.08, seed=7))), pos=side(ST, 'paint', STP, a0=5.90, a1=8.65, z0=zf, n='st_pink', shade=gm), holes=[hole(*dwn, LA, 'paint', 'dfe9e5', sides='LRTB', solid=True)])
    wall(b, 'x', 8.65, 8.80, YL, 9.16, -.1, 2.32, neg=side(ST, 'mud', STO, a0=YP, a1=9.02, z0=zf, n='st_or', shade=gm), pos=side(LA, 'paint', 'd6e6e2', a0=YL, a1=6.88, dens=30))
    wall(b, 'y', 8.5, 8.65, 3.3, 5.80, -.1, 2.28, neg=side(ST, 'paint', STW, z0=zf, n='st_back', shade=white, rel=.012, g=.09)); wall(b, 'y', 9.02, 9.16, 5.80, 8.65, -.1, 2.42, neg=side(ST, 'mud', STO, z0=zf, n='st_back2', shade=gm))
    with b.ctx(room=ST, dens=32): gable(b, (3.3, 8.5, 2.28), X, 2.5, lambda s: .72 - .27 * s + .035 * math.sin(s * 7) + .02 * math.sin(s * 17) + .012 * math.sin(s * 41), 'paint', STW, shade=white, rel=.010, n=57, rows=12); gable(b, (3.3, 8.60, 2.28), X, 2.5, lambda s: TR(3.3 + s) - 2.33, 'mud', '0f0b08', rel=.0, n=9, dens=14); b.face((5.80, 8.5, zf), Y, Z, .52, 2.02, 'mud', STW, dens=40)
    with b.ctx(room=ST, grp='vl'):
        for x, z, r_ in ((7.00, 2.01, .145), (7.57, 1.70, .135)):                             # two round vents open to the sky
            b.tube([(x, 9.012, z), (x, 9.006, z)], r_, 'plain', 'ffffff', seg=22, flag=2); t = np.linspace(0, 2 * np.pi, 23); b.tube(np.stack([x + (r_ + .006) * np.cos(t), 0 * t + 9.008, z + (r_ + .006) * np.sin(t)], 1), .011, 'mud', 'b59c87', seg=5, cap=False, closed=True)
        q = np.array([(5.925, .775), (5.955, .765), (5.985, .80), (5.975, .845), (5.99, .90), (5.96, .935), (5.935, .905), (5.94, .85)]); blob(b, [(x, YP + .006, z) for x, z in q], (0, 1, 0), 'plain', 'ffffff', flag=2)      # daylight through the foot of the pink wall
    # clay tile roof: the outside belongs to the roof. From inside every tile shows its own hollow back, dark at the head, with daylight creeping in under the foot
    n_ = math.hypot(1, .507); v = np.array([-1, 0, .507]) / n_; o = np.array([6.24, 3.35, TR(6.24) + .03]); du, dv = .225, .29; nu, nv = 25, 12
    with b.ctx(room='roof'): pantile(b, o, Y, v, nu, nv, du, dv, 'mossy', [(2.5, 2.3, 1.72), (2.3, 2.1, 1.5), (2.0, 1.7, 1.2), (2.65, 2.5, 2.0), (1.6, 1.25, .92), (2.45, 2.2, 1.6)], seed=4, miss=.004)
    with b.ctx(room=ST, grp='vl'):
        r = np.random.default_rng(8); nn = np.cross(Y, v); at_ = lambda s, t, d: o + np.asarray(s)[..., None] * Y + np.asarray(t)[..., None] * v - np.asarray(d)[..., None] * nn
        S, T_ = np.meshgrid(np.linspace(0, nu * du, 20), np.linspace(-.02, nv * dv, 12)); b.patch(at_(S, T_, 0 * S + .004), 'plain', '0b0908', flip=True)
        clay = s2l(np.array([.62, .54, .455])); gl = np.array([1.0, .80, .58])
        for j in range(nv):
            far = np.clip(1.15 - j / 9, .14, 1)
            for i in range(nu):
                hole_ = (i, j) == (15, 2); y0, y1 = i * du + r.normal(0, .004), (i + 1) * du - .003 + r.normal(0, .003); t0 = j * dv + .012 + r.normal(0, .005); tl = r.normal(0, .006); s, t = np.meshgrid(np.linspace(y0, y1, 5), np.array([0, .3, .65, 1])); q = (s - y0) / (y1 - y0) * 2 - 1; d = .026 + .010 * q ** 2 - .006 * (1 - t) + tl * q * .5
                k = r.uniform(.72, 1.18) * np.array([1, r.uniform(.93, 1.03), r.uniform(.86, 1.02)]); sh = np.interp(t, [0, .3, .65, 1], [.20, .11, .05, .02]) * (1 - .30 * np.abs(q) ** 3) * (.30 + .70 * far); b.patch(at_(s, t0 + t * (dv - .016), d), 'crackcon', None, flip=True, mul=clay * 2 * k * sh[..., None])
                g = np.clip(.10 + .11 * r.normal() + .16 * wob([[i * .4, j * 1.3, 0]], 1, 5)[0], .02, .7) * far; g = min(g * r.choice([1, 1, 1, 1, 1, 5.0]), 1.6); h = r.uniform(.40, .85); s, t = np.meshgrid(np.linspace(y0 + .002, y1 - .002, 4), np.minimum(np.array([0, .10, .25, .45, .62]) * h, .9)); q = (s - y0) / (y1 - y0) * 2 - 1; a_ = np.repeat(np.array([1, .75, .35, .10, 0])[:, None], 4, 1) * (1 - .35 * np.abs(q) ** 3); d = .026 + .010 * q ** 2 - .006 * (1 - t) + tl * q * .5 + .003
                b.patch(at_(s, t0 + t * (dv - .016), d), 'plain', None, flip=True, flag=2, grp='dc', mul=np.sqrt(gl * g * .030) * np.ones(s.shape + (3,)), alpha=a_[:, ::-1])
                if r.random() < .22 * far + .04: w0 = r.uniform(.02, .10); w1 = w0 + r.uniform(.03, .11); b.patch(at_(*np.meshgrid([y0 + w0, min(y0 + w1, y1)], [t0 - .012, t0 - .012 + r.uniform(.004, .012)]), np.full((2, 2), .024)), 'plain', None, flip=True, flag=2, mul=np.full((2, 2, 3), 1.0) * np.sqrt(gl) * r.uniform(.30, .85))        # a chink between two tiles
                s, t = np.array([[-1, 1], [-1, 1], [-1, 1], [-1, 1], [-1, 1]], float), np.repeat(np.array([-.040, -.013, 0, .013, .040])[:, None], 2, 1); w = np.array([.001, .015, .006, .015, .001])[:, None] * r.uniform(.85, 1.15); b.patch(at_((y0 + y1) / 2 + s * w + r.normal(0, .004), t0 + .155 + t, 0 * s + .031), 'plain', '070605', flip=True)
                if hole_:                                                                    # one tile is broken: open sky
                    c_ = at_(np.array(6.86 - 3.35), np.array((6.24 - 5.67) * n_), np.array(.034)); w = np.linspace(0, 2 * np.pi, 12)[:-1]; R_ = np.array([.052, .030, .046, .068, .040, .058, .036, .060, .043, .030, .055]); blob(b, c_ + (R_ * np.cos(w))[:, None] * Y + (R_ * np.sin(w) * 1.25)[:, None] * v, -nn, 'plain', 'ffffff', flag=2, mul=1.6)
        for j in range(nv + 1): p = o + v * (j * dv + .004) - nn * .054; b.bar(p, p + Y * (nu * du), .046, .026, 'oldwood', '15100c', up=nn)
        for i in range(10): y = 4.10 + i * .5; log(b, (6.20, y, TR(6.20) - .085), (3.2, y + .02, TR(3.2) - .085), .036, '1c1512', i + 60, seg=7)
        log(b, (5.86, 4.05, 2.37), (5.88, 8.98, 2.35), .07, '2a201a', 71); log(b, (5.92, 7.96, 2.24), (3.25, 8.26, 2.30), .062, '2c221b', 72); log(b, (5.70, 5.98, 2.27), (3.25, 5.18, 2.46), .066, '2c221b', 73); a_, e_ = np.array([5.70, 5.98, 2.27]), np.array([3.25, 5.18, 2.46]); log(b, a_ + (e_ - a_) * .30 + [.012, -.022, .020], a_ + (e_ - a_) * .86 + [.012, -.022, .020], .050, '8fa088', 73, k=.16)
        for i, y in enumerate(np.arange(4.12, 8.95, .076)):                                    # daylight in the waves of the tin sheet where it runs in under the tiles
            if r.random() < .46 and y > 6.0: w, h = r.uniform(.018, .034), r.uniform(.012, .030); b.patch(np.array([[(5.797, y + w, 2.462), (5.797, y - w, 2.462)], [(5.797, y + .004, 2.462 - h), (5.797, y - .004, 2.462 - h)]])[::-1], 'plain', 'ffffff', flag=2, mul=np.full((2, 2, 3), r.uniform(.22, .75)) * [1, .93, .82])
        for x, y, h in ((5.84, 7.96, 2.30), (5.62, 5.94, 2.24)): log(b, (x, y, zf - .05), (x, y, h), .045, '8a7760', int(x * y * 3), seg=9); b.cbox((x - .05, y - .05, 0), (x + .05, y + .05, 2.2))
        # whitewashed log over the window, black pole standing on it, purlins under the tin
        log(b, (5.30, 4.175, 2.02), (3.70, 4.175, 2.065), .064, '8b867a', 81, seg=12, k=.14); log(b, (4.36, 4.20, 2.07), (4.36, 4.205, 3.14), .028, '100d0b', 82, seg=8)
        for x in (6.60, 7.60, 8.50): z = 2.42 - .045 * (x - 5.8) - .032; b.bar((x, YP - .05, z), (x, 9.02, z), .035, .035, 'metalpaint', '2a2523')
    b.cbox((3.3, 8.5, 0), (5.80, 8.65, 3.6)); b.cbox((5.80, 9.02, 0), (8.65, 9.16, 3.6))
    ribs(b, (5.80, 6.27, 2.42), (1, 0, -.045), (0, 1, 0), 3.02, 2.91, 'zinc', '5b504a', 'zinc', '8b8378', ST, rows=5, mul=lambda P: np.repeat((.60 - .42 * np.sin((P[..., 1] - 5.98) / .076 * 2 * np.pi))[..., None], 3, -1))
    with b.ctx(room='roof'):                                                              # ridge: overlapping caps above the slit of daylight
        for i in range(19): y = 3.45 + i * .29; b.tube([(3.10, y, 3.925), (3.11, y + .335, 3.965)], [.105, .085], 'mossy', ((2.3, 1.95, 1.35), (2.1, 1.7, 1.15), (2.4, 2.1, 1.5))[i % 3], seg=8, grp='vl')
    ribs(b, (5.86, 6.10, 2.335), (1, 0, -.045), (0, .17, .085), 2.98, .19, 'zinc', '4f4640', 'zinc', '3a322d', 'roof', rows=3)                 # its edge droops over the wall
    with b.ctx(room=LA, grp='vl'):                                                           # what is left of the boards under the eave: rotten, broken off at the far end, splinters hanging
        q = np.random.default_rng(31); z_ = np.array([0, 0, 1.])
        def rotten(p0, p1, w, c, tl):
            p0, p1 = np.array(p0, float), np.array(p1, float); d = unit(p1 - p0); s = unit(np.cross(d, z_)); n = np.cross(s, d); up = n * math.cos(tl) + s * math.sin(tl); s = np.cross(d, up); m = .5 * (p0 + p1) + n * q.uniform(-.02, .03); b.bar(p0, m, w, .018, 'oldwood', c, up=up); b.bar(m, p1, w, .017, 'oldwood', c, up=up)
            cut = np.concatenate([[0], np.sort(q.uniform(.15, .85, int(q.integers(1, 4)))), [1]])                      # broken end: side by side, each strip its own length
            for a_, e_ in zip(cut[:-1], cut[1:]): o = s * ((a_ + e_) / 2 - .5) * w; l = q.uniform(.02, .30); b.bar(p1 + o - d * .02, p1 + o + d * l - z_ * l * q.uniform(0, .22), (e_ - a_) * w * q.uniform(.75, 1.0), .013, 'oldwood', c, up=up)
        for i in range(10):
            x = 5.98 + .078 * i; z0_ = 2.50 - .040 * i; rotten((x, 3.40, z0_ + q.normal(0, .012)), (x + q.normal(0, .035), 5.15 + .85 * q.random() ** .6, z0_ - .16 - .10 * q.random()), q.uniform(.12, .21), ('3a2a22', '4a382c', '2e221b', '594234', '43322a')[i % 5], q.normal(0, .32))
        for p0, p1, w, c, tl in (((6.30, 4.6, 2.24), (6.44, 5.98, 1.98), .15, '33261f', .5), ((6.58, 4.2, 2.16), (6.66, 5.72, 2.02), .17, '4b3829', -.3), ((6.12, 4.9, 2.22), (6.20, 6.10, 2.06), .13, '2c211b', .2)): rotten(p0, p1, w, c, tl)
        for x, y, z, l, w in ((6.40, 6.05, 1.99, .34, .060), (6.47, 6.10, 1.98, .24, .040), (6.24, 6.02, 2.05, .20, .05)): b.bar((x, y, z), (x + .03, y + .05, z - l * .6), w, .008, 'oldwood', '33271f', up=(0, 1, 0)); b.bar((x + .03, y + .05, z - l * .6), (x + .015, y + .06, z - l), w * .6, .007, 'oldwood', '33271f', up=(0, 1, 0))
    # lane door, small shuttered window, window of the low part
    with b.ctx(room=LA, grp='vl'):
        with b.at((5.90, ld[0], ld[2]), a=90): frame(b, .65, 1.65, t=.05, d=.09, c='5a4438')
        with b.at((6.03, sw[0], sw[2]), a=90): b.box((.02, .05, .0), (.44, .075, .58), 'oldwood', '46302a', r=.004); frame(b, .46, .58, t=.035, d=.05, c='6d6459', sill=True); b.bar((.10, .03, .03), (.36, .03, .54), .05, .012, 'oldwood', '3c2a24', up=(0, 1, 0))
        with b.at((dwn[0], YL + .04, dwn[2])): grille(b, .861, .50, 8, 4, .0055, c='6d5a4c'); frame(b, .861, .50, t=.045, d=.03, mat='paint', c='dfe9e4', y0=-.052); [b.box((x, .05 + dy, 0), (x + w_, .075 + dy, .50), 'plastic', 'cfd2cd', r=.003) for x, w_, dy in ((0, .03, 0), (.452, .040, 0), (.476, .034, .024), (.831, .03, .024))]; [b.box((0, .05, z), (.861, .10, z + .022), 'plastic', 'c3c7c2', r=.003) for z in (0, .478)]; pane(b, .0, .47, .02, .48, .062, c='4a5352', alpha=.44, rough=.25); pane(b, .48, .861, .02, .48, .086, c='4a5352', alpha=.44, rough=.25)
    with b.ctx(room=ST, grp='vl', warpf=None), b.at((dwn[0], YP + .02, dwn[2])):                 # rags hung behind the glass
        drape(b, -.01, .31, .19, .517, 'cloth', '9c3a58', folds=5, amp=.012, y=.052, seed=3, nz=9, hem=.010, flare=1.2); drape(b, .45, .70, -.02, .514, 'cloth', '4a433e', folds=4, amp=.013, y=.058, seed=4, nz=11, hem=.012, flare=1.15); drape(b, .10, .26, .02, .515, 'cloth', 'a99c86', folds=3, amp=.009, y=.090, seed=5, nz=10, hem=.012, flare=1.25); b.tube([(-.07, .050, .524), (.16, .053, .515), (.40, .055, .512), (.62, .056, .514), (.93, .050, .526)], .0028, 'cloth', '8d8577', seg=4)
    def leaf(b): [b.box((i * .138, 0, 0), (i * .138 + .136, .026, 1.58), 'oldwood', ('7b5650', '825c55', '755049', '7e5852')[i], r=.003, us=.7) for i in range(4)]; [b.box((0, -.022, z), (.55, 0, z + .08), 'oldwood', '6b4a45', r=.003) for z in (.2, .75, 1.32)]; latch(b, .46, .80, y=.026 + .012, L=.2, c='7d776b'); b.box((.02, .026, .92), (.10, .032, .96), 'steel', '7d776b', r=.001)
    door(b, 'd_lane', (5.80, ld[1] - .052, ld[2] + .01), -90, 0, -95, ST, .546, 1.58, leaf, t=.026, label='Lane door')
    with b.ctx(room=LA, dens=36): b.box((5.74, 4.5, -.1), (6.015, 5.25, .245), 'crackcon', '8d7e6d', r=.035, skip='zx'); b.cbox((5.74, 4.5, -.1), (6.015, 5.25, .245))


def build(b): shed(b); hall(b); cream(b); turquoise(b); purple(b); store(b)
