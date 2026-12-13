"""Figures + summary.txt for muse_cvnovae (reads 01-04 outputs).
Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_cvnovae/results"; FIG = f"{ROOT}/work/muse_cvnovae/figs"
os.makedirs(FIG, exist_ok=True)
lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
runs = pd.read_csv(f"{OUT}/runs_real.csv")
scr = pd.read_csv(f"{OUT}/runs_scrambled.csv")
inv = pd.read_csv(f"{OUT}/runs_inverted.csv")
inj = pd.read_csv(f"{OUT}/injection_summary.csv")
pix = pd.read_csv(f"{OUT}/pixel_check.csv")
ver = pd.read_csv(f"{OUT}/pixel_latent_verdicts.csv")

elev = lc[(lc.y.values >= 0.30) & (lc.y.values/lc.dyt.values >= 6.0)].copy()
elev["z"] = elev.y.values / elev.dyt.values
elev.to_csv(f"{OUT}/elevated_points.csv", index=False)

# fig1: light curves of the 5 elevated stars
stars = sorted(elev.rid.unique().astype(int))
fig, axes = plt.subplots(5, 1, figsize=(10, 11), sharex=True)
for ax, rid in zip(axes, stars):
    g = lc[lc.rid == rid]
    ax.plot(g.mjd.values, g.y.values, ".", ms=2, alpha=0.6)
    e = elev[elev.rid == rid]
    ax.plot(e.mjd.values, e.y.values, "o", ms=7, mfc="none", mec="red", mew=1.5)
    ax.axhline(0.30, color="red", lw=0.8, ls="--")
    ax.set_ylabel("y")
    ax.set_title(f"rid {int(rid)} RA {g.ra.iloc[0]:.5f} Dec {g.dec.iloc[0]:.5f}: "
                 f"{len(e)} elevated point(s), peak y={e.y.max():.2f}", fontsize=10)
    ax.set_ylim(-0.6, max(0.5, float(e.y.max()) * 1.15 + 0.1))
axes[-1].set_xlabel("MJD")
fig.tight_layout(); fig.savefig(f"{FIG}/lc_elevated_stars.png", dpi=110); plt.close(fig)

# fig2: real vs controls counts
def counts(df):
    return dict(elev=np.nan, runs=len(df), tA=int((df.tier == "A").sum()) if len(df) else 0,
                tB=int((df.tier == "B").sum()) if len(df) else 0)
fig, ax = plt.subplots(figsize=(8, 4.5))
modes = ["real", "scrambled", "inverted"]
import re
txt = open(f"{OUT}/screen_summary.txt").read()
elevmap = {}
for m in modes:
    mm = re.search(rf"\[{m}\] elev_points=(\d+)", txt)
    elevmap[m] = int(mm.group(1)) if mm else 0
x = np.arange(3); w = 0.25
ax.bar(x - w, [elevmap[m] for m in modes], w, label="elevated points (y>=0.30,z>=6)")
ax.bar(x, [counts(d)["runs"] for d in (runs, scr, inv)], w, label="runs n>=2")
ax.bar(x + w, [counts(d)["tA"] + counts(d)["tB"] for d in (runs, scr, inv)], w, label="Tier A+B screen")
ax.set_xticks(x); ax.set_xticklabels(modes); ax.set_ylabel("count"); ax.set_yscale("log")
ax.set_title("PFAC 1084 dwarf-nova-like outburst screen: real vs controls")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{FIG}/counts_real_controls.png", dpi=110); plt.close(fig)

star_hours = 4160399.0  # from 01_screen (recomputed below from lc spans for the record)
span = lc.groupby("rid", observed=True)["mjd"].agg(lambda s: s.max()-s.min())
star_hours = float(span.sum()) * 24.0
N = int(lc.rid.nunique())
lines = []
lines.append("MUSE_CVNOVAE SUMMARY (frozen RULES 2026-12-13T14:04Z)")
lines.append(f"sample: {N} searchable stars, {len(lc)} points, 250 exposures, 12 nights, span 66.7d")
lines.append(f"star_hours={star_hours:.0f}")
for tag, df in (("real", runs), ("scrambled", scr), ("inverted", inv)):
    tA = int((df.tier == "A").sum()) if len(df) else 0
    tB = int((df.tier == "B").sum()) if len(df) else 0
    cand = int(df.candidate_screen.sum()) if len(df) and "candidate_screen" in df else 0
    lines.append(f"{tag}: elev_points={elevmap[tag]} runs_n>=2={len(df)} tierA={tA} tierB={tB} "
                 f"candidate_screen_nodedupe={cand} wild_veto={int(df.wild_veto.sum()) if len(df) else 0}")
lines.append("elevated stars (real, y>=0.30 & z>=6):")
for rid, e in elev.groupby("rid"):
    g = lc[lc.rid == rid]
    lines.append(f"  rid{int(rid)} RA{g.ra.iloc[0]:.5f} Dec{g.dec.iloc[0]:.5f} n_elev={len(e)} peak_y={e.y.max():.3f} "
                 f"dates={sorted(e.date.astype(str).unique())} dedupe={'yes' if int(rid) in (61772,134116,72628,99675,18560,29749,67268,84162,126949,819559,924680,78397,202038) else 'no'}")
lines.append("diagnostic pixel (rid61772 wild runs, amendment): "
             + "; ".join(f"y={r.cat_y:.2f}->pix {r.pixel_frac:+.3f}" for r in pix.itertuples()))
lines.append("injections (150/config):")
for r in inj.itertuples():
    lines.append(f"  {r.shape} A={r.A}: pass={r.npass}/{r.n} eff={r.eff:.3f} tierA={r.nA} effA={r.effA:.3f}")
lines.append("limits (0 claim-ready Tier A; 95% Poisson <3.0 expected / eff):")
for shape, A in (("box2n", 0.5), ("box2n", 1.0), ("box1n", 1.0), ("box1n", 0.3), ("gauss05", 1.0), ("gauss1d", 1.0)):
    r = inj[(inj["shape"] == shape) & (inj["A"] == A)].iloc[0]
    for lab, eff in (("TierA", r.effA), ("TierA+B", r.eff)):
        if eff <= 0: continue
        frac = 3.0 / (N * eff) * 100
        rate = 3.0 / (star_hours * eff)
        lines.append(f"  {shape} A={A} {lab}: eff={eff:.3f} frac<{frac:.3f}% rate<{rate:.2e}/star-hour (<{rate*8766:.4f}/star-year)")
lines.append("claim-ready after screen+pixel+latent: 0")
open(f"{OUT}/summary.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
print("DONE05")
