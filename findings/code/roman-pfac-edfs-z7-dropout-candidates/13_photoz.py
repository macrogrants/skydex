"""Photometric redshifts and stellar alternatives for stage-B sources (photoz.fit), Roman bands plus external bands where given.
Input: a stage-B table (08_select.py output rows with f_<filter>, e_<filter>: r = 0.2 arcsec fluxes corrected for encircled energy, nJy)
and optionally an external-photometry table with columns cid, band (file stem of the filter curve in work/highz/ext/filters, e.g.
Euclid_VIS.vis), flux, err (nJy).  Non-detections enter as measured flux and error (no upper-limit substitution).
Grades (rules file, stage C5):  A: P(z >= 6) >= 0.95, chi2(z < 5) - chi2(z >= 6) >= 9 and (chi2(best dwarf) - chi2(z >= 6) >= 9 or resolved)
                                B: P(z >= 6) >= 0.80 and both differences >= 4;  otherwise 'none'.
P(z) uses a flat prior in redshift and no luminosity prior.
usage: 13_photoz.py <stage-B csv> <out prefix> [external csv]
output: <out>_photoz.csv ; <out>_sed_<cid>.png for every row"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "code/highz"); import photoz, sedlib
T = pd.read_csv(sys.argv[1], dtype={"prog": str}); outp = sys.argv[2]
X = pd.read_csv(sys.argv[3]) if len(sys.argv) > 3 else pd.DataFrame(columns=["cid", "band", "flux", "err"])
RF = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]; rows = []
for t in T.itertuples():
    filters = []; fl = []; er = []
    for f in RF:
        v = getattr(t, "f_" + f, np.nan)
        if np.isfinite(v): filters.append("Roman_WFI." + f.upper()); fl.append(v); er.append(getattr(t, "e_" + f))
    nrom = len(filters)
    for x in X[X.cid == t.cid].itertuples():
        if np.isfinite(x.flux) and np.isfinite(x.err) and x.err > 0: filters.append(x.band); fl.append(x.flux); er.append(x.err)
    r = photoz.fit(filters, fl, er); resolved = bool(getattr(t, "resolved", False))
    d_lo = r["chi2_lo"] - r["chi2_hi"]; d_dw = r["chi2_dwarf"] - r["chi2_hi"]; d_st = r["chi2_star"] - r["chi2_hi"]
    grade = "A" if (r["p_z_gt6"] >= 0.95 and d_lo >= 9 and (d_dw >= 9 or resolved)) else ("B" if (r["p_z_gt6"] >= 0.80 and d_lo >= 4 and (d_dw >= 4 or resolved)) else "none")
    rows.append(dict(cid=t.cid, n_roman=nrom, n_ext=len(filters) - nrom, z_best=r["z_best"], z16=r["z16"], z84=r["z84"], p_z_ge6=round(r["p_z_gt6"], 4), p_z_ge6p5=round(r["p_z_gt6p5"], 4),
                     z_hi=r["z_hi"], chi2_hi=round(r["chi2_hi"], 2), z_lo=r["z_lo"], chi2_lo=round(r["chi2_lo"], 2), dchi2_lowz=round(d_lo, 2),
                     z_qso=r["z_qso"], chi2_qso=round(r["chi2_qso"], 2), dwarf_best=r["dwarf_best"], chi2_dwarf=round(r["chi2_dwarf"], 2), dchi2_dwarf=round(d_dw, 2),
                     star_best=r["star_best"], chi2_star=round(r["chi2_star"], 2), dchi2_star=round(d_st, 2), resolved=resolved, grade=grade))
    piv = np.array([sedlib.pivot(f) for f in filters]) / 1e4; fl = np.array(fl); er = np.array(er)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    ax[0].errorbar(piv, fl, er, fmt="o", color="k", ms=4, label="measured (1 sigma)")
    ax[0].plot(piv, r["model_hi"], "s", mfc="none", color="tab:blue", label="galaxy z=%.2f (chi2 %.1f)" % (r["z_hi"], r["chi2_hi"]))
    ax[0].plot(piv, r["model_lo"], "^", mfc="none", color="tab:red", label="galaxy z=%.2f (chi2 %.1f)" % (r["z_lo"], r["chi2_lo"]))
    ax[0].plot(piv, r["model_star"], "x", color="tab:green", label="%s (chi2 %.1f)" % (r["star_best"][:22], r["chi2_star"]))
    ax[0].axhline(0, color="gray", lw=0.5); ax[0].set_xlabel("pivot wavelength (micron)"); ax[0].set_ylabel("flux (nJy)"); ax[0].legend(fontsize=6); ax[0].set_title(t.cid, fontsize=8)
    ax[1].plot(r["zgrid"], r["chi2_z"], color="k", label="galaxy templates"); ax[1].plot(r["zgrid"], r["chi2_qso_z"], color="tab:purple", lw=0.8, label="quasar composite")
    ax[1].axhline(r["chi2_dwarf"], color="tab:green", ls="--", lw=0.8, label="best dwarf"); ax[1].set_ylim(0, min(max(r["chi2_z"].max(), 10), r["chi2_z"].min() + 80))
    ax[1].set_xlabel("redshift"); ax[1].set_ylabel("chi-square"); ax[1].legend(fontsize=6)
    fig.tight_layout(); fig.savefig("%s_sed_%s.png" % (outp, t.cid), dpi=100); plt.close(fig)
R = pd.DataFrame(rows); R.to_csv(outp + "_photoz.csv", index=False)
print(R.to_string(index=False) if len(R) <= 80 else R.grade.value_counts().to_dict())
