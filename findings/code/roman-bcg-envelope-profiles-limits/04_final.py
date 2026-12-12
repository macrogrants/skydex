import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_bcgenvelope/results"
B = pd.read_csv(f"{OUT}/bcg_list.csv", dtype={"prog": str})
profs = []
quads = []
peds = []
injs = []
injp = []
for prog in sorted(B.prog.unique()):
    profs.append(pd.read_csv(f"{OUT}/profiles_{prog}.csv", dtype={"visit": str}))
    quads.append(pd.read_csv(f"{OUT}/quadrants_{prog}.csv"))
    peds.append(pd.read_csv(f"{OUT}/pedestals_{prog}.csv", dtype={"visit": str}))
    injs.append(pd.read_csv(f"{OUT}/injections_{prog}.csv"))
    injp.append(pd.read_csv(f"{OUT}/injections_profiles_{prog}.csv"))
P = pd.concat(profs, ignore_index=True)
Q = pd.concat(quads, ignore_index=True)
PED = pd.concat(peds, ignore_index=True)
INJ = pd.concat(injs, ignore_index=True)
INJP = pd.concat(injp, ignore_index=True)

def valid_bin(cov, masked):
    return (cov >= 0.6) & (masked <= 0.7)

def integrate(sb, cov, masked, rlo, rhi, rmax=None, extra=None):
    areas = np.pi * (rhi ** 2 - rlo ** 2)
    v = valid_bin(cov, masked)
    if extra is not None:
        v = v & extra
    if rmax is not None:
        v = v & (rhi <= rmax + 1e-9)
    F = np.nansum(np.where(v, sb * areas / np.maximum(1 - masked, 0.05), 0.0))
    return F, v

def fit_exp(rmid, sb, sig, use):
    r = rmid[use]; y = sb[use]; s = sig[use]
    if len(r) < 3 or not np.isfinite(s).any():
        return dict(A=np.nan, h=np.nan, chi2_exp=np.nan, chi2_flat=np.nan, dchi2=np.nan, label="SCALE_UNCONSTRAINED")
    hs = np.concatenate([[5, 7, 10, 14, 20, 28, 40, 55, 75, 100, 140, 190, 260, 340, 400]])
    best = (np.inf, np.nan, np.nan)
    for h in hs:
        m = np.exp(-r / h)
        A = np.sum(y * m / s ** 2) / np.sum(m * m / s ** 2) if np.sum(m * m / s ** 2) > 0 else 0.0
        A = max(A, 0.0)
        chi2 = np.sum(((y - A * m) / s) ** 2)
        if chi2 < best[0]:
            best = (chi2, A, h)
    # flat
    Af = np.sum(y / s ** 2) / np.sum(1 / s ** 2); Af = max(Af, 0.0)
    chi2f = np.sum(((y - Af) / s) ** 2)
    dchi2 = chi2f - best[0]
    at_edge = best[2] in (hs[0], hs[-1])
    label = "SCALE_UNCONSTRAINED" if (dchi2 < 4 or at_edge) else "EXP_PREFERRED"
    return dict(A=float(best[1]), h=float(best[2]), chi2_exp=float(best[0]), chi2_flat=float(chi2f),
                dchi2=float(dchi2), flat_A=float(Af), label=label)

# nearest bright source per centre (merged catalogues)
bright_dist = {}
for prog in sorted(B.prog.unique()):
    mrg = pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet")
    mb = mrg[(mrg.m158 < 17) & (mrg.fl158 > 0)]
    for _, c in B[B.prog == prog].iterrows():
        dra = ((mb.ra.values - c.ra + 180) % 360 - 180) * np.cos(np.radians(c.dec)) * 3600
        ddec = (mb.dec.values - c.dec) * 3600
        bright_dist[c.cluster_id] = float(np.min(np.hypot(dra, ddec))) if len(mb) else np.nan

