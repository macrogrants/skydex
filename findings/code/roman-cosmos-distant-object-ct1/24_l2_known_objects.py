"""Known solar-system-object check for a moving candidate as seen FROM ROMAN (Sun-Earth L2), not from the geocentre.
Observer state: roman.meta.ephemeris (spatial_x/y/z km, velocity_x/y/z km/s, barycentric ICRS, 'time' = MJD UTC) read from the
L2 _wcs.asdf files of the exposures, propagated linearly to the requested time, cross-checked against JPL Horizons vectors of
the Roman spacecraft (-211) and converted to heliocentric with the Horizons barycentric vector of the Sun (10).
Query: JPL sb_ident API with xobs-hel (heliocentric ICRF position au + velocity au/d), two-pass (numerically integrated orbits),
mag-required=false.  https://ssd-api.jpl.nasa.gov/doc/sb_ident.html
Steps (all written to work/transients/followup/):
  1. positive control A: asteroid (743841) 2008 XX28 in program 1049 on 2026-10-24 (Skydex finding roman-743841-jump-trail,
     position read from that file, not edited): predicted-from-L2 minus reported position; also a geocentric query for contrast.
  2. positive control B: known objects predicted inside the SAME exposures as the candidate, matched to catalogue rows that
     move with the predicted rate (>=3 exposures, mutually consistent offsets).
  3. the candidate: every known object in a +-1 deg box, predicted-minus-observed offset and rate difference.
  4. geometry: solar elongation from Roman; apparent rate versus heliocentric distance for circular prograde orbits.
usage: 24_l2_known_objects.py <field> <id> <epoch>      (candidate dossier from 09_candidate_catalog_rows.py must exist)"""
import sys, os, re, json, time, glob, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric_posvel
import astropy.units as u
field, cid, ep = sys.argv[1:4]; out = "work/transients/followup"; os.makedirs(out, exist_ok=True)
AU = 149597870.7; UA = {"User-Agent": "python-requests"}; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def exp_meta(prog, exp, filt):
    """(mid-exposure Time, ephemeris Time, r_bary km, v_bary km/s, ephemeris type) from any detector's wcs file of the exposure"""
    f = sorted(glob.glob("work/transients/wcs/%s/%s_wfi*_%s_wcs.asdf" % (prog, exp, filt)))[0]
    with asdf.open(f) as af:
        m = af["roman"]["meta"]; e = m["ephemeris"]; t0 = Time(str(m["exposure"]["start_time"])); t1 = Time(str(m["exposure"]["end_time"]))
        return (t0 + (t1 - t0) / 2, Time(float(e["time"]), format="mjd", scale="utc"), np.array([e["spatial_x"], e["spatial_y"], e["spatial_z"]], float),
                np.array([e["velocity_x"], e["velocity_y"], e["velocity_z"]], float), str(e["type"]), str(e["ephemeris_reference_frame"]))

def horizons_vec(cmd, t):
    """barycentric ICRF state (km, km/s) from JPL Horizons at UTC time t"""
    r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND="'%s'" % cmd, OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER="'500@0'",
                     TLIST="'%.9f'" % t.tdb.jd, REF_PLANE="FRAME", REF_SYSTEM="ICRF", VEC_TABLE="2", OUT_UNITS="KM-S", CSV_FORMAT="YES"), headers=UA, timeout=120); r.raise_for_status()
    s = r.text; v = [float(x) for x in s[s.index("$$SOE") + 5:s.index("$$EOE")].strip().split(",")[2:8]]
    return np.array(v[:3]), np.array(v[3:])

def observer(prog, exp, filt, t):
    """Roman heliocentric state (au, au/d) at UTC time t from the exposure's ephemeris metadata; also checks against Horizons"""
    tm, te, rb, vb, typ, frame = exp_meta(prog, exp, filt); dt = (t - te).to_value("s"); rb = rb + vb * dt
    info = dict(exp=exp, ephem_time=te.isot, mid_exposure=tm.isot, ephem_minus_mid_s=round((te - tm).to_value("s"), 1), extrapolated_s=round(dt, 1), ephem_type=typ, frame=frame)
    try:
        rs, vs = horizons_vec("10", t); hr, hv = horizons_vec("-211", t); re_, ve_ = horizons_vec("399", t)
        info.update(sun_source="JPL Horizons", meta_minus_horizons_roman_km=round(float(np.linalg.norm(rb - hr)), 1), roman_geocentric_distance_km=round(float(np.linalg.norm(rb - re_)), 0))
    except Exception as e:
        ps, pv = get_body_barycentric_posvel("sun", t); rs = ps.xyz.to_value("km"); vs = pv.xyz.to_value("km/s"); pe, pve = get_body_barycentric_posvel("earth", t); re_, ve_ = pe.xyz.to_value("km"), pve.xyz.to_value("km/s")
        info.update(sun_source="astropy builtin (Horizons FAILED: %s)" % repr(e)[:80])
    return (rb - rs) / AU, (vb - vs) * 86400 / AU, (rb - re_), (vb - ve_), info

