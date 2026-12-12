"""Compile summary numbers for muse_ucdvar report/draft. Read-only inputs."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import subprocess, numpy as np, pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
tg = pd.read_csv(f"{OUT}/targets.csv")
lc = pd.read_parquet(f"{OUT}/lightcurves.parquet"); lc["snx"] = lc.flux/lc.err
use = lc[(lc.sn_x if False else lc.flux/lc.err) >= 3]
fs = pd.read_csv(f"{OUT}/filter_stats.csv")
pts = pd.read_csv(f"{OUT}/per_target_summary.csv")
ens = pd.read_csv(f"{OUT}/ucd_ensemble_stats.csv")
inj = pd.read_csv(f"{OUT}/injection_summary.csv")
log = []
def say(s): print(s, flush=True); log.append(str(s))

say("=== TIER COUNTS (targets) ===")
for tier, g in tg[tg.role == "target"].groupby("tier"):
    tt = pts[pts.target_id.isin(g.target_id)]
    say(f"{tier}: rows={len(g)} tested>=1filt={int((tt.n_filt_tested>0).sum())} "
        f"screen>=1filt={int((tt.n_filt_screen>=1).sum())} screen>=2filt={int((tt.n_filt_screen>=2).sum())}")
say("=== CONTROLS ===")
for tier, g in tg[tg.role == "control"].groupby("tier"):
    tt = pts[pts.target_id.isin(g.target_id)]
    say(f"{tier}: rows={len(g)} tested={int((tt.n_filt_tested>0).sum())} screen>=1={int((tt.n_filt_screen>=1).sum())}")
say("=== LC usable points by tier ===")
say(use.groupby("tier").agg(rows=("flux", "size"), targets=("target_id", "nunique")).to_string())

say("=== KEPLER epoch-ratio diagnostic (all targets+controls with 2 epochs, n>=3) ===")
kep = use[use.source == "pm_kepler"]
ratios = []
for tid, g in kep.groupby("target_id"):
    if g.epoch.nunique() == 2 and len(g) >= 3:
        m = g.groupby("epoch").apply(lambda h: np.average(h.flux, weights=1/h.err**2), include_groups=False)
        if len(m) == 2 and m.iloc[0] > 0:
            ratios.append((tid, g.tier.iloc[0], float(m.iloc[1]/m.iloc[0])))
rat = pd.DataFrame(ratios, columns=["target_id", "tier", "ratio_ep1_ep0"])
if len(rat):
    say(f"n={len(rat)} median ratio={rat.ratio_ep1_ep0.median():.3f} "
        f"frac ratio>1.176 or <0.85 (amp>~0.15)={float(((rat.ratio_ep1_ep0>1.176)|(rat.ratio_ep1_ep0<0.85)).mean()):.3f} "
        f"frac ratio>2={float((rat.ratio_ep1_ep0>2).mean()):.3f} frac ratio<0.5={float((rat.ratio_ep1_ep0<0.5).mean()):.3f}")
    say(rat.groupby("tier").ratio_ep1_ep0.describe().to_string())
rat.to_csv(f"{OUT}/kepler_epoch_ratios.csv", index=False)

say("=== A6 (pm EDFS) epoch ratios by filter ===")
a6 = use[use.tier == "A6"]
for filt, g in a6.groupby("filt"):
    rs = []
    for tid, gg in g.groupby("target_id"):
        if gg.epoch.nunique() == 2:
            m = gg.groupby("epoch").apply(lambda h: np.average(h.flux, weights=1/h.err**2), include_groups=False)
            if len(m) == 2: rs.append(float(m.iloc[1]/m.iloc[0]))
    if rs: say(f"{filt}: n={len(rs)} median ep1/ep0={np.median(rs):.3f} range=({min(rs):.3f},{max(rs):.3f})")

say("=== UCD ensemble screen rates by field/filt (worst) ===")
eg = ens.groupby(["field", "filt"]).agg(n=("screen", "size"), p=("screen", "sum"), rate=("screen", "mean")).reset_index()
say(eg.sort_values("rate", ascending=False).head(12).to_string(index=False))
say("=== Ensemble amplitude quantiles (99th pct, per tier) ===")
for tier, g in ens.groupby("tier"):
    col = "amp_epoch" if tier.startswith("A") else "amp_point"
    v = g[col].dropna()
    if len(v): say(f"{tier}: n={len(v)} q50={v.quantile(0.5):.3f} q90={v.quantile(0.9):.3f} q99={v.quantile(0.99):.3f}")

say("=== Injections ===")
say(inj.to_string(index=False))

say("=== Screen passers (targets) ===")
pas = pts[(pts.role == "target") & (pts.n_filt_screen >= 1)]
say(pas.to_string(index=False))
pas.to_csv(f"{OUT}/screen_passing_targets.csv", index=False)

# Skydex match for passers
if len(pas):
    m = tg[tg.target_id.isin(pas.target_id)][["target_id", "ra", "dec"]]
    m.to_csv(f"{OUT}/passers_positions.csv", index=False)
    r = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py", "--csv", f"{OUT}/passers_positions.csv",
                        "--ra-col", "ra", "--dec-col", "dec", "--id-col", "target_id", "--radius", "10"],
                       capture_output=True, text=True, cwd=ROOT)
    say("SKYDEX MATCH:\n" + r.stdout[-3000:] + r.stderr[-500:])

with open(f"{OUT}/summary_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE05")