rows = []
visit_rows = []
prof_rows = []
for _, c in B.iterrows():
    cid = c.cluster_id; prog = str(c.prog); ab = bool(c.is_abell)
    main = P[(P.cid == cid) & (P.kind == "bcg") & (P.visit == "ALL")].sort_values("bin")
    ctrls = P[(P.cid == cid) & (P.kind == "control") & (P.visit == "ALL")]
    rlo = main.rlo.values; rhi = main.rhi.values; rmid = main.rmid.values
    sb = main.sb_corr.values; cov = main["cov"].values; masked = main.masked_frac.values
    # sigma per bin from control scatter (base bins only map by rlo/rhi)
    sig = np.full(len(main), np.nan); nctrl = np.zeros(len(main), dtype=int); poor = np.zeros(len(main), dtype=int)
    sigma_sp = float(main.sigma_sp.iloc[0]) if len(main) and np.isfinite(main.sigma_sp.iloc[0]) else np.nan
    for i in range(len(main)):
        cc = ctrls[(ctrls.rlo == rlo[i]) & (ctrls.rhi == rhi[i])]
        vv = cc[valid_bin(cc["cov"].values, cc.masked_frac.values)].sb_corr.values
        vv = vv[np.isfinite(vv)]
        nctrl[i] = len(vv)
        if len(vv) >= 4:
            sig[i] = np.std(vv, ddof=1)
        else:
            poor[i] = 1
            nfin = float(main.n_fin_sp.values[i])
            if np.isfinite(sigma_sp) and nfin > 0:
                sig[i] = sigma_sp / np.sqrt(max(nfin, 1) / 25.0)
    areas = np.pi * (rhi ** 2 - rlo ** 2)
    v230 = valid_bin(cov, masked) & (rhi <= 230) & (poor == 0)
    F230, _ = integrate(sb, cov, masked, rlo, rhi, rmax=230, extra=(poor == 0))
    sigF230 = float(np.sqrt(np.nansum(np.where(v230, (sig * areas / np.maximum(1 - masked, 0.05)) ** 2, 0.0)))) if np.isfinite(sig).any() else np.nan
    Fg230, _ = integrate(main.excess_global.values, cov, masked, rlo, rhi, rmax=230, extra=(poor == 0))
    Fext = np.nan; sigFext = np.nan
    if ab:
        vall = valid_bin(cov, masked) & (poor == 0)
        Fext, _ = integrate(sb, cov, masked, rlo, rhi, extra=(poor == 0))
        sigFext = float(np.sqrt(np.nansum(np.where(vall, (sig * areas / np.maximum(1 - masked, 0.05)) ** 2, 0.0))))
    fit = fit_exp(rmid[v230], sb[v230], sig[v230], np.isfinite(sb[v230]) & np.isfinite(sig[v230]) & (sig[v230] > 0)) if v230.sum() >= 3 else dict(A=np.nan, h=np.nan, chi2_exp=np.nan, chi2_flat=np.nan, dchi2=np.nan, label="SCALE_UNCONSTRAINED")
    # re-fit properly on valid subset
    use = v230 & np.isfinite(sb) & np.isfinite(sig) & (sig > 0)
    fit = fit_exp(rmid, sb, sig, use)
    sb95 = sb + 1.64 * sig
    mu95 = np.where(sb95 > 0, 31.4 - 2.5 * np.log10(np.maximum(sb95, 1e-30)), np.nan)
    # quadrants integrated to 230
    qf = []
    qq = Q[(Q.cid == cid) & (Q.kind == "bcg")]
    for q in range(4):
        qs = qq[qq.quadrant == q].sort_values("bin")
        qv = valid_bin(qs["cov"].values, qs.masked_frac.values) & (qs.rhi.values <= 230)
        qa = np.pi * (qs.rhi.values ** 2 - qs.rlo.values ** 2)
        qf.append(float(np.nansum(np.where(qv, qs.sb_corr.values * qa / np.maximum(1 - qs.masked_frac.values, 0.05), 0.0))))
    nqpos = int(sum(1 for x in qf if x > 0))
    n_inner2 = int(np.sum(use & (sb > 2 * sig) & (rhi <= 90)))
    # visit splits
    vis = P[(P.cid == cid) & (P.kind == "bcg") & (P.visit != "ALL")]
    adeq = []
    for tok, g in vis.groupby("visit"):
        g = g.sort_values("bin")
        gv = valid_bin(g["cov"].values, g.masked_frac.values) & (g.rhi.values <= 230)
        ga = np.pi * (g.rhi.values ** 2 - g.rlo.values ** 2)
        tot_area = np.pi * (230 ** 2 - 12 ** 2)
        frac_area = float(np.sum(ga[gv]) / tot_area) if len(ga) else 0.0
        Fv, _ = integrate(g.sb_corr.values, g["cov"].values, g.masked_frac.values, g.rlo.values, g.rhi.values, rmax=230)
        ok = frac_area >= 0.7
        if ok:
            adeq.append(Fv)
        visit_rows.append(dict(prog=prog, cid=cid, visit=str(tok), F230=Fv, valid_area_frac=frac_area, adequate=bool(ok)))
    det = bool(np.isfinite(sigF230) and sigF230 > 0 and F230 > 3 * sigF230 and n_inner2 >= 2 and nqpos >= 3
               and not any(f < 0 for f in adeq))
    # pedestal stats: contributing tiles (n_inner>0 for this bcg)
    pp = PED[(PED.cid == cid) & (PED.kind == "bcg")]
    contrib = pp[pp.n_inner_usable > 0]
    ped_range = float(contrib.pedestal.max() - contrib.pedestal.min()) if len(contrib) else np.nan
    ped_med = float(np.median(contrib.pedestal)) if len(contrib) else np.nan
    nflag1 = int((contrib.ped_flag == 1).sum()) if len(contrib) else 0
    nflag2 = int((contrib.ped_flag == 2).sum()) if len(contrib) else 0
    rows.append(dict(prog=prog, cid=cid, name=c["name"], ra=c.ra, dec=c.dec, is_abell=ab,
                     F230=F230, sigma_F230=sigF230, F230_sig=(F230 / sigF230 if sigF230 and np.isfinite(sigF230) else np.nan),
                     F230_global=Fg230, Fext=Fext, sigma_Fext=sigFext,
                     A=fit["A"], h_best=fit["h"], chi2_exp=fit["chi2_exp"], chi2_flat=fit["chi2_flat"], dchi2=fit["dchi2"],
                     scale_label=fit.get("label", "SCALE_UNCONSTRAINED"),
                     n_inner_2s=n_inner2, quad_fluxes=";".join(f"{x:.3e}" for x in qf), n_quad_pos=nqpos,
                     n_bins_valid230=int(v230.sum()), min_cov230=float(np.nanmin(cov[rhi <= 230])) if (rhi <= 230).any() else np.nan,
                     max_masked230=float(np.nanmax(masked[rhi <= 230])) if (rhi <= 230).any() else np.nan,
                     sb95_inner=float(sb95[np.where((rlo >= 12) & (rhi <= 30))[0][0]]) if np.any((rlo >= 12) & (rhi <= 30)) else np.nan,
                     mu95_inner=float(mu95[np.where((rlo >= 12) & (rhi <= 30))[0][0]]) if np.any((rlo >= 12) & (rhi <= 30)) else np.nan,
                     n_adequate_visits=len(adeq), adequate_visit_F=";".join(f"{x:.3e}" for x in adeq),
                     any_adequate_negative=bool(any(f < 0 for f in adeq)),
                     ped_median=ped_med, ped_range=ped_range, ped_flag1=nflag1, ped_flag2=nflag2,
                     d_bright17=bright_dist.get(cid, np.nan), DETECTION_CRITERIA_MET=det,
                     global_bg=float(main.global_bg.iloc[0]) if len(main) else np.nan))
    for i in range(len(main)):
        prof_rows.append(dict(prog=prog, cid=cid, bin=int(main["bin"].values[i]), rlo=rlo[i], rhi=rhi[i], rmid=rmid[i],
                              sb_corr=sb[i], sigma=sig[i], nctrl=int(nctrl[i]), ctrl_poor=int(poor[i]),
                              cov=cov[i], masked_frac=masked[i], sb95=sb95[i], mu95=mu95[i],
                              excess_global=float(main.excess_global.values[i])))

