"""Light levels. The bake is physical; a phone camera is not: it opens up dim rooms, evens out the step from window to corner and takes most of the
colour cast away. Each room's daylight is laid on a power curve through its own median, and the curves blend into each other through the doorways."""
import json
import numpy as np
from volume import OPEN

W = np.array([.2126, .7152, .0722], np.float32)
LAMP = 1 / 70                                           # baked lamp light -> the unit of the daylight
BULB = dict(hall=1.9, tq=1.25, cream=1.3)                 # and how strong each room's own lamp looks in the video
GAMMA, TOP, SAT, WB, REACH, FLOOR = .60, .36, .75, .8, .30, 2e-5; SATL = .6   # contrast kept, brightest indoor daylight, colour kept, share of the cast removed, how far a room's curve reaches past its walls (m), light that gets in everywhere
OUT, SHADE = .56, dict(front=1.0)                       # shade out of doors: the video holds sun and shade much further apart than the bake, except on the white front of the house
TINT = dict(store=(.92, 1.035, .90), bedroom=(1.05, 1.0, .93), tq=(1.10, .99, .985), cream=(.985, 1.01, 1.0), hall=(.95, 1.045, 1.0))   # what is left between a white wall here and the same wall in the video
FLAT = dict(store=.50)                                  # rooms with a contrast of their own instead of GAMMA
MORE = dict(kitchen=[((-3.75, .2, 2.55), (-2.59, 3.05, 3.25))], corridor=[((-3.75, 2.88, .45), (-2.6, 3.2, 2.5))])          # corners outside the box of their room
# median daylight of the finished room
TARGET = dict(kitchen=.014, bedroom=.022, garage=.009, corridor=.0065, hall=.0024, cream=.0034, tq=.0018, store=.0035, purple=.0065, annexA=.022, annexB=.034, annexC=.034, shed=.032)


class Tone:
    def __init__(self, J, median, cast):
        """median, cast: raw median daylight and its mean colour per room"""
        R = J['meta']['rooms']; self.rooms = [(np.array(R[k]['lo'], np.float32), np.array(R[k]['hi'], np.float32), median[k] + FLOOR, t, np.log(np.array(cast[k], np.float32)) - np.log(np.array(TINT.get(k, (1, 1, 1)), np.float32)) / WB, np.log(BULB.get(k, 1.0)), FLAT.get(k, GAMMA), np.log(np.array(TINT.get(k, (1, 1, 1)), np.float32))) for k, t in TARGET.items() if k in median and k in R]; self.rooms += [(np.array(lo, np.float32), np.array(hi, np.float32), *r[2:]) for k, q in MORE.items() for lo, hi in q for r in self.rooms if (r[0] == np.array(R[k]['lo'], np.float32)).all()]; self.open = np.array([r in OPEN for r in J['rooms']] + [False] * 256); self.shade = np.log(np.array([SHADE.get(r, OUT) for r in J['rooms']] + [OUT] * 256, np.float32))

    def near(self, p, n, own):
        """how much each room's curve counts at a point -> [(room, points, weight)], weight of the open air"""
        q = (p + n * .11).astype(np.float32); out = self.open[own]; best = np.full(len(q), 1e9, np.float32); o = []
        for r in self.rooms: d = np.linalg.norm(np.maximum(np.maximum(r[0] - q, q - r[1]), 0), axis=1); best = np.minimum(best, d); w = np.where(out, 0, np.clip(1 - d / REACH, 0, 1) ** 2); j = np.where(w > 0)[0]; o.append((r, j, w[j]))
        return o, np.where(out, 1, np.clip(best / REACH, 0, 1) ** 2)

    def __call__(self, E, p, n, own):
        """E light (N, 3) at points p facing n, own: room index of the surface"""
        E = np.maximum(np.asarray(E, np.float32), 0) + FLOOR; x = E @ W; lx = np.log(x); near, wo = self.near(p, n, own); s, ws, c = wo * (lx + self.shade[own]), wo.copy(), np.zeros_like(E)
        for (_, _, m, t, cast, _, gm, _), j, w in near: y = t * np.exp(gm * (lx[j] - np.log(m))); s[j] += w * np.log(y / np.sqrt(1 + (y / TOP) ** 2)); ws[j] += w; c[j] += w[:, None] * cast
        ws = np.maximum(ws, 1e-6); E = E * np.exp(-WB * c / ws[:, None]); x2 = (E @ W)[:, None]; k = (1 - (1 - SAT) * (1 - wo / ws))[:, None]; return (x2 + (E - x2) * k) * (np.exp(s / ws)[:, None] / x2)

    def lamp(self, L, p, n, own):
        near, wo = self.near(p, n, own); s, ws, c = np.zeros(len(p), np.float32), wo.copy(), np.zeros((len(p), 3), np.float32)
        for (*_, g, _, tint), j, w in near: s[j] += w * g; ws[j] += w; c[j] += w[:, None] * tint
        ws = np.maximum(ws, 1e-6); g = np.exp(s / ws) * LAMP
        if L.ndim > 1 and L.shape[1] == 3: x = (L @ W)[:, None]; L = (x + (L - x) * SATL) * np.exp(c / ws[:, None])          # light thrown back by painted walls: the camera takes most of its colour away
        return L * (g[:, None] if L.ndim > 1 else g)
