"""COSMOS: Roman program 1049 against HST ACS F814W. Default-channel proper motions, noise model, Gaia control, galaxy
control, rejection flags, classes. usage: 05_cosmos_pm.py [shift_dx_arcsec shift_dy_arcsec tag]
Outputs in work/pm/cosmos/: pm_all<tag>.parquet, noise_model.csv, gaia_control.csv, cutflow<tag>.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
sh = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 3 else (0.0, 0.0)
tag = sys.argv[3] if len(sys.argv) > 3 else ""
O = W + "/cosmos"
M = pd.read_parquet(O + "/roman_master.parquet"); F = pd.read_parquet(O + "/first_acs.parquet")
ra0, dec0 = M.ra0[0], M.dec0[0]
if sh != (0.0, 0.0):       # control 6b: shifted first-epoch catalogue
    F["ra"] = F.ra + sh[0] / 3600 / np.cos(np.radians(F.dec)); F["dec"] = F.dec + sh[1] / 3600
G = pd.read_csv(W + "/ext/gaia_cosmos.csv")
T, Mr, off = measure(M, F, ra0, dec0)
if not tag:
    N = noise_model(T); N.to_csv(O + "/noise_model.csv", index=False)
else:
    # shifted control: no galaxy tie is possible (references do not match); the raw separation of each chance pair is used
    # as its displacement, with the real noise model, so every chance pair that passes the rules is counted
    N = pd.read_csv(O + "/noise_model.csv")
    T["ddx"] = T.dx; T["ddy"] = T.dy; T["tie_ex"] = 0.0; T["tie_ey"] = 0.0
    T["pmx"] = 1e3 * T.ddx / T.base_yr; T["pmy"] = 1e3 * T.ddy / T.base_yr; T["disp"] = np.hypot(T.ddx, T.ddy)
print((N.assign(sx=1e3 * N.sx, sy=1e3 * N.sy, s1d=1e3 * N.s1d, medx=1e3 * N.medx, medy=1e3 * N.medy)).round(2).to_string())
# attach Roman and ACS columns
R = Mr.iloc[T.ri.values].reset_index(drop=True)
for c in ["ra", "dec", "nexp", "nep", "sharp", "ext", "fwhm", "edge_med", "mjd", "mag_f062", "mag_f158", "sn_f062", "sn_f158", "n_f062", "n_f158",
          "xi_f062", "eta_f062", "xi_f158", "eta_f158", "xstd_f062", "ystd_f062", "xstd_f158", "ystd_f158", "xstd", "ystd",
          "xi_ep0", "eta_ep0", "xi_ep1", "eta_ep1", "xi_ep2", "eta_ep2", "n_ep0", "n_ep1", "n_ep2", "psfflag_max", "magstd_f158", "magstd_f062"]:
    T["r_" + c] = R[c].values
Fj = F.iloc[T.fj.values].reset_index(drop=True)
for c in ["mu_max", "class_star", "fwhm_image", "magerr", "mu_class", "flags", "epoch_bad", "edge_px"]:
    T["a_" + c] = Fj[c].values
T["a_ra"] = Fj.ra.values; T["a_dec"] = Fj.dec.values
T["pointlike"] = (T.r_ext <= 0.5) & (T.r_sharp >= 0.5) & (T.r_sharp <= 1.1)        # amendment A1
T["c814_158"] = T.mag - T.r_mag_f158; T["c062_814"] = T.r_mag_f062 - T.mag
# Gaia: veto (R4) and control (6c)
dtg = decyear(np.nanmedian(Mr.mjd)) - 2016.0
gra = G.ra + np.nan_to_num(G.pmra) * dtg / 3.6e6 / np.cos(np.radians(G.dec)); gdec = G.dec + np.nan_to_num(G.pmdec) * dtg / 3.6e6
gx, gy = tan_project(gra, gdec, ra0, dec0)
T["R4"] = gaia_veto(T.rx.values, T.ry.values, gx, gy, G.phot_g_mean_mag.values)
d, i = cKDTree(np.c_[gx, gy]).query(np.c_[T.rx.values, T.ry.values], distance_upper_bound=0.3)
okg = np.isfinite(d); ii = np.where(okg, i, 0)
for c in ["source_id", "pmra", "pmdec", "pmra_error", "pmdec_error", "phot_g_mean_mag", "ruwe", "parallax", "parallax_error", "classprob_dsc_combmod_quasar", "astrometric_params_solved"]:
    T["g_" + c] = np.where(okg, G[c].values[ii], np.nan)
# ---------- rejection flags ----------
T["R1"] = (T.f_nn < R_BLEND) | (T.r_nn < R_BLEND) | (T.f_nn_at_r < R_BLEND) | (T.r_nn_at_f < R_BLEND) | T.flagbad
T["R2a"] = T.sat | (T.mag < 16.5)          # amendment A3
T["R3"] = (T.r_edge_med < EDGE_PX) | T.edgebad
T["E"] = T.a_epoch_bad
T["notie"] = ~np.isfinite(T.ddx)
# R6: F062-only against F158-only Roman positions
ex62 = np.maximum(np.nan_to_num(T.r_xstd_f062, nan=0.02) / np.sqrt(np.maximum(T.r_n_f062, 1)), 0.002); ey62 = np.maximum(np.nan_to_num(T.r_ystd_f062, nan=0.02) / np.sqrt(np.maximum(T.r_n_f062, 1)), 0.002)
ex158 = np.maximum(np.nan_to_num(T.r_xstd_f158, nan=0.02) / np.sqrt(np.maximum(T.r_n_f158, 1)), 0.002); ey158 = np.maximum(np.nan_to_num(T.r_ystd_f158, nan=0.02) / np.sqrt(np.maximum(T.r_n_f158, 1)), 0.002)
T["fdx"] = T.r_xi_f062 - T.r_xi_f158; T["fdy"] = T.r_eta_f062 - T.r_eta_f158
T["fsx"] = T.fdx / np.hypot(ex62, ex158); T["fsy"] = T.fdy / np.hypot(ey62, ey158)
T["onefilt"] = ~(np.isfinite(T.fdx))
T["R6"] = (~T.onefilt) & ((np.abs(T.fsx) > 3) | (np.abs(T.fsy) > 3))
# R7: first-to-last Roman epoch displacement against the empirical epoch-position scatter of point sources at that magnitude
E = pd.read_csv(O + "/exposures.csv"); emjd = E.groupby("epoch").mjd.mean()
ex = T[["r_xi_ep0", "r_xi_ep1", "r_xi_ep2"]].values; ey = T[["r_eta_ep0", "r_eta_ep1", "r_eta_ep2"]].values
first = np.argmax(np.isfinite(ex), 1); last = 2 - np.argmax(np.isfinite(ex[:, ::-1]), 1)
rows = np.arange(len(T))
T["edx"] = ex[rows, last] - ex[rows, first]; T["edy"] = ey[rows, last] - ey[rows, first]
T["edt"] = (emjd.values[last] - emjd.values[first]) / 365.25
T["edx_c"] = T.edx - 1e-3 * T.pmx.fillna(0) * T.edt; T["edy_c"] = T.edy - 1e-3 * T.pmy.fillna(0) * T.edt
rmag = np.where(np.isfinite(T.r_mag_f158), T.r_mag_f158, T.r_mag_f062)
T["rmag"] = rmag
pl = T.pointlike & T.star & T.used & (T.edt > 0)
bins = np.arange(16, 26.01, 0.5); cen = []; sg = []
for lo, hi in zip(bins[:-1], bins[1:]):
    m = pl & (rmag >= lo) & (rmag < hi)
    if m.sum() >= 30: cen.append(0.5 * (lo + hi)); sg.append(np.sqrt(0.5 * (mad_sigma(T.edx_c[m]) ** 2 + mad_sigma(T.edy_c[m]) ** 2)))
T["esig"] = np.interp(rmag, cen, sg)
T["rom_sig"] = T.esig / np.sqrt(2)          # amendment A5: Roman per-epoch position error at this Roman magnitude
T = significance(T, N)
T["R7"] = (T.edt > 0) & (np.hypot(T.edx_c, T.edy_c) > 4 * T.esig * np.sqrt(2) / np.sqrt(2))   # 4 sigma of the per-axis scatter
print("Roman epoch-position scatter (mas, per axis, first-to-last) against Roman mag:", dict(zip(cen, np.round(1e3 * np.array(sg), 1))))
# ---------- classes ----------
T["H"] = T.mag + 5 * np.log10(np.maximum(T.pm, 1e-3) / 1e3) + 5
T["Mms"] = ms_absmag(T.c814_158)
T["cls_HPM"] = T.pm >= 100
T["cls_WD"] = (T.c814_158 < 2.0) & (T.H > T.Mms + 12.0)
T["cls_FAST"] = (T.c814_158 < 2.0) & (T.H > T.Mms + 10.1) & (T.H <= T.Mms + 12.0)
T["cls_UCD"] = T.c814_158 >= 2.8
T.to_parquet(O + "/pm_all%s.parquet" % tag)
# ---------- cut flow: stars and galaxy control ----------
def flow(sel, label, f):
    base = sel & T.used & ~T.notie & ~T.E
    lines = ["%s: matched %d, used (rule 1) %d, with tie and epoch %d" % (label, sel.sum(), (sel & T.used).sum(), base.sum())]
    k = base.copy()
    for r in ["R1", "R2a", "R3", "R4", "R6", "R7"]:
        lines.append("   %s removes %d of %d (alone: %d)" % (r, (k & T[r]).sum(), k.sum(), (base & T[r]).sum())); k &= ~T[r]
    lines.append("   clean: %d ; S>=5: %d ; S>=5 & pm>=10 mas/yr: %d ; pm>=45: %d" % (k.sum(), (k & (T.S >= 5)).sum(), (k & (T.S >= 5) & (T.pm >= 10)).sum(), (k & (T.pm >= 45)).sum()))
    for c in ["cls_HPM", "cls_WD", "cls_FAST", "cls_UCD"]:
        lines.append("   %s: %d" % (c, (k & (T.S >= 5) & T[c]).sum()))
    f.write("\n".join(lines) + "\n"); print("\n".join(lines))
    return k
with open(O + "/cutflow%s.txt" % tag, "w") as f:
    f.write("shift %s  field offset (mas) %.1f %.1f\n" % (sh, 1e3 * off[0], 1e3 * off[1]))
    T["clean_star"] = flow(T.star & T.pointlike, "STARS (ACS mu_class=2, Roman point-like)", f)
    T["clean_gal"] = flow(T.ref, "GALAXY CONTROL (compact reference galaxies, leave-one-out)", f)
    T["clean_gal2"] = flow(T.gal & ~T.ref & (T.mag < 25), "GALAXIES, all other with F814W<25 (not a control of point sources; for scale)", f)
T.to_parquet(O + "/pm_all%s.parquet" % tag)
if tag: sys.exit()
# ---------- null control 6d: X-ray AGN with spectroscopic redshift ----------
X = pd.read_csv(W + "/ext/chandra_cosmos_xid.csv"); X = X[(X.z_spec > 0.1)]
# the optical positions in that table are rounded to 0.36"; the X-ray positions (median offset 0.06", -0.17" removed) match better
qx, qy = tan_project(X.ra, X.dec, ra0, dec0); qx = qx + 0.061; qy = qy - 0.169
d, i = cKDTree(np.c_[qx, qy]).query(np.c_[T.rx.values, T.ry.values], distance_upper_bound=1.0)
T["agn_z"] = np.where(np.isfinite(d), X.z_spec.values[np.where(np.isfinite(d), i, 0)], np.nan)
T["agn_type"] = np.where(np.isfinite(d), X.spec_type.values[np.where(np.isfinite(d), i, 0)], np.nan)
T.to_parquet(O + "/pm_all.parquet")
base = np.isfinite(T.agn_z) & T.used & ~T.notie & ~T.E
for nm, m in [("AGN z_spec>0.1, ACS point-like (mu_class=2), Roman point-like", base & T.star & T.pointlike), ("AGN z_spec>0.1, ACS galaxy class", base & T.gal)]:
    k = m & ~T.R1 & ~T.R2a & ~T.R3 & ~T.R4 & ~T.R6 & ~T.R7
    print("NULL CONTROL %s: %d matched, %d clean; S>=5: %d; S>=3: %d; median pm %.2f mas/yr; per-axis MAD of pm (%.2f, %.2f); median (%.2f, %.2f); F814W range %.1f-%.1f" % (
        nm, m.sum(), k.sum(), (k & (T.S >= 5)).sum(), (k & (T.S >= 3)).sum(), T.pm[k].median(), mad_sigma(T.pmx[k]), mad_sigma(T.pmy[k]), T.pmx[k].median(), T.pmy[k].median(), T.mag[k].min(), T.mag[k].max()))
# ---------- Gaia positive control (6c) ----------
gc = T[np.isfinite(T.g_pmra) & (T.g_ruwe < 1.4) & T.used & ~T.notie & ~T.E].copy()
gc["dpx"] = gc.pmx - gc.g_pmra; gc["dpy"] = gc.pmy - gc.g_pmdec
gc.to_csv(O + "/gaia_control.csv", index=False)
print("\nGAIA CONTROL: %d stars with Gaia pm, RUWE<1.4" % len(gc))
for lo in np.arange(13, 21, 1.0):
    m = (gc.g_phot_g_mean_mag >= lo) & (gc.g_phot_g_mean_mag < lo + 1)
    if m.sum() < 5: continue
    print("G %2.0f n=%4d  F814W med %.1f  ACS sat frac %.2f  median dpm (%.2f, %.2f) MAD (%.2f, %.2f)  median Gaia err %.2f  flagged R1 %.2f" % (
        lo, m.sum(), gc.mag[m].median(), gc.sat[m].mean(), gc.dpx[m].median(), gc.dpy[m].median(), mad_sigma(gc.dpx[m]), mad_sigma(gc.dpy[m]), np.median(np.hypot(gc.g_pmra_error[m], gc.g_pmdec_error[m]) / np.sqrt(2)), gc.R1[m].mean()))
