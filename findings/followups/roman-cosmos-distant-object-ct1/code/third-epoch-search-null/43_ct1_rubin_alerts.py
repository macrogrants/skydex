"""Third-epoch search in the public Rubin/LSST alert stream (ALeRCE API): rules B1-B6 of work/transients/followup/CT1_recovery_tolerances.txt.
 1 orbit family (bound, from 34_ct1_orbit.py) propagated with the N-body model of orbfit.py to every alert time, observer = MPC site X05
 2 per night: ALeRCE objects first seen that night within RQ arcsec of the best-fit prediction (single-night objects only)
 3 single-detection test: min over the family of  Dchi2_family(rho, rho_dot) + |alert - prediction|^2 / sigma^2  (the family's sky
   positions and Dchi2 are interpolated over its (ln rho, rho_dot) samples, Clough-Tocher); "on track" if <= 9.21, flux rule B2
 4 linkage of on-track detections on different nights (same statistic with k detections; thresholds = 99 per cent point, 2k d.o.f.)
 5 the same chain for 25 control tracks (alert positions shifted; rule B4)
 6 exact N-body 6-parameter fits (Roman positions + alerts, bound orbits by construction) for every linked set of the real track and
   of the controls, and for the on-track single detections of the real track
 7 expected number of alerts per night from the forced photometry of long-lived alert objects near the prediction (rule B5)
usage: 43_ct1_rubin_alerts.py <id> <family tag or -> <first UT date> <last UT date> <output tag> [--base-alert STN,MJD,RA,DEC,SIGMA] [--inject N]
   --base-alert: a ground-based position that is already part of the family's fit (the with-alert family), included in exact fits
   --inject N: positive control. N family orbits are given one synthetic detection on each of the three nights with most alert
               objects (real visit times, 0.12 arcsec noise) before step 3; use a separate output tag
-> work/transients/followup/CT1_third_rubin<output tag>_{nights,objects,singles,links,expected,summary}.csv and .txt; API replies are
   cached in work/transients/followup/third/alerce_cache/, every request is logged in third/queries_rubin.log"""
import sys, os, json, time, itertools, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
from astropy.time import Time
from scipy.interpolate import CloughTocher2DInterpolator
from scipy.spatial import Delaunay, cKDTree
from scipy.optimize import minimize, least_squares
from scipy.stats import chi2 as chi2d, norm
cid, ftag, d0, d1, otag = sys.argv[1:6]; ftag = "" if ftag == "-" else ftag
out = "work/transients/followup"; CACHE = out + "/third/alerce_cache"; os.makedirs(CACHE, exist_ok=True); PRE = "%s/%s_third_rubin%s" % (out, cid, otag); L = []
API = "https://api-lsst.alerce.online"; UA = {"User-Agent": "python-requests (astrometry lookup script)"}
RQ = 1500.0; PREF = 20.0; SYS = 0.10; T1 = 9.21; STN = "X05"
MAGPRED = {"g": 25.2, "r": 24.5, "i": 24.2, "z": 24.05, "y": 24.0}; FPRED = {b: 10 ** ((31.4 - m) / 2.5) for b, m in MAGPRED.items()}     # nJy (assumed colours, rule B2)
base = [a.split(",") for a in sys.argv[sys.argv.index("--base-alert") + 1:sys.argv.index("--base-alert") + 2]] if "--base-alert" in sys.argv else []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def api(path, params, ckey):
    f = "%s/%s.json" % (CACHE, ckey)
    if os.path.exists(f): return json.load(open(f))
    err = ""
    for attempt in range(5):
        try:
            t_ = time.time(); r = requests.get(API + path, params=params, headers=UA, timeout=240)
            open(out + "/third/queries_rubin.log", "a").write("%s | GET | %s | %d | %d bytes | %.1f s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), r.url, r.status_code, len(r.content), time.time() - t_))
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(f, "w")); time.sleep(0.35); return j
            err = "HTTP %d" % r.status_code
        except Exception as e: err = repr(e)[:100]
        time.sleep(4 * (attempt + 1))
    raise RuntimeError("ALeRCE request failed: %s %s" % (path, err))
