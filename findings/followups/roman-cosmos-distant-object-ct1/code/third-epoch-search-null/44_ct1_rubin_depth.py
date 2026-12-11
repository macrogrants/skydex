"""Would a Rubin alert have been expected? Per-visit noise at the candidate's predicted position and the expected number of alerts
(amended rule B5, see CT1_recovery_tolerances.txt, amendment B5a).
The forced photometry of long-lived alert objects near the prediction lists every visit that covered them (time, band, psfFluxErr on
the difference image). These reference objects are bright (scienceFlux 1e4-1e5 nJy), so their own photon noise inflates psfFluxErr.
 1 per band, fit  psfFluxErr^2 = sigma_sky^2 + k * scienceFlux  (visits with >= 3 reference objects; k = median slope per band)
 2 per visit, sigma_sky = sqrt(median over its reference objects of psfFluxErr^2 - k * scienceFlux)
 3 validation: psfFluxErr of faint single-night alerts (detection records fetched for up to NVAL per night, nearest to the prediction)
   against sigma_sky of the same visit
 4 expected alerts per night: sum over visits of P(N(F_pred / sigma_sky, 1) >= 5) for the ASSUMED magnitudes of rule B2 and for the
   same magnitudes shifted by -0.3 .. +0.9 mag; Poisson probability of the observed number
usage: 44_ct1_rubin_depth.py <id> <output tag of 43_ct1_rubin_alerts.py> <family tag or ->
-> work/transients/followup/<id>_third_rubin<tag>_expected_v2.csv, _visits.csv, _depth.txt"""
import sys, os, json, time, numpy as np, pandas as pd, requests
from scipy.stats import norm, poisson
cid, otag, ftag = sys.argv[1:4]; ftag = "" if ftag == "-" else ftag; out = "work/transients/followup"; CACHE = out + "/third/alerce_cache"; PRE = "%s/%s_third_rubin%s" % (out, cid, otag); L = []; NVAL = 12
API = "https://api-lsst.alerce.online"; UA = {"User-Agent": "python-requests (astrometry lookup script)"}
MAGPRED = {"g": 25.2, "r": 24.5, "i": 24.2, "z": 24.05, "y": 24.0}; bm = {"1": "g", "2": "r", "3": "i", "4": "z", "5": "y", "6": "u"}
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def api(path, params, ckey):
    f = "%s/%s.json" % (CACHE, ckey)
    if os.path.exists(f): return json.load(open(f))
    for attempt in range(5):
        try:
            t_ = time.time(); r = requests.get(API + path, params=params, headers=UA, timeout=240)
            open(out + "/third/queries_rubin.log", "a").write("%s | GET | %s | %d | %d bytes | %.1f s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), r.url, r.status_code, len(r.content), time.time() - t_))
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(f, "w")); time.sleep(0.35); return j
        except Exception: pass
        time.sleep(4 * (attempt + 1))
    raise RuntimeError("ALeRCE request failed: " + path)
N = pd.read_csv(PRE + "_nights.csv"); N = N[N.n_objects_first_seen > 0].reset_index(drop=True); O = pd.read_csv(PRE + "_objects.csv", dtype={"oid": str}); S1 = pd.read_csv(PRE + "_singles.csv", dtype={"oid": str})
off = lambda ra, dec, ra0, dec0: np.hypot((ra - ra0) * np.cos(np.radians(dec0)) * 3600, (dec - dec0) * 3600)
# ---------------- reference objects and their forced photometry
rows = []
for n in N.itertuples():
    j = api("/object_api/list_objects", [("ra", "%.5f" % n.ra_best), ("dec", "%.5f" % n.dec_best), ("radius", 180), ("survey_id", "lsst"), ("page_size", 200), ("page", 1), ("order_by", "lastmjd"), ("order_mode", "DESC")], "near%s_%d" % (ftag, n.night))
    it = pd.DataFrame(j.get("items", []))
    if not len(it): continue
    it = it.drop_duplicates("oid"); it = it[(it.n_forced >= 100) & (it.firstmjd < n.night - 1) & (it.lastmjd > n.night - 60)].copy(); it["sep"] = off(it.meanra.values, it.meandec.values, n.ra_best, n.dec_best); it = it.sort_values("sep").head(5)
    for o in it.itertuples():
        fp = pd.DataFrame(api("/lightcurve_api/forced-photometry", {"oid": str(o.oid), "survey_id": "lsst"}, "fp_%s" % o.oid))
        if not len(fp): continue
        fp = fp[(fp.mjd >= n.night - 0.05) & (fp.mjd < n.night + 0.45)]
        rows += [dict(night=n.night, visit=v.visit, mjd=v.mjd, band=bm.get(str(v.band)), err=v.psfFluxErr, sci=v.scienceFlux, detector=v.detector, oid=str(o.oid), sep=o.sep) for v in fp.itertuples()]
