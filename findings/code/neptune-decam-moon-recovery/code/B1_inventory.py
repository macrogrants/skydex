"""Part B inventory: public imaging inside the stable-moon region of Jupiter, Saturn, Uranus and Neptune.
For each planet and each calendar month in which its solar elongation exceeds 50 deg:
  * NOIRLab Astro Data Archive, DECam pipeline-calibrated ('instcal') science exposures whose centre is within 0.7 Hill radii + 1.1 deg
    (the DECam field radius) of the planet at the exposure time (2012-09 onward);
  * CADC CAOM TAP: CFHT MegaPrime, Subaru (CADC's copy of SMOKA metadata), HST, JWST and Gemini planes whose footprint intersects the
    circle of 0.7 Hill radii around the planet (the circle is evaluated at mid-month and padded by the planet's motion within the month;
    each returned plane is then re-tested at its own time using its footprint centre for wide-field cameras) (2003-01 onward).
Planet positions: JPL Horizons geocentric apparent RA/Dec, daily (one query per planet); Hill radius from the heliocentric distance.
Every request is an anonymous read-only query with a generic User-Agent; all are logged in work/satellite/B1_queries.log.
usage: B1_inventory.py [noirlab|cadc|both]
-> work/satellite/B1_decam_exposures.csv, B1_cadc_planes.csv, B1_ephem_<planet>.csv"""
import sys, os, io, time, json, numpy as np, pandas as pd, requests
from astropy.time import Time
W = "work/satellite"; UA = {"User-Agent": "archive-coverage-check/1.0"}; LOG = open(W + "/B1_queries.log", "a"); what = sys.argv[1] if len(sys.argv) > 1 else "both"
PL = {"Jupiter": ("599", 9.5479e-4), "Saturn": ("699", 2.8589e-4), "Uranus": ("799", 4.366e-5), "Neptune": ("899", 5.151e-5)}
def log(*a): LOG.write(time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + " | " + " | ".join(str(x) for x in a) + "\n"); LOG.flush()
def ephem(nm):
    f = "%s/B1_ephem_%s.csv" % (W, nm)
    if not os.path.exists(f):
        r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND="'%s'" % PL[nm][0], OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="OBSERVER", CENTER="'500@399'",
                         START_TIME="'2003-01-01'", STOP_TIME="'2026-12-31'", STEP_SIZE="'1 d'", QUANTITIES="'1,19,20,23'", ANG_FORMAT="DEG", CSV_FORMAT="YES", CAL_FORMAT="JD"), headers=UA, timeout=300)
        log("horizons", nm, r.status_code, len(r.content)); s = r.text; body = s[s.index("$$SOE") + 5:s.index("$$EOE")].strip().splitlines(); rows = []
        for ln in body:
            p = [x.strip() for x in ln.split(",")]; rows.append(dict(jd=float(p[0]), ra=float(p[3]), dec=float(p[4]), r=float(p[5]), delta=float(p[7]), elong=float(p[9])))
        d = pd.DataFrame(rows); d["mjd"] = d.jd - 2400000.5; d["hill_au"] = d.r * (PL[nm][1] / 3) ** (1 / 3.0); d["hill_deg"] = np.degrees(d.hill_au / d.delta); d.to_csv(f, index=False)
    return pd.read_csv(f)
