"""Known-object and earlier-report checks for the two-visit object of field r141 (rule (e) of
work/movers/r141/RULES_r141_vetting_2026-12-11.txt). Read-only public queries; replies cached under work/movers/r141/known/.
 1 JPL sb_ident with Roman as observer (heliocentric state from JPL Horizons, -211 relative to the Sun) at the mid-time of each
   visit, +-0.25 deg around the object. Path control: objects also present in the earlier stare-wide query must agree in position.
 2 MPC orbit file of distant objects (MPCORB/Distant.txt), two-body propagation to both visits, seen from Roman.
   Path control: 131696 (2001 XT254) and 523730 (2014 OH394) at the positions where the search detected them.
 3 IMCCE SkyBoT cone search (geocentric; radius 600 arcsec covers the Earth-L2 parallax beyond 3 au) at both visits. Control: 131696.
 4 MPC isolated-tracklet file (2026 observations near the searched stares): allowed orbits (delta chi2 <= 11.8 of the joint fit)
   propagated to every ITF observation within 3 deg, geocentric.
 5 Published program-1020 list (skydex_repo/findings/code/roman-1020-kbo-candidates/*.csv, read-only).
usage: 24_r141_known.py -> work/movers/r141/known_checks.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, time, datetime, re, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of, l2lib, mlib
from astropy.time import Time
OUT = mlib.W + "/r141"; KD = OUT + "/known"; os.makedirs(KD, exist_ok=True); UA = {"User-Agent": "python-requests"}; AU = of.AU; L = []; now = lambda: datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UT")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def hvec(cmd, center, jd_tdb, name):
    f = "%s/%s.txt" % (KD, name); tx = open(f).read() if os.path.exists(f) else None
    for k in range(4):
        if tx is not None: break
        try:
            r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", OBJ_DATA="NO", MAKE_EPHEM="YES", CSV_FORMAT="YES", COMMAND="'%s'" % cmd, EPHEM_TYPE="VECTORS", CENTER="'%s'" % center,
                             TLIST="'%s'" % " ".join("%.9f" % j for j in jd_tdb), REF_PLANE="FRAME", REF_SYSTEM="ICRF", VEC_TABLE="2", OUT_UNITS="KM-S"), headers=UA, timeout=120); r.raise_for_status()
            if "$$SOE" in r.text: tx = r.text; open(f, "w").write(tx)
        except Exception as e: print("horizons attempt failed:", repr(e)[:100], flush=True)
        time.sleep(3)
    if tx is None: return None
    return np.array([[float(x) for x in l.split(",")[2:8]] for l in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().splitlines()])
def sep(ra1, dec1, ra2, dec2): return np.hypot((np.asarray(ra1) - ra2) * np.cos(np.radians(dec2)), np.asarray(dec1) - dec2) * 3600
D = pd.read_csv(OUT + "/input_r141.csv"); D["visit"] = np.r_[0, np.cumsum(np.diff(D.mjd_utc.values) > 1.0)]; V = []
for v, g in D.groupby("visit"):
    t = g.mjd_utc.values; tm = t.mean(); cd = np.cos(np.radians(g.dec.mean())); A = np.c_[np.ones(len(t)), (t - tm) * 24]; cx = np.linalg.lstsq(A, g.ra.values * cd * 3600, rcond=None)[0]; cy = np.linalg.lstsq(A, g.dec.values * 3600, rcond=None)[0]
    V.append(dict(mjd=tm, ra=cx[0] / cd / 3600, dec=cy[0] / 3600, rE=cx[1], rN=cy[1], t=Time(tm, format="mjd", scale="utc")))
TV = Time([v["mjd"] for v in V], format="mjd", scale="utc"); HR = hvec("-211", "500@10", TV.tdb.jd, "roman_helio_visits"); RH = HR[:, :3] / AU; VH = HR[:, 3:] * 86400 / AU
for v in V: P("visit %s: RA %.5f Dec %+.5f, rate (%+.3f, %+.3f) arcsec/h" % (v["t"].isot[:19], v["ra"], v["dec"], v["rE"], v["rN"]))
# ---------------------------------------------------------------- 1 sb_ident
P("== 1 JPL sb_ident, Roman as observer (Horizons heliocentric state), +-0.25 deg; match rule: within 600 arcsec and 0.5 arcsec/h")
for k, v in enumerate(V):
    T = l2lib.sb_ident(v["ra"], v["dec"], v["t"], 0.25, RH[k], VH[k], "%s/sbident_obj_visit%d.json" % (KD, k + 1))
    if T is None: P("visit %d: sb_ident NOT CHECKED (query failed)" % (k + 1)); continue
    qt = json.load(open("%s/sbident_obj_visit%d.json" % (KD, k + 1))).get("_query_time_utc", "?")[:16]; T["sep"] = sep(T.ra, T.dec, v["ra"], v["dec"]); T["dv"] = np.hypot(T.ra_rate - v["rE"], T.dec_rate - v["rN"]); T = T.sort_values("sep")
    m = T[(T.sep < 600) & (T.dv < 0.5)]; P("visit %d (queried %s UT): %d known objects in the box; within 600 arcsec: %d; MATCH (600 arcsec and 0.5 arcsec/h): %d" % (k + 1, qt, len(T), (T.sep < 600).sum(), len(m)))
    P("   nearest in position: " + "; ".join("%s %.0f arcsec V %.1f rate (%+.1f, %+.1f)" % (r.name, r.sep, r.V, r.ra_rate, r.dec_rate) for r in T.head(4).itertuples()))
    P("   nearest in rate:     " + "; ".join("%s dv %.1f arcsec/h at %.0f arcsec" % (r.name, r.dv, r.sep) for r in T.sort_values("dv").head(3).itertuples()))
    P("   slowest in the box:  " + "; ".join("%s %.1f arcsec/h at %.0f arcsec" % (r.name, np.hypot(r.ra_rate, r.dec_rate), r.sep) for r in T.assign(sp=np.hypot(T.ra_rate, T.dec_rate)).sort_values("sp").head(3).itertuples()))
    old = "%s/known/sbident_%s.json" % (mlib.W, ("1020_1024_r141", "1020_1101_r141")[k])
    if os.path.exists(old):
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        jo = json.load(open(old)); o = {r[0]: SkyCoord(r[1], r[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg)) for r in jo.get("data_second_pass") or []}; common = [n for n in T.name if n in o]
        if common:
            dd = [sep(T[T.name == n].ra.values[0], T[T.name == n].dec.values[0], o[n].ra.deg, o[n].dec.deg) - 0 for n in common]
            P("   path control: %d objects also in the stare-wide query of %s (different query time within the visit, metadata observer); position differences %.1f to %.1f arcsec (their motion between the two query times is not removed)" % (len(common), jo.get("_query_time_utc", "?")[:16], np.min(dd), np.max(dd)))
        else: P("   path control: no object in common with the stare-wide query (box too small)")
# ---------------------------------------------------------------- 2 MPC Distant.txt
P("== 2 MPC orbit file of distant objects (Distant.txt), two-body propagation, seen from Roman; match rule: within 120 arcsec on both dates")
def unpack_epoch(s):
    c = {"I": 1800, "J": 1900, "K": 2000}[s[0]]; d = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55; return Time("%04d-%02d-%02d" % (c + int(s[1:3]), d(s[3]), d(s[4])), scale="tt").tt.mjd
def kep_pos(el, mjd_tt):
    """heliocentric equatorial position (au) at TT MJD from elements dict of arrays (a, e, i, node, peri, M, n, epoch)"""
    M = np.radians(el["M"] + el["n"] * (mjd_tt - el["epoch"])); e = el["e"]; E = M.copy()
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = el["a"] * (np.cos(E) - e); y = el["a"] * np.sqrt(1 - e * e) * np.sin(E); O, w, i = np.radians(el["node"]), np.radians(el["peri"]), np.radians(el["i"])
    X = (np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(i)) * x + (-np.cos(O) * np.sin(w) - np.sin(O) * np.cos(w) * np.cos(i)) * y
    Y = (np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(i)) * x + (-np.sin(O) * np.sin(w) + np.cos(O) * np.cos(w) * np.cos(i)) * y
    Zc = np.sin(w) * np.sin(i) * x + np.cos(w) * np.sin(i) * y; eps = np.radians(23.4392911); return np.c_[X, Y * np.cos(eps) - Zc * np.sin(eps), Y * np.sin(eps) + Zc * np.cos(eps)]
def radec_from(el, t, Robs):
    mj = t.tt.mjd; lt = np.zeros(len(el["a"]))
    for _ in range(3): d = kep_pos(el, mj - lt) - Robs[None, :]; dist = np.linalg.norm(d, axis=1); lt = dist / of.CL
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / dist)), dist
fd = KD + "/Distant.txt"; el = None
if not os.path.exists(fd):
    try:
        r = requests.get("https://www.minorplanetcenter.net/iau/MPCORB/Distant.txt", headers=UA, timeout=180); r.raise_for_status(); open(fd, "w").write(r.text); open(fd + ".fetched", "w").write(now() + " Last-Modified " + r.headers.get("Last-Modified", "?"))
    except Exception as e: P("Distant.txt NOT FETCHED: %s -> not checked" % repr(e)[:120])
if os.path.exists(fd):
    rows = []
    for l in open(fd):
        try: rows.append((l[166:194].strip(), unpack_epoch(l[20:25]), float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), float(l[70:79]), float(l[80:91]), float(l[92:103]), l[8:13].strip()))
        except Exception: pass
    M = pd.DataFrame(rows, columns=["name", "epoch", "M", "peri", "node", "i", "e", "n", "a", "H"]); M = M[(M.e < 0.999) & (M.a > 0)].reset_index(drop=True); el = {k: M[k].values for k in ("epoch", "M", "peri", "node", "i", "e", "n", "a")}
    P("Distant.txt: %d orbits parsed (fetched %s); epochs %s to %s" % (len(M), open(fd + ".fetched").read() if os.path.exists(fd + ".fetched") else "?", Time(M.epoch.min(), format="mjd").isot[:10], Time(M.epoch.max(), format="mjd").isot[:10]))
    S = []
    for k, v in enumerate(V):
        ra, dec, dist = radec_from(el, v["t"], RH[k]); S.append(sep(ra, dec, v["ra"], v["dec"])); j = np.argsort(S[-1])[:4]
        P("visit %d: nearest: %s" % (k + 1, "; ".join("%s %.0f arcsec (%.1f au, H %s)" % (M.name[i], S[-1][i], dist[i], M.H[i]) for i in j)))
    both = (S[0] < 120) & (S[1] < 120); P("MATCH within 120 arcsec on both dates: %d%s; within 600 arcsec on both dates: %d; within 0.5 deg on both: %d" % (both.sum(), " (" + ", ".join(M.name[both]) + ")" if both.any() else "", ((S[0] < 600) & (S[1] < 600)).sum(), ((S[0] < 1800) & (S[1] < 1800)).sum()))
    # path control
    ctrl = [("131696", "1020_1024_r156", "1020_1024_r156_S5_006"), ("523730", None, None)]; KS = pd.read_csv(mlib.W + "/known/known_slow_recovery.csv")
    for num in ("131696", "523730", "2001 ON108"):
        kr = KS[KS.name.str.contains(num, regex=False) & KS.strict.notna()]
        mm = M[M.name.str.contains(num, regex=False)]
        if not len(kr) or not len(mm): P("path control %s: not available (recovery row %d, orbit row %d)" % (num, len(kr), len(mm))); continue
        kr = kr.iloc[0]; sv = pd.read_csv("%s/search/%s_S5_survivors.csv" % (mlib.W, kr.stare)); s = sv[sv.sid == kr.strict].iloc[0]; c = mlib.stares()[kr.stare]; tt = Time(pd.DataFrame(c["exps"]).mjd.min() + s.t_h / 24.0, format="mjd", scale="utc")
        hr = hvec("-211", "500@10", [tt.tdb.jd], "roman_helio_ctrl_%s" % num.replace(" ", "_")); e1 = {k: mm[k].values for k in ("epoch", "M", "peri", "node", "i", "e", "n", "a")}; ra, dec, dist = radec_from(e1, tt, hr[0, :3] / AU)
        P("path control %s: detected by the search at RA %.5f Dec %+.5f (%s); predicted from Distant.txt for Roman %.1f arcsec away (epoch of elements %s, %.1f au) -> %s" % (mm.name.values[0], s.ra, s.dec, tt.isot[:16], sep(ra[0], dec[0], s.ra, s.dec), Time(mm.epoch.values[0], format="mjd").isot[:10], dist[0], "OK" if sep(ra[0], dec[0], s.ra, s.dec) < 60 else "FAILED (> 60 arcsec)"))
# ---------------------------------------------------------------- 3 SkyBoT
P("== 3 IMCCE SkyBoT cone search, geocentric, radius 600 arcsec (added check, not in the rules)")
def skybot(ra, dec, t, name, rd=600.0):
    f = "%s/skybot_%s.txt" % (KD, name)
    if not os.path.exists(f):
        try:
            r = requests.get("https://ssp.imcce.fr/webservices/skybot/api/conesearch.php", params={"-ep": "%.6f" % t.utc.jd, "-ra": "%.6f" % ra, "-dec": "%.6f" % dec, "-rd": "%.5f" % (rd / 3600), "-mime": "text", "-output": "basic", "-loc": "500", "-filter": "0", "-objFilter": "111", "-refsys": "EQJ2000", "-from": "generic-client"}, headers=UA, timeout=120)
            r.raise_for_status(); open(f, "w").write("# queried %s\n" % now() + r.text)
        except Exception as e: return None, repr(e)[:120]
    tx = open(f).read(); rows = [l for l in tx.splitlines() if l.strip() and not l.startswith("#")]; return rows, tx.splitlines()[0]
kr = pd.read_csv(mlib.W + "/known/known_slow_recovery.csv"); kr = kr[kr.name.str.contains("131696", regex=False) & kr.strict.notna()]
if len(kr):
    kr = kr.iloc[0]; sv = pd.read_csv("%s/search/%s_S5_survivors.csv" % (mlib.W, kr.stare)); s = sv[sv.sid == kr.strict].iloc[0]; tt = Time(pd.DataFrame(mlib.stares()[kr.stare]["exps"]).mjd.min() + s.t_h / 24.0, format="mjd", scale="utc")
    rows, info = skybot(s.ra, s.dec, tt, "ctrl_131696"); P("control (131696 at its detected Roman position %.5f %+.5f, %s): %s" % (s.ra, s.dec, tt.isot[:16], "NOT CHECKED (%s)" % info if rows is None else "%d rows; 131696 returned: %s" % (len(rows), any("131696" in r or "2001 XT254" in r for r in rows))))
for k, v in enumerate(V):
    rows, info = skybot(v["ra"], v["dec"], v["t"], "visit%d" % (k + 1))
    if rows is None: P("visit %d: SkyBoT NOT CHECKED (%s)" % (k + 1, info)); continue
    P("visit %d (%s): %d objects within 600 arcsec (geocentric): %s" % (k + 1, info.strip("# "), len(rows), " | ".join(re.sub(r"\s+", " ", r)[:110] for r in rows[:6]) if rows else "none"))
# ---------------------------------------------------------------- 4 ITF with the allowed orbits
P("== 4 MPC isolated-tracklet file (2026 observations within 1.5 deg of the searched stare centres; fetched 2026-12-11 20:17 UT)")
rows = []
for l in open(mlib.W + "/mpc/itf_2026_near_fields.txt"):
    try:
        y, mo, dd = int(l[15:19]), int(l[20:22]), float(l[23:32]); ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; sgn = -1 if l[44] == "-" else 1; dec = sgn * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
        rows.append((l[:12].strip(), "%04d-%02d-%02d" % (y, mo, int(dd)), dd - int(dd), ra, dec, l[65:70].strip(), l[77:80]))
    except Exception: pass
I = pd.DataFrame(rows, columns=["trk", "date", "frac", "ra", "dec", "mag", "stn"]); I["mjd"] = Time(list(I.date), scale="utc").mjd + I.frac; I["sep0"] = sep(I.ra, I.dec, V[0]["ra"], V[0]["dec"]); I = I[I.sep0 < 3 * 3600].reset_index(drop=True)
P("ITF observations of 2026 within 3 deg of the object: %d (%d tracklets), dates %s to %s; within +-120 d of the visits: %d" % (len(I), I.trk.nunique(), I.date.min() if len(I) else "-", I.date.max() if len(I) else "-", int(((I.mjd > V[0]["mjd"] - 120) & (I.mjd < V[1]["mjd"] + 120)).sum())))
fs = OUT + "/fit_r141_horizons_samples.csv"; fj = OUT + "/fit_r141_horizons.json"
if len(I) and os.path.exists(fs) and "alpha" in pd.read_csv(fs, nrows=1):
    S = pd.read_csv(fs); S = S[S.bound & (S.dchi2 <= 11.8)]; S = S.sample(min(len(S), 4000), random_state=1); J = json.load(open(fj)); t0 = J["t0_tdb_mjd"]; eph = of.Ephem(t0 - 30, t0 + 30)
    r, v = of.state_from_attr(S[["alpha", "delta", "adot", "ddot", "rho", "rhodot"]].values, np.array(J["Rref"]), np.array(J["Vref"])); sun = eph.sp(t0).reshape(-1, 3)[0]; sunv = eph.sp(t0, 1).reshape(-1, 3)[0]; rh = r - sun; vh = v - sunv
    ti = Time(I.mjd.values, format="mjd", scale="utc"); ut, inv = np.unique(np.round(ti.tdb.mjd, 2), return_inverse=True); EH = hvec("399", "500@10", ut + 2400000.5, "earth_helio_itf"); res = []
    for j, tj in enumerate(ut):
        rr, _ = l2lib.kepler(rh, vh, np.full(len(rh), tj - t0 - 52.0 / of.CL)); d = rr - EH[j, :3] / AU; dist = np.linalg.norm(d, axis=1); fra = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360; fdec = np.degrees(np.arcsin(d[:, 2] / dist))
        for i in np.where(inv == j)[0]:
            sp = sep(fra, fdec, I.ra[i], I.dec[i]); res.append((I.trk[i], I.date[i], I.stn[i], I.mag[i], sp.min(), np.ptp(fra) * 3600 * np.cos(np.radians(fdec.mean())), np.ptp(fdec) * 3600))
    Rr = pd.DataFrame(res, columns=["trk", "date", "stn", "mag", "minsep", "famE", "famN"]); near = Rr[Rr.minsep < 120 + 0.05 * np.hypot(Rr.famE, Rr.famN)]
    P("allowed orbits (%d sampled, delta chi2 <= 11.8, two-body, geocentric) at the ITF dates: family extent %.0f x %.0f arcsec at %s and %.0f x %.0f arcsec at %s; smallest distance of any ITF observation from any allowed orbit: %.0f arcsec (%s, %s, mag %s)" % (
        len(S), Rr.famE.iloc[Rr.date.argmin()], Rr.famN.iloc[Rr.date.argmin()], Rr.date.min(), Rr.famE.iloc[Rr.date.argmax()], Rr.famN.iloc[Rr.date.argmax()], Rr.date.max(), Rr.minsep.min(), Rr.trk[Rr.minsep.idxmin()], Rr.date[Rr.minsep.idxmin()], Rr.mag[Rr.minsep.idxmin()]))
    P("ITF observations within 120 arcsec (+5 per cent of the family extent) of an allowed orbit: %d%s" % (len(near), "" if not len(near) else ": " + "; ".join("%s %s stn %s mag %s %.0f arcsec" % (r.trk, r.date, r.stn, r.mag, r.minsep) for r in near.head(10).itertuples())))
else: P("orbit-family comparison not done (no ITF observation within 3 deg, or fit samples missing)")
# ---------------------------------------------------------------- 5 published list
P("== 5 published program-1020 list (roman-1020-kbo-candidates), all tables")
PD = "skydex_repo/findings/code/roman-1020-kbo-candidates/"; det = pd.read_csv(PD + "detections.csv"); cat = pd.concat([pd.read_csv(PD + "catalog.csv"), pd.read_csv(PD + "ambiguous_asteroid_turning_zone.csv")], ignore_index=True)
det["mjd"] = Time(list(det.exposure_start_utc), scale="utc").mjd + 155.0 / 86400; out = []
for k, v in enumerate(V):
    m = np.abs(det.mjd - v["mjd"]) < 0.5; g = det[m]; cd = np.cos(np.radians(v["dec"])); pra = v["ra"] + v["rE"] * (g.mjd - v["mjd"]) * 24 / 3600 / cd; pdec = v["dec"] + v["rN"] * (g.mjd - v["mjd"]) * 24 / 3600; sp = sep(g.ra_deg, g.dec_deg, pra, pdec)
    c = cat[np.abs(cat.mjd_mid_utc - v["mjd"]) < 0.5]; cs = sep(c.ra_mid_deg, c.dec_mid_deg, v["ra"] + v["rE"] * (c.mjd_mid_utc - v["mjd"]) * 24 / 3600 / cd, v["dec"] + v["rN"] * (c.mjd_mid_utc - v["mjd"]) * 24 / 3600)
    P("visit %d: published detections on that date %d (tracks %d); nearest published detection to this object's track position at its own time: %.0f arcsec (%s); nearest published track: %s at %.0f arcsec, rate (%+.2f, %+.2f) against (%+.2f, %+.2f); LISTED (within 5 arcsec): %s" % (
        k + 1, len(g), g.id.nunique(), sp.min() if len(g) else np.nan, g.id.values[np.argmin(sp)] if len(g) else "-", c.id.values[np.argmin(cs)] if len(c) else "-", cs.min() if len(c) else np.nan, c.rate_east_arcsec_h.values[np.argmin(cs)] if len(c) else np.nan,
        c.rate_north_arcsec_h.values[np.argmin(cs)] if len(c) else np.nan, v["rE"], v["rN"], bool(len(g) and sp.min() < 5)))
P("checks written %s" % now()); open(OUT + "/known_checks.txt", "w").write("\n".join(L) + "\n")