# ---------------------------------------------------------------- family
F = np.load("%s/%s%s_orbit_family.npz" % (out, cid, ftag)); pf = F["p"]; dchi = F["dchi2"]; pb = F["p_best"]; t0 = float(F["t0"]); Rref = F["Rref"]; Vref = F["Vref"]
keep = dchi <= 60; pf = pf[keep]; dchi = dchi[keep]; NS = len(pf); rS, vS = of.state_from_attr(np.vstack([pf, pb[None]]), Rref, Vref)
ta = Time(d0).mjd; tb = Time(d1).mjd + 1.0; days = np.arange(ta, tb); mid = days + 0.2
eph = of.Ephem(min(ta, t0) - 5, max(tb, t0) + 5)
u_ = np.log(pf[:, 4]); w_ = pf[:, 5]; UW = np.c_[(u_ - u_.min()) / np.ptp(u_), (w_ - w_.min()) / np.ptp(w_)]; tri = Delaunay(UW); Dint = CloughTocher2DInterpolator(tri, dchi); uwtree = cKDTree(UW)
uw_step = float(np.median(uwtree.query(UW, k=2)[0][:, 1])); in9 = dchi <= 9.0; in12 = dchi <= 11.83
def fam_at(mjd_utc):
    """family sky positions (deg) at UTC MJDs from X05: arrays (nt, NS+1); last column = best-fit orbit"""
    mjd_utc = np.atleast_1d(mjd_utc); RA = np.empty((len(mjd_utc), NS + 1)); DE = np.empty_like(RA); RH = np.empty_like(RA)
    for i in range(0, len(mjd_utc), 300):
        tt = Time(mjd_utc[i:i + 300], format="mjd", scale="utc"); R, V = of.site_bary(STN, tt); ra, dec, rho = of.observe(eph, rS, vS, t0, tt.tdb.mjd, R); RA[i:i + 300] = np.degrees(ra); DE[i:i + 300] = np.degrees(dec); RH[i:i + 300] = rho
    return RA, DE, RH
def off(ra, dec, ra0, dec0): return ((ra - ra0 + 180) % 360 - 180) * np.cos(np.radians(dec0)) * 3600, (dec - dec0) * 3600
P("orbit family %s%s: %d bound samples (Dchi2<=60), %d with Dchi2<=9; search window %s .. %s; observer %s; sample spacing in normalised (ln rho, rho_dot) %.4f" % (cid, ftag, NS, in9.sum(), d0, d1, STN, uw_step))
# ---------------------------------------------------------------- nights: prediction and ALeRCE object lists
RAm, DEm, RHm = fam_at(mid); N = []; objs = []; objs_rev = []
_tt = Time(ta + tb - mid, format="mjd", scale="utc"); _R, _V = of.site_bary(STN, _tt); _rb, _vb = of.state_from_attr(pb[None], Rref, Vref); _ra, _de, _ = of.observe(eph, _rb, _vb, t0, _tt.tdb.mjd, _R); RAr = np.degrees(_ra[:, 0]); DEr = np.degrees(_de[:, 0])
COLS = ["oid", "meanra", "meandec", "firstmjd", "lastmjd", "deltamjd", "n_det", "n_forced", "class_name"]
def query_night(day, ra, dec, key):
    items = []
    for page in range(1, 60):
        j = api("/object_api/list_objects", [("ra", "%.5f" % ra), ("dec", "%.5f" % dec), ("radius", RQ), ("survey_id", "lsst"), ("firstmjd", "%.2f" % (day - 0.05)), ("firstmjd", "%.2f" % (day + 0.45)),
                                             ("page_size", 200), ("page", page), ("order_by", "firstmjd"), ("order_mode", "ASC")], "%s_%d_p%d" % (key, int(day), page))
        items += j.get("items", [])
        if not j.get("has_next") or not j.get("items"): break
    it = pd.DataFrame(items).drop_duplicates("oid") if items else pd.DataFrame(columns=COLS)
    it = it[COLS].copy(); it["night"] = int(day); it["date"] = Time(day, format="mjd").iso[:10]; return it
for k, day in enumerate(days):
    x, y = off(RAm[k, :NS][in9], DEm[k, :NS][in9], RAm[k, -1], DEm[k, -1]); ext = float(np.hypot(np.ptp(x), np.ptp(y))); rmax = float(np.hypot(x, y).max())
    it = query_night(day, RAm[k, -1], DEm[k, -1], "list%s" % ftag); objs.append(it)
    if len(it): objs_rev.append(query_night(day, RAr[k], DEr[k], "listrev%s_%s_%s" % (ftag, d0, d1)))     # control: cone around the time-reversed prediction, same night
    N.append(dict(night=int(day), date=Time(day, format="mjd").iso[:10], ra_best=RAm[k, -1], dec_best=DEm[k, -1], dist_best_au=RHm[k, -1], family_extent_arcsec=round(ext, 1), family_max_offset_arcsec=round(rmax, 1), n_objects_first_seen=len(it), n_single_night=int((it.deltamjd < 0.5).sum()) if len(it) else 0))