def hms(ra): h = (ra % 360) / 15 + 1e-9; return "%02d-%02d-%05.2f" % (int(h), int(h * 60) % 60, (h * 3600) % 60)
def dms(d): s = "M" if d < 0 else ""; d = abs(d) + 1e-9; return s + "%02d-%02d-%04.1f" % (int(d), int(d * 60) % 60, (d * 3600) % 60)

def sb_ident(ra, dec, t, hw, tag, hel=None, geo=None, mpc=None):
    """returns DataFrame(name, ra, dec, V, ra_rate, dec_rate ["/h]) ; raw JSON saved"""
    p = {"obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"), "fov-ra-center": hms(ra), "fov-dec-center": dms(dec), "fov-ra-hwidth": hw, "fov-dec-hwidth": hw,
         "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false"}
    if hel is not None: p["xobs-hel"] = ",".join("%.12E" % v for v in list(hel[0]) + list(hel[1]))
    if geo is not None: p["xobs"] = ",".join("%.9E" % v for v in list(geo[0]) + list(geo[1]))
    if mpc is not None: p["mpc-code"] = mpc
    cache = "%s/sbident_%s.json" % (out, tag)
    if os.path.exists(cache): j = json.load(open(cache))
    else:
        j = None
        for attempt in range(3):
            try:
                r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers=UA, timeout=(30, 900)); r.raise_for_status(); j = r.json(); break
            except Exception as e:
                P("   sb_ident attempt %d FAILED: %s" % (attempt + 1, repr(e)[:150])); time.sleep(20)
        if j is None: return None, None
        j["_query_time_utc"] = now(); j["_params"] = p; json.dump(j, open(cache, "w"))
    rows = []
    for o in j.get("data_second_pass") or []:
        c = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg))
        f = lambda s: float(s) if s not in ("n.a.", "", None) else np.nan
        rows.append(dict(name=o[0], ra=c.ra.deg, dec=c.dec.deg, V=o[6], ra_rate=f(o[7]) if len(o) > 7 else np.nan, dec_rate=f(o[8]) if len(o) > 8 else np.nan))
    return pd.DataFrame(rows, columns=["name", "ra", "dec", "V", "ra_rate", "dec_rate"]), j

def off(ra, dec, ra0, dec0): return ((ra - ra0) * np.cos(np.radians(dec0)) * 3600, (dec - dec0) * 3600)
def vnum(s):
    m = re.search(r"\d+(\.\d+)?", str(s)); return float(m.group(0)) if m else np.nan

# ---------------------------------------------------------------- 1. positive control A: (743841) 2008 XX28, program 1049, 2026-10-24
P("== 1. positive control A: (743841) 2008 XX28 (Skydex finding roman-743841-jump-trail)")
txt = open("skydex_repo/findings/roman-743841-jump-trail.md").read()
ra_c, dec_c, mjd_c = [float(re.search(k + r":\s*([-0-9.]+)", txt).group(1)) for k in ("ra_deg", "dec_deg", "epoch_mjd")]
tc = Time(mjd_c, format="mjd", scale="utc"); P("   reported position RA %.6f Dec %.6f at MJD %.6f (%s UTC assumed)" % (ra_c, dec_c, mjd_c, tc.isot))
ex = pd.read_csv("work/transients/cosmos1049/exposures_labeled.csv", dtype={"prog": str}); k = (ex.mjd_mid - mjd_c).abs().idxmin(); e0 = ex.loc[k]
P("   nearest program-1049 exposure: %s %s, mid-time differs by %.1f s" % (e0.exp, e0.filt, (e0.mjd_mid - mjd_c) * 86400))
rh, vh, rg, vg, info = observer(e0.prog, e0.exp, e0.filt, tc); P("   observer:", json.dumps(info))
ctrlA = {}
for tag, kw in (("ctrlA_L2", dict(hel=(rh, vh))), ("ctrlA_geocentric_xobs0", dict(geo=(np.array([0.0, 0.0, 1e-3]), np.zeros(3))))):
    d, j = sb_ident(ra_c, dec_c, tc, 0.5, tag, **kw)
    if d is None: P("   %s: FAILED" % tag); continue
    m = d[d.name.str.contains("743841")]
    if not len(m): P("   %s: %d objects returned, 743841 NOT among them (query %s)" % (tag, len(d), j["_query_time_utc"])); continue
    r = m.iloc[0]; dx, dy = off(r.ra, r.dec, ra_c, dec_c); ctrlA[tag] = (dx, dy)
    P("   %s: %s predicted RA %.5f Dec %.5f, V=%s, rate (%.2f, %.2f) arcsec/h ; predicted - reported = (%.1f, %.1f) arcsec, |%.1f| arcsec ; query %s" % (
        tag, r["name"], r.ra, r.dec, r.V, r.ra_rate, r.dec_rate, dx, dy, np.hypot(dx, dy), j["_query_time_utc"]))

