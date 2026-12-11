"""Measurements for the program-1020 candidates C1020_T16 (RA 140.951956 Dec +26.979311) and C1020_T14 (RA 140.911679 Dec +26.927392)
from the forced-photometry table written by cls_lightcurve.py (work/transients2/cls/vet4/forced.csv: every covering exposure, all seven
filters, both dates) and its cutouts (cut/<id>/*.npz).
Outputs (work/transients2/c1020_t/<id>/): exposures.csv (one row per detector-exposure), by_visit.csv (per filter, date and
detector/dither), summary.csv (per filter: epoch-1 flux and 3 sigma limit, epoch-2 flux, gained flux, per-dither and per-detector
fluxes, 0.4/0.2 arcsec aperture ratio of the gained flux), motion.txt, measure.txt; and for the entry skydex/<dir>/photometry.csv,
plot_series.json.     usage: c1020_measure.py <id>    (from the project root; no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob, numpy as np, pandas as pd
CID = sys.argv[1]; POS = {"C1020_T16": (140.951956, 26.979311, "skydex/c1020-t16/"), "C1020_T14": (140.911679, 26.927392, "skydex/c1020-t14/")}
RA, DEC, D = POS[CID]; W = "work/transients2/c1020_t/%s/" % CID; os.makedirs(W, exist_ok=True); os.makedirs(D, exist_ok=True)
LAM = {"f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293, "f158": 1.577, "f184": 1.842, "f213": 2.125}
f = pd.read_csv("work/transients2/cls/vet4/forced.csv"); f = f[f.id == CID].sort_values("mjd").reset_index(drop=True)
f["utc"] = f.start.str[:19]; f["ep"] = np.where(f.mjd < 61342, 1, 2); f["date"] = np.where(f.ep == 1, "2026-10-24", "2026-11-01")
# dither label: detector + coarse pixel position
f["dith"] = ["WFI%02d x=%d y=%d" % (d, round(x / 100) * 100, round(y / 100) * 100) for d, x, y in zip(f.det, f.x, f.y)]
ab = lambda x: 31.4 - 2.5 * np.log10(x)
def wm(g, c="F_ap02", e="E_ap02"):
    w = 1 / g[e] ** 2; m = (g[c] * w).sum() / w.sum(); return m, w.sum() ** -0.5, float((((g[c] - m) / g[e]) ** 2).sum()), len(g) - 1
J = {os.path.basename(p)[:-4]: np.load(p, allow_pickle=True)["J"] for p in glob.glob("work/transients2/cls/vet4/cut/%s/*.npz" % CID)}
en = np.array([J[k] @ np.array([x, y]) if k in J and np.isfinite(x) else [np.nan, np.nan] for k, x, y in zip(f.name, f.cdx, f.cdy)]); f["dE"], f["dN"] = en[:, 0], en[:, 1]
f["sn"] = f.F_ap02 / f.E_ap02
cols = ["utc", "mjd", "date", "filt", "det", "x", "y", "dith", "exptime", "F_ap02", "E_ap02", "sn", "F_ap04", "E_ap04", "nbad_ap02", "dqor_ap02", "nbad_ap04", "dqor_ap04", "apc02", "zp_used", "nstar", "dE", "dN", "exp"]
f[cols].to_csv(W + "exposures.csv", index=False, float_format="%.4f")
L = []; P = L.append
P("%s  RA %.6f Dec %+.6f; forced 0.2 arcsec aperture photometry, aperture-corrected, nJy; errors from random apertures in each cutout" % (CID, RA, DEC))
for ep in (1, 2):
    g = f[f.ep == ep]; P("epoch %d: %s to %s UT (%d detector-exposures of %.0f s, detectors %s; span %.2f h)" % (ep, g.utc.min(), g.utc.max(), len(g), g.exptime.median(), sorted(g.det.unique()), (g.mjd.max() - g.mjd.min()) * 24))
    P("   detector pixel positions: %s" % sorted(g.dith.unique()))
P("interval between the mid-times of the two epochs: %.2f d" % (f[f.ep == 2].mjd.mean() - f[f.ep == 1].mjd.mean()))
P("exposures with any do-not-use pixel in the 0.2 arcsec aperture: %d of %d; with any flagged pixel (dq != 0): %d; flag values seen: %s" % ((f.nbad_ap02 > 0).sum(), len(f), (f.dqor_ap02 > 0).sum(), sorted(f.dqor_ap02.unique())))
rows = []; vis = []
dl2 = sorted(f[f.ep == 2].dith.unique())
for filt in LAM:
    g = f[f.filt == filt]; g1 = g[g.ep == 1]; g2 = g[g.ep == 2]
    m1, e1, c1, d1 = wm(g1); m2, e2, c2, d2 = wm(g2)
    r = dict(filt=filt, lam_um=LAM[filt], n1=len(g1), f1=m1, e1=e1, sn1=m1 / e1, chi2_1=c1, lim3_ab=ab(3 * e1), n2=len(g2), f2=m2, e2=e2, chi2_2=c2, dof2=d2, sn2=m2 / e2, ab2=ab(m2) if m2 > 0 else np.nan, ab2_err=1.0857 * e2 / m2 if m2 > 0 else np.nan,
             lim3_ab2=ab(3 * e2), diff=m2 - m1, diff_err=np.hypot(e1, e2))
    r["sn_diff"] = r["diff"] / r["diff_err"]; r["ab_diff"] = ab(r["diff"]) if r["diff"] > 0 else np.nan; r["ab_diff_err"] = 1.0857 * r["diff_err"] / r["diff"] if r["diff"] > 0 else np.nan
    for k, dd in enumerate(dl2):
        h = g2[g2.dith == dd]
        if len(h): r["f2_d%d" % k], r["e2_d%d" % k] = float(h.F_ap02.iloc[0]), float(h.E_ap02.iloc[0])
    m14, e14, _, _ = wm(g1, "F_ap04", "E_ap04"); m24, e24, _, _ = wm(g2, "F_ap04", "E_ap04"); r["f1_04"] = m14; r["f2_04"] = m24; r["diff04"] = m24 - m14; r["diff04_err"] = np.hypot(e14, e24)
    r["ratio_04_02"] = r["diff04"] / r["diff"] if r["diff"] > 0 else np.nan; r["ratio_err"] = r["diff04_err"] / r["diff"] if r["diff"] > 0 else np.nan
    rows.append(r)
    for v, h in g.groupby(["date", "dith"]):
        m, e, c, d = wm(h); vis.append(dict(visit="%s (%s)" % v, utc_mid=(pd.Timestamp("1858-11-17") + pd.Timedelta(days=float(h.mjd.mean()))).strftime("%Y-%m-%d %H:%M"), mjd=h.mjd.mean(), filt=filt, wavelength_um=LAM[filt], det=int(h.det.iloc[0]),
                                            x=h.x.mean(), y=h.y.mean(), n_exposures=len(h), n_touching_bad_pixel=int((h.nbad_ap02 > 0).sum()), dq_or=int(np.bitwise_or.reduce(h.dqor_ap02.astype(int).values)), flux_nJy=m, err_nJy=e, ab=ab(m) if m > 0 else np.nan, ab_err=1.0857 * e / m if m > 0 else np.nan))
S = pd.DataFrame(rows); S.to_csv(W + "summary.csv", index=False, float_format="%.4f"); V = pd.DataFrame(vis); V.to_csv(W + "by_visit.csv", index=False, float_format="%.4f"); V.to_csv(D + "photometry.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 250)
P(""); P("per filter (f1/e1: 2026-10-24 mean; lim3: 3 sigma limit AB; f2/e2: 2026-11-01 mean; diff = f2 - f1 = flux gained):")
P(S[["filt", "n1", "f1", "e1", "sn1", "chi2_1", "lim3_ab", "n2", "f2", "e2", "chi2_2", "dof2", "sn2", "ab2", "ab2_err", "diff", "diff_err", "sn_diff", "ab_diff", "ab_diff_err"]].round(3).to_string(index=False))
P(""); P("epoch 2 per detector position (%s), and the ratio of the 0.4 to the 0.2 arcsec aperture gained fluxes (1 for a point source; both corrected to total with stars):" % "; ".join("d%d = %s" % (k, d) for k, d in enumerate(dl2)))
dc = [c for c in S.columns if c.startswith("f2_d") or c.startswith("e2_d")]
P(S[["filt"] + sorted(dc, key=lambda c: (c[-1], c[0] == "e")) + ["diff04", "diff04_err", "ratio_04_02", "ratio_err"]].round(3).to_string(index=False))
ok = S[S.sn_diff > 5]; w = 1 / ok.ratio_err ** 2
if len(ok): P("weighted mean aperture ratio over the filters with a gained flux above 5 sigma (%s): %.3f +- %.3f" % (",".join(ok.filt), (ok.ratio_04_02 * w).sum() / w.sum(), w.sum() ** -0.5))
# agreement between the detector positions at epoch 2
for a in range(len(dl2)):
    for b in range(a + 1, len(dl2)):
        if "f2_d%d" % b in S:
            z = (S["f2_d%d" % a] - S["f2_d%d" % b]) / np.hypot(S["e2_d%d" % a], S["e2_d%d" % b]); P("difference d%d - d%d in sigma per filter: %s ; chi2 %.1f for %d" % (a, b, " ".join("%+.1f" % v for v in z), (z ** 2).sum(), z.notna().sum()))
# summed significance per dither over the bluest four filters
for k, dd in enumerate(dl2):
    q = S[S.filt.isin(["f062", "f087", "f106", "f129"])]; ww = 1 / q["e2_d%d" % k] ** 2; P("  %s: F062+F087+F106+F129 combined S/N %.1f (each: %s)" % (dd, (q["f2_d%d" % k] * ww).sum() / np.sqrt(ww.sum()), " ".join("%.1f" % v for v in q["f2_d%d" % k] / q["e2_d%d" % k])))
P("epoch-1 fluxes in units of their errors: %s ; mean %.2f" % (" ".join("%.1f" % x for x in S.sn1), S.sn1.mean()))
P(""); P("per date and detector position:"); P(V.round(3).to_string(index=False))
# motion within epoch 2
snmin = 4.0 if CID == "C1020_T16" else 8.0
c = f[(f.ep == 2) & (f.sn > snmin) & np.isfinite(f.dE)].copy(); c["t"] = (c.mjd - c.mjd.mean()) * 24; c["sig"] = np.hypot(0.106 / c.sn, 0.005)
P(""); P("motion within epoch 2: %d exposures with S/N > %.0f and a centroid, %s to %s UT (%.2f h), detectors %s, filters %s" % (len(c), snmin, c.utc.min()[11:16], c.utc.max()[11:16], c.t.max() - c.t.min(), sorted(c.det.unique()), sorted(c.filt.unique())))
res = {}
for ax in ("dE", "dN"):
    A = np.c_[np.ones(len(c)), c.t]; w = 1 / c.sig ** 2; cov = np.linalg.inv(A.T @ (A * w.values[:, None])); p = cov @ (A.T @ (w * c[ax])); r = c[ax] - A @ p; chi = float((w * r ** 2).sum()); s = max(1.0, np.sqrt(chi / (len(c) - 2)))
    res[ax] = (p[1], np.sqrt(cov[1, 1]) * s)
    P("  %s: mean offset %+.4f arcsec, rate %+.4f +- %.4f arcsec/h (errors scaled by %.2f), rms about the fit %.4f arcsec" % (ax, p[0], p[1], np.sqrt(cov[1, 1]) * s, s, r.std()))
rate = np.hypot(res["dE"][0], res["dN"][0]); lim = rate + 2 * np.hypot(res["dE"][1], res["dN"][1]) / np.sqrt(2)
P("  total rate %.4f arcsec/h; 2 sigma upper limit %.4f arcsec/h" % (rate, lim))
json.dump(dict(rate=rate, lim2=lim, dE=res["dE"], dN=res["dN"], n=len(c), span_h=float(c.t.max() - c.t.min())), open(W + "motion.json", "w"))
import astropy.units as u
from astropy.coordinates import SkyCoord
sc = SkyCoord(RA * u.deg, DEC * u.deg); P("ecliptic latitude %.1f deg, longitude %.1f deg; Galactic l %.2f b %.2f" % (sc.barycentrictrueecliptic.lat.deg, sc.barycentrictrueecliptic.lon.deg, sc.galactic.l.deg, sc.galactic.b.deg))
P("IAU-style: %s" % sc.to_string("hmsdms", sep=":", precision=3))
open(W + "measure.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
col = ["#94a3b8", "#64748b", "#dc2626", "#ea580c", "#b45309"]; ser = []
for k, (v, g) in enumerate(V.groupby("visit")):
    ser.append({"label": v.replace(" x=", ", x ").replace(" y=", " y "), "color": col[k % 5], "style": "points", "points": [[r.wavelength_um, round(r.flux_nJy, 1), round(r.err_nJy, 1)] for r in g.sort_values("wavelength_um").itertuples()]})
json.dump(ser, open(D + "plot_series.json", "w"), indent=1); print([(s["label"], len(s["points"])) for s in ser])
