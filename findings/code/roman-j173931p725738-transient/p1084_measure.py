"""Measurements for the program-1084 candidates P1084_T57 (RA 265.096375 Dec +73.050169) and P1084_T60 (RA 264.882793 Dec +72.960745)
from the forced-photometry table written by cls_lightcurve.py (work/transients2/cls/p1084_t/forced.csv: up to two detector-exposures
per filter and date, every filter) and its cutouts (cut/<id>/*.npz).  Dates before 2026-10-29 are the reference dates.
Outputs (work/transients2/p1084_t/<id>/): exposures.csv (one row per detector-exposure), by_epoch.csv (per filter and date: mean flux,
error, chi2 between its exposures, detectors, AB or 3 sigma limit, flux above the reference mean), reference.csv (per filter: mean of
all reference dates and 3 sigma limit), motion.json, measure.txt; for the entry skydex/<dir>/photometry.csv and plot_series.json.
usage: p1084_measure.py <id>    (from the project root; no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob, numpy as np, pandas as pd
CID = sys.argv[1]; POS = {"P1084_T57": (265.096375, 73.050169, "skydex/p1084-t57/"), "P1084_T60": (264.882793, 72.960745, "skydex/p1084-t60/")}
RA, DEC, D = POS[CID]; W = "work/transients2/p1084_t/%s/" % CID; os.makedirs(W, exist_ok=True); os.makedirs(D, exist_ok=True); TAG = "work/transients2/cls/p1084_t/"
LAM = {"f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293, "f146": 1.464, "f158": 1.577, "f184": 1.842, "f213": 2.125}
COL = {"f087": "#2563eb", "f106": "#0d9488", "f129": "#65a30d", "f146": "#a16207", "f158": "#ea580c", "f184": "#dc2626", "f213": "#7c3aed", "f062": "#4f46e5"}
T0 = 61342.0                                             # 2026-10-29 00:00 UT; reference dates are earlier
f = pd.read_csv(TAG + "forced.csv", low_memory=False); f = f[f.id == CID].sort_values("mjd").reset_index(drop=True)
f["utc"] = f.start.str[:19]; f["date"] = f.start.str[:10]; f["ref"] = f.mjd < T0; f["sn"] = f.F_ap02 / f.E_ap02
ab = lambda x: 31.4 - 2.5 * np.log10(x)
def wm(g, c="F_ap02", e="E_ap02"):
    w = 1 / g[e] ** 2; m = (g[c] * w).sum() / w.sum(); return float(m), float(w.sum() ** -0.5), float((((g[c] - m) / g[e]) ** 2).sum()), len(g) - 1
J = {os.path.basename(p)[:-4]: np.load(p, allow_pickle=True)["J"] for p in glob.glob(TAG + "cut/%s/*.npz" % CID)}
en = np.array([J[k] @ np.array([x, y]) if k in J and np.isfinite(x) else [np.nan, np.nan] for k, x, y in zip(f.name, f.cdx, f.cdy)]); f["dE"], f["dN"] = en[:, 0], en[:, 1]
f["edge_px"] = np.minimum.reduce([f.x, f.y, 4087 - f.x, 4087 - f.y])
cols = ["utc", "mjd", "date", "filt", "prog", "det", "x", "y", "edge_px", "roll", "exptime", "F_ap02", "E_ap02", "sn", "F_ap04", "E_ap04", "nbad_ap02", "dqor_ap02", "nbad_ap04", "dqor_ap04", "apc02", "zp_used", "nstar", "dE", "dN", "exp"]
f[cols].to_csv(W + "exposures.csv", index=False, float_format="%.4f")
L = []; P = L.append
P("%s  RA %.6f Dec %+.6f; forced 0.2 arcsec aperture photometry on the calibrated images, aperture-corrected with stars of each image, nJy" % (CID, RA, DEC))
P("%d detector-exposures, %s to %s UT; programs %s; detectors %s; exposure times %s s" % (len(f), f.utc.min(), f.utc.max(), sorted(f.prog.astype(str).unique()), sorted(f.det.unique()), sorted(f.exptime.round().unique())))
P("exposures with a do-not-use pixel in the 0.2 arcsec aperture: %d of %d; with any flagged pixel: %d; flag values seen: %s; smallest distance to a detector edge: %.0f px" % ((f.nbad_ap02 > 0).sum(), len(f), (f.dqor_ap02 > 0).sum(), sorted(f.dqor_ap02.astype(int).unique()), f.edge_px.min()))
# reference level per filter
R = []
for filt, g in f[f.ref].groupby("filt"):
    m, e, c, d = wm(g); R.append(dict(filt=filt, lam_um=LAM[filt], n_exp=len(g), n_dates=g.date.nunique(), dates=" ".join(sorted(g.date.unique())), ref_nJy=m, ref_err=e, chi2=c, dof=d, lim3_ab=ab(3 * e), bound_ab=ab(max(m, 0) + 3 * e)))
R = pd.DataFrame(R); R.to_csv(W + "reference.csv", index=False, float_format="%.4f"); ref = R.set_index("filt")
rows = []
for (filt, date), g in f.groupby(["filt", "date"]):
    m, e, c, d = wm(g); m4, e4, _, _ = wm(g, "F_ap04", "E_ap04")
    r = dict(date=date, utc_mid=(pd.Timestamp("1858-11-17") + pd.Timedelta(days=float(g.mjd.mean()))).strftime("%Y-%m-%d %H:%M"), mjd=g.mjd.mean(), filt=filt, wavelength_um=LAM[filt], n_exposures=len(g),
             detectors=" ".join("WFI%02d" % x for x in sorted(g.det.unique())), n_pixel_positions=len(set(zip(g.det, (g.x // 20).astype(int), (g.y // 20).astype(int)))), n_touching_bad_pixel=int((g.nbad_ap02 > 0).sum()),
             flux_nJy=m, err_nJy=e, sn=m / e, chi2=c, dof=d, ab=ab(m) if m > 3 * e else np.nan, ab_err=1.0857 * e / m if m > 3 * e else np.nan, ab_3sig_limit=ab(3 * e), flux04_nJy=m4, err04_nJy=e4, reference_date=bool(g.ref.all()))
    if filt in ref.index:
        r["gained_nJy"] = m - ref.ref_nJy[filt]; r["gained_err"] = float(np.hypot(e, ref.ref_err[filt])); r["gained_sn"] = r["gained_nJy"] / r["gained_err"]
        r["gained_ab"] = ab(r["gained_nJy"]) if r["gained_sn"] > 3 else np.nan; r["gained_ab_err"] = 1.0857 * r["gained_err"] / r["gained_nJy"] if r["gained_sn"] > 3 else np.nan
    rows.append(r)
V = pd.DataFrame(rows).sort_values(["filt", "mjd"]); V.to_csv(W + "by_epoch.csv", index=False, float_format="%.4f"); V.to_csv(D + "photometry.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
P(""); P("reference level per filter (all exposures before 2026-10-29; lim3 = 3 sigma limit, bound = max(flux, 0) + 3 sigma):"); P(R.round(3).to_string(index=False))
P(""); P("per filter and date (gained = flux minus the reference mean of that filter):")
P(V[["date", "utc_mid", "filt", "n_exposures", "detectors", "n_pixel_positions", "flux_nJy", "err_nJy", "sn", "chi2", "dof", "ab", "ab_err", "ab_3sig_limit", "gained_nJy", "gained_err", "gained_sn", "gained_ab", "gained_ab_err"]].round(3).to_string(index=False))
# agreement between detector positions on the detection dates
det = f[~f.ref]
P(""); P("detection dates, per exposure (flux in nJy; detector; pixel position):")
for (filt, date), g in det.groupby(["filt", "date"]):
    P("  %s %s: %s" % (date, filt, "; ".join("%.0f +- %.0f (WFI%02d x %.0f y %.0f)" % (a, b, c, x, y) for a, b, c, x, y in zip(g.F_ap02, g.E_ap02, g.det, g.x, g.y))))
m, e, c, d = wm(det.assign(F_ap02=det.F_ap02 - det.groupby(["filt", "date"]).F_ap02.transform(lambda v: v.mean())))
pairs = [(g.F_ap02.iloc[0] - g.F_ap02.iloc[1]) / np.hypot(g.E_ap02.iloc[0], g.E_ap02.iloc[1]) for _, g in det.groupby(["filt", "date"]) if len(g) == 2]
P("pairs of exposures on detection dates: %d; difference in units of its error: rms %.2f, largest %.1f; chi2 %.1f for %d" % (len(pairs), np.sqrt(np.mean(np.square(pairs))), np.max(np.abs(pairs)), np.sum(np.square(pairs)), len(pairs)))
P("detectors with a detection-date exposure above 4 sigma: %s" % sorted(det[det.sn > 4].det.unique()))
# aperture ratio of the gained flux (1 for a point source)
ok = V[(~V.reference_date) & (V.gained_sn > 5)]
if len(ok):
    r4 = []
    for r in ok.itertuples():
        g = f[f.ref & (f.filt == r.filt)]; m4, e4, _, _ = wm(g, "F_ap04", "E_ap04"); r4.append(((r.flux04_nJy - m4) / r.gained_nJy, np.hypot(r.err04_nJy, e4) / r.gained_nJy))
    r4 = np.array(r4); w = 1 / r4[:, 1] ** 2; P("ratio of the gained flux in the 0.4 and 0.2 arcsec apertures (both corrected to total with stars; 1 for a point source): %.3f +- %.3f from %d filter-dates" % ((r4[:, 0] * w).sum() / w.sum(), w.sum() ** -0.5, len(r4)))
# motion: centroids of exposures above S/N 5 on and after 2026-10-29
c = f[(~f.ref) & (f.sn > 5) & np.isfinite(f.dE)].copy(); c["sig"] = np.hypot(0.106 / c.sn, 0.01); res = dict(n=len(c), utc_first=c.utc.min(), utc_last=c.utc.max(), span_days=float(c.mjd.max() - c.mjd.min()))
P(""); P("position and motion: %d exposures with S/N > 5 and a centroid, %s to %s UT (%.1f d), detectors %s" % (len(c), c.utc.min(), c.utc.max(), res["span_days"], sorted(c.det.unique())))
for ax in ("dE", "dN"):
    t = (c.mjd - c.mjd.mean()).values; A = np.c_[np.ones(len(c)), t]; w = 1 / c.sig.values ** 2; cov = np.linalg.inv(A.T @ (A * w[:, None])); p = cov @ (A.T @ (w * c[ax].values)); rr = c[ax].values - A @ p
    chi = float((w * rr ** 2).sum()); s = max(1.0, np.sqrt(chi / max(len(c) - 2, 1)))
    res[ax] = dict(offset_arcsec=float(p[0]), offset_err=float(np.sqrt(cov[0, 0]) * s), rate_arcsec_per_day=float(p[1]), rate_err=float(np.sqrt(cov[1, 1]) * s), chi2=chi, dof=len(c) - 2, rms_arcsec=float(np.std(c[ax])))
    P("  %s: mean offset from the quoted position %+.3f +- %.3f arcsec; rate %+.5f +- %.5f arcsec/day (errors scaled by %.2f); rms %.3f arcsec" % (ax, p[0], res[ax]["offset_err"], p[1], res[ax]["rate_err"], s, res[ax]["rms_arcsec"]))
rate = np.hypot(res["dE"]["rate_arcsec_per_day"], res["dN"]["rate_arcsec_per_day"]); rerr = np.hypot(res["dE"]["rate_err"], res["dN"]["rate_err"])
res["rate_arcsec_per_hour"] = float(rate / 24); res["rate_2sigma_upper_arcsec_per_hour"] = float((rate + 2 * rerr) / 24)
P("  total rate %.5f arcsec/day; 2 sigma upper bound %.5f arcsec/day = %.6f arcsec/h over %.1f days" % (rate, rate + 2 * rerr, res["rate_2sigma_upper_arcsec_per_hour"], res["span_days"]))
# within single visits (same date, same filter block): largest centroid difference between exposures of one date
wv = []
for date, g in c.groupby("date"):
    if len(g) >= 2:
        dt = (g.mjd.max() - g.mjd.min()) * 24; i, j = g.mjd.idxmin(), g.mjd.idxmax(); sh = np.hypot(g.dE[j] - g.dE[i], g.dN[j] - g.dN[i]); se = np.hypot(g.sig[i], g.sig[j]) * np.sqrt(2)
        wv.append(dict(date=date, n=len(g), hours=float(dt), shift_arcsec=float(sh), shift_err=float(se), rate_2sigma_upper_arcsec_per_hour=float((sh + 2 * se) / dt) if dt > 0 else None))
        P("  within %s: %d exposures over %.2f h; first-to-last centroid shift %.3f +- %.3f arcsec" % (date, len(g), dt, sh, se) + ("; 2 sigma bound %.3f arcsec/h" % ((sh + 2 * se) / dt) if dt > 0 else ""))
res["within_date"] = wv; json.dump(res, open(W + "motion.json", "w"), indent=1)
try:
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    sc = SkyCoord(RA * u.deg, DEC * u.deg); P(""); P("ecliptic latitude %+.1f deg; Galactic l %.1f b %+.1f deg" % (sc.barycentrictrueecliptic.lat.deg, sc.galactic.l.deg, sc.galactic.b.deg))
except Exception as ex: P("coordinates: " + repr(ex)[:80])
open(W + "measure.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
# series for the entry: flux against days since 2026-10-01 00:00 UT (MJD 61314), one series per filter
ser = []
for filt in [k for k in LAM if k in set(V.filt)]:
    g = V[V.filt == filt].sort_values("mjd")
    ser.append(dict(label=filt.upper(), color=COL[filt], style="line+points" if len(g) > 2 else "points", points=[[round(float(a) - 61314.0, 3), round(float(b), 1), round(float(e), 1)] for a, b, e in zip(g.mjd, g.flux_nJy, g.err_nJy)]))
json.dump(ser, open(D + "plot_series.json", "w"), indent=1)
