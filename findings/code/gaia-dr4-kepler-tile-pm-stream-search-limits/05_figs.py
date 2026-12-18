import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"
FIG = os.path.join(OUT, "figs")
os.makedirs(FIG, exist_ok=True)


def main():
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    G = pd.read_parquet(os.path.join(OUT, "sample.parquet"),
                        columns=["ra", "dec", "pmra", "pmdec", "phot_g_mean_mag"])
    x, y = K.tangent(G["ra"].values, G["dec"].values, ra0, dec0)
    qc = pd.read_csv(os.path.join(OUT, "peaks_qc.csv")) if os.path.exists(os.path.join(OUT, "peaks_qc.csv")) else pd.DataFrame()
    sup = pd.read_csv(os.path.join(OUT, "peaks_suppressed.csv")) if os.path.exists(os.path.join(OUT, "peaks_suppressed.csv")) else pd.DataFrame()

    # Fig1 sky map
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    H, xe, ye = np.histogram2d(x, y, bins=[160, 160], range=[[-9, 9], [-9, 9]])
    ax.imshow(np.log10(H.T + 1), origin="lower", extent=[-9, 9, -9, 9], cmap="viridis", aspect="equal")
    if len(sup):
        for _, r in sup.head(12).iterrows():
            col = "red" if float(r["S"]) >= 8 else "orange"
            lw = 2.2 if float(r["S"]) >= 8 else 1.0
            e1x, e1y = K.unrotate(np.array([-float(r["L_deg"]) / 2]), np.array([0.0]), float(r["theta_deg"]))
            e2x, e2y = K.unrotate(np.array([float(r["L_deg"]) / 2]), np.array([0.0]), float(r["theta_deg"]))
            ax.plot([float(r["centre_x"]) + float(e1x[0]), float(r["centre_x"]) + float(e2x[0])],
                    [float(r["centre_y"]) + float(e1y[0]), float(r["centre_y"]) + float(e2y[0])],
                    color=col, lw=lw, alpha=0.9)
            ax.plot(float(r["centre_x"]), float(r["centre_y"]), marker="x", color=col, ms=7, mew=1.5)
    if len(qc):
        for _, r in qc.head(3).iterrows():
            fn = os.path.join(OUT, "peak_members", "peak_%03d.csv" % int(r["peak_rank"]))
            if os.path.exists(fn):
                m = pd.read_csv(fn)
                mx, my = K.tangent(m["ra"].values, m["dec"].values, ra0, dec0)
                ax.scatter(mx, my, s=10, color="white", edgecolors="red", linewidths=0.6, zorder=5)
    ax.set_xlabel("Tangent x = (RA-RA0) cos Dec0 (deg)")
    ax.set_ylabel("Tangent y = Dec-Dec0 (deg)")
    ax.set_title("Kepler tile Gaia DR4 sample density and top PM-stream strips\n(log counts per 0.11 deg bin; red = S>=8, orange = weaker peaks)")
    fig.tight_layout()
    p1 = os.path.join(FIG, "fig1_sky_map.png")
    fig.savefig(p1, dpi=130)
    plt.close(fig)

    # Fig2 real vs control maxima
    modes = ["real"] + ["shuffle%d" % k for k in range(5)]
    rows = []
    for mode in modes:
        fn = os.path.join(OUT, "config_maxima_%s.csv" % mode)
        if os.path.exists(fn):
            d = pd.read_csv(fn)
            for (L, W), g in d.groupby(["L_deg", "W_deg"]):
                rows.append(dict(mode=mode, L=L, W=W, Smax=float(g["S"].max())))
    R = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    if len(R):
        labels = ["L%.0f W%.1f" % (a, b) for a, b in sorted(R[["L", "W"]].drop_duplicates().itertuples(index=False, name=None))]
        xs = np.arange(len(labels))
        width = 0.11
        for i, mode in enumerate(modes):
            vals = []
            for lab in labels:
                L = float(lab.split()[0][1:])
                W = float(lab.split()[1][1:])
                sel = R[(R["mode"] == mode) & (R["L"] == L) & (R["W"] == W)]
                vals.append(float(sel["Smax"].iloc[0]) if len(sel) else np.nan)
            ax.bar(xs + (i - 2.5) * width, vals, width=width,
                   label=mode, color="black" if mode == "real" else None)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels)
        ax.axhline(8.0, color="red", ls="--", lw=1.2, label="candidate gate S=8")
    ax.set_ylabel("Maximum strip score S over all windows in configuration")
    ax.set_xlabel("Strip configuration (length deg x width deg)")
    ax.set_title("Real vs PM-shuffled control maxima (identical search)")
    ax.legend(fontsize=8, ncol=3)
    fig.tight_layout()
    p2 = os.path.join(FIG, "fig2_real_vs_controls.png")
    fig.savefig(p2, dpi=130)
    plt.close(fig)

    # Fig3 PM plane of top peak + injection recovery panel
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.4))
    ax = axes[0]
    pmr = G["pmra"].values
    pmd = G["pmdec"].values
    Hb, xe, ye = np.histogram2d(pmr, pmd, bins=[120, 120], range=[[-50, 50], [-50, 50]])
    ax.imshow(np.log10(Hb.T + 1), origin="lower", extent=[-50, 50, -50, 50], cmap="viridis", aspect="auto")
    if len(qc):
        r0 = qc.sort_values("S", ascending=False).iloc[0]
        fn = os.path.join(OUT, "peak_members", "peak_%03d.csv" % int(r0["peak_rank"]))
        if os.path.exists(fn):
            m = pd.read_csv(fn)
            ax.scatter(m["pmra"], m["pmdec"], s=22, color="red", edgecolors="white", linewidths=0.5, zorder=5)
            from matplotlib.patches import Rectangle
            ax.add_patch(Rectangle((float(r0["pmra_c"]) - 2, float(r0["pmdec_c"]) - 2), 4, 4,
                                   fill=False, edgecolor="red", lw=1.6))
        ax.set_title("Top peak members in PM plane\n(red box = search PM bin)")
    ax.set_xlabel("pmra (mas/yr)")
    ax.set_ylabel("pmdec (mas/yr)")
    ax = axes[1]
    rpath = os.path.join(OUT, "injection_recovery.csv")
    if os.path.exists(rpath):
        rec = pd.read_csv(rpath)
        g = rec.groupby("N_inj")["recovered"].agg(["sum", "count", "mean"]).reset_index()
        ax.bar([str(int(v)) for v in g["N_inj"]], g["mean"], color="#257de0")
        for xi, (_, row) in enumerate(g.iterrows()):
            ax.text(xi, float(row["mean"]) + 0.03, "%d/%d" % (int(row["sum"]), int(row["count"])),
                    ha="center", fontsize=10)
        ax.set_ylim(0, 1.12)
        ax.set_title("Synthetic stream recovery (L=3 deg)")
        ax.set_xlabel("Injected members N_inj")
        ax.set_ylabel("Fraction recovered at S>=8")
    else:
        ax.text(0.5, 0.5, "no injection recovery\nfile", ha="center", va="center")
        ax.set_title("Injections")
    fig.tight_layout()
    p3 = os.path.join(FIG, "fig3_pmplane_injections.png")
    fig.savefig(p3, dpi=130)
    plt.close(fig)

    for p in (p1, p2, p3):
        print(p, os.path.getsize(p), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
