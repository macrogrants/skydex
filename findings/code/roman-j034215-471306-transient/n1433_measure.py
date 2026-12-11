"""Measurements for candidate G1089_T01 (RA 55.566163 Dec -47.218395, program 1089) from the forced-photometry tables written by
cls_lightcurve.py: work/transients2/cls/n1433t1/forced.csv (ALL covering exposures in F062, F087, F106) and
work/transients2/cls/g1089_t01/forced.csv (up to 6 exposures per epoch in F129, F158, F184, F213), and the cutouts of both runs.
Outputs (work/transients2/n1433t1/): exposures.csv (one row per detector-exposure), by_visit.csv (per filter, visit and detector),
summary.csv (per filter: epoch-1 flux and 3 sigma limit, epoch-2 flux direct and as difference, per-detector fluxes and their
difference in sigma, 0.4/0.2 arcsec aperture ratio of the difference), motion.txt (centroids and motion limit), measure.txt (all of
it as text); and for the entry skydex/n1433t1/photometry.csv, plot_series.json.
usage: n1433_measure.py   (from the project root; no network)"""
import json, glob, os, numpy as np, pandas as pd
W = "work/transients2/n1433t1/"; D = "skydex/n1433t1/"; os.makedirs(D, exist_ok=True)
LAM = {"f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293, "f158": 1.577, "f184": 1.842, "f213": 2.125}
a = pd.read_csv("work/transients2/cls/n1433t1/forced.csv"); b = pd.read_csv("work/transients2/cls/g1089_t01/forced.csv"); b = b[~b.filt.isin(a.filt.unique())]
a["run"] = "n1433t1"; b["run"] = "g1089_t01"; f = pd.concat([a, b], ignore_index=True).sort_values("mjd").reset_index(drop=True)
f["utc"] = f.start.str[:19]; f["ep"] = np.where(f.mjd < 61355, 1, 2)
f["visit"] = np.where(f.ep == 2, "2026-11-16/17", np.where(f.mjd < 61349.80, "2026-11-05 a", "2026-11-05 b"))
ab = lambda x: 31.4 - 2.5 * np.log10(x)
def wm(g, c="F_ap02", e="E_ap02"):
    w = 1 / g[e] ** 2; m = (g[c] * w).sum() / w.sum(); return m, w.sum() ** -0.5, float((((g[c] - m) / g[e]) ** 2).sum()), len(g) - 1
# sky-frame centroid offsets (arcsec east, north) from the cutout Jacobians
J = {}
for run in ("n1433t1", "g1089_t01"):
    for p in glob.glob("work/transients2/cls/%s/cut/G1089_T01/*.npz" % run): J[os.path.basename(p)[:-4]] = np.load(p, allow_pickle=True)["J"]
key = f.name if "name" in f.columns and f.name.notna().all() else f.exp + "_wfi" + f.det.astype(str).str.zfill(2) + "_" + f.filt
en = np.array([J[k] @ np.array([x, y]) if k in J and np.isfinite(x) else [np.nan, np.nan] for k, x, y in zip(key, f.cdx, f.cdy)]); f["dE"], f["dN"] = en[:, 0], en[:, 1]
f["sn"] = f.F_ap02 / f.E_ap02
cols = ["utc", "mjd", "visit", "filt", "det", "x", "y", "exptime", "F_ap02", "E_ap02", "sn", "F_ap04", "E_ap04", "nbad_ap02", "dqor_ap02", "nbad_ap04", "apc02", "zp_used", "nstar", "dE", "dN", "exp"]
f[cols].to_csv(W + "exposures.csv", index=False, float_format="%.4f")
L = []; P = L.append
P("G1089_T01  RA 55.566163 Dec -47.218395; forced 0.2 arcsec aperture photometry, aperture-corrected, nJy; errors from random apertures in each cutout")
P("epoch 1: %s to %s UT (%d detector-exposures, detectors %s);  visit a %s-%s, visit b %s-%s" % (f[f.ep == 1].utc.min(), f[f.ep == 1].utc.max(), (f.ep == 1).sum(), sorted(f[f.ep == 1].det.unique()),
  f[f.visit == "2026-11-05 a"].utc.min()[11:16], f[f.visit == "2026-11-05 a"].utc.max()[11:16], f[f.visit == "2026-11-05 b"].utc.min()[11:16], f[f.visit == "2026-11-05 b"].utc.max()[11:16]))
P("epoch 2: %s to %s UT (%d detector-exposures, detectors %s); span %.2f h" % (f[f.ep == 2].utc.min(), f[f.ep == 2].utc.max(), (f.ep == 2).sum(), sorted(f[f.ep == 2].det.unique()), (f[f.ep == 2].mjd.max() - f[f.ep == 2].mjd.min()) * 24))
P("interval between the last epoch-1 exposure and the first epoch-2 exposure: %.2f d" % (f[f.ep == 2].mjd.min() - f[f.ep == 1].mjd.max()))
P("exposures with any do-not-use pixel in the 0.2 arcsec aperture: %d of %d; in the 0.4 arcsec aperture: %d" % ((f.nbad_ap02 > 0).sum(), len(f), (f.nbad_ap04 > 0).sum()))
P("distinct detector pixel positions (rounded to 20 px): epoch 1 %s ; epoch 2 %s" % (sorted({(int(d), int(round(x / 20) * 20), int(round(y / 20) * 20)) for d, x, y in zip(f[f.ep == 1].det, f[f.ep == 1].x, f[f.ep == 1].y)}),
  sorted({(int(d), int(round(x / 20) * 20), int(round(y / 20) * 20)) for d, x, y in zip(f[f.ep == 2].det, f[f.ep == 2].x, f[f.ep == 2].y)})))
rows = []; vis = []
for filt in LAM:
    g = f[f.filt == filt]; g1 = g[g.ep == 1]; g2 = g[g.ep == 2]
    m1, e1, c1, d1 = wm(g1); m2, e2, c2, d2 = wm(g2); r = dict(filt=filt, lam_um=LAM[filt], n1=len(g1), f1=m1, e1=e1, chi2_1=c1, lim3_ab=ab(3 * e1), n2=len(g2), f2=m2, e2=e2, chi2_2=c2, dof2=d2, sn2=m2 / e2, ab2=ab(m2), ab2_err=1.0857 * e2 / m2,
                                       diff=m2 - m1, diff_err=np.hypot(e1, e2))
    r["sn_diff"] = r["diff"] / r["diff_err"]; r["ab_diff"] = ab(r["diff"]) if r["diff"] > 0 else np.nan; r["ab_diff_err"] = 1.0857 * r["diff_err"] / r["diff"]
    for det in (2, 5):
        h = g2[g2.det == det]
        if len(h): r["f2_wfi%02d" % det], r["e2_wfi%02d" % det], _, _ = wm(h); r["n2_wfi%02d" % det] = len(h)
    if "f2_wfi05" in r: r["det_diff_sigma"] = (r["f2_wfi02"] - r["f2_wfi05"]) / np.hypot(r["e2_wfi02"], r["e2_wfi05"])
    m14, e14, _, _ = wm(g1, "F_ap04", "E_ap04"); m24, e24, _, _ = wm(g2, "F_ap04", "E_ap04"); r["diff04"] = m24 - m14; r["diff04_err"] = np.hypot(e14, e24); r["ratio_04_02"] = r["diff04"] / r["diff"]; r["ratio_err"] = r["diff04_err"] / r["diff"]
    rows.append(r)
    for v, h in g.groupby(["visit", "det"]):
        m, e, c, d = wm(h); vis.append(dict(visit="%s (WFI%02d)" % v, utc_mid=(pd.Timestamp("1858-11-17") + pd.Timedelta(days=float(h.mjd.mean()))).strftime("%Y-%m-%d %H:%M"), mjd=h.mjd.mean(), filt=filt, wavelength_um=LAM[filt], det=v[1],
                                         n_exposures=len(h), n_touching_bad_pixel=int((h.nbad_ap02 > 0).sum()), flux_nJy=m, err_nJy=e, ab=ab(m) if m > 0 else np.nan, ab_err=1.0857 * e / m if m > 0 else np.nan))
S = pd.DataFrame(rows); S.to_csv(W + "summary.csv", index=False, float_format="%.4f"); V = pd.DataFrame(vis); V.to_csv(W + "by_visit.csv", index=False, float_format="%.4f"); V.to_csv(D + "photometry.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 250)
P(""); P("per filter (f1/e1: 2026-11-05 mean; lim3: 3 sigma limit AB; f2/e2: 2026-11-16/17 mean; diff = f2 - f1):")
P(S[["filt", "n1", "f1", "e1", "chi2_1", "lim3_ab", "n2", "f2", "e2", "chi2_2", "dof2", "sn2", "ab2", "ab2_err", "diff", "diff_err", "sn_diff", "ab_diff", "ab_diff_err"]].round(3).to_string(index=False))
P(""); P("epoch 2 by detector, and the ratio of the 0.4 to the 0.2 arcsec aperture difference fluxes (1 for a point source; both are corrected to total with stars):")
P(S[["filt", "n2_wfi02", "f2_wfi02", "e2_wfi02", "n2_wfi05", "f2_wfi05", "e2_wfi05", "det_diff_sigma", "diff04", "diff04_err", "ratio_04_02", "ratio_err"]].round(3).to_string(index=False))
w = 1 / S.ratio_err ** 2; P("weighted mean aperture ratio over filters: %.3f +- %.3f" % ((S.ratio_04_02 * w).sum() / w.sum(), w.sum() ** -0.5))
m1 = (S.f1 / S.e1); P("epoch-1 fluxes in units of their errors: %s ; mean %.2f (a negative mean = local background over-subtracted by the 1-2 arcsec annulus in this crowded field)" % (" ".join("%.1f" % x for x in m1), m1.mean()))
P(""); P("per visit and detector:"); P(V.round(3).to_string(index=False))
# motion: epoch-2 centroids of exposures with S/N > 5
c = f[(f.ep == 2) & (f.sn > 5) & np.isfinite(f.dE)].copy(); c["t"] = (c.mjd - c.mjd.mean()) * 24; c["sig"] = 0.106 / c.sn  # ~ FWHM / (2.35 S/N), FWHM 0.25 arcsec
P(""); P("motion within epoch 2: %d exposures with S/N > 5 and a centroid, %s to %s UT (%.2f h), detectors %s, filters %s" % (len(c), c.utc.min()[11:16], c.utc.max()[11:16], c.t.max() - c.t.min(), sorted(c.det.unique()), sorted(c.filt.unique())))
res = {}
for ax in ("dE", "dN"):
    A = np.c_[np.ones(len(c)), c.t]; w = 1 / c.sig ** 2; cov = np.linalg.inv(A.T @ (A * w.values[:, None])); p = cov @ (A.T @ (w * c[ax])); r = c[ax] - A @ p; chi = float((w * r ** 2).sum()); s = max(1.0, np.sqrt(chi / (len(c) - 2)))
    res[ax] = (p[1], np.sqrt(cov[1, 1]) * s, p[0], r.std(), chi)
    P("  %s: mean offset %+.4f arcsec, rate %+.4f +- %.4f arcsec/h (errors scaled by %.2f), rms about the fit %.4f arcsec" % (ax, p[0], p[1], np.sqrt(cov[1, 1]) * s, s, r.std()))
rate = np.hypot(res["dE"][0], res["dN"][0]); rerr = np.hypot(res["dE"][0] * res["dE"][1], res["dN"][0] * res["dN"][1]) / max(rate, 1e-9); lim = rate + 2 * max(rerr, np.hypot(res["dE"][1], res["dN"][1]) / np.sqrt(2))
P("  total rate %.4f arcsec/h; 2 sigma upper limit %.4f arcsec/h" % (rate, lim))
for det in (2, 5):
    h = c[c.det == det]; P("  WFI%02d: n %d, mean dE %+.4f +- %.4f, dN %+.4f +- %.4f arcsec" % (det, len(h), h.dE.mean(), h.dE.std() / np.sqrt(len(h)), h.dN.mean(), h.dN.std() / np.sqrt(len(h))))
import astropy.units as u
from astropy.coordinates import SkyCoord
sc = SkyCoord(55.566163 * u.deg, -47.218395 * u.deg); P("ecliptic latitude %.1f deg, longitude %.1f deg; Galactic l %.2f b %.2f" % (sc.barycentrictrueecliptic.lat.deg, sc.barycentrictrueecliptic.lon.deg, sc.galactic.l.deg, sc.galactic.b.deg))
P("IAU-style name: Roman J%s" % sc.to_string("hmsdms", sep="", precision=2, pad=True).replace(" ", "").replace("+", "+")); P("  truncated: %s" % sc.to_string("hmsdms", sep=":", precision=3))
open(W + "motion.txt", "w").write("\n".join(L[-9:]) + "\n"); open(W + "measure.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
col = {"2026-11-05 a (WFI02)": "#94a3b8", "2026-11-05 b (WFI02)": "#64748b", "2026-11-16/17 (WFI02)": "#dc2626", "2026-11-16/17 (WFI05)": "#ea580c"}
lab = {"2026-11-05 a (WFI02)": "2026-11-05 15-17 UT (WFI02)", "2026-11-05 b (WFI02)": "2026-11-05 21-23 UT (WFI02)", "2026-11-16/17 (WFI02)": "2026-11-16/17 (WFI02)", "2026-11-16/17 (WFI05)": "2026-11-16/17 (WFI05)"}
ser = [{"label": lab[k], "color": col[k], "style": "points", "points": [[r.wavelength_um, round(r.flux_nJy, 1), round(r.err_nJy, 1)] for r in g.sort_values("wavelength_um").itertuples()]} for k, g in V.groupby("visit") if k in col]
json.dump(ser, open(D + "plot_series.json", "w"), indent=1); print([(s["label"], len(s["points"])) for s in ser])
