"""muse_lmcgain 04_summary: headline tables + figures (RULES 'Headline').
Per-(prog,filt) sensitivity, pooled real-vs-shuffle significance, Stage-B
per-boundary steps, top/near-miss groups. lmcskyflat A8 values QUOTED from
their maps_summary.csv (read for quoting only, never re-measured).
Figures NOT viewed by agent (text-only); verified by size + tables.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_lmcgain"
LSW = "work/muse_lmcskyflat"


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    px = np.load(f"{W}/pixel_store.npz")
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    ms = pd.read_csv(f"{LSW}/maps_summary.csv")
    ms["A8_ratio_sh"] = ms["A8_1e3"] / ms["A8_shuffle_med_1e3"]
    quoted = {(int(r.prog), str(r.filt), str(r.det)): r for r in ms.itertuples()}
    m = cen[cen["measurable"]].copy()
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    conf = pix[pix["unit"] == "UNIT-MEAN"]
    n_conf = int(conf["confirmed"].sum()) if "confirmed" in conf else 0
    Ltxt = []
    Ltxt.append(f"muse_lmcgain HEADLINE — per-amplifier readout-segment level steps, LMC 1018+1006 "
                f"({'quantified null' if n_sp == 0 else 'detections'})")
    Ltxt.append(f"groups: {len(cen)}; measurable {len(m)}; STEP-PATTERN {n_sp}; "
                f"PIXEL-CONFIRMED {n_conf} of {len(conf)} Stage-B groups")
    Ltxt.append("\nper-(prog,filt) sensitivity (measurable groups):")
    Ltxt.append("prog filt n_meas  median_stepRMS  median_2xfloor  floor_range(2x)  median_r_split  median_col/row  median_SE")
    for (prog, filt), mm in m.groupby(["prog", "filt"], sort=True):
        ses = []
        for r in mm.itertuples():
            k = f"{int(r.prog)}_{r.filt}_{r.det}"
            ses.extend(st[k + "__SE"][st[k + "__valid_b"]].tolist())
        Ltxt.append(f"{int(prog)} {filt} {len(mm):2d}  {mm['stepRMS'].median():.3e}  {(2*mm['shuf_med']).median():.3e}  "
                    f"{2*mm['shuf_med'].min():.3e}-{2*mm['shuf_med'].max():.3e}  {mm['r_split'].median():+.3f}  "
                    f"{np.nanmedian(mm['stepRMS']/mm['rowStepRMS']):.3f}  {np.nanmedian(ses):.3e}")
    if len(m):
        Ltxt.append(f"overall medians: stepRMS {m['stepRMS'].median():.3e} vs shuffle floor {m['shuf_med'].median():.3e}; "
                    f"r_split {m['r_split'].median():+.3f} vs shuffle p95 {m['r_split_sh_p95'].median():.3f}; "
                    f"detection floor (2x median shuffle) {2*m['shuf_med'].median():.3e}")
    Ltxt.append(f"lmcskyflat quoted context (their maps_summary.csv, NOT re-measured): median A8 "
                f"{ms['A8_1e3'].median():.2f}e-3 vs shuffle median {ms['A8_shuffle_med_1e3'].median():.2f}e-3 over 162 groups; 0 reproducible")
    # pooled z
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
        Ltxt.append(f"\npooled per-boundary |SL/sigma_shuffle|:")
        Ltxt.append(f"  real: n {len(zr)}, p50 {q(zr,50):.3f}, p95 {q(zr,95):.3f}, p99 {q(zr,99):.3f}, max {zr.max():.3f}")
        Ltxt.append(f"  shuffle: n {len(zs)}, p50 {q(zs,50):.3f}, p95 {q(zs,95):.3f}, p99 {q(zs,99):.3f}, max {zs.max():.3f}")
        Ltxt.append(f"  |z|>3: real {int((zr>3).sum())} vs shuffle-rate expectation {len(zr)*(zs>3).mean():.1f}; "
                    f"|z|>4: real {int((zr>4).sum())} vs {len(zr)*(zs>4).mean():.1f}")
    sig_steps = []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; SE = st[k + "__SE"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(SE) & (SE > 0)
        for c in np.where(ok)[0]:
            if abs(SL[c] / SE[c]) > 4:
                sig_steps.append((int(r.prog), r.filt, r.det, int(c), float(SL[c]), float(SE[c])))
    Ltxt.append(f"\nsingle steps |SL/SE|>4 (frozen report rule): {len(sig_steps)} boundary measurements")
    for prog, filt, det, c, sl, se in sig_steps[:60]:
        Ltxt.append(f"  {prog} {filt} {det} boundary {c}: SL {sl:+.4e} +- {se:.2e}")
    if len(sig_steps) > 60:
        Ltxt.append(f"  ... and {len(sig_steps)-60} more in census/step_store")
    Ltxt.append("\nStage-B groups (pixel level, unit-mean; lmcskyflat A8 QUOTED):")
    for key in sorted([k[:-len("__SL_pix")] for k in px.files if k.endswith("__SL_pix")]):
        SLp, SEp = px[key + "__SL_pix"], px[key + "__SE_pix"]
        g_, gs_ = px[key + "__g"], px[key + "__gshift"]
        SLg = px[key + "__SL_grid"]
        pp, ff, dd = key.split("_")
        qr = quoted.get((int(pp), ff, dd))
        qs = f"lmcskyflat A8 {qr.A8_1e3:.2f}e-3 (quoted)" if qr is not None else ""
        Ltxt.append(f"{key}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(g_):.3e}, stepRMS_gshift {rms(gs_):.3e} {qs}")
        Ltxt.append("  boundary  SL_pix      SE_pix    g          gshift     SL_grid")
        for c in range(31):
            Ltxt.append(f"  {c:2d}   {SLp[c]:+.3e}  {SEp[c]:.1e}  {g_[c]:+.3e}  {gs_[c]:+.3e}  {SLg[c]:+.3e}")
    Ltxt.append("\ntop / near-miss groups (ratio stepRMS/shuffle-floor; gates 1/2/3/4):")
    top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(12)
    for r in top.itertuples():
        Ltxt.append(f"  {int(r.prog)} {r.filt} {r.det}: stepRMS {r.stepRMS:.3e} = {r.ratio:.2f}x floor, "
                    f"r_split {r.r_split:+.3f} (p95 {r.r_split_sh_p95:.3f}), col/row {r.stepRMS/r.rowStepRMS:.2f}, "
                    f"gates {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}, verdict {r.verdict}")
    for r in m[m["near_miss"]].itertuples():
        Ltxt.append(f"  NEAR-MISS (passes 1+2+3, bright variant unmeasurable): {int(r.prog)} {r.filt} {r.det}")
    txt = "\n".join(Ltxt)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    open(f"{W}/figs_numbers.txt", "w").write(
        f"n_measurable {len(m)}; n_step_pattern {n_sp}; n_pixel_confirmed {n_conf}\n"
        f"median stepRMS {m['stepRMS'].median():.4e}; median floor {m['shuf_med'].median():.4e}\n"
        f"real z p50/p95/p99/max {(q(zr,50) if len(zr) else np.nan):.3f}/{(q(zr,95) if len(zr) else np.nan):.3f}/{(q(zr,99) if len(zr) else np.nan):.3f}/{(zr.max() if len(zr) else np.nan):.3f}\n"
        f"shuffle z p50/p95/p99/max {(q(zs,50) if len(zs) else np.nan):.3f}/{(q(zs,95) if len(zs) else np.nan):.3f}/{(q(zs,99) if len(zs) else np.nan):.3f}/{(zs.max() if len(zs) else np.nan):.3f}\n")
    print(txt)

    # figures (NOT viewed by agent)
    fig, ax = plt.subplots(1, 2, figsize=(9, 4.0))
    for prog, colr in ((1018, "#b03030"), (1006, "#3060b0")):
        mm = m[m["prog"] == prog]
        ax[0].loglog(mm["shuf_med"], mm["stepRMS"], ".", ms=4, color=colr, label=f"prog {prog}")
    xx = np.array([max(m["shuf_med"].min(), 1e-12), max(m["shuf_med"].max(), 1e-11)])
    ax[0].loglog(xx, 2 * xx, "k--", lw=0.8, label="gate1: 2x floor")
    for r in top.head(4).itertuples():
        ax[0].annotate(f"{int(r.prog)}{r.filt[-3:]}{r.det}", (r.shuf_med, r.stepRMS), fontsize=5, ha="center")
    ax[0].set_xlabel("shuffle floor stepRMS_sh (fractional)"); ax[0].set_ylabel("stepRMS_seg (fractional)")
    ax[0].legend(fontsize=6)
    ax[1].plot(m["r_split_sh_p95"], m["r_split"], ".", ms=4, color="#666")
    ax[1].axhline(0.5, color="k", ls="--", lw=0.8, label="gate2: r_split>=0.5")
    ax[1].set_xlabel("shuffle p95 of r_split"); ax[1].set_ylabel("r_split (unit split)")
    ax[1].set_xlim(-0.05, 0.9); ax[1].set_ylim(-0.6, 1.0); ax[1].legend(fontsize=6)
    fig.suptitle(f"LMC 1018+1006 segment-step census: {len(m)} measurable groups, {n_sp} pass all gates", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_census.png", dpi=110); plt.close(fig)

    keys = sorted(k[:-len("__SL_pix")] for k in px.files if k.endswith("__SL_pix"))
    nrow = max(len(keys), 1)
    fig, axs = plt.subplots(nrow, 2, figsize=(9, 2.6 * nrow), squeeze=False)
    for i, base in enumerate(keys):
        b = np.arange(31)
        axs[i][0].errorbar(b, px[base + "__SL_pix"], yerr=px[base + "__SE_pix"], fmt=".", ms=3, lw=0.7, label="pixel SL +- SE")
        axs[i][0].plot(b, px[base + "__SL_grid"], "o", ms=2, mfc="none", label="grid SL")
        axs[i][0].axhline(0, color="k", lw=0.4)
        pp, ff, dd = base.split("_"); qr = quoted.get((int(pp), ff, dd))
        t = base + (f"  (lmcskyflat A8 {qr.A8_1e3:.1f}e-3 quoted)" if qr is not None else "")
        axs[i][0].set_title(t, fontsize=7); axs[i][0].legend(fontsize=5)
        axs[i][1].plot(b, px[base + "__g"], ".-", ms=3, lw=0.7, label="g (boundary +-32px)")
        axs[i][1].plot(b, px[base + "__gshift"], ".-", ms=3, lw=0.7, label="gshift (+64px, fake)")
        axs[i][1].axhline(0, color="k", lw=0.4); axs[i][1].legend(fontsize=5)
    axs[-1][0].set_xlabel("boundary index c (channel c | c+1)", fontsize=6)
    axs[-1][1].set_xlabel("boundary index c", fontsize=6)
    fig.suptitle("Stage-B groups: segment steps vs fake-boundary controls", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_fallback.png", dpi=100); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    bins = np.linspace(0, 5, 51)
    ax.hist(zs, bins=bins, density=True, alpha=0.6, label=f"shuffle (n={len(zs)})")
    ax.hist(zr, bins=bins, density=True, alpha=0.6, label=f"real (n={len(zr)})")
    ax.set_xlabel("|SL / sigma_shuffle| per boundary", fontsize=7); ax.set_ylabel("density", fontsize=7)
    ax.legend(fontsize=6); ax.set_title("per-boundary significance: real vs shuffle", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{W}/fig_zdist.png", dpi=110); plt.close(fig)
    for f in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
        print(f, os.path.getsize(f"{W}/{f}"), "bytes")


if __name__ == "__main__":
    main()
