"""Roman against Euclid Q1 (amendment A8). usage: 21_euclid_pm.py <name> [prep|run]
prep: prints flag frequencies and morphology statistics only (no displacement); run: full measurement.
Outputs in work/pm/<name>/: first_euclid.parquet, pm_all.parquet, noise_model.csv, cutflow.txt, gaia_control.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
import pmcore
name = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "run"
O = W + "/" + name
E = pd.read_parquet(W + "/ext/euclid_q1_%s.parquet" % name); TL = pd.read_csv(W + "/ext/euclid_q1_%s_tiles.csv" % name)
G = pd.read_csv(W + "/ext/gaia_%s.csv" % name)
E = E.merge(TL[["tileid", "mjd", "mjd_min", "mjd_max"]], on="tileid", how="left")
with np.errstate(invalid="ignore", divide="ignore"):
    E["m1"] = 23.9 - 2.5 * np.log10(E.flux_detection_total); E["mH"] = 23.9 - 2.5 * np.log10(E.flux_h_templfit); E["mVISpsf"] = 23.9 - 2.5 * np.log10(E.flux_vis_psf)
DROP = set(open(O + "/dropped_flags.txt").read().split()) if os.path.exists(O + "/dropped_flags.txt") else set()
fb = np.zeros(len(E), bool)
for f in ["spurious_flag", "det_quality_flag", "deblended_flag"]:
    if f not in DROP: fb |= (E[f].fillna(0) != 0).values
F = pd.DataFrame(dict(fid=E.object_id, ra=E.ra, dec=E.dec, mag=E.m1, star=(E.point_like_prob >= 0.7), gal=(E.point_like_prob <= 0.1), flux_radius=E.mumax_minus_mag, flagbad=fb, sat=False,
                      tile=E.tileid.fillna(-1).astype(np.int64), mjd=E.mjd, edgebad=False, vis_det=E.vis_det, mH=E.mH, mVISpsf=E.mVISpsf, gaia_id=E.gaia_id, plp=E.point_like_prob,
                      mjd_spread=E.mjd_max - E.mjd_min, ra_psf=E.right_ascension_psf_fitting, dec_psf=E.declination_psf_fitting))
F = F[np.isfinite(F.mag) & np.isfinite(F.mjd)].reset_index(drop=True)
M = pd.read_parquet(O + "/roman_master.parquet"); ra0, dec0 = M.ra0[0], M.dec0[0]
if mode == "prep":
    print("Euclid sources", len(F), "tiles", F.tile.nunique(), "epoch", decyear(F.mjd.min()), decyear(F.mjd.max()), "max date spread within a tile (d)", F.mjd_spread.max())
    gid = set(G.source_id[G.pmra.notna()]); isg = E.gaia_id.isin(gid)
    for f in ["spurious_flag", "det_quality_flag", "deblended_flag", "flag_vis", "point_like_flag"]:
        print("  %s != 0: all %.3f ; Gaia stars (%d) %.3f ; values %s" % (f, (E[f].fillna(0) != 0).mean(), isg.sum(), (E[f].fillna(0) != 0)[isg].mean(), E[f].value_counts().head(5).to_dict()))
    print("  point_like_prob >= 0.7: all %d ; Gaia stars %.3f ; <= 0.1: %d ; NaN: %d" % ((E.point_like_prob >= 0.7).sum(), (E.point_like_prob >= 0.7)[isg].mean(), (E.point_like_prob <= 0.1).sum(), E.point_like_prob.isna().sum()))
    for lo in np.arange(18, 26, 1.0):
        m = (E.m1 >= lo) & (E.m1 < lo + 1)
        print("  m1 %.0f: n %6d star %5d gal %6d fwhm(star) %.2f fwhm(gal) %.2f" % (lo, m.sum(), (m & (E.point_like_prob >= 0.7)).sum(), (m & (E.point_like_prob <= 0.1)).sum(), E.fwhm[m & (E.point_like_prob >= 0.7)].median(), E.fwhm[m & (E.point_like_prob <= 0.1)].median()))
    print("Roman objects nexp>=2: %d ; nep>=2: %d ; filters:" % ((M.nexp >= 2).sum(), ((M.nexp >= 2) & (M.nep >= 2)).sum()), [c[4:] for c in M.columns if c.startswith("mag_")])
    sys.exit()
pmcore.REF_MAG = (20.0, 24.0)
T, Mr, off = measure(M, F, ra0, dec0)
R = Mr.iloc[T.ri.values].reset_index(drop=True)
filts = [c[4:] for c in M.columns if c.startswith("mag_")]
for c in ["ra", "dec", "nexp", "nep", "sharp", "ext", "edge_med", "mjd", "xstd", "ystd"] + ["mag_" + f for f in filts] + ["n_" + f for f in filts] + ["xi_" + f for f in filts] + ["eta_" + f for f in filts] + ["xstd_" + f for f in filts] + ["ystd_" + f for f in filts]:
    T["r_" + c] = R[c].values
Fj = F.iloc[T.fj.values].reset_index(drop=True)
for c in ["vis_det", "mH", "mVISpsf", "gaia_id", "plp", "mjd_spread"]: T["e_" + c] = Fj[c].values
T["e_ra"] = Fj.ra.values; T["e_dec"] = Fj.dec.values
T["pointlike"] = (T.r_ext <= 0.5) & (T.r_sharp >= 0.5) & (T.r_sharp <= 1.1)
T["rmag"] = np.where(np.isfinite(T.r_mag_f158), T.r_mag_f158, T.r_mag_f129)
T["c1_158"] = T.mag - T.r_mag_f158
# Roman per-object position error from the scatter over exposures (no epoch-pair statistic here: the epochs are 12 d apart)
pl = T.pointlike & T.star & T.used
bins = np.arange(16, 27.01, 0.5); cen = []; sg = []
for lo, hi in zip(bins[:-1], bins[1:]):
    m = pl & (T.rmag >= lo) & (T.rmag < hi) & (T.r_nexp >= 4)
    if m.sum() >= 30: cen.append(0.5 * (lo + hi)); sg.append(np.nanmedian(np.sqrt(0.5 * (T.r_xstd[m] ** 2 + T.r_ystd[m] ** 2))))
T["rom_sig"] = np.interp(T.rmag.fillna(26), cen, sg)       # per-exposure scatter (conservative: not divided by sqrt(n))
N = noise_model(T, bins=np.arange(20.0, 24.01, 0.5)); N.to_csv(O + "/noise_model.csv", index=False)
T = significance(T, N)
print((N.assign(sx=1e3 * N.sx, sy=1e3 * N.sy, s1d=1e3 * N.s1d, medx=1e3 * N.medx, medy=1e3 * N.medy)).round(2).to_string())
print("Roman per-exposure position scatter (mas) against Roman mag:", dict(zip(cen, np.round(1e3 * np.array(sg), 1))))
# Gaia
dtg = decyear(np.nanmedian(Mr.mjd)) - 2016.0
gra = G.ra + np.nan_to_num(G.pmra) * dtg / 3.6e6 / np.cos(np.radians(G.dec)); gdec = G.dec + np.nan_to_num(G.pmdec) * dtg / 3.6e6
gx, gy = tan_project(gra, gdec, ra0, dec0)
T["R4"] = gaia_veto(T.rx.values, T.ry.values, gx, gy, G.phot_g_mean_mag.values)
d, i = cKDTree(np.c_[gx, gy]).query(np.c_[T.rx.values, T.ry.values], distance_upper_bound=0.3)
okg = np.isfinite(d); ii = np.where(okg, i, 0)
for c in ["source_id", "pmra", "pmdec", "pmra_error", "pmdec_error", "phot_g_mean_mag", "ruwe", "astrometric_params_solved"]:
    T["g_" + c] = np.where(okg, G[c].values[ii], np.nan)
SATLIM = float(open(O + "/satlim.txt").read()) if os.path.exists(O + "/satlim.txt") else 0.0
T["R1"] = (T.f_nn < R_BLEND) | (T.r_nn < R_BLEND) | (T.f_nn_at_r < R_BLEND) | (T.r_nn_at_f < R_BLEND) | T.flagbad
T["R2a"] = T.mag < SATLIM
T["R3"] = T.r_edge_med < EDGE_PX
T["E"] = T.e_mjd_spread > 30
T["notie"] = ~np.isfinite(T.ddx)
blue = [f for f in filts if f in ("f062", "f087", "f106")]; red = [f for f in filts if f in ("f129", "f158", "f184")]


def fmean(fl):
    n = sum(np.nan_to_num(T["r_n_" + f].values) for f in fl)
    x = sum(np.nan_to_num(T["r_xi_" + f].values * T["r_n_" + f].values) for f in fl) / np.where(n > 0, n, np.nan)
    y = sum(np.nan_to_num(T["r_eta_" + f].values * T["r_n_" + f].values) for f in fl) / np.where(n > 0, n, np.nan)
    return x, y, n


bx, by, bn = fmean(blue); rx_, ry_, rn = fmean(red)
eb = np.maximum(T.rom_sig / np.sqrt(np.maximum(bn, 1)), 0.002); er = np.maximum(T.rom_sig / np.sqrt(np.maximum(rn, 1)), 0.002)
T["fdx"] = bx - rx_; T["fdy"] = by - ry_
T["onefilt"] = ~np.isfinite(T.fdx)
T["R6"] = (~T.onefilt) & ((np.abs(T.fdx) > 3 * np.hypot(eb, er)) | (np.abs(T.fdy) > 3 * np.hypot(eb, er)))
T["R7"] = False
T["cls_HPM"] = T.pm >= 100; T["cls_BLUE"] = T.c1_158 < 0.5; T["cls_RED"] = T.c1_158 >= 3.0
T.to_parquet(O + "/pm_all.parquet")


def flow(sel, label, f):
    base = sel & T.used & ~T.notie & ~T.E
    lines = ["%s: matched %d, used (rule 1) %d, with tie and epoch %d" % (label, sel.sum(), (sel & T.used).sum(), base.sum())]
    k = base.copy()
    for r in ["R1", "R2a", "R3", "R4", "R6"]:
        lines.append("   %s removes %d of %d (alone: %d)" % (r, (k & T[r]).sum(), k.sum(), (base & T[r]).sum())); k &= ~T[r]
    s5 = k & (T.S >= 5)
    lines.append("   clean: %d ; S>=5: %d ; S>=5 without Gaia pm: %d ; S>=5 & pm>=100: %d" % (k.sum(), s5.sum(), (s5 & T.g_pmra.isna()).sum(), (s5 & T.cls_HPM).sum()))
    for c in ["cls_HPM", "cls_BLUE", "cls_RED"]:
        lines.append("   %s (S>=5, no Gaia pm): %d" % (c, (s5 & T[c] & T.g_pmra.isna()).sum()))
    f.write("\n".join(lines) + "\n"); print("\n".join(lines))
    return k


with open(O + "/cutflow.txt", "w") as f:
    f.write("field offset (mas) %.1f %.1f\n" % (1e3 * off[0], 1e3 * off[1]))
    T["clean_star"] = flow(T.star & T.pointlike, "STARS (Euclid point_like_prob >= 0.7, Roman point-like)", f)
    T["clean_gal"] = flow(T.ref, "GALAXY CONTROL (compact reference galaxies, leave-one-out)", f)
T.to_parquet(O + "/pm_all.parquet")
gc = T[np.isfinite(T.g_pmra) & (T.g_ruwe < 1.4) & T.used & ~T.notie & ~T.E & T.star & T.pointlike].copy()
gc["dpx"] = gc.pmx - gc.g_pmra; gc["dpy"] = gc.pmy - gc.g_pmdec
print("\nGAIA CONTROL (before saturation cut): %d stars" % len(gc))
for lo in np.arange(13, 21, 1.0):
    m = (gc.g_phot_g_mean_mag >= lo) & (gc.g_phot_g_mean_mag < lo + 1)
    if m.sum() < 5: continue
    print("G %2.0f n=%4d  m1 med %.1f  median dpm (%.2f, %.2f) MAD (%.2f, %.2f)  median Gaia err %.2f  R1 %.2f" % (lo, m.sum(), gc.mag[m].median(), gc.dpx[m].median(), gc.dpy[m].median(), mad_sigma(gc.dpx[m]), mad_sigma(gc.dpy[m]),
          np.median(np.hypot(gc.g_pmra_error[m], gc.g_pmdec_error[m]) / np.sqrt(2)), gc.R1[m].mean()))
