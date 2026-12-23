"""Textures of the reduced models -> two shared pages.   modpack.py MODEL_DIR HERO_DIR        writes h_modA / h_modB and MODEL_DIR/uv.json"""
import json, os, sys
import cv2, numpy as np
mod, out = sys.argv[1:3]; J = json.load(open(mod + '/models.json')); BIG = {('boombox', 0): 512}; SMALL = {'stone', 'tins', 'oiltin', 'rustcan', 'cleaner', 'bleach', 'spade'}; s2l = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
want = [(BIG.get((n, i), 128 if n in SMALL else 256), n, i, t) for n, q in J.items() if n != 'chair' for i, t in enumerate(q['tex']) if 'alb' in t and not (n == 'boombox' and i)]; want.sort(key=lambda w: -w[0])
free = {512: [(p, x, y) for p in range(2) for y in (0, 512) for x in (0, 512)][::-1], 256: [], 128: []}


def cell(s):
    if not free[s]: assert s < 512, 'model pages are full'; p, x, y = cell(s * 2); free[s] = [(p, x + s, y + s), (p, x, y + s), (p, x + s, y), (p, x, y)]
    return free[s].pop()


pg = [[np.full((1024, 1024, 3), .5, np.float32), np.full((1024, 1024, 3), (.8, .5, .5), np.float32)] for _ in range(2)]; uv = {}
for s, n, i, t in want:
    p, x, y = cell(s); rd = lambda k: cv2.resize(cv2.imread(t[k], cv2.IMREAD_COLOR), (s, s), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 if t.get(k) else None; a, nr, arm = rd('alb'), rd('nrm'), rd('arm')
    if arm is not None: a = a * (.45 + .55 * arm[..., 2:3])                                    # a little of the scanned occlusion
    pg[p][0][y:y + s, x:x + s] = a; q = np.full((s, s, 3), (.8, .5, .5), np.float32)
    if nr is not None: q[..., 1:] = nr[..., 1:]
    if arm is not None: q[..., 0] = arm[..., 1]
    pg[p][1][y:y + s, x:x + s] = q; uv.setdefault(n, {})[i] = ['h_mod' + 'AB'[p], (x + 1) / 1024, (y + 1) / 1024, (s - 2) / 1024]
f = out + '/avg.json'; avg = json.load(open(f)) if os.path.exists(f) else {}
for k, (a, n) in zip('AB', pg): cv2.imwrite(f'{out}/alb/h_mod{k}.png', (a * 255 + .5).astype(np.uint8)); cv2.imwrite(f'{out}/nrm/h_mod{k}.png', (n * 255 + .5).astype(np.uint8)); avg['h_mod' + k] = [float(v) for v in s2l(a[..., ::-1]).reshape(-1, 3).mean(0)]
json.dump(avg, open(f, 'w'), indent=0); json.dump(uv, open(mod + '/uv.json', 'w')); print(len(want), 'textures packed, free', {k: len(v) for k, v in free.items()})
