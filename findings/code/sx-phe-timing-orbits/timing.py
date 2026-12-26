"""Pulse timing: how early or late does the wave of a pulsating star arrive, and does that repeat?

usage: python timing.py <light curve csv> <pulse period in seconds> [drift]
The csv has: time (BJD TDB minus 2,459,500), mag, err, band, set (one number per ZTF object; each has its own zero point).
Every point is used at once. The model is a wave of three harmonics (own size and shape in each band) run on a clock
that is late by  A cos(2 pi t/P) + B sin(2 pi t/P)  seconds, plus a constant for each set. A steady change of the beat
(late by  D (t/1000 days)^2  seconds, D negative when the beat gets shorter) is fitted only where asked for.
"""
import sys, csv
import numpy as np
from scipy.optimize import least_squares

AU = 499.004784                       # light-seconds per astronomical unit
YEAR = 365.25
mad = lambda x: 1.4826*np.median(abs(x-np.median(x)))


def load(path, name=None):
    rows = [r for r in csv.DictReader(open(path)) if name is None or r['name'] == name]
    t, m, e = (np.array([float(r[k]) for r in rows]) for k in ('time', 'mag', 'err'))
    band = np.array([r.get('band', 'G') for r in rows]); s = np.array([int(r.get('set', 0)) for r in rows])
    return t, m, e, band, s


class Star:
    """beats: list of (frequency per day, tuple of harmonics, group); all beats of one group share one delay"""

    def __init__(self, data, beats, floor=.004):
        self.t, self.m, self.e0, band, s = data
        self.bands = list(dict.fromkeys(band)); sets = np.unique(s)
        self.zero = (s[:, None] == sets).astype(float)
        self.inband = (band[:, None] == np.array(self.bands)).astype(float); self.band = band
        self.e0 = np.hypot(self.e0, floor); self.e = self.e0.copy(); self.ok = np.ones(len(self.t), bool)
        self.beats = [list(b) for b in beats]; self.groups = sorted({b[2] for b in beats})
        self.delay = np.zeros((len(self.groups), 2)); self.orbit = None
        self.drift = np.zeros(len(self.groups)); self.drifting = []       # D of each group; which D are fitted: a list of tuples, groups in one tuple share one D

    def swing(self, group, orbit=None, delay=None):
        orbit = orbit or self.orbit; d = (self.delay if delay is None else delay)[self.groups.index(group)]
        if orbit is None: return 0*self.t
        x = 2*np.pi*self.t/orbit; return d[0]*np.cos(x)+d[1]*np.sin(x)

    def late(self, group, orbit=None, delay=None, drift=None):
        return self.swing(group, orbit, delay)+(self.drift if drift is None else drift)[self.groups.index(group)]*(self.t/1000)**2

    def design(self, freq=None, orbit=None, delay=None, drift=None):
        cols = [self.zero]
        for j, (f, harmonics, group) in enumerate(self.beats):
            f = f if freq is None else freq[j]; x = 2*np.pi*((f*(self.t-self.late(group, orbit, delay, drift)/86400)) % 1)
            for h in harmonics: cols += [self.inband*np.cos(h*x)[:, None], self.inband*np.sin(h*x)[:, None]]
        A = np.hstack(cols); return A[:, abs(A).sum(0) > 0]

    def solve(self, rounds=4):
        """wave shape at the present clock; errors scaled per set to the scatter left, points beyond 4 sigma dropped"""
        for _ in range(rounds):
            A = self.design(); w = self.ok/self.e
            self.c = np.linalg.lstsq(A*w[:, None], self.m*w, rcond=None)[0]; self.r = self.m-A@self.c
            for k in range(self.zero.shape[1]):
                q = self.zero[:, k] > 0; self.e[q] = self.e0[q]*max(1, mad(self.r[q]/self.e0[q])); self.ok[q] = abs(self.r[q]) < 4*self.e[q]
        self.A = A; return self

    def slope(self, j):
        """change of brightness per second of delay for beat j"""
        f, harmonics, group = self.beats[j]; d = 1.; old = self.late(group); g = self.groups.index(group)
        x0, x1 = (2*np.pi*((f*(self.t-(old+s)/86400)) % 1) for s in (-d, d)); nb = len(self.bands)
        p = self.zero.shape[1]+sum(2*nb*len(b[1]) for b in self.beats[:j]); y = np.zeros(len(self.t))
        for h in harmonics:
            a, b = self.inband@self.c[p:p+nb], self.inband@self.c[p+nb:p+2*nb]; p += 2*nb
            y += (a*(np.cos(h*x1)-np.cos(h*x0))+b*(np.sin(h*x1)-np.sin(h*x0)))/(2*d)
        return y

    def _project(self, extra):
        w = 1/self.e[self.ok]; N = np.column_stack([self.A[self.ok]]+[x[self.ok] for x in extra])*w[:, None]
        Q, _ = np.linalg.qr(N[:, abs(N).sum(0) > 0]); y = self.r[self.ok]*w; return Q, y-Q@(Q.T@y), w

    def bend(self): return [sum(self.slope(j) for j, b in enumerate(self.beats) if b[2] in T)*(self.t/1000)**2 for T in self.drifting]

    def tune(self, rounds=5):
        for _ in range(rounds):
            self.solve(); S = np.column_stack([self.slope(j)*self.t for j in range(len(self.beats))]+self.bend())
            Q, y, w = self._project([]); P = S[self.ok]*w[:, None]; P = P-Q@(Q.T@P); a = np.linalg.lstsq(P, y, rcond=None)[0]
            for j, b in enumerate(self.beats): b[0] -= a[j]*b[0]/86400
            for x, T in zip(a[len(self.beats):], self.drifting): self.drift[[self.groups.index(g) for g in T]] += x
        return self.solve()

    def scan(self, F, group=None, r=None):
        """drop in chi-square for a repeating delay at each trial orbit frequency F (per day)"""
        js = [j for j, b in enumerate(self.beats) if group is None or b[2] == group]
        S = [self.slope(j) for j in range(len(self.beats))]; Q, y, w = self._project([s*self.t for s in S]+self.bend())
        if r is not None: y = r[self.ok]*w; y = y-Q@(Q.T@y)
        v = sum(S[j] for j in js)[self.ok]*w; T = self.t[self.ok]; out = np.zeros(len(F))
        for i, f in enumerate(F):
            P = np.column_stack([np.cos(2*np.pi*f*T)*v, np.sin(2*np.pi*f*T)*v]); P -= Q@(Q.T@P); b = P.T@y
            out[i] = b@np.linalg.solve(P.T@P, b)
        return out

    def fit(self, orbit, start=None, free_orbit=True, weight=None, hold=None):
        """full fit: beat frequencies, orbit period, drifts (if any) and one delay (cos, sin) per group. hold: fixed delays instead"""
        n = len(self.beats); o = n+free_orbit; m = o+len(self.drifting); f0 = np.array([b[0] for b in self.beats]); g = len(self.groups)
        w = self.ok/self.e if weight is None else weight
        def unpack(p):
            D = self.drift.copy()
            for x, T in zip(p[o:m], self.drifting): D[[self.groups.index(h) for h in T]] += 100*x
            return f0+p[:n]*1e-6, (orbit*(1+.01*p[n]) if free_orbit else orbit), (p[m:].reshape(g, 2)*100 if hold is None else np.asarray(hold)), D
        def res(p):
            A = self.design(*unpack(p))*w[:, None]; c = np.linalg.lstsq(A, self.m*w, rcond=None)[0]; return self.m*w-A@c
        p = np.zeros(m) if hold is not None else np.r_[np.zeros(m), (np.zeros((g, 2)) if start is None else np.asarray(start)).ravel()/100]
        s = least_squares(res, p, x_scale=.1, max_nfev=25); f, P, d, D = unpack(s.x)
        E = np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))) if s.jac.size else np.zeros(0)
        return dict(freq=f, orbit=P, delay=np.array(d), drift=D, e_drift=100*E[o:m], chi2=2*s.cost, e_orbit=orbit*.01*E[n] if free_orbit else 0, e_delay=100*E[m:].reshape(g, 2) if hold is None else None, cov=np.linalg.pinv(s.jac.T@s.jac)*1e4 if hold is None else None)

    def take(self, q):
        for b, f in zip(self.beats, q['freq']): b[0] = f
        self.orbit, self.delay, self.drift = q['orbit'], q['delay'], q['drift']; return self


