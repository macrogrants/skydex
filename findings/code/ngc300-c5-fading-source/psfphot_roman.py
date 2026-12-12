"""PSF photometry on native Roman L2 cal exposures: empirical ePSF per exposure (from bright isolated stars on that detector),
simultaneous fit of target + neighbours around a sky position; target position forced from HST (Gaia-aligned)."""
import os
import sys, glob, json, numpy as np, warnings, roman_datamodels as rdm
warnings.filterwarnings("ignore")
from astropy.table import Table
from astropy.stats import sigma_clipped_stats
from astropy.nddata import NDData
from photutils.detection import DAOStarFinder
from photutils.psf import extract_stars, EPSFBuilder, PSFPhotometry, SourceGrouper
from photutils.background import LocalBackground, MMMBackground
name, ra, dec = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); bands = sys.argv[4].split(",") if len(sys.argv) > 4 else ["f062", "f158", "f184"]
cache = {}
def epsf_for(fn, d, dq):
    if fn in cache: return cache[fn]
    good = (dq & 0b11) == 0; dd = np.where(good, d, np.nan)
    c = dd[1024:3072, 1024:3072]; _, med, std = sigma_clipped_stats(c[np.isfinite(c)])
    s = DAOStarFinder(fwhm=1.5, threshold=40*std, peakmax=np.nanpercentile(c, 99.99))(np.nan_to_num(c-med))
    s = s[(s["sharpness"] > 0.3) & (s["sharpness"] < 1.0)]
    xy = np.c_[s["xcentroid"], s["ycentroid"]]; from scipy.spatial import cKDTree
    dnn, _ = cKDTree(xy).query(xy, k=2); s = s[dnn[:, 1] > 8]; s.sort("flux"); s = s[::-1][:150]
    t = Table(); t["x"], t["y"] = s["xcentroid"], s["ycentroid"]
    st = extract_stars(NDData(np.nan_to_num(c-med)), t, size=21)
    e, _ = EPSFBuilder(oversampling=4, maxiters=8, progress_bar=False)(st); cache[fn] = e; return e
rows = []
for b in bands:
    for fn in sorted(glob.glob(f"dl_roman/*_{b}_cal.asdf")):
        try: dm = rdm.open(fn); w = dm.meta.wcs
        except Exception: continue
        x0, y0 = [float(v) for v in w.world_to_pixel_values(ra, dec)]
        if not (30 < x0 < 4058 and 30 < y0 < 4058): continue
        d = np.asarray(dm.data, float); dq = np.asarray(dm.dq); err = np.asarray(dm.err, float); pa = float(dm.meta.photometry.pixel_area)
        e = epsf_for(fn, d, dq)
        r = 20; xs, ys = int(x0)-r, int(y0)-r; sub = d[ys:ys+2*r+1, xs:xs+2*r+1]; msk = (dq[ys:ys+2*r+1, xs:xs+2*r+1] & 0b11) != 0
        _, med, std = sigma_clipped_stats(sub[~msk])
        det = DAOStarFinder(fwhm=1.5, threshold=4*std)(np.where(msk, med, sub)-med)
        xy = [] if det is None else [(float(a)+xs, float(b_)+ys) for a, b_ in zip(det["xcentroid"], det["ycentroid"])]
        # remove detections within 1.2 px of target; force target at HST position
        xy = [p for p in xy if np.hypot(p[0]-x0, p[1]-y0) > 1.2] + [(x0, y0)]
        init = Table(); init["x"] = [p[0] for p in xy]; init["y"] = [p[1] for p in xy]
        big = np.ones_like(d, bool); big[ys:ys+2*r+1, xs:xs+2*r+1] = msk
        ph = PSFPhotometry(e, fit_shape=(5, 5), grouper=SourceGrouper(min_separation=4), localbkg_estimator=LocalBackground(5, 9, MMMBackground()), aperture_radius=2, xy_bounds=(0.3, 0.3))
        try: t = ph(d, error=err, mask=big, init_params=init)
        except Exception as ex: print(fn, "fit err", ex); continue
        i = len(t)-1  # forced target is last in init
        fl, fe = float(t["flux_fit"][i])*pa*1e6, float(t["flux_err"][i])*pa*1e6  # Jy
        mag = float(-2.5*np.log10(fl/3631)) if fl > 0 else None; lim = float(-2.5*np.log10(3*fe/3631))
        rows.append(dict(file=fn.split("/")[-1][:40], band=b.upper(), flux_uJy=fl*1e6, err_uJy=fe*1e6, snr=fl/fe, mag=mag, lim3=lim, nfit=len(t)))
        print(b.upper(), fn.split("/")[-1][20:38], f"flux={fl*1e6:.3f}±{fe*1e6:.3f} µJy S/N={fl/fe:.1f}", "mag", None if mag is None else round(mag, 2), "3σlim", round(lim, 2), "nfit", len(t))
json.dump(rows, open(f"psf_roman_{name}.json", "w"), indent=1)
for b in sorted(set(r["band"] for r in rows)):
    rr = [r for r in rows if r["band"] == b]; f = np.array([r["flux_uJy"] for r in rr]); e = np.array([r["err_uJy"] for r in rr])
    wm = np.sum(f/e**2)/np.sum(1/e**2); we = 1/np.sqrt(np.sum(1/e**2)); sc = np.std(f)/np.sqrt(len(f))
    print(f"{b}: weighted mean {wm:.3f} ± {we:.3f} µJy (scatter-based ± {sc:.3f}), n={len(f)} -> S/N {wm/max(we,sc):.1f}; 3σ upper limit AB {-2.5*np.log10(max(wm,0)+3*max(we,sc))+23.9:.2f}")
