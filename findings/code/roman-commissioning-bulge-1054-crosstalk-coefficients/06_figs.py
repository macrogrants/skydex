"""muse_bulgecrosstalk 06_figs: three figures (PNG, <=150 KB each target).
fig_pair_matrix: same-kind coefficient matrix ca x cv (pooled).
fig_real_vs_control: real vs shifted-control coefficients per pair; distance summary.
fig_detector_planted: per-detector coefficients and planted recovery."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_bulgecrosstalk"
os.makedirs(W, exist_ok=True)


def main():
    P = pd.read_csv(f"{W}/pair_summary.csv")
    SEC = pd.read_csv(f"{W}/secondary_summary.csv")
    PL = pd.read_csv(f"{W}/planted.csv")
    pp = P[(P.n_kept >= 200) & np.isfinite(P.c) & np.isfinite(P.c_ctrl)].copy()

    # --- fig 1: pair matrix (same kind) ---
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    M = np.full((32, 32), np.nan); SE = np.full((32, 32), np.nan)
    sub = P[P.kind == "same"]
    for r in sub.itertuples():
        if np.isfinite(r.c):
            M[int(r.ca), int(r.cv)] = r.c; SE[int(r.ca), int(r.cv)] = r.se
    vmax = float(np.nanpercentile(np.abs(M), 99)) if np.isfinite(M).any() else 1e-4
    vmax = max(vmax, 1e-6)
    im = ax.imshow(np.ma.masked_invalid(M), cmap="RdBu_r", vmin=-vmax, vmax=vmax, origin="upper")
    ax.set_xlabel("victim channel cv"); ax.set_ylabel("aggressor channel ca")
    nd = int((P.detected == True).sum())
    ax.set_title(f"Program 1054 F146 crosstalk coefficients, same mapping\npaired-difference estimator; detected pairs (all kinds) = {nd}")
    cb = fig.colorbar(im, ax=ax, shrink=0.85); cb.set_label("coefficient c (dimensionless)")
    for r in P[P.detected == True].itertuples():
        if r.kind == "same":
            ax.plot(int(r.cv), int(r.ca), "k*", ms=9)
    fig.tight_layout(); fig.savefig(f"{W}/fig_pair_matrix.png", dpi=110); plt.close(fig)

    # --- fig 2: real vs control + distance ---
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.2), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    if len(pp):
        lim = float(np.nanpercentile(np.abs(pp[["c", "c_ctrl"]].to_numpy()), 99.5)) or 1e-4
        ax.scatter(pp.c_ctrl, pp.c, s=6, alpha=0.55, c="#2471a3")
        dpts = pp[pp.detected == True]
        if len(dpts):
            ax.scatter(dpts.c_ctrl, dpts.c, s=55, marker="*", c="#c0392b", edgecolor="k", label="detected")
        ax.plot([-lim, lim], [-lim, lim], "k--", lw=0.8)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    ax.set_xlabel("shifted-control coefficient"); ax.set_ylabel("real coefficient c")
    ax.set_title("A. Per-pair c: real vs shifted control")
    if len(pp):
        ax.legend(fontsize=8)
    ax = axes[1]
    dg = SEC[SEC.group.str.startswith("dist=")].copy()
    if len(dg):
        x = np.arange(len(dg))
        ax.errorbar(x, dg.c, yerr=dg.se, fmt="o-", color="#2471a3", ms=4, lw=1)
        ax.axhline(0, color="k", lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels([g.replace("dist=", "") for g in dg.group], fontsize=8)
    ax.set_xlabel("channel distance |cv-ca| bin"); ax.set_ylabel("pooled coefficient c")
    ax.set_title("B. Coefficient by channel distance")
    fig.tight_layout(); fig.savefig(f"{W}/fig_real_vs_control.png", dpi=110); plt.close(fig)

    # --- fig 3: detector + planted ---
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.2), gridspec_kw={"width_ratios": [1.5, 1]})
    ax = axes[0]
    dd = SEC[SEC.group.str.startswith("det=")].copy()
    if len(dd):
        x = np.arange(len(dd))
        ax.errorbar(x, dd.c, yerr=2 * dd.se, fmt="o", color="#2471a3", ms=4)
        ax.axhline(0, color="k", lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels([g.replace("det=", "") for g in dd.group], fontsize=7, rotation=90)
    ax.set_ylabel("pooled coefficient c (±2 SE)")
    ax.set_title("A. Coefficient per detector (all channel pairs)")
    ax = axes[1]
    if "case" in PL and len(PL):
        PL = PL.dropna(subset=["case"])
        diff = PL[PL["case"].astype(str).str.contains("_diff_vs_null")].copy()
        if len(diff):
            x = np.arange(len(diff)); w = 0.35
            ax.bar(x - w / 2, diff.c_true, w, label="planted true", color="#7fb3d5")
            ax.bar(x + w / 2, diff.c_fit, w, yerr=diff.se_fit, label="recovered (diff.)", color="#2471a3", error_kw=dict(lw=0.8))
            ax.set_xticks(x); ax.set_xticklabels([str(c).replace("_diff_vs_null", "") for c in diff["case"]], fontsize=8)
            ax.legend(fontsize=8)
        else:
            ax.text(0.5, 0.5, "planted file has no diff rows", ha="center")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_ylabel("coefficient"); ax.set_title("B. Planted recovery")
    fig.tight_layout(); fig.savefig(f"{W}/fig_detector_planted.png", dpi=110); plt.close(fig)

    for f in ("fig_pair_matrix.png", "fig_real_vs_control.png", "fig_detector_planted.png"):
        p = f"{W}/{f}"
        print(f, os.path.getsize(p))


if __name__ == "__main__":
    main()