N = pd.DataFrame(N); O = pd.concat(objs, ignore_index=True); O["oid"] = O.oid.astype(str); O = O[O.deltamjd < 0.5].reset_index(drop=True)
Orev = pd.concat(objs_rev, ignore_index=True) if objs_rev else pd.DataFrame(columns=COLS + ["night", "date"]); Orev["oid"] = Orev.oid.astype(str); Orev = Orev[Orev.deltamjd < 0.5].reset_index(drop=True)
P("nights queried: %d; nights with alert objects first seen within %.0f arcsec of the prediction: %d; single-night objects: %d (density %.2e per arcsec2 per night with data)" % (len(N), RQ, (N.n_objects_first_seen > 0).sum(), len(O), len(O) / max(1, (N.n_objects_first_seen > 0).sum()) / (np.pi * RQ ** 2)))
P("family extent (Dchi2<=9) over the window: %.0f .. %.0f arcsec (median %.0f); largest offset of a family orbit from the best fit %.0f arcsec" % (N.family_extent_arcsec.min(), N.family_extent_arcsec.max(), N.family_extent_arcsec.median(), N.family_max_offset_arcsec.max()))
# ---------------------------------------------------------------- optional injection (positive control of steps 3-6)
NINJ = int(sys.argv[sys.argv.index("--inject") + 1]) if "--inject" in sys.argv else 0; INJ = {}
if NINJ:
    rng = np.random.default_rng(7); nts = list(O.night.value_counts().index[:3]); pick = rng.choice(np.where(dchi <= 4.0)[0], NINJ, replace=False); tsel = np.array([[rng.choice(O.firstmjd[O.night == n_].values) for n_ in nts] for _ in range(NINJ)])
    ut_ = np.unique(tsel); ra_i, de_i, _ = fam_at(ut_); add = []
    for i in range(NINJ):
        for k_, n_ in enumerate(nts):
            j = int(np.searchsorted(ut_, tsel[i, k_])); oid = "INJ%03d_%d" % (i, k_); ra_ = ra_i[j, pick[i]] + rng.normal(0, 0.12) / 3600 / np.cos(np.radians(de_i[j, pick[i]])); de_ = de_i[j, pick[i]] + rng.normal(0, 0.12) / 3600
            INJ[oid] = dict(mjd=float(tsel[i, k_]), ra=float(ra_), dec=float(de_), sample=int(pick[i])); add.append(dict(oid=oid, meanra=ra_, meandec=de_, firstmjd=tsel[i, k_], lastmjd=tsel[i, k_], deltamjd=0.0, n_det=1, n_forced=0, class_name="injected", night=int(n_), date=""))
    O = pd.concat([O, pd.DataFrame(add)], ignore_index=True); P("INJECTION: %d family orbits (Dchi2<=4), one synthetic detection each on nights %s at real visit times, position noise 0.12 arcsec per axis" % (NINJ, nts))
# ---------------------------------------------------------------- control tracks (rule B4)
x1, y1 = off(RAm[-1, -1], DEm[-1, -1], RAm[0, -1], DEm[0, -1]); mvec = np.array([x1, y1]) / np.hypot(x1, y1); nvec = np.array([-mvec[1], mvec[0]])
TR = [dict(name="real", s=np.zeros(2), rev=False)]
for a in (5, 10, 15, 20):
    for sg in (1, -1): TR.append(dict(name="perp%+d" % (sg * a), s=sg * a * 60.0 * nvec, rev=False))
for a in (5, 10, 15, 20):
    for sg in (1, -1): TR.append(dict(name="para%+d" % (sg * a), s=sg * a * 60.0 * mvec, rev=False))
TR.append(dict(name="rev", s=np.zeros(2), rev=True))
for a in (5, 10, 15, 20):
    for sg in (1, -1): TR.append(dict(name="rev_perp%+d" % (sg * a), s=sg * a * 60.0 * nvec, rev=True))
P("net motion of the best-fit prediction over the window: %.0f arcsec toward PA %.0f deg; %d control tracks" % (np.hypot(x1, y1), np.degrees(np.arctan2(mvec[0], mvec[1])) % 360, len(TR) - 1))
# ---------------------------------------------------------------- family at each alert time
FAM = {}
def need(taus):
    taus = sorted(set(np.round(taus, 4)) - set(FAM))
    if not taus: return
    ra, de, rh = fam_at(np.array(taus)); rv = ta + tb - np.array(taus); tt = Time(rv, format="mjd", scale="utc"); R, V = of.site_bary(STN, tt)
    rb, vb = of.state_from_attr(pb[None], Rref, Vref); rar, der, _ = of.observe(eph, rb, vb, t0, tt.tdb.mjd, R)
    for i, t in enumerate(taus):
        x, y = off(ra[i, :NS], de[i, :NS], ra[i, -1], de[i, -1]); FAM[t] = dict(ra_b=ra[i, -1], dec_b=de[i, -1], xy=np.c_[x, y].astype("float32"), rho_b=rh[i, -1], rev=(float(np.degrees(rar[0, 0])), float(np.degrees(der[0, 0]))))
def interp(t):
    f = FAM[t]
    if "ip" not in f: f["ip"] = CloughTocher2DInterpolator(tri, f["xy"].astype(float))
    return f["ip"]
def track_offset(t, ra, dec, tr):
    """offset (arcsec) of a position from the best-fit prediction at time t, after the control transformation"""
    f = FAM[t]; x, y = off(ra, dec, *(f["rev"] if tr["rev"] else (f["ra_b"], f["dec_b"]))); return np.array([x - tr["s"][0], y - tr["s"][1]])
