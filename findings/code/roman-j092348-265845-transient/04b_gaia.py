"""Gaia DR3 sources (G < 20.7) over the footprint of a field, from the ESA Gaia archive TAP (public, anonymous, generic client name).
Used for (a) the bright-star veto, (b) labelling candidates that are Galactic stars (significant proper motion or parallax).
usage: 04b_gaia.py <field>   -> work/transients2/<field>/gaia.csv  (ra, dec, gmag, bp_rp, pm, pm_error, parallax, parallax_error, var, ruwe, source_id)
Query date is written to work/transients2/<field>/gaia_query.txt"""
import sys, os, io, time, datetime, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
from fields2 import FIELDS
field = sys.argv[1]; cfg = FIELDS[field]; out = "work/transients2/%s" % field; os.makedirs(out, exist_ok=True)
E, FP = T.load_exposures(cfg["progs"], cfg.get("box"))
# occupied 0.5-degree cells (in Dec and RA*cos Dec) within 0.65 deg of any exposure centre
cells = set()
for ra, dec in set(zip(E.cra.round(2), E.cdec.round(2))):
    for dd in np.arange(-0.65, 0.66, 0.25):
        for dr in np.arange(-0.65, 0.66, 0.25):
            d = dec + dd; r = (ra + dr / max(0.05, np.cos(np.radians(d)))) % 360
            cells.add((int(np.floor(d / 0.5)), int(np.floor(r * np.cos(np.radians(np.floor(d / 0.5) * 0.5 + 0.25)) / 0.5))))
print(field, len(cells), "cells of 0.25 deg^2")
parts = []; s = requests.Session(); s.headers["User-Agent"] = "python-requests"
for n, (jd, jr) in enumerate(sorted(cells)):
    d0, d1 = jd * 0.5, jd * 0.5 + 0.5; c = np.cos(np.radians(d0 + 0.25)); r0, r1 = jr * 0.5 / c, (jr + 1) * 0.5 / c
    q = ("SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmra_error, pmdec, pmdec_error, parallax, parallax_error, phot_variable_flag, ruwe "
         "FROM gaiadr3.gaia_source WHERE ra >= %.6f AND ra < %.6f AND dec >= %.6f AND dec < %.6f AND phot_g_mean_mag < 20.7" % (r0, r1, d0, d1))
    for attempt in range(4):
        try:
            r = s.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=(20, 300)); r.raise_for_status()
            parts.append(pd.read_csv(io.StringIO(r.text))); break
        except Exception as e:
            print("  retry", n, repr(e)[:100]); time.sleep(5)
    else: raise SystemExit("Gaia query failed for cell %s" % ((jd, jr),))
    if n % 20 == 0: print("  cell %d/%d rows so far %d" % (n, len(cells), sum(map(len, parts))), flush=True)
g = pd.concat(parts, ignore_index=True).drop_duplicates("source_id")
pmsig = np.hypot(g.pmra / g.pmra_error, g.pmdec / g.pmdec_error); pm = np.hypot(g.pmra, g.pmdec)
o = pd.DataFrame(dict(source_id=g.source_id, ra=g.ra, dec=g.dec, gmag=g.phot_g_mean_mag, bp_rp=g.bp_rp, pm=pm, pm_error=pm / pmsig, parallax=g.parallax, parallax_error=g.parallax_error,
                      var=g.phot_variable_flag, ruwe=g.ruwe, pmra=g.pmra, pmdec=g.pmdec))
o.to_csv(out + "/gaia.csv", index=False)
open(out + "/gaia_query.txt", "w").write("Gaia DR3 gaia_source via ESA TAP sync, %d cells, %d rows, queried %s UTC\n" % (len(cells), len(o), datetime.datetime.utcnow().isoformat(timespec="seconds")))
print(field, len(o), "Gaia sources; G<18:", (o.gmag < 18).sum(), "; G<12:", (o.gmag < 12).sum(), "; max rows in one cell:", max(map(len, parts)))
