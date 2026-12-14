"""muse_m13gain 05_figs: figures (NOT viewed by the agent; verified by file
size + the numeric tables behind them; the coordinator views via scp).

fig_census.png  : census overview (stepRMS vs shuffle floor; r_split vs
                  shuffle p95; col/row ratio; verdicts marked).
fig_finalist.png: F146 wfi07 detail (per-boundary SL +- SE with per-date
                  overlay; pixel-vs-grid SL; g vs gshift per boundary).
fig_zdist.png   : pooled |SL/sigma_sh| real vs shuffle.
Writes figs_numbers.txt with the numeric values behind each panel.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W = "work/muse_m13gain"


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    pstore = np.load(f"{W}/pixel_store.npz", allow_pickle=False)
    num = []

    # ---- fig_census ----------------------------------------------------------
    fig, axs = plt.subplots(2, 2, figsize=(11, 9))
    for cls, mk in (("primary", "o"), ("secondary", "s")):
        sub = cen[cen["group_class"] == cls]
        axs[0, 0].scatter(sub["shuf_med"] * 1e3, sub["stepRMS"] * 1e3, s=14,
                          marker=mk, alpha=0.6, label=cls)
        axs[0, 1].scatter(sub["r_split_sh_p95"], sub["r_split"], s=14,
                          marker=mk, alpha=0.6, label=cls)
    fin = cen[cen["verdict"] == "STEP-PATTERN"]
    axs[0, 0].scatter(fin["shuf_med"] * 1e3, fin["stepRMS"] * 1e3, s=120,
                      marker="*", c="red", label="STEP-PATTERN", zorder=5)
    axs[0, 1].scatter(fin["r_split_sh_p95"], fin["r_split"], s=120,
                      marker="*", c="red", zorder=5)
    xx = np.linspace(0, cen["shuf_med"].max() * 1e3 * 1.1, 50)
    axs[0, 0].plot(xx, 2 * xx, "k--", lw=1, label="gate1: 2x floor")
    axs[0, 0].set_xlabel("shuffle floor stepRMS (1e-3)")
    axs[0, 0].set_ylabel("stepRMS_seg (1e-3)")
    axs[0, 0].set_title("amplitude vs noise floor (144 groups)")
    axs[0, 0].legend(fontsize=8)
    axs[0, 1].axhline(0.5, color="k", ls="--", lw=1)
    axs[0, 1].set_xlabel("shuffle r_split p95")
    axs[0, 1].set_ylabel("r_split (r_wdate for single-date)")
    axs[0, 1].set_title("visit/within-date reproducibility (gate2)")
    colrow = cen["stepRMS"] / cen["rowStepRMS"]
    axs[1, 0].hist(colrow[np.isfinite(colrow)], bins=40, color="#4c72b0")
    axs[1, 0].axvline(1.5, color="r", ls="--", lw=1, label="gate3: 1.5")
    axs[1, 0].set_xlabel("col/row stepRMS ratio")
    axs[1, 0].set_title("column dominance")
    axs[1, 0].legend(fontsize=8)
    gsum = cen[["gate1", "gate2", "gate3", "gate4", "gate5"]].sum(axis=1)
    axs[1, 1].hist(gsum, bins=np.arange(-0.5, 6.5, 1), color="#55a868")
    axs[1, 1].set_xlabel("grid gates passed (of 5)")
    axs[1, 1].set_title("gate multiplicity (frozen gates unchanged)")
    fig.suptitle("muse_m13gain Stage A: M13 1055 stare per-amplifier segment-step census "
                 "(756 det-exp, 144 groups; RULES 2026-12-14T15:18Z)", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(f"{W}/fig_census.png", dpi=110)
    plt.close(fig)
    num.append("fig_census: 144 groups; STEP-PATTERN 1 (F146 wfi07, starred); "
               f"gate-multiplicity counts {dict(zip(*np.unique(gsum, return_counts=True)))}; "
               f"median col/row {np.nanmedian(colrow):.3f}")

    # ---- fig_finalist ----------------------------------------------------------
    key = "F146_wfi07"
    SL = store[f"{key}__SL"]; SE = store[f"{key}__SE"]
    vb = store[f"{key}__valid_b"]; SLd = store[f"{key}__SLd"]
    dates = store[f"{key}__dates"]
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2))
    c = np.arange(31)
    axs[0].errorbar(c[vb], SL[vb] * 1e3, yerr=SE[vb] * 1e3, fmt="o", ms=4,
                    color="#4c72b0", label="date-mean SL +- SE (grid)")
    for i, d in enumerate(dates):
        axs[0].plot(c[vb], SLd[i][vb] * 1e3, "x", ms=4, alpha=0.7, label=str(d))
    axs[0].set_xlabel("boundary index c")
    axs[0].set_ylabel("step SL(c) (1e-3 fractional)")
    axs[0].set_title(f"{key}: per-boundary steps (Stage-A STEP-PATTERN)")
    axs[0].legend(fontsize=7)
    SLp = pstore[f"{key}__SL_pix"]
    axs[1].scatter(SL[vb] * 1e3, SLp[vb] * 1e3, s=18, color="#4c72b0")
    lim = 4.5
    axs[1].plot([-lim, lim], [-lim, lim], "k--", lw=1)
    r = np.corrcoef(SL[vb], SLp[vb])[0, 1]
    axs[1].set_xlabel("grid SL (1e-3)")
    axs[1].set_ylabel("pixel SL (date-mean, 1e-3)")
    axs[1].set_title(f"pixel reproduction (corr {r:.3f}, gate1 PASS)")
    g = pstore[f"{key}__g"]; gs = pstore[f"{key}__gshift"]
    axs[2].scatter(c[vb], g[vb] * 1e3, s=18, color="#4c72b0", label="g (true boundaries)")
    axs[2].scatter(c[vb], gs[vb] * 1e3, s=18, color="#c44e52", marker="x",
                   label="gshift (+64 px, fake)")
    axs[2].set_xlabel("boundary index c")
    axs[2].set_ylabel("fine-profile step (1e-3)")
    axs[2].set_title("boundary sharpness (g vs gshift; gate2 PASS)")
    axs[2].legend(fontsize=8)
    fig.suptitle("muse_m13gain finalist F146 wfi07 — pixel stage: reproduced and sharp, "
                 "but col/rot90 1.47 < 1.5 (gate3 FAIL) -> NOT confirmed", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(f"{W}/fig_finalist.png", dpi=110)
    plt.close(fig)
    num.append(f"fig_finalist: {key} corr_grid {r:.4f}; "
               f"g RMS {np.sqrt(np.nanmean(g[vb]**2))*1e3:.4f}e-3 vs gshift "
               f"{np.sqrt(np.nanmean(gs[vb]**2))*1e3:.4f}e-3; "
               f"max |SL| boundary {int(np.nanargmax(np.abs(SL[vb])))}")

    # ---- fig_zdist -------------------------------------------------------------
    real_z, shuf_z = [], []
    for rr in cen.itertuples():
        k = f"{rr.filt}_{rr.det}"
        vb2 = store[f"{k}__valid_b"]
        ssh = store[f"{k}__sigma_sh"]
        ok = vb2 & np.isfinite(store[f"{k}__SL"]) & np.isfinite(ssh) & (ssh > 0)
        if ok.any():
            real_z.extend((store[f"{k}__SL"][ok] / ssh[ok]).tolist())
        SLsh = store[f"{k}__SL_sh"]
        for i in range(SLsh.shape[0]):
            okk = vb2 & np.isfinite(SLsh[i]) & np.isfinite(ssh) & (ssh > 0)
            if okk.any():
                shuf_z.extend((SLsh[i][okk] / ssh[okk]).tolist())
    real_z = np.abs(np.array(real_z))
    shuf_z = np.abs(np.array(shuf_z))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bins = np.linspace(0, 12, 49)
    ax.hist(shuf_z, bins=bins, alpha=0.6, density=True, label="block-shuffle null")
    ax.hist(real_z, bins=bins, alpha=0.6, density=True, label="real")
    ax.axvline(3, color="k", ls="--", lw=1)
    ax.set_xlabel("|SL / sigma_shuffle| per boundary")
    ax.set_ylabel("density")
    ax.set_title(f"pooled boundary significance: 4460 real measurements; "
                 f"|z|>3 real {int((real_z > 3).sum())} vs {np.mean(shuf_z > 3) * len(real_z):.1f} expected")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{W}/fig_zdist.png", dpi=110)
    plt.close(fig)
    num.append(f"fig_zdist: real p50/p95/p99 {np.percentile(real_z, 50):.3f}/"
               f"{np.percentile(real_z, 95):.3f}/{np.percentile(real_z, 99):.3f}; "
               f"shuffle p50/p95/p99 {np.percentile(shuf_z, 50):.3f}/"
               f"{np.percentile(shuf_z, 95):.3f}/{np.percentile(shuf_z, 99):.3f}; "
               f"|z|>3 real {int((real_z > 3).sum())} of {len(real_z)}")

    open(f"{W}/figs_numbers.txt", "w").write("\n".join(num) + "\n")
    for f in ("fig_census.png", "fig_finalist.png", "fig_zdist.png"):
        sz = os.path.getsize(f"{W}/{f}")
        print(f"{f}: {sz} bytes{' OK' if sz <= 150 * 1024 else ' TOO BIG'}", flush=True)
        if sz > 150 * 1024:
            sys.exit(1)
    print("\n".join(num), flush=True)


if __name__ == "__main__":
    main()
