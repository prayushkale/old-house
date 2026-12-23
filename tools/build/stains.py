"""Paints the stain pages (RGBA) that decals.page() lays over walls and floors.   stains.py HERO_DIR [PAGE ...]
mould: the damp corner of the back wall in the lane, measured from the video;  scuff: lime wash worn to arcs on the terrace"""
import os, sys
import cv2, numpy as np
S = 1024; hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def noise(sx, sy, seed):
    """smooth noise, unit spread; sx, sy: size of a spot in pixels"""
    r = np.random.default_rng(seed).normal(size=(S, S)).astype(np.float32); g = cv2.GaussianBlur(r, (0, 0), max(sx, .5), sigmaY=max(sy, .5), borderType=cv2.BORDER_REFLECT); return g / g.std()


class Paint:
    """colours laid one over the other, kept apart from their opacity"""
    def __init__(s): s.c = np.zeros((S, S, 3)); s.a = np.zeros((S, S))
    def over(s, a, c): a = np.clip(a, 0, 1); c = np.broadcast_to(np.asarray(c, float), (S, S, 3)); s.c = c * a[..., None] + s.c * (1 - a[..., None]); s.a = a + s.a * (1 - a)
    def save(s, path, edge=14):
        e = np.minimum.reduce([*np.meshgrid(np.arange(S), np.arange(S)), *np.meshgrid(np.arange(S)[::-1], np.arange(S)[::-1])]); a = s.a * step(1, edge, e); c = s.c / np.maximum(s.a, 1e-4)[..., None]
        w = np.clip(s.a * 8, 0, 1); far = [cv2.GaussianBlur((v * w).astype(np.float32), (0, 0), 40) for v in (c[..., 0], c[..., 1], c[..., 2], np.ones((S, S)))]; f = np.stack(far[:3], -1) / np.maximum(far[3], 1e-5)[..., None]; c = c * w[..., None] + f * (1 - w[..., None])          # no dark fringe where nothing is painted
        cv2.imwrite(path, (np.clip(np.dstack([c[..., ::-1], a]), 0, 1) * 255 + .5).astype(np.uint8)); print(os.path.basename(path), 'mean opacity', round(float(a.mean()), 3))


