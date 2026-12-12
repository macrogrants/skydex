"""Point-source excess test for N1433_r_0392 (rule S9): local maxima of the 0.2 arcsec aperture image on the mean of the two
epochs, counted inside 1 Re and 2 Re against the 5-13 Re field, with artificial-star completeness inside 2 Re and the
numbers of red giants expected at 9.04, 18.63 and 50 Mpc (NGC 300 luminosity function of this release shifted in distance,
normalised with the fuel-consumption scale of b05_lum_scale.py, which is uncertain by a factor 1.6).
usage: s05_points.py     output: work/dwarfgal/sbf/points_<filt>.csv, points_summary.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, glob, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
from scipy.stats import poisson
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); from s01_sbf import PIX, UJY, RAP, apimage, apcorr
O = "work/dwarfgal/sbf"; RE = 4.27; L = []; AB = lambda f: -2.5 * np.log10(np.maximum(f, 1e-9) / 3631e6); FL = lambda m: 3631e6 * 10 ** (-0.4 * m); EDG = np.arange(23.0, 28.01, 0.5)
def P(s=""): L.append(s); print(s, flush=True)
def detect(im, ac, sig=None):
    z = np.nan_to_num(im); H = z - ndi.gaussian_filter(z, 1.5 / PIX); A = apimage(H)
    if sig is None: v = A[::5, ::5]; sig = 1.4826 * np.median(np.abs(v - np.median(v)))
    pk = (A == ndi.maximum_filter(A, 7)) & (A > 3 * sig); y, x = np.nonzero(pk); return x, y, A[y, x] / ac, sig
# luminosity of the object and the NGC 300 red-giant luminosity function
lp = pd.read_csv("work/dwarfgal/N1433/detail/N1433_r_0392_legacy_phot.csv").set_index("band").mag; Vtot = lp["g"] - 0.59 * (lp["g"] - lp["r"]) - 0.01 + 2.5 * np.log10(0.848)
per = float(open("work/dwarfgal/n300/lum_scale.txt").read().split("luminosity: ")[1].split()[0]); p = json.load(open("work/dwarfgal/n300/b0_params.json")); M = pd.read_parquet("work/dwarfgal/n300/merged.parquet"); col = M.m062 - M.m158; rid = np.interp(M.m158 - p["trgb"], p["ridge_dm"], p["ridge_col"])
st = (M.sep_062 < 0.1) & (M.is_extended_158 == False) & (M.conc > p["conc_lo"]) & (M.conc < p["conc_hi"]) & (col > rid - p["blue_w"]) & (col < rid + p["red_w"]) & (M.r_arcmin > 14); dm = (M.m158 - p["trgb"])[st]; box = (dm > p["dm_bright"]) & (dm < 3.0)
P("object: V (total, from Legacy g and r in 2 Re, V = g - 0.59 (g - r) - 0.01, divided by 0.848) = %.2f; NGC 300 tip F158 = %.2f at 1.94 Mpc; red giants in the box per L_V,sun = %.2e (factor 1.6 uncertain)" % (Vtot, p["trgb"], per))
for filt in ("f158", "f184", "f129"):
    fl = sorted(glob.glob("%s/cand_%s_*.npy" % (O, filt))); ims = [np.load(f).astype("f4") * UJY for f in fl]
    for a in ims: a[a == 0] = np.nan
    im = np.nanmean(ims, axis=0); J = json.load(open(fl[0].replace(".npy", ".json"))); x0, y0 = J["x"], J["y"]; re_px = RE / PIX; ac, nac = apcorr(im); spsf = RAP / np.sqrt(-2 * np.log(1 - ac))
    h = int(13.5 * re_px); xi, yi = int(round(x0)), int(round(y0)); sub = im[yi - h:yi + h + 1, xi - h:xi + h + 1]; x, y, f, sig = detect(sub, ac); r = np.hypot(x - h - (x0 - xi), y - h - (y0 - yi)) / re_px; m = AB(f)
    yy, xx = np.ogrid[:sub.shape[0], :sub.shape[1]]; rr = np.hypot(xx - h, yy - h) / re_px; good = np.isfinite(sub); a1 = (good & (rr < 1)).sum(); a2 = (good & (rr < 2)).sum(); af = (good & (rr > 5) & (rr < 13)).sum()
    D = pd.DataFrame(dict(x=x + xi - h, y=y + yi - h, r_re=r, flux_uJy=f, mag=m)); D[D.r_re < 13].to_csv("%s/points_%s.csv" % (O, filt), index=False)
    # completeness: artificial stars inside 2 Re, 40 per magnitude step and realisation, 5 realisations
    rng = np.random.default_rng(7); comp = {}
    for mm in np.arange(24.25, 27.76, 0.5):
        rec = tot = 0
        for it in range(5):
            t = rng.uniform(0, 2 * np.pi, 40); rad = 2 * re_px * np.sqrt(rng.uniform(0, 1, 40)); ax = np.rint(h + rad * np.cos(t)).astype(int); ay = np.rint(h + rad * np.sin(t)).astype(int); add = np.zeros_like(sub); np.add.at(add, (ay, ax), FL(mm)); add = ndi.gaussian_filter(add, spsf)
            xd, yd, fd, _ = detect(sub + add, ac, sig)
            for a, b in zip(ax, ay):
                k = (np.hypot(xd - a, yd - b) < 2.5); tot += 1; rec += bool(k.any() and np.abs(AB(fd[k].max()) - mm) < 0.75)
        comp[mm] = rec / tot
    P(); P("%s (mean of %d epochs): ac %.3f, 3-sigma aperture limit %.2f AB; areas: 1 Re %.0f, 2 Re %.0f, field 5-13 Re %.0f arcsec2" % (filt.upper(), len(ims), ac, AB(3 * sig / ac), a1 * PIX ** 2, a2 * PIX ** 2, af * PIX ** 2))
    P("   mag bin      N(<1Re) expected  N(<2Re) expected   field   completeness   expected red giants inside 2 Re at 9.04 / 18.63 / 50 Mpc (after completeness)")
    tot = dict(n1=0, e1=0.0, n2=0, e2=0.0, x9=0.0, x18=0.0, x50=0.0)
    for lo, hi in zip(EDG[:-1], EDG[1:]):
        b = (m >= lo) & (m < hi); n1 = int((b & (r < 1)).sum()); n2 = int((b & (r < 2)).sum()); nf = int((b & (r > 5) & (r < 13)).sum()); e1 = nf * a1 / af; e2 = nf * a2 / af; c = comp.get(lo + 0.25, np.nan); ex = []
        for d in (9.04, 18.63, 50.0):
            DMd = 5 * np.log10(d / 1.94); LV = 10 ** (-0.4 * (Vtot - 5 * np.log10(d * 1e5) - 4.83)); frac = float(((dm + p["trgb"] + DMd >= lo) & (dm + p["trgb"] + DMd < hi) & box).sum() / box.sum()) if filt == "f158" else np.nan; ex.append(0.848 * LV * per * frac * (c if np.isfinite(c) else 0))
        P("   %.1f-%.1f   %4d %8.1f   %4d %8.1f   %5d   %s   %s" % (lo, hi, n1, e1, n2, e2, nf, ("%.2f" % c) if np.isfinite(c) else "  - ", ("%.1f / %.1f / %.1f" % tuple(ex)) if filt == "f158" else ""))
        if np.isfinite(c) and c >= 0.3: tot["n1"] += n1; tot["e1"] += e1; tot["n2"] += n2; tot["e2"] += e2; tot["x9"] += ex[0] if filt == "f158" else 0; tot["x18"] += ex[1] if filt == "f158" else 0; tot["x50"] += ex[2] if filt == "f158" else 0
    P("   bins with completeness >= 0.3: inside 1 Re %d against %.1f (Poisson probability of >= %d: %.3g); inside 2 Re %d against %.1f (probability %.3g)" % (tot["n1"], tot["e1"], tot["n1"], poisson.sf(tot["n1"] - 1, tot["e1"]), tot["n2"], tot["e2"], poisson.sf(tot["n2"] - 1, tot["e2"])))
    if filt == "f158":
        ex2 = tot["n2"] - tot["e2"]; P("   excess inside 2 Re: %.1f +- %.1f; red giants expected in the same bins: %.1f at 9.04 Mpc, %.1f at 18.63 Mpc, %.1f at 50 Mpc (each uncertain by a factor 1.6)" % (ex2, np.sqrt(tot["n2"] + tot["e2"] * a2 / af), tot["x9"], tot["x18"], tot["x50"]))
open(O + "/points_summary.txt", "w").write("\n".join(L) + "\n")