# ---------------------------------------------------------------- candidate: observed track
P("== candidate %s (%s, epoch %s)" % (cid, field, ep))
d = pd.read_csv("work/transients/%s/dossier_%s_rows.csv" % (field, cid)); s = d[(d.sep < 0.6) & (d.epoch == ep)].sort_values("mjd")
exl = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}).set_index("exp")
tref = Time(s.mjd.mean(), format="mjd", scale="utc"); th = (s.mjd.values - s.mjd.mean()) * 24
ra_obs = np.polyfit(th, s.ra_psf.values, 1); dec_obs = np.polyfit(th, s.dec_psf.values, 1); ra0, dec0 = ra_obs[1], dec_obs[1]
rate_obs = (ra_obs[0] * 3600 * np.cos(np.radians(dec0)), dec_obs[0] * 3600)
P("   observed: RA %.6f Dec %.6f at %s (mean of %d detections); rate (%.3f, %.3f) arcsec/h" % (ra0, dec0, tref.isot, len(s), *rate_obs))
e1 = s.iloc[len(s) // 2]; prog = exl.prog[e1.exp]
rh, vh, rg, vg, info = observer(prog, e1.exp, e1.filt, tref); P("   observer:", json.dumps(info))
P("   Roman heliocentric state (au, au/d, ICRF):", ",".join("%.10f" % v for v in list(rh) + list(vh)))
P("   Roman geocentric position (km): (%.0f, %.0f, %.0f), |r| = %.0f km = %.5f au" % (*rg, np.linalg.norm(rg), np.linalg.norm(rg) / AU))
allobj, j = sb_ident(ra0, dec0, tref, 1.0, "%s_L2_1deg" % cid, hel=(rh, vh))
if allobj is None: P("   sb_ident FAILED for the candidate: no known-object statement possible"); open("%s/l2_known_objects_%s.txt" % (out, cid), "w").write("\n".join(L) + "\n"); sys.exit(1)
P("   sb_ident from Roman: %d known objects in a +-1 deg box (two-pass, mag-required=false); query time %s; API version %s" % (len(allobj), j["_query_time_utc"], j["signature"]["version"]))
dx, dy = off(allobj.ra, allobj.dec, ra0, dec0); allobj["dE"] = dx; allobj["dN"] = dy; allobj["sep"] = np.hypot(dx, dy)
allobj["drate"] = np.hypot(allobj.ra_rate - rate_obs[0], allobj.dec_rate - rate_obs[1]); allobj["rate"] = np.hypot(allobj.ra_rate, allobj.dec_rate)
allobj.sort_values("sep").to_csv("%s/l2_known_objects_%s.csv" % (out, cid), index=False)

# ---------------------------------------------------------------- 2. positive control B: known objects in the same exposures
P("== 2. positive control B: known objects predicted inside the candidate's own exposures (catalogue rows of any quality within 2.5 arcsec of the L2 prediction)")
exps = [(r.exp, r.filt, r.mjd) for r in s.drop_duplicates("exp").itertuples()]; ctl = []
cats = {e: pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (prog, e, f), columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "det", "image_flags"]) for e, f, _ in exps}
for o in allobj[allobj.V.map(vnum) <= 23.0].itertuples():
    hits = []
    for e, f, mjd in exps:
        dth = (mjd - s.mjd.mean()) * 24; pr = o.ra + o.ra_rate * dth / 3600 / np.cos(np.radians(o.dec)); pd_ = o.dec + o.dec_rate * dth / 3600
        c = cats[e]; ddx, ddy = off(c.ra_psf.values, c.dec_psf.values, pr, pd_); q = np.hypot(ddx, ddy); i = np.nanargmin(q)
        if q[i] < 2.5: hits.append((e, f, ddx[i], ddy[i], c.psf_flux.values[i], c.psf_flux.values[i] / c.psf_flux_err.values[i]))
    if len(hits) >= 3:
        h = np.array([[x[2], x[3]] for x in hits]); sc = h.std(0)
        if max(sc) < 0.35:          # the same offset in every exposure = a source moving at the predicted rate
            fl = {f: np.median([x[4] for x in hits if x[1] == f]) for f in sorted({x[1] for x in hits})}
            ctl.append(dict(name=o.name, V=o.V, rate=round(o.rate, 1), n_exp=len(hits), dE=round(h[:, 0].mean(), 2), dN=round(h[:, 1].mean(), 2), scatter=round(float(max(sc)), 2), sep_from_candidate=round(o.sep), flux_nJy=json.dumps({k: round(float(v)) for k, v in fl.items()})))