def mould():
    """x 7.50 .. 8.33, z .06 .. 2.06 on the wall; heights below the window are stretched to the wall as built"""
    X, Z = np.meshgrid(np.linspace(7.50, 8.33, S), np.linspace(2.06, .06, S)); q = np.where(Z > 1.48, Z, .88 + (Z - .12) * .441); mx, mz = S / .83, S / 2.0; n = lambda x, z, k: noise(x * mx, z * mz, k); P = Paint()
    wx = X + .010 * n(.05, .06, 1) + .004 * n(.012, .02, 2); wz = q + .012 * n(.05, .06, 3); f1, f2, f3 = n(.012, .014, 4), n(.0045, .005, 5), n(.0016, .0020, 6); st = n(.0035, .22, 7); st2 = n(.012, .35, 8); blot = n(.05, .07, 9)
    band = lambda x0, w: np.exp(-((wx - x0) / w) ** 2); reach = lambda top, foot, a=.05, c=.08: step(top + a, top - a, q) * step(foot - c, foot + c, q)
    # damp grey below the eave, ochre washed down between the runs, green and lime bloom at the foot
    P.over(.46 * step(1.86, 2.02, q + .03 * blot) * step(7.50, 7.62, X), hexc('565c54')); wash = step(7.84, 7.92, wx) * step(8.19, 8.12, wx) * step(1.70, 1.50, wz) * step(.86, 1.0, q)
    P.over(wash * np.clip(.70 + .18 * blot + .16 * st, 0, .92), hexc('857a68')); P.over(wash * step(.1, 1.4, f1 * .7 + f2 * .6 + .5 * st) * .75, hexc('594f42')); P.over(wash * step(1.1, 1.9, f2 + f3 * .5) * .7, hexc('393128'))
    foot = step(1.10, .93, wz + .02 * f1) * step(7.52, 7.64, X); P.over(foot * np.clip(.52 + .2 * blot, 0, .8), hexc('8b8b74')); P.over(foot * step(.4, 1.6, blot + .5 * f1) * .6, hexc('5d6142')); P.over(step(1.0, .91, wz) * step(.3, 1.3, f1 * .6 + f2 * .7) * .75, hexc('c0bcad'))
    # three runs: a black one, a broad grey-green one, a thin one with flaking edges
    run2 = np.clip(1.25 * band(7.968, .058), 0, 1) * reach(2.02, 1.04, .04, .20); P.over(run2 * np.clip(.80 + .16 * st + .12 * st2, 0, .9), hexc('3b3b33')); P.over(run2 * step(.2, 1.6, st + .6 * f1) * .5, hexc('23221d')); run1 = band(7.857, .027) * reach(1.80, 1.12); P.over(band(7.85, .055) * reach(1.86, 1.05, .05, .12) * .62, hexc('4a4234'))
    run3 = band(8.075, .014) * reach(1.84, 1.18, .03, .14); P.over(band(8.092, .010) * reach(1.74, 1.45) * step(-.3, .8, f1) * .8, hexc('cfcab8')); P.over(band(8.075, .030) * reach(1.86, 1.10, .04, .14) * .55, hexc('4c4433'))
    # the crust itself: blobs grown together, ragged at every scale, brown where it is thin
    s = np.full((S, S), -9.)
    for x, z, rx, rz, k in ((7.66, 1.865, .085, .055, 1), (7.745, 1.845, .085, .070, 1), (7.825, 1.80, .070, .095, 1), (7.71, 1.935, .115, .035, .8), (7.85, 1.92, .10, .055, .8), (7.615, 1.735, .034, .030, 1), (7.765, 1.725, .036, .052, .9), (7.835, 1.665, .050, .080, 1), (7.862, 1.57, .034, .110, 1), (7.95, 1.93, .09, .05, .55), (7.625, 1.615, .024, .030, .62), (7.765, 1.555, .030, .045, .66), (7.745, 1.468, .030, .022, .5), (7.70, 1.482, .040, .008, .5), (7.565, 1.555, .022, .007, .4)):
        s = np.maximum(s, k * (1.15 - np.hypot((wx - x) / rx, (wz - z) / rz)))
    s = np.maximum(s, np.where(run1 > .08, .95 * run1 - .30, -9)); s = np.maximum(s, np.where(run3 > .08, 1.05 * run3 * (.8 + .3 * st) - .36, -9))
    for a, c in zip(((7.605, 1.045), (7.665, 1.060), (7.72, 1.075), (7.775, 1.11)), ((7.665, 1.060), (7.72, 1.075), (7.775, 1.11), (7.835, 1.185))):
        t = np.clip(((wx - a[0]) * (c[0] - a[0]) + (wz - a[1]) * (c[1] - a[1])) / ((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2), 0, 1); s = np.maximum(s, .62 - np.hypot(wx - a[0] - t * (c[0] - a[0]), wz - a[1] - t * (c[1] - a[1])) / .034)
    P.over(step(-.85, .35, s + .10 * f1) * .64, hexc('4a4a42')); e = s + .34 * f1 + .26 * f2 + .12 * f3 - .10; P.over(step(.10, .16, e) * step(.55, .16, e) * .30 * step(-.2, .6, f1), hexc('d9d6c8')); m = step(.20, .27, e); tone = np.clip(.04 + .22 * blot + .26 * f1 + .20 * f2 + .55 * step(.42, .20, s) - .3 * np.clip(s - .45, 0, .7), 0, 1)[..., None]
    P.over(m * .97, hexc('14110d') * (1 - tone) + hexc('332c25') * tone); P.over(m * step(1.1, 2.2, f2 + .7 * f3) * .45, hexc('40372d')); return P


def scuff():
    """2.5 m square: lime wash worn to grains; brushed on in wide arcs, so the grains lie in curved bands with ragged gaps"""
    r = np.random.default_rng(12); Y, X = np.mgrid[0:S, 0:S].astype(np.float32); P = Paint(); k = S / 512; G1, G2, G3 = noise(.75 * k, .75 * k, 22), noise(1.8 * k, 1.8 * k, 25), noise(6 * k, 6 * k, 26); B_, W = noise(60 * k, 60 * k, 23), noise(34 * k, 34 * k, 24); T = noise(1.0 * k, 9 * k, 21); a = np.full((S, S), -9.); film = np.zeros((S, S))
    for i in range(11):
        q = np.sqrt((i + .5) / 11) * .40; px, py = S * (.5 + q * np.cos(i * 2.4)), S * (.5 + q * np.sin(i * 2.4)); ang = r.uniform(0, 6.283); R = r.uniform(.35, 1.2) * S; cx, cy = px + R * np.cos(ang), py + R * np.sin(ang); d = np.hypot(X - cx, Y - cy); t = np.arctan2(Y - cy, X - cx)
        w = r.uniform(.035, .11) * S; dt = (t - ang) % (2 * np.pi) - np.pi; L = r.uniform(.22, .44) * S / R; env = np.exp(-np.abs((d - R + 16 * k * W) / w) ** 2.4) * step(L, L * .3, np.abs(dt)) * r.uniform(.6, 1.0); u, v = ((d + 97 * i) % S).astype(np.float32), (((t + np.pi) * R + 211 * i) % S).astype(np.float32)
        a = np.maximum(a, 1.30 * env + .26 * cv2.remap(T.astype(np.float32), u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * (env > .02)); film = np.maximum(film, env)
    fade = step(1.0, .62, np.hypot(X / S - .5, Y / S - .5) * 2 + .10 * B_); m = step(.96, 1.26, a * fade + .34 * G1 + .26 * G2 + .16 * G3 + .12 * B_); P.over(film * .22 * fade * np.clip(.9 + .3 * G3, 0, 1.4), hexc('b8a98a')); P.over(m * fade * np.clip(.86 + .12 * G3, 0, 1), hexc('e8d8b8')); return P


PAGES = dict(mould=mould, scuff=scuff)
if __name__ == '__main__':
    out = sys.argv[1]
    for k in sys.argv[2:] or PAGES: PAGES[k]().save(f'{out}/dec/{k}.png')
