"""Measures the movement in a film against the pass marks of the Ricks Clips Style Kit (tools/study/qa_motion.py).

The kit's own tool needs OpenCV, which is not installed here. This is the same measurement (180 x 320 grey frames, dense
Farneback flow, a camera fit of pan, zoom and roll, what still moves after that) written with numpy and scipy.
Numbers can differ slightly from OpenCV's.
  python motion_check.py film.mp4 [--json out.json]      python motion_check.py --self-test
"""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import correlate1d, gaussian_filter, map_coordinates, uniform_filter

W, H, FPS = 180, 320, 30
YS, XS = np.mgrid[4:H - 4:6, 4:W - 4:6]
CAP = np.zeros((H, W), bool); CAP[int(.57 * H):int(.77 * H)] = True   # caption band, ignored
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
_x = np.arange(-5, 6, dtype=np.float32); _g = np.exp(-_x ** 2 / (2 * 1.2 ** 2)); _g /= _g.sum()
def _solve():
    G = np.zeros((6, 6))
    for i, a in enumerate(_x):
        for j, b in enumerate(_x):
            v = np.array([1, a, b, a * a, b * b, a * b]); G += np.outer(v, v) * _g[i] * _g[j]
    return np.linalg.inv(G)
_I = _solve(); IG11, IG03, IG33, IG55 = _I[1, 1], _I[0, 3], _I[3, 3], _I[5, 5]

def poly(f):
    """Each neighbourhood as a parabola: linear x, linear y, xx, yy, xy."""
    k0, k1, k2 = _g, _g * _x, _g * _x * _x; c = lambda a, k, ax: correlate1d(a, k, axis=ax, mode='nearest')
    y0, y1, y2 = c(f, k0, 0), c(f, k1, 0), c(f, k2, 0)
    b1, bx, by, bxx, byy, bxy = c(y0, k0, 1), c(y0, k1, 1), c(y1, k0, 1), c(y0, k2, 1), c(y2, k0, 1), c(y1, k1, 1)
    return np.stack([bx * IG11, by * IG11, b1 * IG03 + bxx * IG33, b1 * IG03 + byy * IG33, bxy * IG55])

def shrink(f, s):
    if s == 1: return f
    sg = (1 / s - 1) * .5; return resize(gaussian_filter(f, sg, truncate=2.5, mode='mirror'), round(H * s), round(W * s))

def resize(f, h, w):
    y = (np.arange(h) + .5) * f.shape[0] / h - .5; x = (np.arange(w) + .5) * f.shape[1] / w - .5
    return map_coordinates(f, np.meshgrid(y, x, indexing='ij'), order=1, mode='nearest')

def edge(h, w):
    e = np.array([.14, .14, .4472, .4472, .4472]); a, b = np.ones(h), np.ones(w)
    for v in (a, b): v[:5] *= e; v[-5:] *= e[::-1]
    return np.outer(a, b).astype(np.float32)

def pyramid(f): return [poly(shrink(f, s)) for s in (.25, .5, 1)]

def flow(P0, P1):
    fx = fy = None
    for R0, R1 in zip(P0, P1):
        h, w = R0.shape[1:]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); E = edge(h, w)
        fx, fy = (np.zeros((h, w), np.float32),) * 2 if fx is None else (resize(fx, h, w) * 2, resize(fy, h, w) * 2)
        for _ in range(3):
            X, Y = xx + fx, yy + fy; inside = (X >= 0) & (Y >= 0) & (X < w - 1) & (Y < h - 1)
            S = np.stack([map_coordinates(c, [Y, X], order=1, mode='nearest') for c in R1])
            a11 = np.where(inside, (R0[2] + S[2]) * .5, R0[2]); a22 = np.where(inside, (R0[3] + S[3]) * .5, R0[3]); a12 = np.where(inside, (R0[4] + S[4]) * .25, R0[4] * .5)
            bx = np.where(inside, (R0[0] - S[0]) * .5, 0) + a11 * fx + a12 * fy; by = np.where(inside, (R0[1] - S[1]) * .5, 0) + a12 * fx + a22 * fy
            a11, a12, a22, bx, by = (v * E for v in (a11, a12, a22, bx, by))
            u = lambda v: uniform_filter(v, 15, mode='nearest')
            g11, g12, g22, h1, h2 = u(a11 * a11 + a12 * a12), u((a11 + a22) * a12), u(a22 * a22 + a12 * a12), u(a11 * bx + a12 * by), u(a12 * bx + a22 * by)
            d = 1 / (g11 * g22 - g12 * g12 + 1e-3); fx, fy = (g22 * h1 - g12 * h2) * d, (g11 * h2 - g12 * h1) * d
    return fx, fy

