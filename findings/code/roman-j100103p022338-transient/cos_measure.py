"""Measurements for the two COSMOS (program 1049) appearing sources C1049_T07 and C1049_T08 from the forced-photometry table written by
cls_lightcurve.py with every covering exposure (work/transients2/cls/cosmos_t/forced.csv, cutouts in cut/).
Per candidate (work/transients2/cosmos_t/<id>_*): exposures.csv (one row per detector-exposure), summary.csv (per filter and epoch: mean,
error, chi2, 3 sigma limit; gained flux = 2026-12-08 minus the mean of the two earlier epochs, 0.2 and 0.4 arcsec apertures and their
ratio), measure.txt (all of it incl. centroids and the linear motion fit of 2026-12-08), and for the entries skydex/<dir>/photometry.csv
and plot_series.json.     usage: cos_measure.py   (from the project root; no network)"""
import json, glob, os, numpy as np, pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord, get_sun
from astropy.time import Time
W = "work/transients2/cosmos_t/"; LAM = {"f062": 0.620, "f158": 1.577}
C = {"C1049_T07": (149.940998, 2.395029, "skydex/cosmos-t07/"), "C1049_T08": (150.264663, 2.394148, "skydex/cosmos-t08/")}
EP = {"2026-10-24": 1, "2026-11-12": 2, "2026-12-08": 3}
F = pd.read_csv("work/transients2/cls/cosmos_t/forced.csv"); ab = lambda x: 31.4 - 2.5 * np.log10(x)
def wm(g, c="F_ap02", e="E_ap02"):
    if not len(g): return np.nan, np.nan, np.nan, 0
    w = 1 / g[e] ** 2; m = (g[c] * w).sum() / w.sum(); return m, w.sum() ** -0.5, float((((g[c] - m) / g[e]) ** 2).sum()), len(g) - 1
