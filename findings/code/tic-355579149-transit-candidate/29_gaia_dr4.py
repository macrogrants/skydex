"""Step 29: Gaia DR4 main-table flags for each candidate (through dr3_neighbourhood): variability flag, score and best class, RUWE,
radial velocity and its goodness of fit, image-parameter multi-peak fraction; DR3 RV amplitude; DR4 NSS tables; DR3 neighbours
within 42 arcsec. Positive control for the variability flag: FU Pup (DR3 5718992633890406912) must be flagged VARIABLE.
Usage: 29_gaia_dr4.py survivors.csv out.json"""
import sys, csv, json
from tap import tap, GAIA
M = "g.source_id, g.phot_g_mean_mag, g.parallax, g.ruwe, g.phot_variable_flag, g.phot_variable_score, g.phot_variable_best_class, g.radial_velocity, g.radial_velocity_error, g.rv_nb_transits, g.rv_renormalised_gof, g.rv_single_outlier_probability, g.rv_assumed_sb2, g.has_systemic_rv, g.vbroad, g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.astrometric_excess_noise"
def row(t): return [{k: (None if str(r[k]) in ("--", "nan", "") else (r[k].item() if hasattr(r[k], "item") else str(r[k]))) for k in t.colnames} for r in t]
def main(sid): return row(tap(GAIA, "SELECT d.angular_distance, %s FROM gaiadr4.dr3_neighbourhood AS d JOIN gaiadr4.gaia_source AS g ON g.source_id = d.source_id WHERE d.dr3_source_id = %s" % (M, sid)))
out = dict(control_FU_Pup=main(5718992633890406912), stars={})
tabs = [str(x["table_name"]) for x in tap(GAIA, "SELECT table_name FROM tap_schema.tables WHERE schema_name = \x27gaiadr4\x27") if any(k in str(x["table_name"]) for k in ("nss_", "vari_", "two_body", "exoplanet"))]
out["dr4_tables_checked"] = tabs
for r in csv.DictReader(open(sys.argv[1])):
    sid = r["gaia_source_id"]; o = dict(dr4_main=main(sid)); hits = {}; errs = []
    for d4 in [x["source_id"] for x in o["dr4_main"]]:
        for t in tabs:
            try:
                n = len(tap(GAIA, "SELECT TOP 5 source_id FROM %s WHERE source_id = %s" % (t, d4)))
                if n: hits[t] = n
            except Exception as e: errs.append(t + ": " + repr(e)[:60])
    o["dr4_table_hits"] = hits; o["dr4_table_errors"] = errs
    o["dr3"] = row(tap(GAIA, "SELECT source_id, ruwe, radial_velocity, radial_velocity_error, rv_nb_transits, rv_amplitude_robust, rv_chisq_pvalue, rv_renormalised_gof, phot_variable_flag, non_single_star, ipd_frac_multi_peak, teff_gspphot, logg_gspphot FROM gaiadr3.gaia_source WHERE source_id = %s" % sid))
    o["dr3_neighbours_42as"] = row(tap(GAIA, "SELECT source_id, phot_g_mean_mag, phot_rp_mean_mag, DISTANCE(POINT(ra, dec), POINT(%s, %s))*3600 AS sep FROM gaiadr3.gaia_source WHERE CONTAINS(POINT(ra, dec), CIRCLE(%s, %s, %f)) = 1 ORDER BY sep" % (r["ra"], r["dec"], r["ra"], r["dec"], 42 / 3600)))
    out["stars"][r["tic"]] = o
json.dump(out, open(sys.argv[2], "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
