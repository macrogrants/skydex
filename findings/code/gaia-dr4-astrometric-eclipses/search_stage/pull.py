import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tap import qa
cols = """o.source_id, o.solution_type, o.period, o.period_error, o.t_periastron, o.t_periastron_error, o.eccentricity, o.eccentricity_error,
 o.inclination, o.inclination_error, o.arg_periastron, o.arg_periastron_error, o.semi_major_axis, o.semi_amplitude_primary, o.semi_amplitude_secondary,
 o.mass_function, o.mass_ratio, o.significance, s.ra, s.dec, s.phot_g_mean_mag, s.bp_rp, s.parallax,
 ap.radius_flame, ap.mass_flame, ap.radius_gspphot, ap.teff_gspphot, ap.logg_gspphot"""
excl = """AND o.source_id NOT IN (SELECT v.source_id FROM gaiadr4.vari_eclipsing_binary v)
 AND o.source_id NOT IN (SELECT e.source_id FROM gaiadr4.nss_two_body_orbit e WHERE e.solution_type LIKE 'Eclipsing%')"""
sel = {
 "astro": "o.solution_type='AstroSpectroSB1' AND ABS(o.inclination-90)<6 AND o.period BETWEEN 2 AND 600 AND s.phot_g_mean_mag<13.5",
 "orbital": "o.solution_type IN ('Orbital','OrbitalAlternative') AND ABS(o.inclination-90)<3 AND o.period BETWEEN 5 AND 400 AND s.phot_g_mean_mag<13.5",
 "sb2": "o.solution_type='SB2' AND o.period BETWEEN 2 AND 150 AND s.phot_g_mean_mag<13.5",
 "sb1": "o.solution_type='SB1' AND o.period BETWEEN 2 AND 30 AND s.phot_g_mean_mag<12.5",
}
which = sys.argv[1]
import pandas as pd, numpy as np
parts = []
step = float(sys.argv[2]) if len(sys.argv) > 2 else 10
for d0 in np.arange(-90, 90, step):
    adql = f"""SELECT {cols} FROM gaiadr4.nss_two_body_orbit o JOIN gaiadr4.gaia_source s ON s.source_id=o.source_id
 LEFT OUTER JOIN gaiadr3.astrophysical_parameters ap ON ap.source_id=o.source_id
 WHERE {sel[which]} AND s.dec >= {d0} AND s.dec < {d0+step}"""
    for k in range(3):
        try: parts.append(qa(adql, maxwait=900)); break
        except Exception as e: print("retry", d0, k, str(e)[-120:].replace(chr(10)," "), flush=True)
    else: print("FAILED band", d0, flush=True)
    print(which, d0, sum(len(p) for p in parts), flush=True)
t = pd.concat(parts, ignore_index=True); t.to_csv(f"{which}.csv", index=False); print(which, len(t))
