"""Collect the runs: z-scores against the shifted-phase controls, split tests, injection efficiency,
per-planet opacity limits; tables and figures in work/exobelt/summary/."""
import os, sys, json, re, glob
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "exobelt"); OUT = os.path.join(W, "summary"); os.makedirs(OUT, exist_ok=True)
COL = {"a_kepler_sc": "#257de0", "b_tess": "#f47230", "c_hz_small": "#00b894"}
LAB = {"a_kepler_sc": "(a) Kepler short cadence", "b_tess": "(b) TESS 2-minute", "c_hz_small": "(c) small, near habitable zone"}
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
EARTH, SN_THRESH, SALLMEN = 3e-13, 1e-4, 1e-2
# Dropped after the run (METHOD amendment A8): grazing transit, radius ratio not constrained by the fit
DROP = {"TOI-2295 b": "dropped after the run: grazing transit (b = 0.95), fitted R_p/R* 0.18-0.25 against 0.104 published"}


def slug(name): return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")


def loo_z(c):
    z = np.full(c.shape, np.nan)
    for i in range(c.shape[0]):
        o = np.delete(c, i, 0)
        z[i] = (c[i] - o.mean(0)) / o.std(0, ddof=1)
    return z


def main():
    tg = pd.read_csv(os.path.join(W, "targets", "targets.csv")).set_index("pl_name")
    rows, prow, zreal, zctrl, injrows = [], [], [], [], []
    for name in tg.index:
        p = os.path.join(W, "runs", slug(name) + ".json")
        if not os.path.exists(p): prow.append(dict(planet=name, group=tg.group[name], status="not run")); continue
        R = json.load(open(p))
        for tier, T in R["tiers"].items():
            base = dict(planet=name, group=R["group"], cadence=R["cadence"], tier=tier, status=T["status"])
            if "real" in T:
                re_ = T["real"]; cfg = T["cfg"]
                base.update(nwin=re_["nwin"], npts=re_["npts"], sig_pt_ppm=1e6 * re_["sig_pt"], timing=re_["mode"]["timing"], snr_all=re_["mode"]["snr_all"],
                            k_fit=re_["theta"][0], k_arch=cfg["k_arch"], T14_h=24 * re_["theta"][1], b_fit=re_["theta"][2], chi2_red=re_["chi2"] / re_["npts"],
                            Hm_d=cfg["Hm"], Hb_d=cfg["Hb"], rH_Rp=cfg["rH_Rp"], rmin_Rp=cfg["rmin_Rp"], P=cfg["P"],
                            sibling_mask=str(cfg.get("sibling_mask")), track=str(re_.get("track")), leak=re_["leak"])
            if name in DROP: base["status"] = DROP[name]
            if T["status"] != "ok" or "injections" not in T or name in DROP:
                prow.append(base); continue
            rg = np.array(cfg["r_grid"])
            good = [c for c in T["controls"] if c is not None]
            c0 = np.array([c["stats"]["all"]["chi0"] for c in good])
            m, se = c0.mean(0), c0.std(0, ddof=1)
            chi = np.array(re_["stats"]["all"]["chi0"]); sf = np.array(re_["stats"]["all"]["sig"])
            z = (chi - m) / se
            zc = loo_z(c0)
            kr = re_["theta"][0] / cfg["k_arch"]
            dil = (1 / kr) ** 2 if kr < 0.85 else 1.0            # third light: fitted depth diluted (amendment A8: never < 1)
            base["k_mismatch"] = "diluted" if kr < 0.85 else ("fit larger than archive" if kr > 1.15 else "")
            # splits
            zs = {}
            for sp in ("odd", "even", "first", "second"):
                if re_["stats"].get(sp) is None: zs[sp] = np.full(rg.size, np.nan); continue
                cs = np.array([c["stats"][sp]["chi0"] for c in good if c["stats"].get(sp) is not None])
                if cs.shape[0] < 8: zs[sp] = np.full(rg.size, np.nan); continue
                zs[sp] = (np.array(re_["stats"][sp]["chi0"]) - cs.mean(0)) / cs.std(0, ddof=1)
            # injections
            inj = pd.DataFrame([i for i in T["injections"] if i["chi0_hat"] is not None])
            s3 = s6 = np.full(rg.size, np.nan)
            if len(inj):
                inj["slope"] = (inj.chi0_hat - inj.chi0_ctrl) / inj.chi0_inj
                sl = {}
                for (ir_, lev), gg in inj.groupby(["ir", "level"]):
                    zz = (gg.chi0_hat - m[ir_]) / se[ir_]
                    sl[(ir_, lev)] = gg.slope.median()
                    injrows.append(dict(planet=name, group=R["group"], tier=tier, r_Rp=rg[ir_], level_sigma=lev, chi0_inj=gg.chi0_inj.iloc[0] * dil, n=len(gg),
                                        n_recovered=int((zz >= 4).sum()), slope_median=gg.slope.median(), slope_min=gg.slope.min(), slope_max=gg.slope.max()))
                irs = sorted(set(k[0] for k in sl))
                s3 = np.interp(np.log(rg), np.log(rg[irs]), [sl.get((i, 3.0), np.nan) for i in irs])
                s6 = np.interp(np.log(rg), np.log(rg[irs]), [sl.get((i, 6.0), np.nan) for i in irs])
            s = s3
            ul = dil * (np.maximum(chi - m, 0) + 1.645 * se) / np.clip(s3, 0.05, None)      # slope measured at 3 sigma_emp
            det = dil * 5.28 * se / np.clip(s6, 0.05, None)                                # slope measured at 6 sigma_emp
            valid = (s3 >= 0.5) & (s6 >= 0.5) & (ul < 0.1)
            for i, r in enumerate(rg):
                flag = bool(z[i] >= 4 and (chi[i] / sf[i]) ** 2 >= 16 and chi[i] > 0 and all(np.nan_to_num(zs[sp][i], nan=-9) >= 2 for sp in zs))
                rows.append(dict(planet=name, group=R["group"], tier=tier, r_Rp=r, r_over_rH=r / cfg["rH_Rp"], prograde_stable=bool(r <= 0.49 * cfg["rH_Rp"] + 1e-6),
                                 lead_h=24 * (r * cfg["k_arch"]) / (2 * np.sqrt(max((1 + re_["theta"][0]) ** 2 - re_["theta"][2] ** 2, 1e-4)) / re_["theta"][1]),
                                 chi0_hat=chi[i], ctrl_mean=m[i], sigma_emp=se[i], sigma_formal=sf[i], z=z[i], dchi2_formal=(chi[i] / sf[i]) ** 2,
                                 z_odd=zs["odd"][i], z_even=zs["even"][i], z_first=zs["first"][i], z_second=zs["second"][i],
                                 inj_slope_3sig=s3[i], inj_slope_6sig=s6[i], dilution=dil, UL95=ul[i], chi0_det90=det[i], limit_valid=bool(valid[i]), belt_preferred=flag,
                                 nonpersistent_excess=bool(z[i] >= 4 and not flag), inverted_excess=bool(z[i] <= -4)))
                zreal.append(z[i])
            zctrl.append(zc)
            base.update(n_ctrl=len(good), z_max=float(z.max()), r_at_zmax=float(rg[z.argmax()]), z_min=float(z.min()), r_at_zmin=float(rg[z.argmin()]),
                        ctrl_absz_max=float(np.nanmax(np.abs(zc))), n_ctrl_ge4=int((zc.max(1) >= 4).sum()), n_ctrl_le_m4=int((zc.min(1) <= -4).sum()),
                        sigma_ratio_emp_formal=float(np.median(se / sf)), dilution=dil, n_valid=int(valid.sum()), UL95_best=float(np.min(ul[valid])) if valid.any() else np.nan,
                        r_at_best=float(rg[valid][ul[valid].argmin()]) if valid.any() else np.nan)
            prow.append(base)
    L = pd.DataFrame(rows); Pl = pd.DataFrame(prow); I = pd.DataFrame(injrows)
    L.to_csv(os.path.join(OUT, "limits.csv"), index=False, float_format="%.5g")
    Pl.to_csv(os.path.join(OUT, "planets.csv"), index=False, float_format="%.5g")
    I.to_csv(os.path.join(OUT, "injections.csv"), index=False, float_format="%.5g")
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
    print(Pl[[c for c in ["planet", "tier", "status", "nwin", "sig_pt_ppm", "timing", "k_fit", "k_arch", "chi2_red", "n_ctrl", "z_max", "r_at_zmax", "z_min", "ctrl_absz_max",
                          "sigma_ratio_emp_formal", "dilution", "UL95_best", "r_at_best"] if c in Pl]].to_string())
    if not len(L): return
    zc_all = np.concatenate([z.ravel() for z in zctrl]); zr = np.array(zreal)
    print("\nreal: n(z)=%d  z>=4: %d  z<=-4: %d  |z|>=3: %d   controls (leave-one-out): n=%d  z>=4: %d  z<=-4: %d  |z|>=3: %d" % (
        zr.size, (zr >= 4).sum(), (zr <= -4).sum(), (np.abs(zr) >= 3).sum(), zc_all.size, (zc_all >= 4).sum(), (zc_all <= -4).sum(), (np.abs(zc_all) >= 3).sum()))
    print("real z: mean %.2f std %.2f   control LOO z: mean %.2f std %.2f" % (zr.mean(), zr.std(), np.nanmean(zc_all), np.nanstd(zc_all)))
    print("belt preferred:", L[L.belt_preferred][["planet", "tier", "r_Rp", "z"]].to_string() if L.belt_preferred.any() else "none")
    print("non-persistent excess:", L[L.nonpersistent_excess][["planet", "tier", "r_Rp", "z", "z_odd", "z_even", "z_first", "z_second"]].to_string() if L.nonpersistent_excess.any() else "none")
    print("inverted excess:", L[L.inverted_excess][["planet", "tier", "r_Rp", "z"]].to_string() if L.inverted_excess.any() else "none")
    if len(I):
        g = I.groupby("level_sigma")[["n", "n_recovered"]].sum(); print("\ninjections recovered at z>=4 (all):\n", g, "\nmedian slope", I.slope_median.median())
        print(I.groupby(["group", "level_sigma"])[["n", "n_recovered"]].sum())
        V = L[["planet", "tier", "r_Rp", "limit_valid"]].merge(I, on=["planet", "tier"], suffixes=("", "_i")); V = V[np.isclose(V.r_Rp, V.r_Rp_i)]
        print("by validity of the limit at the injected radius:\n", V.groupby(["limit_valid", "level_sigma"])[["n", "n_recovered"]].sum())
    print("\nvalid limit rows: %d of %d; per group:" % (L.limit_valid.sum(), len(L))); print(L.groupby("group").limit_valid.agg(["sum", "count"]))
    # key radii table
    key = []
    for (pn, ), g in L.groupby(["planet"]):
        g = g.sort_values("r_Rp")
        row = dict(planet=pn, group=g.group.iloc[0], rmin_Rp=g.r_Rp.min(), rmax_Rp=g.r_Rp.max(), rH_Rp=(g.r_Rp / g.r_over_rH).iloc[0])
        for lab, sel in (("6.6Rp", np.isclose(g.r_Rp, 6.6)), ("0.49rH", np.isclose(g.r_over_rH, 0.49, atol=2e-3)), ("rmax", g.r_Rp == g.r_Rp.max()), ("rmin", g.r_Rp == g.r_Rp.min())):
            if sel.any():
                x = g[sel].iloc[0]; row["z_" + lab] = x.z
                row["UL95_" + lab] = x.UL95 if x.limit_valid else np.nan; row["det90_" + lab] = x.chi0_det90 if x.limit_valid else np.nan
        gv = g[g.limit_valid]
        row["n_valid"] = len(gv); row["UL95_best"] = gv.UL95.min() if len(gv) else np.nan; row["r_best_Rp"] = gv.r_Rp[gv.UL95.idxmin()] if len(gv) else np.nan
        gs = gv[gv.prograde_stable]
        row["UL95_best_stable"] = gs.UL95.min() if len(gs) else np.nan; row["r_best_stable_Rp"] = gs.r_Rp[gs.UL95.idxmin()] if len(gs) else np.nan
        row["zmax"] = g.z.max(); row["zmin"] = g.z.min()
        key.append(row)
    K = pd.DataFrame(key).sort_values(["group", "planet"]); K.to_csv(os.path.join(OUT, "limits_key_radii.csv"), index=False, float_format="%.4g")
    print("\n", K.to_string(float_format=lambda v: "%.3g" % v))

    # ---------------- figures
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "text.color": INK, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(8.6, 5.6), dpi=130)
    for pn, g in L.groupby("planet"):
        g = g[g.limit_valid].sort_values("r_Rp")
        if not len(g): continue
        c = COL[g.group.iloc[0]]
        st = g[g.prograde_stable]; un = g[g.r_over_rH >= 0.489]
        ax.plot(st.r_Rp, st.UL95, "-", color=c, lw=1.3, alpha=0.85)
        ax.plot(un.r_Rp, un.UL95, ":", color=c, lw=1.3, alpha=0.85)
    for gname in COL: ax.plot([], [], "-", color=COL[gname], lw=2, label=LAB[gname])
    ax.plot([], [], ":", color=INK2, lw=1.3, label="beyond 0.49 Hill radii (no prograde-stable orbit)")
    ax.axhline(SN_THRESH, color=INK2, lw=0.8, ls="--"); ax.text(0.99, SN_THRESH * 1.12, "Socas-Navarro (2018) 'observable' threshold, 1e-4", color=INK2, fontsize=8, ha="right", transform=ax.get_yaxis_transform())
    ax.axhline(SALLMEN, color=INK2, lw=0.8, ls="--"); ax.text(0.99, SALLMEN * 1.12, "Sallmen et al. (2019) JWST-detectable, about 1e-2", color=INK2, fontsize=8, ha="right", transform=ax.get_yaxis_transform())
    ax.set_xscale("log"); ax.set_yscale("log"); ax.grid(True, which="major", color=GRID, lw=0.6)
    ax.axvline(6.6, color="#c2c2c2", lw=0.8); ax.text(6.75, 0.97, "Earth's belt: 6.6 planet radii", color=INK2, fontsize=8, va="top", transform=ax.get_xaxis_transform())
    ax.set_xlabel("belt radius (planet radii)"); ax.set_ylabel("95 % upper limit on face-on belt opacity")
    ax.set_title("Upper limits on Clarke-belt opacity from Kepler and TESS transits (belt half-angle 15 deg)", fontsize=10.5, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "limits_vs_radius.png")); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=130)
    bins = np.arange(-8, 8.01, 0.5)
    ax.hist(np.clip(zc_all[np.isfinite(zc_all)], -7.99, 7.99), bins=bins, density=True, color="#c2c2c2", label="shifted-phase controls (leave-one-out), n=%d" % np.isfinite(zc_all).sum())
    ax.hist(np.clip(zr, -7.99, 7.99), bins=bins, density=True, histtype="step", color="#257de0", lw=2, label="real transits, n=%d" % zr.size)
    for x in (-4, 4): ax.axvline(x, color=INK2, lw=0.8, ls="--")
    ax.text(4.1, ax.get_ylim()[1] * 0.92, "threshold z = 4", color=INK2, fontsize=8)
    ax.set_xlabel("belt-amplitude z-score (negative = sign-inverted belt)"); ax.set_ylabel("density"); ax.grid(True, axis="y", color=GRID, lw=0.6)
    ax.set_title("Belt statistic: real transits versus controls (all planets and radii)", fontsize=10.5, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "z_real_vs_controls.png")); plt.close(fig)

    # folded residuals of the largest |z| cases
    top = L.loc[L.groupby(["planet", "tier"]).z.apply(lambda s: s.abs().idxmax()).values].sort_values("z", key=np.abs, ascending=False).head(6)
    fig, axs = plt.subplots(3, 2, figsize=(10, 8.4), dpi=130); axs = axs.ravel()
    for ax, (_, x) in zip(axs, top.iterrows()):
        d = np.load(os.path.join(W, "runs", slug(x.planet) + f"_{x.tier}_detail.npz"))
        R = json.load(open(os.path.join(W, "runs", slug(x.planet) + ".json")))["tiers"][x.tier]
        rg = np.array(R["cfg"]["r_grid"]); i = int(np.argmin(np.abs(rg - x.r_Rp)))
        tau = d["tau"] * 24; res = d["res"]; Hm = R["cfg"]["Hm"] * 24
        nb = 60; edges = np.linspace(-1.25 * Hm, 1.25 * Hm, nb + 1); idx = np.digitize(tau, edges) - 1
        xb, yb, eb = [], [], []
        for b in range(nb):
            s = idx == b
            if s.sum() > 5: xb.append(0.5 * (edges[b] + edges[b + 1])); yb.append(res[s].mean()); eb.append(res[s].std() / np.sqrt(s.sum()))
        ax.errorbar(xb, 1e6 * np.array(yb), 1e6 * np.array(eb), fmt="o", ms=3, color="#257de0", lw=0.8, label="binned residual (data - planet model)")
        t14 = R["real"]["theta"][1] * 24
        on = d["grid"][d["temps"][i] > 0] * 24
        if on.size:
            ax.axvspan(on.min(), -t14 / 2, color="#f47230", alpha=0.12, lw=0, label="belt shoulder at this radius (belt on the star, planet not yet)")
            ax.axvspan(t14 / 2, on.max(), color="#f47230", alpha=0.12, lw=0)
        for v in (-t14 / 2, t14 / 2): ax.axvline(v, color="#c2c2c2", lw=0.8)
        ax.axhline(0, color="#c2c2c2", lw=0.8); ax.set_xlim(-1.25 * Hm, 1.25 * Hm); ax.grid(True, axis="y", color=GRID, lw=0.6)
        ax.set_title(f"{x.planet} ({x.tier}), r = {x.r_Rp:.1f} R_p, z = {x.z:+.1f}", fontsize=9.5, loc="left", color=INK)
        ax.set_xlabel("hours from mid-transit"); ax.set_ylabel("residual (ppm)")
    axs[0].legend(frameon=False, fontsize=7, loc="best")
    fig.suptitle("Folded residuals for the six largest |z| (grey lines: first and fourth contact)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "top_residuals.png")); plt.close(fig)


if __name__ == "__main__":
    main()
