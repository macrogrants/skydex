"""Inventory (no periodogram): segment definition counts, searchable list,
processed curves cache. RULES sec.2-3."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "./code/muse_deltasct")
import numpy as np, pandas as pd
from dslib import load_processed, OUT, DV

log = []
def say(s): print(s, flush=True); log.append(str(s))

lc = load_processed()
say(f"points total={len(lc)} rids={lc.rid.nunique()} wild-cell points excluded={int(lc.wild_cell.sum())} "
    f"primary={int(lc.primary.sum())}")
for (rid, d, f) in sorted({(int(r), dd, ff) for r, dd, ff in zip(lc.loc[lc.wild_cell, 'rid'], lc.loc[lc.wild_cell, 'date'], lc.loc[lc.wild_cell, 'filt'])}):
    say(f" wild cell rid={rid} {d}/{f} n={int(((lc.rid==rid)&(lc.date==d)&(lc.filt==f)).sum())}")

cov = pd.read_csv(f"{DV}/lc_coverage.csv")
searchable = cov.loc[cov.searchable == True, "rid"].astype(int).tolist()  # noqa: E712
say(f"deepvar searchable N={len(searchable)} (sample total={len(cov)})")

# exposure cell table (250-exp set)
expdf = pd.read_csv(f"{DV}/epoch_inventory.csv")
cells = expdf.groupby(["date", "filt"]).agg(n_exp=("ie", "size"), mjd_min=("mjd", "min"), mjd_max=("mjd", "max")).reset_index()
cells["span_d"] = cells.mjd_max - cells.mjd_min
cells.to_csv(f"{OUT}/exposure_cells.csv", index=False)
say("exposure cells:\n" + cells.to_string(index=False))

# per-star segment inventory on primary points
prim = lc[lc.primary]
seg = (prim.groupby(["rid", "date", "filt"], observed=True)
       .agg(n=("y", "size"), span=("mjd", lambda s: float(s.max()-s.min()))).reset_index())
seg.to_csv(f"{OUT}/segments.csv", index=False)
summ = seg.groupby("rid").agg(n_seg=("n", "size"), n_seg_ge6=("n", lambda s: int((s >= 6).sum())),
                              n_seg_ge5=("n", lambda s: int((s >= 5).sum())),
                              max_seg_n=("n", "max"), med_seg_n=("n", "median")).reset_index()
summ.to_csv(f"{OUT}/segment_summary.csv", index=False)
s2 = summ[summ.rid.isin(searchable)]
say(f"segments total={len(seg)}; per-star n_seg median={s2.n_seg.median():.0f} "
    f"n_seg>=6 median={s2.n_seg_ge6.median():.0f} min={s2.n_seg_ge6.min()} stars with >=3 seg>=6: {int((s2.n_seg_ge6>=3).sum())}/{len(s2)}")
say(f"segment n distribution: {seg.n.describe().to_dict()}")
say(f"searchable stars present in primary curves: {prim[prim.rid.isin(searchable)].rid.nunique()}")
never = [61772, 78397, 819559]
say(f"never-claim rids in searchable: {[r for r in never if r in searchable]}")

keep = ["rid", "ra", "dec", "ie", "exp", "date", "mjd", "filt", "epoch", "det", "x_psf", "y_psf",
        "flux", "err", "sn", "aper02", "aper02_err", "image_flags", "psf_flags", "sep",
        "offcorr", "y", "dy", "dyt", "y_uncorr", "dyt_uncorr", "wild_cell", "primary"]
lc[keep].to_parquet(f"{OUT}/lightcurves_processed.parquet", index=False)
pd.DataFrame(dict(rid=searchable)).to_csv(f"{OUT}/searchable.csv", index=False)
with open(f"{OUT}/inventory_log.txt", "w") as fh: fh.write("\n".join(log) + "\n")
print("DONE01")