FIN = pd.DataFrame(rows)
FIN.to_csv(f"{OUT}/final_clusters.csv", index=False)
pd.DataFrame(prof_rows).to_csv(f"{OUT}/final_profiles.csv", index=False)
VS = pd.DataFrame(visit_rows)
VS.to_csv(f"{OUT}/visit_splits.csv", index=False)

# pooled (base bins to 230, all 7 and non-Abell 6)
FP = pd.DataFrame(prof_rows)
pooled_rows = []
for label, sub in [("ALL7", FP), ("NONABELL6", FP[FP.cid != "Abell3128"])]:
    for _, g in sub.groupby("bin"):
        gg = g[(g.rhi <= 230)]
        if not len(gg):
            continue
        vals = gg.sb_corr.values; vals = vals[np.isfinite(vals)]
        med = float(np.median(vals)) if len(vals) else np.nan
        scat = float(np.std(vals, ddof=1) / np.sqrt(len(vals))) if len(vals) >= 2 else np.nan
        sigmed = float(np.median(gg.sigma.values) / np.sqrt(len(vals))) if len(vals) else np.nan
        sig_use = scat if np.isfinite(scat) else sigmed
        pooled_rows.append(dict(sample=label, bin=int(g["bin"].iloc[0]), rlo=float(g.rlo.iloc[0]), rhi=float(g.rhi.iloc[0]),
                                rmid=float(g.rmid.iloc[0]), median_sb=med, sigma_scatter=sig_use, sigma_median=sigmed,
                                n_clusters=int(len(vals)), sb95=med + 1.64 * sig_use if np.isfinite(sig_use) else np.nan))
