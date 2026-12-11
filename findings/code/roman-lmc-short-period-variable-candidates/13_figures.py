#!/usr/bin/env python
"""Step 13: summary figures (work/lmcvar/fig/*.png)."""
import os, sys, json, glob
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

SEL = os.path.join(V.W, "sel"); PIX = os.path.join(V.W, "pix"); S1 = os.path.join(V.W, "s1"); FIG = os.path.join(V.W, "fig"); os.makedirs(FIG, exist_ok=True)
CLS = ["DSCT", "RRL", "EW", "EA", "ROT/ELL", "UNCL"]
COL = dict(zip(CLS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]))
MRK = dict(zip(CLS, ["o", "D", "s", "^", "v", "P"]))
LAB = {"DSCT": "delta Sct / SX Phe", "RRL": "RR Lyrae", "EW": "contact-like eclipsing (EW)", "EA": "detached-like eclipsing (EA)", "ROT/ELL": "rotational / ellipsoidal (red)", "UNCL": "unclassified"}
INK = "#1f2328"; MUTE = "#6b7280"; GRID = "#e5e7eb"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTE, "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "figure.dpi": 130, "savefig.bbox": "tight"})
ORDER = ["DSCT", "UNCL", "ROT/ELL", "EW", "EA", "RRL"]          # drawing order: most numerous first


def save(fig, name):
    fig.savefig(os.path.join(FIG, name)); plt.close(fig); print("wrote", name)


def legend(ax, **kw):
    h = [plt.Line2D([], [], ls="", marker=MRK[c], color=COL[c], ms=6, label=LAB[c]) for c in CLS]
    ax.legend(handles=h, **kw)


