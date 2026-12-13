"""Screen real / scrambled / inverted per RULES sec.3-5 (frozen 2026-12-13T14:04Z).
Read-only reuse of deepvar curves. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "./code/muse_cvnovae")
import numpy as np, pandas as pd
import cvlib

OUT = cvlib.OUT; os.makedirs(OUT, exist_ok=True)
log = []
def say(s):
    print(s, flush=True); log.append(str(s))

lc = cvlib.build_lc()
offdict = cvlib.ensemble_tables()
say(f"points={len(lc)} stars={lc.rid.nunique()}")
lc.to_parquet(f"{OUT}/lc_norm.parquet", index=False)

# ensemble (constant-star bulk) stats on real y
g = lc.groupby("rid", observed=True)
ens = g["y"].agg(["count", lambda s: np.median(s),
                  lambda s: 1.4826*np.median(np.abs(s-np.median(s)))]).reset_index()
ens.columns = ["rid", "n", "y_med", "y_mad_sigma"]
ens["y_max"] = g["y"].max().values
ens["z_max"] = lc.assign(z=lc.y.values/lc.dyt.values).groupby("rid", observed=True)["z"].max().values
ens["elev_count"] = lc.assign(e=(lc.y.values >= 0.30) & (lc.y.values/lc.dyt.values >= 6.0)) \
    .groupby("rid", observed=True)["e"].sum().values
ens.to_csv(f"{OUT}/ensemble_stars.csv", index=False)
say(f"ensemble: median MAD-sigma={ens.y_mad_sigma.median():.4f} "
    f"frac MAD<0.05={float((ens.y_mad_sigma<0.05).mean()):.3f} "
    f"stars_with_elev={int((ens.elev_count>0).sum())} elev_points={int(ens.elev_count.sum())}")

def report(tag, runs, n_elev_pts):
    if len(runs):
        tA = int((runs.tier == "A").sum()); tB = int((runs.tier == "B").sum())
        candA = int(((runs.tier == "A") & (runs.candidate_screen == True)).sum())  # noqa: E712
        candB = int(((runs.tier == "B") & (runs.candidate_screen == True)).sum())  # noqa: E712
        say(f"[{tag}] elev_points={n_elev_pts} runs_n>=2={len(runs)} "
            f"tierA_preveto={int(runs.tierA_preveto.sum())} tierB_preveto={int(runs.tierB_preveto.sum())} "
            f"tierA={tA} tierB={tB} candA_nodedupe={candA} candB_nodedupe={candB} "
            f"wild_veto={int(runs.wild_veto.sum())} ens_fail={int(runs.ens_fail.sum())} "
            f"stars_tier={runs[runs.tier.isin(['A','B'])].rid.nunique() if (runs.tier.isin(['A','B'])).any() else 0} "
            f"recurring_stars={runs[runs.recurring==True].rid.nunique() if 'recurring' in runs else 0}")  # noqa: E712
    else:
        say(f"[{tag}] elev_points={n_elev_pts} runs_n>=2=0 tierA=0 tierB=0")

# --- real ---
real_runs = cvlib.add_recurrence(cvlib.run_screen(lc, offdict, "real"))
if len(real_runs): real_runs.to_csv(f"{OUT}/runs_real.csv", index=False)
else: real_runs.to_csv(f"{OUT}/runs_real.csv", index=False)
n_elev_real = int(((lc.y.values >= 0.30) & (lc.y.values/lc.dyt.values >= 6.0)).sum())
report("real", real_runs, n_elev_real)

# --- scrambled: joint within star-filter permutation of (y, yaper), seed 20261213 ---
rng = np.random.default_rng(20261213)
scr = lc.copy()
for _, idxs in scr.groupby(["rid", "filt"], observed=True).groups.items():
    idxs = np.array(list(idxs)); perm = rng.permutation(len(idxs))
    scr.loc[idxs, "y"] = scr.loc[idxs, "y"].values[perm]
    scr.loc[idxs, "yaper"] = scr.loc[idxs, "yaper"].values[perm]
scr_runs = cvlib.add_recurrence(cvlib.run_screen(scr, offdict, "scrambled"))
scr_runs.to_csv(f"{OUT}/runs_scrambled.csv", index=False)
n_elev_scr = int(((scr.y.values >= 0.30) & (scr.y.values/scr.dyt.values >= 6.0)).sum())
report("scrambled", scr_runs, n_elev_scr)

# --- inverted ---
inv = lc.copy(); inv["y"] = -inv["y"].values; inv["yaper"] = -inv["yaper"].values
inv_runs = cvlib.add_recurrence(cvlib.run_screen(inv, offdict, "inverted"))
inv_runs.to_csv(f"{OUT}/runs_inverted.csv", index=False)
n_elev_inv = int(((inv.y.values >= 0.30) & (inv.y.values/inv.dyt.values >= 6.0)).sum())
report("inverted", inv_runs, n_elev_inv)

# per-mode tier tables for the record (screen passers incl dedupe)
for tag, runs in (("real", real_runs), ("scrambled", scr_runs), ("inverted", inv_runs)):
    if len(runs):
        sub = runs[runs.tier.isin(["A", "B"])].copy()
        sub.to_csv(f"{OUT}/tierpass_{tag}.csv", index=False)
        say(f"[{tag}] tierpass rows={len(sub)} (A={int((sub.tier=='A').sum())} B={int((sub.tier=='B').sum())})")

# star-hours
span = lc.groupby("rid", observed=True)["mjd"].agg(lambda s: s.max()-s.min())
star_hours = float(span.sum()) * 24.0
say(f"STARHOURS span_sum_days={float(span.sum()):.1f} star_hours={star_hours:.0f} "
    f"points={len(lc)} median_span_star={span.median():.1f}d")
with open(f"{OUT}/screen_summary.txt", "w") as f:
    f.write("\n".join(log) + f"\nstar_hours={star_hours:.1f}\n")
print("DONE01")
