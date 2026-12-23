"""Texture arrays -> KTX2.   ktx.py TEX_DIR HERO_DIR OUT_DIR [fast]"""
import os, subprocess, sys, tempfile
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import M

tex, her, out = sys.argv[1:4]; fast = 'fast' in sys.argv; only = next((a[5:] for a in sys.argv if a.startswith('only=')), ''); K = os.path.expanduser('~/.cache/old-house/ktx/x/KTX-Software-4.4.2-Linux-x86_64'); env = dict(os.environ, LD_LIBRARY_PATH=K + '/lib')
os.makedirs(out, exist_ok=True); T = tempfile.mkdtemp(prefix='ktx_', dir=os.path.expanduser('~/.cache/old-house')); names = [k for k, v in M.items() if not v.get('dec')]; dec = [k for k, v in M.items() if v.get('dec')]


def layer(name, kind, S):
    p = f'{her if M[name]["hero"] else tex}/{kind}/{name}.png'; im = cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
    if im is None: im = np.full((S, S, 3), 128, np.uint8) if kind == 'alb' else np.zeros((S, S, 4), np.uint8) if kind == 'dec' else np.full((S, S, 3), (190, 128, 128), np.uint8)
    if im.ndim == 3 and im.shape[2] == 4 and kind != 'dec': im = im[..., :3]
    return im if im.shape[0] == S else cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA)


def make(kind, S, fn, args, ns):
    if only and kind not in only.split(','): return
    fs = []
    for i, n in enumerate(ns): f = f'{T}/{kind}{S}_{i:02d}.png'; cv2.imwrite(f, layer(n, kind, S), [cv2.IMWRITE_PNG_COMPRESSION, 1]); fs.append(f)
    r = subprocess.run([K + '/bin/ktx', 'create', '--layers', str(len(ns)), '--generate-mipmap', '--mipmap-wrap', 'wrap', *args, *fs, f'{out}/{fn}'], env=env, capture_output=True, text=True)
    print(fn, S, len(ns), 'layers', r.stderr.strip()[:300] or 'ok', round(os.path.getsize(f'{out}/{fn}') / 1e6, 2), 'MB', flush=True)


srgb = ['--format', 'R8G8B8_SRGB', '--assign-tf', 'srgb']; lin = ['--format', 'R8G8B8_UNORM', '--assign-tf', 'linear', '--assign-primaries', 'none']
etc = lambda q, c=1: ['--encode', 'basis-lz', '--clevel', str(c), '--qlevel', str(q)]; uas = lambda l: ['--encode', 'uastc', '--uastc-quality', '1', '--uastc-rdo', '--uastc-rdo-l', str(l), '--zstd', '18']
make('alb', 256, 'alb_lo.ktx2', srgb + etc(120), names); make('nrm', 128, 'nrm_lo.ktx2', lin + uas(3), names)
if fast: make('alb', 512, 'alb.ktx2', srgb + etc(120), names); make('nrm', 256, 'nrm.ktx2', lin + uas(3), names)
else: make('alb', 1024, 'alb.ktx2', srgb + etc(190, 2), names); make('nrm', 512, 'nrm.ktx2', lin + uas(1.6), names)
if dec: [make('dec', S, f, ['--format', 'R8G8B8A8_SRGB', '--assign-tf', 'srgb'] + uas(q), dec) for S, f, q in ((256, 'dec_lo.ktx2', 2.5), (512, 'dec.ktx2', 1.2))]
for f in os.listdir(T): os.remove(f'{T}/{f}')
os.rmdir(T)
