"""muse_eclipticgain 04_summary: headline tables + figures (RULES 'Headline').
Per-texp-class sensitivity (never pooled for verdicts), pooled real-vs-
shuffle per-boundary significance (descriptive across all measurable
groups, labelled as such), Stage-B groups per-boundary steps, near-miss
and top groups. muse_eclipticskyflat A8 values for Stage-B groups are
read from their maps_summary.csv and QUOTED, never re-measured.
Figures PNG <=150 KB; viewed by the agent after generation (per RULES).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_eclipticgain"


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def key_of(r):
    return f"{int(r.prog)}_{r.texp_class}_{r.filt}_{r.det}"


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    px = np.load(f"{W}/pixel_store.npz")
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    sky = pd.read_csv("work/muse_eclipticskyflat/maps_summary.csv")
    skyA8 = {(int(r.prog), r.texp_class, r.filt, r.det): r.A8_1e3 for r in sky.itertuples()}
    m = cen[cen["measurable"]].copy()
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    conf = pix[pix["unit"] == "UNIT-MEAN"]
    n_conf = int(conf["confirmed"].sum()) if "confirmed" in conf else 0
    L = []
    L.append(f"muse_eclipticgain HEADLINE — per-amplifier readout-segment level steps, "
             f"ecliptic 1020/1083 ({'quantified null' if n_sp == 0 else 'detections'})")
    L.append(f"groups: {len(cen)}; measurable {len(m)}; STEP-PATTERN {n_sp}; "
             f"PIXEL-CONFIRMED {n_conf} of {len(conf)} Stage-B groups")
    for texp, sub in cen.groupby("texp_class"):
        mm = sub[sub["measurable"]]
        ut = str(sub["unit_type"].iloc[0])
        L.append(f"\n[{texp} unit_type={ut}] groups {len(sub)} measurable {len(mm)} "
                 f"STEP {int((sub['verdict']=='STEP-PATTERN').sum())} "
                 f"gates g1 {int(mm['gate1'].sum())} g2 {int(mm['gate2'].sum())} "
                 f"g3 {int(mm['gate3'].sum())} g4 {int(mm['gate4'].sum())} near-miss {int(sub['near_miss'].sum())}")
        if len(mm):
            L.append(f"  median stepRMS {mm['stepRMS'].median():.3e} vs shuffle floor {mm['shuf_med'].median():.3e}; "
                     f"median r_split {mm['r_split'].median():+.3f} vs p95 {mm['r_split_sh_p95'].median():+.3f}; "
                     f"median col/row {np.nanmedian(mm['stepRMS']/mm['rowStepRMS']):.3f}; "
                     f"detection floor (2x med floor) {2*mm['shuf_med'].median():.3e}; "
                     f"floor range {2*mm['shuf_med'].min():.3e}-{2*mm['shuf_med'].max():.3e}")
            ses = [float(np.nanmedian(st[key_of(r) + "__SE"][st[key_of(r) + "__valid_b"]])) for r in mm.itertuples()]
            L.append(f"  median per-boundary SE {np.nanmedian(ses):.3e} (group-median range {np.nanmin(ses):.3e}-{np.nanmax(ses):.3e})")
    # pooled z (descriptive)
    zr, zs = [], []
    for r in m.itertuples():
        k = key_of(r)
        SL, sig, vb = st[k + "__SL"], st[k + "__sigma_sh"], st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(sig) & (sig > 0)
        zr.extend((SL[ok] / sig[ok]).tolist())
        for row in st[k + "__SL_sh"]:
            ok2 = vb & np.isfinite(row) & np.isfinite(sig) & (sig > 0)
            zs.extend((row[ok2] / sig[ok2]).tolist())
    zr, zs = np.abs(np.array(zr)), np.abs(np.array(zs))
    q = lambda a, p: float(np.nanpercentile(a, p))
    L.append(f"\npooled descriptive per-boundary |SL/sigma_shuffle| (all measurable groups, not pooled for verdicts):")
    L.append(f"  real: n {len(zr)}, p50 {q(zr,50):.3f}, p95 {q(zr,95):.3f}, p99 {q(zr,99):.3f}, max {zr.max():.3f}")
    L.append(f"  shuffle: n {len(zs)}, p50 {q(zs,50):.3f}, p95 {q(zs,95):.3f}, p99 {q(zs,99):.3f}, max {zs.max():.3f}")
    L.append(f"  |z|>3: real {int((zr>3).sum())} vs shuffle-rate expectation {len(zr)*(zs>3).mean():.1f}; "
             f"|z|>4: real {int((zr>4).sum())} vs {len(zr)*(zs>4).mean():.1f}")
    sig_steps = []
    for r in m.itertuples():
        k = key_of(r)
        SL, SE, vb = st[k + "__SL"], st[k + "__SE"], st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(SE) & (SE > 0)
        for c in np.where(ok)[0]:
            if abs(SL[c] / SE[c]) > 4:
                sig_steps.append((k, int(c), float(SL[c]), float(SE[c])))
    L.append(f"\nsingle steps |SL/SE|>4: {len(sig_steps)}")
    for kk, c, sl, se in sig_steps[:40]:
        L.append(f"  {kk} boundary {c}: SL {sl:+.4e} +- {se:.2e}")
    if len(sig_steps) > 40:
        L.append(f"  ... ({len(sig_steps)-40} more in census.csv/step_store.npz)")
    L.append("\nStage-B groups (pixel level, unit-mean; eclipticskyflat A8 QUOTED):")
    for key in px.files:
        if not key.endswith("__SL_pix"):
            continue
        base = key[:-len("__SL_pix")]
        parts = base.split("_")
        gk = (int(parts[0]), "_".join(parts[1:-2]), parts[-2], parts[-1])
        ks = skyA8.get(gk, np.nan)
        SLp, SEp = px[key], px[base + "__SE_pix"]
        if np.isfinite(ks):
            L.append(f"{base}: stepRMS_pix {rms(SLp):.3e}, stepRMS_g {rms(px[base+'__g']):.3e}, "
                     f"stepRMS_gshift {rms(px[base+'__gshift']):.3e}, eclipticskyflat A8 (quoted) {ks:.3f}e-3")
        else:
            L.append(f"{base}: stepRMS_pix {rms(SLp):.3e}")
        L.append("  boundary  SL_pix      SE_pix    g          gshift     SL_grid")
        for c in range(31):
            L.append(f"  {c:2d}   {SLp[c]:+.3e}  {SEp[c]:.1e}  {px[base+'__g'][c]:+.3e}  {px[base+'__gshift'][c]:+.3e}  {px[base+'__SL_grid'][c]:+.3e}")
    L.append("\ntop groups by stepRMS/floor ratio (all reported with gates):")
    top = m.assign(ratio=m.stepRMS / m.shuf_med).sort_values("ratio", ascending=False).head(10)
    for r in top.itertuples():
        L.append(f"  {key_of(r)}: stepRMS {r.stepRMS:.3e} = {r.ratio:.2f}x floor, r_split {r.r_split:+.3f} "
                 f"(p95 {r.r_split_sh_p95:.3f}), col/row {r.stepRMS/r.rowStepRMS:.2f}, "
                 f"gates {int(r.gate1)}{int(r.gate2)}{int(r.gate3)}{int(r.gate4)}")
    for r in m[m["near_miss"]].itertuples():
        L.append(f"  NEAR-MISS (passes gates 1+2+3, bright variant unmeasurable): {key_of(r)} "
                 f"stepRMS {r.stepRMS:.3e} ({r.stepRMS/r.shuf_med:.2f}x floor), r_split {r.r_split:+.3f}")
    txt = "\n".join(L)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    open(f"{W}/figs_numbers.txt", "w").write(
        f"n_measurable {len(m)}; n_step_pattern {n_sp}; n_pixel_confirmed {n_conf}\n"
        f"real z p50/p95/p99/max {q(zr,50):.3f}/{q(zr,95):.3f}/{q(zr,99):.3f}/{zr.max():.3f}\n"
        f"shuffle z p50/p95/p99/max {q(zs,50):.3f}/{q(zs,95):.3f}/{q(zs,99):.3f}/{zs.max():.3f}\n")
    print(txt)

    # fig 1 census (colour by texp class)
    cols = {"P1020_T307": "#2471a3", "P1020_T120": "#a5511b", "P1083_T294": "#27ae60"}
    fig, ax = plt.subplots(1, 2, figsize=(9, 4.0))
    for texp, sub in m.groupby("texp_class"):
        ax[0].loglog(sub["shuf_med"], sub["stepRMS"], ".", ms=4, color=cols.get(texp), label=texp)
        ax[1].plot(sub["r_split_sh_p95"], sub["r_split"], ".", ms=4, color=cols.get(texp), label=texp)
    xx = np.array([max(m["shuf_med"].min(), 1e-12), max(m["shuf_med"].max(), 1e-11)])
    ax[0].loglog(xx, 2 * xx, "k--", lw=0.8, label="gate1: 2x floor")
    ax[0].set_xlabel("shuffle floor stepRMS_sh (fractional)")
    ax[0].set_ylabel("stepRMS_seg (fractional)")
    ax[0].legend(fontsize=6)
    ax[1].axhline(0.5, color="k", ls="--", lw=0.8, label="gate2: r_split>=0.5")
    ax[1].set_xlabel("shuffle p95 of r_split")
    ax[1].set_ylabel("r_split (unit split; T307 = epoch, others = strip)")
    ax[1].set_xlim(-0.05, 0.9); ax[1].set_ylim(-0.6, 1.05)
    ax[1].legend(fontsize=6)
    fig.suptitle(f"Ecliptic 1020/1083 segment-step census: {len(m)} measurable groups, "
                 f"{n_sp} pass all gates (texp classes never pooled)", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_census.png", dpi=110)
    plt.close(fig)

    keys = sorted(k[:-len("__SL_pix")] for k in px.files if k.endswith("__SL_pix"))
    nrow = max(len(keys), 1)
    fig, axs = plt.subplots(nrow, 2, figsize=(9, 2.6 * nrow), squeeze=False)
    for i, base in enumerate(keys):
        b = np.arange(31)
        axs[i][0].errorbar(b, px[base + "__SL_pix"], yerr=px[base + "__SE_pix"], fmt=".", ms=3, lw=0.7, label="pixel SL +- SE")
        axs[i][0].plot(b, px[base + "__SL_grid"], "o", ms=2, mfc="none", label="grid SL")
        axs[i][0].axhline(0, color="k", lw=0.4)
        parts = base.split("_")
        ks = skyA8.get((int(parts[0]), "_".join(parts[1:-2]), parts[-2], parts[-1]), np.nan)
        t = f"{base}" + (f"  (eclipticskyflat A8 {ks:.2f}e-3 quoted)" if np.isfinite(ks) else "")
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

    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    bins = np.linspace(0, max(5.0, float(zr.max()) if len(zr) else 5.0), 51)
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