R = pd.DataFrame(rows); R = R[np.isfinite(R.err) & (R.err > 0) & np.isfinite(R.sci)].reset_index(drop=True); R["sci"] = R.sci.clip(lower=0)
P("reference objects (long-lived alert objects within 180 arcsec of the prediction, forced photometry): %d objects, %d visit measurements on %d nights; scienceFlux %.0f .. %.0f nJy (median %.0f)" % (R.oid.nunique(), len(R), R.night.nunique(), R.sci.min(), R.sci.max(), R.sci.median()))
# ---------------- 1 photon-noise slope per band
K = {}
for b, g in R.groupby("band"):
    sl = []
    for v, gg in g.groupby("visit"):
        if len(gg) >= 3 and np.ptp(gg.sci) > 5000: sl.append(np.polyfit(gg.sci.values, gg.err.values ** 2, 1)[0])
    K[b] = float(np.median(sl)) if len(sl) >= 5 else np.nan
    P("   band %s: %d visits with >= 3 reference objects; slope d(err^2)/d(scienceFlux) median %.2f nJy (16-84 per cent %.2f .. %.2f)" % ((b, len(sl), K[b]) + tuple(np.percentile(sl, [16, 84]))) if len(sl) >= 5 else "   band %s: too few visits with >= 3 reference objects for a slope (%d): slope taken from the other bands" % (b, len(sl)))
kmed = float(np.nanmedian(list(K.values()))) if np.isfinite(list(K.values())).any() else 0.0; K = {b: (k if np.isfinite(k) and k > 0 else max(kmed, 0.0)) for b, k in K.items()}
R["sky2"] = R.err ** 2 - R.band.map(K) * R.sci; R["sky2"] = np.maximum(R.sky2, (0.5 * R.err) ** 2)
Vv = R.groupby(["night", "visit"]).agg(mjd=("mjd", "first"), band=("band", "first"), n_ref=("oid", "nunique"), err_min=("err", "min"), sky=("sky2", lambda v: float(np.sqrt(np.median(v))))).reset_index()
# ---------------- 3 validation against the errors of faint single-night alerts in the same visits
val = []
for n in N.itertuples():
    o = O[(O.night == n.night) & (O.n_det == 1)].copy()
    if not len(o): continue
    o["sep"] = off(o.meanra.values, o.meandec.values, n.ra_best, n.dec_best); o = o.sort_values("sep").head(NVAL)
    for r in o.itertuples():
        for x in api("/lightcurve_api/detections", {"oid": r.oid, "survey_id": "lsst"}, "det_%s" % r.oid):
            val.append(dict(night=n.night, oid=r.oid, visit=x.get("visit"), band=bm.get(str(x.get("band"))), alert_err=x.get("psfFluxErr"), alert_flux=x.get("psfFlux"), alert_sci=x.get("scienceFlux"), snr=x.get("snr"), sep=r.sep, ssObjectId=x.get("ssObjectId"), reliability=x.get("reliability")))
Va = pd.DataFrame(val)
if len(Va):
    Va = Va.merge(Vv[["visit", "sky", "err_min", "n_ref"]], on="visit", how="left"); Va.to_csv(PRE + "_depth_validation.csv", index=False); m = Va.sky.notna() & (Va.alert_sci.abs() < 5000) & (Va.alert_err > 0)
    P("validation: %d single-night alerts fetched (nearest to the prediction, up to %d per night); %d are faint (|scienceFlux| < 5000 nJy) and in a visit with reference photometry" % (len(Va), NVAL, m.sum()))
    if m.sum():
        q = (Va.alert_err[m] / Va.sky[m]); q2 = (Va.alert_err[m] / Va.err_min[m])
        P("   alert psfFluxErr / sigma_sky (this script): median %.2f (16-84 per cent %.2f .. %.2f);   alert psfFluxErr / smallest reference psfFluxErr (rule B5 as first declared): median %.2f (%.2f .. %.2f)" % ((q.median(),) + tuple(np.percentile(q, [16, 84])) + (q2.median(),) + tuple(np.percentile(q2, [16, 84]))))
        for b, g in Va[m].groupby("band"): P("   band %s: n %d, ratio to sigma_sky median %.2f; alert S/N (psfFlux/psfFluxErr) min %.2f median %.2f; 'snr' field min %.2f" % (b, len(g), (g.alert_err / g.sky).median(), (g.alert_flux.abs() / g.alert_err).min(), (g.alert_flux.abs() / g.alert_err).median(), g.snr.min()))
        scale = float(q.median())
    else: scale = 1.0
    P("   alerts with ssObjectId != 0 among them: %d of %d; smallest |psfFlux|/psfFluxErr of any fetched alert: %.2f (the alert threshold)" % (int((Va.ssObjectId.fillna(0) != 0).sum()), len(Va), float((Va.alert_flux.abs() / Va.alert_err).min())))
