"""Light in the air: a grid of points per room, six facings each. Objects in dim corners take their light from here."""
import numpy as np

try: from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, median_filter
except ImportError: pass                                    # Blender only needs the points

OPEN = {'front', 'yard', 'garden', 'far', 'lane', 'roof'}; STEP = .25; FACE = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); LUM = np.array([.2126, .7152, .0722])
GROUND = dict(kitchen=.5, bedroom=.5, corridor=.5, hall=.5, cream=.43, tq=.42, purple=.3, store=.34, garage=.25, porch=.2, annexA=.81, annexB=.81, annexC=.81, shed=-.05)          # floor levels: the space under the floors is open to the light


def grids(J):
    """indoor rooms: [name, first point, step, points per axis]"""
    out = []
    for k, r in J['meta']['rooms'].items():
        if k in OPEN: continue
        lo, hi = np.array(r['lo'], float) + .05, np.array(r['hi'], float) - .05; n = np.maximum(np.ceil((hi - lo) / STEP).astype(int) + 1, 2); out.append((k, lo, (hi - lo) / (n - 1), n))
    return out


def points(g): _, lo, st, n = g; return lo + np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * st


class Volume:
    def __init__(self, J, data, lamp):
        """data: daylight per point and facing, as baked; lamp: the same for the lamps, only used to tell air from masonry"""
        self.g = grids(J); self.v = {}; o = 0; self.box = {k: (np.array(r['lo'], float), np.array(r['hi'], float)) for k, r in J['meta']['rooms'].items() if k not in OPEN}
        for k, lo, st, n in self.g:
            m = int(np.prod(n)); a = data[o:o + m * 6].reshape(*n, 6, 3).astype(np.float64); l = ((a + lamp[o:o + m * 6].reshape(a.shape) * .05) @ LUM).mean(-1); o += m * 6; bad = l < .04 * np.median(l[l > 1e-8]); med = np.stack([np.roll(l, s, x) for x in range(3) for s in (-1, 1)]).max(0); bad &= l < .15 * med + 1e-9      # dark although its neighbours are not: inside a wall or a piece of furniture
            bad |= (a[..., 4, :] @ LUM > .2) | (lo[2] + np.arange(n[2]) * st[2] < GROUND[k] + .02)[None, None]                              # faces the open sky: above the roof; or below the floor
            if bad.any() and not bad.all(): i = distance_transform_edt(bad, return_distances=False, return_indices=True); a = a[tuple(i)]                                  # those borrow from the nearest one in the air
            b = a @ LUM; md = median_filter(b, (3, 3, 3, 1)); a *= np.where(b > 3 * md + 1e-6, md / np.maximum(b, 1e-9) * 1.5, 1)[..., None]                    # stray bright points
            w = np.where(bad, .15, 1.)[..., None, None]; s = (.55, .55, .55, 0, 0); a = gaussian_filter(a * w, s) / gaussian_filter(np.broadcast_to(w, a.shape).copy(), s); self.v[k] = a; print(f'  volume {k:9s} {m:6d} points, {bad.mean():.0%} inside something, median light {np.median((a @ LUM).mean(-1)[~bad]):.6f}')
        assert o == len(data), 'volume does not fit the rooms: bake again'

    def room(self, q):
        """index into self.g of the room each point is in, -1 outside"""
        r = np.full(len(q), -1)
        for i, (k, *_) in enumerate(self.g): lo, hi = self.box[k]; r[((q > lo - .02) & (q < hi + .02)).all(1) & (r < 0)] = i
        return r

    def at(self, p, n):
        """light at points p facing n -> (rgb, inside a room?)"""
        q = p + n * .11; r = self.room(q); out = np.zeros((len(p), 3)); w = np.concatenate([np.clip(n, 0, 1) ** 2, np.clip(-n, 0, 1) ** 2], 1)[:, [0, 3, 1, 4, 2, 5]]; w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        for i, (k, lo, st, m) in enumerate(self.g):
            j = np.where(r == i)[0]
            if not len(j): continue
            c = np.clip((q[j] - lo) / st, 0, m - 1).T
            for f in range(6):
                for ch in range(3): out[j, ch] += w[j, f] * map_coordinates(self.v[k][..., f, ch], c, order=1)
        return out, r >= 0
