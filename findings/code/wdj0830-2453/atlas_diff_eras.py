#!/usr/bin/env python
"""ATLAS difference-image flux at a star's position, by reference era and season, and in 15-day bins inside one era.

    uv run -q --with pandas --with numpy python -I runs/vanish2/atlas_diff_eras.py STAR OUT_FOLDER [season edges in years ...]

For a star whose science-image flux cannot be trusted (WDJ0830-2453 has an r = 17 star 9 arcsec north). ATLAS replaced its
reference images near MJD 58417 (2018-10-26) and 58882 (2020-02-03), so difference fluxes compare only inside one era.
Fluxes are microjansky; a star of magnitude 20.6 is 21, one of 22.2 is 5. Quality cuts as for WDJ1919-1102.
Writes OUT_FOLDER/atlas_diff.csv (seasons by era) and OUT_FOLDER/atlas_diff_era2_bins.csv (15-day bins, era 2).
"""
import sys, numpy as np, pandas as pd
star, out = sys.argv[1], sys.argv[2].rstrip('/'); edges = [float(x) for x in sys.argv[3:]]
A = pd.read_csv(f'runs/vanish2/atlas/{star}_diff.txt', sep=r'\s+').rename(columns={'###MJD': 'MJD'}); n0 = len(A)
A = A[(A.duJy < 60) & (A.duJy > 0) & (A.err == 0) & (A['chi/N'] < 3) & (A.mag5sig > 18.5) & (A.uJy.abs() < 500)].copy()
A['yr'] = 2000 + (A.MJD - 51544.5) / 365.25; A['unit'] = A.Obs.str[:3]; A['era'] = np.select([A.MJD < 58417, A.MJD < 58882], [1, 2], 3)
A['date'] = pd.to_datetime(A.MJD + 2400000.5, unit='D', origin='julian')
print(f'{star}: {n0} rows, {len(A)} pass the cuts')
def wmean(q):
    f, e = q.uJy.values.astype(float), q.duJy.values.astype(float)
    for _ in range(3):
        m = np.median(f); k = np.abs(f - m) < 4 * e
        if k.all(): break
        f, e = f[k], e[k]
    w = 1 / e**2; m = (w * f).sum() / w.sum(); se = 1 / np.sqrt(w.sum()); chi = ((f - m)**2 * w).sum() / max(len(f) - 1, 1)
    return m, se * max(1, np.sqrt(chi)), len(f)
rows = []
for f in ('o', 'c'):
    B = A[A.F == f].sort_values('MJD').copy(); B['s'] = np.searchsorted(edges, B.yr) if edges else (B.MJD.diff() > 60).cumsum()
    print('filter', f)
    for (era, s), q in B.groupby(['era', 's']):
        if len(q) < 12: continue
        m, e, n = wmean(q); per = ' '.join(f'{u}:{wmean(x)[0]:+.0f}+-{wmean(x)[1]:.0f}({len(x)})' for u, x in q.groupby('unit') if len(x) >= 10)
        print(f'  era {era}  {q.date.min().date()} to {q.date.max().date()}  n={n:4d}  {m:+6.1f} +- {e:4.1f}   {per}')
        rows.append(dict(filter=f, era=era, first=q.date.min().date(), last=q.date.max().date(), n=n, flux_uJy=round(m, 2), err_uJy=round(e, 2), per_telescope=per))
pd.DataFrame(rows).to_csv(out + '/atlas_diff.csv', index=False)
B = A[A.era == 2].copy(); B['bin'] = np.floor((B.MJD - 58417) / 15); rows = []
print('era 2 in 15-day bins, both filters')
for b, q in B.groupby('bin'):
    if len(q) < 6: continue
    w = 1 / q.duJy**2; m = (w * q.uJy).sum() / w.sum(); e = 1 / np.sqrt(w.sum())
    print(f"  {q.date.min().date()} to {q.date.max().date()}  n={len(q):3d}  {m:+6.1f} +- {e:4.1f}  nights {q.MJD.astype(int).nunique()}")
    rows.append(dict(first=q.date.min().date(), last=q.date.max().date(), n=len(q), nights=q.MJD.astype(int).nunique(), flux_uJy=round(m, 2), err_uJy=round(e, 2), filters=''.join(sorted(set(q.F)))))
pd.DataFrame(rows).to_csv(out + '/atlas_diff_era2_bins.csv', index=False)
