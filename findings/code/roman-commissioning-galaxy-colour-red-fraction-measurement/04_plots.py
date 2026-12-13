import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json
sys.path.insert(0, "code/muse_quench")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from quench_lib import FIELDS, PRIMARY, load_galaxies, colour_key, colour_name

TH = json.load(open("work/muse_quench/thresholds.json"))["colours"]
SZ = pd.read_csv("work/muse_quench/results/stepzero_summary.csv", dtype={"prog": str})
HIST = pd.read_csv("work/muse_quench/results/stepzero_hist.csv", dtype={"prog": str})
FR = pd.read_csv("work/muse_quench/results/fractions_primary.csv", dtype={"prog": str})
SH = pd.read_csv("work/muse_quench/results/shuffle_bins.csv", dtype={"prog": str})
INJ = pd.read_csv("work/muse_quench/results/inject_colour.csv", dtype={"prog": str})
LAB = {"1049": "COSMOS 1049", "1062": "EDFS 1062", "1084": "PFAC 1084"}
COL = {"1049": "#257de0", "1062": "#f47230", "1084": "#2aa56b"}
os.makedirs("work/muse_quench/figs", exist_ok=True)

# --- Fig 1: step-zero colour histograms (primary per field) ---
fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
for ax, prog in zip(axes, FIELDS):
    pair = PRIMARY[prog]
    name = colour_name(pair)
    s = SZ[(SZ.prog == prog) & (SZ.colour == name)].iloc[0]
    h = HIST[(HIST.prog == prog) & (HIST.colour == name)].sort_values("centre")
    ax.plot(h.centre, h.smoothed, color=COL[prog], lw=1.2, label="smoothed counts")
    ax.fill_between(h.centre, h.smoothed, color=COL[prog], alpha=0.15)
    ax.axvline(s.separator, color="k", lw=1.6, ls="--",
               label=f"frozen sep {s.separator:.2f} ({s.sep_source})")
    ax.axvline(s.gmm_crossing, color="0.45", lw=1.0, ls=":",
               label=f"GMM crossing {s.gmm_crossing:.2f}")
    ax.set_title(f"{LAB[prog]}\n{name}  n={int(s.n):,}, bimodal={s.bimodal}")
    ax.set_xlabel("colour (mag)")
    ax.set_xlim(-1.5, 4.0)
    ax.legend(fontsize=7, frameon=False)
axes[0].set_ylabel("galaxies per 0.1 mag bin (smoothed)")
fig.tight_layout()
fig.savefig("work/muse_quench/figs/stepzero_histograms.png", dpi=150)
plt.close(fig)
print("fig stepzero_histograms.png")

# --- Fig 2: colour vs m158 scatter subsample (primary) ---
rng = np.random.RandomState(20261212)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
for ax, prog in zip(axes, FIELDS):
    d = load_galaxies(prog)
    pair = PRIMARY[prog]
    key = colour_key(pair)
    ok = (d[f"snmin{pair[0]}_{pair[1]}"].values >= 5) & np.isfinite(d[key].values) \
        & (d.m158.values >= 20) & (d.m158.values <= 26.5)
    idx = np.where(ok)[0]
    if len(idx) > 6000:
        idx = rng.choice(idx, 6000, replace=False)
    ax.scatter(d.m158.values[idx], d[key].values[idx], s=2, alpha=0.25, color=COL[prog])
    sep = TH[f"{prog}|{colour_name(pair)}"]["separator"]
    ax.axhline(sep, color="k", lw=1.4, ls="--")
    ax.set_title(f"{LAB[prog]} {colour_name(pair)}")
    ax.set_xlabel("m158 (kron AB)")
    ax.set_xlim(20, 26.5)
    ax.set_ylim(-1, 4)
axes[0].set_ylabel("colour (mag); dashed = frozen separator")
fig.tight_layout()
fig.savefig("work/muse_quench/figs/colour_vs_mag.png", dpi=150)
plt.close(fig)
print("fig colour_vs_mag.png")

# --- Fig 3: red fraction vs mag + shuffle control ---
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, prog in zip(axes, FIELDS):
    t = FR[FR.prog == prog].sort_values("mag_c")
    s = SH[SH.prog == prog].sort_values("mag_c")
    rel = t[t.reliable == True]  # noqa: E712
    unrel = t[t.reliable != True]  # noqa: E712
    ax.errorbar(rel.mag_c, rel.f_red, yerr=rel.f_err, fmt="o-", color=COL[prog],
                ms=4, lw=1.4, capsize=2, label="real, headline-reliable bins")
    if len(unrel):
        ax.errorbar(unrel.mag_c, unrel.f_red, yerr=unrel.f_err, fmt="o", mfc="none",
                    color=COL[prog], ms=4, capsize=2, label="real, not headline-reliable")
    ax.plot(s.mag_c, s.f_shuffle_median, color="0.35", lw=1.2, ls="--",
            label="colour-shuffled median (500x)")
    ax.fill_between(s.mag_c, s.f_shuffle_p16, s.f_shuffle_p84, color="0.35", alpha=0.12)
    ax.set_title(LAB[prog])
    ax.set_xlabel("m158 bin centre")
    ax.set_ylim(-0.03, 1.03)
    ax.legend(fontsize=7, frameon=False)
axes[0].set_ylabel("colour-selected red fraction")
fig.tight_layout()
fig.savefig("work/muse_quench/figs/redfraction_vs_mag.png", dpi=150)
plt.close(fig)
print("fig redfraction_vs_mag.png")

# --- Fig 4: completeness ---
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, prog in zip(axes, FIELDS):
    t = FR[FR.prog == prog].sort_values("mag_c")
    ax.plot(t.mag_c, t.colour_meas_frac, "o-", color=COL[prog], ms=4, lw=1.4,
            label="empirical colour-measurable / galaxy")
    ax.plot(t.mag_c, t.faintcounts_Cgal, "s--", color="0.35", ms=4, lw=1.2,
            label="faintcounts galaxy completeness (catalogue-level)")
    for kind, ls in (("red", "-"), ("blue", "--")):
        g = INJ[(INJ.prog == prog) & (INJ.kind == kind)].sort_values("mag_true")
        ax.plot(g.mag_true, g.frac_recovered, ls=ls, color="k" if kind == "red" else "0.55",
                marker="^" if kind == "red" else "v", ms=4, lw=1.2,
                label=f"colour-injection recovery: {kind} templates")
    ax.axhline(0.30, color="0.7", lw=0.8, ls=":")
    ax.set_title(LAB[prog])
    ax.set_xlabel("m158 bin centre / true mag")
    ax.set_ylim(-0.03, 1.05)
    ax.legend(fontsize=6.5, frameon=False)
axes[0].set_ylabel("fraction")
fig.tight_layout()
fig.savefig("work/muse_quench/figs/completeness.png", dpi=150)
plt.close(fig)
print("fig completeness.png")
for f in ("stepzero_histograms.png", "colour_vs_mag.png", "redfraction_vs_mag.png", "completeness.png"):
    p = f"work/muse_quench/figs/{f}"
    print(f, os.path.getsize(p), "bytes")
    assert os.path.getsize(p) > 5000, f"figure looks empty: {f}"
