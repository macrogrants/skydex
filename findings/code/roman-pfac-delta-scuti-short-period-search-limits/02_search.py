"""Frozen pooled short-period LS screen (RULES sec.4). Usage: 02_search.py <shard> <nshards> [test_n]"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, "./code/muse_deltasct")
import numpy as np, pandas as pd
from dslib import ls_best, screen_pass, freq_grid, OUT

shard = int(sys.argv[1]); nsh = int(sys.argv[2]); test_n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
lc = pd.read_parquet(f"{OUT}/lightcurves_processed.parquet")
prim = lc[lc.primary].copy()
freq = freq_grid(prim.mjd.min(), prim.mjd.max())
svar = pd.read_csv(f"{OUT}/searchable.csv")["rid"].astype(int).tolist()
samp = pd.read_csv("./work/muse_deepvar/results/sample.csv").set_index("rid")
rids = sorted(svar)
if test_n: rids = rids[:test_n]
else: rids = rids[shard::nsh]
print(f"T={prim.mjd.max()-prim.mjd.min():.3f} nfreq={len(freq)} shard={shard}/{nsh} nstars={len(rids)}", flush=True)
groups = dict(tuple(prim.groupby("rid", observed=True)))
rows = []; t0 = time.time()
for i, rid in enumerate(rids):
    g = groups[rid]
    r = ls_best(g.mjd.values, g.y.values, g.dyt.values, freq)
    r.update(rid=int(rid), ra=float(samp.loc[rid, "ra"]), dec=float(samp.loc[rid, "dec"]),
             n=len(g), ndate=int(g.date.nunique()), amp_sig=r["amp"]/max(r["sig_amp"], 1e-12))
    r["screen_pass"] = screen_pass(r)
    rows.append(r)
    if (i+1) % 100 == 0:
        print(f"shard{shard} {i+1}/{len(rids)} elapsed {time.time()-t0:.0f}s passes={sum(x['screen_pass'] for x in rows)}", flush=True)
res = pd.DataFrame(rows)
fn = f"{OUT}/ls_test.csv" if test_n else f"{OUT}/ls_shard{shard}.csv"
res.to_csv(fn, index=False)
print(f"DONE shard{shard} n={len(res)} passes={int(res.screen_pass.sum())} elapsed={time.time()-t0:.0f}s -> {fn}", flush=True)
print(res.sort_values("power", ascending=False).head(10).to_string(index=False), flush=True)
