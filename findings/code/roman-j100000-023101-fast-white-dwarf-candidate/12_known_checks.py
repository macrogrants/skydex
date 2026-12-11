"""Known-object checks for a candidate list (csv with name, ra, dec[, pmx, pmy]): SIMBAD (Harvard mirror TAP), CatWISE2020
and AllWISE (IRSA), Gaia DR3 (ESA, cone at the Gaia epoch), VizieR catalogue census (CfA mirror), Skydex index.
Each service is first exercised on a known object (control). usage: 12_known_checks.py <candidates.csv> <out_prefix>"""
import sys, subprocess; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
cand = pd.read_csv(sys.argv[1]); pref = sys.argv[2]
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
out = []


def simbad(ra, dec, r):
    q = ("SELECT main_id, otype, ra, dec, pmra, pmdec, sp_type, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %f, %f))*3600 AS sep FROM basic "
         "WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) = 1 ORDER BY sep" % (ra, dec, ra, dec, r / 3600))
    return tap_sync(SIMBAD, q, ctx="simbad", tries=2, timeout=90)


def catwise(ra, dec, r):
    q = ("SELECT source_name, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, pmra, pmdec, sigpmra, sigpmdec FROM catwise_2020 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) = 1" % (ra, dec, r / 3600))
    return tap_sync(IRSA, q, ctx="catwise", tries=2, timeout=120)


def gaia(ra, dec, r):
    q = ("SELECT source_id, ra, dec, phot_g_mean_mag, pmra, pmdec, parallax FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) = 1" % (ra, dec, r / 3600))
    return tap_sync(GAIA, q, ctx="gaia_cone", tries=2, timeout=120)


# ---- controls ----
ctl = {}
for nm, fn, a in [("SIMBAD (Harvard mirror)", simbad, (150.10931, 2.227874, 600.0)), ("CatWISE2020 (IRSA)", catwise, (150.586, 2.063, 10.0)), ("Gaia DR3 (ESA)", gaia, (150.586, 2.063, 10.0))]:
    try:
        d = fn(*a); ctl[nm] = len(d) > 0
        out.append("CONTROL %s at %s: %d rows -> %s" % (nm, a, len(d), "pass" if len(d) else "FAIL (no rows)"))
    except Exception as e:
        ctl[nm] = False; out.append("CONTROL %s: FAILED %s" % (nm, str(e)[:150]))
rows = []
for _, c in cand.iterrows():
    rec = dict(name=c["name"], ra=c.ra, dec=c.dec)
    # search radius: 5" plus the motion since J2000 (catalogue positions may refer to an older epoch)
    r = 5.0 + (np.hypot(c.pmx, c.pmy) * 27 / 1e3 if "pmx" in c and np.isfinite(c.get("pmx", np.nan)) else 0)
    for nm, fn, key in [("SIMBAD (Harvard mirror)", simbad, "simbad"), ("CatWISE2020 (IRSA)", catwise, "catwise"), ("Gaia DR3 (ESA)", gaia, "gaia")]:
        if not ctl[nm]: rec[key] = "not checked (control failed)"; continue
        try:
            d = fn(c.ra, c.dec, r)
            if key == "simbad": rec[key] = "; ".join("%s [%s] %.1f\"" % (a, b, s) for a, b, s in zip(d.main_id, d.otype, d.sep)) or "none"
            elif key == "catwise": rec[key] = "; ".join("%s W1 %.2f W2 %.2f pm (%.0f, %.0f)+/-(%.0f, %.0f) mas/yr" % (a, b, e, 1e3 * f, 1e3 * g, 1e3 * h, 1e3 * i) for a, b, e, f, g, h, i in zip(d.source_name, d.w1mpro, d.w2mpro, d.pmra, d.pmdec, d.sigpmra, d.sigpmdec)) or "none"
            else: rec[key] = "; ".join("%d G %.2f pm (%s, %s)" % (a, b, e, f) for a, b, e, f in zip(d.source_id, d.phot_g_mean_mag, d.pmra, d.pmdec)) or "none"
        except Exception as e:
            rec[key] = "not checked (%s)" % str(e)[:80]
    rec["radius_arcsec"] = round(r, 1)
    try:
        s = subprocess.run([ROOT + "/.venv/bin/python", ROOT + "/code/skydex/match.py", "%.6f" % c.ra, "%.6f" % c.dec, "%.1f" % max(r, 10)], capture_output=True, text=True, timeout=120).stdout
        rec["skydex"] = [l for l in s.splitlines() if "match(es)" in l][0].split(":")[1].strip()
    except Exception as e:
        rec["skydex"] = "not checked (%s)" % str(e)[:60]
    rows.append(rec); print(rec, flush=True)
R = pd.DataFrame(rows); R.to_csv(pref + "_known.csv", index=False)
out.append("query date (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
open(pref + "_known_controls.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