POOL = pd.DataFrame(pooled_rows)
POOL.to_csv(f"{OUT}/pooled_profiles.csv", index=False)
pool_fits = {}
for label, g in POOL.groupby("sample"):
    use = np.isfinite(g.median_sb.values) & np.isfinite(g.sigma_scatter.values) & (g.sigma_scatter.values > 0)
    pool_fits[label] = fit_exp(g.rmid.values, g.median_sb.values, g.sigma_scatter.values, use)

# Abell alt centre
alt_rows = []
alt = P[(P.cid == "Abell3128") & (P.kind == "alt_bcg") & (P.visit == "ALL")].sort_values("bin")
if len(alt):
    Falt, _ = integrate(alt.sb_corr.values, alt["cov"].values, alt.masked_frac.values, alt.rlo.values, alt.rhi.values, rmax=230)
    alt_rows.append(dict(prog="1061", cid="Abell3128_alt_simbadBCG", F230=Falt))
pd.DataFrame(alt_rows).to_csv(f"{OUT}/abell_alt_centre.csv", index=False)

# injections summary
inj_sum = INJ.groupby("case").rec_frac.agg(["median", "count"]).reset_index() if len(INJ) else pd.DataFrame()
inj_sum.to_csv(f"{OUT}/injections_summary.csv", index=False)
# pooled recovered h: fit median (inj-base) profile per case
h_rec = {}
for case, g in INJP.groupby("case"):
    med = g.groupby("bin").apply(lambda x: pd.Series(dict(rmid=0.5 * (x.rlo.iloc[0] + x.rhi.iloc[0]),
                                                           sb=float(np.median(x.sb_inj_minus_base.values[np.isfinite(x.sb_inj_minus_base.values)])) if np.isfinite(x.sb_inj_minus_base.values).any() else np.nan,
                                                           sig=float(np.std(x.sb_inj_minus_base.values[np.isfinite(x.sb_inj_minus_base.values)], ddof=1) / np.sqrt(max(np.isfinite(x.sb_inj_minus_base.values).sum(), 1))) if np.isfinite(x.sb_inj_minus_base.values).sum() >= 2 else np.nan)))
    use = np.isfinite(med.sb.values) & np.isfinite(med.sig.values) & (med.sig.values > 0)
    h_rec[case] = fit_exp(med.rmid.values, med.sb.values, med.sig.values, use)