ctl = pd.DataFrame(ctl); ctl.to_csv("%s/l2_control_same_exposures_%s.csv" % (out, cid), index=False)
if len(ctl):
    P("   %d known objects recovered as catalogue sources moving at the predicted rate (dE,dN = detected - predicted, arcsec):" % len(ctl)); P(ctl.to_string(index=False))
    P("   median |detected - predicted| = %.2f arcsec, max %.2f arcsec" % (np.hypot(ctl.dE, ctl.dN).median(), np.hypot(ctl.dE, ctl.dN).max()))
else: P("   none recovered (objects may fall in chip gaps, be jump-flagged or too faint)")

# ---------------------------------------------------------------- 3. the candidate
P("== 3. candidate versus known objects as seen from Roman")
pd.set_option("display.width", 250); cols = ["name", "V", "sep", "dE", "dN", "ra_rate", "dec_rate", "drate"]
P("   nearest 8 on the sky (arcsec; predicted - observed):"); P(allobj.sort_values("sep")[cols].head(8).round(2).to_string(index=False))
P("   closest 8 in rate (rate difference, arcsec/h):"); P(allobj.sort_values("drate")[cols].head(8).round(2).to_string(index=False))
tol = 10.0
m = allobj[(allobj.sep < tol) & (allobj.drate < 3)]
P("   known objects within %.0f arcsec AND within 3 arcsec/h of the observed rate: %d" % (tol, len(m)))
P("   known objects within 60 arcsec (any rate): %d ; within 3 arcsec/h in rate (anywhere in the box): %d, the nearest of those at %.0f arcsec" % (
    (allobj.sep < 60).sum(), (allobj.drate < 3).sum(), allobj[allobj.drate < 3].sep.min() if (allobj.drate < 3).any() else np.nan))

# 3b. independent check with JPL Horizons observer ephemerides from the Roman spacecraft site (500@-211) for the objects that
#     matter (closest in rate, nearest on the sky): astrometric position, rates, and Horizons' 3-sigma plane-of-sky uncertainty
def horizons_obs(name, t):
    # sb_ident names: numbered "535021 (2014 WL509)", unnumbered "(2026 BB15)"  (a first version mis-read "(2026 BB15)" as asteroid number 2026)
    m = re.match(r"^(\d+) \(", name.strip())
    cmd = "'%s;'" % m.group(1) if m else "'DES=%s;'" % re.sub(r"[()]", "", name).strip()
    r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND=cmd, OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="OBSERVER", CENTER="'500@-211'",
                     TLIST="'%.8f'" % t.utc.jd, QUANTITIES="'1,3,9,36'", ANG_FORMAT="DEG", CSV_FORMAT="YES", EXTRA_PREC="YES"), headers=UA, timeout=120); r.raise_for_status()
    tx = r.text; line = tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().split(","); hdr = [re.sub("_+", "_", h.strip()) for h in tx[:tx.index("$$SOE")].strip().splitlines()[-2].split(",")]
    return dict(zip(hdr, [x.strip() for x in line]))
