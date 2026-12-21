"""Scan-direction artifact test for census/pilot candidates.

WISE alternates scan direction between consecutive ~6-month visits, so a blend whose photometry depends
on PSF orientation flips between two levels with a 1-yr period (aliases 182/365 d). Such sources are
not real variables, and they become commoner where the field is crowded (towards M31).
For every candidate and every reference source: R^2 of W1 flux explained by the scan-direction flag
(FORWARD), and the period flag (strongest period within 182.6+/-10 d or 365.25+/-25 d).
Clean = scan R^2 < 0.5 and period not at a yearly alias.
Usage: census_scan_test.py <set>    Output: results/<set>_candidates_clean.csv, printed tallies.
"""
import sys, glob
from pathlib import Path
import numpy as np, pandas as pd

SET = sys.argv[1] if len(sys.argv) > 1 else "census"
ROOT = Path(__file__).resolve().parents[1]; P = ROOT / "results" / SET
TILES = ROOT / "cache" / "untimely_tiles"
F = pd.read_csv(ROOT / "results" / f"{SET}_fields.csv")
A = pd.read_csv(ROOT / "results" / f"{SET}_candidates_xy.csv")

def scan_map(tile):
    m = {}
    for f in sorted(glob.glob(str(TILES / tile / "w1_e*.csv.gz"))):
        e = pd.read_csv(f, usecols=["FORWARD", "MJDMEAN"], nrows=2000)
        if len(e): m[round(float(e.MJDMEAN.median()), 3)] = int(e.FORWARD.mode().iloc[0])
    return m

def r2_scan(d, fmap):
    d = d[np.isfinite(d.flux)]
    fw = d.mjd.round(3).map(fmap)
    ok = fw.notna()
    if ok.sum() < 8 or fw[ok].nunique() < 2: return np.nan
    y, g = d.flux[ok].values, fw[ok].values
    ss_tot = ((y - y.mean()) ** 2).sum()
    ss_b = sum(((y[g == k].mean() - y.mean()) ** 2) * (g == k).sum() for k in np.unique(g))
    return ss_b / ss_tot if ss_tot > 0 else np.nan

out, refs = [], []
for f in F.itertuples():
    lp = P / f"{f.field}_lcs.csv.gz"
    if not lp.exists(): continue
    L = pd.read_csv(lp)
    if not len(L): continue
    fmap = scan_map(f.tile)
    L = L[L.band == "w1"]
    for (kind, src), d in L.groupby(["kind", "src"]):
        r = r2_scan(d, fmap)
        (out if kind == "cand" else refs).append(dict(field=f.field, src=src, scan_r2=r))
R = pd.DataFrame(out); RF = pd.DataFrame(refs)
A = A.merge(R, on=["field", "src"], how="left")
# carry the Gaia DR3 Milky-Way-star flag (pilot_summary.py) through; it is applied downstream
G = pd.read_csv(ROOT / "results" / f"{SET}_candidates_all.csv")[["field", "src", "gaia_G", "gaia_plx_snr", "gaia_pm_snr", "mw_star", "proj_kpc"]]
A = A.merge(G, on=["field", "src"], how="left")
A["mw_star"] = A.mw_star.astype(str).str.lower().eq("true")
alias = (A.period_d - 182.6).abs().lt(10) | (A.period_d - 365.25).abs().lt(25)
A["yearly_alias"] = alias
A["clean"] = (A.scan_r2 < 0.5) & ~alias
A.to_csv(ROOT / "results" / f"{SET}_candidates_clean.csv", index=False)
print("scan R^2 percentiles 10/50/90  candidates:", np.nanpercentile(A.scan_r2, [10, 50, 90]).round(2),
      " reference:", np.nanpercentile(RF.scan_r2, [10, 50, 90]).round(2))
for k in ("halo", "control"):
    d = A[A.kind == k]
    print(f"{k}: n={len(d)}  scan_r2>=0.5: {(d.scan_r2 >= 0.5).mean():.2f}  yearly alias: {d.yearly_alias.mean():.2f}"
          f"  clean: {d.clean.sum()} ({d.clean.mean():.2f})  clean & no Gaia motion: {(d.clean & ~d.mw_star).sum()}")
known = {"J0059": (14.77971, 41.96469), "J0041": (10.42988, 37.34330), "J0055": (13.81697, 35.98411)}
for n, (ra, dec) in known.items():
    d = A[(np.hypot((A.ra - ra) * np.cos(np.radians(dec)), A.dec - dec) * 3600) < 2]
    print(n, d[["period_d", "scan_r2", "yearly_alias", "clean"]].round(2).to_dict("records"))