for cid, (RA, DEC, D) in C.items():
    os.makedirs(D, exist_ok=True); f = F[F.id == cid].sort_values("mjd").reset_index(drop=True).copy(); L = []; P = L.append
    f["utc"] = f.start.str[:19]; f["ep"] = f.epoch.map(EP); f["sn"] = f.F_ap02 / f.E_ap02
    J = {os.path.basename(p)[:-4]: np.load(p, allow_pickle=True)["J"] for p in glob.glob("work/transients2/cls/cosmos_t/cut/%s/*.npz" % cid)}
    en = np.array([J[k] @ np.array([x, y]) if k in J and np.isfinite(x) else [np.nan, np.nan] for k, x, y in zip(f.name, f.cdx, f.cdy)]); f["dE"], f["dN"] = en[:, 0], en[:, 1]
    # exposures set aside: a jump (cosmic-ray) flag or a do-not-use pixel inside the 0.2 arcsec aperture
    f["jump"] = (f.dqor_ap02.astype("int64") & 4) > 0; f["dnu"] = f.nbad_ap02 > 0; f["use"] = ~(f.jump | f.dnu)
    cols = ["utc", "mjd", "epoch", "filt", "det", "x", "y", "exptime", "F_ap02", "E_ap02", "sn", "F_ap04", "E_ap04", "nbad_ap02", "dqor_ap02", "nbad_ap04", "dqor_ap04", "apc02", "zp_used", "nstar", "dE", "dN", "use", "name"]
    f[cols].to_csv(W + cid + "_exposures.csv", index=False, float_format="%.4f")
    sc = SkyCoord(RA * u.deg, DEC * u.deg); t3 = Time(f[f.ep == 3].mjd.mean(), format="mjd"); sun = get_sun(t3)
    P("%s  RA %.6f Dec %+.6f; forced 0.2 arcsec aperture photometry, aperture-corrected to total with stars, nJy; errors from random apertures in each cutout" % (cid, RA, DEC))
    for d, e in EP.items():
        g = f[f.ep == e]; P("epoch %d: %s to %s UT, %d detector-exposures (detectors %s; pixel positions %s)" % (e, g.utc.min(), g.utc.max()[11:], len(g), sorted(g.det.unique()),
          sorted({(int(a), int(round(b / 20) * 20), int(round(c / 20) * 20)) for a, b, c in zip(g.det, g.x, g.y)})))
    P("intervals: epoch 1 to 2 %.2f d, epoch 2 to 3 %.2f d; span of epoch 3 %.2f h" % (f[f.ep == 2].mjd.min() - f[f.ep == 1].mjd.max(), f[f.ep == 3].mjd.min() - f[f.ep == 2].mjd.max(), (f[f.ep == 3].mjd.max() - f[f.ep == 3].mjd.min()) * 24))
    P("exposures set aside (flag inside the 0.2 arcsec aperture): " + ("; ".join("%s %s WFI%02d x=%.0f y=%.0f flux %.0f+-%.0f nJy (%s)" % (r.utc, r.filt, r.det, r.x, r.y, r.F_ap02, r.E_ap02, "jump flag" if r.jump else "do-not-use pixel") for r in f[~f.use].itertuples()) or "none"))
    rows = []; vis = []
    for filt in LAM:
        for d, e in EP.items():
            g = f[(f.filt == filt) & (f.ep == e)]; gu = g[g.use]; m, s, c, dof = wm(gu); m4, s4, _, _ = wm(gu, "F_ap04", "E_ap04"); ma, sa, ca, da = wm(g)
            rows.append(dict(filt=filt, epoch=d, n=len(g), n_used=len(gu), flux=m, err=s, chi2=c, dof=dof, sn=m / s, ab=ab(m) if m > 3 * s else np.nan, ab_err=1.0857 * s / m if m > 3 * s else np.nan, lim3_ab=ab(3 * s), flux04=m4, err04=s4, flux_all=ma, err_all=sa, chi2_all=ca))
            if len(gu):
                for det, h in gu.groupby("det"):
                    mm, ss, _, _ = wm(h); vis.append(dict(visit="%s (WFI%02d)" % (d, det), utc_mid=(pd.Timestamp("1858-11-17") + pd.Timedelta(days=float(h.mjd.mean()))).strftime("%Y-%m-%d %H:%M"), mjd=h.mjd.mean(), filt=filt, wavelength_um=LAM[filt], det=det,
                                                    n_exposures=len(h), n_touching_bad_pixel=0, flux_nJy=mm, err_nJy=ss, ab=ab(mm) if mm > 0 else np.nan, ab_err=1.0857 * ss / mm if mm > 0 else np.nan))
    S = pd.DataFrame(rows); G = []
    for filt in LAM:
        g = f[(f.filt == filt) & f.use]; pre = g[g.ep < 3]; post = g[g.ep == 3]; r = dict(filt=filt)
        for a, (c, e) in (("02", ("F_ap02", "E_ap02")), ("04", ("F_ap04", "E_ap04"))):
            m0, s0, c0, d0 = wm(pre, c, e); m1, s1, _, _ = wm(post, c, e); r.update({"pre" + a: m0, "pre" + a + "_err": s0, "post" + a: m1, "post" + a + "_err": s1, "gain" + a: m1 - m0, "gain" + a + "_err": np.hypot(s0, s1)})
            if a == "02": r.update(pre_chi2=c0, pre_dof=d0, pre_lim3_ab=ab(3 * s0))
        r["gain_sn"] = r["gain02"] / r["gain02_err"]; r["gain_ab"] = ab(r["gain02"]); r["gain_ab_err"] = 1.0857 * r["gain02_err"] / r["gain02"]; r["ratio_04_02"] = r["gain04"] / r["gain02"]
        r["ratio_err"] = r["ratio_04_02"] * np.hypot(r["gain04_err"] / r["gain04"], r["gain02_err"] / r["gain02"]); G.append(r)
    G = pd.DataFrame(G); S.to_csv(W + cid + "_summary.csv", index=False, float_format="%.4f"); G.to_csv(W + cid + "_gained.csv", index=False, float_format="%.4f")
    V = pd.DataFrame(vis); V.to_csv(D + "photometry.csv", index=False, float_format="%.4f"); pd.set_option("display.width", 250)
    P(""); P("per filter and epoch (flux/err: mean of the exposures used; flux_all: all exposures; lim3: 3 sigma limit, AB):")
    P(S[["filt", "epoch", "n", "n_used", "flux", "err", "chi2", "dof", "sn", "ab", "ab_err", "lim3_ab", "flux04", "err04", "flux_all", "err_all", "chi2_all"]].round(3).to_string(index=False))
    P(""); P("gained flux = 2026-12-08 minus the mean of 2026-10-24 and 2026-11-12, same aperture (02 = 0.2 arcsec, 04 = 0.4 arcsec; both corrected to total for a point source):")
    P(G.round(3).to_string(index=False))
    P("colour of the gained flux: F062 - F158 = %.2f +- %.2f AB" % (G.gain_ab[0] - G.gain_ab[1], np.hypot(G.gain_ab_err[0], G.gain_ab_err[1])))
    w = 1 / G.ratio_err ** 2; P("0.4/0.2 arcsec ratio of the gained flux (1 for a point source): %s ; weighted mean %.2f +- %.2f" % (" ".join("%s %.2f+-%.2f" % (a, b, c) for a, b, c in zip(G.filt, G.ratio_04_02, G.ratio_err)), (G.ratio_04_02 * w).sum() / w.sum(), w.sum() ** -0.5))
    # centroids: mean offsets per filter and epoch, and the motion fit on 2026-12-08
    P(""); P("centroid offsets from the nominal position (arcsec east, north; exposures with S/N > 4):")
    for (filt, d), g in f[f.use & (f.sn > 4) & np.isfinite(f.dE)].groupby(["filt", "epoch"]):
        P("  %s %s: n %d, dE %+.3f +- %.3f, dN %+.3f +- %.3f" % (filt, d, len(g), g.dE.mean(), g.dE.std() / np.sqrt(len(g)) if len(g) > 1 else np.nan, g.dN.mean(), g.dN.std() / np.sqrt(len(g)) if len(g) > 1 else np.nan))
    def fit(c, label):
        c = c.copy(); c["t"] = (c.mjd - c.mjd.mean()) * 24; c["sig"] = np.hypot(0.106 / c.sn, 0.005); res = {}
        for ax in ("dE", "dN"):
            A = np.c_[np.ones(len(c)), c.t]; w = 1 / c.sig ** 2; cov = np.linalg.inv(A.T @ (A * w.values[:, None])); p = cov @ (A.T @ (w * c[ax])); r = c[ax] - A @ p; chi = float((w * r ** 2).sum()); s = max(1.0, np.sqrt(chi / max(len(c) - 2, 1)))
            res[ax] = (p[1], np.sqrt(cov[1, 1]) * s)
        rate = np.hypot(res["dE"][0], res["dN"][0]); lim = rate + 2 * np.hypot(res["dE"][1], res["dN"][1]) / np.sqrt(2)
        P("  %s: n %d over %.2f h (%s-%s UT): rate east %+.3f +- %.3f, north %+.3f +- %.3f arcsec/h; total %.3f, 2 sigma upper limit %.3f arcsec/h" % (label, len(c), c.t.max() - c.t.min(), c.utc.min()[11:16], c.utc.max()[11:16], res["dE"][0], res["dE"][1], res["dN"][0], res["dN"][1], rate, lim))
        return rate, lim
    P("motion on 2026-12-08 (weighted linear fit of the centroids; position error 0.106/SN arcsec with a 0.005 arcsec floor, errors scaled up if chi2 > dof):")
    c3 = f[(f.ep == 3) & f.use & (f.sn > 4) & np.isfinite(f.dE)]; out = {"both": fit(c3, "both filters")}
    for filt in LAM:
        if (c3.filt == filt).sum() >= 3: out[filt] = fit(c3[c3.filt == filt], filt + " only")
    a = c3[c3.filt == "f062"]; b = c3[c3.filt == "f158"]
    if len(a) and len(b):
        dt = (b.mjd.mean() - a.mjd.mean()) * 24; sE = np.hypot(a.dE.std() / np.sqrt(len(a)), b.dE.std() / np.sqrt(len(b))); sN = np.hypot(a.dN.std() / np.sqrt(len(a)), b.dN.std() / np.sqrt(len(b)))
        P("  F158 mean minus F062 mean: dE %+.3f +- %.3f, dN %+.3f +- %.3f arcsec over %.2f h" % (b.dE.mean() - a.dE.mean(), sE, b.dN.mean() - a.dN.mean(), sN, dt))
    json.dump({k: dict(rate=v[0], lim2=v[1]) for k, v in out.items()}, open(W + cid + "_motion.json", "w"))
    ecl = sc.barycentrictrueecliptic; P(""); P("ecliptic latitude %.2f deg, longitude %.2f deg; Galactic l %.2f b %.2f; solar elongation on 2026-12-08 %.1f deg (geocentric)" % (ecl.lat.deg, ecl.lon.deg, sc.galactic.l.deg, sc.galactic.b.deg, sc.separation(SkyCoord(sun.ra, sun.dec)).deg))
    P("name: Roman J%s%s" % (sc.ra.to_string(unit="hourangle", sep="", precision=2, pad=True), sc.dec.to_string(unit="deg", sep="", precision=1, alwayssign=True, pad=True))); P("  sexagesimal: %s" % sc.to_string("hmsdms", sep=":", precision=3))
    open(W + cid + "_measure.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L)); print()
    col = {1: "#94a3b8", 2: "#64748b", 3: "#dc2626"}; ser = []
    for (d, det), g in V.assign(date=V.visit.str[:10]).groupby(["date", "det"]):
        ser.append({"label": "%s (WFI%02d)" % (d, det), "color": col[EP[d]] if not (EP[d] == 3 and det != g.det.min()) else "#ea580c", "style": "points", "points": [[r.wavelength_um, round(r.flux_nJy, 1), round(r.err_nJy, 1)] for r in g.sort_values("wavelength_um").itertuples()]})
    json.dump(ser, open(D + "plot_series.json", "w"), indent=1)