def gmin(dets, uw0=None):
    """dets: list of (tau, offset(2), sigma). minimise Dchi2_family + sum |o - P|^2/sigma^2 over the family; returns (g, uw, parts)"""
    ips = [interp(d[0]) for d in dets]
    def g(uw, parts=False):
        dc = float(Dint(uw[0], uw[1]))
        if not np.isfinite(dc): return 1e12
        pr = [float((((np.asarray(ip(uw[0], uw[1])).ravel() - d[1]) / d[2]) ** 2).sum()) for ip, d in zip(ips, dets)]
        return (max(dc, 0.0), pr) if parts else max(dc, 0.0) + sum(pr)
    starts = [] if uw0 is None else list(uw0)
    c = dchi.copy()
    for d in dets: c = c + ((FAM[d[0]]["xy"] - d[1]) ** 2).sum(1) / d[2] ** 2
    starts.append(UW[int(np.argmin(c))]); best = None
    for s in starts:
        # Newton step to the preimage of the first detection (2 equations, 2 unknowns), then simplex polish of the full statistic
        uw = np.array(s, float)
        for _ in range(6):
            p0_ = np.asarray(ips[0](uw[0], uw[1])).ravel(); h = 0.3 * uw_step
            J = np.c_[(np.asarray(ips[0](uw[0] + h, uw[1])).ravel() - p0_) / h, (np.asarray(ips[0](uw[0], uw[1] + h)).ravel() - p0_) / h]
            if not np.all(np.isfinite(J)) or abs(np.linalg.det(J)) < 1e-12: break
            st = np.linalg.solve(J, dets[0][1] - p0_); st *= min(1.0, 3 * uw_step / max(1e-12, np.hypot(*st))); un = uw + st
            if not np.isfinite(Dint(un[0], un[1])): break
            uw = un
        for x0 in (uw, np.array(s, float)):
            r = minimize(g, x0, method="Nelder-Mead", options=dict(initial_simplex=x0[None, :] + np.array([[0, 0], [0.2 * uw_step, 0], [0, 0.2 * uw_step]]), xatol=1e-7, fatol=1e-4, maxiter=600))
            if best is None or r.fun < best[0]: best = (float(r.fun), r.x.copy())
    dc, pr = g(best[1], True) if best[0] < 1e11 else (np.nan, [np.nan] * len(dets))
    return best[0], best[1], dc, pr, float(uwtree.query(best[1])[0] / uw_step)
# ---------------------------------------------------------------- object-level prefilter, all tracks
need(np.r_[O.firstmjd.values.astype(float), Orev.firstmjd.values.astype(float)]); O["tau"] = np.round(O.firstmjd.astype(float), 4); Orev["tau"] = np.round(Orev.firstmjd.astype(float), 4); cand = {}                 # oid -> set of track indices
def kd12(t):
    f = FAM[t]
    if "kd" not in f: f["kd"] = cKDTree(f["xy"][in12].astype(float))
    return f["kd"]
navail = np.zeros(len(TR), int)                                 # objects within 300 arcsec of the (transformed) best-fit position: exposure of each track to alerts
for rev_, OO in ((False, O), (True, Orev)):
    for t, g_ in OO.groupby("tau"):
        kd = kd12(t)
        for ti, tr in enumerate(TR):
            if tr["rev"] != rev_: continue
            o = np.array([track_offset(t, r.meanra, r.meandec, tr) for r in g_.itertuples()]); dd, _ = kd.query(o); navail[ti] += int((np.hypot(o[:, 0], o[:, 1]) <= 300).sum())
            for oid in g_.oid.values[dd <= PREF]: cand.setdefault(oid, set()).add(ti)
P("objects within 300 arcsec of the best-fit position of each track (exposure to alerts): real %d; controls %s" % (navail[0], " ".join(map(str, navail[1:]))))
P("object-level prefilter (within %.0f arcsec of a family sample with Dchi2<=11.8 at its time): real track %d objects; control tracks %s" % (PREF, sum(0 in v for v in cand.values()), " ".join("%d" % sum(ti in v for v in cand.values()) for ti in range(1, len(TR)))))
# ---------------------------------------------------------------- detection records
bm = {"1": "g", "2": "r", "3": "i", "4": "z", "5": "y", "6": "u"}; D = []
for n_, oid in enumerate(sorted(cand)):
    if oid in INJ:
        D.append(dict(oid=oid, mjd=INJ[oid]["mjd"], ra=INJ[oid]["ra"], dec=INJ[oid]["dec"], raErr=0.1, decErr=0.1, band="i", psfFlux=900.0, psfFluxErr=180.0, snr=5.0, isNegative=False, visit=0, detector=0, ssObjectId=0, trailLength=0.0, reliability=1.0, tracks=cand[oid])); continue
    for x in api("/lightcurve_api/detections", {"oid": oid, "survey_id": "lsst"}, "det_%s" % oid):
        D.append(dict(oid=oid, mjd=x["mjd"], ra=x["ra"], dec=x["dec"], raErr=(x.get("raErr") or np.nan) * 3600, decErr=(x.get("decErr") or np.nan) * 3600, band=bm.get(str(x.get("band")), str(x.get("band"))), psfFlux=x.get("psfFlux"), psfFluxErr=x.get("psfFluxErr"),
                      snr=x.get("snr"), isNegative=bool(x.get("isNegative")), visit=x.get("visit"), detector=x.get("detector"), ssObjectId=x.get("ssObjectId"), trailLength=x.get("trailLength"), reliability=x.get("reliability"), tracks=cand[oid]))
