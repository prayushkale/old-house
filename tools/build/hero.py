"""Pages for one-of-a-kind surfaces: the gate and a few items rectified from the video, everything else painted.   hero.py HERO_DIR PHOTO_DIR   (~/.cache/old-house/hero ~/.cache/old-house/ph/video)"""
import json, math, os, sys
import cv2, numpy as np
from scipy.ndimage import gaussian_filter
out, ph = sys.argv[1:3]; s2l = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); rects = {}; pages = {}
r = np.random.default_rng(4)


def fbm(h, w, s, seed, o=4):
    q = np.random.default_rng(seed); a = np.zeros((h, w)); k = 1.0
    for _ in range(o): g = gaussian_filter(q.normal(size=(h, w)), s, mode='wrap'); a += k * g / g.std(); s = max(s / 2.1, .6); k *= .55
    return a / a.std()


def canvas(w, h, c, var=.03, seed=1): return np.ones((h, w, 3), np.float32) * np.array(c, np.float32) * (1 + var * fbm(h, w, w / 9, seed))[..., None].astype(np.float32)
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def rect(im, x0, y0, x1, y1, c, a=1.0): im[int(y0):int(y1), int(x0):int(x1)] = im[int(y0):int(y1), int(x0):int(x1)] * (1 - a) + np.array(c, np.float32) * a
def poly(im, P, c, a=1.0): m = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(m, [np.round(np.array(P) * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); im[:] = im * (1 - m[..., None] * a) + np.array(c, np.float32) * m[..., None] * a
def ell(im, x, y, a, b, c, ang=0, al=1.0): m = np.zeros(im.shape[:2], np.float32); cv2.ellipse(m, (int(x * 16), int(y * 16)), (int(a * 16), int(b * 16)), ang, 0, 360, 1.0, -1, cv2.LINE_AA, 4); im[:] = im * (1 - m[..., None] * al) + np.array(c, np.float32) * m[..., None] * al
def line(im, p, q, c, w=1, a=1.0): m = np.zeros(im.shape[:2], np.float32); cv2.line(m, tuple(int(v) for v in p), tuple(int(v) for v in q), 1.0, int(w), cv2.LINE_AA); im[:] = im * (1 - m[..., None] * a) + np.array(c, np.float32) * m[..., None] * a
def text(im, s, x, y, h, c, t=1): m = np.zeros(im.shape[:2], np.uint8); cv2.putText(m, s, (int(x), int(y)), cv2.FONT_HERSHEY_DUPLEX, h, 255, t, cv2.LINE_AA); m = m[..., None] / 255.; im[:] = im * (1 - m) + np.array(c, np.float32) * m
def scribble(im, x0, y0, x1, y1, c, lh=7, a=.8, seed=0):
    q = np.random.default_rng(seed); y = y0
    while y < y1 - 2:
        x = x0
        while x < x1 - 4: w = q.integers(4, 18); rect(im, x, y, min(x + w, x1), y + max(1, lh * .38), c, a); x += w + 3
        y += lh


def put(page, name, im, x, y, w, h):
    for k, r in rects.items():      # two prints on the same spot would show through each other
        if r['page'] == page and x < r['uv'][2] * 1024 and r['uv'][0] * 1024 < x + w and y < r['uv'][3] * 1024 and r['uv'][1] * 1024 < y + h: raise ValueError(f'{name} covers {k} on {page}')
    P = pages.setdefault(page, np.full((1024, 1024, 3), .5, np.float32)); q = cv2.resize(np.clip(im, 0, 1).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); P[y:y + h, x:x + w] = q; rects[name] = dict(page=page, uv=[(x + 1.5) / 1024, (y + 1.5) / 1024, (x + w - 1.5) / 1024, (y + h - 1.5) / 1024])


def warp(f, q, w, h): im = cv2.imread(f)[..., ::-1].astype(np.float32) / 255; return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([(0, 0), (w, 0), (w, h), (0, h)])), (w, h), flags=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ gate, from the video
def gate():
    if not os.path.exists(ph + '/hr/gate.png'): pages['h_gate'] = cv2.imread(out + '/alb/h_gate.png')[..., ::-1].astype(np.float32) / 255; rects['gate'] = dict(page='h_gate', uv=[0.0, 0.0, 1, 1]); return      # the rectified photo is only needed once
    g = cv2.imread(ph + '/hr/gate.png')[..., ::-1].astype(np.float32) / 255; g = g[4:1052, 4:974]; H, W = g.shape[:2]; X, Y = np.meshgrid(np.arange(W), np.arange(H)); lin = s2l(g)
    # sunlit patch: even it out against the shaded paint beside it
    top = np.interp(X, [560, 700, 970], [408, 384, 378]); bot = np.interp(X, [560, 970], [520, 536]); m = np.clip((Y - top) / 14, 0, 1) * np.clip((bot - Y) / 10, 0, 1) * np.clip((X - 590) / 130, 0, 1); lin = lin / (1 + m[..., None] * np.array([1.25, 1.02, .78])); lum = lin @ np.array([.21, .72, .07])
    # overall fall-off of the light under the canopy
    lo = cv2.GaussianBlur(lum.astype(np.float32), (0, 0), 170); lin = lin * (np.median(lo) / lo)[..., None] ** .55
    im = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-9) ** (1 / 2.4) - .055)
    # plant in the lower left corner: patch with the mirrored foot of the leaf
    y0, x1 = 870, 215; src = im[y0:, 200:200 + x1][:, ::-1].copy(); mk = np.clip((x1 - 24 - X[y0:, :x1]) / 22., 0, 1) * np.clip((Y[y0:, :x1] - y0 - 6) / 22., 0, 1); im[y0:, :x1] = im[y0:, :x1] * (1 - mk[..., None]) + src * mk[..., None]
    im = np.clip(im, 0, 1); hi = im - cv2.GaussianBlur(im, (0, 0), 1.6); im = im + hi * .55; pages['h_gate'] = cv2.resize(np.clip(im * .98, 0, 1), (1024, 1024), interpolation=cv2.INTER_LINEAR); rects['gate'] = dict(page='h_gate', uv=[.0, .0, 1, 1])


