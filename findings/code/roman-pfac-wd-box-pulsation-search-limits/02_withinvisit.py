"""02: within-visit (per-date pooled + per-filter) statistics and frozen screens
for primary box sample + non-box ensemble (RULES sec.2-3). 1 worker."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, "code/muse_wdpuls")
import numpy as np, pandas as pd
from lccommon import load_prepared, group_stats, primary_pass, secondary_pass

OUT = "work/muse_wdpuls/results"
samp = pd.read_csv(f"{OUT}/sample_box.csv")
ens = pd.read_csv(f"{OUT}/ensemble_rids.csv")
samp_rids = set(samp.rid.astype(int)); ens_rids = set(ens.rid.astype(int))
print(f"sample N={len(samp_rids)} ensemble N={len(ens_rids)}", flush=True)

lc = load_prepared()
lc = lc[lc.rid.isin(samp_rids | ens_rids)].copy()
lc["is_sample"] = lc.rid.isin(samp_rids)
lc.to_parquet(f"{OUT}/lightcurves_prepared.parquet", index=False)
print(f"prepared points={len(lc)} sample pts={int(lc.is_sample.sum())}", flush=True)

rows = []; t0 = time.time()
for (rid, date), g in lc.groupby(["rid", "date"], observed=True):
    g = g.sort_values("mjd")
    st = group_stats(g, do_ls=True)
    st.update(rid=int(rid), date=str(date), kind="pooled", is_sample=bool(rid in samp_rids),
              primary_pass=int(primary_pass(st, "pooled")), secondary_pass=int(secondary_pass(st)))
    rows.append(st)
print(f"pooled groups={len(rows)} elapsed={time.time()-t0:.0f}s", flush=True)
for (rid, date, filt), g in lc.groupby(["rid", "date", "filt"], observed=True):
    g = g.sort_values("mjd")
    st = group_stats(g, do_ls=False)
    st.update(rid=int(rid), date=str(date), kind=f"filt:{filt}", is_sample=bool(rid in samp_rids),
              primary_pass=int(primary_pass(st, "filt")), secondary_pass=int(secondary_pass(st)))
    rows.append(st)
res = pd.DataFrame(rows)
res.to_parquet(f"{OUT}/group_stats.parquet", index=False)
print(f"total groups={len(res)} elapsed={time.time()-t0:.0f}s", flush=True)
for lab, sub in [("sample", res[res.is_sample]), ("ensemble", res[~res.is_sample])]:
    pool = sub[sub.kind == "pooled"]; testable = pool[pool.n >= 6]
    print(f"{lab}: pooled groups={len(pool)} testable(n>=6)={len(testable)} primary_pass_groups={int(testable.primary_pass.sum())} "
          f"stars_with_primary={testable.loc[testable.primary_pass == 1, 'rid'].nunique()} "
          f"secondary_pass_groups(n>=3-sec)={int(pool.secondary_pass.sum())}", flush=True)
    pf = sub[sub.kind != "pooled"]
    print(f"  per-filter groups={len(pf)} testable(n>=4)={int((pf.n >= 4).sum())} primary_pass={int(pf.primary_pass.sum())}", flush=True)
print(res[(res.is_sample) & (res.kind == "pooled") & (res.primary_pass == 1)].to_string(index=False))
print(res[(res.is_sample) & (res.kind == "pooled") & (res.secondary_pass == 1)].head(30).to_string(index=False))
print("DONE02")
