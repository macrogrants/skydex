"""Blind search of Gaia DR4 (G), of ZTF (g and r together) and of all three bands together, from 20 to 720 cycles a day (2 to 72 minutes),
then one period for both. For WDJ0630-0135, ZTF alone does not find the period; the search of all bands together does. Usage: check_periods.py epochs.csv [number of shuffles, default 3] [star ...]
Strength = n ln(chi2 of a constant / chi2 of the wave), that is twice the gain in log-likelihood, noise level left free."""
import sys, numpy as np, pandas as pd; from scipy.fft import rfft
D = pd.read_csv(sys.argv[1], dtype={'set': str}); NS = int(sys.argv[2]) if len(sys.argv) > 2 else 3; T0 = 58200.

def bands(x):                      # list of (time, magnitude about the median, weight) for each survey and band
    out = {}
    for (s, b), g in x.groupby(['survey', 'band']):
        if b in ('BP', 'RP'): continue
        y = (g.mag - g.groupby(g['set'].fillna('')).mag.transform('median')).to_numpy(); sc = 1.4826*np.median(np.abs(y)); k = np.abs(y) < 5*sc
        e = g.err.to_numpy(); w = 1/(e**2 + (.5*sc)**2); out[s, b] = (g.mjd_tdb.to_numpy()[k] - T0, y[k], w[k]/w[k].sum())
    return out

def blind(B, f0=20., f1=720., os=3, N=2**25):   # sine with free mean at every frequency, by FFT on a fine time grid
    tot = 0; a = min(b[0].min() for b in B); span = (max(b[0].max() for b in B) - a)*os; N = N if N/span > 4.1*f1 else 2*N; dt = span/N; i0, i1 = int(f0*span), int(f1*span)
    for t, y, w in B:
        j = np.round((t - a)/dt).astype(int); y = y - (w*y).sum(); g = np.zeros(N, np.float32)
        np.add.at(g, j, w*y); Y = rfft(g, workers=4)[i0:i1].astype(np.complex64); g[:] = 0; np.add.at(g, j, w); W = rfft(g, workers=4); W2 = W[2*i0:2*i1:2].astype(np.complex64); W = W[i0:i1].astype(np.complex64)
        C, S = W.real, -W.imag; YC, YS = Y.real, -Y.imag; CC = .5*(1 + W2.real) - C*C; SS = .5*(1 - W2.real) - S*S; CS = -.5*W2.imag - C*S
        p = (SS*YC**2 + CC*YS**2 - 2*CS*YC*YS)/(CC*SS - CS**2)/(w*y*y).sum(); tot = tot - len(t)*np.log(1 - np.clip(p, 0, .9999))
    return np.arange(i0, i1)/span, tot

def wave(b, f, terms=(1,)):        # exact least squares; returns strength, half amplitude, phase of maximum, errors
    t, y, w = b; X = np.column_stack([np.ones(len(t))] + [g(2*np.pi*k*f*t) for k in terms for g in (np.cos, np.sin)]); q = np.sqrt(w)
    c = np.linalg.lstsq(X*q[:, None], y*q, rcond=None)[0]; r = y - X@c; s2 = (w*r*r).sum()*len(t)/(len(t) - X.shape[1]); C = np.linalg.inv((X*q[:, None]).T@(X*q[:, None]))*s2/len(t)*1.
    A = np.hypot(c[1], c[2]); eA = np.sqrt((C[1, 1] + C[2, 2])/2); y0 = y - (w*y).sum(); return len(t)*np.log((w*y0*y0).sum()/(w*r*r).sum()), A, np.arctan2(-c[2], -c[1])/2/np.pi % 1, eA, eA/A/2/np.pi

if __name__ == '__main__':
    rng = np.random.default_rng(1); only = sys.argv[3:]
    for star, x in D.groupby('star', sort=False):
        if only and star not in only: continue
        B = bands(x); G = [B['Gaia', 'G']]; Z = [v for k, v in B.items() if k[0] == 'ZTF']; print('\n' + star)
        for nm, S in (('Gaia', G), ('ZTF', Z), ('ZTF g', [B['ZTF', 'g']]), ('ZTF r', [B['ZTF', 'r']]), ('all', G + Z)):
            f, p = blind(S); j = p.argmax(); at = '' if nm in ('Gaia', 'all') else f'; at the Gaia period {p[np.abs(f - fb) < .003].max():.0f}'; near = np.abs(f - f[j]) < .02; p2 = np.where(near, 0, p); k = p2.argmax(); hi = []
            for _ in range(NS):
                q = [(t, y[i], w[i]) for t, y, w in S for i in [rng.permutation(len(t))]]; hi.append(blind(q)[1].max())
            print(f'  {nm:6s}{sum(len(b[0]) for b in S):5d} points, best period {86400/f[j]:.3f} s, strength {p[j]:.0f}; next {86400/f[k]:.3f} s ({f[k]-f[j]:+.3f} a day), {p[k]:.0f}{at}; shuffled data at most {max(hi):.0f} in {NS}', flush=True)
            if nm == 'Gaia': fb = f[j]
        F = fb + np.arange(-2e-3, 2e-3, 2e-6); J = sum(np.array([wave(b, q)[0] for q in F]) for b in G + Z); f = F[J.argmax()]; ok = F[J > J.max() - 1]
        print(f'  together {86400/f:.5f} +- {(ok.max()-ok.min()+2e-6)/2*86400/f**2:.5f} s = {1440/f:.5f} min, {f:.6f} a day, strength {J.max():.0f}')
        for (s, b), v in B.items():
            g, A, ph, eA, eph = wave(v, f); d = wave(v, f, (1, .5))[0] - g; h = wave(v, f, (1, 2))[0] - g; print(f'     {s} {b}: half amplitude {1000*A:.1f} +- {1000*eA:.1f} thousandths of a mag, maximum at {ph:.3f} +- {eph:.3f}; extra strength from a doubled period {d:.1f}, from a second wave {h:.1f}')