# ------------------------------------------------------------------ panes of the two front windows, from the video
def windows():
    """blue-grey paint flaking off the bedroom panes, years of dust and a drilled sheet in the kitchen window"""
    pg = 'h_win'
    if not os.path.exists(ph + '/hr/win_b99.png'):
        pages[pg] = cv2.imread(out + f'/alb/{pg}.png')[..., ::-1].astype(np.float32) / 255; rects.update({k: r for k, r in json.load(open(out + '/rects.json')).items() if r['page'] == pg}); return
    l2s = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055); rd = lambda n: cv2.imread(f'{ph}/hr/win_{n}.png')[..., ::-1].astype(np.float32) / 255; w, h = 228, 214; S = (2, 236); R = (442, 222, 2)
    def cut(im, x0, x1, y0, y1, w=w, h=h): return cv2.resize(im[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_CUBIC)
    def fin(im, k, dark, hi=.6): l = np.clip(s2l(np.clip(im, 0, 1)) * k - dark, .010, .75); q = l2s(l).astype(np.float32); return np.clip(q + (q - cv2.GaussianBlur(q, (0, 0), 1.3)) * hi, 0, 1)
    b99, b98, b96 = (cv2.bilateralFilter(rd(n_), 5, .05, 1.6) for n_ in ('b99', 'b98', 'b96')); K, D = np.array([2.22, 2.10, 2.06]), np.array([.018, .019, .021]); yy, xx = np.mgrid[:h, :w].astype(np.float32); u, v = xx / w, yy / h; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    low = cut(b99, 101, 393, 348, 622); alt = cut(b98, 103, 403, 349, 624); mid = cut(b96, 126, 426, 54, 328); m = sm(.28, .46, v)[..., None]; mid = mid * (1 - m) + cut(b98, 103, 403, 62, 328) * m
    base = np.array([.150, .155, .170], np.float32) * (1 + .10 * fbm(h, w, 60, 3) + .05 * fbm(h, w, 12, 4))[..., None]; grit = lambda s, n, c, a: [ell(im, *np.random.default_rng(s * 97 + i).uniform((4, 4), (w - 4, h - 4)), *np.random.default_rng(s * 31 + i).uniform(.5, 1.5, 2), c, 0, a) for i in range(n)]
    put(pg, 'wb00', fin(low, K, D), S[0], R[0], w, h); put(pg, 'wb01', fin(mid, K, D), S[0], R[1], w, h)
    im = base * 1.02; q = np.clip(1 - np.hypot((u - .30) / .62, (v - 1.02) / .62), 0, 1) ** .6; im = im * (1 - .10 * q[..., None]); q = np.exp(-((np.hypot(u - .15, (v - 1.0) * .8) - .60) / .035) ** 2) * (u > .3) * np.clip(1.2 - np.abs(fbm(h, w, 14, 9)) * .8, 0, 1); im = im + q[..., None] * np.array([.10, .085, .09]); grit(5, 14, (.27, .28, .30), .3); put(pg, 'wb02', fin(im, K, D, .2), S[0], R[2], w, h)
    im = cv2.remap(alt, ((1 - u ** 1.12) * (w - 1)).astype(np.float32), np.clip(8 + yy * .955 + 2.5 * fbm(h, w, 70, 11), 0, h - 1).astype(np.float32), cv2.INTER_CUBIC); d = np.array([.155, .165, .180]) * (1 + .12 * fbm(h, w, 24, 12)[..., None]); q = (sm(.46, .54, sm(.50, .92, u + .10 * np.sin(v * 5)) + .10 * fbm(h, w, 16, 13) + .13 * fbm(h, w, 4, 14) + .07 * fbm(h, w * 6, 9, 16)[:, ::6]) * (1 - .8 * sm(.90, .97, v)))[..., None]; put(pg, 'wb10', fin(im * (1 - q) + d * q, K, D), S[1], R[0], w, h)      # the right casement: seen only from afar, much like the left one the other way round
    im = base[::-1] * 1.03; c = cut(b98, 205, 325, 170, 328, 62, 76); y0, x0 = h - 76, 14; a = np.clip(np.minimum.reduce([np.broadcast_to(np.arange(62) / 14, (76, 62)), np.broadcast_to((61 - np.arange(62)) / 14, (76, 62)), np.broadcast_to(np.arange(76)[:, None] / 18, (76, 62))]), 0, 1)[..., None] * .7; im[y0:, x0:x0 + 62] = im[y0:, x0:x0 + 62] * (1 - a) + c * a; [line(im, (x, 24 + dy), (x + .6, 40 + dy), (.62, .64, .66), 2, .7) for x, dy in ((68, 0), (76, 2), (77, 8), (206, -4), (207, 6))]; grit(7, 16, (.27, .29, .31), .3); put(pg, 'wb11', fin(im, K, D, .3), S[1], R[1], w, h)
    im = base[:, ::-1] * .98; q = np.clip(np.exp(-((u - .80) / .09) ** 2 - ((v - .20) / .17) ** 2) * (.7 + .8 * fbm(h * 1, w * 5, 14, 15)[:, ::5]), 0, 1)[..., None]; im = im * (1 - q * .34) + np.array([.40, .42, .43]) * q * .34; grit(9, 14, (.27, .28, .30), .3); put(pg, 'wb12', fin(im, K, D, .3), S[1], R[2], w, h)
    im = cut(b96, 132, 432, 625, 642, w, 14); put(pg, 'wbrail', fin(im, K, 0 * D), 2, 662, w, 14)
    k = rd('k198'); m = np.zeros(k.shape[:2], np.uint8); cv2.polylines(m, [np.int32([(0, 532), (50, 522), (130, 502), (210, 480), (300, 448), (370, 425), (430, 405), (500, 390), (560, 378), (650, 356), (720, 346), (800, 343), (905, 346), (960, 336)])], False, 255, 9); k = cv2.inpaint((np.clip(k, 0, 1) * 255).astype(np.uint8), m, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255      # the slack cable in front of the window is a real one here
    K, D = np.array([1.90, 1.86, 1.80]), np.array([.030, .030, .033]); kw, kh = 264, 200; n = 0; X_, Y_ = (476, 750), [2 + 204 * i for i in range(5)]; q = fbm(kh, kw, 5, 21) * .5 + fbm(kh, kw, 2.2, 22) * .5
    for i, (x0, x1) in enumerate(((101, 338), (380, 620), (650, 907))):
        for j, (y0, y1) in enumerate(((484, 655), (284, 460), (68, 260))):
            if (i, j) == (2, 0): im = warp(ph + '/hr/win_k198.png', [(654, 487), (905, 495), (902, 665), (650, 655)], kw, kh) * np.array([.90, .92, .93]); fx, fy = kw / 252, kh / 170
            else: im = cut(k, x0, x1, y0, y1, kw, kh); im = im * (1 + .055 * q[..., None])
            if (i, j) == (2, 0):
                for a, e in ((26, 48), (134, 155)): x_, X1, y_, Y1 = 108 * fx, 155 * fx, a * fy, e * fy; rect(im, x_, y_, X1, Y1, (.52, .48, .46), .25); line(im, (x_, y_), (X1, y_), (.22, .19, .18), 2, .8); line(im, (x_, y_), (x_, Y1), (.26, .23, .22), 2, .7); line(im, (x_, Y1), (X1, Y1), (.66, .62, .60), 2, .6)
                ell(im, 134 * fx, 88 * fy, 9.5, 9.5, (.05, .05, .05)); line(im, (22, 14), (112 * fx, 142 * fy), (.38, .33, .31), 2, .45); line(im, (160 * fx, 146 * fy), (246 * fx, 16 * fy), (.36, .31, .29), 2, .5)
            put(pg, f'wk{i}{j}', fin(im, K * (1.12 if (i, j) == (2, 0) else 1), D * (0 if (i, j) == (2, 0) else 1), .7), X_[n % 2], Y_[n // 2], kw, kh); n += 1
    put(pg, 'wkrail', fin(cut(k, 100, 640, 662, 690, 460, 22), K, 0 * D), 2, 682, 460, 22)


# ------------------------------------------------------------------ framed and printed things
def items():
    P = 'h_items'
    q = warp(ph + '/mainr/f_0187.jpg', [(513, 368), (678, 393), (660, 543), (503, 518)], 320, 270); put(P, 'gauge', np.clip(q * 1.15, 0, 1), 0, 0, 320, 256)
    q = warp(ph + '/mainr/f_0384.jpg', [(434, 1118), (782, 1112), (795, 1384), (430, 1408)], 384, 300); hi = q - cv2.GaussianBlur(q, (0, 0), 5); put(P, 'battle', np.clip((q + hi * .9 - .5) * 1.25 + .5, 0, 1), 328, 0, 340, 256)
    q = warp(ph + '/mainr/f_0118.jpg', [(484, 1121), (571, 1126), (566, 1246), (487, 1243)], 200, 280); hi = q - cv2.GaussianBlur(q, (0, 0), 4); put(P, 'deity', np.clip(q + hi, 0, 1), 676, 0, 180, 256)
    # weathered film poster, no faces
    im = canvas(256, 320, (.10, .10, .10), .3, 3); n = fbm(320, 256, 26, 5); a = np.clip(n * .9, 0, 1)[..., None]; im = im * (1 - a) + np.array([.78, .38, .12]) * a; a = np.clip(fbm(320, 256, 40, 8) - .6, 0, 1)[..., None]; im = im * (1 - a) + np.array([.72, .78, .60]) * a; rect(im, 0, 0, 256, 34, (.74, .78, .66), .8); text(im, 'RAJA', 60, 292, 1.6, (.85, .75, .30), 3); a = np.clip(fbm(320, 256, 9, 9) - 1.5, 0, 1)[..., None]; im = im * (1 - a) + .75 * a; put(P, 'poster', im, 864, 0, 160, 200)

    def clock(face, ring, scal=False, bg=(.88, .86, .80)):
        im = np.ones((256, 256, 3), np.float32) * np.array(bg, np.float32)
        if scal: [ell(im, 128 + 108 * math.cos(t), 128 + 108 * math.sin(t), 15, 15, ring) for t in np.linspace(0, 6.283, 25)[:-1]]
        ell(im, 128, 128, 112, 112, ring); ell(im, 128, 128, 94, 94, face); [line(im, (128 + 78 * math.sin(k * math.pi / 30), 128 - 78 * math.cos(k * math.pi / 30)), (128 + 86 * math.sin(k * math.pi / 30), 128 - 86 * math.cos(k * math.pi / 30)), (.2, .2, .2), 1 if k % 5 else 3) for k in range(60)]
        for k in range(1, 13): t = k * math.pi / 6; s = str(k); text(im, s, 128 + 62 * math.sin(t) - 7 * len(s), 128 - 62 * math.cos(t) + 8, .62, (.12, .12, .14), 1)
        for t, L, w in ((10.93 * math.pi / 6, 44, 5), (55.5 * math.pi / 30, 66, 3), (22 * math.pi / 30, 72, 1)): line(im, (128 - 10 * math.sin(t), 128 + 10 * math.cos(t)), (128 + L * math.sin(t), 128 - L * math.cos(t)), (.08, .08, .1) if w > 1 else (.75, .1, .1), w)
        ell(im, 128, 128, 6, 6, (.1, .1, .1)); text(im, 'QUARTZ', 100, 168, .36, (.3, .3, .3)); return im
    put(P, 'clockA', clock((.95, .94, .90), (.90, .89, .84)), 0, 264, 160, 160); put(P, 'clockB', clock((.86, .85, .80), (.34, .33, .35), True, (.87, .85, .79)), 168, 264, 160, 160)
    # calendar with a picture on top
    im = canvas(200, 280, (.93, .92, .88)); rect(im, 0, 0, 200, 22, (.70, .12, .14)); im[24:120] = np.linspace(0, 1, 96)[:, None, None] * np.array([.90, .58, .22]) + (1 - np.linspace(0, 1, 96))[:, None, None] * np.array([.34, .55, .80]); ell(im, 100, 88, 24, 24, (.98, .86, .4)); poly(im, [(0, 120), (0, 96), (50, 74), (90, 98), (140, 68), (200, 100), (200, 120)], (.20, .36, .22)); rect(im, 8, 124, 192, 146, (.75, .16, .16)); text(im, 'DECEMBER', 34, 141, .55, (.97, .95, .9))
    for i in range(35):
        if 2 <= i < 33: text(im, str(i - 1), 14 + (i % 7) * 26, 172 + (i // 7) * 23, .40, (.75, .12, .12) if i % 7 == 0 else (.12, .12, .16))
    put(P, 'calendar', im, 336, 264, 180, 250)
    # sunset painting
    im = np.zeros((220, 300, 3), np.float32); y = np.linspace(0, 1, 220)[:, None, None]; im[:] = np.where(y < .55, (1 - y / .55) * np.array([.86, .30, .10]) + y / .55 * np.array([.98, .78, .30]), (.45 - .3 * (y - .55)) * np.array([1.4, .62, .25])); ell(im, 190, 112, 22, 22, (1, .93, .62)); poly(im, [(0, 122), (0, 96), (40, 88), (90, 104), (130, 118), (300, 121), (300, 124), (0, 126)], (.22, .10, .08)); [line(im, (190 - w, yy), (190 + w, yy), (.98, .78, .36), 2, .7) for yy, w in ((130, 26), (138, 18), (147, 24), (158, 14), (170, 20), (184, 12))]
    for x, h_, k in ((46, 120, -1), (70, 96, 1)):
        line(im, (x, 214), (x + 8 * k, 214 - h_), (.10, .05, .04), 5); [line(im, (x + 8 * k, 214 - h_), (x + 8 * k + 34 * math.cos(t), 214 - h_ + 22 * math.sin(t) + 8), (.10, .05, .04), 4) for t in np.linspace(math.pi, 2 * math.pi, 7)]
    poly(im, [(140, 178), (206, 178), (196, 190), (150, 190)], (.10, .05, .04)); line(im, (172, 178), (172, 140), (.10, .05, .04), 2); poly(im, [(174, 142), (196, 174), (174, 174)], (.35, .15, .08)); put(P, 'sunset', im, 524, 264, 300, 220)
    # small framed print, notes, meter face
    w, h = 480, 640; im = canvas(w, h, (.30, .42, .44), .10, 51); yy, xx = np.mgrid[:h, :w].astype(np.float32); m = np.exp(-(np.hypot(xx - 240, (yy - 235) * .92) / 190) ** 2)[..., None]; im = im * (1 - m) + np.array([.95, .74, .40]) * m                              # devotional print, faded behind its glass
    ang = np.arctan2(yy - 225, xx - 240); m = (np.clip(np.cos(ang * 22), 0, 1) * np.clip((np.hypot(xx - 240, yy - 225) - 100) / 40, 0, 1) * np.exp(-(np.hypot(xx - 240, yy - 225) / 230) ** 2) * .35)[..., None]; im = im * (1 - m) + np.array([1, .90, .62]) * m
    ell(im, 240, 222, 96, 96, (.80, .42, .16)); ell(im, 240, 222, 88, 88, (.97, .76, .36)); ell(im, 240, 222, 62, 62, (.99, .88, .58), al=.7)
    [ell(im, 240 + k * 44, 566 - 5 * (k * k) * .5, 26, 46, (.86 - .04 * abs(k), .50, .56), ang=k * 9) for k in (-4, 4, -3, 3, -2, 2, -1, 1, 0)]; ell(im, 240, 590, 205, 34, (.62, .30, .36))
    ell(im, 240, 520, 158, 48, (.66, .20, .13)); poly(im, [(150, 520), (158, 400), (186, 330), (222, 306), (258, 306), (294, 330), (322, 400), (330, 520)], (.72, .22, .14)); [line(im, (240 + s * 20, 330), (240 + s * x_, 520), (.52, .13, .10), 7, .55) for s in (-1, 1) for x_ in (36, 66, 92)]
    [(line(im, (240 + s * 74, 352), (240 + s * 104, 440), (.72, .48, .34), 32), line(im, (240 + s * 104, 440), (240 + s * 40, 486), (.72, .48, .34), 28)) for s in (-1, 1)]; ell(im, 240, 300, 24, 26, (.70, .47, .33)); ell(im, 240, 226, 52, 60, (.24, .17, .13)); ell(im, 240, 238, 41, 52, (.76, .53, .38)); ell(im, 240, 250, 32, 34, (.81, .59, .43), al=.6); [ell(im, 240 + s * 16, 232, 8, 3.4, (.44, .28, .20), al=.75) for s in (-1, 1)]; ell(im, 240, 262, 9, 3, (.62, .26, .22), al=.8)
    poly(im, [(196, 192), (204, 146), (222, 152), (240, 104), (258, 152), (276, 146), (284, 192)], (.86, .64, .22)); [ell(im, x_, y_, 6, 6, (.72, .16, .14)) for x_, y_ in ((240, 128), (214, 164), (266, 164))]
    [ell(im, 240 + 66 * math.sin(t_) * (1 + .1 * math.cos(t_)), 330 + 116 * (1 - math.cos(t_)) * .62, 13, 12, ((.95, .60, .16), (.95, .90, .78))[k % 2]) for k, t_ in enumerate(np.linspace(-2.4, 2.4, 29))]; im = gaussian_filter(im, (4.5, 4.5, 0)); g_ = im.mean(2, keepdims=True); im = (im * .80 + g_ * .20) * .86 + np.array([.74, .66, .50]) * .14; im = im * (1 + .05 * fbm(h, w, 22, 52))[..., None]
    k = np.clip(np.minimum.reduce([xx - 34, 446 - xx, yy - 38, 602 - yy]) / 3, 0, 1)[..., None]; im = im * k + np.array([.78, .70, .49]) * (1 - k); k = np.clip(np.minimum.reduce([xx - 16, 464 - xx, yy - 16, 624 - yy]) / 3, 0, 1)[..., None]; im = im * k + np.array([.15, .09, .07]) * (1 - k); put(P, 'print1', im.astype(np.float32), 832, 264, 120, 160)
    im = canvas(120, 170, (.94, .93, .88)); scribble(im, 12, 16, 108, 150, (.25, .27, .42), 9, .7, 3); line(im, (0, 90), (120, 84), (.82, .81, .76), 2); put(P, 'paper1', im, 832, 432, 96, 86)
    # tin labels, cartons, sacks
    L = [('TEA', (.80, .16, .14), (.98, .86, .3)), ('MASALA', (.90, .62, .12), (.55, .08, .08)), ('SALT', (.16, .34, .66), (.95, .95, .95)), ('GHEE', (.94, .82, .28), (.12, .36, .16)), ('ATTA', (.90, .86, .74), (.62, .15, .10)), ('SOAP', (.20, .55, .40), (.98, .96, .9)), ('SUGAR', (.96, .95, .92), (.75, .12, .3)), ('OIL', (.95, .72, .12), (.12, .3, .12))]
    for i, (t, c, k) in enumerate(L):
        im = canvas(200, 150, c, .05, 20 + i); rect(im, 0, 18, 200, 30, k); rect(im, 0, 122, 200, 134, k); ell(im, 100, 76, 72, 36, (.97, .95, .88)); text(im, t, 100 - 13.5 * len(t), 86, .95, k, 2); a = np.clip(fbm(150, 200, 14, 40 + i) - 1.0, 0, 1)[..., None] * .5; put(P, f'label{i}', im * (1 - a) + .35 * a, 188 + (i % 4) * 158, 520 + (i // 4) * 124, 152, 118)
    im = canvas(320, 220, (.80, .10, .12), .06, 31); rect(im, 0, 0, 320, 14, (.95, .95, .92)); rect(im, 20, 60, 190, 150, (.96, .95, .92)); text(im, 'SHOES', 34, 118, 1.3, (.75, .1, .1), 3); scribble(im, 210, 64, 300, 150, (.95, .9, .9), 11, .8, 4); put(P, 'shoebox', im, 188, 772, 210, 144)
    im = canvas(320, 220, (.62, .47, .31), .07, 6); line(im, (0, 110), (320, 110), (.50, .37, .24), 3); rect(im, 0, 98, 320, 124, (.72, .62, .45), .6); text(im, 'THIS SIDE UP', 40, 60, .9, (.28, .18, .12), 2); poly(im, [(270, 40), (286, 66), (254, 66)], (.28, .18, .12)); rect(im, 264, 66, 276, 90, (.28, .18, .12)); put(P, 'carton', im, 624, 772, 210, 144)
    # row of book spines, heap of papers
    im = canvas(400, 128, (.12, .10, .09)); x = 0; q = np.random.default_rng(8)
    while x < 396:
        w = int(q.integers(9, 26)); c = np.array([(.52, .16, .14), (.18, .28, .44), (.80, .76, .66), (.22, .36, .24), (.66, .50, .24), (.30, .20, .16), (.75, .72, .70), (.42, .22, .36)][q.integers(8)]) * q.uniform(.7, 1.15); h_ = int(q.integers(0, 26)); rect(im, x, h_, x + w - 1, 128, c); rect(im, x, h_, x + 2, 128, c * .6); rect(im, x + w * .3, h_ + 14, x + w * .7, h_ + 14 + q.integers(20, 60), np.clip(c * 1.9 + .1, 0, 1), .8); x += w
    put(P, 'books', im, 188, 924, 400, 100); im = canvas(300, 200, (.90, .88, .82)); 
    for i in range(16): a = q.uniform(-.6, .6); cx, cy = q.uniform(30, 270), q.uniform(20, 180); c, s = math.cos(a), math.sin(a); poly(im, [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-60, -42), (60, -42), (60, 42), (-60, 42))], np.array([(.94, .93, .89), (.86, .84, .78), (.80, .82, .86), (.88, .78, .60), (.95, .95, .95)][q.integers(5)])); [line(im, (cx + c * u1 - s * v, cy + s * u1 + c * v), (cx + c * u2 - s * v, cy + s * u2 + c * v), (.4, .4, .45), 1, .6) for v in range(-32, 36, 9) for u1, u2 in ((-50, q.uniform(0, 50)),)]
    # speckled frame print, sticker sheet


def store_prints():
    """store room: woven sack with a magenta field, gift carton with red ribbons, shoe box, green multipack; none of them carries a brand"""
    P = 'h_items'; w = h = 360; im = canvas(w, h, (.70, .60, .55), .06, 9); poly(im, [(106, 56), (200, 290), (360, 256), (360, 34)], (.55, .10, .31)); poly(im, [(300, 128), (360, 118), (360, 188), (308, 198)], (.74, .66, .58)); yy, xx = np.mgrid[:h, :w].astype(np.float32)
    im *= (1 - .20 * np.clip(np.sin(xx * 2 * np.pi / 5.2) * 1.6, 0, 1) - .24 * np.clip(np.sin(yy * 2 * np.pi / 6.4) * 1.6, 0, 1))[..., None]; im *= (1 - .16 * np.clip(fbm(h, w, 40, 13), 0, 2))[..., None]; im = canvas(180, 180, (.84, .47, .55), .08, 41)                                   # rose and crimson checks of a quilt, 3 mm to the pixel
    for v in (0, 1):
        for x0, w_, c_, a_ in ((14, 30, (.68, .15, .25), .92), (52, 12, (.93, .78, .79), .85), (70, 22, (.92, .70, .73), .7), (104, 32, (.66, .13, .23), .92), (142, 10, (.95, .84, .84), .85), (158, 16, (.74, .22, .32), .8)): rect(im, *((x0, 0, x0 + w_, 180) if v == 0 else (0, x0, 180, x0 + w_)), c_, a_ * (1 if v == 0 else .48))
    put(P, 'quilt', im * (1 + .06 * fbm(180, 180, 6, 5))[..., None], 842, 520, 180, 180)
    w, h = 320, 220; im = canvas(w, h, (.90, .885, .80), .03, 14); yy, xx = np.mgrid[:h, :w].astype(np.float32); f = fbm(h, w, 14, 15); m = np.clip((.46 - .25 * xx / w - yy / h) * 9 + .5 * f, 0, 1)[..., None]; k_ = np.clip(yy / h * 2.4, 0, 1)[..., None]; im = im * (1 - m) + (np.array([.72, .36, .08]) * (1 - k_) + np.array([.93, .78, .28]) * k_) * m
    d = np.hypot(xx - 236, (yy - 78) * 1.05) / 92 + .05 * f; a = np.arctan2(yy - 78, xx - 236); im = np.where((d < 1.10)[..., None] & (np.sin(a - .3) > .1)[..., None], np.array([.16, .52, .76]), im); m = np.clip((1 - d) * 14, 0, 1)[..., None]; k_ = np.clip(d * 1.5 - .2 + .25 * f, 0, 1)[..., None]; im = im * (1 - m) + (np.array([.80, .36, .22]) * (1 - k_) + np.array([.66, .13, .42]) * k_) * m; im = im.astype(np.float32)
    for x0 in (74, 196): poly(im, [(x0 + 22, 0), (x0 + 56, 0), (x0 + 30, h), (x0 - 4, h)], (.78, .06, .10)); [ell(im, x0 + 38 - 26 * t, h * t, 7, 6, (.93, .80, .78), 0, .8) for t in (.18, .5, .82)]
    im *= (1 - .10 * np.clip(fbm(h, w, 30, 16), 0, 2))[..., None]; put(P, 'gift', im, 406, 772, 210, 144)
    im = canvas(476, 200, (.74, .085, .11), .05, 17); rect(im, 44, 26, 178, 142, (.90, .89, .84)); scribble(im, 54, 36, 168, 92, (.25, .25, .27), 11, .8, 5); rect(im, 58, 100, 120, 134, (.35, .35, .36), .7); text(im, 'Shoes', 200, 168, 2.0, (.95, .93, .90), 5); text(im, 'SIZE 8', 352, 74, .9, (.95, .93, .90), 2); put(P, 'redbox', im, 596, 924, 238, 100)
    im = canvas(180, 250, (.36, .63, .13), .08, 18); q = np.random.default_rng(6); rect(im, 0, 0, 180, 8, (.88, .88, .82)); ell(im, 92, 34, 52, 17, (.94, .93, .90)); text(im, 'SOAP', 58, 42, .85, (.78, .10, .12), 2)
    for y0 in (62, 124, 186): rect(im, 0, y0, 180, y0 + 3, (.20, .40, .08), .8); rect(im, 18, y0 + 14, 82, y0 + 44, (.60, .78, .22)); scribble(im, 24, y0 + 20, 76, y0 + 42, (.93, .90, .30), 9, .9, y0); ell(im, 128, y0 + 30, 19, 16, (.86, .62, .40)); ell(im, 128, y0 + 22, 19, 9, (.22, .14, .10)); [ell(im, q.uniform(8, 172), y0 + q.uniform(6, 54), 3, 3, (.94, .88, .30)) for _ in range(5)]
    put(P, 'greenpack', im, 842, 772, 180, 250)

# ------------------------------------------------------------------ cloth


def weave(im, k=.05, p=2.0): h, w = im.shape[:2]; y, x = np.mgrid[:h, :w]; return im * (1 + k * np.sin(x * math.pi / p) * np.sin(y * math.pi / p) + .03 * fbm(h, w, 40, 3))[..., None].astype(np.float32)


def fabrics():
    P = 'h_fabric'; q = np.random.default_rng(6)
    # bed sheet, one quarter (right and top edge = middle of the bed, cloth() mirrors it): pink, posies of a maroon and a tan rose, rhombus of five lines
    w, h = 880, 1224; im = canvas(w, h, (.84, .575, .545), .05, 2); a = np.clip(fbm(h, w, 26, 4) * .5, 0, 1)[..., None]; im = im * (1 - a * .5) + np.array([.91, .70, .655]) * a * .5; a = np.clip(-fbm(h, w, 60, 9) * .5 - .1, 0, 1)[..., None]; im = im * (1 - a * .4) + np.array([.76, .47, .46]) * a * .4
    LN = (.33, .24, .27); A_, B_ = 430, 620
    for i in range(5): d = i * 13; [line(im, (w - A_ + d, -4), (w + 4, B_ - d * B_ / A_), LN, 5 if i in (0, 4) else 3, .85)]
    for i in range(4): d = 196 + i * 13; line(im, (d, 0), (d, h - 236 - i * 13), LN, 5 if i in (0, 3) else 3, .85); line(im, (d, h - 236 - i * 13), (w, h - 236 - i * 13), LN, 5 if i in (0, 3) else 3, .85)
    def posy(x, y, s, a):
        c, k = math.cos(a), math.sin(a); R_ = lambda u, v: (x + (c * u - k * v) * s, y + (k * u + c * v) * s); g = np.array((.285, .265, .215))
        for t in range(9):
            v = -40 + t * 8.5; sd = (-1) ** t; l = 17 - abs(t - 5) * 1.6; poly(im, [R_(0, v + 3), R_(sd * l * .45, v - 8), R_(sd * l, v - 11), R_(sd * l * .8, v - 2), R_(sd * l * .35, v + 4)], g * (.85 + .05 * t)); line(im, R_(0, v + 2), R_(sd * l * .9, v - 9), g * .55, 1, .8)
        line(im, R_(0, -46), R_(0, 24), g * .7, max(2, int(s * 1.6)))
        for (u, v, r_, col) in ((12, 27, 13, (.52, .115, .235)), (-12, 25, 12.5, (.66, .50, .33))):
            ell(im, *R_(u, v), r_ * s, r_ * s * 1.04, np.array(col) * .62); ell(im, *R_(u, v), r_ * s * .90, r_ * s * .94, col)
            for q_ in range(4): ell(im, *R_(u + 3.4 * math.cos(q_ * 1.7), v + 3.4 * math.sin(q_ * 1.7)), r_ * s * .42, r_ * s * .36, np.array(col) * (1.16 if q_ % 2 else .80), 40 * q_, .8)
            ell(im, *R_(u, v), 3 * s, 3 * s, np.array(col) * .55)
    pts = []
    for _ in range(4000):
        p = q.uniform((52, 40), (w - 30, h - 60)); e = (w - p[0]) / A_ + p[1] / B_
        if (e > 1.22) and abs(p[0] - 215) > 62 and abs(p[1] - (h - 256)) > 66 and all(np.hypot(*(p - o)) > 178 for o in pts): pts.append(p)
    [posy(x, y, 1.42, q.choice([.3, -2.6, .5, -2.8]) + q.normal(0, .2)) for x, y in pts]; [posy(w - 150 * math.cos(t), 170 * math.sin(t), 1.34, 1.571 + t) for t in (.36, 1.18)]
    for _ in range(14): x, y = q.uniform((60, 60), (w - 60, h - 60)); t = np.linspace(0, 2 * np.pi, 26); s_ = 1.25; H_ = np.stack([x + s_ * 16 * np.sin(t) ** 3 * .8, y - s_ * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) * .8], 1); all(np.hypot(x - o[0], y - o[1]) > 92 for o in pts) and (w - x) / A_ + y / B_ > 1.15 and [line(im, H_[i], H_[i + 1], (.42, .28, .28), 2, .8) for i in range(25)]
    put(P, 'bedsheet', weave(im), 0, 0, 440, 612)
    # cot cover, one quarter: light orange with cream streaks, plums and small green flowers, leaf border along the edges
    w, h = 576, 808; im = canvas(w, h, (.83, .575, .29), .06, 5); yy, xx = np.mgrid[:h, :w].astype(np.float32); st = np.clip(fbm(h, w, 34, 21) * .55 + .35 * np.sin(xx / 47 + 1.6 * np.sin(yy / 190)) + .1, 0, 1)[..., None]; im = im * (1 - st * .75) + np.array([.90, .81, .60]) * st * .75
    def strip(x0, x1, v): m = np.clip((np.minimum((xx if v else h - yy) - x0, x1 - (xx if v else h - yy))) / 3 + .5, 0, 1)[..., None]; return m
    for v in (True, False):
        m = strip(0, 34, v); im = im * (1 - m * .8) + np.array([.88, .86, .74]) * m * .8; m = strip(40, 96, v); im = im * (1 - m) + np.array([.85, .50, .19]) * m; [line(im, *(((e, 0), (e, h - e)) if v else ((e, h - e), (w, h - e))), (.55, .30, .16), 2, .8) for e in (40, 96)]
        for i in range(24): p = 30 + i * 36; x, y = (68, p) if v else (p, h - 68); (x > 60 and y < h - 60) and ell(im, x, y, 7, 13, ((.27, .42, .26), (.36, .20, .30))[i % 2], 28 if v else 62)
    pts = []
    for _ in range(1500):
        p = q.uniform((128, 26), (w - 12, h - 128))
        if all(np.hypot(*(p - o)) > 118 for o in pts): pts.append(p)
    for i, (x, y) in enumerate(pts):
        if i % 2: ell(im, x, y, 17, 13, (.37, .14, .13), 20); ell(im, x, y, 11, 8, (.60, .27, .22), 20); ell(im, x - 2, y - 1, 6, 4, (.42, .15, .16), 20)
        else: [ell(im, x + 10 * math.cos(t), y + 10 * math.sin(t), 7, 6, (.25, .40, .31), math.degrees(t)) for t in np.linspace(0, 6.28, 7)[:-1]]; ell(im, x, y, 6, 6, (.62, .52, .22))
    put(P, 'fruit', weave(im), 448, 0, 288, 404)
    im = canvas(280, 404, (.53, .62, .60), .06, 6)                                                                 # grey-green with white swallows, 1.5 mm to the pixel
    sw = np.array([(34, 0), (28, -4), (18, -6), (8, -15), (-6, -31), (-20, -41), (-11, -25), (-2, -9), (-14, -6), (-36, -12), (-25, -1), (-39, 6), (-14, 5), (0, 7), (-2, 17), (-13, 30), (6, 19), (14, 7), (26, 4)], np.float32); at_ = []
    for _ in range(4000):
        p = q.uniform((22, 26), (258, 378))
        if all(np.hypot(*(p - o)) > 71 for o in at_): at_.append(p)
    for i, (x, y) in enumerate(at_): a = q.uniform(-2.5, -.5) if i % 3 else q.uniform(.4, 2.2); s = q.uniform(.74, .92); c_, s_ = math.cos(a) * s, math.sin(a) * s; g = 1 if i % 2 else -1; poly(im, [(x + c_ * u - s_ * v * g, y + s_ * u + c_ * v * g) for u, v in sw], (.90, .92, .82))
    put(P, 'birds', weave(im), 744, 0, 280, 404)
    w, h = 560, 600; im = canvas(w, h, (.265, .125, .235), .08, 7); yy, xx = np.mgrid[:h, :w].astype(np.float32); im = im * (.95 + .05 * np.sin(xx * .16 + np.sin(yy * .02)))[..., None]
    m = np.clip(np.minimum(yy - 66, 216 - yy) / 3, 0, 1)[..., None]; g_ = np.clip(1.1 - np.abs(((xx / 40 + .5 * np.abs(((yy / 24) % 2) - 1)) % 1) - .5) * 5, 0, 1)[..., None]; im = im * (1 - m) + (np.array([.60, .49, .31]) * (1 - .55 * g_) + np.array([.30, .17, .12]) * .55 * g_) * m; [rect(im, 0, k, w, k + 5, (.40, .27, .16), .9) for k in (62, 214)]
    put(P, 'purgold', weave(im), 448, 412, 280, 300)
    im = canvas(300, 400, (.16, .34, .62), .06, 8)                                                                 # blue shopping bag with flowers
    for i in range(34): x, y = q.uniform(10, 290), q.uniform(10, 390); [ell(im, x + 13 * math.cos(t), y + 13 * math.sin(t), 9, 7, (.93, .93, .90), math.degrees(t)) for t in np.linspace(0, 6.28, 6)[:-1]]; ell(im, x, y, 6, 6, (.92, .70, .20)); poly(im, [(x + 18, y + 8), (x + 40, y + 2), (x + 26, y + 18)], (.24, .50, .28))
    put(P, 'bluebag', weave(im), 736, 412, 288, 300)
    im = canvas(440, 300, (.90, .88, .84), .03, 9); y, x = np.mgrid[:300, :440]; a = ((x // 7) % 2 * .5 + (y // 7) % 2 * .5)[..., None]; im = im * (1 - a * .78) + np.array([.10, .12, .16]) * a * .78; [rect(im, 0, k, 440, k + 14, (.10, .13, .22), .75) for k in (30, 256)]; [rect(im, k, 0, k + 12, 300, (.10, .13, .22), .6) for k in (30, 398)]; put(P, 'checkbw', weave(im), 0, 620, 440, 300)
    w, h = 880, 200; im = canvas(w, h, (.86, .80, .755), .05, 3); yy, xx = np.mgrid[:h, :w].astype(np.float32); m = np.clip(np.sin(xx / 7.1) * 4, 0, 1) * .20 + np.clip(np.sin(yy / 7.1) * 4, 0, 1) * .20; im = im * (1 - m[..., None]) + np.array([.82, .60, .545]) * m[..., None]; [rect(im, k, 0, k + 26, h, (.83, .60, .54), .45) for k in (60, 118, 730, 790)]; [line(im, (k, 0), (k, h), (.93, .90, .86), 3, .8) for k in range(0, 880, 44)]; put(P, 'towel', weave(im), 0, 924, 440, 100)
    im = canvas(280, 300, (.74, .63, .37), .05, 4); y, x = np.mgrid[:300, :280]; [rect(im, k, 0, k + 11, 300, (.80, .60, .20), .55) for k in range(14, 280, 47)]; [rect(im, 0, k + d, 280, k + d + 2, (.40, .43, .37), .75) for k in range(10, 300, 31) for d in (0, 6)]; put(P, 'mustard', weave(im), 448, 720, 280, 304)
    im = canvas(288, 300, (.50, .42, .39), .05, 5); y, x = np.mgrid[:300, :288]; [rect(im, k, 0, k + w, 300, c, .82) for k, w, c in ((20, 26, (.70, .66, .60)), (62, 6, (.34, .17, .17)), (84, 40, (.42, .33, .31)), (150, 22, (.72, .68, .62)), (188, 6, (.40, .16, .18)), (214, 44, (.56, .44, .43)))]; put(P, 'stripes', weave(im), 736, 720, 288, 304)
    P = 'h_curtain'; im = canvas(512, 1024, (.215, .065, .115), .10, 2); y, x = np.mgrid[:1024, :512].astype(np.float32); t = y / 1024 * 2 * np.pi * 5.2                # dark maroon, silver bands snaking down the cloth
    for k in range(-1, 11):
        ph = .55 * (k % 2) + .25 * math.sin(k * 1.7); xc = 26 + k * 51 + 17 * np.sin(t + ph) + 5 * np.sin(2 * t + ph * 2 + 1); w = 5.2 + 3.6 * np.sin(t + ph + 1.1); a = np.clip((w - np.abs(x - xc)) / 1.4 + .5, 0, 1)[..., None] * .88; im = im * (1 - a) + np.array([.52, .44, .47]) * a
        d = xc + 20 + 5 * np.sin(t + ph + 2.4); a = np.clip((1.7 - np.abs(x - d)) / 1.4 + .5, 0, 1)[..., None] * .55; im = im * (1 - a) + np.array([.44, .32, .37]) * a
    put(P, 'waves', weave(im), 0, 0, 504, 1024)
    w = 512; im = canvas(w, w, (.355, .305, .265), .13, 41); yy, xx = np.mgrid[:w, :w].astype(np.float32); q = np.random.default_rng(42); f1 = fbm(w, w, 9, 43)                                                  # the grey-brown back of a flowered cloth, print showing through
    for i in range(34):
        x, y, R_, t0 = q.uniform(0, w), q.uniform(0, w), q.uniform(20, 46), q.uniform(0, 6.3); dx, dy = (xx - x + w / 2) % w - w / 2, (yy - y + w / 2) % w - w / 2; t = np.arctan2(dy, dx); d = np.hypot(dx, dy) / (R_ * (1 + .24 * np.cos(5 * t + t0) + .09 * f1)); m = np.clip((1 - d) * 2.6, 0, 1)[..., None]
        im = im * (1 - m * .62) + (np.array([.23, .205, .175]) if i % 3 == 2 else np.array([.60, .545, .475]) * (.82 + .30 * np.clip(d, 0, 1)[..., None])) * m * .62
    put(P, 'backcloth', weave(im), 512, 0, 512, 508)
    w = 500; im = canvas(w, w, (.60, .64, .655), .06, 31); yy, xx = np.mgrid[:w, :w].astype(np.float32); s_ = w / 9; r_ = np.floor(yy / s_ * 1.0); dx = ((xx / s_ + .5 * (r_ % 2)) % 1 - .5) * s_; dy = (yy / s_ % 1 - .35) * s_; d = np.hypot(dx, dy * 1.05)          # scalloped lace cloth
    m = np.clip(1 - np.abs(d - 21) / 6, 0, 1) * (dy > -16); im = im * (1 - .75 * m[..., None]) + np.array([.235, .27, .285]) * .75 * m[..., None]; m = np.clip((17 - d) / 6, 0, 1); im = im * (1 - .55 * m[..., None]) + np.array([.36, .405, .41]) * .55 * m[..., None]; put(P, 'lace', weave(im), 512, 516, 250, 250)
    im = canvas(w, w, (.86, .78, .70), .07, 32); f1, f2, q = fbm(w, w, 7, 33), fbm(w, w, 26, 34), np.random.default_rng(12)                                                      # washed-out roses on cream
    for i in range(30):
        x, y, R_, t0 = q.uniform(0, w), q.uniform(0, w), q.uniform(26, 58), q.uniform(0, 6.3); dx, dy = (xx - x + w / 2) % w - w / 2, (yy - y + w / 2) % w - w / 2; t = np.arctan2(dy, dx); d = np.hypot(dx, dy) / (R_ * (1 + .22 * np.cos(5 * t + t0) + .10 * f1)); m = np.clip((1 - d) * 3.2, 0, 1)[..., None]; k_ = np.clip(d + .22 * f1 + .16 * np.cos(9 * d + 2 * t + t0), 0, 1)[..., None]
        if i % 4 == 3: im = im * (1 - m * .55) + np.array([.42, .40, .34]) * m * .55
        else: im = im * (1 - m * .88) + (np.array([.60, .07, .20]) * (1 - k_) + np.array([.83, .45, .52]) * k_) * m * .88
    m = np.clip(.5 + .5 * f2, 0, 1)[..., None]; im = im * (1 - .22 * m) + np.array([.52, .44, .38]) * .22 * m; put(P, 'redfloral', weave(im), 512, 772, 250, 250)
    w, h = 248, 380; im = canvas(w, h, (.085, .08, .09), .08, 35)                                                    # black carrier bag: white rays, a pink flourish, white letters
    for i in range(17): t = -2.55 + i * .125; line(im, (124 + 14 * math.cos(t), 160 + 14 * math.sin(t)), (124 + (70 + 22 * math.sin(i * 1.7)) * math.cos(t), 160 + (70 + 22 * math.sin(i * 1.7)) * math.sin(t)), (.80, .80, .80), 4, .85)
    c_ = np.array([(58 + 40 * t + 18 * math.sin(t * 5.2), 236 + 22 * math.cos(t * 4.4)) for t in np.linspace(0, 3.2, 40)]); [line(im, c_[i], c_[i + 1], (.88, .32, .55), 11, .95) for i in range(39)]; text(im, 'Mall', 108, 306, 1.35, (.93, .93, .93), 4); rect(im, 40, 322, 208, 326, (.8, .8, .8), .7); [rect(im, 52, k, 196, k + 3, (.72, .72, .72), .5) for k in (336, 346)]; put(P, 'blackbag', im, 768, 516, 124, 190)
    im = canvas(w, h, (.86, .855, .83), .03, 36); [ell(im, x + 16 * math.cos(t), y + 16 * math.sin(t), 12, 8, (.86, .62, .66), math.degrees(t), .7) for x, y in ((70, 290), (150, 330), (190, 262), (50, 180)) for t in np.linspace(0, 6.28, 6)[:-1]]; [line(im, (30, k), (218, k), (.72, .70, .70), 2, .5) for k in (96, 104)]; put(P, 'whitebag', im, 896, 516, 124, 190)
    w, h = 508, 340; im = canvas(w, h, (.90, .895, .86), .015, 37); z_ = np.zeros((h, w), np.float32); yy, xx = np.mgrid[:h, :w].astype(np.float32); ph = xx / 9.5 + 1.5 * np.sin(yy / 58 + xx / 90) + 1.5 * fbm(h, w, 90, 38) + yy / 60; m = np.clip((np.sin(ph) - .05) * 3.5, 0, 1) * np.clip((372 - xx) / 3, 0, 1); hue = np.where(((xx > 86) & (xx < 262))[..., None], np.where((np.sin(yy / 31 + xx / 40) > .25)[..., None], np.array([.86, .44, .12]), np.where((np.sin(yy / 23 - xx / 31) > 0)[..., None], np.array([.44, .16, .46]), np.array([.80, .14, .18]))), np.array([.07, .07, .08])); im = im * (1 - m[..., None]) + hue * m[..., None]; rect(im, 118, 96, 206, 244, (.90, .895, .86), .95); [rect(im, 134, k, 190 - (k % 3) * 8, k + 5, (.25, .22, .24), .8) for k in (128, 142, 156)]; ell(im, 160, 200, 10, 10, (.80, .14, .18)); put(P, 'zebra2', im, 768, 712, 254, 170)
    w, h = 508, 268; yy, xx = np.mgrid[:h, :w].astype(np.float32); f1, f2, f3 = fbm(h, w, 52, 41), fbm(h, w, 30, 42), fbm(h, w, 110, 43); k_ = np.clip(.5 + .5 * f3, 0, 1)[..., None]; im = np.array([.66, .55, .12]) * (1 - k_) + np.array([.58, .36, .10]) * k_; m = np.clip(2.1 - np.abs(((f1 * 1.5 + f2 * .5 + yy / 60) % 1) - .5) * 11, 0, 1)[..., None]; im = im * (1 - m * .8) + np.array([.27, .29, .09]) * m * .8; m = np.clip((f2 - .9) * 2, 0, 1)[..., None]; im = im * (1 - m * .7) + np.array([.80, .72, .26]) * m * .7; put(P, 'skin', im.astype(np.float32), 768, 888, 254, 134)                          # ripe pumpkins and papayas

gate(); windows(); items(); store_prints(); fabrics(); f = out + '/avg.json'; avg = json.load(open(f)) if os.path.exists(f) else {}
for k in ('alb', 'nrm'): os.makedirs(f'{out}/{k}', exist_ok=True)
for k, im in pages.items():
    im = np.clip(im, 0, 1); cv2.imwrite(f'{out}/alb/{k}.png', (im[..., ::-1] * 255 + .5).astype(np.uint8)); avg[k] = [float(x) for x in s2l(im).reshape(-1, 3).mean(0)]
    g = gaussian_filter(im @ np.array([.3, .6, .1]), .8); kx = 2.2 if k == 'h_gate' else .6; nx = -(np.roll(g, -1, 1) - np.roll(g, 1, 1)) * kx; ny = (np.roll(g, -1, 0) - np.roll(g, 1, 0)) * kx; rough = {'h_gate': .78 - .25 * np.clip(g - .4, 0, 1), 'h_items': np.full_like(g, .55), 'h_win': np.clip(.34 + .75 * g, .34, .80)}.get(k, np.full_like(g, .92)); cv2.imwrite(f'{out}/nrm/{k}.png', (np.clip(np.stack([rough, ny * .5 + .5, nx * .5 + .5], -1), 0, 1) * 255 + .5).astype(np.uint8))
json.dump(rects, open(out + '/rects.json', 'w'), indent=0); json.dump(avg, open(f, 'w'), indent=0); print(len(rects), 'rects,', list(pages))