PTS = np.stack([XS.ravel(), YS.ravel()], 1).astype(np.float64); KEEP = ~CAP[YS, XS].ravel(); Pz = PTS[KEEP, 0] + 1j * PTS[KEEP, 1]
def camera(fx, fy, rng):
    """Pan, zoom and roll that explain most points (z -> a z + b), the rest is what moves by itself."""
    q = Pz + fx[YS, XS].ravel()[KEEP] + 1j * fy[YS, XS].ravel()[KEEP]; i, j = rng.integers(0, len(Pz), (2, 300)); ok = np.abs(Pz[i] - Pz[j]) > 20; i, j = i[ok], j[ok]
    a = (q[i] - q[j]) / (Pz[i] - Pz[j]); b = q[i] - a * Pz[i]; inl = np.abs(a[:, None] * Pz + b[:, None] - q) < .8; m = inl[inl.sum(1).argmax()]
    for _ in range(3):
        if m.sum() < 3: return 1 + 0j, 0j
        p, r = Pz[m], q[m]; pc, rc = p.mean(), r.mean(); a = np.vdot(p - pc, r - rc) / np.vdot(p - pc, p - pc); b = rc - a * pc; m = np.abs(a * Pz + b - q) < .8
    return a, b

def part(job):
    frames, start = job; rng = np.random.default_rng(start); out = []; last = pyramid(frames[0].astype(np.float32))
    for n in range(1, len(frames)):
        now = pyramid(frames[n].astype(np.float32)); fx, fy = flow(last, now); a, b = camera(fx, fy, rng); z = XX + 1j * YY; g = a * z + b - z
        res = np.hypot(fx - g.real, fy - g.imag); mov = (res > .5) & ~CAP; out.append((abs(a), np.degrees(np.angle(a)), np.abs(g).mean(), mov.sum() / (~CAP).sum())); last = now
    return out

def grey(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W)

