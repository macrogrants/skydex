"""Known-object check of the two unmatched slow movers of the Neptune night (by-products, not moons).
1. From the JPL small-body identification of the whole field (B6): every known distant body (sky rate under 6 arcsec/h) within 0.5 deg
   of each source, with its predicted position, rate and magnitude.
2. JPL Horizons (observer table from Cerro Tololo, code W84, at the reference time) for those bodies and for a control: predicted
   position and its 3-sigma uncertainty (quantities 1, 3, 9, 36, 37), to see whether a source can be a known body away from its
   nominal place. Control: 2021 RX237, 2025 TW77 and 2021 TK192, which the search found 0.2-0.3 arcsec from their JPL positions.
3. A dedicated small-field sb_ident query at each source position (two-pass, +-0.05 deg) and at the position of the control 2021 RX237.
Read-only GET requests, one at a time, generic client name.
usage: B10_slow_known.py <caldat> -> work/satellite/B10_slow_known_<caldat>.txt, B10_horizons_<caldat>.json, B10_slow_known_<caldat>.csv"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
import sys, json, re, time, datetime, numpy as np, pandas as pd, requests
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
night = sys.argv[1]; W = "work/satellite"; UA = {"User-Agent": "python-requests"}; K = pd.read_csv("%s/B6_known_%s.csv" % (W, night)); mo = pd.read_csv("%s/B4/moons_%s.csv" % (W, night)); mjd = float(mo.mjd.iloc[0])
nr = (float(mo.ra_rate.median()), float(mo.dec_rate.median())); K["rate"] = np.hypot(K.ra_rate, K.dec_rate); out = open("%s/B10_slow_known_%s.txt" % (W, night), "w"); t = Time(mjd, format="mjd", scale="utc")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
SRC = [("N17", 0.85238, -1.63347, 25.39, 0.802, 0.363), ("S16", 0.54108, -0.84600, 25.85, 0.500, 0.200)]; CTL = ["2021 RX237", "2025 TW77", "2021 TK192"]
def sep(ra, dec, ra2, dec2): return np.hypot((((ra2 - ra + 180) % 360) - 180) * np.cos(np.radians(dec)), dec2 - dec) * 3600
say("Known-object check of the two unmatched slow movers, night %s, reference time MJD %.5f (%s UTC), observatory code W84" % (night, mjd, t.isot[:19]))
say("JPL sb_ident field list (B6): %d bodies within 1.25 deg, %d of them distant (sky rate < 6 arcsec/h)" % (len(K), (K.rate < 6).sum()))
cache = "%s/B10_horizons_%s.json" % (W, night); HZ = json.load(open(cache)) if os.path.exists(cache) else {}
def horizons(des):
    if des in HZ: return HZ[des]
    p = {"format": "text", "COMMAND": "'DES=%s;'" % des, "EPHEM_TYPE": "OBSERVER", "CENTER": "'W84'", "TLIST": "'%.6f'" % (mjd + 2400000.5), "QUANTITIES": "'1,3,9,36,37'", "ANG_FORMAT": "DEG", "CSV_FORMAT": "YES", "OBJ_DATA": "YES"}
    r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=p, headers=UA, timeout=(30, 300)); time.sleep(1.0)
    HZ[des] = dict(status=r.status_code, text=r.text if r.status_code == 200 else r.text[:300], query_time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()); json.dump(HZ, open(cache, "w")); return HZ[des]
def parse(h):
    """RA, Dec, rates, V, 3-sigma RA/Dec uncertainties and error ellipse from a Horizons CSV observer table; data arc from the object page"""
    if h["status"] != 200 or "$$SOE" not in h["text"]: return None
    tx = h["text"]; hdr = [x.strip() for x in tx[:tx.index("$$SOE")].strip().split("\n")[-2].split(",")]; row = [x.strip() for x in tx[tx.index("$$SOE") + 5:tx.index("$$EOE")].strip().split("\n")[0].split(",")]; d = dict(zip(hdr, row))
    def f(k):
        for kk, v in d.items():
            if kk.startswith(k):
                try: return float(v)
                except ValueError: return np.nan
        return np.nan
    arc = re.search(r"data-arc span\s*=\s*([^\n]*?)(?:\s{2,}|\n)", tx); nobs = re.search(r"# obs: (\d+)", tx); span = re.search(r"# obs: \d+ \(([^)]*)\)", tx)
    return dict(ra=f("R.A."), dec=f("DEC_"), dra=f("dRA*cosD"), ddec=f("d(DEC)/dt"), V=f("APmag") if np.isfinite(f("APmag")) else f("T-mag"), ra_3sig=f("RA_3sigma"), dec_3sig=f("DEC_3sigma"), smaa_3sig=f("SMAA_3sig"), smia_3sig=f("SMIA_3sig"), theta=f("Theta"),
                nobs=int(nobs.group(1)) if nobs else -1, span=span.group(1) if span else (arc.group(1) if arc else ""))
rows = []
say("\nCONTROL (bodies the search found at their JPL positions):")
for des in CTL:
    h = parse(horizons(des))
    if h is None: say("  %s: Horizons query failed -> not checked" % des); continue
    k = K[K.name.str.contains(des, regex=False)]; say("  %-12s Horizons RA %.5f Dec %.5f; 3-sigma uncertainty RA %.1f, Dec %.1f arcsec (ellipse %.1f x %.1f); observations %d (%s); sb_ident position differs by %.2f arcsec" % (
        des, h["ra"], h["dec"], h["ra_3sig"], h["dec_3sig"], h["smaa_3sig"], h["smia_3sig"], h["nobs"], h["span"], sep(h["ra"], h["dec"], float(k.ra.iloc[0]), float(k.dec.iloc[0])) if len(k) else np.nan))
    rows.append(dict(source="control", body=des, **h))
for nm, ra, dec, mag, rE, rN in SRC:
    d = sep(ra, dec, K.ra.values, K.dec.values); s = K.assign(sep=d); s = s[(s.rate < 6) & (s.sep < 1800)].sort_values("sep"); allnear = K.assign(sep=d).sort_values("sep")
    say("\nSOURCE %s: RA %.5f Dec %.5f, peak VR %.2f; measured rate relative to Neptune %+.2f E, %+.2f N arcsec/h (this measure gave 0.75 of the true relative rate for the three known objects)" % (nm, ra, dec, mag, rE, rN))
    say("  sky rate implied: %.2f E, %.2f N arcsec/h as measured; %.2f E, %.2f N if scaled by 1/0.75" % (nr[0] + rE, nr[1] + rN, nr[0] + rE / 0.75, nr[1] + rN / 0.75))
    say("  nearest known body of any kind: %s at %.0f arcsec (sky rate %.1f arcsec/h)" % (allnear.name.iloc[0], allnear.sep.iloc[0], allnear.rate.iloc[0]))
    say("  known distant bodies within 0.5 deg: %d" % len(s))
    for q in s.itertuples():
        des = re.sub(r"[()]", "", q.name).strip(); des = des if not re.match(r"^\d+ ", des) else re.search(r"\((.*)\)", q.name).group(1); h = parse(horizons(des))
        if h is None: say("    %-14s %.0f arcsec away: Horizons query failed -> uncertainty not checked" % (des, q.sep)); rows.append(dict(source=nm, body=des, sep=q.sep)); continue
        dE = (((ra - h["ra"] + 180) % 360) - 180) * np.cos(np.radians(dec)) * 3600; dN = (dec - h["dec"]) * 3600; nsig = np.hypot(dE / max(h["ra_3sig"] / 3, 1e-3), dN / max(h["dec_3sig"] / 3, 1e-3))
        say("    %-14s V %.1f, rate %+.2f E %+.2f N (relative to Neptune %+.2f, %+.2f): source is %.0f arcsec from its predicted place (%+.0f E, %+.0f N); 3-sigma uncertainty RA %.0f, Dec %.0f arcsec; offset = %.1f sigma (axes taken separately); observations %d (%s)" % (
            des, q.V, q.ra_rate, q.dec_rate, q.ra_rate - nr[0], q.dec_rate - nr[1], q.sep, dE, dN, h["ra_3sig"], h["dec_3sig"], nsig, h["nobs"], h["span"]))
        rows.append(dict(source=nm, body=des, sep=q.sep, dE=dE, dN=dN, nsigma=nsig, **h))
pd.DataFrame(rows).to_csv("%s/B10_slow_known_%s.csv" % (W, night), index=False)
# dedicated small-field identification at each source and at the control
say("\nDEDICATED sb_ident QUERIES (two-pass, +-0.05 deg):")
kc = K[K.name.str.contains("2021 RX237", regex=False)].iloc[0]; SB = HZ.setdefault("_sbident", {})
for nm, ra, dec in [("control 2021 RX237 (its sb_ident position)", float(kc.ra), float(kc.dec))] + [(s[0], s[1], s[2]) for s in SRC]:
    if nm not in SB:
        c = SkyCoord(ra * u.deg, dec * u.deg); h = c.ra.hms; d = c.dec.signed_dms
        p = {"mpc-code": "W84", "obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"), "fov-ra-center": "%02d-%02d-%05.2f" % (h.h, h.m, h.s), "fov-dec-center": "%s%02d-%02d-%05.2f" % ("M" if d.sign < 0 else "", d.d, d.m, d.s),
             "fov-ra-hwidth": 0.05, "fov-dec-hwidth": 0.05, "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false"}
        r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers=UA, timeout=(30, 600)); time.sleep(1.0)
        SB[nm] = dict(status=r.status_code, json=r.json() if r.status_code == 200 else None, query_time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()); json.dump(HZ, open(cache, "w"))
    q = SB[nm]
    if q["status"] != 200: say("  %s: HTTP %d -> not checked" % (nm, q["status"])); continue
    L = q["json"].get("data_second_pass") or []; names = []
    for o in L:
        c2 = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg)); names.append("%s at %.0f arcsec" % (o[0], sep(ra, dec, c2.ra.deg, c2.dec.deg)))
    say("  %s: %d known bodies in the box: %s" % (nm, len(L), "; ".join(names) if names else "none"))
out.close()
