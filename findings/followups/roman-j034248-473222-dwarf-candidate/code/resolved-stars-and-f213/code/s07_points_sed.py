"""Spectral energy distribution of the point sources inside N1433_r_0392 (amendment S-A3): sources of 25.5-27.0 AB selected
in F158 in one epoch, measured in the other epoch in seven filters (0.2 arcsec aperture after profile subtraction and
high-pass, own aperture correction per image). Compared with field sources selected the same way, with the integrated light
of the object and with NGC 300 red giants near the tip.
usage: s07_points_sed.py     output: work/dwarfgal/sbf/points_sed.csv, points_sed.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); from s01_sbf import PIX, UJY, RAP, apimage, apcorr
O = "work/dwarfgal/sbf"; RE = 4.27; re_px = RE / PIX; h = int(13.5 * re_px); L = []; AB = lambda f: -2.5 * np.log10(np.maximum(f, 1e-9) / 3631e6); RNG = np.random.default_rng(31)
FILT = dict(f062="005001", f087="003001", f106="006001", f129="007001", f158="001001", f184="002001", f213="004001"); EP = ("03032001", "05033001")
def P(s=""): L.append(s); print(s, flush=True)
c = np.arange(2 * h + 1) - h; RR = np.hypot(c[:, None], c[None, :]); KR = (RR / 3).astype(int); RRe = RR / re_px
def detimg(sub):
    bad = ~np.isfinite(sub); z = np.where(bad, 0, sub).astype("f4"); H0 = z - ndi.gaussian_filter(z, 1.5 / PIX); s0 = 1.4826 * np.median(np.abs(H0[::3, ::3] - np.median(H0[::3, ::3])))
    m = ((~bad) & ~ndi.binary_dilation(H0 > 4 * s0, iterations=3)).astype("f4"); cnt = np.bincount(KR.ravel(), weights=m.ravel()); tot = np.bincount(KR.ravel(), weights=(z * m).ravel())
    prof = np.where(cnt >= 5, tot / np.maximum(cnt, 1), np.nan); g = np.isfinite(prof); rc = (np.arange(len(prof)) + 0.5) * 3; z2 = z - np.interp(RR, rc[g], prof[g]).astype("f4")
    A = apimage(z2 - ndi.gaussian_filter(z2, 1.5 / PIX)); v = A[::5, ::5]; return A, 1.4826 * np.median(np.abs(v - np.median(v)))
A = {}; SG = {}; AC = {}
for f, vv in FILT.items():
    for e, ep in enumerate(EP):
        fn = "%s/cand_%s_%s%s" % (O, f, ep, vv); im = np.load(fn + ".npy").astype("f4") * UJY; im[im == 0] = np.nan; J = json.load(open(fn + ".json")); x0, y0 = int(round(J["x"])), int(round(J["y"]))
        AC[f, e] = apcorr(im)[0]; A[f, e], SG[f, e] = detimg(im[y0 - h:y0 + h + 1, x0 - h:x0 + h + 1]); P("%s epoch %d: aperture correction %.3f, 1-sigma aperture noise %.4f uJy (3-sigma limit %.2f AB)" % (f, e + 1, AC[f, e], SG[f, e] / AC[f, e], AB(3 * SG[f, e] / AC[f, e])))
REG = {"inside 1 Re": lambda r: r < 1, "inside 2 Re": lambda r: r < 2, "1 to 2 Re": lambda r: (r >= 1) & (r < 2), "field 5-13 Re": lambda r: (r > 5) & (r < 13)}; rows = []
for i, j in ((0, 1), (1, 0)):
    a = A["f158", i]; pk = (a == ndi.maximum_filter(a, 7)) & (a > 3 * SG["f158", i]); y, x = np.nonzero(pk); fsel = a[y, x] / AC["f158", i]; m = AB(fsel); r = np.hypot(x - h, y - h) / re_px
    for nm, sel in REG.items():
        k = (m >= 25.5) & (m < 27.0) & sel(r)
        for f in FILT:
            fl = A[f, j][y[k], x[k]] / AC[f, j]; rows.append(dict(sel_epoch=i + 1, region=nm, filt=f, n=int(k.sum()), sum_uJy=float(fl.sum()), err_uJy=float(np.sqrt(k.sum()) * SG[f, j] / AC[f, j]), boot_uJy=float(np.std([RNG.choice(fl, len(fl)).sum() for _ in range(300)])) if k.sum() > 1 else np.nan, sel_sum_uJy=float(fsel[k].sum())))
R = pd.DataFrame(rows); R.to_csv(O + "/points_sed.csv", index=False)
# references
p = json.load(open("work/dwarfgal/n300/b0_params.json")); M = pd.read_parquet("work/dwarfgal/n300/merged.parquet"); col = M.m062 - M.m158; rid = np.interp(M.m158 - p["trgb"], p["ridge_dm"], p["ridge_col"])
st = (M.sep_062 < 0.1) & (M.sep_184 < 0.1) & (M.is_extended_158 == False) & (M.conc > p["conc_lo"]) & (M.conc < p["conc_hi"]) & (col > rid - p["blue_w"]) & (col < rid + p["red_w"]) & (M.r_arcmin > 14) & (M.m158 > p["trgb"]) & (M.m158 < p["trgb"] + 1.5)
w = 10 ** (-0.4 * M.m158[st]); rg062 = -2.5 * np.log10((10 ** (-0.4 * M.m062[st])).sum() / w.sum()); rg184 = -2.5 * np.log10((10 ** (-0.4 * M.m184[st])).sum() / w.sum())
ph = pd.read_csv("work/dwarfgal/N1433/detail/N1433_r_0392_phot.csv"); integ = ph.groupby("filt").flux_uJy_2re.mean()
P(); P("NGC 300 red giants from the tip to 1.5 mag below it (%d stars, flux-weighted): F062 - F158 = %.2f, F184 - F158 = %.2f AB" % (st.sum(), rg062, rg184))
P("integrated light of the object (2 Re apertures, mean of two epochs): " + ", ".join("%s - F158 = %+.2f" % (f.upper(), -2.5 * np.log10(integ[f] / integ["f158"])) for f in FILT if f != "f158" and integ[f] > 0))
P(); P("SUMMED FLUX OF F158-SELECTED SOURCES (25.5-27.0 AB in the selection epoch), measured in the other epoch; mean of the two directions")
P("region          N(e1,e2)  " + "  ".join("%-15s" % f.upper() for f in FILT) + " | F158 measured / F158 selection")
T = {}
for nm in REG:
    k = R[R.region == nm]; g = k.groupby("filt").agg(s=("sum_uJy", "mean"), e=("err_uJy", lambda v: float(np.sqrt((v ** 2).sum()) / 2)), b=("boot_uJy", lambda v: float(np.sqrt((v ** 2).sum()) / 2))); n = k[k.filt == "f158"].n.tolist(); T[nm] = g
    P("%-15s %-9s " % (nm, n) + "  ".join("%6.3f+-%-6.3f " % (g.s[f], g.e[f]) for f in FILT) + "| %.2f" % (k[k.filt == "f158"].sum_uJy.sum() / k[k.filt == "f158"].sel_sum_uJy.sum()))
P(); P("COLOURS relative to F158 (AB; errors from the aperture noise of both filters; a 2-sigma limit where the flux is below 2 sigma)")
for nm in REG:
    g = T[nm]; out = []
    for f in FILT:
        if f == "f158": continue
        s, e, s0, e0 = g.s[f], g.e[f], g.s["f158"], g.e["f158"]
        if s0 <= 2 * e0: out.append("%s: F158 itself below 2 sigma" % f.upper()); continue
        if s > 2 * e: out.append("%s-F158 = %+.2f +- %.2f" % (f.upper(), -2.5 * np.log10(s / s0), 1.0857 * np.hypot(e / s, e0 / s0)))
        else: out.append("%s-F158 > %+.2f" % (f.upper(), -2.5 * np.log10(max(s, 0) + 2 * e) + 2.5 * np.log10(s0)))
    P("   %-15s %s" % (nm, "; ".join(out)))
g = T["inside 1 Re"]; s0 = g.s["f158"]
P(); P("F062 flux expected for the sources inside 1 Re if they had: the colour of NGC 300 red giants %.3f uJy; the colour of the integrated light %.3f uJy; measured %.3f +- %.3f uJy" % (s0 * 10 ** (-0.4 * rg062), s0 * integ["f062"] / integ["f158"], g.s["f062"], g.e["f062"]))
open(O + "/points_sed.txt", "w").write("\n".join(L) + "\n")
