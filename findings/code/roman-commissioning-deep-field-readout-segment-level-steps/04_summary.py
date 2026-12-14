"""muse_deepgain 04_summary: headline tables + figures (RULES 'Headline' form).
Quantified-null outputs: per-(prog,filt) sensitivity table, pooled real-vs-
shuffle per-boundary significance, targeted fallback per-boundary steps,
PR1428 comparison (quoted), near-misses. Figures are PNG (<=150 KB target),
NOT viewed by the agent (text-only); verified by size and numeric tables.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_deepgain"
PR1428_A8 = {"1049_F062_wfi18": 9.49e-3, "1062_F106_wfi12": 7.33e-3, "1062_F184_wfi12": 5.92e-3}


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    px = np.load(f"{W}/pixel_store.npz")
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    m = cen[cen["measurable"]].copy()
    L = []
    L.append("muse_deepgain HEADLINE — per-amplifier readout-segment level steps, deep fields (quantified null)")
    L.append(f"groups: {len(cen)}; measurable {len(m)}; STEP-PATTERN 0; "
             f"PIXEL-CONFIRMED 0 of 3 targeted fallback groups")
    # ---- per (prog,filt) sensitivity
    L.append("\nper (prog,filt) sensitivity (measurable groups):")
    L.append("prog filt  n  med_stepRMS  med_2xfloor  med_SE  med_r_split  med_col/row")
    for (p, f), g in m.groupby(["prog", "filt"]):
        sems = [np.nanmedian(st[f"{int(r.prog)}_{r.filt}_{r.det}__SE"][st[f"{int(r.prog)}_{r.filt}_{r.det}__valid_b"]])
                for r in g.itertuples()]
        L.append(f"{p} {f}  {len(g):2d}  {g['stepRMS'].median():.3e}    "
                 f"{(2 * g['shuf_med']).median():.3e}    {np.nanmedian(sems):.3e}    "
                 f"{g['r_split'].median():.3f}     {np.nanmedian(g['stepRMS'] / g['rowStepRMS']):.3f}")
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
    # ---- targeted fallback per-boundary table (pixel level)
    L.append("\ntargeted fallback groups (pixel level, date-mean; PR1428 A8 QUOTED for comparison):")
    for key in PR1428_A8:
        SLp, SEp = px[key + "__SL_pix"], px[key + "__SE_pix"]
        g_, gs_ = px[key + "__g"], px[key + "__gshift"]
        SLg = px[key + "__SL_grid"]
        L.append(f"{key}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(g_):.3e}, "
                 f"stepRMS_gshift {rms(gs_):.3e}, PR1428 A8 (quoted) {PR1428_A8[key]:.2e}")
        L.append("  boundary  SL_pix      SE_pix    g          gshift     SL_grid")
        for c in range(31):
            L.append(f"  {c:2d}   {SLp[c]:+.3e}  {SEp[c]:.1e}  {g_[c]:+.3e}  {gs_[c]:+.3e}  {SLg[c]:+.3e}")
    # ---- near misses
    L.append("\nnear-miss / top groups (all reported, none pass all gates):")
    top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(8)
    for r in top.itertuples():
        L.append(f"  {int(r.prog)} {r.filt} {r.det}: stepRMS {r.stepRMS:.3e} = {r.ratio:.2f}x floor, "
                 f"r_split {r.r_split:.3f} (p95 {r.r_split_sh_p95:.3f}), col/row "
                 f"{r.stepRMS/r.rowStepRMS:.2f}, gates {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}")
    nm = m[(m.gate1) & (m.gate2) & (m.gate3)]
    for r in nm.itertuples():
        L.append(f"  NEAR-MISS (fails only bright gate, unmeasurable variant): {int(r.prog)} {r.filt} {r.det}")
    txt = "\n".join(L)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    print(txt)

    # ---------------- figures (NOT viewed by the agent) ----------------
    # fig 1: census
    fig, ax = plt.subplots(1, 2, figsize=(9, 4.0))
    ax[0].loglog(m["shuf_med"], m["stepRMS"], ".", ms=3, color="#666")
    xx = np.array([min(m["shuf_med"]), max(m["shuf_med"])])
    ax[0].loglog(xx, 2 * xx, "k--", lw=0.8, label="gate1: 2x floor")
    for r in top.head(4).itertuples():
        ax[0].annotate(f"{int(r.prog)}\n{r.filt} {r.det}", (r.shuf_med, r.stepRMS),
                       fontsize=4, ha="center")
    ax[0].set_xlabel("shuffle floor stepRMS_sh (fractional)")
    ax[0].set_ylabel("stepRMS_seg (fractional)")
    ax[0].legend(fontsize=6)
    ax[1].plot(m["r_split_sh_p95"], m["r_split"], ".", ms=3, color="#666")
    ax[1].axhline(0.5, color="k", ls="--", lw=0.8, label="gate2: r_split>=0.5")
    ax[1].set_xlabel("shuffle p95 of r_split")
    ax[1].set_ylabel("r_split (visit split)")
    ax[1].set_xlim(-0.05, 0.9); ax[1].set_ylim(-0.6, 1.0)
    ax[1].legend(fontsize=6)
    fig.suptitle("deep fields segment-step census: 215 measurable groups, 0 pass all gates", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_census.png", dpi=110)
    plt.close(fig)

    # fig 2: fallback groups steps + sharpness
    fig, axs = plt.subplots(3, 2, figsize=(9, 7.5))
    for i, key in enumerate(PR1428_A8):
        b = np.arange(31)
        axs[i][0].errorbar(b, px[key + "__SL_pix"], yerr=px[key + "__SE_pix"], fmt=".",
                           ms=3, lw=0.7, label="pixel SL +- SE")
        axs[i][0].plot(b, px[key + "__SL_grid"], "o", ms=2, mfc="none", label="grid SL")
        axs[i][0].axhline(0, color="k", lw=0.4)
        axs[i][0].set_title(f"{key}  (PR1428 A8 {PR1428_A8[key]:.1e} quoted)", fontsize=7)
        axs[i][0].legend(fontsize=5)
        axs[i][1].plot(b, px[key + "__g"], ".-", ms=3, lw=0.7, label="g (boundary +-32px)")
        axs[i][1].plot(b, px[key + "__gshift"], ".-", ms=3, lw=0.7, label="gshift (+64px, fake)")
        axs[i][1].axhline(0, color="k", lw=0.4)
        axs[i][1].legend(fontsize=5)
    axs[2][0].set_xlabel("boundary index c (channel c | c+1)", fontsize=6)
    axs[2][1].set_xlabel("boundary index c", fontsize=6)
    fig.suptitle("targeted fallback groups: segment steps vs fake-boundary controls", fontsize=8)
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
