"""T03 (RA 58.663320, Dec -49.382620; detected on 2026-10-11 only): single-epoch class test, supplementary products.
Run AFTER RULES_classification.txt and its amendment exist (the standard verdicts come from cls_classify.py; this script
adds a fine redshift scan and the figures).
  1. chi-square of the best model of each class as a function of redshift (0.2 .. 2.4 in steps of 0.1), with the class
     luminosity ranges of rule R1 and, separately, with the luminosity left free ("shape only");
  2. the same using only the six detections of 2026-10-11 (to show what the non-detection 12 days earlier adds);
  3. figure work/transients2/cls/t03x/T03_chi2_vs_z.png and table T03_chi2_vs_z.csv.
usage: cls_t03.py"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, "code/transients2"); import cls_fit as cf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
COL = {"Ia": "#257de0", "II": "#f47230", "IIn": "#00b894", "SE": "#f2a600", "SLSN": "#ee7fac"}; INK = "#1f2430"; MUTED = "#6b7280"
OUT = "work/transients2/cls/t03x"; ZG = np.round(np.arange(0.2, 2.41, 0.1), 2)
def scan(lc, tag):
    res = cf.fit_object(lc, None, 0.0057, baseline=False, zfree_grid=ZG, do_errors=False, verbose=True)
    t = pd.DataFrame([dict(data=tag, cls=r["cls"], source=r["source"], z=r["z"], chi2=r["chi2"], chi2_shape_only=r["chi2_free"], MB=r["MB"], MB_shape_only=r["MB_free"], t0=r["t0"], ndata=r["ndata"], pars=json.dumps(r["pars"])) for r in res["fits"]])
    return t
if __name__ == "__main__":
    lc = cf.load_lc("work/transients2/cls/T03/lc_T03.csv"); both = scan(lc, "both dates"); det = scan(lc[lc.mjd > 61320], "2026-10-11 only")
    A = pd.concat([both, det], ignore_index=True); A.to_csv(OUT + "/T03_allfits_fine.csv", index=False)
    P = A.groupby(["data", "cls", "z"]).agg(chi2=("chi2", "min"), chi2_shape_only=("chi2_shape_only", "min")).reset_index()
    i = A.groupby(["data", "cls", "z"]).chi2.idxmin(); P = P.merge(A.loc[i, ["data", "cls", "z", "source", "MB", "t0", "pars"]], on=["data", "cls", "z"]); P.to_csv(OUT + "/T03_chi2_vs_z.csv", index=False)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for ax, (tag, col, ttl) in zip(axs, (("both dates", "chi2", "both dates, class luminosity ranges applied (12 points)"), ("both dates", "chi2_shape_only", "both dates, luminosity free (shape only)"), ("2026-10-11 only", "chi2", "2026-10-11 only, luminosity ranges applied (6 points)"))):
        g = P[P.data == tag]
        for c in cf.CLASSES:
            q = g[g.cls == c].sort_values("z")
            if len(q): ax.plot(q.z, q[col].clip(lower=0.3), color=COL[c], lw=2, marker="o", ms=4, label=c)
        m = g[col].min(); ax.axhline(m + 6.2, color=MUTED, lw=0.8, ls="--"); ax.axhline(m + 11.8, color=MUTED, lw=0.8, ls=":")
        ax.text(2.42, m + 6.2, " +6.2", va="center", fontsize=8, color=MUTED); ax.text(2.42, m + 11.8, " +11.8", va="center", fontsize=8, color=MUTED)
        ax.axvspan(0.98, 1.21, color="#e5e7eb", zorder=0); ax.text(1.095, 0.36, "Euclid deep\nphoto-z of the\nneighbouring galaxy", ha="center", va="bottom", fontsize=7.5, color=MUTED)
        for zz in (1.253, 1.321, 1.816): ax.axvline(zz, color=MUTED, lw=0.6, zorder=0)
        ax.set_yscale("log"); ax.set_xlabel("redshift"); ax.set_title(ttl, fontsize=9.5, loc="left", color=INK); ax.grid(True, color="#eef0f3", lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    axs[0].set_ylabel("chi-square of the best model of the class"); axs[0].legend(frameon=False, fontsize=9, ncol=5, loc="upper center")
    fig.suptitle("T03: chi-square against redshift for each supernova class (thin vertical lines: Euclid grism redshift candidates 1.253, 1.321, 1.816)", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(OUT + "/T03_chi2_vs_z.png", dpi=110)
    pd.set_option("display.width", 250); print(P[P.data == "both dates"].pivot(index="z", columns="cls", values="chi2").round(1).to_string())
    print(P[P.data == "both dates"].pivot(index="z", columns="cls", values="MB").round(2).to_string())