def least_mass(late, orbit, star=1.):
    """smallest companion (Suns) that swings a star of the given mass by this many light-seconds"""
    fm = (late/AU)**3/(orbit/YEAR)**2; lo, hi = 1e-4, 100.
    for _ in range(80):
        mid = (lo+hi)/2; lo, hi = (mid, hi) if mid**3/(star+mid)**2 < fm else (lo, mid)
    return lo


def measure(data, period, K=3, orbits=None, drift=False):
    """tune the beat, scan delays of 20 to 3,000 days, fit the best one; drift: fit a steady change of the beat too"""
    X = Star(data, [(86400/period, tuple(range(1, K+1)), 'star')]); X.drifting = [('star',)]*bool(drift); X.tune()
    F = np.arange(1/3000, 1/20, 1/12000); Z = X.scan(F); i = Z.argmax(); P = orbits or 1/F[i]
    for _ in range(3): q = X.fit(P, X.delay if X.orbit else None); X.take(q).solve(3); P = q['orbit']
    q = X.fit(P, X.delay); return X, F, Z, q


if __name__ == '__main__':
    X, F, Z, q = measure(load(sys.argv[1]), float(sys.argv[2]), drift='drift' in sys.argv)
    a, b = q['delay'][0]; size = np.hypot(a, b); far = abs(F-1/q['orbit']) > 6e-4
    print(f"pulse period {86400/q['freq'][0]:.4f} s; {X.ok.sum()} points; strength (chi-square drop) {Z.max():.0f}, next best period, yearly aliases included, {1/F[np.where(far, Z, 0).argmax()]:.0f} d with {Z[far].max():.0f}")
    print(f"delay repeats every {q['orbit']:.1f} +- {q['e_orbit']:.1f} d, {size:.0f} +- {q['e_delay'].mean():.0f} s to each side")
    if X.drifting: print(f"steady change of the beat: {q['drift'][0]:.0f} +- {q['e_drift'][0]:.0f} s per (1000 d)^2")
    print(f"companion of a 1.0-Sun star: at least {least_mass(size, q['orbit']):.2f} Suns")
