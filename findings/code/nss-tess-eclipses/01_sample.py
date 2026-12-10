"""Step 1: define the sample from Gaia DR3 nss_two_body_orbit.
The ESA archive timed out on the single query on 2026-12-09, so the identical WHERE clause is run in period
slices [lo, hi) that tile 1 <= P <= 100 d; the union is the sample. Output: sample_gaia.csv."""
import numpy as np, time
from astropy.table import Table, join, unique, vstack
from tap import tap, GAIA
TYPES = "(\x27Orbital\x27,\x27SB1\x27,\x27SB1C\x27,\x27SB2\x27,\x27SB2C\x27,\x27AstroSpectroSB1\x27)"
ADQL = """SELECT n.source_id, n.nss_solution_type, n.period, n.period_error,
 n.t_periastron, n.eccentricity, n.semi_amplitude_primary, n.semi_amplitude_secondary,
 n.significance, n.flags, n.goodness_of_fit,
 g.ra, g.dec, g.pmra, g.pmdec, g.parallax, g.phot_g_mean_mag, g.bp_rp, g.ruwe,
 g.phot_variable_flag
FROM gaiadr3.nss_two_body_orbit AS n
JOIN gaiadr3.gaia_source AS g ON n.source_id = g.source_id
WHERE n.nss_solution_type IN {types}
 AND g.phot_g_mean_mag < 12 AND n.period >= {lo} AND n.period < {hi}"""
open("sample_adql.txt","w").write(ADQL.format(types=TYPES, lo="<lo>", hi="<hi>") + "\n\nslices: " )
edges = [1,1.5,2,2.5,3,3.5,4,5,6,7,8,9,10,12,14,16,18,20,25,30,35,40,50,60,70,80,90,100.0000001]
parts = []
for lo, hi in zip(edges[:-1], edges[1:]):
    t = tap(GAIA, ADQL.format(types=TYPES, lo=lo, hi=hi))
    print(lo, hi, len(t), flush=True); parts.append(t)
    for c in t.colnames:
        if t[c].dtype.kind in "SUO" and c not in ("nss_solution_type","phot_variable_flag"): t[c] = np.ma.filled(t[c].astype(float), np.nan) if len(t) else t[c]
open("sample_adql.txt","a").write(str(edges) + "\n")
t = vstack(parts)
t.sort(["source_id","nss_solution_type","period"])
t = unique(t, keys=["source_id","nss_solution_type","period"], keep="first")
print("rows", len(t), "unique sources", len(set(t["source_id"])))
t.write("sample_gaia.csv", overwrite=True)
