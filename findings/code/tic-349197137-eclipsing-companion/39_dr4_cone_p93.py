"""Step 39: positional check, 21 arcsec (one TESS pixel), in Gaia DR4 tables that hold eclipsing binaries, orbits and exoplanet
candidates (joined to gaiadr4.gaia_source for positions). Positive control: the same cone around a row of each table (its first row),
which must return that row. [p93 copy: stars from a CSV] Usage: 39_dr4_cone_p93.py out.json stars.csv"""
import json, sys
from tap import tap, GAIA
T = ["vari_eclipsing_binary", "nss_two_body_orbit", "gaia_exoplanet_candidates", "vari_planetary_transit", "nss_multiplicity"]
import csv as _csv
STARS = {r["tic"]: (float(r["ra"]), float(r["dec"])) for r in _csv.DictReader(open(sys.argv[2]))}
out = dict(radius_arcsec=21, controls={}, stars={k: {} for k in STARS})
def cone(t, ra, dec):
    return [str(x["source_id"]) for x in tap(GAIA, "SELECT t.source_id FROM gaiadr4.%s AS t JOIN gaiadr4.gaia_source AS g ON g.source_id = t.source_id WHERE CONTAINS(POINT(g.ra, g.dec), CIRCLE(%f, %f, %f)) = 1" % (t, ra, dec, 21 / 3600))]
for t in T:
    try:
        r = tap(GAIA, "SELECT TOP 1 g.source_id, g.ra, g.dec FROM gaiadr4.%s AS t JOIN gaiadr4.gaia_source AS g ON g.source_id = t.source_id" % t)[0]
        out["controls"][t] = "ok" if str(r["source_id"]) in cone(t, float(r["ra"]), float(r["dec"])) else "control failed"
    except Exception as e: out["controls"][t] = "error " + repr(e)[:100]
    for k, (ra, dec) in STARS.items():
        if out["controls"][t] != "ok": out["stars"][k][t] = "not checked"; continue
        try: out["stars"][k][t] = cone(t, ra, dec)
        except Exception as e: out["stars"][k][t] = "error " + repr(e)[:100]
print(json.dumps(out, indent=1)); json.dump(out, open(sys.argv[1], "w"), indent=1)