if __name__ == "__main__":
    th = json.load(open(os.path.join(SEL, "thresholds.json")))
    M = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet")); X = pd.read_parquet(os.path.join(SEL, "xmatch_stars.parquet"))
    M = M.merge(X[["det", "sid", "n_cat"]], on=["det", "sid"], how="left"); M["PH"] = M.P_d * 24
    D = pd.read_parquet(os.path.join(SEL, "catalogue_dips.parquet"))

    # 1 period - amplitude
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    for c in ORDER:
        g = M[M.cls == c]; ax.scatter(g.PH, g.p2p, s=5 if len(g) > 3000 else 9, marker=MRK[c], color=COL[c], alpha=0.35 if len(g) > 3000 else 0.6, lw=0, rasterized=True)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("period (hours; orbital period for EW/EA)"); ax.set_ylabel("peak-to-peak amplitude in F146 (fraction of flux)")
    ax.set_title(f"Period and amplitude of the {len(M):,} periodic variables", loc="left", color=INK); legend(ax, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8.5)
    save(fig, "fig1_period_amplitude.png")

    # 2 period - luminosity
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    for c in ORDER:
        g = M[M.cls == c]; ax.scatter(g.PH, g.mag, s=5 if len(g) > 3000 else 9, marker=MRK[c], color=COL[c], alpha=0.35 if len(g) > 3000 else 0.6, lw=0, rasterized=True)
    k = M[M.n_cat > 0]; ax.scatter(k.PH, k.mag, s=26, facecolors="none", edgecolors=INK, lw=0.5, label="in an existing catalogue")
    ax.set_xscale("log"); ax.invert_yaxis(); ax.set_xlabel("period (hours; orbital period for EW/EA)"); ax.set_ylabel("mean F146 (AB mag);  M = F146 - 18.48 at the LMC")
    ax.set_title("Period-luminosity plane", loc="left", color=INK)
    h = [plt.Line2D([], [], ls="", marker=MRK[c], color=COL[c], ms=6, label=LAB[c]) for c in CLS] + [plt.Line2D([], [], ls="", marker="o", mfc="none", mec=INK, ms=7, label="in an existing catalogue")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8.5)
    save(fig, "fig2_period_luminosity.png")

    # 3 CMD
    col = pd.read_parquet(os.path.join(V.W, "colors.parquet"), columns=["det", "sid", "m_f062", "m_f158"])
    st = pd.concat([pd.read_parquet(os.path.join(S1, f"{d}_d1_stars.parquet"), columns=["det", "sid", "mag", "searched"]) for d in V.DETS], ignore_index=True)
    st = st[st.searched].merge(col, on=["det", "sid"], how="left"); st["c"] = st.m_f062 - st.m_f158
    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    ok = np.isfinite(st.c) & (st.c > -2) & (st.c < 2.6)
    ax.hexbin(st.c[ok], st.mag[ok], gridsize=(170, 110), bins="log", cmap="Greys", mincnt=1, lw=0, rasterized=True, vmax=3e4)
    for c in ORDER:
        g = M[M.cls == c]; ax.scatter(g.col, g.mag, s=4 if len(g) > 3000 else 9, marker=MRK[c], color=COL[c], alpha=0.45 if len(g) > 3000 else 0.75, lw=0, rasterized=True)
    ax.set_xlim(-2, 2.6); ax.set_ylim(24, 16); ax.set_xlabel("F062 - F158 (AB mag, program 1006)"); ax.set_ylabel("mean F146 (AB mag)"); ax.grid(False)
    ax.set_title("Colour-magnitude diagram: searched stars (grey, log density) and periodic variables", loc="left", color=INK, fontsize=10); legend(ax, loc="upper right", fontsize=8.5)
    save(fig, "fig3_cmd.png")

    # 4 gallery: four stars per class drawn at random (fixed seed) from magnitude quartiles - not the best cases
    lc = np.load(os.path.join(SEL, "cand_lc.npz")); rng = np.random.default_rng(7)
    fig, axs = plt.subplots(6, 4, figsize=(11, 12.5)); meta = {}
    for i, c in enumerate(CLS):
        g = M[M.cls == c].sort_values("mag").reset_index(drop=True); pick = [g.iloc[rng.integers(q * len(g) // 4, (q + 1) * len(g) // 4)] for q in range(4)]
        for j, r in enumerate(pick):
            ax = axs[i, j]
            if r.det not in meta: m_ = np.load(os.path.join(S1, f"{r.det}_d1_meta.npz")); meta[r.det] = m_["t"][m_["good"]]
            t = meta[r.det]; y = lc[f"{r.det}_{r.sid}"].astype("f8"); ph = (t / r.P_d) % 1.0
            o = np.argsort(ph); yb = pd.Series(y[o]).rolling(25, center=True, min_periods=8).median().values
            ph = ph - ph[o][np.nanargmax(yb)] if c not in ("EW", "EA") else ph - ph[o][np.nanargmin(yb)]; ph = ph % 1.0
            for k in (0, 1): ax.scatter(ph + k, y, s=3, color=COL[c], alpha=0.4, lw=0, rasterized=True)
            bb = np.floor(ph * 20).astype(int); mb_ = np.array([np.nanmedian(y[bb == q]) if (bb == q).sum() > 3 else np.nan for q in range(20)])
            ax.plot(np.r_[(np.arange(20) + 0.5) / 20, 1 + (np.arange(20) + 0.5) / 20], np.r_[mb_, mb_], "-", color=INK, lw=1.0)
            lim = np.nanpercentile(np.abs(y), 99.5) * 1.25; ax.set_ylim(-lim, lim); ax.set_xlim(0, 2)
            ax.set_title(f"{r['name'][6:]}  P={r.P_d * 24:.3f} h  F146={r.mag:.1f}", fontsize=8, color=INK, loc="left")
            ax.tick_params(labelsize=7)
            if j == 0: ax.set_ylabel(LAB[c].split(" (")[0] + "\nflux / mean - 1", fontsize=8)
            if i == 5: ax.set_xlabel("phase", fontsize=8)
    fig.suptitle("Phased date-B light curves: four stars per class drawn at random, one per magnitude quartile (brightest left); line = median in 20 phase bins", y=0.995, fontsize=11, color=INK, x=0.01, ha="left")
    fig.tight_layout(); save(fig, "fig4_gallery.png")

    # 5 artefact frequencies
    h = np.load(os.path.join(SEL, "fhist_nondet.npy")); sp = pd.read_csv(os.path.join(SEL, "spikes.csv")); binw = th["binw"]; f0 = th["f0"]
    fc = f0 + (np.arange(len(h)) + 0.5) * binw
    fig, axs = plt.subplots(2, 1, figsize=(9, 6.2), sharex=True)
    ax = axs[0]; ax.step(fc, h, where="mid", color=MUTE, lw=0.8); fl = np.zeros(len(h), bool); fl[sp.bin.values] = True
    ax.scatter(fc[fl], h[fl], s=9, color="#ec4647", zorder=3, label=f"flagged comb bins ({fl.sum()} of {len(h)})")
    ax.set_yscale("log"); ax.set_ylabel("stars per bin"); ax.set_title("Best frequency of the 1.43 million non-detections (Z < 19): comb at the sub-dither harmonics", loc="left", fontsize=10, color=INK); ax.legend(loc="upper right")
    ax = axs[1]; b = np.floor((M.f.values - f0) / binw).astype(int); hs = np.bincount(b[(b >= 0) & (b < len(h))], minlength=len(h))
    ax.step(fc, np.maximum(hs, 0.5), where="mid", color="#257de0", lw=0.9)
    ax.axvline(38.0, color=INK, lw=0.8, ls="--"); ax.text(39, hs.max() * 0.4, "flagged bins excluded above 38 c/d", fontsize=8, color=INK)
    for k in range(1, 7):
        fk = k * th["fd"]; fk = fk if fk < th["fnyq"] else 2 * th["fnyq"] - fk; ax.axvspan(fk - 1.5 / th["T_B"], fk + 1.5 / th["T_B"], color=GRID, zorder=0)
    ax.set_yscale("log"); ax.set_ylabel("catalogue stars per bin"); ax.set_xlabel("frequency (cycles per day);  grey bands = excluded dither harmonics"); ax.set_title("Detection frequency of the catalogue stars", loc="left", fontsize=10, color=INK)
    save(fig, "fig5_artefact_frequencies.png")

    # 6 completeness from injections
    I = pd.read_parquet(os.path.join(SEL, "inj_sin.parquet")); E = pd.read_parquet(os.path.join(SEL, "inj_ecl.parquet"))
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2)); blues = plt.cm.Blues(np.linspace(0.35, 1, 6))
    ab = np.array([0.002, 0.003, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.05, 0.1, 0.3]); ac = np.sqrt(ab[1:] * ab[:-1])
    mb = [(16, 19), (19, 20), (20, 21), (21, 22), (22, 23), (23, 24)]
    ax = axs[0]
    for (lo, hi), cc in zip(mb, blues):
        g = I[(I.mag > lo) & (I.mag <= hi) & (I.P * 24 > 1)]; y = g.groupby(pd.cut(g.A, ab), observed=False).rec.mean().values
        ax.plot(ac, y, "-o", ms=3.5, lw=1.6, color=cc, label=f"F146 {lo}-{hi}")
    ax.set_xscale("log"); ax.set_ylim(0, 1.03); ax.set_xlabel("injected semi-amplitude (fraction of flux)"); ax.set_ylabel("fraction recovered with the right period")
    ax.set_title("Sinusoids, P = 1-8.5 h", loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, title="magnitude", title_fontsize=8)
    ax = axs[1]; pb = np.array([4 / 60, 0.125, 0.25, 0.4, 0.5, 0.63, 0.75, 1, 1.5, 2, 3, 4, 6, 8.5]); pc = np.sqrt(pb[1:] * pb[:-1])
    for (lo, hi), cc, lab in (((0.005, 0.01), blues[2], "0.5-1%"), ((0.01, 0.02), blues[4], "1-2%"), ((0.02, 0.3), blues[5], "> 2%")):
        g = I[(I.A > lo) & (I.A <= hi) & (I.mag < 22)]; y = g.groupby(pd.cut(g.P * 24, pb), observed=False).rec.mean().values
        ax.plot(pc, y, "-o", ms=3.5, lw=1.6, color=cc, label=lab)
    ax.set_xscale("log"); ax.set_ylim(0, 1.03); ax.set_xlabel("injected period (hours)"); ax.set_title("Sinusoids, F146 < 22: recovery against period", loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, title="semi-amplitude", title_fontsize=8)
    ax = axs[2]; pe = np.array([2, 3, 4, 6, 8, 10, 12, 14, 17, 20]); pce = 0.5 * (pe[1:] + pe[:-1]); Pcol = "P_orb" if "P_orb" in E else "P"
    for (lo, hi), cc, lab in (((0.02, 0.05), blues[1], "2-5%"), ((0.05, 0.1), blues[3], "5-10%"), ((0.1, 0.6), blues[5], "> 10%")):
        dcol = "depth" if "depth" in E else "A"; g = E[(E[dcol] > lo) & (E[dcol] <= hi)]; y = g.groupby(pd.cut(g[Pcol] * 24, pe), observed=False).rec.mean().values
        ax.plot(pce, y, "-o", ms=3.5, lw=1.6, color=cc, label=lab)
    ax.set_ylim(0, 1.03); ax.set_xlabel("injected orbital period (hours)"); ax.set_title("Eclipsing light curves in the periodic search", loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, title="primary depth", title_fontsize=8)
    save(fig, "fig6_completeness.png")

    # 7 date-A confirmation
    Cn = pd.read_parquet(os.path.join(SEL, "cand_periodic.parquet")); Cn = Cn[~Cn["copy"] & Cn.A_meas]
    x = Cn.Z * (216 / 646) / 1.3 ** 2; xb = np.array([1, 2, 3, 5, 8, 12, 20, 30, 50, 100, 300, 3000]); xc = np.sqrt(xb[1:] * xb[:-1])
    g = Cn.groupby(pd.cut(x, xb), observed=False)
    fig, ax = plt.subplots(figsize=(7, 4.4))
    ax.plot(xc, g.A_conf.mean().values, "-o", color="#257de0", lw=1.8, ms=4, label="real: same period on date A")
    ax.plot(xc, g.A_conf_ctl.mean().values, "-s", color=MUTE, lw=1.8, ms=4, label="control: mismatched frequency")
    ax.set_xscale("log"); ax.set_ylim(0, 1.03); ax.set_xlabel("date-A statistic expected from the date-B signal (Z_B x 216/646 / 1.3^2; threshold 6.1)"); ax.set_ylabel("fraction passing the date-A test")
    ax.set_title(f"Date-A confirmation of {len(Cn):,} measurable survivors", loc="left", fontsize=10, color=INK); ax.legend(loc="center right")
    save(fig, "fig7_dateA_confirmation.png")

    # 8 incidence against colour
    st["cat"] = False; key = set(zip(M.det, M.sid)); st["cat"] = [(d, s) in key for d, s in zip(st.det, st.sid)]
    cb = np.arange(-1.6, 1.61, 0.1); cc_ = 0.5 * (cb[1:] + cb[:-1]); fig, ax = plt.subplots(figsize=(7.4, 4.6)); seq = plt.cm.Blues(np.linspace(0.35, 1, 5))
    for (lo, hi), c_ in zip(((19, 20), (20, 20.5), (20.5, 21), (21, 22), (22, 23)), seq):
        g = st[(st.mag > lo) & (st.mag <= hi) & np.isfinite(st.c)]; gb = g.groupby(pd.cut(g.c, cb), observed=False).cat.agg(["mean", "size"])
        y = np.where(gb["size"].values >= 150, gb["mean"].values, np.nan); ax.plot(cc_, y, "-", lw=1.7, color=c_, label=f"F146 {lo}-{hi}")
    ax.set_yscale("log"); ax.set_xlabel("F062 - F158 (AB mag)"); ax.set_ylabel("fraction of searched stars in the periodic catalogue")
    ax.set_title("Incidence of detected periodic variables against colour", loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, title="magnitude", title_fontsize=8)
    save(fig, "fig8_incidence_colour.png")

    # 9 pixel verification
    pf = os.path.join(PIX, "verify_final.csv")
    if os.path.exists(pf):
        R = pd.read_csv(pf).merge(M[["det", "sid", "cls"]], on=["det", "sid"])
        R["res"] = np.where(~R.var_ok, "not reproduced", np.where(R.loc_final == "on_target", "reproduced, centred on the star", np.where(R.loc_final == "off_target", "reproduced, centred elsewhere", "reproduced, position inconclusive")))
        cats = ["reproduced, centred on the star", "reproduced, centred elsewhere", "not reproduced"]; cols = ["#257de0", "#f2a600", "#ec4647"]
        T = R.groupby(["cls", "res"]).size().unstack(fill_value=0).reindex(index=CLS, columns=cats, fill_value=0)
        fig, ax = plt.subplots(figsize=(8, 4.2)); left = np.zeros(len(T))
        for c_, k in zip(cols, cats):
            v = T[k].values / T.sum(1).values; ax.barh(np.arange(len(T)), v, left=left, color=c_, edgecolor="white", lw=1.5, height=0.62, label=k); left += v
        for i, (c, n) in enumerate(zip(T.index, T.sum(1).values)): ax.text(1.01, i, f"n = {n}", va="center", fontsize=8.5, color=INK)
        ax.set_yticks(np.arange(len(T))); ax.set_yticklabels([LAB[c].split(" (")[0] for c in T.index]); ax.invert_yaxis(); ax.set_xlim(0, 1.0); ax.grid(axis="y", visible=False)
        ax.set_xlabel("fraction of catalogue stars in the downloaded pixel strips"); ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.18), ncol=3, fontsize=8.5)
        ax.set_title(f"Pixel-level verification of {int(T.values.sum())} catalogue stars in eleven strips (7 highlighted stars included)", loc="left", fontsize=10, color=INK)
        save(fig, "fig9_pixel_verification.png")
