"""1:1 resonance classifier (v3, turning-point method).
The 1:1 angle phi (phi* for retrograde orbits) is smoothed with a running mean of exp(i phi) over SM yr, to remove
orbital-period terms, and unwrapped. A zig-zag pass with hysteresis R deg finds its turning points. A leg between
two turning points that sweeps < 360 deg is a libration half-cycle; a leg sweeping >= 360 deg, or the open legs at
the ends of the run, is circulation. Each full libration cycle (two consecutive half-cycles) is typed by the raw phi
it covers: Trojan L4/L5 (avoids 0 and 180 deg), horseshoe H (avoids 0), quasi-satellite Q (avoids 180),
compound X (reaches both). Samples whose mean a over the cycle differs from the planet's by > 6 % are not
co-orbital ('-'). Output per sample: one of 4 5 H Q X C - (lowercase for retrograde).
"""
import numpy as np

SM_DEF = {1: 40, 2: 60, 3: 150, 4: 250}
R_DEF = 40.0


def angles(a, e, inc, M, Om, w, j, P):
    lam = (Om + w + M) % (2 * np.pi)
    r = np.mean(inc[:, j] > np.pi / 2) > 0.5
    if r:
        phi = ((M[:, j] + w[:, j] - Om[:, j]) - lam[:, P] - 2 * w[:, j]) % (2 * np.pi)
    else:
        phi = (lam[:, j] - lam[:, P]) % (2 * np.pi)
    return phi, r


def smooth_unwrap(phi, n):
    z = np.exp(1j * phi)
    if n > 1:
        z = np.convolve(z, np.ones(n) / n, mode='same')
    return np.unwrap(np.angle(z))


def turning_points(u, R):
    R = np.radians(R)
    tp = []
    imax = imin = 0; direction = 0
    for i in range(1, len(u)):
        if direction == 0:
            if u[i] > u[imax]: imax = i
            if u[i] < u[imin]: imin = i
            if u[imax] - u[i] > R: tp.append(imax); direction = -1; imin = i
            elif u[i] - u[imin] > R: tp.append(imin); direction = 1; imax = i
        elif direction == 1:
            if u[i] > u[imax]: imax = i
            elif u[imax] - u[i] > R: tp.append(imax); direction = -1; imin = i
        else:
            if u[i] < u[imin]: imin = i
            elif u[i] - u[imin] > R: tp.append(imin); direction = 1; imax = i
    return tp


def classify(t, phi, a_obj, a_pl, e_obj, retro, SM, R=R_DEF):
    dt = t[1] - t[0]
    n = len(t)
    bad = (~np.isfinite(a_obj)) | (e_obj >= 1)
    if bad.any():
        nb = np.argmax(bad)  # treat everything after first escape as non-co-orbital
    else:
        nb = n
    lab = np.array(['C'] * n)
    lab[nb:] = '-'
    ph = np.where(np.isfinite(phi), phi, 0.0)
    u = smooth_unwrap(ph[:nb], max(1, int(SM / dt))) if nb > 2 else np.zeros(nb)
    tp = turning_points(u, R) if nb > 2 else []
    legs = [(tp[k], tp[k + 1]) for k in range(len(tp) - 1)]
    libleg = [abs(u[j] - u[i]) < 2 * np.pi for i, j in legs]
    for k in range(len(legs) - 1):
        if libleg[k] and libleg[k + 1]:
            i0, i1 = legs[k][0], legs[k + 1][1]
            seg = slice(i0, i1 + 1)
            if abs(np.mean(a_obj[seg]) / np.mean(a_pl[seg]) - 1) > 0.06:
                lab[seg] = '-'; continue
            occ = np.zeros(36, bool); occ[(np.degrees(ph[seg]) // 10).astype(int) % 36] = True
            z = occ[35] or occ[0]; h = occ[17] or occ[18]
            if not z and not h:
                s = '4' if np.degrees(np.angle(np.mean(np.exp(1j * ph[seg])))) % 360 < 180 else '5'
            elif not z: s = 'H'
            elif not h: s = 'Q'
            else: s = 'X'
            lab[seg] = s
    # non-co-orbital where a far from planet even if circulating
    far = np.abs(a_obj / a_pl - 1) > 0.15
    lab[(lab == 'C') & far] = '-'
    if retro:
        lab = np.char.lower(lab)
    return lab


def runs(lab, t, CO=set('45HQXhqx')):
    """Contiguous co-orbital episodes: list of (t_start, t_end, types)."""
    out = []; i = 0; n = len(lab)
    while i < n:
        if lab[i] in CO:
            j = i
            while j + 1 < n and lab[j + 1] in CO: j += 1
            out.append((t[i], t[j], ''.join(sorted(set(lab[i:j + 1])))))
            i = j + 1
        else:
            i += 1
    return out
