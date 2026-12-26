"""ZTF J161109.33+554051.9: the clock of the pulsating star against the clock of the close binary (6.33-hour orbit).

usage: python two_clocks.py [number of random draws, default 100]
Reads j1611_ztf.csv. Both clocks get their own free delay (cos, sin) at one common outer period and their own steady drift."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(v, '1')   # one thread is much faster here
import sys, os
from timing import *

here = os.path.dirname(os.path.abspath(__file__)); PULSE, BINARY = 'a pulsation', 'b binary'
BEATS = [[23.307432, (1, 2, 3), PULSE], [3.790059, (1, 2, 3, 4, 6), BINARY], [23.98305, (1,), PULSE]]   # the third is a weak extra beat
OWN = [(PULSE,), (BINARY,)]; DATA = load(os.path.join(here, 'j1611_ztf.csv'))


def new(drifting=OWN): X = Star(DATA, BEATS, floor=.012); X.orbit, X.delay, X.drifting = 178.9, np.array([[4., -197.], [-50., 208.]]), drifting; return X


def model():
    """both clocks fitted together; returns the model and its last fit"""
    X = new()
    for _ in range(4): X.tune(3); X.take(X.fit(X.orbit, X.delay))
    X.solve(3); q = X.fit(X.orbit, X.delay); X.take(q); X.solve(1); return X, q


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 100; X, q = model(); a, b = q['delay']; w = X.ok/X.e; k = len(BEATS)+1+len(OWN)
    C = q['cov'][k:, k:]; u = a/np.hypot(*a); v = np.array([-u[1], u[0]]); ang = lambda z: np.degrees(np.arctan2(z[1], z[0])) % 360; D, eD = q['drift'], q['e_drift']
    print(f"pulse {86400/q['freq'][0]:.4f} s; binary orbit {24/q['freq'][1]:.5f} h; {int(X.ok.sum())} points, chi-square {q['chi2']:.1f}")
    print(f"outer orbit {q['orbit']:.2f} +- {q['e_orbit']:.2f} d")
    print(f"pulsation: {np.hypot(*a):.1f} +- {np.sqrt(u@C[:2,:2]@u):.1f} s at {ang(a):.0f} deg;  binary: {np.hypot(*b):.1f} +- {np.sqrt(u@C[2:,2:]@u):.1f} s at {ang(b):.0f} deg, {(ang(b)-ang(a)) % 360:.0f} deg from the pulsation (180 = opposite)")
    print(f"binary along the pulsation's direction {b@u:.1f} +- {np.sqrt(u@C[2:,2:]@u):.1f} s, across {b@v:.1f} +- {np.sqrt(v@C[2:,2:]@v):.1f} s")
    print(f"steady drift in s per (1000 d)^2: pulsation {D[0]:.0f} +- {eD[0]:.0f} (beat changes by {2*D[0]/1e6/86400*365.25*1e6:.2f} parts per million a year), binary {D[1]:.0f} +- {eD[1]:.0f}")
    def refit(drifting):
        Y = new(drifting); Y.beats = [list(z) for z in X.beats]; Y.orbit, Y.delay = X.orbit, X.delay
        for _ in range(3): z = Y.fit(Y.orbit, Y.delay, weight=w); Y.take(z)
        return z
    for label, drifting in (('none', []), ('pulsation only', OWN[:1]), ('both the same', [(PULSE, BINARY)]), ('each its own', OWN)):
        z = refit(drifting); A, B = z['delay']; print(f"   drift {label:15s} chi-square {z['chi2']:.1f}; orbit {z['orbit']:.2f} d; drifts {z['drift'].round(0)}; pulsation {np.hypot(*A):.0f} s, binary {np.hypot(*B):.0f} s, {(ang(B)-ang(A)) % 360:.0f} deg apart, along {-(A@B)/np.hypot(*A):.0f} s")
    chi = lambda z: X.fit(X.orbit, free_orbit=False, weight=w, hold=np.array([a, z]))['chi2']
    print("chi-square with the binary's clock: opposite, same size %.1f; steady %.1f; same direction %.1f; free %.1f" % tuple(chi(z) for z in (-a, 0*a, a, b)))
    amp = X.c[X.zero.shape[1]+6*3:]
    for i, h in enumerate(BEATS[1][1]): c, s = amp[6*i:6*i+3], amp[6*i+3:6*i+6]; print(f"   binary, harmonic {h} of 6.33 h: " + ', '.join(f"{B} {1000*z:.1f}" for B, z in zip(X.bands, np.hypot(c, s))) + ' mmag')
    F = np.arange(1/3000, 1/20, 1/12000); Y = new(); Y.orbit, Y.delay, Y.drift = X.orbit, np.array([a, 0*a]), D.copy(); Y.tune(3); Z = Y.scan(F, BINARY); o = np.argsort(-Z)
    print(f"binary's clock alone, blind scan of 20 to 3,000 d: strongest at {1/F[o[0]]:.1f} d (drop {Z[o[0]]:.1f}); at the pulsation's period {Z[abs(F-1/X.orbit).argmin()]:.1f}")
    rng = np.random.default_rng(5); top = []; night = np.floor(Y.t-.2).astype(int); U, inv = np.unique(night, return_inverse=True)
    for _ in range(N):                                    # each night's leftovers get a random sign: keeps nights whole, destroys any repeating delay
        top.append(Y.scan(F, BINARY, r=Y.r*rng.choice([-1, 1], len(U))[inv]))
    top = np.array(top)
    if N: print(f"with random signs per night: highest drop anywhere {np.sort(top.max(1))[-3:].round(1)}, at the pulsation's period {np.sort(top[:, abs(F-1/X.orbit).argmin()])[-3:].round(1)} (three largest of {N})")
    Q = []
    for _ in range(N):
        m = np.bincount(rng.integers(len(U), size=len(U)), minlength=len(U))[inv]; Q.append(X.fit(X.orbit, X.delay, weight=w*np.sqrt(m)))
    if N:
        P = np.array([z['orbit'] for z in Q]); A = np.array([z['delay'] for z in Q]); G = np.array([z['drift'] for z in Q]); s = np.hypot(*A[:, 0].T); al, ac = A[:, 1]@u, A[:, 1]@v; r = -al/s
        print(f"nights drawn again ({N}): outer orbit +- {P.std():.2f} d; pulsation {s.mean():.1f} +- {s.std():.1f} s; binary along {al.mean():.1f} +- {al.std():.1f}, across {ac.mean():.1f} +- {ac.std():.1f} s; opposite direction in {(al<0).mean():.0%}")
        print(f"   drifts: pulsation {G[:,0].mean():.0f} +- {G[:,0].std():.0f}, binary {G[:,1].mean():.0f} +- {G[:,1].std():.0f} s per (1000 d)^2")
        print(f"mass of the pulsator over mass of the binary: {-(b@u)/np.hypot(*a):.2f}; draws {r.mean():.2f} +- {r.std():.2f} (16-84%: {np.percentile(r,16):.2f} to {np.percentile(r,84):.2f}, 2.5-97.5%: {np.percentile(r,2.5):.2f} to {np.percentile(r,97.5):.2f})")
    for M in (.8, 1., 1.2, 1.5): print(f"   pulsator of {M} Suns: the binary has at least {least_mass(np.hypot(*a), q['orbit'], M):.2f} Suns")


if __name__ == '__main__': main()
