"""Task 1, measured part: quality of every catalogue unit (exposure x detector) from the tile stage, and the number of
stars / area with N good dates per filter.
A unit is 'usable' if its empirical single-measurement scatter at reference magnitude 17 (sig17) is below 0.05 mag in
at least half of the tiles it touches; 'degraded' if 0.05-0.25; 'unusable' otherwise (or no astrometric match).
Area with N dates: fraction of sample stars (F213 reference 14.5-19.5) measured at N epochs, scaled by the geometric
F213 footprint; also directly as the number of occupied 0.004-deg cells.
Output: work/bulge2/quality_units.csv, quality_filter_epoch.csv, quality_ndates.csv"""
import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
Q = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(WORK, "tiles/*_units.csv"))], ignore_index=True)
Q["w"] = Q.nmatch.clip(lower=0)
g = Q.groupby(["filt", "ep", "exp", "det"])
U = g.apply(lambda d: pd.Series(dict(ntile=len(d), nmatch=d.nmatch.sum(), ndet=d.ndet.sum(), sig17=np.nanmedian(d.sig17) if "sig17" in d else np.nan,
                                     ast_mad_mas=1000 * np.nanmedian(d.ast_mad) if "ast_mad" in d else np.nan, zp=np.nanmedian(d.zp) if "zp" in d else np.nan))).reset_index()
U["quality"] = np.where(U.sig17 < 0.05, "usable", np.where(U.sig17 < 0.25, "degraded", "unusable"))
U.to_csv(os.path.join(WORK, "quality_units.csv"), index=False)
T = U.groupby(["filt", "ep"]).agg(units=("exp", "size"), exposures=("exp", "nunique"), usable=("quality", lambda x: (x == "usable").sum()), degraded=("quality", lambda x: (x == "degraded").sum()),
                                  unusable=("quality", lambda x: (x == "unusable").sum()), med_sig17=("sig17", "median"), med_ast_mas=("ast_mad_mas", "median"), match_frac=("nmatch", "sum")).reset_index()
T["match_frac"] = T.match_frac / U.groupby(["filt", "ep"]).ndet.sum().values
T["date"] = T.ep.map(EP_DATE)
pd.set_option("display.width", 220); print(T.round(3).to_string(index=False)); T.to_csv(os.path.join(WORK, "quality_filter_epoch.csv"), index=False)
# trailed first exposures on E1: per exposure number within visit
e1 = U[U.ep == "E1"].assign(first=lambda d: d.exp.str.endswith("_0001"))
print("\nE1 units by position in the visit (first exposure of each pointing vs later):")
print(e1.groupby(["filt", "first"]).quality.value_counts().unstack(fill_value=0).to_string())
# stars / area with N dates
STEP = 0.004; cells = {}
rows = []
tot = {}
for f in sorted(glob.glob(os.path.join(WORK, "tiles/*.npz"))):
    z = np.load(f)
    if int(z["n"]) == 0 or "ref_F213" not in z.files:
        continue
    ref = z["ref_F213"]; smp = (ref >= 14.5) & (ref <= 19.5)
    cx = np.floor(z["ra"] * C0 / STEP).astype(np.int64) * 100000 + np.floor((z["dec"] + 40) / STEP).astype(np.int64)
    for filt, eps, good in (("F213", ["E1", "E2", "E3", "E5"], ["E2", "E3", "E5"]), ("F184", ["E3", "E5"], ["E3", "E5"]), ("F062", ["E3", "E5"], ["E3", "E5"]),
                            ("F146", ["E1", "E2"], ["E2"]), ("F087", ["E1", "E2"], ["E2"])):
        nd = np.zeros(len(ref), int); ng = np.zeros(len(ref), int)
        for e in eps:
            k = f"n_{filt}_{e}"
            if k in z.files:
                nd += (z[k] > 0); ng += (z[k] > 0) if e in good else 0
        for n in range(0, 5):
            tot[(filt, "all", n)] = tot.get((filt, "all", n), 0) + int((smp & (nd == n)).sum())
            tot[(filt, "good", n)] = tot.get((filt, "good", n), 0) + int((smp & (ng == n)).sum())
            if n >= 1:
                cells.setdefault((filt, "all", n), set()).update(np.unique(cx[smp & (nd >= n)]).tolist())
                cells.setdefault((filt, "good", n), set()).update(np.unique(cx[smp & (ng >= n)]).tolist())
R = pd.DataFrame([dict(filt=k[0], dates=k[1], n_dates=k[2], stars_exactly_n=v, area_deg2_ge_n=len(cells.get(k, ())) * STEP * STEP) for k, v in sorted(tot.items())])
R.to_csv(os.path.join(WORK, "quality_ndates.csv"), index=False); print(); print(R.to_string(index=False))
