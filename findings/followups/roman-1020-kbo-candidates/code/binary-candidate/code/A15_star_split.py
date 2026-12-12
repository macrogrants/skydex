"""Amendment 12 of RULES_A: three added checks on 1020_1024_r156_S5_003 (SH-R1020-007).
 O  detector orientation of the 28 exposures, and one table of the two-source fit per exposure (both halves) with detector position,
    pixel phase and the pair's angle in the detector frame;
 S  the same two-source fit (functions of A10, not copied) on point sources of the target's brightness in the same exposures
    (chosen by A15a), with an artificial-pair control;
 W  separation against wavelength and against the width of the star PSF model.
usage: A15_star_split.py -> work/satellite/A15_star_split.txt, A15_star_split.csv, A15_star_exposures.csv, A15_per_exposure_all.csv, A15_wavelength.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A
src = open("code/satellite/A10_binary_check.py").read().split("for sid in want:")[0].replace('out = open(W + "/A10_binary_check.txt", "w")', 'out = open(W + "/A15_star_split.txt", "w")').replace('want = sys.argv[1:] or', 'want =').replace('; sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")', '')
exec(src)          # gains(), best(), say(), SEP, PA from A10 (same code, no copy to drift)
SID = "1020_1024_r156_S5_003"; LAM = dict(f062=0.62, f087=0.87, f106=1.06, f129=1.29, f158=1.58, f184=1.84, f213=2.13)
def adiff(a, b): return abs((a - b + 90) % 180 - 90)

# ---------------------------------------------------------------- O: orientation and the per-exposure table
g = A.T[A.T.sid == SID].sort_values("mjd").reset_index(drop=True); g["pa_y"] = np.degrees(np.arctan2(g.Jye, g.Jyn)) % 360; g["pa_x"] = np.degrees(np.arctan2(g.Jxe, g.Jxn)) % 360
g["dither"] = g.exp.str[-1].astype(int); a10 = pd.read_csv("%s/A10_%s_exposures.csv" % (W, SID)).assign(half="main fit"); a13 = pd.read_csv("%s/A13_%s.csv" % (W, SID)).assign(half="held out")
d = pd.concat([a10, a13], ignore_index=True)[["exp", "half", "sn", "npix", "chi1", "chi2", "gain", "sep", "pa", "ratio_ns"]].merge(g[["exp", "filt", "t_h", "det", "dither", "x", "y", "pa_y", "pa_x"]], on="exp").sort_values("t_h")
d["phase_x"] = d.x % 1; d["phase_y"] = d.y % 1; d["pa_from_detector_y"] = (d.pa - d.pa_y) % 180; d["chi1_pix"] = d.chi1 / d.npix; d["chi2_pix"] = d.chi2 / d.npix
d[["exp", "filt", "t_h", "half", "det", "dither", "x", "y", "phase_x", "phase_y", "pa_y", "sn", "sep", "pa", "pa_from_detector_y", "ratio_ns", "gain", "chi1_pix", "chi2_pix"]].round(3).to_csv(W + "/A15_per_exposure_all.csv", index=False)
say("O  ORIENTATION. %d exposures of %s, all on detector WFI%02d." % (len(g), SID, g.det.iloc[0]))
say("   position angle of the detector +y axis (east of north): %.2f to %.2f deg; of the +x axis: %.2f to %.2f deg" % (g.pa_y.min(), g.pa_y.max(), g.pa_x.min(), g.pa_x.max()))
for k, q in g.groupby("dither"):
    dd = d[d.dither == k]
    say("   dither %d: x %.0f-%.0f, y %.0f-%.0f, +y axis at PA %.2f; %d fitted exposures (S/N >= 8), free two-source fit: separation median %.3f arcsec, PA median %.0f deg" % (k, q.x.min(), q.x.max(), q.y.min(), q.y.max(), q.pa_y.mean(), len(dd), dd.sep.median() if len(dd) else np.nan, dd.pa.median() if len(dd) else np.nan))
say("   -> the four positions differ by offsets (about %.0f px in x, %.0f px in y) and by pixel phase, not by orientation (spread of the +y axis %.2f deg)." % (g.x.max() - g.x.min(), g.y.max() - g.y.min(), g.pa_y.max() - g.pa_y.min()))
say("   pair axis in the detector frame: %.0f deg from the +y axis, %.0f deg from the +x axis (mod 180); pixel phases of the target cover x %.2f-%.2f, y %.2f-%.2f" % (
    (d.pa - d.pa_y).mod(180).median(), (d.pa - d.pa_x).mod(180).median(), d.phase_x.min(), d.phase_x.max(), d.phase_y.min(), d.phase_y.max()))
say("   per-exposure free fits, all %d exposures: separation median %.3f arcsec (16-84%%: %.3f-%.3f), PA median %.0f deg (16-84%%: %.0f-%.0f)" % (len(d), d.sep.median(), d.sep.quantile(0.16), d.sep.quantile(0.84), d.pa.median(), d.pa.quantile(0.16), d.pa.quantile(0.84)))

# ---------------------------------------------------------------- the target again, with the same functions (reference values)
E = A.build(SID); Eby = {e["r"].exp: e for e in E}; tg = []; TG = []
for e in E:
    f = A.fitpos(e["O"], e)
    if not np.isfinite(f[0]) or f[0] / e["Ferr"] < 8: continue
    gd = gains(e["O"], e)
    if gd is None: continue
    tg.append(dict(exp=e["r"].exp, filt=e["r"].filt, sn=f[0] / e["Ferr"], gain=best(gd["gm"])[1], chi1=gd["chi1"], npix=gd["npix"])); TG.append(gd)
tg = pd.DataFrame(tg); jt, gt, sept, pat = best(sum(x["gm"] for x in TG)); G_T = gt / (tg.sn ** 2).sum(); g1_T = (tg.gain / tg.sn ** 2).median()
say("\nS  STAR TEST. Target, %d test exposures: common offset %.3f arcsec at PA %.0f, summed gain %.0f, G = gain / sum(S/N^2) = %.4f; per exposure gain/(S/N)^2 median %.4f; S/N %.0f-%.0f" % (len(tg), sept, pat, gt, G_T, g1_T, tg.sn.min(), tg.sn.max()))

# ---------------------------------------------------------------- S: the stars
ST = pd.read_csv(W + "/A15_stars.csv").set_index("mid"); rows = []; GM = {}; GP = {}; H = A.H; nfile = 0; nskip = 0
dyp = 0.197 * np.cos(np.radians(168)) / A.PIX; dxp = -0.197 * np.sin(np.radians(168)) / A.PIX          # copy displaced to PA 168 (north = +y, east = -x)
def psf_model(z):
    """star PSF model of one exposure and detector: the recipe of A3 build (brightest first, neighbour test, every second star, median)"""
    P = []; st = np.where(z["kind"] == 1)[0]
    for s in st[np.argsort(-z["flux"][st])]:
        sim, ssd = A.prep(z["cut"][s], z["dq"][s])
        if sim is None or not np.isfinite(sim[H - 3:H + 4, H - 3:H + 4]).all(): continue
        p = A.resample(sim, z["J"][s].reshape(2, 2), z["x"][s] - z["x0"][s], z["y"][s] - z["y0"][s]); f = np.nansum(p[A.RR < 0.6])
        if not np.isfinite(f) or f <= 0: continue
        p = p / f
        if np.nanmax(np.where(A.RR > 0.5, p, 0)) > 0.03 * np.nanmax(p): continue
        P.append(np.nan_to_num(p))
    if len(P) < 2: return None, len(P)
    S_ = P[0::2]; M = np.median(S_, axis=0) if len(S_) >= 3 else np.mean(S_, axis=0); return M / M[A.RR < 0.6].sum(), len(P)
for t in tg.itertuples():
    for det in range(1, 19):
        fn = "%s/cut_stars/%s_wfi%02d_%s.npz" % (W, t.exp, det, t.filt)
        if not os.path.exists(fn): continue
        z = np.load(fn); P0, nref = psf_model(z); nfile += 1
        if P0 is None: nskip += 1; continue
        bk = A.bank(P0); nrm = np.sqrt(np.sum(P0[A.FITR] ** 2))
        for i in np.where(z["kind"] == 3)[0]:
            im, sd = A.prep(z["cut"][i], z["dq"][i])
            if im is None or not np.isfinite(im[H - 2:H + 3, H - 2:H + 3]).all(): continue
            O = A.resample(im, z["J"][i].reshape(2, 2), z["x"][i] - z["x0"][i], z["y"][i] - z["y0"][i])
            for tag, I in (("star", O), ("pair", O + A.fshift(O, dyp, dxp))):
                v = I[(A.RR > 1.5) & (A.RR < 3.2)]; v = v[np.isfinite(v)]
                if len(v) < 500: continue
                so = 1.4826 * np.median(np.abs(v - np.median(v))); es = dict(bank=bk, so=so, Ferr=so / nrm); f = A.fitpos(I, es)
                if not np.isfinite(f[0]) or f[0] / es["Ferr"] < 8: continue
                gd = gains(I, es)
                if gd is None: continue
                j, gmax, sep, pa = best(gd["gm"]); m = int(z["mid"][i]); (GM if tag == "star" else GP).setdefault(m, []).append((t.filt, gd["gm"], f[0] / es["Ferr"], gd["chi1"], gd["npix"]))
                rows.append(dict(mid=m, kind=tag, exp=t.exp, filt=t.filt, det=det, x=float(z["x"][i]), y=float(z["y"][i]), nref=nref, cat_ratio=float(z["ratio"][i]), sn=f[0] / es["Ferr"], npix=gd["npix"], chi1_pix=gd["chi1"] / gd["npix"], chi2_pix=(gd["chi1"] - gmax) / gd["npix"], gain=gmax, sep=sep, pa=pa, g_over_sn2=gmax / (f[0] / es["Ferr"]) ** 2))
say("   %d exposure-detector files; %d skipped for fewer than 2 usable reference stars" % (nfile, nskip))
X = pd.DataFrame(rows); X.to_csv(W + "/A15_star_exposures.csv", index=False)
def summarise(D, m):
    L = D[m]; filt = np.array([x[0] for x in L]); gm = [x[1] for x in L]; sn = np.array([x[2] for x in L]); chi1 = np.array([x[3] for x in L]); npx = np.array([x[4] for x in L])
    j, gmax, sep, pa = best(sum(gm)); gj = np.array([x[j] for x in gm]); nf = 0; na = 0
    for f in np.unique(filt):
        jf, gf, sf, pf = best(sum(gm[i] for i in np.where(filt == f)[0])); nf += 1; na += int(abs(sf - sep) <= 0.05 and adiff(pf, pa) <= 20)
    return dict(mid=m, nexp=len(L), nfilt=nf, nfilt_agree=na, sn_med=np.median(sn), sn_min=sn.min(), sn_max=sn.max(), sep=sep, pa=pa, gain=gmax, G=gmax / (sn ** 2).sum(), chi1_pix=np.median(chi1 / npx), chi2_pix=np.median((chi1 - gj) / npx))
S = pd.DataFrame([summarise(GM, m) for m in GM if len(GM[m]) >= 8]); Pp = pd.DataFrame([summarise(GP, m) for m in GP if len(GP[m]) >= 8])
S = S.join(ST[["ratio_test", "ext_sel", "only06", "ra", "dec"]], on="mid"); S["c_gain"] = S.G >= 0.5 * G_T; S["splits"] = (S.sep >= 0.10) & (S.nfilt - S.nfilt_agree <= 1) & S.c_gain
Pp["recovered"] = (abs(Pp.sep - 0.197) <= 0.05) & (adiff(Pp.pa, 168) <= 20); S = S.merge(Pp[["mid", "sep", "pa", "G", "nfilt_agree", "chi1_pix", "chi2_pix", "recovered"]].rename(columns=lambda c: c if c == "mid" else "pair_" + c), on="mid", how="left")
S.sort_values("G", ascending=False).round(4).to_csv(W + "/A15_star_split.csv", index=False)
xs = X[(X.kind == "star") & X.mid.isin(S.mid)]
say("   test sources chosen: %d; with >= 8 test exposures of S/N >= 8: %d (%d star-exposures; S/N median %.0f, range %.0f-%.0f; catalogue flux ratio to the target %.2f-%.2f)" % (len(ST), len(S), len(xs), xs.sn.median(), xs.sn.min(), xs.sn.max(), S.ratio_test.min(), S.ratio_test.max()))
say("   G of the sources: median %.4f, 90th percentile %.4f, maximum %.4f; the target %.4f (%.0f times the median, %.1f times the maximum)" % (S.G.median(), S.G.quantile(0.9), S.G.max(), G_T, G_T / S.G.median(), G_T / S.G.max()))
say("   single-source chi-square per pixel of the sources: median %.2f, maximum %.2f; the target %.2f" % (S.chi1_pix.median(), S.chi1_pix.max(), (tg.chi1 / tg.npix).median()))
say("   (c) G >= half the target's: %d of %d;  (a) common separation >= 0.10 arcsec: %d;  (b) filters agree (all but at most one): %d;  all three = splits like the candidate: %d of %d" % (
    S.c_gain.sum(), len(S), (S.sep >= 0.10).sum(), (S.nfilt - S.nfilt_agree <= 1).sum(), S.splits.sum(), len(S)))
say("   per exposure: star-exposures with gain/(S/N)^2 >= half the target's median (%.4f): %d of %d; with a free-fit separation >= 0.10 arcsec: %d" % (0.5 * g1_T, (xs.g_over_sn2 >= 0.5 * g1_T).sum(), len(xs), (xs.sep >= 0.10).sum()))
bright = S[S.sn_med >= tg.sn.median() * 0.5]
say("   sources whose median S/N is at least half the target's median (%.0f): %d; of these G >= half the target's: %d; largest G %.4f" % (tg.sn.median(), len(bright), bright.c_gain.sum(), bright.G.max() if len(bright) else np.nan))
s6 = S[S.only06]
say("   WFI06 subset (the target's detector): %d sources; G median %.4f, maximum %.4f; splitting like the candidate: %d" % (len(s6), s6.G.median() if len(s6) else np.nan, s6.G.max() if len(s6) else np.nan, s6.splits.sum()))
verdict = "fewer than 10 sources: no conclusion" if len(S) < 10 else ("no single point source splits like the candidate" if S.splits.sum() == 0 else ("some point sources split like the candidate: WEAKENED" if S.splits.mean() <= 0.10 else "NOT DISTINGUISHABLE from single point sources by this fit"))
say("   -> %s" % verdict)
say("   positive control (source + copy at 0.197 arcsec, PA 168): %d artificial pairs; recovered within 0.05 arcsec and 20 deg: %d (%.0f%%); separation median %.3f (16-84%%: %.3f-%.3f), PA median %.0f; G median %.4f; single-source chi-square per pixel median %.2f -> two sources %.2f" % (
    len(Pp), Pp.recovered.sum(), 100 * Pp.recovered.mean(), Pp.sep.median(), Pp.sep.quantile(0.16), Pp.sep.quantile(0.84), Pp.pa.median(), Pp.G.median(), Pp.chi1_pix.median(), Pp.chi2_pix.median()))
say(S.sort_values("G", ascending=False)[["mid", "only06", "nexp", "nfilt", "nfilt_agree", "sn_med", "ratio_test", "sep", "pa", "G", "chi1_pix", "chi2_pix", "splits", "pair_sep", "pair_pa", "pair_recovered"]].round(3).to_string(index=False))

# ---------------------------------------------------------------- W: wavelength
def fwhm(P):
    """width of the star PSF model: diameter of the circle with the area enclosed by the half-maximum contour (arcsec), measured on the central 21 x 21 pixels after 8-fold cubic interpolation of the 0.055 arcsec grid"""
    z = ndimage.zoom(P[A.NH - 10:A.NH + 11, A.NH - 10:A.NH + 11], 8, order=3); return 2 * np.sqrt((z >= 0.5 * z.max()).sum() * (A.PIX / 8) ** 2 / np.pi)
FW = pd.DataFrame([dict(filt=e["r"].filt, fwhm=fwhm(e["P0"])) for e in E]).groupby("filt").fwhm.mean(); wl = []
for half, dd in (("main fit", a10), ("held out", a13)):
    dd = dd.merge(g[["exp", "filt"]], on="exp", suffixes=("", "_g")) if "filt" not in dd else dd
    for f, q in dd.groupby("filt"): wl.append(dict(half=half, filt=f, lam_um=LAM[f], psf_fwhm=FW.get(f, np.nan), n=len(q), sep_median=q.sep.median(), pa_median=q.pa.median()))
wl = pd.DataFrame(wl).sort_values(["lam_um", "half"]); wl["sep_over_fwhm"] = wl.sep_median / wl.psf_fwhm; wl.round(3).to_csv(W + "/A15_wavelength.csv", index=False)
def slope(x, y):
    x = np.log(x); y = np.log(y); A_ = np.c_[np.ones(len(x)), x]; c, res, *_ = np.linalg.lstsq(A_, y, rcond=None); s = np.sqrt(((y - A_ @ c) ** 2).sum() / (len(x) - 2) / ((x - x.mean()) ** 2).sum()); return c[1], s
b1, s1 = slope(wl.lam_um.values, wl.sep_median.values); b2, s2 = slope(wl.psf_fwhm.values, wl.sep_median.values); b3, s3 = slope(wl.lam_um.values, wl.psf_fwhm.values)
say("\nW  WAVELENGTH. Per-filter median of the per-exposure free separations, both halves (%d values):" % len(wl)); say(wl.round(3).to_string(index=False))
say("   star PSF model FWHM (azimuthal average on the 0.055 arcsec grid, pixel response and resampling included): %.3f arcsec at F062 to %.3f at F213 (factor %.2f; wavelength factor %.2f); log-log slope of FWHM on wavelength %.2f +- %.2f" % (FW["f062"], FW["f213"], FW["f213"] / FW["f062"], 2.13 / 0.62, b3, s3))
say("   separation: F062 %.3f, F213 %.3f arcsec (ratio %.2f); log-log slope on wavelength %.3f +- %.3f (real pair 0, diffraction feature 1); on PSF FWHM %.3f +- %.3f (feature scaling with the PSF width 1)" % (
    wl[wl.filt == "f062"].sep_median.mean(), wl[wl.filt == "f213"].sep_median.mean(), wl[wl.filt == "f213"].sep_median.mean() / wl[wl.filt == "f062"].sep_median.mean(), b1, s1, b2, s2))
say("   separation / PSF FWHM runs from %.2f (F062) to %.2f (F213)" % (wl[wl.filt == "f062"].sep_over_fwhm.mean(), wl[wl.filt == "f213"].sep_over_fwhm.mean()))
out.close()
