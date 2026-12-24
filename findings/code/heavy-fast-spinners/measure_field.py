"""Magnetic field of the white dwarf WDJ0724+2102 from two public SDSS DR20 spectra (field 100907, 2025-01-01 and 2025-01-02 UT).
Run: uv run --with numpy python measure_field.py     (about ten seconds)
A field splits each hydrogen line into three groups. hydrogen_lines.csv holds where they fall from 0 to 60 million gauss (MG): our own
calculation of the hydrogen atom in a uniform field (4300 to 7900 A, weakest components left out). For every field the script fits a
smooth curve times these lines to H-beta and H-alpha (free depth, five line widths). Field 0 means ordinary, unsplit lines.
Control: the same scan on scrambled spectra (dips and bumps cut into pieces of 100 A and put back in random order).
The errors are formal: one field for the whole star is a simplification, and other fitting windows give 12 to 14 MG.
spectrum_J0724+2102.csv: original SDSS sampling, 3800 to 9200 A, observed wavelengths in vacuum. SDSS rates the second night's field "bad"."""
import numpy as np
S = np.genfromtxt('spectrum_J0724+2102.csv', delimiter=',', skip_header=1); L = np.genfromtxt('hydrogen_lines.csv', delimiter=',', skip_header=1)
WINDOWS = {'H-beta': (4450, 5550), 'H-alpha': (6000, 7150)}; WIDTHS = (10, 15, 25, 40, 80); STEP = 10  # A; widths are sigmas
SKY = [(5570, 5588), (6296, 6306), (6360, 6368), (6860, 6925)]                                         # night-sky lines and the oxygen band
fields = np.unique(L[:, 0]); rng = np.random.default_rng(1)

def binned(nights, names):  # weighted mean in 10 A bins, and one cubic curve per window
    x, y, w, P = [], [], [], []
    for name in names:
        a, b = WINDOWS[name]; e = np.arange(a, b + 1, STEP); n = len(e) - 1; top = np.zeros(n); wt = np.zeros(n)
        for k in nights:
            lam, f, err = S[:, 0], S[:, 1 + 2 * k], S[:, 2 + 2 * k]; ok = (lam >= a) & (lam < b) & (err > 0)
            for lo, hi in SKY: ok &= (lam < lo) | (lam > hi)
            j = ((lam[ok] - a) // STEP).astype(int); top += np.bincount(j, f[ok] / err[ok] ** 2, n); wt += np.bincount(j, err[ok] ** -2., n)
        x.append(e[:-1] + STEP / 2); w.append(wt); y.append(top / np.where(wt > 0, wt, 1)); P.append(np.vander((x[-1] - (a + b) / 2) / (b - a), 4))
    p = np.zeros((sum(map(len, x)), 4 * len(x))); i = 0
    for m, q in enumerate(P): p[i:i + len(q), 4 * m:4 * m + 4] = q; i += len(q)
    return np.hstack(x), np.hstack(y), np.sqrt(np.hstack(w)), p

def scan(x, y, w, p, scrambles=0):  # chi2 of the smooth curve alone, and its drop at each field (best width, depth must be positive)
    Q = np.linalg.qr(p * w[:, None])[0]; smooth = Q @ (Q.T @ (y * w)); r = y * w - smooth; T = []
    for width in WIDTHS: T.append([(L[L[:, 0] == b, 2, None] * np.exp(-.5 * ((x - L[L[:, 0] == b, 1, None]) / width) ** 2)).sum(0) for b in fields])
    T = -np.array(T) * smooth; T -= (T @ Q) @ Q.T; T /= np.sqrt((T ** 2).sum(-1, keepdims=True))
    drop = lambda R: (np.clip(T @ R, 0, None) ** 2).max(0); out = []; block = np.arange(len(x)) // (100 // STEP)
    for _ in range(scrambles):
        q = np.hstack([np.flatnonzero(block == b) for b in rng.permutation(block.max() + 1)]); z = r[q] * (w > 0); out.append(drop(z - Q @ (Q.T @ z)))
    return (r ** 2).sum(), drop(r), np.array(out)

both = ('H-beta', 'H-alpha'); found = []
for name, nights, names in (('Both nights', (0, 1), both), ('2025-01-01 alone', (0,), both), ('2025-01-02 alone', (1,), both), ('H-alpha alone', (0, 1), both[1:]), ('H-beta alone', (0, 1), both[:1])):
    x, y, w, p = binned(nights, names); c0, d, sh = scan(x, y, w, p, 5000); s = fields >= 1; B = fields[s][d[s].argmax()]; best = d[s].max()
    scale = (c0 - best) / ((w > 0).sum() - p.shape[1] - 3); near = fields[s][d[s] > best - scale]; gain = best - d[0]; g = sh[:, s].max(1) - sh[:, 0]
    if 'H-alpha' in names: found.append(B)
    print(f'{name}: best field {B:.2f} MG (formal 1 sigma {near.min() - .125:.1f} to {near.max() + .125:.1f}); chi2 {c0 - best:.0f} for {(w > 0).sum()} bins, unsplit lines {c0 - d[0]:.0f}, smooth curve {c0:.0f}. '
          f'Split beats unsplit by {gain:.0f}; 5,000 scrambled spectra: median {np.median(g):.0f}, highest {g.max():.0f}, {(g >= gain).sum()} as good')
print(f'The four fits that include H-alpha lie between {min(found):.2f} and {max(found):.2f} MG. H-beta alone does not decide: scrambled spectra often do as well.\n'
      'In a centred dipole the pole has between one and two times the field measured here.')
