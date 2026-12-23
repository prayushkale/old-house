"""Minimal ctypes binding to the Open Image Denoise library that ships with Blender."""
import ctypes as C, glob, os
import numpy as np

_d = os.path.dirname(os.path.realpath(os.path.expanduser('~/.local/bin/blender'))); _l = None


def _lib():
    global _l
    if _l is None:
        p = sorted(glob.glob(_d + '/lib/libOpenImageDenoise.so*'))[0]; _l = C.CDLL(p, mode=C.RTLD_GLOBAL); V = C.c_void_p; S = C.c_size_t
        for f, r, a in (('oidnNewDevice', V, [C.c_int]), ('oidnCommitDevice', None, [V]), ('oidnNewFilter', V, [V, C.c_char_p]), ('oidnSetSharedFilterImage', None, [V, C.c_char_p, V, C.c_int, S, S, S, S, S]), ('oidnSetFilterBool', None, [V, C.c_char_p, C.c_bool]), ('oidnSetFilterInt', None, [V, C.c_char_p, C.c_int]), ('oidnCommitFilter', None, [V]), ('oidnExecuteFilter', None, [V]), ('oidnGetDeviceError', C.c_int, [V, C.POINTER(C.c_char_p)])): q = getattr(_l, f); q.restype = r; q.argtypes = a
    return _l


def denoise(img, kind=b'RT', albedo=None, normal=None, hdr=True):
    """img HxWx3 float32 -> denoised copy. kind: RT or RTLightmap"""
    l = _lib(); dev = l.oidnNewDevice(1); l.oidnCommitDevice(dev); f = l.oidnNewFilter(dev, kind); h, w = img.shape[:2]; keep = []
    def put(n, a): a = np.ascontiguousarray(a, np.float32); keep.append(a); l.oidnSetSharedFilterImage(f, n, a.ctypes.data, 3, w, h, 0, 12, 12 * w)
    put(b'color', img); out = np.empty_like(np.ascontiguousarray(img, np.float32))
    if albedo is not None: put(b'albedo', albedo)
    if normal is not None: put(b'normal', normal)
    put(b'output', out); out = keep[-1]
    if kind == b'RT': l.oidnSetFilterBool(f, b'hdr', hdr); l.oidnSetFilterBool(f, b'cleanAux', albedo is not None)
    l.oidnCommitFilter(f); l.oidnExecuteFilter(f); e = C.c_char_p(); c = l.oidnGetDeviceError(dev, C.byref(e))
    if c: raise RuntimeError(e.value)
    return out
