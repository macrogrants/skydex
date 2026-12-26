"""Could a steady hot star next to a separate source without lines give the same spectra? That source (a spinning or accreting compact star, or a close pair) would then carry the 298-second light wave.
Run in this folder:  uv run --with numpy python check_blend.py          (under a minute; reads the same tables as check_spectrum.py, writes nothing)
All 20 exposures are fitted one by one with the hydrogen lines of pure-hydrogen models of log g 5.5, 20,000 to 36,000 K. The two explanations have the same star otherwise:
  1  the star changes temperature:  T = T0 + T1 cos(phase), no extra light
  2  the star is steady and lineless light carries the whole wave:  extra / star = (1 + a cos(phase)) / (1 - a) - 1, zero at light minimum; a = half-size of the light wave
  3  as 2, but the lineless light carries only a part of the wave
Phase 0 is the light maximum that ZTF predicts. "Colour" k: extra / star goes as wavelength to the power -k. The wave itself (0.49 mag in g, 0.42 in r) asks for k of about +0.7; k = -2.8 to -3.5 is light that is flat in wavelength."""
import numpy as np
from check_spectrum import *
WIN = {'H-beta': (4771, 4951, 2), 'H-gamma': (4260, 4430, 2), 'H-delta': (4030, 4180, 2), 'H8 and up': (3715, 3925, 3)}; V0 = 20.; cosp = np.cos(2 * np.pi * phase); rng = np.random.default_rng(5)
Tn = np.arange(20000, 36001, 2000.); tt = np.arange(20000, 36001, 500.); u = lambda T: (T - 28000) / 8000
fine = np.exp(np.array([np.polyval(c, u(tt)) for c in np.polyfit(u(Tn), np.log(np.array([M[f'T{T:.0f}_logg5.5'] for T in Tn])), 6).T]).T)           # model for every 500 K
def basis(i, extra=0., k=0.):                                    # for exposure i and every temperature: orthonormal vectors of (model + extra light) times a low polynomial, one set per line window
    out = []
    for a, b, d in WIN.values():
        m = good(W[i], a, b); w = W[i][m]; Y = np.array([np.interp(w, mw * (1 + V0 / C), y) for y in fine]); Y = Y + extra * np.median(Y, 1, keepdims=True) * (4500 / ((a + b) / 2)) ** k
        out.append((m, np.linalg.qr(np.vander((w - (a + b) / 2) / (b - a) * 2, d + 1)[None] * (Y / Y.mean(1, keepdims=True) / E[i][m])[..., None])[0]))
    return out
def chi(B, i, data): return sum(((data[:, m] / E[i][m]) ** 2).sum(1)[:, None] - (np.einsum('tpk,np->ntk', Q, data[:, m] / E[i][m]) ** 2).sum(-1) for m, Q in B)      # (data sets, temperatures)
def steady(X): s = sum(X); return s.min(1), tt[s.argmin(1)]
def swing(X):                                                    # best T0 and T1
    best = []
    for T1 in np.arange(-3000, 6001, 500.):
        s = 0
        for i in range(N): q = (np.clip(tt + T1 * cosp[i], tt[0], tt[-1]) - tt[0]) / 500; j = np.minimum(q.astype(int), len(tt) - 2); s = s + X[i][:, j] * (1 - q + j) + X[i][:, j + 1] * (q - j)
        best.append(s)
    b = np.array(best); m = b.min(2); n = m.argmin(0); return m.min(0), np.arange(-3000, 6001, 500.)[n], tt[[b[n[r], r].argmin() for r in range(b.shape[1])]]
def fakes(B, j, n):                                              # artificial spectra: the fitted model of temperature number j plus noise
    out = []
    for i in range(N):
        y = np.zeros((n, len(W0)))
        for m, Q in B[i]: y[:, m] = (Q[j] @ (Q[j].T @ (F[i][m] / E[i][m])) + rng.normal(size=(n, m.sum()))) * E[i][m]
        out.append(y)
    return out
if __name__ == '__main__':
    real = [F[i][None] for i in range(N)]; plain = [basis(i) for i in range(N)]; X = [chi(plain[i], i, real[i]) for i in range(N)]; a, T1, T0 = (v[0] for v in swing(X)); s = steady(X)
    print(f'1  temperature {T0:.0f} K +- {T1:.0f} K over the cycle: chi-square {a:.1f}\n   steady star, no extra light: worse by {s[0][0] - a:.1f} ({s[1][0]:.0f} K)'); lo, hi, top, ng = 1e9, 0, -1e9, 400
    print(f'2  lineless light carries the whole wave ({ng} artificial data sets of 2 each: how much better does 1 fit them?)')
    for amp, k in ((.19, .7), (.21, .7), (.235, .7), (.21, 0.), (.21, 2.), (.21, -3.5)):
        B = [basis(i, (1 + amp * cosp[i]) / (1 - amp) - 1, k) for i in range(N)]; b, T = steady([chi(B[i], i, real[i]) for i in range(N)]); y = fakes(B, int(np.argmin(abs(tt - T[0]))), ng)
        d = steady([chi(B[i], i, y[i]) for i in range(N)])[0] - swing([chi(plain[i], i, y[i]) for i in range(N)])[0]; r = b[0] - a; lo, hi, top = min(lo, r), max(hi, r), max(top, d.max())
        print(f'   half-size {amp:.3f}, colour {k:+.1f}: worse by {r:.1f} ({T[0]:.0f} K); artificial: {d.mean():+.1f} on average, at most {d.max():+.1f}; {(d >= r).sum()} of {ng} reach {r:.1f}')
    print(f'   in all: 2 is worse by {lo:.0f} to {hi:.0f}; the artificial data never gave more than {top:.0f}')
    print('3  steady star, lineless light carries a part of the wave (half-size 0.21, colour +0.7)')
    for part in (.2, .4, .6, .8):
        x = steady([chi(basis(i, part * ((1 + .21 * cosp[i]) / (1 - .21) - 1), .7), i, real[i]) for i in range(N)]); print(f'   {part:.0%} of the extra light of 2: worse than 1 by {x[0][0] - a:.1f} ({x[1][0]:.0f} K)')
