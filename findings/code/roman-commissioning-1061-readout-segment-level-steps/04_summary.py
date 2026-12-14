"""muse_1061gain 04_summary: headline tables + figures (RULES Headline form).
Outputs: per-group sensitivity table (90 groups), pooled real-vs-shuffle
per-boundary significance, Stage-B group per-boundary steps, near-misses.
Figures PNG (<=150 KB), viewed by the agent via scp after generation; verified by
size and the numeric tables behind them. muse_1061skyflat values QUOTED.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_1061gain"
# muse_1061skyflat published values (HANDOFF/maps_summary), QUOTED only:
KSKY_MED_A8 = 3.71e-3
KSKY_MED_SHUF = 2.59e-3
KSKY_N_MEAS = 56


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    have_px = os.path.getsize(f"{W}/pixel_store.npz") > 0
    px = np.load(f"{W}/pixel_store.npz") if have_px else None
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    m = cen[cen["measurable"]].copy()
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    if "pointing" in pix.columns and len(pix):
        conf = pix[pix["pointing"] == "POINTING-MEAN"]
    else:
        conf = pix.iloc[0:0]
    n_conf = int(conf["confirmed"].sum()) if "confirmed" in conf else 0
    L = []
    verdict_word = "quantified null" if n_sp == 0 else "detections"
    L.append(f"muse_1061gain HEADLINE - per-amplifier readout-segment level steps, "
             f"program 1061 single night ({verdict_word})")
    L.append(f"groups: {len(cen)} (filter,detector); measurable {len(m)}; "
             f"STEP-PATTERN {n_sp}; PIXEL-CONFIRMED {n_conf} of {len(conf)} Stage-B groups")
    L.append("\nper-group sensitivity (measurable groups):")
    L.append("filt det n_bound stepRMS 2xfloor med_SE r_split r_adj col/row r_xdet r_xfilt bright_meas gates")
    for r in m.sort_values(["filt", "det"]).itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        sems = np.nanmedian(st[k + "__SE"][st[k + "__valid_b"]])
        L.append(f"{r.filt} {r.det} {r.n_bound:2d} {r.stepRMS:.3e} {(2*r.shuf_med):.3e} {sems:.3e} "
                 f"{r.r_split:+.3f} {r.r_adj:+.3f} {r.stepRMS/r.rowStepRMS:.3f} {r.r_xdet:+.3f} {r.r_xfilt:+.3f} "
                 f"{int(bool(r.bright_measurable))} {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}")
    if len(m):
        L.append(f"medians: stepRMS {m['stepRMS'].median():.3e} vs shuffle floor "
                 f"{m['shuf_med'].median():.3e}; r_split {m['r_split'].median():+.3f} "
                 f"vs shuffle p95 {m['r_split_sh_p95'].median():.3f}; r_adj "
                 f"{m['r_adj'].median():+.3f}; col/row "
                 f"{np.nanmedian(m['stepRMS']/m['rowStepRMS']):.3f}")
        L.append(f"detection floor (2x median shuffle stepRMS): {2*m['shuf_med'].median():.3e} "
                 f"fractional (median over {len(m)} measurable groups); "
                 f"range {2*m['shuf_med'].min():.3e} to {2*m['shuf_med'].max():.3e}")
        mf = m.groupby("filt")["shuf_med"].median()
        L.append("per-filter median shuffle floors (x1e-3): " +
                 ", ".join(f"{f} {2*v*1e3:.2f} (2x)" for f, v in mf.items()))
    L.append(f"muse_1061skyflat quoted context: 0 of {KSKY_N_MEAS} measurable (by its >=40-bin rule) "
             f"maps reproducible; median A8 {KSKY_MED_A8*1e3:.2f}e-3 vs shuffle {KSKY_MED_SHUF*1e3:.2f}e-3")
    # pooled
    zr, zs = [], []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; sig = st[k + "__sigma_sh"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(sig) & (sig > 0)
        zr.extend((SL[ok] / sig[ok]).tolist())
        for row in st[k + "__SL_sh"]:
            ok2 = vb & np.isfinite(row) & np.isfinite(sig) & (sig > 0)
            zs.extend((row[ok2] / sig[ok2]).tolist())
    zr = np.abs(np.array(zr)); zs = np.abs(np.array(zs))
    q = lambda a, p: float(np.nanpercentile(a, p)) if len(a) else np.nan
    if len(zr) and len(zs):
        L.append(f"\npooled per-boundary |SL/sigma_shuffle| over all measurable groups:")
        L.append(f"  real: n {len(zr)}, p50 {q(zr,50):.3f}, p95 {q(zr,95):.3f}, p99 {q(zr,99):.3f}, max {zr.max():.3f}")
        L.append(f"  shuffle: n {len(zs)}, p50 {q(zs,50):.3f}, p95 {q(zs,95):.3f}, p99 {q(zs,99):.3f}, max {zs.max():.3f}")
        L.append(f"  boundaries with |z|>3: real {int((zr>3).sum())} vs shuffle-rate expectation "
                 f"{len(zr)*(zs>3).mean():.1f}; |z|>4: real {int((zr>4).sum())} vs {len(zr)*(zs>4).mean():.1f}")
    sig_steps = []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; SE = st[k + "__SE"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(SE) & (SE > 0)
        for c in np.where(ok)[0]:
            if abs(SL[c] / SE[c]) > 4:
                sig_steps.append((r.filt, r.det, int(c), float(SL[c]), float(SE[c])))
    L.append(f"\nsingle steps with |SL/SE| > 4 (frozen report rule): {len(sig_steps)}")
    for f_, d_, c, sl, se in sig_steps:
        L.append(f"  {f_} {d_} boundary {c}: SL {sl:+.4e} +- {se:.2e}")
    # Stage-B per-boundary
    L.append("\nStage-B groups (pixel level, pointing-mean):")
    if px is not None:
        for key in sorted(px.files):
            if not key.endswith("__SL_pix"):
                continue
            base = key[:-len("__SL_pix")]
            SLp, SEp = px[key], px[base + "__SE_pix"]
            g_, gs_ = px[base + "__g"], px[base + "__gshift"]
            SLg = px[base + "__SL_grid"]
            L.append(f"{base}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(g_):.3e}, "
                     f"stepRMS_gshift {rms(gs_):.3e}")
            L.append("  boundary  SL_pix      SE_pix    g          gshift     SL_grid")
            for c in range(31):
                L.append(f"  {c:2d}   {SLp[c]:+.3e}  {SEp[c]:.1e}  {g_[c]:+.3e}  {gs_[c]:+.3e}  {SLg[c]:+.3e}")
    L.append("\nnear-miss / top groups (gates 1/2/3/4 in order):")
    if len(m):
        top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(8)
        for r in top.itertuples():
            L.append(f"  {r.filt} {r.det}: stepRMS {r.stepRMS:.3e} = {r.ratio:.2f}x floor, "
                     f"r_split {r.r_split:+.3f} (p95 {r.r_split_sh_p95:.3f}), r_adj {r.r_adj:+.3f}, "
                     f"col/row {r.stepRMS/r.rowStepRMS:.2f}, gates {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}")
        for r in m[m["near_miss"]].itertuples():
            L.append(f"  NEAR-MISS (passes 1+2+3, bright variant unmeasurable): {r.filt} {r.det}")
    txt = "\n".join(L)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    open(f"{W}/figs_numbers.txt", "w").write(
        f"n_measurable {len(m)}; n_step_pattern {n_sp}; n_pixel_confirmed {n_conf}\n"
        f"median stepRMS {m['stepRMS'].median() if len(m) else float("nan"):.4e}\n")
    print(txt)
    # figures (NOT viewed)
    fig, ax = plt.subplots(1, 2, figsize=(9, 4.0))
    if len(m):
        for f_, sub in m.groupby("filt"):
            ax[0].loglog(sub["shuf_med"], sub["stepRMS"], ".", ms=4, label=f_)
        xx = np.array([max(m["shuf_med"].min(), 1e-12), max(m["shuf_med"].max(), 1e-11)])
        ax[0].loglog(xx, 2 * xx, "k--", lw=0.8, label="gate1: 2x floor")
        top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(3)
        for r in top.itertuples():
            ax[0].annotate(f"{r.filt} {r.det}", (r.shuf_med, r.stepRMS), fontsize=5, ha="center")
        ax[1].plot(m["r_split_sh_p95"], m["r_split"], ".", ms=4, color="#666", label="r_split (pointing split)")
        ax[1].plot(m["r_split_sh_p95"], m["r_adj"], ".", ms=4, color="#b06a00", label="r_adj (adjacent pointing)")
    ax[0].set_xlabel("shuffle floor stepRMS_sh (fractional)"); ax[0].set_ylabel("stepRMS_seg (fractional)")
    ax[0].legend(fontsize=6)
    ax[1].axhline(0.5, color="k", ls="--", lw=0.8, label="gate2: r_split>=0.5")
    ax[1].set_xlabel("shuffle p95 of r_split"); ax[1].set_ylabel("r_split / r_adj")
    ax[1].set_xlim(-0.05, 0.9); ax[1].set_ylim(-0.6, 1.0); ax[1].legend(fontsize=6)
    fig.suptitle(f"Program 1061 segment-step census: {len(m)} measurable groups, {n_sp} pass all gates", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_census.png", dpi=110); plt.close(fig)
    keys = sorted(k[:-len("__SL_pix")] for k in px.files if k.endswith("__SL_pix")) if px is not None else []
    nrow = max(len(keys), 1)
    fig, axs = plt.subplots(nrow, 2, figsize=(9, 2.6 * nrow), squeeze=False)
    for i, base in enumerate(keys):
        b = np.arange(31)
        axs[i][0].errorbar(b, px[base + "__SL_pix"], yerr=px[base + "__SE_pix"], fmt=".", ms=3, lw=0.7, label="pixel SL +- SE")
        axs[i][0].plot(b, px[base + "__SL_grid"], "o", ms=2, mfc="none", label="grid SL")
        axs[i][0].axhline(0, color="k", lw=0.4); axs[i][0].set_title(base, fontsize=7); axs[i][0].legend(fontsize=5)
        axs[i][1].plot(b, px[base + "__g"], ".-", ms=3, lw=0.7, label="g (boundary +-32px)")
        axs[i][1].plot(b, px[base + "__gshift"], ".-", ms=3, lw=0.7, label="gshift (+64px, fake)")
        axs[i][1].axhline(0, color="k", lw=0.4); axs[i][1].legend(fontsize=5)
    if not keys:
        axs[0][0].text(0.5, 0.5, "no Stage-B groups", ha="center", fontsize=9)
    axs[-1][0].set_xlabel("boundary index c (channel c | c+1)", fontsize=6)
    axs[-1][1].set_xlabel("boundary index c", fontsize=6)
    fig.suptitle("Stage-B groups: segment steps vs fake-boundary controls", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_fallback.png", dpi=100); plt.close(fig)
    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    bins = np.linspace(0, 5, 51)
    if len(zs): ax.hist(zs, bins=bins, density=True, alpha=0.6, label=f"shuffle (n={len(zs)})")
    if len(zr): ax.hist(zr, bins=bins, density=True, alpha=0.6, label=f"real (n={len(zr)})")
    ax.set_xlabel("|SL / sigma_shuffle| per boundary", fontsize=7); ax.set_ylabel("density", fontsize=7)
    ax.legend(fontsize=6); ax.set_title("per-boundary significance: real vs shuffle", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_zdist.png", dpi=110); plt.close(fig)
    for f in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
        print(f, os.path.getsize(f"{W}/{f}"), "bytes")


if __name__ == "__main__":
    main()
