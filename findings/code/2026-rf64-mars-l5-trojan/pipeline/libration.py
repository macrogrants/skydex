"""Libration test used for every classification in this finding.
A 'librating tadpole episode' is a stretch of phi = lambda - lambda_Mars that (1) stays on one side
(L4: 0 < phi < 180; L5: 180 < phi < 360) and (2) oscillates: the 150-yr running mean of phi has at
least 4 alternating turning points (2 full cycles) separated by >= 3 deg. A slow one-way drift, which is
what an object with a close to Mars's but no resonance does (massless-Mars control), fails (2)."""
import numpy as np

def smooth(x, w=15):
    k = np.ones(w) / w
    xp = np.concatenate([np.full(w // 2, x[0]), x, np.full(w - 1 - w // 2, x[-1])])
    return np.convolve(xp, k, mode='valid')

def turning_points(y, tol=3.0):
    """zig-zag filter: indices of alternating extrema of y whose successive differences are >= tol"""
    tp = []
    ext = 0; direction = 0  # +1 rising, -1 falling, 0 unknown
    for i in range(1, len(y)):
        if direction == 0:
            if y[i] - y[ext] >= tol: direction = 1; tp.append(ext); ext = i
            elif y[ext] - y[i] >= tol: direction = -1; tp.append(ext); ext = i
            elif (y[i] > y[ext] and False): ext = i
        elif direction == 1:
            if y[i] >= y[ext]: ext = i
            elif y[ext] - y[i] >= tol: tp.append(ext); direction = -1; ext = i
        else:
            if y[i] <= y[ext]: ext = i
            elif y[i] - y[ext] >= tol: tp.append(ext); direction = 1; ext = i
    tp = tp[1:]  # the first point is the series start, not a true extremum
    return np.array(tp, int)

def episodes(t, phi, ok=None, min_tp=4):
    """Return list of (side, t_start, t_end, n_turning, phi_min, phi_max, mean_period) for librating tadpole episodes."""
    phi = np.asarray(phi, float)
    if ok is None: ok = np.isfinite(phi)
    out = []
    for side, lo, hi in (('L4', 0.0, 180.0), ('L5', 180.0, 360.0)):
        m = ok & (phi > lo) & (phi < hi)
        i = 0; n = len(phi)
        while i < n:
            if not m[i]: i += 1; continue
            j = i
            while j + 1 < n and m[j + 1]: j += 1
            seg = phi[i:j + 1]
            if len(seg) >= 30:
                s = smooth(seg)
                tp = turning_points(s)
                if len(tp) >= min_tp:
                    per = 2 * np.mean(np.diff(t[i:j + 1][tp])) if len(tp) > 1 else np.nan
                    out.append((side, float(t[i]), float(t[j]), int(len(tp)), float(seg.min()), float(seg.max()), float(per)))
            i = j + 1
    return out

def state_at(t, eps, t0=0.0):
    for e in eps:
        if e[1] <= t0 <= e[2]:
            return e
    return None