D = pd.DataFrame(D, columns=["oid", "mjd", "ra", "dec", "raErr", "decErr", "band", "psfFlux", "psfFluxErr", "snr", "isNegative", "visit", "detector", "ssObjectId", "trailLength", "reliability", "tracks"]); D["tau"] = np.round(D.mjd.astype(float), 4); need(D.tau.values); D["night"] = np.floor(D.mjd + 0.05).astype(int)
D["sig"] = np.hypot(np.c_[D.raErr.astype(float).fillna(0.1), D.decErr.astype(float).fillna(0.1)].max(axis=1), SYS) if len(D) else []
D["flux_ok"] = [(not r.isNegative) and (r.psfFlux is not None) and (r.psfFlux > 0) and (r.band in FPRED) and (r.psfFlux < 3 * FPRED[r.band]) for r in D.itertuples()]
P("detection records fetched: %d objects, %d detections; with ssObjectId != 0: %d; bands %s; flux rule passed by %d" % (D.oid.nunique(), len(D), int((D.ssObjectId.fillna(0) != 0).sum()), D.band.value_counts().to_dict(), int(D.flux_ok.sum())))
# ---------------------------------------------------------------- single-detection test per track
S = []
for r in D.itertuples():
    for ti in sorted(r.tracks):
        tr = TR[ti]; o = track_offset(r.tau, r.ra, r.dec, tr)
        if kd12(r.tau).query(o)[0] > PREF + 5: continue
        g, uw, dc, pr, dn = gmin([(r.tau, o, r.sig)])
        S.append(dict(track=tr["name"], ti=ti, oid=r.oid, mjd=r.mjd, tau=r.tau, night=r.night, ra=r.ra, dec=r.dec, sig=r.sig, band=r.band, psfFlux=r.psfFlux, psfFluxErr=r.psfFluxErr, snr=r.snr, ssObjectId=r.ssObjectId, reliability=r.reliability, trailLength=r.trailLength,
                      flux_ok=r.flux_ok, offx=o[0], offy=o[1], g=g, dchi2_family=dc, u=uw[0], w=uw[1], rho=float(np.exp(u_.min() + uw[0] * np.ptp(u_))), rhodot=float(w_.min() + uw[1] * np.ptp(w_)), dist_to_sample_steps=dn, on_track=bool(g <= T1 and dn <= 2.0)))
SC = ["track", "ti", "oid", "mjd", "tau", "night", "ra", "dec", "sig", "band", "psfFlux", "psfFluxErr", "snr", "ssObjectId", "reliability", "trailLength", "flux_ok", "offx", "offy", "g", "dchi2_family", "u", "w", "rho", "rhodot", "dist_to_sample_steps", "on_track"]
S = pd.DataFrame(S, columns=SC); S["on_track"] = S.on_track.astype(bool); S["flux_ok"] = S.flux_ok.astype(bool); S.to_csv(PRE + "_singles_all.csv", index=False); S1 = S[S.on_track & S.flux_ok].reset_index(drop=True); S1.to_csv(PRE + "_singles.csv", index=False)
cnt = lambda df, col: [int((df[col] == tr["name"]).sum()) for tr in TR]
c_geo = cnt(S[S.on_track], "track"); c_all = cnt(S1, "track"); c_n = [int(S1[S1.track == tr["name"]].night.nunique()) for tr in TR]
P("single detections on track (geometry only): real %d; controls median %.0f, range %d..%d" % (c_geo[0], np.median(c_geo[1:]), min(c_geo[1:]), max(c_geo[1:])))
P("single detections on track (geometry + flux rule B2): real %d on %d nights; controls median %.0f, range %d..%d (nights: median %.0f, range %d..%d)" % (c_all[0], c_n[0], np.median(c_all[1:]), min(c_all[1:]), max(c_all[1:]), np.median(c_n[1:]), min(c_n[1:]), max(c_n[1:])))
if c_all[0]: P(S1[S1.ti == 0][["oid", "mjd", "band", "psfFlux", "psfFluxErr", "snr", "ra", "dec", "sig", "g", "dchi2_family", "rho", "rhodot", "ssObjectId", "reliability"]].round(6).to_string(index=False))
# ---------------------------------------------------------------- linkage (rule B3)
thr = lambda k: float(chi2d.ppf(0.99, 2 * k)); LK = []
for ti, tr in enumerate(TR):
    s = S1[S1.ti == ti].reset_index(drop=True); dets = [(r.tau, np.array([r.offx, r.offy]), r.sig) for r in s.itertuples()]; uw = s[["u", "w"]].values if len(s) else np.zeros((0, 2)); pairs = []
    for i, j in itertools.combinations(range(len(s)), 2):
        if abs(s.mjd[i] - s.mjd[j]) < 0.5: continue
        pij = np.asarray(interp(dets[j][0])(uw[i, 0], uw[i, 1])).ravel() - dets[j][1]; pji = np.asarray(interp(dets[i][0])(uw[j, 0], uw[j, 1])).ravel() - dets[i][1]
        if not (np.hypot(*pij) <= 3.0 or np.hypot(*pji) <= 3.0): continue
        g, uwb, dc, pr, dn = gmin([dets[i], dets[j]], uw0=[uw[i], uw[j], 0.5 * (uw[i] + uw[j])])
        if g <= thr(2) and dn <= 2.0: pairs.append((i, j, g))
    sets = []
    for i, j, g in pairs:                                       # greedy growth
        cur = [i, j]; gc = g
        while True:
            bestk = None
            for k in range(len(s)):
                if k in cur or any(abs(s.mjd[k] - s.mjd[c]) < 0.5 for c in cur): continue
                g2, _, _, _, dn = gmin([dets[c] for c in cur + [k]], uw0=[uw[c] for c in cur])
                if g2 <= thr(len(cur) + 1) and dn <= 2.0 and (bestk is None or g2 < bestk[1]): bestk = (k, g2)
            if bestk is None: break
            cur.append(bestk[0]); gc = bestk[1]
        key = tuple(sorted(cur))
        if key not in [x[0] for x in sets]: sets.append((key, gc))
    for key, gc in sets:
        LK.append(dict(track=tr["name"], ti=ti, k=len(key), g=round(gc, 2), threshold=round(thr(len(key)), 2), oids=";".join(s.oid[list(key)]), mjds=";".join("%.5f" % v for v in s.mjd[list(key)]), bands=";".join(s.band[list(key)]), idx=";".join(str(v) for v in key)))
