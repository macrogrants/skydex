#!/usr/bin/env python
"""Season means of ATLAS forced photometry for the two fade stars.

    uv run -q --with pandas --with numpy python -I runs/vanish2/atlas_seasons.py STAR [--unit] [--write]

Reads runs/vanish2/atlas/STAR_reduced.txt (flux in the science images) and STAR_diff.txt (flux in the difference
images), applies the quality cuts used for WDJ1919-1102, splits each filter into observing seasons at gaps longer
than 60 days, and prints the error-weighted mean flux in microjansky with its error and the scatter-based error.
With --write it saves runs/vanish2/atlas/STAR_seasons.csv (science images, all telescopes together) for assemble.py:
a magnitude where the season flux is above 3 sigma, otherwise a 2 sigma "fainter than" limit. Use --write only where the
science-image flux can be trusted (no neighbour inside the ATLAS image of the star: true for wdj0152, false for wdj0830,
which has an r = 17 star 9 arcsec away and reads negative). With --unit it also prints each telescope separately.
"""
import sys
import numpy as np, pandas as pd
star = sys.argv[1]; byunit = '--unit' in sys.argv; write = '--write' in sys.argv; NS = 3.0
def load(kind):
    A = pd.read_csv(f'runs/vanish2/atlas/{star}_{kind}.txt', sep=r'\s+').rename(columns={'###MJD': 'MJD'})
    n0 = len(A)
    A = A[(A.duJy < 60) & (A.duJy > 0) & (A.err == 0) & (A['chi/N'] < 3) & (A.mag5sig > 18.5) & (A.uJy.abs() < 500)].copy()
    A['yr'] = 2000 + (A.MJD - 51544.5) / 365.25; A['unit'] = A.Obs.str[:3]
    return A, n0
def seasons(A):
    A = A.sort_values('MJD').copy(); A['s'] = (A.MJD.diff() > 60).cumsum(); return A
def wmean(q):
    f, e = q.uJy.values.astype(float), q.duJy.values.astype(float)
    for _ in range(3):
        m = np.median(f); k = np.abs(f - m) < 4 * e
        if k.all(): break
        f, e = f[k], e[k]
    w = 1 / e**2; m = (w * f).sum() / w.sum(); se = 1 / np.sqrt(w.sum())
    chi = ((f - m)**2 * w).sum() / max(len(f) - 1, 1)
    return m, se * max(1, np.sqrt(chi)), len(f), chi
out = []
for kind in ('reduced', 'diff'):
    A, n0 = load(kind)
    print(f'\n== {star} {kind}: {n0} rows, {len(A)} pass the cuts, {A.yr.min():.2f} to {A.yr.max():.2f}')
    for f in ('o', 'c'):
        B = seasons(A[A.F == f])
        print(f' filter {f}')
        for s, q in B.groupby('s'):
            if len(q) < 20: continue
            m, e, n, chi = wmean(q)
            mag = -2.5 * np.log10(m / 3631e6) if m > NS * e else np.nan
            lim = -2.5 * np.log10(max(m, 0) / 3631e6 + 2 * e / 3631e6)
            units = ','.join(f'{u}:{len(x)}' for u, x in q.groupby('unit'))
            print(f'  {q.yr.min():.2f}-{q.yr.max():.2f}  n={n:4d}  {m:+6.1f} +- {e:4.1f} uJy  chi2/n {chi:4.2f}  ' + (f'mag {mag:5.2f} +- {1.0857 * e / m:4.2f}' if m > NS * e else f'fainter than {lim:5.2f}') + f'   [{units}]')
            if kind == 'reduced':
                out.append(dict(band=f, year=round(q.yr.mean(), 3), span=f'{q.yr.min():.2f}-{q.yr.max():.2f}', n=n, flux=round(m, 2), flux_err=round(e, 2),
                                mag=round(mag, 3) if m > NS * e else round(lim, 3), err=round(1.0857 * e / m, 3) if m > NS * e else np.nan,
                                kind='season mean' if m > NS * e else 'season mean, fainter than', telescopes=units.replace(',', ' ')))
            if byunit:
                for u, x in q.groupby('unit'):
                    if len(x) >= 15:
                        m2, e2, n2, c2 = wmean(x); print(f'        {u} n={n2:4d} {m2:+6.1f} +- {e2:4.1f}')
if write: pd.DataFrame(out).to_csv(f'runs/vanish2/atlas/{star}_seasons.csv', index=False); print('wrote seasons csv')