else: scale = 1.0
Vv["sigma"] = Vv.sky * scale
# visits evidenced in the alert stream: at least one single-night alert object of the queried cone was first seen in that visit
ot = np.sort(O.firstmjd.values.astype(float)); i_ = np.searchsorted(ot, Vv.mjd.values - 1e-4); j_ = np.searchsorted(ot, Vv.mjd.values + 1e-4); Vv["n_alert_objects"] = j_ - i_; Vv.to_csv(PRE + "_visits.csv", index=False)
P("visits covering the reference objects: %d; of these with at least one single-night alert object of the queried cone first seen in the same visit (i.e. evidenced in the alert stream): %d. per night: %s" % (len(Vv), (Vv.n_alert_objects > 0).sum(), "; ".join("%d: %d of %d" % (n_, (g_.n_alert_objects > 0).sum(), len(g_)) for n_, g_ in Vv.groupby("night"))))
P("noise adopted per visit: sigma_sky x %.2f (the validation ratio)" % scale)
# ---------------- 4 expected alerts
SH = [-0.3, 0.0, 0.3, 0.6, 0.9]; E = []
for n in N.itertuples():
    v = Vv[Vv.night == n.night]; d = dict(night=n.night, date=n.date, n_visits=len(v), on_track_real=int((S1[S1.ti == 0].night == n.night).sum()) if len(S1) else 0)
    for b in "ugrizy":
        mm = v.band == b; d["n_" + b] = int(mm.sum()); d["depth5_" + b] = round(float(31.4 - 2.5 * np.log10(5 * v.sigma[mm].median())), 2) if mm.any() else np.nan
    d["n_visits_in_alert_stream"] = int((v.n_alert_objects > 0).sum())
    for sh in SH:
        p = np.array([float(norm.sf(5 - 10 ** ((31.4 - MAGPRED[b] - sh) / 2.5) / s)) if b in MAGPRED else 0.0 for b, s in zip(v.band, v.sigma)]); d["expected_%+.1f" % sh] = round(float(p.sum()), 2); d["expected_stream_%+.1f" % sh] = round(float(p[(v.n_alert_objects > 0).values].sum()), 2)
    E.append(d)
E = pd.DataFrame(E); E.to_csv(PRE + "_expected_v2.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
P("nights with Rubin alert data at the predicted position: %d; visits %d. 5-sigma point-source depth of the median visit per band, and expected alerts for the assumed magnitudes %s shifted by the stated amount (positive = fainter):" % (len(E), E.n_visits.sum(), MAGPRED))
P(E.to_string(index=False)); nobs = int(E.on_track_real.sum())
for sh in SH:
    mu = float(E["expected_stream_%+.1f" % sh].sum()); mu_all = float(E["expected_%+.1f" % sh].sum())
    P("   magnitudes shifted by %+.1f: expected alerts %.2f in the visits evidenced in the alert stream (%.2f if every visit had produced alerts); observed on track %d; Poisson P(<= %d) = %.3f, P(>= %d) = %.3f" % (sh, mu, mu_all, nobs, nobs, poisson.cdf(nobs, mu), max(nobs, 1), poisson.sf(max(nobs, 1) - 1, mu)))
P("the model is an UPPER bound on the expectation: detector gaps and vignetting at the exact position (the reference objects are up to %.0f arcsec away), the real-bogus selection, association of a detection with an existing object, and the true colours (the magnitudes are assumed)." % R.sep.max())
open(PRE + "_depth.txt", "w").write("\n".join(L) + "\n")
