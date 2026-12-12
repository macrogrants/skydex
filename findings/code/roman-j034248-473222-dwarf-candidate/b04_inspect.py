"""Channel B rule B7: inspection sheet for each red-giant overdensity: star map, CMD inside the aperture against an
annulus, the Roman coadd pixels in F158 and F062, and the Legacy Surveys DR10 image; plus aperture counts and a binomial
significance against the annulus.  usage: b04_inspect.py [halo|all|<n first rows>] [<label> <dm_faint>]   (label and faint limit as given to b03_density.py)
outputs: work/dwarfgal/n300/sheets/OD<k>.png, overdensity_measure.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, numpy as np, pandas as pd, importlib
from scipy import stats
sys.path.insert(0, "code/dwarfgal"); import dwlib; b03 = importlib.import_module("b03_density"); a06 = importlib.import_module("a06_measure")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = "work/dwarfgal/n300"; P = b03.P
if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "halo"; R = pd.read_csv(O + "/overdensities%s.csv" % b03.SUF).reset_index(drop=True); R["od"] = ["OD%s%02d" % (b03.SUF.strip("_")[:1].upper(), i) for i in range(len(R))]
    if which == "halo": S = R[R.region == "halo"]
    elif which == "all": S = R
    else: S = R.iloc[:int(which)]
    M = pd.read_parquet(O + "/merged.parquet"); rgb, cst, cex = b03.select(M); os.makedirs(O + "/sheets", exist_ok=True); rows = []
    star = (M.sep_062 < 0.1) & (M.is_extended_158 == False) & (M.conc > P["conc_lo"]) & (M.conc < P["conc_hi"]) & (M.fluxfrac_radius_50_158 < P["ffr50_max"])
    for r in S.itertuples():
        d = np.hypot(M.x - r.x, M.y - r.y); rap = 1.5 * r.kernel; rin, rout = 3 * r.kernel, 6 * r.kernel; ins = d < rap; ann = (d > rin) & (d < rout); fa = rap ** 2 / (rout ** 2 - rin ** 2)
        n_in, n_ann = int((ins & rgb).sum()), int((ann & rgb).sum()); exp = n_ann * fa; p = float(stats.poisson.sf(n_in - 1, exp)) if exp > 0 else np.nan
        rows.append(dict(od=r.od, ra=r.ra, dec=r.dec, region=r.region, rell_arcmin=r.rell_arcmin, z=r.z, kernel=r.kernel, p_global=r.p_global, aperture_arcsec=rap, n_rgb_in=n_in, n_rgb_expected=round(exp, 2), poisson_p_local=p,
                         n_ctrl_star_in=int((ins & cst).sum()), n_ctrl_star_exp=round(int((ann & cst).sum()) * fa, 2), n_ext_in=int((ins & cex).sum()), n_ext_exp=round(int((ann & cex).sum()) * fa, 2), z_ctrl_star=r.z_ctrl_star, z_ctrl_ext=r.z_ctrl_ext))
        fig, ax = plt.subplots(1, 6, figsize=(30, 5.4)); w = 150
        m = (np.abs(M.x - r.x) < w) & (np.abs(M.y - r.y) < w)
        ax[0].plot(-(M.x[m & star & ~rgb] - r.x), M.y[m & star & ~rgb] - r.y, ".", ms=2, color="0.7"); ax[0].plot(-(M.x[m & rgb] - r.x), M.y[m & rgb] - r.y, "r.", ms=4)
        for rr, ls in ((rap, "-"), (rin, ":"), (rout, ":")): ax[0].add_patch(plt.Circle((0, 0), rr, fill=False, ls=ls, color="b"))
        ax[0].set_xlim(-w, w); ax[0].set_ylim(-w, w); ax[0].set_aspect("equal"); ax[0].set_title("red: red-giant box; grey: other point sources (E left)", fontsize=9)
        ax[1].plot(-(M.x[m & cex] - r.x), M.y[m & cex] - r.y, ".", ms=3, color="g"); ax[1].add_patch(plt.Circle((0, 0), rap, fill=False, color="b")); ax[1].set_xlim(-w, w); ax[1].set_ylim(-w, w); ax[1].set_aspect("equal"); ax[1].set_title("extended sources, same magnitude range", fontsize=9)
        c = M.m062 - M.m158
        ax[2].plot(c[ann & star], M.m158[ann & star], ".", ms=2, color="0.75", label="annulus (%.0fx area)" % (1 / fa)); ax[2].plot(c[ins & star], M.m158[ins & star], "k.", ms=6, label="aperture r=%.0f\"" % rap)
        mm = np.linspace(P["trgb"] + P["dm_bright"], P["trgb"] + P["dm_faint"], 30); rd = np.interp(mm - P["trgb"], P["ridge_dm"], P["ridge_col"]); ax[2].plot(rd - P["blue_w"], mm, "r-", lw=0.8); ax[2].plot(rd + P["red_w"], mm, "r-", lw=0.8)
        ax[2].set_xlim(-0.5, 3); ax[2].set_ylim(27, 20); ax[2].set_xlabel("F062 - F158"); ax[2].set_ylabel("F158"); ax[2].legend(fontsize=7); ax[2].set_title("point sources: in %d, expected %.1f (red-giant box)" % (n_in, exp), fontsize=9)
        half = max(30.0, 2.5 * r.kernel)
        for a, (vis, f) in zip(ax[3:5], (("03038001001001", "F158"), ("03038001003001", "F062"))):
            try:
                im, cell, xy = dwlib.coadd_cutout(1089, vis, r.ra, r.dec, half)
                if im is not None:
                    im = dwlib.block(im, 2); s, lo, hi = a06.stretch(im, -2, 40); a.imshow(s, origin="lower", cmap="gray", vmin=lo, vmax=hi, extent=(half, -half, -half, half)); a.add_patch(plt.Circle((0, 0), rap, fill=False, color="c", lw=0.6))
            except Exception as e: a.text(0.1, 0.5, "cutout failed: %r" % e, transform=a.transAxes, fontsize=6)
            a.set_title("Roman %s coadd, %.0f\" box" % (f, 2 * half), fontsize=9)
        ls = a06.legacy_jpg(r.ra, r.dec, half)
        if ls is not None: ax[5].imshow(ls, extent=(half, -half, -half, half)); ax[5].set_title("Legacy Surveys DR10 grz", fontsize=9)
        else: ax[5].set_title("Legacy DR10 not fetched", fontsize=9)
        fig.suptitle("%s  %.5f %+.5f  %s  R_ell %.1f'  z_s %.2f (kernel %.0f\")  global p %.3f" % (r.od, r.ra, r.dec, r.region, r.rell_arcmin, r.z, r.kernel, r.p_global), fontsize=11)
        plt.tight_layout(); plt.savefig("%s/sheets/%s.png" % (O, r.od), dpi=55); plt.close(fig)
    T = pd.DataFrame(rows); T.to_csv(O + "/overdensity_measure%s.csv" % b03.SUF, index=False); print(T.to_string(index=False))
