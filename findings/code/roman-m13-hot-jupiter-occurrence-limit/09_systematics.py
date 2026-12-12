#!/usr/bin/env python
"""Per-exposure systematics of the time-series sets, from the *_sys.npz files written by 05_search.py:
pointing offsets, common-mode flux trend (median over quiet stars; each flux type), per-exposure noise scale,
bad exposures and the leading principal components of the quiet-star residuals.

  09_systematics.py <ds> <det> <date> [<ds> <det> <date> ...]
Outputs: work/exoplanet/results/systematics_<ds>_<det>_d<date>.png and systematics_summary.csv (all sets found).
"""
import os, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

RES = os.path.join(WORK, "results")


def one(ds, det, date):
    Z = np.load(os.path.join(WORK, "search", ds, f"{det}_d{date}_sys.npz"))
    t = Z["t"]
    fig, ax = plt.subplots(5, 1, figsize=(11, 12), sharex=True)
    ax[0].plot(t, Z["sx"], ".", ms=3, label="x"); ax[0].plot(t, Z["sy"], ".", ms=3, label="y")
    ax[0].set_ylabel("pointing offset (pixels)"); ax[0].legend(ncol=2, fontsize=8)
    for fx in DATASETS[ds]["fluxes"]:
        ax[1].plot(t, 100 * Z[f"{fx}_cm_med"], ".", ms=3, label=fx)
        ax[2].plot(t, Z[f"{fx}_s_exp"], ".", ms=3, label=fx)
        bad = Z[f"{fx}_bad_exp"]
        if bad.any(): ax[2].plot(t[bad], Z[f"{fx}_s_exp"][bad], "x", color="k", ms=6)
    ax[1].set_ylabel("common mode (% of flux)\nmedian over quiet stars"); ax[1].legend(ncol=3, fontsize=8)
    ax[2].set_ylabel("per-exposure noise scale\n(x = dropped)"); ax[2].legend(ncol=3, fontsize=8)
    fx0 = "ap04" if "ap04" in DATASETS[ds]["fluxes"] else DATASETS[ds]["fluxes"][0]
    B = Z[f"{fx0}_B"]; ev = Z[f"{fx0}_ev"]
    for k in range(min(3, len(B))):
        ax[3].plot(t, B[k] + 0.25 * k, ".", ms=3, label=f"PC{k + 1} ({100 * ev[k]:.1f}% of variance)")
    ax[3].set_ylabel(f"principal components\n({fx0}; offset for clarity)"); ax[3].legend(ncol=3, fontsize=8)
    C = Z[f"{fx0}_C"]                      # (mag bin, cell y, cell x, exposure)
    for b in range(C.shape[0]):
        ax[4].plot(t, 100 * np.median(C[b].reshape(-1, C.shape[-1]), axis=0) + 0.3 * b, ".", ms=2, label=f"mag bin {b}")
    ax[4].set_ylabel(f"common mode by magnitude bin\n({fx0}, %, offset 0.3 per bin)"); ax[4].legend(ncol=5, fontsize=7)
    ax[4].set_xlabel("hours since the first exposure")
    ax[0].set_title(f"{ds} {det} date {date}: per-exposure systematics ({len(t)} exposures)")
    plt.tight_layout(); plt.savefig(os.path.join(RES, f"systematics_{ds}_{det}_d{date}.png"), dpi=100); plt.close()


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    a = sys.argv[1:]
    for i in range(0, len(a), 3):
        one(a[i], a[i + 1], int(a[i + 2]))
    rows = []
    for f in sorted(glob.glob(os.path.join(WORK, "search", "*", "*_sys.npz"))):
        ds = f.split(os.sep)[-2]; b = os.path.basename(f); det, date = b[:5], int(b[7])
        Z = np.load(f)
        r = dict(ds=ds, det=det, date=date, n_exp=len(Z["t"]), T_h=float(Z["t"].max()), point_rms_x=float(np.std(Z["sx"])), point_rms_y=float(np.std(Z["sy"])))
        for fx in DATASETS[ds]["fluxes"]:
            r[f"cm_rms_pct_{fx}"] = float(100 * np.std(Z[f"{fx}_cm_med"])); r[f"cm_p2p_pct_{fx}"] = float(100 * np.ptp(Z[f"{fx}_cm_med"]))
            r[f"n_bad_{fx}"] = int(Z[f"{fx}_bad_exp"].sum()); r[f"pc1_var_{fx}"] = float(Z[f"{fx}_ev"][0])
        rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(RES, "systematics_summary.csv"), index=False)
    print(pd.DataFrame(rows).round(3).to_string())