LK = pd.DataFrame(LK, columns=["track", "ti", "k", "g", "threshold", "oids", "mjds", "bands", "idx"]); kmax = [int(LK[LK.ti == ti].k.max()) if (LK.ti == ti).any() else 0 for ti in range(len(TR))]; npair = [int((LK.ti == ti).sum()) for ti in range(len(TR))]
P("linked sets (>= 2 nights), interpolated statistic: real track %d sets, largest k = %d; control tracks: sets %s ; largest k %s" % (npair[0], kmax[0], " ".join(map(str, npair[1:])), " ".join(map(str, kmax[1:]))))
# ---------------------------------------------------------------- exact N-body fits
A = pd.read_csv("%s/%s_astrometry.csv" % (out, cid)); tR = A.mjd_tdb.values; RR0 = A[["roman_bary_x_au", "roman_bary_y_au", "roman_bary_z_au"]].values; ra0_ = np.radians(A.ra.values); de0_ = np.radians(A.dec.values); sg0 = np.r_[A.sig_ra.values, A.sig_dec.values]
def exact(extra, pstart):
    """extra: list of (mjd_utc, ra_deg, dec_deg, sigma_arcsec) from X05. bounded 6-parameter fit: 4 attributable terms, ln rho, f in (0,1) across the bound range of rho_dot"""
    tb_ = tR; RRx = RR0; ora = ra0_; ode = de0_; sra = A.sig_ra.values; sde = A.sig_dec.values
    if extra:
        tu = Time([e[0] for e in extra], format="mjd", scale="utc"); Rx, _ = of.site_bary(STN, tu); tb_ = np.r_[tR, tu.tdb.mjd]; RRx = np.r_[RR0, Rx]; ora = np.r_[ra0_, np.radians([e[1] for e in extra])]; ode = np.r_[de0_, np.radians([e[2] for e in extra])]
        sra = np.r_[sra, [e[3] for e in extra]]; sde = np.r_[sde, [e[3] for e in extra]]
    sg = np.r_[sra, sde]; cd = np.cos(ode)
    def lohi(p4, rho):
        n_, e_, nn_ = [b[0] for b in of.basis(np.array([p4[0]]), np.array([p4[1]]))]; w = Vref + rho * (p4[2] * e_ + p4[3] * nn_); rr = np.linalg.norm(Rref + rho * n_); b = w @ n_; c = w @ w - 2 * of.GMTOT / rr; disc = b * b - c
        return (-b - np.sqrt(max(disc, 0)), -b + np.sqrt(max(disc, 0)))
    lo, hi = lohi(pstart[:4], pstart[4]); f0 = float(np.clip((pstart[5] - lo) / (hi - lo), 0.002, 0.998)); sc = np.array([1e-7, 1e-7, 1e-9, 1e-9, 0.002, 0.02])
    def topar(q):
        p4 = pstart[:4] + q[:4] * sc[:4]; rho = pstart[4] * np.exp(q[4] * sc[4]); lo, hi = lohi(p4, rho); return np.r_[p4, rho, lo + (f0 + q[5] * sc[5]) * (hi - lo)]
    def res(q):
        r, v = of.state_from_attr(topar(q)[None], Rref, Vref); ra, dec, _ = of.observe(eph, r, v, t0, tb_, RRx); return np.r_[((ra[:, 0] - ora + np.pi) % (2 * np.pi) - np.pi) * cd, dec[:, 0] - ode] * of.ASEC / sg
    bl = np.r_[[-np.inf] * 5, (0.001 - f0) / sc[5]]; bu = np.r_[[np.inf] * 5, (0.999 - f0) / sc[5]]
    s_ = least_squares(res, np.zeros(6), bounds=(bl, bu), diff_step=1e-2, max_nfev=120); p = topar(s_.x); rs = res(s_.x) * sg; n = len(tb_); el = of.elements_helio(eph, *of.state_from_attr(p[None], Rref, Vref), t0)
    return dict(chi2=float(2 * s_.cost), p=p, resid=[(float(rs[i]), float(rs[n + i])) for i in range(len(tR), n)], a=float(el["a"][0]), e=float(el["e"][0]), inc=float(el["inc"][0]), q=float(el["q"][0]), rho=float(p[4]))