P("   3b. JPL Horizons, observer = Roman spacecraft (500@-211), same instant:")
hz = []
for o in pd.concat([allobj.sort_values("drate").head(7), allobj.sort_values("sep").head(3)]).drop_duplicates("name").itertuples():
    try:
        h = horizons_obs(o.name, tref); ra_h, dec_h = float(h["R.A._(ICRF)"]), float(h["DEC_(ICRF)"]); ex_, ey_ = off(ra_h, dec_h, ra0, dec0)
        hz.append(dict(name=o.name, sep_from_candidate=round(float(np.hypot(ex_, ey_)), 1), horizons_minus_sbident=round(float(np.hypot(*off(ra_h, dec_h, o.ra, o.dec))), 2),
                       ra_rate=round(float(h["dRA*cosD"]), 3), dec_rate=round(float(h["d(DEC)/dt"]), 3), V=h.get("APmag", h.get("T-mag", "")), unc_RA_3sig=h.get("RA_3sigma", ""), unc_DEC_3sig=h.get("DEC_3sigma", ""), status="OK"))
    except Exception as e: hz.append(dict(name=o.name, status="FAILED " + repr(e)[:100]))
hz = pd.DataFrame(hz); hz.to_csv("%s/l2_horizons_check_%s.csv" % (out, cid), index=False); P(hz.to_string(index=False)); P("   (query time %s; rates arcsec/h; uncertainties arcsec)" % now())

# ---------------------------------------------------------------- 4. geometry
P("== 4. geometry")
n = SkyCoord(ra0 * u.deg, dec0 * u.deg).cartesian.xyz.value; sun = -rh / np.linalg.norm(rh); elong = np.degrees(np.arccos(np.dot(n, sun)))
ecl = SkyCoord(ra0 * u.deg, dec0 * u.deg).barycentrictrueecliptic; sunl = SkyCoord(*( -rh), representation_type="cartesian", unit=u.au).barycentrictrueecliptic
P("   solar elongation from Roman: %.1f deg ; candidate ecliptic lon %.1f lat %.1f ; Sun ecliptic lon %.1f (candidate is %s of the Sun)" % (
    elong, ecl.lon.deg, ecl.lat.deg, sunl.lon.deg, "west (morning side, before opposition)" if ((ecl.lon.deg - sunl.lon.deg) % 360) > 180 else "east (evening side, after opposition)"))
eps = np.radians(23.4392911); zecl = np.array([0, -np.sin(eps), np.cos(eps)]); east = np.cross([0, 0, 1], n); east /= np.linalg.norm(east); north = np.cross(n, east)
P("   observed rate %.2f arcsec/h at PA %.0f deg. Apparent rate of a body on a CIRCULAR, PROGRADE orbit seen in this direction from Roman:" % (np.hypot(*rate_obs), np.degrees(np.arctan2(rate_obs[0], rate_obs[1])) % 360))
P("   (circular speed, velocity perpendicular to the radius; three velocity directions: parallel to the ecliptic, and tilted 20 deg north / south)")
geo = []
for r in (1.8, 2.2, 2.7, 3.2, 4.0, 5.2, 8, 12, 20, 30, 45, 80, 200):
    b = np.dot(rh, n); disc = b * b - (np.dot(rh, rh) - r * r)
    if disc < 0: continue
    D = -b + np.sqrt(disc); pos = rh + D * n; rhat = pos / r; row = dict(r_au=r, delta_au=round(D, 2))
    t1 = np.cross(zecl, rhat); t1 /= np.linalg.norm(t1); t2 = np.cross(rhat, t1)     # t1: prograde in-ecliptic direction, t2: toward ecliptic north
    for lab, mix in (("flat", 0.0), ("north20", np.radians(20)), ("south20", -np.radians(20))):
        # "flat": velocity parallel to the ecliptic (orbit at its extreme latitude); north20/south20: velocity tilted 20 deg toward ecliptic north/south
        vdir = np.cos(mix) * t1 + np.sin(mix) * t2
        v = 0.01720209895 / np.sqrt(r) * vdir; rel = v - vh; mu = (rel - np.dot(rel, n) * n) / D     # rad/day
        re_, rn_ = np.dot(mu, east) * 206264.806 / 24, np.dot(mu, north) * 206264.806 / 24
        row["rate_%s" % lab] = round(float(np.hypot(re_, rn_)), 2); row["PA_%s" % lab] = round(float(np.degrees(np.arctan2(re_, rn_)) % 360))
    geo.append(row)
geo = pd.DataFrame(geo); geo.to_csv("%s/l2_rate_vs_distance_%s.csv" % (out, cid), index=False); P(geo.to_string(index=False))
open("%s/l2_known_objects_%s.txt" % (out, cid), "w").write("\n".join(L) + "\n")
