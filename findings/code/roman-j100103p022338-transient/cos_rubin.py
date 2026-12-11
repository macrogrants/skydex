"""Rubin (LSST) alert records at the two COSMOS candidates, from the public ALeRCE broker (anonymous, read-only).
Fetches the diaObject list within 5 arcsec and the light curve (alert detections and forced photometry on difference images) of each
object, saves the raw JSON under work/transients2/cosmos_t/rubin/, and writes per-night, per-band weighted means (nJy and AB), the
earliest detection, the position of the detections against the Roman position, and a drift fit over the span of the detections.
usage: cos_rubin.py [--offline]  -> work/transients2/cosmos_t/rubin/<id>_rubin.txt, <id>_rubin_nightly.csv, <id>_rubin_points.csv"""
import os, sys, json, datetime, numpy as np, pandas as pd
W = "work/transients2/cosmos_t/rubin/"; os.makedirs(W, exist_ok=True); API = "https://api-lsst.alerce.online/"; UA = {"User-Agent": "python-requests"}
C = {"C1049_T07": (149.940998, 2.395029), "C1049_T08": (150.264663, 2.394148)}; BAND = {6: "u", 1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}
def get(path, params, cache):
    if "--offline" in sys.argv and os.path.exists(cache): return json.load(open(cache))
    import requests
    r = requests.get(API + path, params=params, headers=UA, timeout=(15, 120)); r.raise_for_status(); open(cache, "wb").write(r.content)
    open(W + "queries.log", "a").write("%s GET %s %s -> %d, %d bytes\n" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), API + path, json.dumps(params), r.status_code, len(r.content))); return r.json()
def wmean(f, e, clip=False):
    """weighted mean, error, chi2, number clipped (clip: points more than 6 sigma from the median are dropped; they are counted)"""
    f = np.asarray(f, float); e = np.asarray(e, float); k = np.abs(f - np.median(f)) <= 6 * np.maximum(e, 1.4826 * np.median(np.abs(f - np.median(f)))) if clip and len(f) > 3 else np.ones(len(f), bool)
    f, e = f[k], e[k]; w = 1 / e ** 2; m = (f * w).sum() / w.sum(); return m, 1 / np.sqrt(w.sum()), (((f - m) / e) ** 2).sum(), int((~k).sum())
