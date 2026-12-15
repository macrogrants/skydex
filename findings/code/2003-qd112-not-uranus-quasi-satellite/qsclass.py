"""Quasi-satellite detector for the 1:1 angle phi = lambda - lambda_planet (prograde orbits).
phi is smoothed with a running mean of exp(i phi) over SM yr (about one planetary period) to remove
short-period terms. A QS episode is a stretch with no passage of smoothed phi through 180 deg in which
phi crosses 0 at least 3 times (a Schmitt trigger with hysteresis H deg is used for the zero crossings),
i.e. at least one full libration cycle about 0, with mean a within AWIN of the planet's.
The episode runs from the first to the last zero crossing."""
import numpy as np

PL = {'U': 3, 'N': 4}
SM = {'U': 100.0, 'N': 170.0}
H = 2.0
AWIN = 0.03


def load(fwd, bwd):
    F = np.load(fwd, allow_pickle=True); B = np.load(bwd, allow_pickle=True)
    t = np.r_[B['t'][::-1], F['t'][1:]]
    qs = ('a', 'e', 'inc', 'lam') if 'lam' in F.files else ('a', 'e', 'inc', 'Om', 'w', 'M')
    D = {q: np.r_[B[q][::-1], F[q][1:]].astype(float) for q in qs}
    if 'lam' not in D:
        D['lam'] = D['Om'] + D['w'] + D['M']
    return t, D, F['names']


def phi_of(D, j, P):
    lam = D['lam']
    p = PL[P]
    return (lam[:, j] - lam[:, p] + np.pi) % (2 * np.pi) - np.pi


def smooth(phi, n):
    z = np.exp(1j * phi)
    if n > 1:
        k = np.ones(n) / n
        z = np.convolve(z, k, mode='same')
    return np.angle(z)


def episodes(t, phi_s, a, a_p, h=H, awin=AWIN):
    u = np.unwrap(phi_s)
    # passages through 180 deg: integer part of (u+pi)/2pi changes
    w = np.floor((u + np.pi) / (2 * np.pi))
    brk = np.where(np.diff(w) != 0)[0]
    bounds = [0] + list(brk + 1) + [len(t)]
    hr = np.radians(h)
    out = []
    for s0, s1 in zip(bounds[:-1], bounds[1:]):
        seg = phi_s[s0:s1]
        st = 0; zc = []
        for k, v in enumerate(seg):
            ns = 1 if v > hr else (-1 if v < -hr else st)
            if st != 0 and ns != st:
                zc.append(s0 + k)
            st = ns
        if len(zc) >= 3:
            i0, i1 = zc[0], zc[-1]
            ar = np.mean(a[i0:i1 + 1]) / np.mean(a_p[i0:i1 + 1])
            if abs(ar - 1) < awin:
                # turning points between consecutive zero crossings
                tps = []
                for z0, z1 in zip(zc[:-1], zc[1:]):
                    sl = phi_s[z0:z1 + 1]
                    k = np.argmax(np.abs(sl)); tps.append(float(np.degrees(sl[k])))
                hi_ = max(tps); lo_ = min(tps)
                out.append(dict(t0=float(t[i0]), t1=float(t[i1]), ncross=len(zc),
                                amp=float(np.degrees(np.max(np.abs(phi_s[i0:i1 + 1])))),
                                center=0.5 * (hi_ + lo_), half=0.5 * (hi_ - lo_), tps=tps,
                                arat=float(ar)))
    return out


def classify_all(t, D, names, Pzones=('U', 'N')):
    dt = t[1] - t[0]
    res = {}
    for j in range(5, D['a'].shape[1]):
        nm = str(names[j - 5])
        retro = np.median(D['inc'][:, j]) > np.pi / 2
        for P in Pzones:
            ph = phi_of(D, j, P)
            ok = np.isfinite(ph) & (D['e'][:, j] < 1) & (D['a'][:, j] > 0)
            i0 = np.searchsorted(t, 0.0)
            bad = np.where(~ok)[0]
            lo = bad[bad < i0].max() + 1 if np.any(bad < i0) else 0
            hi = bad[bad > i0].min() if np.any(bad > i0) else len(t)
            if hi - lo < 10:
                res[(nm, P)] = dict(episodes=[], retro=bool(retro)); continue
            ps = smooth(ph[lo:hi], max(1, int(SM[P] / dt)))
            eps = episodes(t[lo:hi], ps, D['a'][lo:hi, j], D['a'][lo:hi, PL[P]])
            res[(nm, P)] = dict(episodes=eps, retro=bool(retro))
    return res