# ---- figures
fig, axes = plt.subplots(2, 4, figsize=(12, 5.5), sharex=True, sharey=True)
axes = axes.ravel()
for ax, (_, c) in zip(axes, FIN.iterrows()):
    g = FP[FP.cid == c.cid]
    ax.errorbar(g.rmid, g.sb_corr, yerr=g.sigma, fmt="o-", ms=3, lw=1)
    ax.axhline(0, color="k", lw=0.7)
    ax.set_title(f"{c.cid[:28]} h={c.h_best:.0f}" if np.isfinite(c.h_best) else c.cid[:28], fontsize=7)
    ax.set_xscale("log")
for ax in axes[len(FIN):]:
    ax.set_visible(False)
fig.suptitle("BCG-centred envelope excess SB (nJy/arcsec2), per-tile pedestal headline", fontsize=10)
fig.tight_layout()
fig.savefig(f"{OUT}/../figs_profiles.png", dpi=110)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
g = POOL[POOL["sample"] == "ALL7"]
axes[0].errorbar(g.rmid, g.median_sb, yerr=g.sigma_scatter, fmt="o-", label="ALL7 pooled")
g6 = POOL[POOL["sample"] == "NONABELL6"]
axes[0].errorbar(g6.rmid, g6.median_sb, yerr=g6.sigma_scatter, fmt="s--", alpha=0.7, label="non-Abell 6")
axes[0].axhline(0, color="k", lw=0.7); axes[0].set_xscale("log"); axes[0].set_xlabel("r (arcsec)"); axes[0].set_ylabel("excess SB (nJy/arcsec2)")
axes[0].legend(fontsize=8); axes[0].set_title("Pooled BCG envelope profiles")
axes[1].bar(FIN.cid.str.slice(0, 22), FIN.F230 / 1e7, yerr=FIN.sigma_F230 / 1e7, color="steelblue")
axes[1].axhline(0, color="k", lw=0.7); axes[1].tick_params(axis="x", rotation=45, labelsize=7)
axes[1].set_ylabel("F230 (1e7 nJy)"); axes[1].set_title("Integrated envelope flux 12-230 arcsec")
fig.tight_layout(); fig.savefig(f"{OUT}/../figs_pooled.png", dpi=110); plt.close(fig)

# ---- tables.txt bundle + summary text
lines = []
lines.append("### final_clusters.csv"); lines.append(FIN.to_csv(index=False))
lines.append("### final_profiles.csv"); lines.append(FP.to_csv(index=False))
lines.append("### pooled_profiles.csv"); lines.append(POOL.to_csv(index=False))
lines.append("### visit_splits.csv"); lines.append(VS.to_csv(index=False) if len(VS) else "(empty)")
lines.append("### injections_summary.csv"); lines.append(inj_sum.to_csv(index=False) if len(inj_sum) else "(empty)")
lines.append("### abell_alt_centre.csv")
alt_df = pd.DataFrame(alt_rows)
lines.append(alt_df.to_csv(index=False) if len(alt_df) else "(none)")
lines.append("### pooled_fits_and_injection_h_recovery")
lines.append(f"ALL7 fit: {pool_fits.get('ALL7')}")
lines.append(f"NONABELL6 fit: {pool_fits.get('NONABELL6')}")
for k, v in h_rec.items():
    lines.append(f"injection {k}: {v}")
lines.append("### bcg_list.csv"); lines.append(B.to_csv(index=False))
open(f"{OUT}/tables.txt", "w").write("\n".join(lines))
print(FIN[["prog", "cid", "F230", "sigma_F230", "F230_sig", "F230_global", "h_best", "A", "dchi2", "scale_label", "DETECTION_CRITERIA_MET"]].to_string())
print("POOL fits", pool_fits)
print("inj summary\n", inj_sum.to_string() if len(inj_sum) else "none")
print("h_rec", h_rec)
print("alt", alt_rows)
print("done final")
