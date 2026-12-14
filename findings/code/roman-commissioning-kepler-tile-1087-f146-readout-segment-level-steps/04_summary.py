"""muse_kepgain 04_summary: headline tables + figures (RULES 'Headline' form).
Outputs: per-detector sensitivity table (18 groups), pooled real-vs-shuffle
per-boundary significance, targeted-fallback per-boundary steps (wfi18;
kepskyflat A8 QUOTED for comparison), near-misses/top groups. Figures are
PNG (<=150 KB target), NOT viewed by the agent (text-only); verified by
size and the numeric tables behind them.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_kepgain"
PROG, FILT = 1087, "F146"
# muse_kepskyflat published detector-level values (maps_summary.csv / HANDOFF),
# QUOTED for comparison, never re-measured here:
KEPSKYFLAT_QUOTED = {
    "wfi18": dict(A8_1e3=30.98328248165297, shuf_med_1e3=14.873487211550174,
                  r_split=0.832986440226793, r_sh_p95=0.2337422995215978),
}
KEPSKYFLAT_NULL_MEDIAN_A8_1e3 = 6.87   # 17 no-pattern detectors, quoted
KEPSKYFLAT_NULL_MEDIAN_SHUF_1e3 = 6.55  # quoted


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    px = np.load(f"{W}/pixel_store.npz")
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    m = cen[cen["measurable"]].copy()
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    conf = pix[pix["date"] == "DATE-MEAN"]
    n_conf = int(conf["confirmed"].sum()) if "confirmed" in conf else 0
    L = []
    L.append(f"muse_kepgain HEADLINE — per-amplifier readout-segment level steps, "
             f"Kepler tile 1087 F146 ({'quantified null' if n_sp == 0 else 'detections'})")
    L.append(f"groups: {len(cen)} (detectors); measurable {len(m)}; "
             f"STEP-PATTERN {n_sp}; PIXEL-CONFIRMED {n_conf} of {len(conf)} Stage-B groups")
    # ---- per-detector sensitivity table
    L.append("\nper-detector sensitivity (measurable groups; kepskyflat A8 QUOTED for comparison):")
    L.append("det  n_dates n_bound  stepRMS    2xfloor    med_SE    r_split  r_dateA  col/row  ksA8(quoted)")
    for r in m.sort_values("det").itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        sems = np.nanmedian(st[k + "__SE"][st[k + "__valid_b"]])
        ks = KEPSKYFLAT_QUOTED.get(r.det, {}).get("A8_1e3", np.nan)
        L.append(f"{r.det}  {r.n_dates}      {r.n_bound:2d}      {r.stepRMS:.3e}   "
                 f"{(2 * r.shuf_med):.3e}   {sems:.3e}   {r.r_split:+.3f}  "
                 f"{r.r_dateA:+.3f}  {r.stepRMS / r.rowStepRMS:.3f}   "
                 f"{ks * 1e-3:.3e}" if np.isfinite(ks) else
                 f"{r.det}  {r.n_dates}      {r.n_bound:2d}      {r.stepRMS:.3e}   "
                 f"{(2 * r.shuf_med):.3e}   {sems:.3e}   {r.r_split:+.3f}  "
                 f"{r.r_dateA:+.3f}  {r.stepRMS / r.rowStepRMS:.3f}   -")
    L.append(f"medians: stepRMS {m['stepRMS'].median():.3e} vs shuffle floor "
             f"{m['shuf_med'].median():.3e}; r_split {m['r_split'].median():+.3f} "
             f"vs shuffle p95 {m['r_split_sh_p95'].median():.3f}; r_dateA "
             f"{m['r_dateA'].median():+.3f}; col/row "
             f"{np.nanmedian(m['stepRMS'] / m['rowStepRMS']):.3f}")
    L.append(f"detection floor (2x median shuffle stepRMS): {2 * m['shuf_med'].median():.3e} "
             f"fractional (median over {len(m)} measurable detectors)")
    L.append(f"kepskyflat quoted context: their 17 no-pattern detectors had median A8 "
             f"{KEPSKYFLAT_NULL_MEDIAN_A8_1e3:.2f}e-3 vs shuffle {KEPSKYFLAT_NULL_MEDIAN_SHUF_1e3:.2f}e-3")
    # ---- pooled real vs shuffle per-boundary significance
    zr, zs = [], []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; sig = st[k + "__sigma_sh"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(sig) & (sig > 0)
        zr.extend((SL[ok] / sig[ok]).tolist())
        SLsh = st[k + "__SL_sh"]
        for row in SLsh:
            ok2 = vb & np.isfinite(row) & np.isfinite(sig) & (sig > 0)
            zs.extend((row[ok2] / sig[ok2]).tolist())
    zr, zs = np.abs(np.array(zr)), np.abs(np.array(zs))
    q = lambda a, p: float(np.nanpercentile(a, p))
    L.append(f"\npooled per-boundary |SL/sigma_shuffle| over all measurable groups:")
    L.append(f"  real: n {len(zr)}, p50 {q(zr,50):.3f}, p95 {q(zr,95):.3f}, p99 {q(zr,99):.3f}, max {zr.max():.3f}")
    L.append(f"  shuffle: n {len(zs)}, p50 {q(zs,50):.3f}, p95 {q(zs,95):.3f}, p99 {q(zs,99):.3f}, max {zs.max():.3f}")
    L.append(f"  boundaries with |z|>3: real {int((zr>3).sum())} vs shuffle-rate expectation "
             f"{len(zr)*(zs>3).mean():.1f}; |z|>4: real {int((zr>4).sum())} vs {len(zr)*(zs>4).mean():.1f}")
    # significant single steps at 4 sigma vs SE (visit scatter)
    sig_steps = []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; SE = st[k + "__SE"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(SE) & (SE > 0)
        for c in np.where(ok)[0]:
            if abs(SL[c] / SE[c]) > 4:
                sig_steps.append((r.det, int(c), float(SL[c]), float(SE[c])))
    L.append(f"\nsingle steps with |SL/SE| > 4 (frozen report rule): {len(sig_steps)} "
             f"of {int(sum(int(st[f'{int(r.prog)}_{r.filt}_{r.det}__valid_b'].sum()) for r in m.itertuples()) if len(m) else 0)} "
             f"boundary measurements")
    for det, c, sl, se in sig_steps:
        L.append(f"  {det} boundary {c}: SL {sl:+.4e} +- {se:.2e}")
    # ---- Stage-B groups per-boundary table (pixel level)
    L.append("\nStage-B groups (pixel level, date-mean; kepskyflat A8 QUOTED for comparison):")
    for key in px.files:
        if not key.endswith("__SL_pix"):
            continue
        base = key[:-len("__SL_pix")]
        SLp, SEp = px[key], px[base + "__SE_pix"]
        g_, gs_ = px[base + "__g"], px[base + "__gshift"]
        SLg = px[base + "__SL_grid"]
        det = base.split("_")[-1]
        ks = KEPSKYFLAT_QUOTED.get(det, {}).get("A8_1e3", np.nan)
        L.append(f"{base}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(g_):.3e}, "
                 f"stepRMS_gshift {rms(gs_):.3e}, kepskyflat A8 (quoted) "
                 f"{ks*1e-3:.3e}" if np.isfinite(ks) else
                 f"{base}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(g_):.3e}, "
                 f"stepRMS_gshift {rms(gs_):.3e}")
        L.append("  boundary  SL_pix      SE_pix    g          gshift     SL_grid")
        for c in range(31):
            L.append(f"  {c:2d}   {SLp[c]:+.3e}  {SEp[c]:.1e}  {g_[c]:+.3e}  {gs_[c]:+.3e}  {SLg[c]:+.3e}")
    # ---- near misses / top groups
    L.append("\nnear-miss / top groups (all reported; gates 1/2/3/4 in that order):")
    top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(8)
    for r in top.itertuples():
        L.append(f"  {r.det}: stepRMS {r.stepRMS:.3e} = {r.ratio:.2f}x floor, "
                 f"r_split {r.r_split:+.3f} (p95 {r.r_split_sh_p95:.3f}), r_dateA {r.r_dateA:+.3f}, "
                 f"col/row {r.stepRMS/r.rowStepRMS:.2f}, gates {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}")
    for r in m[m["near_miss"]].itertuples():
        L.append(f"  NEAR-MISS (passes 1+2+3, bright variant unmeasurable): {r.det}")
    txt = "\n".join(L)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    open(f"{W}/figs_numbers.txt", "w").write(
        f"n_measurable {len(m)}; n_step_pattern {n_sp}; n_pixel_confirmed {n_conf}\n"
        f"median stepRMS {m['stepRMS'].median():.4e}; median floor {m['shuf_med'].median():.4e}\n"
        f"real z p50/p95/p99/max {q(zr,50):.3f}/{q(zr,95):.3f}/{q(zr,99):.3f}/{zr.max():.3f}\n"
        f"shuffle z p50/p95/p99/max {q(zs,50):.3f}/{q(zs,95):.3f}/{q(zs,99):.3f}/{zs.max():.3f}\n")
    print(txt)

    # ---------------- figures (NOT viewed by the agent) ----------------
    # fig 1: census
    fig, ax = plt.subplots(1, 2, figsize=(9, 4.0))
    ax[0].loglog(m["shuf_med"], m["stepRMS"], ".", ms=4, color="#666")
    xx = np.array([max(m["shuf_med"].min(), 1e-12), max(m["shuf_med"].max(), 1e-11)])
    ax[0].loglog(xx, 2 * xx, "k--", lw=0.8, label="gate1: 2x floor")
    for r in top.head(4).itertuples():
        ax[0].annotate(r.det, (r.shuf_med, r.stepRMS), fontsize=5, ha="center")
    ax[0].set_xlabel("shuffle floor stepRMS_sh (fractional)")
    ax[0].set_ylabel("stepRMS_seg (fractional)")
    ax[0].legend(fontsize=6)
    ax[1].plot(m["r_split_sh_p95"], m["r_split"], ".", ms=4, color="#666")
    ax[1].plot(m["r_split_sh_p95"], m["r_dateA"], ".", ms=4, color="#b06a00", label="r_dateA (within epoch A)")
    ax[1].axhline(0.5, color="k", ls="--", lw=0.8, label="gate2: r_split>=0.5")
    ax[1].set_xlabel("shuffle p95 of r_split")
    ax[1].set_ylabel("r_split (epoch split) / r_dateA")
    ax[1].set_xlim(-0.05, 0.9); ax[1].set_ylim(-0.6, 1.0)
    ax[1].legend(fontsize=6)
    fig.suptitle(f"Kepler tile 1087 F146 segment-step census: {len(m)} measurable detectors, "
                 f"{n_sp} pass all gates", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_census.png", dpi=110)
    plt.close(fig)

    # fig 2: Stage-B groups steps + sharpness
    keys = sorted(k[:-len("__SL_pix")] for k in px.files if k.endswith("__SL_pix"))
    nrow = max(len(keys), 1)
    fig, axs = plt.subplots(nrow, 2, figsize=(9, 2.6 * nrow), squeeze=False)
    for i, base in enumerate(keys):
        det = base.split("_")[-1]
        b = np.arange(31)
        axs[i][0].errorbar(b, px[base + "__SL_pix"], yerr=px[base + "__SE_pix"], fmt=".",
                           ms=3, lw=0.7, label="pixel SL +- SE")
        axs[i][0].plot(b, px[base + "__SL_grid"], "o", ms=2, mfc="none", label="grid SL")
        axs[i][0].axhline(0, color="k", lw=0.4)
        ks = KEPSKYFLAT_QUOTED.get(det, {}).get("A8_1e3", np.nan)
        t = f"{base}" + (f"  (kepskyflat A8 {ks:.2f}e-3 quoted)" if np.isfinite(ks) else "")
        axs[i][0].set_title(t, fontsize=7)
        axs[i][0].legend(fontsize=5)
        axs[i][1].plot(b, px[base + "__g"], ".-", ms=3, lw=0.7, label="g (boundary +-32px)")
        axs[i][1].plot(b, px[base + "__gshift"], ".-", ms=3, lw=0.7, label="gshift (+64px, fake)")
        axs[i][1].axhline(0, color="k", lw=0.4)
        axs[i][1].legend(fontsize=5)
    axs[-1][0].set_xlabel("boundary index c (channel c | c+1)", fontsize=6)
    axs[-1][1].set_xlabel("boundary index c", fontsize=6)
    fig.suptitle("Stage-B groups: segment steps vs fake-boundary controls", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_fallback.png", dpi=100)
    plt.close(fig)

    # fig 3: per-boundary |z| real vs shuffle
    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    bins = np.linspace(0, 5, 51)
    ax.hist(zs, bins=bins, density=True, alpha=0.6, label=f"shuffle (n={len(zs)})")
    ax.hist(zr, bins=bins, density=True, alpha=0.6, label=f"real (n={len(zr)})")
    ax.set_xlabel("|SL / sigma_shuffle| per boundary", fontsize=7)
    ax.set_ylabel("density", fontsize=7)
    ax.legend(fontsize=6)
    ax.set_title("per-boundary significance: real vs shuffle", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_zdist.png", dpi=110)
    plt.close(fig)
    for f in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
        print(f, os.path.getsize(f"{W}/{f}"), "bytes")


if __name__ == "__main__":
    main()
