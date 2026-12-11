"""ZZ Ceti candidate RLMCV 09-011245: full Gaia DR3 record of the matched source and of every Gaia source within 5 arcsec,
Gaia DR3 variability tables, and the Gaia EDR3 distances of Bailer-Jones et al. (2021).  Read-only public TAP queries.
usage (project root): python code/lmcvar/20_zz_gaia.py"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import io, time, requests, pandas as pd
W = "work/lmcvar/zz"; RA, DEC = 80.213913, -69.197687
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"; H = {"User-Agent": "python-catalog-client"}
def tap(q, tag):
    r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=180)
    ok = r.status_code == 200
    t = pd.read_csv(io.StringIO(r.text)) if ok else pd.DataFrame()
    open(f"{W}/query_log.csv", "a").write("%s,%s,%s,%d,%d\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), tag, "gea.esac.esa.int", r.status_code, len(t)))
    if not ok: print(tag, "FAILED", r.status_code, r.text[:300])
    return t
cone = "1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))" % (RA, DEC, 5 / 3600)
g = tap("SELECT *, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep FROM gaiadr3.gaia_source WHERE %s ORDER BY sep" % (RA, DEC, cone), "gaia_source_cone5")
g.to_csv(f"{W}/gaia_cone5_full.csv", index=False)
cols = ["source_id", "sep", "ra", "dec", "ref_epoch", "parallax", "parallax_error", "parallax_over_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe", "astrometric_excess_noise", "astrometric_excess_noise_sig",
        "astrometric_params_solved", "astrometric_n_good_obs_al", "visibility_periods_used", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude", "ipd_frac_odd_win", "duplicated_source",
        "phot_g_mean_mag", "phot_g_mean_flux_over_error", "phot_g_n_obs", "phot_bp_mean_mag", "phot_bp_mean_flux_over_error", "phot_bp_n_obs", "phot_rp_mean_mag", "phot_rp_mean_flux_over_error", "phot_rp_n_obs",
        "phot_bp_rp_excess_factor", "phot_bp_n_blended_transits", "phot_rp_n_blended_transits", "phot_bp_n_contaminated_transits", "phot_rp_n_contaminated_transits", "bp_rp", "phot_variable_flag", "nu_eff_used_in_astrometry", "pseudocolour", "pseudocolour_error",
        "non_single_star", "in_qso_candidates", "in_galaxy_candidates", "has_xp_continuous", "has_epoch_photometry", "classprob_dsc_combmod_whitedwarf", "classprob_dsc_combmod_star", "teff_gspphot", "l", "b"]
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(g[[c for c in cols if c in g.columns]].T.to_string())
sid = int(g.source_id.iloc[0])
for tab in ["vari_summary", "vari_classifier_result", "vari_short_timescale", "vari_rotation_modulation", "vari_eclipsing_binary"]:
    v = tap("SELECT * FROM gaiadr3.%s WHERE source_id=%d" % (tab, sid), "gaia_" + tab); print(tab, len(v))
# control for the variability tables: a known Gaia DR3 variable must return a row
c = tap("SELECT TOP 1 source_id FROM gaiadr3.vari_summary", "gaia_vari_summary_control"); print("vari_summary control rows", len(c))
d = tap("SELECT * FROM external.gaiaedr3_distance WHERE source_id=%d" % sid, "gaiaedr3_distance"); print(d.T.to_string()); d.to_csv(f"{W}/gaia_distance.csv", index=False)