def motion(F, workers=4):
    n = len(F); step = max(20, -(-n // (workers * 4))); jobs = [(F[i:i + step + 1], i) for i in range(0, n - 1, step)]
    with ProcessPoolExecutor(workers) as p: return np.array([r for part_ in p.map(part, jobs) for r in part_])

def measure(path):
    F = grey(path); D = motion(F); scale, rot, glob, loc = D.T; N = len(D); cam = np.maximum(glob, np.abs(scale - 1) * 90)
    dead = (cam <= .08) & (loc <= .01); runs = [0]
    for x in dead: runs.append(runs[-1] + 1 if x else 0)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=36:64:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    V = np.frombuffer(raw, np.uint8).reshape(-1, 64, 36, 3); hist = np.array([np.concatenate([np.histogram(f[..., c], 16, (0, 256))[0] for c in range(3)]) / f[..., 0].size for f in V])
    d1 = np.abs(hist[1:] - hist[:-1]).sum(1); d8 = np.abs(hist[8:] - hist[:-8]).sum(1); ev = []; i = 0
    while i < len(d8):
        if d8[i] > .9:
            j = i
            while j < len(d8) and d8[j] > .9: j += 1
            seg = d1[i:j + 8]; ev.append((round(i / FPS, 2), 'cut' if seg.max() / max(seg.sum(), 1e-6) > .5 else 'soft')); i = j + 8
        else: i += 1
    rows = [('anything moving %', 100 * np.mean((cam > .08) | (loc > .01)), '>=', 95), ('movement besides the camera %', 100 * np.mean(loc > .01), '>=', 91),
            ('dead frames %', 100 * np.mean(dead), '<=', 4.5), ('longest dead stretch s', max(runs) / FPS, '<=', .7), ('average moving area %', 100 * loc.mean(), '>=', 30),
            ('seconds per new composition', N / FPS / max(len(ev), 1), '<=', 2.2), ('hard cuts', sum(k == 'cut' for _, k in ev), '<=', 2)]
    more = [('camera roll frames %', 100 * np.mean(np.abs(rot) > .03), '>=', 25), ('pull-back frames %', 100 * np.mean(scale < .9992), '>=', 14)]
    row = lambda r: {'name': r[0], 'value': round(float(r[1]), 2), 'target': f'{r[2]} {r[3]}', 'pass': bool(r[1] >= r[3] if r[2] == '>=' else r[1] <= r[3])}
    gate = [row(r) for r in rows]; return {'frames': N + 1, 'pass': all(r['pass'] for r in gate), 'gate': gate, 'advice': [row(r) for r in more], 'changes': ev, 'moving_by_second': [round(float(100 * loc[k:k + FPS].mean()), 1) for k in range(0, N, FPS)]}

def self_test():
    """Known movements: the same textured picture panned, zoomed, rolled, held still, and with one moving patch."""
    rng = np.random.default_rng(1); T = gaussian_filter(rng.random((900, 700)), 3); T = ((T - T.min()) / np.ptp(T) * 255); bad = 0
    def shot(dx=0, dy=0, s=1, r=0, patch=0):
        c, d = np.cos(np.radians(r)) / s, np.sin(np.radians(r)) / s; X, Y = XX - W / 2 - dx, YY - H / 2 - dy
        f = map_coordinates(T, [450 - d * X + c * Y, 350 + c * X + d * Y], order=1)
        if patch: f = f.copy(); p = int(patch); f[60:140, 40 + p:120 + p] = T[60:140, 40:120]
        return f.astype(np.uint8)
    for name, kw, want in (('still', {}, (1, 0, 0, 0)), ('pan 2 px', dict(dx=2), (1, 0, 2, 0)), ('zoom 1 %', dict(s=1.01), (1.01, 0, None, 0)), ('roll 0.5 deg', dict(r=.5), (1, .5, None, 0)), ('patch moves 3 px', dict(patch=3), (1, 0, 0, None))):
        a = shot(patch=1e-9) if 'patch' in kw else shot(); s, r, g, l = part((np.stack([a, shot(**kw)]), 0))[0]; want_l = want[3]
        good = abs(s - want[0]) < .0015 and abs(abs(r) - want[1]) < .04 and (want[2] is None or abs(g - want[2]) < .1) and (l < .01 if want_l == 0 else .08 < l < .3); bad += not good
        print(f"{'PASS' if good else 'FAIL'}  {name:18s} zoom {s:.4f}  roll {r:+.3f}  camera {g:.3f} px  moving area {100 * l:.1f} %")
    return bad

if __name__ == '__main__':
    if '--self-test' in sys.argv: sys.exit(bool(self_test()))
    r = measure(sys.argv[1])
    for q in r['gate']: print(f"{'PASS' if q['pass'] else 'FAIL'}  {q['name']:32s}{q['value']:8.2f}   (target {q['target']})")
    for q in r['advice']: print(f"{'ok  ' if q['pass'] else 'low '}  {q['name']:32s}{q['value']:8.2f}   (advice {q['target']})")
    print('changes', r['changes']); print('moving area by second', r['moving_by_second'])
    if '--json' in sys.argv: json.dump(r, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    sys.exit(0 if r['pass'] else 2)