def sep(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = [np.radians(np.asarray(x, float)) for x in (ra1, dec1, ra2, dec2)]
    return np.degrees(2 * np.arcsin(np.sqrt(np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2)))
def months(d, mjd0):
    t = Time(d.mjd.values, format="mjd"); ym = np.array([x[:7] for x in t.isot]); out = []
    for m in np.unique(ym):
        g = d[ym == m]
        if g.mjd.max() < mjd0 or g.elong.max() < 50: continue
        out.append((m, g))
    return out
def noirlab():
    fields = ["archive_filename", "instrument", "proc_type", "ifilter", "exposure", "dateobs_min", "caldat", "proposal", "release_date", "ra_center", "dec_center", "md5sum", "filesize", "seeing", "depth"]; rows = []
    for nm in PL:
        E = ephem(nm)
        for m, g in months(E, 56170.0):
            pad = 0.7 * g.hill_deg.max() + 1.15; cd = np.cos(np.radians(g.dec.mean())); ra = g.ra.values; un = np.unwrap(np.radians(ra)); lo = np.degrees(un.min()) - pad / cd; hi = np.degrees(un.max()) + pad / cd
            boxes = [(lo, hi)] if (lo >= 0 and hi <= 360) else ([(lo % 360, 360.0), (0.0, hi % 360)] if lo < 0 or hi > 360 else [(lo, hi)])
            t = Time(g.mjd.values, format="mjd"); d1 = (t.min() - 1).isot[:10]; d2 = (t.max() + 1).isot[:10]
            for a, b in boxes:
                js = {"outfields": fields, "search": [["ra_center", a, b], ["dec_center", g.dec.min() - pad, g.dec.max() + pad], ["caldat", d1, d2], ["instrument", "decam"], ["prod_type", "image"], ["obs_type", "object"], ["proc_type", "instcal"]]}
                for attempt in range(4):
                    try:
                        t0 = time.time(); r = requests.post("https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit=50000", json=js, headers=UA, timeout=400); j = r.json(); break
                    except Exception as e:
                        j = None; time.sleep(5)
                n = len(j) - 1 if isinstance(j, list) else -1; log("noirlab", nm, m, "box %.2f-%.2f" % (a, b), r.status_code if j is not None else "FAILED", n, "%.1fs" % (time.time() - t0))
                if n <= 0: continue
                d = pd.DataFrame(j[1:])[fields]; d["mjd"] = Time([x.replace("Z", "") for x in d.dateobs_min], format="isot").mjd
                d["pra"] = np.interp(d.mjd, E.mjd, np.degrees(np.unwrap(np.radians(E.ra)))) % 360; d["pdec"] = np.interp(d.mjd, E.mjd, E.dec); d["hill_deg"] = np.interp(d.mjd, E.mjd, E.hill_deg)
                d["sep_deg"] = sep(d.ra_center, d.dec_center, d.pra, d.pdec); d["sep_hill"] = d.sep_deg / d.hill_deg; d["planet"] = nm
                rows.append(d[d.sep_deg < 0.7 * d.hill_deg + 1.1])
        if rows: pd.concat(rows).drop_duplicates("md5sum").to_csv(W + "/B1_decam_exposures.csv", index=False)
        print(nm, "DECam exposures kept so far:", sum(len(x) for x in rows), flush=True)
def cadc():
    base = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync"; rows = []
    for nm in PL:
        E = ephem(nm)
        for m, g in months(E, 52640.0):
            mid = g.iloc[len(g) // 2]; rad = 0.7 * g.hill_deg.max() + sep(g.ra.values, g.dec.values, mid.ra, mid.dec).max()
            q = ("SELECT o.collection, o.instrument_name, o.observationID, o.type, o.proposal_id, o.target_name, o.target_moving, p.energy_bandpassName, p.time_bounds_lower, p.time_exposure, p.calibrationLevel, p.dataRelease, p.productID, "
                 "COORD1(CENTROID(p.position_bounds)) AS ra, COORD2(CENTROID(p.position_bounds)) AS dec, AREA(p.position_bounds) AS area FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID "
                 "WHERE INTERSECTS(CIRCLE('ICRS',%.5f,%.5f,%.4f), p.position_bounds)=1 AND p.time_bounds_lower BETWEEN %.3f AND %.3f AND o.collection IN ('CFHT','SUBARU','HST','JWST','GEMINI') AND p.dataProductType='image' "
                 "AND p.time_exposure >= 30 AND o.intent='science'") % (mid.ra, mid.dec, rad, g.mjd.min(), g.mjd.max() + 1)
            d = None
            for attempt in range(3):
                try:
                    t0 = time.time(); r = requests.post(base, data=dict(LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=600)
                    if r.status_code == 200 and not r.text.lstrip().startswith("<"): d = pd.read_csv(io.StringIO(r.text)); break
                except Exception as e: pass
                time.sleep(5)
            log("cadc", nm, m, "circle %.3f %.3f r=%.2f" % (mid.ra, mid.dec, rad), r.status_code if d is not None else "FAILED", -1 if d is None else len(d), "%.1fs" % (time.time() - t0))
            if d is None or not len(d): continue
            d["mjd"] = d.time_bounds_lower; d["pra"] = np.interp(d.mjd, E.mjd, np.degrees(np.unwrap(np.radians(E.ra)))) % 360; d["pdec"] = np.interp(d.mjd, E.mjd, E.dec); d["hill_deg"] = np.interp(d.mjd, E.mjd, E.hill_deg)
            d["sep_deg"] = sep(d.ra, d.dec, d.pra, d.pdec); d["sep_hill"] = d.sep_deg / d.hill_deg; d["planet"] = nm; d["fov_r"] = np.sqrt(d["area"].clip(lower=0) / np.pi)
            rows.append(d[d.sep_deg < 0.7 * d.hill_deg + 1.3 * d.fov_r + 0.02])
        if rows: pd.concat(rows).drop_duplicates(["collection", "observationID", "productID"]).to_csv(W + "/B1_cadc_planes.csv", index=False)
        print(nm, "CADC planes kept so far:", sum(len(x) for x in rows), flush=True)
if what in ("noirlab", "both"): noirlab()
if what in ("cadc", "both"): cadc()
