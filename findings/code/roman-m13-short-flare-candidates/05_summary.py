#!/usr/bin/env python
"""Aggregate counts/controls/injections/pixel/catalogues into summary.txt + figures."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, glob
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "work", "muse_m13flare", "results")
FIG = os.path.join(ROOT, "work", "muse_m13flare", "figs"); os.makedirs(FIG, exist_ok=True)
lines = []
def log(s=""): print(s, flush=True); lines.append(str(s))
summaries = []
for f in sorted(glob.glob(os.path.join(RES, "wfi*_d*_summary.json"))):
    try: summaries.append(json.load(open(f)))
    except Exception: pass
tot = {"nstar": 0, "nqual": 0, "nexp": 0, "star_hours": 0.0}
agg = {}
for mode in ("real", "inv", "scr"):
    for stage in ("screen", "after_simult", "stageB", "stageB_L1", "stageB_L2"):
        agg[(mode, stage)] = 0
for s in summaries:
    tot["nstar"] += s["nstar"]; tot["nqual"] += s["nqual"]; tot["nexp"] += s["nexp"]; tot["star_hours"] += s["star_hours_qual"]
    for mode in ("real", "inv", "scr"):
        for stage in ("screen", "after_simult", "stageB", "stageB_L1", "stageB_L2"):
            agg[(mode, stage)] += int(s["counts"][mode].get(stage, 0))
log(f"sets={len(summaries)} nstar_rows={tot['nstar']} nqual_star_sets={tot['nqual']} exposures_sum={tot['nexp']} star_hours_qual={tot['star_hours']:.3e}")
log("counts mode/stage: " + "; ".join(f"{m}/{s}={agg[(m,s)]}" for m in ("real","inv","scr") for s in ("screen","after_simult","stageB","stageB_L1","stageB_L2")))
# injections
inj_files = sorted(glob.glob(os.path.join(RES, "*_inj.csv")))
eff_rows = []
if inj_files:
    I = pd.concat([pd.read_csv(f) for f in inj_files], ignore_index=True)
    for (A, th), g in I.groupby(["A", "th_cad"]):
        eff_rows.append(dict(A=A, th_cad=th, n=len(g), rec=float(g.recovered.mean()), recB=float(g.recovered_stageB.mean()),
                             recB_L1=float(((g.run_len == 1) & g.recovered_stageB).mean()),
                             recB_L2=float(((g.run_len == 2) & g.recovered_stageB).mean()),
                             frac_run3plus=float((g.maxrun_2p5 >= 3).mean())))
    E = pd.DataFrame(eff_rows).sort_values(["A", "th_cad"])
    E.to_csv(os.path.join(RES, "injection_efficiency.csv"), index=False)
    log("injection efficiency (StageB recovery):")
    log(E.to_string(index=False))
else:
    log("injections: none found")
# pixel
px = None
if os.path.exists(os.path.join(RES, "pixel_check.csv")):
    px = pd.read_csv(os.path.join(RES, "pixel_check.csv"))
    if len(px):
        log(f"pixel vetted={len(px)} pass={int(px.pixel_pass.sum()) if 'pixel_pass' in px else 0}")
        log(px.to_string(index=False))
    else: log("pixel vetted=0")
unk = pd.DataFrame()
if os.path.exists(os.path.join(RES, "unknown.csv")):
    unk = pd.read_csv(os.path.join(RES, "unknown.csv"))
    log(f"UNKNOWN={len(unk)}")
    if len(unk): log(unk.to_string(index=False))
# limits (95% Poisson UL = 3.0 events when 0 passers, using pixel-pass count Np)
Np = int(px.pixel_pass.sum()) if px is not None and len(px) and "pixel_pass" in px else 0
def ul95(n):
    # 0->3.00, else approx Garwood 95% upper (chi2 approx via Wilson-Hilferty)
    from scipy.stats import chi2
    return float(0.5 * chi2.ppf(0.95, 2 * (n + 1)))
log(f"pixel_pass={Np} UL95_events={ul95(Np):.2f} raw_rate_UL_per_star_hour={ul95(Np)/tot['star_hours']:.3e}" if tot['star_hours'] else "no star-hours")
json.dump(dict(tot=tot, agg={f"{m}/{s}": agg[(m, s)] for m in ("real","inv","scr") for s in ("screen","after_simult","stageB","stageB_L1","stageB_L2")},
               n_unknown=int(len(unk)), n_pixel_pass=Np, ul95_events=ul95(Np)),
          open(os.path.join(RES, "aggregate.json"), "w"), indent=1, sort_keys=True)
open(os.path.join(RES, "summary.txt"), "w").write("\n".join(lines) + "\n")
# figures
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    stages = ["screen", "after_simult", "stageB"]
    x = np.arange(len(stages)); wdt = 0.25
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    for i, m in enumerate(("real", "inv", "scr")):
        ax.bar(x + (i - 1) * wdt, [agg[(m, s)] for s in stages], wdt, label=m)
    ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(stages); ax.set_ylabel("events (log)")
    ax.set_title("M13 F146 L=1/2 screen counts: real vs inverted vs scrambled"); ax.legend(); fig.tight_layout()
    fig.savefig(os.path.join(FIG, "counts.png"), dpi=110); plt.close(fig)
    if eff_rows:
        E = pd.DataFrame(eff_rows)
        fig, ax = plt.subplots(figsize=(7.5, 3.2))
        for th, g in E.groupby("th_cad"):
            ax.plot(g.A.values, g.recB.values, marker="o", label=f"t_half={th:g} cad")
        ax.set_xlabel("injected peak fractional amplitude A"); ax.set_ylabel("StageB recovery (L=1/2)")
        ax.set_title("Injection recovery, M13 F146 ultra-short slice"); ax.legend(); fig.tight_layout()
        fig.savefig(os.path.join(FIG, "efficiency.png"), dpi=110); plt.close(fig)
except Exception as e:
    log(f"fig fail {e}")
print("05 DONE", flush=True)
