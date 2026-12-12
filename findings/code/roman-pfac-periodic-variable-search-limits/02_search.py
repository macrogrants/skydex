"""Frozen Lomb-Scargle screen on the full sample (RULES sec.4).
Usage: 02_search.py <shard_id> <nshards> [test_n]
Applies sec.3 offset corrections (>=0.02 cells) + jitter (amendment) BEFORE searching.
Writes results/ls_shard{k}.csv ; jitter.csv written by shard 0 identical computation.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import sys, time
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
shard = int(sys.argv[1]); nsh = int(sys.argv[2]); test_n = int(sys.argv[3]) if len(sys.argv) > 3 else 0

lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")
off = pd.read_csv(f"{OUT}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["med"] = med.values; lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values

# jitter per filter (amendment): MAD sigma of y minus median dy in quadrature
jit = {}
for f, g in lc.groupby("filt", observed=True):
    mad = np.median(np.abs(g.y.values - np.median(g.y.values)))*1.4826
    jit[f] = float(np.sqrt(max(mad**2 - np.median(g.dy.values**2), 0.0)))
if shard == 0 and test_n == 0:
    pd.DataFrame([dict(filt=f, jitter=j) for f, j in sorted(jit.items())]).to_csv(f"{OUT}/jitter.csv", index=False)
print(f"jitter {jit}", flush=True)
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)

cov = pd.read_csv(f"{OUT}/lc_coverage.csv")
searchable = cov.loc[cov.searchable == True, "rid"].values  # noqa: E712
samp = pd.read_csv(f"{OUT}/sample.csv").set_index("rid")
T = float(lc.mjd.max() - lc.mjd.min()); dfreq = 1.0/(10*T)
freq = np.arange(1/30.0, 1/0.15, dfreq)
print(f"T={T:.2f} df={dfreq:.6f} nfreq={len(freq)} searchable={len(searchable)} shard={shard}/{nsh}", flush=True)

rids = sorted(searchable.tolist())
if test_n: rids = rids[:test_n]
else: rids = rids[shard::nsh]
groups = dict(tuple(lc.groupby("rid", observed=True)))
rows = []; t0 = time.time()
for i, rid in enumerate(rids):
    g = groups[rid]
    t, y, dy = g.mjd.values, g.y.values, g.dyt.values
    ls = LombScargle(t, y, dy, fit_mean=True, center_data=True, normalization="standard")
    pwr = ls.power(freq, method="auto")
    k = int(np.argmax(pwr)); fbest = freq[k]; pbest = float(pwr[k])
    try: fap = float(ls.false_alarm_probability(pbest, method="baluev"))
    except Exception: fap = np.nan
    far = np.abs(freq - fbest) > 0.05*fbest
    p2 = float(pwr[far].max()) if far.any() else np.nan
    tg = np.linspace(0, 1.0/fbest, 200, endpoint=False)
    model_full = ls.model(tg + t.min(), fbest)
    A_full = float((model_full.max() - model_full.min())/2)
    # RULES amendment 2026-12-12: A from model at sampled times (not extrapolated full cycle)
    model_s = ls.model(t, fbest)
    A = float((model_s.max() - model_s.min())/2)
    phase = (t*fbest) % 1.0
    phase_cov = float(len(np.unique(np.minimum((phase*10).astype(int), 9)))/10.0)
    sigA = float(np.sqrt(2.0/np.sum(1.0/dy**2)))
    alias = any(abs(fbest*x - 1) < 0.02 for x in (1.0,)) and False
    Pbest = 1.0/fbest
    alias = float(min(abs(Pbest-1.0)/1.0, abs(Pbest-0.5)/0.5, abs(Pbest-2.0)/2.0) < 0.02)
    rows.append(dict(rid=int(rid), ra=float(samp.loc[rid, "ra"]), dec=float(samp.loc[rid, "dec"]),
                     n=len(g), ndate=int(g.date.nunique()), P_best=Pbest, power=pbest, power2=p2,
                     fap_baluev=fap, amp=A, amp_full=A_full, phase_cov=phase_cov, sig_amp=sigA, amp_sig=A/max(sigA, 1e-12), alias_flag=alias,
                     screen_pass=int((pbest >= 0.30) and (fap <= 1e-4) and (A >= 0.15) and (A/max(sigA,1e-12) >= 6))))
    if (i+1) % 100 == 0:
        print(f"shard{shard} {i+1}/{len(rids)} elapsed {time.time()-t0:.0f}s passes={sum(r['screen_pass'] for r in rows)}", flush=True)
res = pd.DataFrame(rows)
fn = f"{OUT}/ls_test.csv" if test_n else f"{OUT}/ls_shard{shard}.csv"
res.to_csv(fn, index=False)
print(f"DONE shard{shard} n={len(res)} passes={int(res.screen_pass.sum())} elapsed={time.time()-t0:.0f}s -> {fn}", flush=True)
print(res.sort_values("power", ascending=False).head(15).to_string(index=False), flush=True)