B0 = [(float(b[1]), float(b[2]), float(b[3]), float(b[4])) for b in base]; ref = exact(B0, pb); P("exact N-body reference fit (%d Roman positions%s): chi2 %.2f" % (len(A), " + %d base alert" % len(B0) if B0 else "", ref["chi2"]))
def sky(t, o, tr):
    f = FAM[t]; ra_c, dec_c = f["ra_b"], f["dec_b"]; return ra_c + o[0] / 3600 / np.cos(np.radians(dec_c)), dec_c + o[1] / 3600
def pstart_from(uw): return np.r_[pf[int(uwtree.query(uw)[1])][:4], np.exp(u_.min() + uw[0] * np.ptp(u_)), w_.min() + uw[1] * np.ptp(w_)]
EX = []
for r in S1[S1.ti == 0].itertuples():
    e = exact(B0 + [(r.mjd, r.ra, r.dec, r.sig)], pstart_from(np.array([r.u, r.w])))
    EX.append(dict(kind="single", track="real", k=1, oids=r.oid, mjds="%.5f" % r.mjd, g_interp=round(r.g, 2), dchi2_exact=round(e["chi2"] - ref["chi2"], 2), threshold=T1, resid_arcsec=";".join("%+.2f,%+.2f" % x for x in e["resid"][len(B0):]), a=round(e["a"], 1), e=round(e["e"], 3), q=round(e["q"], 1), inc=round(e["inc"], 2), rho=round(e["rho"], 3)))
for l in LK.itertuples():
    s = S1[S1.ti == l.ti].reset_index(drop=True); idx = [int(v) for v in l.idx.split(";")]; tr = TR[l.ti]; ext = []
    for i in idx:
        ra_, de_ = sky(s.tau[i], np.array([s.offx[i], s.offy[i]]), tr); ext.append((s.mjd[i], ra_, de_, s.sig[i]))
    try:
        e = exact(B0 + ext, pstart_from(np.array([s.u[idx[0]], s.w[idx[0]]])))
        EX.append(dict(kind="set", track=l.track, k=l.k, oids=l.oids, mjds=l.mjds, g_interp=l.g, dchi2_exact=round(e["chi2"] - ref["chi2"], 2), threshold=l.threshold, resid_arcsec=";".join("%+.2f,%+.2f" % x for x in e["resid"][len(B0):]), a=round(e["a"], 1), e=round(e["e"], 3), q=round(e["q"], 1), inc=round(e["inc"], 2), rho=round(e["rho"], 3)))
    except Exception as ex_: EX.append(dict(kind="set", track=l.track, k=l.k, oids=l.oids, mjds=l.mjds, g_interp=l.g, dchi2_exact=np.nan, threshold=l.threshold, resid_arcsec="exact fit failed: " + repr(ex_)[:60]))
EX = pd.DataFrame(EX); EX.to_csv(PRE + "_links.csv", index=False)
if len(EX):
    EX["linked_exact"] = EX.dchi2_exact <= EX.threshold; P("exact N-body fits (Dchi2 relative to the reference fit):"); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); P(EX.to_string(index=False))
    kx = [int(EX[(EX.kind == "set") & (EX.track == tr["name"]) & EX.linked_exact].k.max()) if ((EX.kind == "set") & (EX.track == tr["name"]) & EX.linked_exact).any() else 0 for tr in TR]
else: kx = [0] * len(TR)
if NINJ:
    rec_i = sum(1 for i in range(NINJ) if ((LK.ti == 0) & (LK.k >= 3) & LK.oids.apply(lambda o_: all(("INJ%03d_%d" % (i, k_)) in o_.split(";") for k_ in range(3)))).any()) if len(LK) else 0
    rec_x = sum(1 for i in range(NINJ) if len(EX) and ((EX.kind == "set") & (EX.track == "real") & (EX.k >= 3) & EX.linked_exact & EX.oids.apply(lambda o_: all(("INJ%03d_%d" % (i, k_)) in str(o_).split(";") for k_ in range(3)))).any())
    sing = sum(1 for o_ in INJ if ((S1.ti == 0) & (S1.oid == o_)).any()); P("INJECTION RESULT: synthetic detections found on track %d of %d; injected orbits recovered as a linked 3-night set: %d of %d (interpolated statistic), %d of %d (exact N-body fit)" % (sing, len(INJ), rec_i, NINJ, rec_x, NINJ))