ab = lambda f: 31.4 - 2.5 * np.log10(f)
dt = lambda mjd: pd.to_datetime(mjd + 2400000.5, unit="D", origin="julian")
for cid, (ra, dec) in C.items():
    L = []; P = lambda s: (L.append(s), print(s))
    o = get("object_api/list_objects", dict(ra=ra, dec=dec, radius=5.0, survey="lsst", page_size=200, page=1), W + cid + "_objects.json")["items"]
    P("%s: ALeRCE LSST diaObjects within 5 arcsec: %d" % (cid, len(o)))
    for it in o:
        oid = it["oid"]; sep = np.hypot((it["meanra"] - ra) * np.cos(np.radians(dec)), it["meandec"] - dec) * 3600
        P("  diaObject %s: %.2f arcsec from the Roman position; %d alert detections, %d forced measurements; first MJD %.4f, last MJD %.4f; broker stamp classifier '%s' (%s, p = %.2f)" % (oid, sep, it["n_det"], it.get("n_forced", 0), it["firstmjd"], it["lastmjd"], it.get("class_name"), it.get("classifier_name"), it.get("probability") or np.nan))
        lc = get("lightcurve_api/lightcurve", dict(oid=oid, survey_id="lsst"), W + "%s_%s_lightcurve.json" % (cid, oid))
        d = pd.DataFrame(lc["detections"]); f = pd.DataFrame(lc.get("forced_photometry") or [])
        d["b"] = d.band.map(BAND); d["night"] = np.floor(d.mjd).astype(int); d["utc"] = pd.to_datetime(d.mjd + 2400000.5, unit="D", origin="julian").dt.strftime("%Y-%m-%dT%H:%M:%S")
        d["dE"] = (d.ra - ra) * np.cos(np.radians(dec)) * 3600; d["dN"] = (d.dec - dec) * 3600; d["eE"] = d.raErr * 3600; d["eN"] = d.decErr * 3600
        d = d.sort_values("mjd"); P("    detections: %s to %s UT (MJD as given by the broker); bands %s; ssObjectId values %s; negative detections %d" % (d.utc.iloc[0], d.utc.iloc[-1], d.b.value_counts().to_dict(), sorted(d.ssObjectId.unique().tolist()), int(d.isNegative.sum())))
        e1 = d.iloc[0]; P("    earliest alert: %s UT, band %s, difference flux %.0f +- %.0f nJy (AB %.2f), S/N %.1f" % (e1.utc, e1.b, e1.psfFlux, e1.psfFluxErr, ab(e1.psfFlux), e1.snr))
        g = d[d.psfFlux / d.psfFluxErr > 5]; x, ex, _, _ = wmean(g.dE.values, np.maximum(g.eE.values, 0.01)); y, ey, _, _ = wmean(g.dN.values, np.maximum(g.eN.values, 0.01))
        P("    position of the alert detections minus the Roman position (S/N > 5, n = %d): east %+.3f +- %.3f, north %+.3f +- %.3f arcsec (formal; rms scatter %.3f, %.3f)" % (len(g), x, ex, y, ey, g.dE.std(), g.dN.std()))
        t = (g.mjd.values - g.mjd.mean()) * 24; rates = []
        for v, ev in ((g.dE.values, np.maximum(g.eE.values, 0.01)), (g.dN.values, np.maximum(g.eN.values, 0.01))):
            A = np.vstack([np.ones_like(t), t]).T; w = 1 / ev ** 2; cov = np.linalg.inv((A * w[:, None]).T @ A); p = cov @ ((A * w[:, None]).T @ v); chi = (((v - A @ p) / ev) ** 2).sum(); sc = max(1.0, np.sqrt(chi / (len(t) - 2))); rates.append((p[1], np.sqrt(cov[1, 1]) * sc))
        tot = np.hypot(rates[0][0], rates[1][0]); et = np.hypot(rates[0][1], rates[1][1])
        P("    drift over %.2f d: east %+.5f +- %.5f, north %+.5f +- %.5f arcsec/h (errors scaled by the scatter); total %.5f, 2 sigma upper limit %.4f arcsec/h" % ((g.mjd.max() - g.mjd.min()), rates[0][0], rates[0][1], rates[1][0], rates[1][1], tot, tot + 2 * et))
        rows = []
        for src, t_ in (("alert", d), ("forced", f)):
            if not len(t_): continue
            t_ = t_.copy(); t_["b"] = t_.band.map(BAND); t_["night"] = np.floor(t_.mjd).astype(int)
            t_ = t_[np.isfinite(t_.psfFlux.astype(float)) & (t_.psfFluxErr.astype(float) > 0)]
            for (n_, b_), q in t_.groupby(["night", "b"]):
                m, e, chi, nc = wmean(q.psfFlux.values.astype(float), q.psfFluxErr.values.astype(float), clip=True)
                rows.append(dict(source=src, night_mjd=n_, date=str(dt(n_ + 0.5).date()), band=b_, n=len(q), n_clipped=nc, utc_first=dt(q.mjd.min()).strftime("%H:%M"), utc_last=dt(q.mjd.max()).strftime("%H:%M"), mjd_mean=q.mjd.mean(), flux_njy=m, err_njy=e, chi2=chi, sn=m / e, ab=ab(m) if m > 0 else np.nan, lim3_ab=ab(3 * e)))
        N = pd.DataFrame(rows).sort_values(["source", "mjd_mean"]); N.to_csv(W + cid + "_rubin_nightly.csv", index=False, float_format="%.4f")
        keep = ["mjd", "utc", "b", "psfFlux", "psfFluxErr", "snr", "scienceFlux", "scienceFluxErr", "dE", "dN", "eE", "eN", "visit", "detector", "ssObjectId", "isNegative"]; d[[k for k in keep if k in d.columns]].to_csv(W + cid + "_rubin_points.csv", index=False, float_format="%.5f")
        if len(f): P("    forced photometry on difference images: %d measurements, MJD %.3f to %.3f (%s to %s), columns %s" % (len(f), f.mjd.min(), f.mjd.max(), dt(f.mjd.min()).date(), dt(f.mjd.max()).date(), [c for c in f.columns if "lux" in c]))
        P("    per UT date and band (difference flux, weighted mean; nJy; n_clipped = measurements more than 6 sigma from the median, left out):"); P("      " + N[["source", "date", "utc_first", "utc_last", "band", "n", "n_clipped", "flux_njy", "err_njy", "sn", "ab", "lim3_ab", "chi2"]].round(2).to_string(index=False).replace("\n", "\n      "))
    # was Rubin alerting in this part of the sky before 2026-12-06?  First/last alert dates of every diaObject within 3 arcmin
    a = []
    for page in range(1, 30):
        j = get("object_api/list_objects", dict(ra=ra, dec=dec, radius=180.0, survey="lsst", page_size=200, page=page, order_by="lastmjd", order_mode="DESC"), W + "%s_area_p%d.json" % (cid, page)); a += j["items"]
        if not j.get("has_next") or not j["items"]: break
    a = pd.DataFrame(a)
    if len(a):
        fm = np.floor(a.firstmjd).astype(int); lm = np.floor(a.lastmjd).astype(int); days = sorted(set(fm) | set(lm)); pre = [x for x in days if x < 61380]
        P("  Rubin alert objects within 3 arcmin: %d; UT dates on which one of them has its first or last alert: %s" % (len(a), ", ".join(str(dt(x + 0.5).date()) for x in days)))
        P("  dates before 2026-12-06 among them: %d (latest %s); alerts on a date show that Rubin observed there on that date, they do not give a limit at the candidate's position" % (len(pre), str(dt(max(pre) + 0.5).date()) if pre else "none"))
    open(W + cid + "_rubin.txt", "w").write("\n".join(L) + "\n")
