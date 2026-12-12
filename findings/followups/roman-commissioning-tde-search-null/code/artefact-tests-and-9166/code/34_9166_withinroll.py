"""pfac1084_9166: change of the nuclear flux between dates taken at the SAME roll angle (within 2 degrees), per filter, from the per-date
means of the project's general transient search (work/transients2/p1084_x/B_by_date.csv, 0.2-arcsec aperture, read only).
Error: standard errors of the two date means (rms / sqrt(n)) in quadrature ("statistical"), and with a 2 per cent calibration floor per date.
usage: 34_9166_withinroll.py -> work/tde/pfac1084/obj9166/within_roll.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd
R = ""; B = pd.read_csv(R + "work/transients2/p1084_x/B_by_date.csv").sort_values(["filt", "mjd"])
rows = []
for f, g in B.groupby("filt"):
    g = g.reset_index(drop=True)
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.iloc[i], g.iloc[j]
            if abs(a.roll - b.roll) > 2.0: continue
            d = b.flux - a.flux; sa, sb = a.rms / np.sqrt(a.n), b.rms / np.sqrt(b.n); st = np.hypot(sa, sb); fl = np.hypot(st, 0.02 * np.hypot(a.flux, b.flux))
            rows.append(dict(filt=f, date_a=a.date, date_b=b.date, days=round(b.mjd - a.mjd, 2), roll_a=round(a.roll, 1), roll_b=round(b.roll, 1), n_a=int(a.n), n_b=int(b.n),
                             flux_a=round(a.flux, 1), flux_b=round(b.flux, 1), change_nJy=round(d, 1), change_pct=round(100 * d / a.flux, 2), err_stat=round(st, 1), sig_stat=round(d / st, 2),
                             err_floor2pct=round(fl, 1), sig_floor2pct=round(d / fl, 2)))
T = pd.DataFrame(rows); T.to_csv(R + "work/tde/pfac1084/obj9166/within_roll.csv", index=False); print(T.to_string(index=False))
