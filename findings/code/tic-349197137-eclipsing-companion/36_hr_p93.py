"""Host screen (b): absolute G vs the median of Gaia DR3 stars within 50 pc (parallax_over_error > 20, RUWE < 1.4) at the same BP-RP (+-0.03).
Extinction not applied (stated). Done for the Gaia DR3 row and for the DR4 row(s) (DR4 resolves TIC 103943494 into two sources).
[p93 copy: stars from a CSV (tic, gaia_source_id); DR4 rows = dr3_neighbourhood matches within 1 arcsec.] Usage: 36_hr_p93.py out.json stars.csv"""
import json, sys, numpy as np
from tap import tap, GAIA
import pandas as _pd
_c = _pd.read_csv(sys.argv[2]); S = {int(r.tic): int(r.gaia_source_id) for r in _c.itertuples()}
S4 = {}
for tic, sid in S.items():
    _n = tap(GAIA, "SELECT source_id FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id = %d AND angular_distance < 1.0" % sid)
    S4[tic] = [int(x) for x in _n["source_id"]]
out = {}
for tic, sid in S.items():
    r = tap(GAIA, "SELECT source_id, phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe, teff_gspphot, logg_gspphot, mh_gspphot, ag_gspphot, ebpminrp_gspphot, non_single_star, phot_variable_flag FROM gaiadr3.gaia_source WHERE source_id = %d" % sid)[0]
    c = float(r["bp_rp"]); MG = float(r["phot_g_mean_mag"]) + 5 * np.log10(float(r["parallax"]) / 100)
    ref = tap(GAIA, "SELECT phot_g_mean_mag + 5*LOG10(parallax/100) AS mg FROM gaiadr3.gaia_source WHERE parallax > 20 AND parallax_over_error > 20 AND ruwe < 1.4 AND bp_rp BETWEEN %f AND %f" % (c - 0.03, c + 0.03))
    mg = np.array(ref["mg"], float); med = float(np.median(mg))
    o = {k: (None if str(r[k]) in ("--", "nan") else float(r[k]) if k != "phot_variable_flag" else str(r[k])) for k in r.colnames}
    o.update(M_G=MG, ms_median_M_G=med, n_ref=len(mg), above_ms_mag=med - MG, frac_ref_fainter=float(np.mean(mg > MG)))
    o["dr4"] = []
    for s4 in S4[tic]:
        q = tap(GAIA, "SELECT source_id, phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe, ipd_frac_multi_peak FROM gaiadr4.gaia_source WHERE source_id = %d" % s4)[0]
        d = {k: (None if str(q[k]) in ("--", "nan") else float(q[k])) for k in q.colnames}; d["source_id"] = str(s4)
        d["M_G"] = d["phot_g_mean_mag"] + 5 * np.log10(d["parallax"] / 100)
        if d["bp_rp"] is not None:
            rr = tap(GAIA, "SELECT phot_g_mean_mag + 5*LOG10(parallax/100) AS mg FROM gaiadr3.gaia_source WHERE parallax > 20 AND parallax_over_error > 20 AND ruwe < 1.4 AND bp_rp BETWEEN %f AND %f" % (d["bp_rp"] - 0.03, d["bp_rp"] + 0.03))
            g = np.array(rr["mg"], float); d["ms_median_M_G"] = float(np.median(g)); d["above_ms_mag"] = d["ms_median_M_G"] - d["M_G"]
        o["dr4"].append(d)
    out[str(tic)] = o; print(tic, json.dumps(o))
json.dump(out, open(sys.argv[1], "w"), indent=1)
