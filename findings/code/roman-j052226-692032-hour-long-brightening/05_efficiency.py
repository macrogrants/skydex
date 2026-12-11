#!/usr/bin/env python
"""Step 5: survey coverage, photometric precision and injection/recovery efficiency.

Applies exactly the cuts of cuts.json (via 04_select.select_all) to the injected PSPL sample
and to the flare-shaped injected sample, for each selection (frozen = pre-registered C1-C11;
refined = frozen + P1-P3; E = amplitude-scaled E6-E8 + P1-P3; EnoC11 = E without the date-A
drift cut).  "Recovered" = passes the selection AND the fitted peak time agrees with the
injected one.  Run 04_select.py first.

Outputs (work/lmc/results/): star_counts.csv, precision_vs_mag.csv, injections_all.parquet,
flares_all.parquet, inj_cutflow.csv, eff_tE_mag_{sel}_date{A,B}.csv, eff_tE_A0_{sel}_date{A,B}.csv,
eff_fwhm.csv, eff_vs_S.csv, eff_summary.csv, flare_leakage.csv, efficiency.png
"""
import os, sys, glob, json, importlib.util
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
spec = importlib.util.spec_from_file_location("sel", os.path.join(os.path.dirname(__file__), "04_select.py"))
sel = importlib.util.module_from_spec(spec); spec.loader.exec_module(sel)

SEARCH, RES = sel.SEARCH, sel.RES
C = sel.CUTS
DT_H = sel.DT_H
TE_EDGES = np.array([0.02, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.4, 12.8, 30.0])        # hours
MAG_EDGES_E = np.array([16, 18, 19.5, 20.5, 21.5, 23.5])
EXC_EDGES = np.array([0.006, 0.03, 0.1, 0.34, 1.0, 10.0, 100.0])                        # peak A0-1
SELS = ("frozen", "refined", "E", "EnoC11")
DN = {0: "A", 1: "B"}


def stars_all():
    fs = sorted(glob.glob(os.path.join(SEARCH, "*_stars.parquet")))
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)


def c1_mask(df, magcol="mag"):
    return (df[magcol] >= C["mag_min"]) & (df.sat_frac <= C["sat_frac_max"]) & (df.x > C["edge_pix"]) & \
           (df.x < 4088 - C["edge_pix"]) & (df.y > C["edge_pix"]) & (df.y < 4088 - C["edge_pix"])


def wmean(x, w):
    return float((x * w).sum() / w.sum()) if w.sum() > 0 else np.nan


