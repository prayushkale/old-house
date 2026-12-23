"""Camera poses of solved video frames in house coordinates, for side-by-side checks.  poses.py OUT_DIR  -> poses.json + upright reference frames"""
import json, math, os, sys
import cv2, numpy as np
sys.path.insert(0, '/tmp/house')
from ray import Cam
PL = '/tmp/house/pl/'; I = lambda P: np.array(P, float)
k = 1.17
MODELS = {
    'kit': ('M_kit', I), 'front': ('M_front', I), 'gate': ('M_gate', I), 'bigfront': ('M_bigfront', I), 'roof': ('M_g_roof_0', I), 'lane': ('M_g_lane_0', I), 'porch': ('M_g_porchx_0', I), 'bed': ('M_g_bed_0', I),
    'shed': ('M_shed', lambda P: I([k * (P[0] + .5) - .36, 3.2 + k * (P[1] - 2.05), .47 + k * (P[2] - .5)])),
    'hall': ('S_g_hall_0', lambda P: I([.86 * (P[1] + .3) + .895, 3.2 + .86 * (5.77 - P[0] - 3.1), .86 * P[2] + .40])),
    'hall2': ('S_g_hall2_0', lambda P: I([-.24 + .82 * ((1.95 - P[0]) + 1), 6.4 + .82 * ((7.4 - P[1]) - 6.95), .4 + .82 * P[2]])),
    'cream': ('S_g_cream_0', lambda P: I([P[0] - 1.82, P[1] + 5.05, P[2] + .43])), 'tq': ('S_g_tq_1', lambda P: I([P[0] - 1.35, P[1] + 7.0, P[2] + .42])), 'tq2': ('S_g_tq_2', lambda P: I([-P[0] - .14, 8.5 - P[1], P[2] + .42])),
    'pur': ('S_g_tq_0', lambda P: I([-4.25 - P[0], 7.5 - P[1], P[2] + .3])), 'anx': ('S_g_vc_2', lambda P: I([11.1 - P[0], 8.65 - P[1], P[2] + .33])),
}
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = {}
for m, (f, tf) in MODELS.items():
    if not os.path.exists(PL + f + '.npz'): continue
    o = tf(np.zeros(3)); A = np.stack([tf(np.eye(3)[i]) - o for i in range(3)], 1); A = A / np.linalg.norm(A[:, 0]); c = Cam(PL + f + '.npz', tf, A)
    for n in c.n:
        idx = int(n[2:].lstrip('_') or 0); q = f'{n[0]}{idx}'; land = n[0] == 'a' and idx < 303
        g = (lambda x, y: c.rayL(q, x, y)) if land else (lambda x, y: c.ray(q, x, y)); cx, cy = (960, 540) if land else (540, 960)
        try: p, d = g(cx, cy); _, up = g(cx, cy - 300)
        except KeyError: continue
        up = up - d * (up @ d); up /= np.linalg.norm(up); yaw = math.degrees(math.atan2(d[0], d[1])); pit = math.degrees(math.asin(np.clip(d[2], -1, 1)))
        r = np.array([math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)), 0]); u0 = np.cross(r, d); roll = math.degrees(math.atan2(-(up @ r), up @ u0))
        R.setdefault(q, {})[m] = [round(float(x), 3) for x in (*p, yaw, pit, 51.4 if land else 81.2, roll)]
json.dump(R, open(out + '/poses.json', 'w')); print(len(R), 'frames')
