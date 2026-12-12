"""Tables and plot series for the draft: multi-epoch JHK photometry of 2MASS J05345802-0537587 (archival catalogues and
Roman fluxes transformed into each survey's system by the differential calibration), and the NEOWISE visit means.
Run from the project root: python skydex/irvar/orion-j05345802-deep-dimming/make_tables.py"""
import os, sys, json
sys.path.insert(0, "code/irvar")
from common import *
import pandas as pd, wise
HERE = os.path.dirname(os.path.abspath(__file__)); ra, dec = 83.741760, -5.633009
rows = []; NAME = dict(tmass="2MASS", gcs="UKIDSS GCS", vision="VISTA VISION", vhs="VISTA VHS")
for sv in ("tmass", "gcs", "vision", "vhs"):
    R = pd.read_parquet(os.path.join(W, "sel", "orion_%s_real.parquet" % sv)); d = sph_sep_arcsec(R.ra_p.values, R.dec_p.values, ra, dec); r = R.iloc[int(np.argmin(d))]
    for b in ("Y", "J", "H", "K"):
        if "d_" + b not in R or not np.isfinite(r["m_" + b]): continue
        yr = 1858.879 + r["mjd_" + b] / 365.25
        rows.append(dict(survey=NAME[sv], band=b, year=round(float(yr), 3), mag=round(float(r["m_" + b]), 3), err=round(float(r["e_" + b]), 3),
                         roman_2026_in_this_system=round(float(r["m_" + b] + r["d_" + b]), 3), roman_minus_archive=round(float(r["d_" + b]), 3),   # d includes the local zero point of the 50 nearest comparison stars
                         scatter_of_comparison_stars=round(float(r["sig_" + b]), 3), eligible=bool(r["elig_" + b])))
P = pd.DataFrame(rows); P.to_csv(os.path.join(HERE, "photometry.csv"), index=False)
lc = wise.lightcurve(ra, dec, 2.5); V = wise.visits(lc); V["year"] = (1858.879 + V.mjd / 365.25).round(3)
V.round(3).to_csv(os.path.join(HERE, "neowise_visits.csv"), index=False)
col = dict(J="#2563eb", H="#16a34a", K="#dc2626"); series = []
for b in ("J", "H", "K"):
    a = P[P.band == b]; pts = [[float(y), float(m), float(max(e, 0.02))] for y, m, e in zip(a.year, a.mag, a.err)]
    rm = float(a.roman_2026_in_this_system.mean()); rs = float(max(a.roman_2026_in_this_system.std(ddof=0), a.scatter_of_comparison_stars.max()))
    pts.append([2026.769, round(rm, 3), round(rs, 3)])
    series.append(dict(label="%s%s (archives, then Roman 2026)" % (b, "s" if b == "K" else ""), style="points", color=col[b], points=sorted(pts)))
for b, c in (("w1", "#9333ea"), ("w2", "#f59e0b")):
    series.append(dict(label="NEOWISE %s (visit means)" % b.upper(), style="points", color=c, points=[[float(y), float(m), float(max(s / np.sqrt(max(n, 1)), 0.02))] for y, m, s, n in zip(V.year, V[b], V[b + "_sd"], V.n) if np.isfinite(m)]))
json.dump(series, open(os.path.join(HERE, "plot_series.json"), "w"))
print(P.to_string(index=False)); print(V.round(3).to_string(index=False))