nctl = sum(1 for v in kx[1:] if v >= max(kx[0], 2))
P("CLAIM RULE (B4): real track largest exactly-linked set k = %d; control tracks with a linked set of the same or larger k (k>=2): %d of %d -> %s" % (kx[0], nctl, len(TR) - 1, "ADDITIONAL EPOCH(S) SUPPORTED" if (kx[0] >= 2 and nctl <= 1) else "no claim (null or not significant)"))
# ---------------------------------------------------------------- expected alerts per night (rule B5)
EXP = []; fpc = {}
for nrow in N[N.n_objects_first_seen > 0].itertuples():
    j = api("/object_api/list_objects", [("ra", "%.5f" % nrow.ra_best), ("dec", "%.5f" % nrow.dec_best), ("radius", 180), ("survey_id", "lsst"), ("page_size", 200), ("page", 1), ("order_by", "lastmjd"), ("order_mode", "DESC")], "near%s_%d" % (ftag, nrow.night))
    it = pd.DataFrame(j.get("items", [])); rows = []
    if len(it):
        it = it.drop_duplicates("oid"); it = it[(it.n_forced >= 100) & (it.firstmjd < nrow.night - 1) & (it.lastmjd > nrow.night - 60)].copy(); it["sep"] = np.hypot(*off(it.meanra.values, it.meandec.values, nrow.ra_best, nrow.dec_best)); it = it.sort_values("sep").head(5)
        for o in it.itertuples():
            if o.oid not in fpc: fpc[o.oid] = pd.DataFrame(api("/lightcurve_api/forced-photometry", {"oid": str(o.oid), "survey_id": "lsst"}, "fp_%s" % o.oid))
            fp = fpc[o.oid]
            if len(fp): fp = fp[(fp.mjd >= nrow.night - 0.05) & (fp.mjd < nrow.night + 0.45)]; rows += [dict(visit=v.visit, mjd=v.mjd, band=bm.get(str(v.band)), err=v.psfFluxErr, oid=o.oid, sep=o.sep, sci=abs(v.scienceFlux) if v.scienceFlux is not None else np.nan) for v in fp.itertuples()]
    if not rows:
        EXP.append(dict(night=nrow.night, date=nrow.date, n_visits="unknown (no long-lived alert object with forced photometry within 180 arcsec)")); continue
    vv = pd.DataFrame(rows); vv = vv[np.isfinite(vv.err) & (vv.err > 0)]; v1 = vv.sort_values("err").groupby("visit").first().reset_index(); v1["p"] = [float(norm.sf(5 - FPRED[b] / e)) if b in FPRED else 0.0 for b, e in zip(v1.band, v1.err)]
    d = dict(night=nrow.night, date=nrow.date, n_visits=len(v1), n_ref_objects=vv.oid.nunique(), ref_sep_arcsec=round(float(vv.sep.min()), 1), expected_alerts=round(float(v1.p.sum()), 2), p_at_least_one=round(float(1 - np.prod(1 - v1.p)), 3))
    for b in "ugrizy":
        m = v1.band == b; d["n_" + b] = int(m.sum()); d["depth5_" + b] = round(float(31.4 - 2.5 * np.log10(5 * v1.err[m].median())), 2) if m.any() else np.nan
    d["on_track_real"] = int(((S1.ti == 0) & (S1.night == nrow.night)).sum()) if len(S1) else 0; EXP.append(d)
EXP = pd.DataFrame(EXP); EXP.to_csv(PRE + "_expected.csv", index=False); N = N.merge(EXP.drop(columns=["date"]), on="night", how="left"); N.to_csv(PRE + "_nights.csv", index=False)
if len(EXP) and "expected_alerts" in EXP:
    P("nights with alert data near the prediction, visits at the predicted position (from forced photometry of nearby long-lived alert objects; 5-sigma depth = 5 x smallest psfFluxErr per visit), expected alerts for the ASSUMED magnitudes %s:" % MAGPRED)
    P(EXP.to_string(index=False)); P("total expected alerts %.1f; observed on-track detections (real track, incl. chance) %d" % (EXP.expected_alerts.astype(float).sum(), c_all[0]))
pd.DataFrame(dict(track=[tr["name"] for tr in TR], objects_within_300arcsec=navail, singles_geometry=c_geo, singles_geometry_flux=c_all, nights_with_single=c_n, linked_sets_interp=npair, largest_k_interp=kmax, largest_k_exact=kx)).to_csv(PRE + "_summary.csv", index=False)
O.to_csv(PRE + "_objects.csv", index=False); open(PRE + ".txt", "w").write("\n".join(L) + "\n")
