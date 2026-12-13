"""Figures (RULES sec.8): stage counts, injection recovery, and a
cluster light curve for every deduped passer (viewed by agent)."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import prep_lib as PL

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgesn")
R = os.path.join(W, "results"); FIG = os.path.join(W, "figs"); os.makedirs(FIG, exist_ok=True)

# 1 stage counts
sc = pd.read_csv(os.path.join(R, "stage_counts.csv"))
fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
for ax, col in zip(axes, ["n_C123", "n_pass_C1C6", "n_pass_allcat"]):
    v = sc.set_index("mode")[col]
    ax.bar(["real", "inverted", "shuffled"], [v.get(m, 0) for m in ["real", "inverted", "shuffled"]])
    ax.set_title(col); ax.set_yscale("symlog", linthresh=1)
tot_searched = int(sc.loc[sc[chr(109)+chr(111)+chr(100)+chr(101)]==chr(114)+chr(101)+chr(97)+chr(108), chr(110)+chr(95)+chr(115)+chr(101)+chr(97)+chr(114)+chr(99)+chr(104)+chr(101)+chr(100)].iloc[0]) if len(sc) else 0
fig.suptitle("Single-cluster brightening stages, 108 units (searched total %d star-units)" % tot_searched)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "stage_counts.png"), dpi=130); plt.close(fig)

# 2 injection recovery
ip = os.path.join(R, "injection_recovery.csv")
if os.path.exists(ip):
    g = pd.read_csv(ip)
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.errorbar(g["A"], g["eff_allcat"], yerr=np.sqrt(np.maximum(g["eff_allcat"] * (1 - g["eff_allcat"]), 0) / g["n"]), marker="o", capsize=3)
    ax.plot(g["A"], g["eff_C1C6"], marker="s", label="C1-C6")
    ax.set_xlabel("injected cluster excess A (fractional)"); ax.set_ylabel("recovery fraction")
    ax.set_title("Catalogue-level single-cluster injections"); ax.legend(); ax.set_ylim(-0.05, 1.05)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "injection_recovery.png"), dpi=130); plt.close(fig)

# 3 passer light curves (cluster medians)
pas = pd.read_csv(os.path.join(R, "passers_dedup.csv")) if os.path.exists(os.path.join(R, "passers_dedup.csv")) else pd.DataFrame()
if len(pas):
    BAD = (1 << 1) | (1 << 12)
    cache = {}
    def lcdet(u):
        if u not in cache:
            d = np.load(os.path.join(ROOT, "work/bulge/lc", u + ".npz"))
            F = np.array(d["psf_flux"], dtype="f4")
            bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(d["psf_flags"]) & BAD) != 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
            F[bad] = np.nan
            Fap = np.array(d["aper02_flux"], dtype="f4")
            badap = ~np.isfinite(Fap) | (Fap <= 0) | ((np.asarray(d["image_flags"]) & 1) != 0)
            Fap[badap] = np.nan
            P = PL.prep(F, Fap)
            mjd = np.asarray(d["mjd"], "f8"); lab, clist = PL.clusters_of(mjd)
            cache[u] = (P["r"], P["rap"], clist)
        return cache[u]
    nshow = min(len(pas), 20)
    ncol = 4; nrow = int(np.ceil(nshow / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(3.2 * ncol, 2.4 * nrow), squeeze=False)
    for k in range(nshow):
        r = pas.iloc[k]; ax = axes[k // ncol][k % ncol]
        rr, ra, clist = lcdet(str(r["unit"])); sid = int(r["sid"])
        for ci, idx in enumerate(clist):
            v = rr[sid, idx]; v = v[np.isfinite(v)]
            if v.size:
                col = "red" if ci == int(r["cluster"]) else "k"
                ax.plot([ci] * v.size, v, ".", color=col, ms=4)
            ax.axhline(0.30, color="gray", lw=0.5, ls="--")
        ax.set_title(f"{r[unit]} sid{int(sid)} cl{int(r[cluster])} m={float(r[m_c]):.2f}", fontsize=8)
        ax.set_xlabel("cluster"); ax.set_ylabel("frac resid")
    for k in range(nshow, nrow * ncol):
        axes[k // ncol][k % ncol].axis("off")
    fig.suptitle("Deduped single-cluster passer light curves (cluster medians, red=event)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "passer_lightcurves.png"), dpi=130); plt.close(fig)
print("figures done")
