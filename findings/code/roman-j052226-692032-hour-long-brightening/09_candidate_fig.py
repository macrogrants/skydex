#!/usr/bin/env python
"""Light-curve figure and model comparison for each candidate in results/vet_list_cand.csv.

For every candidate: detrended catalogue PSF light curve (per-exposure points and bins), with four
models fitted on a flat baseline: point-source point-lens with blend fraction <= 1, finite-source
(uniform disc) point lens, Gaussian bump, and flare (instant rise, exponential decay).
chi2 values are rescaled so that the out-of-event residual variance is 1.
Outputs: work/lmc/vet/lc_{det}_d{date}_{sid}.png and results/candidate_models.csv
"""
import os, sys, argparse
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from shapes import shape_tests

SEARCH = os.path.join(WORK, "search"); RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet")
DT_H = 1.9466 / 60
BLUE, ORANGE, AQUA, INK, GREY = "#257de0", "#f47230", "#00b894", "#191919", "#9a9a9a"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--list", default=os.path.join(RES, "vet_list_cand.csv"))
    a = ap.parse_args()
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ev = pd.read_csv(a.list); rows = []
    for _, e in ev.iterrows():
        L = np.load(os.path.join(SEARCH, f"{e.det}_d{int(e.date)}_lc.npz"))
        k = int(np.where(L["sid"] == e.sid)[0][0])
        z = L["z"][k].astype(float); t = L["t"]; ne = len(z)
        sh = shape_tests(z, float(e.sigma), e.i0, e.tE, e.u0, e.a, return_models=True)
        M = sh.pop("_models")
        g = np.isfinite(z)
        base = np.abs(np.arange(ne) - e.i0) > 4 * e.hwhm
        for fac in (3, 2, 1.5):                      # long events: too little baseline beyond 4 HWHM
            if (base & g).sum() >= 30: break
            base = np.abs(np.arange(ne) - e.i0) > fac * e.hwhm
        if (base & g).sum() < 30: base = np.ones(ne, bool)
        best = M.get("finite_source", M["pspl_phys"])
        res = z - best
        k2 = (1.4826 * np.nanmedian(np.abs(res[base & g] - np.nanmedian(res[base & g])))) ** 2
        r = dict(det=e.det, date="AB"[int(e.date)], sid=int(e.sid), n_pts=sh["n_pts"], chi2_rescale=k2)
        for kk, v in sh.items():
            if kk.startswith("chi2"): r[kk] = v / k2
            elif kk != "n_pts": r[kk] = v
        r["peak_time_h"] = float(np.interp(sh["i0_phys"], np.arange(ne), t)); r["mjd_peak"] = float(np.interp(sh["i0_phys"], np.arange(ne), L["mjd"]))
        r["tE_phys_min"] = sh["tE_phys_exp"] * DT_H * 60
        if "fs_tE_exp" in sh:
            r["fs_tE_min"] = sh["fs_tE_exp"] * DT_H * 60; r["fs_tstar_min"] = sh["fs_tE_exp"] * sh["fs_rho"] * DT_H * 60
        rows.append(r)
        # figure: percent flux excess
        sg = float(e.sigma) * 100
        b0 = np.nanmedian(best[base])
        y = (z - b0) * sg
        nb = max(1, int(round(e.hwhm / 3)))
        nbin = ne // nb
        tb = np.array([t[i * nb:(i + 1) * nb].mean() for i in range(nbin)])
        yb = np.array([np.nanmean(y[i * nb:(i + 1) * nb]) if g[i * nb:(i + 1) * nb].sum() >= max(1, nb // 2) else np.nan for i in range(nbin)])
        eb = np.array([sg * np.sqrt(k2) / np.sqrt(max(g[i * nb:(i + 1) * nb].sum(), 1)) for i in range(nbin)])
        t0 = np.interp(e.i0, np.arange(ne), t); hw = e.hwhm * DT_H
        fig, axs = plt.subplots(2, 2, figsize=(11, 6), gridspec_kw=dict(height_ratios=[3, 1.3], hspace=0.08, wspace=0.18), sharex="col")
        for c, lim in enumerate(((t.min() - 0.1, t.max() + 0.1), (max(t.min(), t0 - 7 * hw), min(t.max(), t0 + 7 * hw)))):
            ax = axs[0, c]
            ax.plot(t[g], y[g], ".", ms=3, color=GREY, label="single exposures (66 s)")
            if nb > 1: ax.errorbar(tb, yb, eb, fmt="o", ms=3.5, color=INK, lw=0.8, label=f"{nb}-exposure means")
            for nm, col, ls, lab in (("pspl_phys", BLUE, "-", "point-source point-lens"), ("finite_source", ORANGE, "-", "finite-source point-lens"),
                                     ("gauss", AQUA, "--", "Gaussian"), ("flare", INK, ":", "flare (instant rise, exp. decay)")):
                if nm in M:
                    cname = {"pspl_phys": "chi2_pspl_phys", "finite_source": "chi2_fs", "gauss": "chi2_gauss", "flare": "chi2_flare"}[nm]
                    ax.plot(t, (M[nm] - b0) * sg, ls, color=col, lw=1.4, label=f"{lab}: chi2 = {sh[cname] / k2:.0f}")
            ax.set_xlim(*lim); ax.grid(alpha=0.25); ax.set_ylabel("flux excess (%)")
            if c == 1:
                yy = y[g & (t > lim[0]) & (t < lim[1])]
                ax.set_ylim(np.nanpercentile(yy, 0.5) - 1, np.nanpercentile(yy, 99.5) + 2)
            else:
                ax.legend(fontsize=7, loc="upper left")
            ax.set_title(("full night" if c == 0 else "zoom") + f" - {e.det} date {'AB'[int(e.date)]} sid {int(e.sid)}, F146 = {e.mag:.2f}", fontsize=9)
            ax = axs[1, c]
            rb = np.array([np.nanmean((res * sg)[i * nb:(i + 1) * nb]) if g[i * nb:(i + 1) * nb].sum() >= max(1, nb // 2) else np.nan for i in range(nbin)])
            ax.plot(t[g], (res * sg)[g], ".", ms=2.5, color=GREY)
            if nb > 1: ax.errorbar(tb, rb, eb, fmt="o", ms=3, color=INK, lw=0.8)
            ax.axhline(0, color=ORANGE if "finite_source" in M else BLUE, lw=1)
            ax.set_xlim(*lim); ax.grid(alpha=0.25); ax.set_ylabel("residual (%)"); ax.set_xlabel("hours since first exposure of the date")
        fig.savefig(os.path.join(VET, f"lc_{e.det}_d{int(e.date)}_{int(e.sid)}.png"), dpi=80, bbox_inches="tight"); plt.close(fig)
    out = pd.DataFrame(rows); out.to_csv(os.path.join(RES, "candidate_models.csv"), index=False)
    pd.set_option("display.width", 250); print(out.round(3).T.to_string())