def load_inj(kind, real):
    fs = sorted(glob.glob(os.path.join(SEARCH, f"*_{kind}.parquet")))
    inj = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    inj["mag"] = inj.mag0
    for c in ("fit_ok", "dchi2", "i0", "hwhm", "a", "chi2", "chi2_poly6", "S_res_sim", "asym_res", "dchi2_skew"):
        if c not in inj: inj[c] = np.nan
    flows = sel.select_all(inj, "S_inj", ref=real)
    return inj, flows


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    st = stars_all()
    st["c1"] = st.qual & c1_mask(st)
    # ---- star counts, time spans, photometric precision
    rows = []
    for (det, date), g in st.groupby(["det", "date"]):
        ep = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv"))
        rows.append(dict(det=det, date=date, n_ref=len(g), n_quality=int(g.qual.sum()), n_searched=int(g.c1.sum()),
                         n_exp=len(ep), n_exp_rejected=int(ep.bad.sum()), span_h=float(ep.t_h.max() - ep.t_h.min() + DT_H),
                         mjd_start=float(ep.mjd.min()), mjd_end=float(ep.mjd.max()),
                         mag_p01=float(g[g.c1].mag.quantile(0.01)), mag_p50=float(g[g.c1].mag.median()), mag_p99=float(g[g.c1].mag.quantile(0.99))))
    sc = pd.DataFrame(rows); sc["star_hours"] = sc.n_searched * sc.span_h
    sc.to_csv(os.path.join(RES, "star_counts.csv"), index=False)
    print(sc.groupby("date")[["n_ref", "n_quality", "n_searched", "star_hours"]].sum())
    print("exposures per date:", sc.groupby("date").n_exp.first().to_dict(), "rejected (median per det):", sc.groupby("date").n_exp_rejected.median().to_dict(),
          "max:", sc.groupby("date").n_exp_rejected.max().to_dict())
    print("searched-star magnitude percentiles 1/50/99:", st[st.c1].mag.quantile([0.01, 0.5, 0.99]).round(2).values)
    pr = []
    for date in (0, 1):
        g = st[(st.date == date) & st.c1]
        for lo in np.arange(16, 23.5, 0.5):
            b = g[(g.mag >= lo) & (g.mag < lo + 0.5)]
            if len(b) < 20: continue
            pr.append(dict(date=DN[date], mag_lo=lo, n=len(b), sigma_med=b.sigma.median(), sigma_p16=b.sigma.quantile(0.16), sigma_p84=b.sigma.quantile(0.84)))
    pr = pd.DataFrame(pr); pr.to_csv(os.path.join(RES, "precision_vs_mag.csv"), index=False)
    print(pr.pivot(index="mag_lo", columns="date", values=["n", "sigma_med"]).round(4).to_string())

    # ---- PSPL injections
    real = pd.read_parquet(os.path.join(RES, "evaluated_real.parquet"))       # run 04_select.py first
    inj, flows = load_inj("inj", real)
    ep_t = {}
    for (det, date), g in inj.groupby(["det", "date"]):
        ep_t[(det, date)] = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv")).t_h.values
    t_fit = np.array([np.interp(i0, np.arange(len(ep_t[(d, k)])), ep_t[(d, k)]) if np.isfinite(i0) else np.nan
                      for i0, d, k in zip(inj.i0.values, inj.det.values, inj.date.values)])
    inj["t0_fit_h"] = t_fit
    tol = np.maximum(3 * DT_H, 2 * inj.hwhm.fillna(0).values * DT_H)
    t_ok = np.abs(t_fit - inj.t0_h.values) <= tol
    q = inj.qual_inj.values
    for s_ in SELS:
        inj["rec_" + s_] = inj["pass_" + s_].values & q & t_ok
    inj["exc0"] = inj.A0 - 1
    inj.to_parquet(os.path.join(RES, "injections_all.parquet"))
    cf = {}
    for s_ in ("frozen", "E", "EnoC11"):
        col = {"injected (quality stars)": len(inj), "quality after injection": int(q.sum())}
        for name, m in flows[s_].items():
            if m is not None: col[name] = int((m & q).sum())
        col["peak time consistent with injection"] = int(inj["rec_" + ("refined" if s_ == "frozen" else s_)].sum())
        cf[s_] = pd.Series(col)
        print(f"\ninjection cut-flow, selection {s_} (log-uniform tE 0.02-30 h, log-uniform u0 0.01-4, all dates):"); print(cf[s_].to_string())
    pd.concat(cf, axis=1).to_csv(os.path.join(RES, "inj_cutflow.csv"))

    # ---- efficiency tables (relative to searched C1 stars; u0 reweighted to uniform in [0,1])
    inj_c1 = inj[c1_mask(inj)].copy()
    inj_c1["w_u"] = inj_c1.u0_inj.values * (inj_c1.u0_inj.values <= 1.0)
    tE_lab = [f"{TE_EDGES[i]:g}-{TE_EDGES[i + 1]:g}" for i in range(len(TE_EDGES) - 1)]
    eff_all = {}
    for s_ in SELS:
        for date in (0, 1):
            g = inj_c1[inj_c1.date == date]
            tab = np.full((len(TE_EDGES) - 1, len(MAG_EDGES_E)), np.nan); ntab = np.zeros(len(TE_EDGES) - 1, int)
            for i in range(len(TE_EDGES) - 1):
                a = g[(g.tE_h >= TE_EDGES[i]) & (g.tE_h < TE_EDGES[i + 1])]
                ntab[i] = int((a.u0_inj <= 1).sum())
                for j in range(len(MAG_EDGES_E)):
                    b = a if j == len(MAG_EDGES_E) - 1 else a[(a.mag >= MAG_EDGES_E[j]) & (a.mag < MAG_EDGES_E[j + 1])]
                    tab[i, j] = wmean(b["rec_" + s_].values.astype(float), b.w_u.values)
            cols = [f"mag {MAG_EDGES_E[j]:g}-{MAG_EDGES_E[j + 1]:g}" for j in range(len(MAG_EDGES_E) - 1)] + ["all mags"]
            df = pd.DataFrame(tab, columns=cols, index=tE_lab); df.index.name = "tE_hours"; df["n_inj_u0<1"] = ntab
            df.to_csv(os.path.join(RES, f"eff_tE_mag_{s_}_date{DN[date]}.csv"))
            eff_all[(s_, date)] = df
            if s_ in ("E", "frozen") or (s_ == "EnoC11" and date == 0):
                print(f"\nEfficiency, selection {s_}, u0 uniform in [0,1] (A0 >= 1.34), date {DN[date]}:"); print(df.round(3).to_string())
            tab = np.full((len(TE_EDGES) - 1, len(EXC_EDGES) - 1), np.nan)
            for i in range(len(TE_EDGES) - 1):
                for j in range(len(EXC_EDGES) - 1):
                    b = g[(g.tE_h >= TE_EDGES[i]) & (g.tE_h < TE_EDGES[i + 1]) & (g.exc0 >= EXC_EDGES[j]) & (g.exc0 < EXC_EDGES[j + 1])]
                    tab[i, j] = b["rec_" + s_].mean() if len(b) >= 20 else np.nan
            df2 = pd.DataFrame(tab, columns=[f"A0-1 {EXC_EDGES[j]:g}-{EXC_EDGES[j + 1]:g}" for j in range(len(EXC_EDGES) - 1)], index=tE_lab)
            df2.index.name = "tE_hours"; df2.to_csv(os.path.join(RES, f"eff_tE_A0_{s_}_date{DN[date]}.csv"))
            if s_ == "E" or (s_ == "EnoC11" and date == 0):
                print(f"\nEfficiency vs tE and peak excess A0-1, selection {s_}, date {DN[date]}:"); print(df2.round(3).to_string())
    # efficiency vs FWHM duration (u0<=1 weighted), per date and selection
    FW = np.array([0.05, 0.1, 0.17, 0.33, 0.67, 1.33, 2.67, 5.33, 10.67, 21.3, 60])
    rows = []
    for date in (0, 1):
        g = inj_c1[inj_c1.date == date]
        for i in range(len(FW) - 1):
            b = g[(g.fwhm_h >= FW[i]) & (g.fwhm_h < FW[i + 1])]
            r = dict(date=DN[date], fwhm_h=f"{FW[i]:g}-{FW[i + 1]:g}", n=int((b.u0_inj <= 1).sum()))
            for s_ in SELS: r["eff_" + s_] = wmean(b["rec_" + s_].values.astype(float), b.w_u.values)
            rows.append(r)
    fw = pd.DataFrame(rows); fw.to_csv(os.path.join(RES, "eff_fwhm.csv"), index=False)
    print("\nEfficiency vs FWHM duration (hours), u0 uniform in [0,1]:"); print(fw.round(3).to_string())
    # efficiency vs injected trigger S/N (all injections with FWHM 0.15-8 h; shows the strong-event behaviour)
    rows = []
    SB = [8, 12, 20, 40, 100]
    for date in (0, 1):
        g = inj_c1[(inj_c1.date == date) & inj_c1.qual_inj & (inj_c1.fwhm_h > 0.15) & (inj_c1.fwhm_h < 8)]
        for i in range(len(SB) - 1):
            b = g[(g.S_inj >= SB[i]) & (g.S_inj < SB[i + 1])]
            r = dict(date=DN[date], S_inj=f"{SB[i]}-{SB[i + 1]}", n=len(b))
            for s_ in SELS: r["eff_" + s_] = b["rec_" + s_].mean()
            rows.append(r)
    es_ = pd.DataFrame(rows); es_.to_csv(os.path.join(RES, "eff_vs_S.csv"), index=False)
    print("\nRecovered fraction of triggered injections (FWHM 0.15-8 h) vs trigger S/N:"); print(es_.round(3).to_string())
    # effective star-hours per tE bin
    nsh = sc.groupby("date").star_hours.sum()
    rows = []
    for i in range(len(TE_EDGES) - 1):
        r = dict(tE_hours=tE_lab[i])
        for s_ in SELS:
            tot = 0
            for date in (0, 1):
                e = eff_all[(s_, date)]["all mags"].values[i]; r[f"eff_{s_}_date{DN[date]}"] = e; tot += e * nsh.get(date, 0)
            r[f"eff_star_hours_{s_}"] = tot
        rows.append(r)
    es = pd.DataFrame(rows)
    # INFERRED, order of magnitude only: number of events expected if the whole Milky Way halo were made of
    # compact lenses producing events of this tE.  Rate per source star for impact parameter u0 <= 1:
    # Gamma = (2/pi) * tau / tE, with tau = 4.7e-7 the standard-halo optical depth toward the LMC for a
    # halo fraction f = 1 (Alcock et al. 2000 'model S'); N = Gamma * (efficiency-weighted star-hours).
    TAU_LMC = 4.7e-7
    tmid = np.sqrt(TE_EDGES[:-1] * TE_EDGES[1:])
    for s_ in SELS:
        es[f"N_expected_f1_{s_}"] = (2 / np.pi) * TAU_LMC / tmid * es[f"eff_star_hours_{s_}"].values
    es.to_csv(os.path.join(RES, "eff_summary.csv"), index=False)
    print("\nstar-hours searched per date:", nsh.round(0).to_dict(), "total", float(nsh.sum()))
    print(es.round(4).to_string())

    # ---- flare-shaped injections: how often does a flare pass the microlensing selection?
    if glob.glob(os.path.join(SEARCH, "*_flare.parquet")):
        fl, _ = load_inj("flare", real)
        fl.to_parquet(os.path.join(RES, "flares_all.parquet"))
        fl = fl[c1_mask(fl) & fl.qual_inj]
        rows = []
        TB = [2, 5, 10, 20, 45, 90, 180]
        for date in (0, 1):
            g = fl[fl.date == date]
            for i in range(len(TB) - 1):
                b = g[(g.tau_h * 60 >= TB[i]) & (g.tau_h * 60 < TB[i + 1])]
                r = dict(date=DN[date], decay_min=f"{TB[i]}-{TB[i + 1]}", n_injected=len(b), n_triggered=int((b.S_inj >= C["S_trig"]).sum()))
                for s_ in SELS: r["n_pass_" + s_] = int(b["pass_" + s_].sum())
                rows.append(r)
            r = dict(date=DN[date], decay_min="all", n_injected=len(g), n_triggered=int((g.S_inj >= C["S_trig"]).sum()))
            for s_ in SELS: r["n_pass_" + s_] = int(g["pass_" + s_].sum())
            rows.append(r)
        lk = pd.DataFrame(rows); lk.to_csv(os.path.join(RES, "flare_leakage.csv"), index=False)
        print("\nFlare-shaped injections (rise e-fold = 0.15 x decay e-fold; peak excess 1%-300%) passing each selection:"); print(lk.to_string())
    # figure
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
        tc = np.sqrt(TE_EDGES[:-1] * TE_EDGES[1:])
        for ax, date in zip(axs, (0, 1)):
            df = eff_all[("E", date)]
            ramp = ["#9cc7f5", "#6aa9ec", "#257de0", "#1a5aa8", "#0f3a70"]     # one hue, light -> dark = bright -> faint
            for k, c in enumerate([c for c in df.columns if c.startswith("mag ")]):
                ax.plot(tc, df[c].values, "o-", ms=3, lw=1.2, color=ramp[k], label="F146 " + c[4:])
            ax.plot(tc, df["all mags"].values, "s-", ms=4, lw=2, color="#191919", label="all magnitudes (selection E)")
            ax.plot(tc, eff_all[("frozen", date)]["all mags"].values, "s--", ms=3, lw=1.2, color="#f47230", label="all magnitudes (frozen cuts only)")
            ax.set_xscale("log"); ax.set_xlabel("Einstein time tE (hours)"); ax.set_title(f"date {'A (2026-11-17, 6.9 h)' if date == 0 else 'B (2026-11-29/30, 21.0 h)'}", fontsize=10)
            ax.grid(alpha=0.3)
        axs[0].set_ylabel("recovery efficiency (u0 uniform in [0,1])"); axs[1].legend(fontsize=7)
        plt.tight_layout(); plt.savefig(os.path.join(RES, "efficiency.png"), dpi=90)
    except Exception as e:
        print("plot failed", e)
