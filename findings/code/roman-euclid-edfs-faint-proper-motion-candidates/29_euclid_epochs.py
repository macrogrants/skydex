"""Field B: every further epoch that could be reached for a list of objects, put on the Roman frame with a local tie
(median offset of the catalogue's other sources within about 1 arcmin against the Roman master, using only galaxies
and Gaia stars moved back with their Gaia motions), and one straight-line
fit per object. Epochs: VISTA VHS (ESO catalogue VHS_CAT_V3, about 2012), Legacy Surveys DR10 (DECam, about 2016),
Gaia DR3 (2016.0, where a source exists), CatWISE2020 (about 2014, low weight), Euclid Q1 (2024.68), Roman (two dates).
usage: 29_euclid_epochs.py <name> <list.csv with name,fid> <out_prefix>
Output: <out_prefix>_epochs.csv (one row per object and epoch), <out_prefix>_fit.csv, <out_prefix>_fit.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
from astropy.table import Table
name = sys.argv[1]; L = pd.read_csv(sys.argv[2]); pref = sys.argv[3]; O = W + "/" + name
T0 = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid").set_index("fid")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0", "nexp", "mjd", "ext", "sharp"]); ra0, dec0 = M.ra0[0], M.dec0[0]; Mr = M[M.nexp >= 2].reset_index(drop=True)
mt = cKDTree(np.c_[Mr.xi, Mr.eta]); det = pd.read_parquet(O + "/roman_det.parquet", columns=["lab", "ie", "epoch", "xi", "eta", "sn", "filt"]); E = pd.read_csv(O + "/exposures.csv"); det["mjd"] = E.mjd.values[det.ie.values]
ESO = "https://archive.eso.org/tap_cat/sync"


G = pd.read_csv(W + "/ext/gaia_%s.csv" % name); G = G[G.pmra.notna()].reset_index(drop=True); TR = decyear(np.nanmedian(Mr.mjd))
_gx, _gy = tan_project(G.ra.values + G.pmra.values * (TR - 2016.0) / 3.6e6 / np.cos(np.radians(G.dec.values)), G.dec.values + G.pmdec.values * (TR - 2016.0) / 3.6e6, ra0, dec0); gt = cKDTree(np.c_[_gx, _gy])
RGAL = ((Mr.ext > 0.5) | (Mr.sharp < 0.5)).values          # not point-like in Roman: taken as galaxies, i.e. static


def tie(kx, ky, own, epoch, gaia_ok=True):
    """Median offset (catalogue - Roman) from sources that define a static frame: Roman-extended objects (galaxies) as
    they are, and Gaia stars moved back to the catalogue epoch with their Gaia motions. Stars without a Gaia motion are
    not used, so the mean motion of field stars does not enter. Returns ox, oy, error, n. (Amendment A10d.)"""
    d, i = mt.query(np.c_[kx, ky], distance_upper_bound=0.5); ok = np.isfinite(d) & ~own; ii = np.where(ok, i, 0)
    rx = Mr.xi.values[ii].copy(); ry = Mr.eta.values[ii].copy(); gal = RGAL[ii]
    dg, ig = gt.query(np.c_[rx, ry], distance_upper_bound=0.3); isg = np.isfinite(dg); jg = np.where(isg, ig, 0)
    rx = np.where(isg, rx - G.pmra.values[jg] * (TR - epoch) / 1e3, rx); ry = np.where(isg, ry - G.pmdec.values[jg] * (TR - epoch) / 1e3, ry)
    ok = ok & (gal | (isg & gaia_ok)) & ~(~isg & ~gal)
    if ok.sum() < 6: return 0.0, 0.0, np.nan, int(ok.sum())
    ex = kx[ok] - rx[ok]; ey = ky[ok] - ry[ok]
    return np.median(ex), np.median(ey), 1.2533 * np.sqrt(0.5 * (mad_sigma(ex) ** 2 + mad_sigma(ey) ** 2)) / np.sqrt(ok.sum()), int(ok.sum())


rows = []
for _, c in L.iterrows():
    t = T0.loc[c.fid]; X, Y = t.rx, t.ry; ra, dec = t.r_ra, t.r_dec; cd = np.cos(np.radians(dec))
    add = lambda src, ep, x, y, s, note="": rows.append(dict(name=c["name"], source=src, epoch=ep, x=x, y=y, sig=s, note=note))
    d = det[det.lab == t.rid]
    for ep, g in d.groupby("epoch"):
        w = np.clip(g.sn.values, 0, 100) ** 2
        add("Roman", decyear(g.mjd.mean()), np.average(g.xi, weights=w) - X, np.average(g.eta, weights=w) - Y, max(0.004, np.hypot(g.xi.std(), g.eta.std()) / np.sqrt(2 * len(g))), "%d detections" % len(g))
    add("Euclid VIS", decyear(t.mjd), -t.ddx, -t.ddy, np.hypot(0.008, np.hypot(t.tie_ex, t.tie_ey) / np.sqrt(2)), "galaxy tie of the search")
    # ---- Legacy Surveys DR10 ----
    b = 50.0 / 3600; t0 = time.time()
    try:
        q = requests.get("https://www.legacysurvey.org/viewer/ls-dr10/cat.fits", params=dict(ralo="%.6f" % (ra - b / cd), rahi="%.6f" % (ra + b / cd), declo="%.6f" % (dec - b), dechi="%.6f" % (dec + b)), headers=UA, timeout=120)
        log_query("ls_dr10_cat", "legacysurvey viewer cat.fits", "box %.5f %.5f 100as" % (ra, dec), q.status_code, len(q.content), time.time() - t0)
        k = Table.read(io.BytesIO(q.content)).to_pandas(); kx, ky = tan_project(k.ra.values, k.dec.values, ra0, dec0)
        ex = X - t.pmx * (decyear(t.r_mjd) - 2016.4) / 1e3; ey = Y - t.pmy * (decyear(t.r_mjd) - 2016.4) / 1e3
        dd = np.minimum(np.hypot(kx - ex, ky - ey), np.hypot(kx - X, ky - Y)); j = dd.argmin(); own = np.arange(len(k)) == j
        if dd[j] < 0.6:
            ox, oy, oe, on = tie(kx, ky, own, 2016.4, gaia_ok=False); s = k.iloc[j]          # DR10 holds Gaia stars at Gaia positions: galaxies only
            add("Legacy Surveys DR10", decyear(0.5 * (s.mjd_min + s.mjd_max)), kx[j] - ox - X, ky[j] - oy - Y, np.sqrt(0.5 * (1 / s.ra_ivar + 1 / s.dec_ivar) * 3600 ** 2 + np.nan_to_num(oe) ** 2 + 0.015 ** 2),
                "tie from %d sources, offset (%.0f, %.0f) mas; images span %.1f yr; type %s" % (on, 1e3 * ox, 1e3 * oy, (s.mjd_max - s.mjd_min) / 365.25, s.type.decode() if isinstance(s.type, bytes) else s.type))
        else: add("Legacy Surveys DR10", np.nan, np.nan, np.nan, np.nan, "no source within 0.6 arcsec of the track or of the Roman position")
    except Exception as e: add("Legacy Surveys DR10", np.nan, np.nan, np.nan, np.nan, "query failed: %s" % str(e)[:60])
    # ---- VHS ----
    try:
        k = tap_sync(ESO, "SELECT SOURCEID, RA2000, DEC2000, YMJD, JMJD, HMJD, KSMJD, JAPERMAG3, JAPERMAG3ERR, KSAPERMAG3, KSAPERMAG3ERR, MERGEDCLASS FROM safcat.VHS_CAT_V3 WHERE CONTAINS(POINT('', RA2000, DEC2000), CIRCLE('', %.6f, %.6f, %.5f)) = 1" % (ra, dec, 90 / 3600),
                     ctx="vhs_cone", timeout=180, extra={"REQUEST": "doQuery"}) if "extra" in tap_sync.__code__.co_varnames else None
        if k is None:
            t0 = time.time(); q = requests.post(ESO, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY="SELECT SOURCEID, RA2000, DEC2000, YMJD, JMJD, HMJD, KSMJD, JAPERMAG3, JAPERMAG3ERR, KSAPERMAG3, KSAPERMAG3ERR, MERGEDCLASS FROM safcat.VHS_CAT_V3 WHERE CONTAINS(POINT('', RA2000, DEC2000), CIRCLE('', %.6f, %.6f, %.5f)) = 1" % (ra, dec, 90 / 3600)), headers=UA, timeout=180)
            log_query("vhs_cone", ESO, "cone %.5f %.5f 90as" % (ra, dec), q.status_code, len(q.content), time.time() - t0); k = pd.read_csv(io.StringIO(q.text))
        kx, ky = tan_project(k.RA2000.values, k.DEC2000.values, ra0, dec0); kep = decyear(k[["YMJD", "JMJD", "HMJD", "KSMJD"]].mean(axis=1).values)
        ex = X - t.pmx * (decyear(t.r_mjd) - np.nanmedian(kep)) / 1e3; ey = Y - t.pmy * (decyear(t.r_mjd) - np.nanmedian(kep)) / 1e3
        dd = np.minimum(np.hypot(kx - ex, ky - ey), np.hypot(kx - X, ky - Y)) if len(k) else np.array([9.0]); j = dd.argmin()
        if len(k) and dd[j] < 0.7:
            own = np.arange(len(k)) == j; ox, oy, oe, on = tie(kx, ky, own, float(np.nanmedian(kep))); s = k.iloc[j]; me = np.nanmin([s.JAPERMAG3ERR, s.KSAPERMAG3ERR])
            add("VISTA VHS", kep[j], kx[j] - ox - X, ky[j] - oy - Y, np.sqrt((0.6 * 0.9 * me) ** 2 + np.nan_to_num(oe) ** 2 + 0.03 ** 2), "J %.2f Ks %.2f (Vega); tie from %d sources, offset (%.0f, %.0f) mas; field VHS sources in cone %d" % (s.JAPERMAG3, s.KSAPERMAG3, on, 1e3 * ox, 1e3 * oy, len(k)))
        else: add("VISTA VHS", np.nan, np.nan, np.nan, np.nan, "not detected (%d VHS sources within 90 arcsec, so the area is covered)" % len(k) if len(k) else "no VHS sources within 90 arcsec")
    except Exception as e: add("VISTA VHS", np.nan, np.nan, np.nan, np.nan, "query failed: %s" % str(e)[:60])
    # ---- Gaia DR3 (any source within 1 arcsec of the track at 2016.0) ----
    try:
        gx0 = ra - t.pmx * (decyear(t.r_mjd) - 2016.0) / 3.6e6 / cd; gy0 = dec - t.pmy * (decyear(t.r_mjd) - 2016.0) / 3.6e6
        g = tap_sync(GAIA, "SELECT source_id, ra, dec, ra_error, dec_error, phot_g_mean_mag, pmra, pmdec, astrometric_params_solved FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (gx0, gy0, 1.2 / 3600), ctx="gaia_epoch")
        if len(g):
            gx, gy = tan_project(g.ra.values, g.dec.values, ra0, dec0)
            add("Gaia DR3", 2016.0, gx[0] - X, gy[0] - Y, np.hypot(np.hypot(g.ra_error[0], g.dec_error[0]) / np.sqrt(2) / 1e3, 0.003), "source %d, G %.2f, params solved %d; Roman frame agrees with Gaia to about 3 mas" % (g.source_id[0], g.phot_g_mean_mag[0], g.astrometric_params_solved[0]))
        else: add("Gaia DR3", np.nan, np.nan, np.nan, np.nan, "no source")
    except Exception as e: add("Gaia DR3", np.nan, np.nan, np.nan, np.nan, "query failed: %s" % str(e)[:60])
    # ---- CatWISE2020 ----
    try:
        w = tap_sync(IRSA, "SELECT source_name, ra, dec, sigra, sigdec, meanobsmjd, w1mpro, w2mpro FROM catwise_2020 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, 2.5 / 3600), ctx="catwise_epoch")
        if len(w):
            wx, wy = tan_project(w.ra.values, w.dec.values, ra0, dec0); j = np.hypot(wx - X, wy - Y).argmin()
            add("CatWISE2020", decyear(w.meanobsmjd[j]), wx[j] - X, wy[j] - Y, np.hypot(np.hypot(w.sigra[j], w.sigdec[j]) / np.sqrt(2), 0.05), "%s W1 %.2f W2 %.2f; no local tie; not in the fit" % (w.source_name[j], w.w1mpro[j], w.w2mpro[j]))
        else: add("CatWISE2020", np.nan, np.nan, np.nan, np.nan, "no source within 2.5 arcsec")
    except Exception as e: add("CatWISE2020", np.nan, np.nan, np.nan, np.nan, "query failed: %s" % str(e)[:60])
    # ---- Hubble Source Catalog v3 ----
    try:
        t0 = time.time(); q = requests.get("https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/detailed.csv", params=dict(ra="%.6f" % ra, dec="%.6f" % dec, radius="0.001"), headers=UA, timeout=90)
        log_query("hsc_v3", "mast hsc v3", "cone %.5f %.5f" % (ra, dec), q.status_code, len(q.content), time.time() - t0)
        add("Hubble Source Catalog v3", np.nan, np.nan, np.nan, np.nan, "%d detections within 3.6 arcsec" % max(0, len(q.text.strip().splitlines()) - 1))
    except Exception as e: add("Hubble Source Catalog v3", np.nan, np.nan, np.nan, np.nan, "query failed")
    print(c["name"], "done", flush=True)
R = pd.DataFrame(rows); R.round(5).to_csv(pref + "_epochs.csv", index=False)
fits_ = []; out = []
for nm, g in R.groupby("name", sort=False):
    t = T0.loc[L.fid[L.name == nm].values[0]]
    f = g[np.isfinite(g.x) & (g.source != "CatWISE2020")]; A = np.c_[np.ones(len(f)), f.epoch - 2026.76]; w = 1 / f.sig.values ** 2
    cov = np.linalg.inv((A * w[:, None]).T @ A); px = cov @ (A * w[:, None]).T @ f.x.values; py = cov @ (A * w[:, None]).T @ f.y.values
    chi = (((f.x - A @ px) / f.sig) ** 2 + ((f.y - A @ py) / f.sig) ** 2).sum(); dof = 2 * len(f) - 4
    # the same fit without the two Roman dates and Euclid, i.e. what the earlier epochs alone say against the Roman mean position
    ro = g[g.source == "Roman"].sort_values("epoch"); r2 = (np.nan, np.nan, np.nan)
    if len(ro) == 2:
        dt = ro.epoch.values[1] - ro.epoch.values[0]; r2 = (1e3 * (ro.x.values[1] - ro.x.values[0]) / dt, 1e3 * (ro.y.values[1] - ro.y.values[0]) / dt, 1e3 * np.hypot(ro.sig.values[0], ro.sig.values[1]) / dt)
    cw = g[(g.source == "CatWISE2020") & np.isfinite(g.x)]
    fits_.append(dict(name=nm, n_epochs=len(f), sources=" + ".join(sorted(set(f.source))), first_epoch=f.epoch.min(), fit_pmx=1e3 * px[1], fit_pmy=1e3 * py[1], fit_err=1e3 * np.sqrt(cov[1, 1]), chi2=chi, dof=dof,
                      search_pmx=t.pmx, search_pmy=t.pmy, search_err=t.pm_err, roman_only_pmx=r2[0], roman_only_pmy=r2[1], roman_only_err=r2[2],
                      catwise_dev_sigma=float(np.hypot(cw.x.values[0] - (px[0] + px[1] * (cw.epoch.values[0] - 2026.76)), cw.y.values[0] - (py[0] + py[1] * (cw.epoch.values[0] - 2026.76))) / cw.sig.values[0]) if len(cw) else np.nan))
Fz = pd.DataFrame(fits_); Fz.round(3).to_csv(pref + "_fit.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60)
out.append(Fz.round(1).to_string()); out.append(""); out.append(R[np.isfinite(R.x) | R.note.str.contains("not detected|no source|failed|detections")].assign(x=lambda d: (1e3 * d.x).round(0), y=lambda d: (1e3 * d.y).round(0), sig=lambda d: (1e3 * d.sig).round(0)).round(2).to_string())
open(pref + "_fit.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
