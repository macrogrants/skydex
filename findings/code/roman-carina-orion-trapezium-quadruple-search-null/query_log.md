# Query log (every outside request made for the Trapezium search)

All requests were read-only, anonymous, with the generic User-Agent `astro-research-script/1.0`. Times are UTC.
Raw responses are under `work/trapezium/queries/` (paths relative to the project root).

829 records.

## 1. 2026-12-11T22:18:22Z  `release_page`
- service: note
- status: 
- rows: n/a
- saved: work/trapezium/queries/release_page.html
- query / URL:
```
curl GET https://science.nasa.gov/asset/roman/carina-nebula-complex/ at 2026-12-11T22:14:54Z -> HTTP 200, 355561 bytes, saved
```

## 2. 2026-12-11T22:18:22Z  `release_images`
- service: note
- status: 
- rows: n/a
- saved: work/trapezium/images/release/
- query / URL:
```
curl GET https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg (6000x3731, 32703391 bytes), .../jcr:content/renditions/2000x1244.jpg (3561588 bytes), .../jcr:content/renditions/Full-Res-For-Print.tif (2229179222 bytes) at 2026-12-11T22:17Z
```

## 3. 2026-12-11T22:18:22Z  `vizier_tablecheck_B_wds_wds`
- service: https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync
- status: EXCEPTION
- rows: n/a
- saved: (nothing saved)
- error: `SConnectionPool(host='tapvizier.cds.unistra.fr', port=443): Max retries exceeded with url: /TAPVizieR/tap/sync (Caused by ConnectTimeoutError(<HTTPSConnection(host='tapvizier.cds.unistra.fr', port=443) at 0x7f4ad3c61640>, 'Connection to tapvizier.cds.unistra.fr timed out. (connect timeout=600)'))"))`
- query / URL:
```
SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'B/wds/wds%'
```

## 4. 2026-12-11T22:27:48Z  `gaia_count`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 408  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/gaia_count.csv.error
- query / URL:
```
SELECT COUNT(*) AS n FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', 160.771860, -59.229049, 160.213902, -57.739541, 158.383011, -57.912572, 158.864189, -59.409603))
```

## 5. 2026-12-11T22:29:43Z  `gaia_footprint_padded`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: ABORTED  (FAILED)
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', 160.771860, -59.229049, 160.213902, -57.739541, 158.383011, -57.912572, 158.864189, -59.409603))
```

## 6. 2026-12-11T22:33:14Z  `gaia_tiles/gaia_tile_ra158.25_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: ABORTED  (FAILED)
- rows: n/a
- saved: (nothing saved)
- error: `_source."dec",ARRAY[158.2500,-58.5000,158.5000,-58.5000,158.5000,-58.3750,158.2500,-58.3750])) Limit 400000 Because: ERROR: canceling statement due to user request, duration:58559.172 </INFO> <INFO name="HttpErrorCode" value="-1"/> <INFO name="Action" value="Executing ADQL"/> </RESOURCE> </VOTABLE> `
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', 158.2500, -58.5000, 158.5000, -58.5000, 158.5000, -58.3750, 158.2500, -58.3750))
```

## 7. 2026-12-11T22:34:57Z  `gaia_tiles/gaia_tile_ra158.25_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: ABORTED  (FAILED)
- rows: n/a
- saved: (nothing saved)
- error: `_source."dec",ARRAY[158.2500,-58.5000,158.5000,-58.5000,158.5000,-58.3750,158.2500,-58.3750])) Limit 400000 Because: ERROR: canceling statement due to user request, duration:56056.053 </INFO> <INFO name="HttpErrorCode" value="-1"/> <INFO name="Action" value="Executing ADQL"/> </RESOURCE> </VOTABLE> `
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', 158.2500, -58.5000, 158.5000, -58.5000, 158.5000, -58.3750, 158.2500, -58.3750))
```

## 8. 2026-12-11T22:27:27Z  `vizier_tablecheck_J_ApJS_235_6`
- service: https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync
- status: EXCEPTION
- rows: n/a
- saved: (nothing saved)
- error: `SConnectionPool(host='tapvizier.cds.unistra.fr', port=443): Max retries exceeded with url: /TAPVizieR/tap/sync (Caused by ConnectTimeoutError(<HTTPSConnection(host='tapvizier.cds.unistra.fr', port=443) at 0x7f4ad3c634a0>, 'Connection to tapvizier.cds.unistra.fr timed out. (connect timeout=600)'))"))`
- query / URL:
```
SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'J/ApJS/235/6%'
```

## 9. 2026-12-11T22:38:11Z  `gaia_tiles/gaia_tile_ra158.00_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 17914
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.00_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.0000 AND ra < 158.5000 AND dec >= -58.5000 AND dec < -58.2500
```

## 10. 2026-12-11T22:39:06Z  `track1/vizier_B_wds`
- service: vizier.idia.ac.za
- status: 200
- rows: 56
- saved: work/trapezium/queries/track1/vizier_B_wds.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 11. 2026-12-11T22:39:08Z  `track1/vizier_J_ApJS_235_6`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/track1/vizier_J_ApJS_235_6.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 12. 2026-12-11T22:39:09Z  `track1/vizier_I_134`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_I_134.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I%2F134&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 13. 2026-12-11T22:39:11Z  `track1/vizier_J_ApJ_541_841`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_J_ApJ_541_841.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 14. 2026-12-11T22:39:12Z  `track1/vizier_V_44`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_V_44.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=V%2F44&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 15. 2026-12-11T22:39:15Z  `track1/vizier_J_MNRAS_506_2269`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_J_MNRAS_506_2269.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.555122+-58.576422&-c.rs=3120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 16. 2026-12-11T22:38:56Z  `gaia_tiles/gaia_tile_ra158.00_dec-58.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 10412
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.00_dec-58.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.0000 AND ra < 158.5000 AND dec >= -58.2500 AND dec < -58.0000
```

## 17. 2026-12-11T22:39:18Z  `gaia_tiles/gaia_tile_ra158.00_dec-58.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 7520
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.00_dec-58.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.0000 AND ra < 158.5000 AND dec >= -58.0000 AND dec < -57.7500
```

## 18. 2026-12-11T22:39:44Z  `track1/simbad_multiples_cone`
- service: https://simbad.cds.unistra.fr/simbad/sim-tap/sync
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/track1/simbad_multiples_cone.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.coo_bibcode, b.sp_type, b.plx_value, b.pmra, b.pmdec, b.nbref
FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.555122, -58.576422, 0.8667)) = 1 AND b.otype = '**..'
```

## 19. 2026-12-11T22:40:02Z  `track1/simbad_multiples_cone`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 711
- saved: work/trapezium/queries/track1/simbad_multiples_cone.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.coo_bibcode, b.sp_type, b.plx_value, b.pmra, b.pmdec, b.nbref
FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.555122, -58.576422, 0.8667)) = 1 AND b.otype = '**..'
```

## 20. 2026-12-11T22:40:04Z  `track1/simbad_otype_census_cone`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 77
- saved: work/trapezium/queries/track1/simbad_otype_census_cone.csv
- query / URL:
```
SELECT otype, COUNT(*) AS n FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 159.555122, -58.576422, 0.8667)) = 1 GROUP BY otype ORDER BY n DESC
```

## 21. 2026-12-11T22:39:42Z  `gaia_tiles/gaia_tile_ra158.50_dec-59.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 15625
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-59.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -59.5000 AND dec < -59.2500
```

## 22. 2026-12-11T22:40:10Z  `gaia_tiles/gaia_tile_ra158.50_dec-59.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 10969
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-59.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -59.2500 AND dec < -59.0000
```

## 23. 2026-12-11T22:40:42Z  `gaia_tiles/gaia_tile_ra158.50_dec-59.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9715
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-59.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -59.0000 AND dec < -58.7500
```

## 24. 2026-12-11T22:41:15Z  `gaia_tiles/gaia_tile_ra158.50_dec-58.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 14535
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-58.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -58.7500 AND dec < -58.5000
```

## 25. 2026-12-11T22:41:53Z  `gaia_tiles/gaia_tile_ra158.50_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 11559
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -58.5000 AND dec < -58.2500
```

## 26. 2026-12-11T22:42:27Z  `gaia_tiles/gaia_tile_ra158.50_dec-58.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 12013
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-58.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -58.2500 AND dec < -58.0000
```

## 27. 2026-12-11T22:43:04Z  `gaia_tiles/gaia_tile_ra158.50_dec-58.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 8773
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra158.50_dec-58.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 158.5000 AND ra < 159.0000 AND dec >= -58.0000 AND dec < -57.7500
```

## 28. 2026-12-11T22:43:38Z  `gaia_tiles/gaia_tile_ra159.00_dec-59.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 15989
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-59.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -59.5000 AND dec < -59.2500
```

## 29. 2026-12-11T22:45:03Z  `mamajek_EEM_dwarf_table`
- service: www.pas.rochester.edu
- status: 200
- rows: 587
- saved: work/trapezium/queries/mamajek_EEM_dwarf_table.txt
- query / URL:
```
https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt
```

## 30. 2026-12-11T22:44:13Z  `gaia_tiles/gaia_tile_ra159.00_dec-59.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 12194
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-59.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -59.2500 AND dec < -59.0000
```

## 31. 2026-12-11T22:45:09Z  `gaia_tiles/gaia_tile_ra159.00_dec-59.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 4756
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-59.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -59.0000 AND dec < -58.7500
```

## 32. 2026-12-11T22:36:26Z  `vizier_tablecheck_V_44`
- service: https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync
- status: EXCEPTION
- rows: n/a
- saved: (nothing saved)
- error: `SConnectionPool(host='tapvizier.cds.unistra.fr', port=443): Max retries exceeded with url: /TAPVizieR/tap/sync (Caused by ConnectTimeoutError(<HTTPSConnection(host='tapvizier.cds.unistra.fr', port=443) at 0x7f4ad3c60a70>, 'Connection to tapvizier.cds.unistra.fr timed out. (connect timeout=600)'))"))`
- query / URL:
```
SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'V/44%'
```

## 33. 2026-12-11T22:45:24Z  `gaia_tiles/gaia_tile_ra159.00_dec-58.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 8270
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-58.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -58.7500 AND dec < -58.5000
```

## 34. 2026-12-11T22:45:59Z  `gaia_tiles/gaia_tile_ra159.00_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 5396
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -58.5000 AND dec < -58.2500
```

## 35. 2026-12-11T22:46:14Z  `gaia_tiles/gaia_tile_ra159.00_dec-58.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9516
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-58.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -58.2500 AND dec < -58.0000
```

## 36. 2026-12-11T22:46:30Z  `gaia_tiles/gaia_tile_ra159.00_dec-58.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9520
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.00_dec-58.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.0000 AND ra < 159.5000 AND dec >= -58.0000 AND dec < -57.7500
```

## 37. 2026-12-11T22:47:00Z  `gaia_tiles/gaia_tile_ra159.50_dec-59.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 14662
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-59.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -59.5000 AND dec < -59.2500
```

## 38. 2026-12-11T22:47:47Z  `gaia_tiles/gaia_tile_ra159.50_dec-59.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9568
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-59.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -59.2500 AND dec < -59.0000
```

## 39. 2026-12-11T22:48:12Z  `track1/vizier_I_134_allsky`
- service: vizier.idia.ac.za
- status: 200
- rows: 1012
- saved: work/trapezium/queries/track1/vizier_I_134_allsky.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I%2F134&-out.all=1&-out.max=unlimited&-out.add=_RAJ2000%2C_DEJ2000
```

## 40. 2026-12-11T22:48:16Z  `track1/vizier_J_ApJ_541_841_allsky`
- service: vizier.idia.ac.za
- status: 200
- rows: 2167
- saved: work/trapezium/queries/track1/vizier_J_ApJ_541_841_allsky.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-out.all=1&-out.max=unlimited&-out.add=_RAJ2000%2C_DEJ2000
```

## 41. 2026-12-11T22:48:15Z  `gaia_tiles/gaia_tile_ra159.50_dec-59.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 5810
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-59.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -59.0000 AND dec < -58.7500
```

## 42. 2026-12-11T22:48:31Z  `gaia_tiles/gaia_tile_ra159.50_dec-58.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 8998
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-58.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -58.7500 AND dec < -58.5000
```

## 43. 2026-12-11T22:48:53Z  `gaia_tiles/gaia_tile_ra159.50_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 5918
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -58.5000 AND dec < -58.2500
```

## 44. 2026-12-11T22:49:21Z  `gaia_tiles/gaia_tile_ra159.50_dec-58.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 6990
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-58.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -58.2500 AND dec < -58.0000
```

## 45. 2026-12-11T22:49:55Z  `gaia_tiles/gaia_tile_ra159.50_dec-58.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 11506
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-58.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -58.0000 AND dec < -57.7500
```

## 46. 2026-12-11T22:50:25Z  `gaia_tiles/gaia_tile_ra159.50_dec-57.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 13076
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra159.50_dec-57.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 159.5000 AND ra < 160.0000 AND dec >= -57.7500 AND dec < -57.5000
```

## 47. 2026-12-11T22:51:15Z  `gaia_tiles/gaia_tile_ra160.00_dec-59.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 7462
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-59.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -59.5000 AND dec < -59.2500
```

## 48. 2026-12-11T22:51:44Z  `gaia_tiles/gaia_tile_ra160.00_dec-59.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 12016
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-59.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -59.2500 AND dec < -59.0000
```

## 49. 2026-12-11T22:52:14Z  `gaia_tiles/gaia_tile_ra160.00_dec-59.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 11545
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-59.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -59.0000 AND dec < -58.7500
```

## 50. 2026-12-11T22:52:36Z  `gaia_tiles/gaia_tile_ra160.00_dec-58.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 12875
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-58.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -58.7500 AND dec < -58.5000
```

## 51. 2026-12-11T22:53:09Z  `gaia_tiles/gaia_tile_ra160.00_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 13330
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -58.5000 AND dec < -58.2500
```

## 52. 2026-12-11T22:53:34Z  `gaia_tiles/gaia_tile_ra160.00_dec-58.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 7620
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-58.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -58.2500 AND dec < -58.0000
```

## 53. 2026-12-11T22:45:26Z  `vizier_tablecheck_J_ApJ_541_841`
- service: https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync
- status: EXCEPTION
- rows: n/a
- saved: (nothing saved)
- error: `SConnectionPool(host='tapvizier.cds.unistra.fr', port=443): Max retries exceeded with url: /TAPVizieR/tap/sync (Caused by ConnectTimeoutError(<HTTPSConnection(host='tapvizier.cds.unistra.fr', port=443) at 0x7f4ad3c63e90>, 'Connection to tapvizier.cds.unistra.fr timed out. (connect timeout=600)'))"))`
- query / URL:
```
SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'J/ApJ/541/841%'
```

## 54. 2026-12-11T22:53:59Z  `gaia_tiles/gaia_tile_ra160.00_dec-58.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9341
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-58.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -58.0000 AND dec < -57.7500
```

## 55. 2026-12-11T22:54:26Z  `gaia_tiles/gaia_tile_ra160.00_dec-57.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 13836
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.00_dec-57.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.0000 AND ra < 160.5000 AND dec >= -57.7500 AND dec < -57.5000
```

## 56. 2026-12-11T22:54:59Z  `gaia_tiles/gaia_tile_ra160.50_dec-59.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 6589
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.50_dec-59.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.5000 AND ra < 161.0000 AND dec >= -59.5000 AND dec < -59.2500
```

## 57. 2026-12-11T22:55:22Z  `gaia_tiles/gaia_tile_ra160.50_dec-59.250`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 9882
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.50_dec-59.250.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.5000 AND ra < 161.0000 AND dec >= -59.2500 AND dec < -59.0000
```

## 58. 2026-12-11T22:55:38Z  `gaia_tiles/gaia_tile_ra160.50_dec-59.000`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 11318
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.50_dec-59.000.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.5000 AND ra < 161.0000 AND dec >= -59.0000 AND dec < -58.7500
```

## 59. 2026-12-11T22:55:55Z  `gaia_tiles/gaia_tile_ra160.50_dec-58.750`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 18179
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.50_dec-58.750.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.5000 AND ra < 161.0000 AND dec >= -58.7500 AND dec < -58.5000
```

## 60. 2026-12-11T22:56:36Z  `gaia_tiles/gaia_tile_ra160.50_dec-58.500`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 19744
- saved: work/trapezium/queries/gaia_tiles/gaia_tile_ra160.50_dec-58.500.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 160.5000 AND ra < 161.0000 AND dec >= -58.5000 AND dec < -58.2500
```

## 61. 2026-12-11T22:57:17Z  `gaia_all`
- service: note
- status: 
- rows: n/a
- saved: work/trapezium/gaia_all.parquet
- query / URL:
```
merged 38 Gaia tiles -> 226251 unique sources inside padded footprint
```

## 62. 2026-12-11T22:54:26Z  `vizier_tablecheck_J_MNRAS_506_2269`
- service: https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync
- status: EXCEPTION
- rows: n/a
- saved: (nothing saved)
- error: `SConnectionPool(host='tapvizier.cds.unistra.fr', port=443): Max retries exceeded with url: /TAPVizieR/tap/sync (Caused by ConnectTimeoutError(<HTTPSConnection(host='tapvizier.cds.unistra.fr', port=443) at 0x7f4ad3c63380>, 'Connection to tapvizier.cds.unistra.fr timed out. (connect timeout=600)'))"))`
- query / URL:
```
SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'J/MNRAS/506/2269%'
```

## 63. 2026-12-11T23:06:59Z  `track1/simbad_control_tet01OriC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/track1/simbad_control_tet01OriC.csv
- query / URL:
```
SELECT b.main_id, b.ra, b.dec, b.otype FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = '* tet01 Ori C'
```

## 64. 2026-12-11T23:06:59Z  `track1/vizier_B_wds_control_OrionTrapezium`
- service: vizier.idia.ac.za
- status: 200
- rows: 117
- saved: work/trapezium/queries/track1/vizier_B_wds_control_OrionTrapezium.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=83.818610+-5.389701&-c.rs=120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 65. 2026-12-11T23:07:00Z  `track1/vizier_J_ApJS_235_6_control_OrionTrapezium`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/track1/vizier_J_ApJS_235_6_control_OrionTrapezium.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=83.818610+-5.389701&-c.rs=120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 66. 2026-12-11T23:07:02Z  `track1/vizier_I_134_control_OrionTrapezium`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_I_134_control_OrionTrapezium.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I%2F134&-c=83.818610+-5.389701&-c.rs=120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 67. 2026-12-11T23:07:03Z  `track1/vizier_J_ApJ_541_841_control_OrionTrapezium`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_J_ApJ_541_841_control_OrionTrapezium.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=83.818610+-5.389701&-c.rs=120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 68. 2026-12-11T23:07:04Z  `track1/vizier_V_44_control_OrionTrapezium`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/track1/vizier_V_44_control_OrionTrapezium.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=V%2F44&-c=83.818610+-5.389701&-c.rs=120.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 69. 2026-12-11T23:07:24Z  `track1/vizier_MSC_system_10374-5837`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/track1/vizier_MSC_system_10374-5837.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.342831+-58.623012&-c.rs=5.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000&ID=10374-5837
```

## 70. 2026-12-11T23:07:26Z  `track1/vizier_MSC_system_10332-5830`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/track1/vizier_MSC_system_10332-5830.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.295204+-58.498637&-c.rs=5.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000&ID=10332-5830
```

## 71. 2026-12-11T23:07:27Z  `track1/vizier_MSC_hierarchy_10374-5837`
- service: vizier.idia.ac.za
- status: 200
- rows: n/a
- saved: work/trapezium/queries/track1/vizier_MSC_hierarchy_10374-5837.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&ID=10374-5837&-out.all=1&-out.max=200
```

## 72. 2026-12-11T23:07:30Z  `track1/vizier_MSC_hierarchy_10332-5830`
- service: vizier.idia.ac.za
- status: 200
- rows: n/a
- saved: work/trapezium/queries/track1/vizier_MSC_hierarchy_10332-5830.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&ID=10332-5830&-out.all=1&-out.max=200
```

## 73. 2026-12-11T23:07:32Z  `track1/simbad_children_of_multiples`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 40
- saved: work/trapezium/queries/track1/simbad_children_of_multiples.csv
- query / URL:
```
SELECT h.parent, h.child, h.membership, b.main_id, b.otype, b.ra, b.dec FROM h_link AS h JOIN basic AS b ON b.oid = h.child WHERE h.parent IN (3187271,3187359,3187225,7637477,3186934,3186467,7617412,3186897,3186466,7617013,3187652,3185980,24186389,11680827,3185809,3185981,3187243,3185842,3186736,3187199,11642228)
```

## 74. 2026-12-11T23:08:11Z  `other_fields/wds_05189S6920`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/other_fields/wds_05189S6920.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=79.557142+-69.233153&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 75. 2026-12-11T23:08:13Z  `other_fields/wds_system_05182-6914`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_system_05182-6914.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=05182-6914&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 76. 2026-12-11T23:08:14Z  `other_fields/gaia_cone_05182-6914`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 16768
- saved: work/trapezium/queries/other_fields/gaia_cone_05182-6914.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 79.559792, -69.250305, 0.06667))
```

## 77. 2026-12-11T23:08:34Z  `other_fields/wds_05304S0527`
- service: vizier.idia.ac.za
- status: 200
- rows: 152
- saved: work/trapezium/queries/other_fields/wds_05304S0527.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=83.828279+-5.384185&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 78. 2026-12-11T23:08:35Z  `other_fields/wds_system_05353-0523`
- service: vizier.idia.ac.za
- status: 200
- rows: 42
- saved: work/trapezium/queries/other_fields/wds_system_05353-0523.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=05353-0523&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 79. 2026-12-11T23:08:37Z  `other_fields/gaia_cone_05353-0523`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 725
- saved: work/trapezium/queries/other_fields/gaia_cone_05353-0523.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 83.815918, -5.387306, 0.06667))
```

## 80. 2026-12-11T23:09:02Z  `other_fields/wds_19204N3930`
- service: vizier.idia.ac.za
- status: 200
- rows: 14
- saved: work/trapezium/queries/other_fields/wds_19204N3930.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=290.949532+%2B39.695232&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 81. 2026-12-11T23:09:04Z  `other_fields/wds_system_19238+3942`
- service: vizier.idia.ac.za
- status: 200
- rows: 14
- saved: work/trapezium/queries/other_fields/wds_system_19238+3942.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=19238%2B3942&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 82. 2026-12-11T23:09:05Z  `other_fields/gaia_cone_19238+3942`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 912
- saved: work/trapezium/queries/other_fields/gaia_cone_19238+3942.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 290.947418, 39.702442, 0.06667))
```

## 83. 2026-12-11T23:09:24Z  `other_fields/wds_19396N4029`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_19396N4029.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=295.749470+%2B40.721514&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 84. 2026-12-11T23:09:26Z  `other_fields/wds_system_19429+4043`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_system_19429+4043.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=19429%2B4043&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 85. 2026-12-11T23:09:27Z  `other_fields/gaia_cone_19429+4043`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 1378
- saved: work/trapezium/queries/other_fields/gaia_cone_19429+4043.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 295.734405, 40.721748, 0.06667))
```

## 86. 2026-12-11T23:09:40Z  `other_fields/wds_Trap_344__HD__81162`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_Trap_344__HD__81162.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=141.183458+%2B26.683167&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 87. 2026-12-11T23:09:41Z  `other_fields/wds_system_09247+2641`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_system_09247+2641.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=09247%2B2641&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 88. 2026-12-11T23:09:43Z  `other_fields/gaia_cone_09247+2641`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 53
- saved: work/trapezium/queries/other_fields/gaia_cone_09247+2641.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 141.183502, 26.683193, 0.06667))
```

## 89. 2026-12-11T23:09:55Z  `other_fields/wds_Trap_654__BDp43_3081`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/other_fields/wds_Trap_654__BDp43_3081.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=282.014333+%2B43.860944&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 90. 2026-12-11T23:09:56Z  `other_fields/wds_system_18480+4352`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/other_fields/wds_system_18480+4352.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18480%2B4352&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 91. 2026-12-11T23:09:57Z  `other_fields/gaia_cone_18480+4352`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 310
- saved: work/trapezium/queries/other_fields/gaia_cone_18480+4352.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 282.014343, 43.860943, 0.06667))
```

## 92. 2026-12-11T23:10:14Z  `other_fields/wds_Trap_696__BDp37_3421`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/other_fields/wds_Trap_696__BDp37_3421.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=290.209792+%2B37.654806&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 93. 2026-12-11T23:10:16Z  `other_fields/wds_system_19208+3739`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/other_fields/wds_system_19208+3739.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=19208%2B3739&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 94. 2026-12-11T23:10:17Z  `other_fields/gaia_cone_19208+3739`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 1416
- saved: work/trapezium/queries/other_fields/gaia_cone_19208+3739.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 290.209778, 37.654778, 0.06667))
```

## 95. 2026-12-11T23:10:32Z  `other_fields/wds_Trap_700__ADS_12403_AP`
- service: vizier.idia.ac.za
- status: 200
- rows: 14
- saved: work/trapezium/queries/other_fields/wds_Trap_700__ADS_12403_AP.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=290.947458+%2B39.702444&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 96. 2026-12-11T23:10:33Z  `other_fields/wds_Trap_714__HD_185116_A`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/other_fields/wds_Trap_714__HD_185116_A.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=293.874417+%2B46.428306&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 97. 2026-12-11T23:10:34Z  `other_fields/wds_system_19355+4626`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/other_fields/wds_system_19355+4626.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=19355%2B4626&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 98. 2026-12-11T23:10:36Z  `other_fields/gaia_cone_19355+4626`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 688
- saved: work/trapezium/queries/other_fields/gaia_cone_19355+4626.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 293.874390, 46.428307, 0.06667))
```

## 99. 2026-12-11T23:10:47Z  `other_fields/wds_Trap_714__HD_185116_B`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/other_fields/wds_Trap_714__HD_185116_B.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=293.848750+%2B46.433639&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 100. 2026-12-11T23:16:21Z  `audit/NM-1/WDS_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/WDS_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 101. 2026-12-11T23:16:24Z  `audit/NM-1/WDS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/WDS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 102. 2026-12-11T23:16:25Z  `audit/NM-1/WDS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/WDS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 103. 2026-12-11T23:16:26Z  `audit/NM-1/WDS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/WDS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 104. 2026-12-11T23:16:27Z  `audit/NM-1/WDS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/WDS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 105. 2026-12-11T23:16:28Z  `audit/NM-1/MSC_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MSC_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 106. 2026-12-11T23:16:30Z  `audit/NM-1/MSC_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MSC_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 107. 2026-12-11T23:16:31Z  `audit/NM-1/MSC_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MSC_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 108. 2026-12-11T23:16:32Z  `audit/NM-1/MSC_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MSC_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 109. 2026-12-11T23:16:34Z  `audit/NM-1/MSC_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MSC_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 110. 2026-12-11T23:16:36Z  `audit/NM-1/AbtCorbally2000_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/AbtCorbally2000_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 111. 2026-12-11T23:16:38Z  `audit/NM-1/AbtCorbally2000_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/AbtCorbally2000_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 112. 2026-12-11T23:16:38Z  `audit/NM-1/AbtCorbally2000_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/AbtCorbally2000_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 113. 2026-12-11T23:16:39Z  `audit/NM-1/AbtCorbally2000_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/AbtCorbally2000_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 114. 2026-12-11T23:16:40Z  `audit/NM-1/AbtCorbally2000_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/AbtCorbally2000_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 115. 2026-12-11T23:16:42Z  `audit/NM-1/ElBadry2021_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ElBadry2021_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 116. 2026-12-11T23:16:43Z  `audit/NM-1/ElBadry2021_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ElBadry2021_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 117. 2026-12-11T23:16:44Z  `audit/NM-1/ElBadry2021_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ElBadry2021_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 118. 2026-12-11T23:16:44Z  `audit/NM-1/ElBadry2021_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ElBadry2021_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 119. 2026-12-11T23:16:46Z  `audit/NM-1/ElBadry2021_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ElBadry2021_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 120. 2026-12-11T23:16:47Z  `audit/NM-1/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 33
- saved: work/trapezium/queries/audit/NM-1/simbad_centroid30.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9885672, -58.2506817)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9885672, -58.2506817, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 121. 2026-12-11T23:16:47Z  `audit/NM-1/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_ident_starA.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351446963566469504'
```

## 122. 2026-12-11T23:16:47Z  `audit/NM-1/simbad_starA3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_starA3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9909184, -58.2508151)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9909184, -58.2508151, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 123. 2026-12-11T23:16:47Z  `audit/NM-1/simbad_parents_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/NM-1/simbad_parents_starA.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3759671)
```

## 124. 2026-12-11T23:16:47Z  `audit/NM-1/simbad_allids_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 9
- saved: work/trapezium/queries/audit/NM-1/simbad_allids_starA.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3759671)
```

## 125. 2026-12-11T23:16:48Z  `audit/NM-1/simbad_ident_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_ident_starB.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351446963566466560'
```

## 126. 2026-12-11T23:16:48Z  `audit/NM-1/simbad_starB3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_starB3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9877738, -58.2508456)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9877738, -58.2508456, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 127. 2026-12-11T23:16:48Z  `audit/NM-1/simbad_parents_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-1/simbad_parents_starB.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3188750)
```

## 128. 2026-12-11T23:16:48Z  `audit/NM-1/simbad_allids_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/NM-1/simbad_allids_starB.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3188750)
```

## 129. 2026-12-11T23:16:48Z  `audit/NM-1/simbad_ident_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_ident_starC.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351446963571503488'
```

## 130. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_starC3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_starC3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9877384, -58.2520698)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9877384, -58.2520698, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 131. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_parents_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 6
- saved: work/trapezium/queries/audit/NM-1/simbad_parents_starC.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3188760)
```

## 132. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_allids_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/NM-1/simbad_allids_starC.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3188760)
```

## 133. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_ident_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_ident_starD.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351446963566470656'
```

## 134. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_starD3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/simbad_starD3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9878380, -58.2489962)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9878380, -58.2489962, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 135. 2026-12-11T23:16:49Z  `audit/NM-1/simbad_parents_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 5
- saved: work/trapezium/queries/audit/NM-1/simbad_parents_starD.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3188794)
```

## 136. 2026-12-11T23:16:50Z  `audit/NM-1/simbad_allids_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 8
- saved: work/trapezium/queries/audit/NM-1/simbad_allids_starD.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3188794)
```

## 137. 2026-12-11T23:16:50Z  `audit/NM-1/HuntReffert2023_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 9
- saved: work/trapezium/queries/audit/NM-1/HuntReffert2023_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 138. 2026-12-11T23:16:51Z  `audit/NM-1/HuntReffert2023_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HuntReffert2023_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 139. 2026-12-11T23:16:53Z  `audit/NM-1/HuntReffert2023_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/HuntReffert2023_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 140. 2026-12-11T23:16:54Z  `audit/NM-1/HuntReffert2023_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/HuntReffert2023_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 141. 2026-12-11T23:17:00Z  `audit/NM-1/HuntReffert2023_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/HuntReffert2023_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 142. 2026-12-11T23:17:01Z  `audit/NM-1/GoepplPreibisch2022_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/audit/NM-1/GoepplPreibisch2022_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 143. 2026-12-11T23:17:09Z  `audit/NM-1/GoepplPreibisch2022_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/GoepplPreibisch2022_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 144. 2026-12-11T23:17:10Z  `audit/NM-1/GoepplPreibisch2022_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/GoepplPreibisch2022_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 145. 2026-12-11T23:17:12Z  `audit/NM-1/GoepplPreibisch2022_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/GoepplPreibisch2022_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 146. 2026-12-11T23:17:13Z  `audit/NM-1/GoepplPreibisch2022_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/GoepplPreibisch2022_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 147. 2026-12-11T23:17:15Z  `audit/NM-1/Goeppl2025_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/NM-1/Goeppl2025_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 148. 2026-12-11T23:17:16Z  `audit/NM-1/Goeppl2025_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/Goeppl2025_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 149. 2026-12-11T23:17:18Z  `audit/NM-1/Goeppl2025_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/Goeppl2025_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 150. 2026-12-11T23:17:20Z  `audit/NM-1/Goeppl2025_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/Goeppl2025_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 151. 2026-12-11T23:17:22Z  `audit/NM-1/Goeppl2025_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/Goeppl2025_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 152. 2026-12-11T23:17:24Z  `audit/NM-1/ChandraGum31_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraGum31_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 153. 2026-12-11T23:17:27Z  `audit/NM-1/ChandraGum31_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraGum31_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 154. 2026-12-11T23:17:29Z  `audit/NM-1/ChandraGum31_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraGum31_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 155. 2026-12-11T23:17:32Z  `audit/NM-1/ChandraGum31_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraGum31_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 156. 2026-12-11T23:17:34Z  `audit/NM-1/ChandraGum31_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraGum31_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 157. 2026-12-11T23:17:36Z  `audit/NM-1/ChandraNGC3293_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 27
- saved: work/trapezium/queries/audit/NM-1/ChandraNGC3293_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 158. 2026-12-11T23:17:43Z  `audit/NM-1/ChandraNGC3293_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraNGC3293_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 159. 2026-12-11T23:17:45Z  `audit/NM-1/ChandraNGC3293_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraNGC3293_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 160. 2026-12-11T23:17:47Z  `audit/NM-1/ChandraNGC3293_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraNGC3293_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 161. 2026-12-11T23:17:48Z  `audit/NM-1/ChandraNGC3293_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/ChandraNGC3293_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 162. 2026-12-11T23:17:54Z  `audit/NM-1/VCNS_IRexcess_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VCNS_IRexcess_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 163. 2026-12-11T23:17:57Z  `audit/NM-1/VCNS_IRexcess_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VCNS_IRexcess_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 164. 2026-12-11T23:17:58Z  `audit/NM-1/VCNS_IRexcess_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VCNS_IRexcess_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 165. 2026-12-11T23:17:59Z  `audit/NM-1/VCNS_IRexcess_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VCNS_IRexcess_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 166. 2026-12-11T23:18:00Z  `audit/NM-1/VCNS_IRexcess_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VCNS_IRexcess_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 167. 2026-12-11T23:18:01Z  `audit/NM-1/HerschelYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HerschelYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 168. 2026-12-11T23:18:03Z  `audit/NM-1/HerschelYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HerschelYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 169. 2026-12-11T23:18:04Z  `audit/NM-1/HerschelYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HerschelYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 170. 2026-12-11T23:18:05Z  `audit/NM-1/HerschelYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HerschelYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 171. 2026-12-11T23:18:06Z  `audit/NM-1/HerschelYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/HerschelYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 172. 2026-12-11T23:18:07Z  `audit/NM-1/PanCarinaYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/PanCarinaYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 173. 2026-12-11T23:18:08Z  `audit/NM-1/PanCarinaYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/PanCarinaYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 174. 2026-12-11T23:18:09Z  `audit/NM-1/PanCarinaYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/PanCarinaYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 175. 2026-12-11T23:18:10Z  `audit/NM-1/PanCarinaYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/PanCarinaYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 176. 2026-12-11T23:18:11Z  `audit/NM-1/PanCarinaYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/PanCarinaYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 177. 2026-12-11T23:18:12Z  `audit/NM-1/VVVX_YSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VVVX_YSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 178. 2026-12-11T23:18:14Z  `audit/NM-1/VVVX_YSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VVVX_YSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 179. 2026-12-11T23:18:16Z  `audit/NM-1/VVVX_YSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VVVX_YSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 180. 2026-12-11T23:18:19Z  `audit/NM-1/VVVX_YSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VVVX_YSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 181. 2026-12-11T23:18:21Z  `audit/NM-1/VVVX_YSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/VVVX_YSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 182. 2026-12-11T23:18:22Z  `audit/NM-1/CCCP_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/CCCP_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 183. 2026-12-11T23:18:25Z  `audit/NM-1/CCCP_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/CCCP_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 184. 2026-12-11T23:18:26Z  `audit/NM-1/CCCP_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/CCCP_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 185. 2026-12-11T23:18:28Z  `audit/NM-1/CCCP_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/CCCP_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 186. 2026-12-11T23:18:29Z  `audit/NM-1/CCCP_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/CCCP_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 187. 2026-12-11T23:18:30Z  `audit/NM-1/MYStIX_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MYStIX_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.988567+-58.250682&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 188. 2026-12-11T23:18:33Z  `audit/NM-1/MYStIX_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MYStIX_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 189. 2026-12-11T23:18:35Z  `audit/NM-1/MYStIX_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MYStIX_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 190. 2026-12-11T23:18:37Z  `audit/NM-1/MYStIX_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MYStIX_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 191. 2026-12-11T23:18:38Z  `audit/NM-1/MYStIX_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-1/MYStIX_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 192. 2026-12-11T23:18:40Z  `audit/NM-1/2MASS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/2MASS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 193. 2026-12-11T23:18:42Z  `audit/NM-1/2MASS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/2MASS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 194. 2026-12-11T23:18:44Z  `audit/NM-1/2MASS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/2MASS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 195. 2026-12-11T23:18:45Z  `audit/NM-1/2MASS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/2MASS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 196. 2026-12-11T23:18:48Z  `audit/NM-1/VCNS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/VCNS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.990918+-58.250815&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 197. 2026-12-11T23:18:50Z  `audit/NM-1/VCNS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/NM-1/VCNS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.987774+-58.250846&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 198. 2026-12-11T23:18:51Z  `audit/NM-1/VCNS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/VCNS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.987738+-58.252070&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 199. 2026-12-11T23:18:54Z  `audit/NM-1/VCNS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-1/VCNS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.987838+-58.248996&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 200. 2026-12-11T23:18:56Z  `audit/NM-2/WDS_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/NM-2/WDS_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 201. 2026-12-11T23:18:58Z  `audit/NM-2/WDS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/WDS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 202. 2026-12-11T23:18:59Z  `audit/NM-2/WDS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/WDS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 203. 2026-12-11T23:19:00Z  `audit/NM-2/WDS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/WDS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 204. 2026-12-11T23:19:02Z  `audit/NM-2/WDS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/WDS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 205. 2026-12-11T23:19:03Z  `audit/NM-2/MSC_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MSC_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 206. 2026-12-11T23:19:05Z  `audit/NM-2/MSC_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MSC_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 207. 2026-12-11T23:19:06Z  `audit/NM-2/MSC_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MSC_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 208. 2026-12-11T23:19:07Z  `audit/NM-2/MSC_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MSC_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 209. 2026-12-11T23:19:09Z  `audit/NM-2/MSC_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MSC_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 210. 2026-12-11T23:19:10Z  `audit/NM-2/AbtCorbally2000_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/AbtCorbally2000_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 211. 2026-12-11T23:19:13Z  `audit/NM-2/AbtCorbally2000_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/AbtCorbally2000_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 212. 2026-12-11T23:19:14Z  `audit/NM-2/AbtCorbally2000_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/AbtCorbally2000_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 213. 2026-12-11T23:19:15Z  `audit/NM-2/AbtCorbally2000_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/AbtCorbally2000_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 214. 2026-12-11T23:19:17Z  `audit/NM-2/AbtCorbally2000_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/AbtCorbally2000_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 215. 2026-12-11T23:19:18Z  `audit/NM-2/ElBadry2021_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ElBadry2021_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 216. 2026-12-11T23:19:20Z  `audit/NM-2/ElBadry2021_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ElBadry2021_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 217. 2026-12-11T23:19:21Z  `audit/NM-2/ElBadry2021_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ElBadry2021_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 218. 2026-12-11T23:19:26Z  `audit/NM-2/ElBadry2021_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ElBadry2021_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 219. 2026-12-11T23:19:28Z  `audit/NM-2/ElBadry2021_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ElBadry2021_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 220. 2026-12-11T23:19:29Z  `audit/NM-2/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 29
- saved: work/trapezium/queries/audit/NM-2/simbad_centroid30.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9388462, -58.2416312)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9388462, -58.2416312, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 221. 2026-12-11T23:19:29Z  `audit/NM-2/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_ident_starA.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447204084953088'
```

## 222. 2026-12-11T23:19:29Z  `audit/NM-2/simbad_starA3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_starA3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9359736, -58.2417499)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9359736, -58.2417499, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 223. 2026-12-11T23:19:29Z  `audit/NM-2/simbad_parents_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-2/simbad_parents_starA.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3186701)
```

## 224. 2026-12-11T23:19:29Z  `audit/NM-2/simbad_allids_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 9
- saved: work/trapezium/queries/audit/NM-2/simbad_allids_starA.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3186701)
```

## 225. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_ident_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_ident_starB.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447204067256576'
```

## 226. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_starB3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_starB3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9383644, -58.2414261)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9383644, -58.2414261, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 227. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_parents_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/NM-2/simbad_parents_starB.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3187420)
```

## 228. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_allids_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 8
- saved: work/trapezium/queries/audit/NM-2/simbad_allids_starB.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3187420)
```

## 229. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_ident_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_ident_starC.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447204067269888'
```

## 230. 2026-12-11T23:19:30Z  `audit/NM-2/simbad_starC3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_starC3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9403784, -58.2409212)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9403784, -58.2409212, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 231. 2026-12-11T23:19:32Z  `audit/NM-2/simbad_parents_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-2/simbad_parents_starC.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3187433)
```

## 232. 2026-12-11T23:19:32Z  `audit/NM-2/simbad_allids_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-2/simbad_allids_starC.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3187433)
```

## 233. 2026-12-11T23:19:32Z  `audit/NM-2/simbad_ident_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_ident_starD.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447204084603008'
```

## 234. 2026-12-11T23:19:33Z  `audit/NM-2/simbad_starD3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/simbad_starD3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9406683, -58.2424276)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9406683, -58.2424276, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 235. 2026-12-11T23:19:33Z  `audit/NM-2/simbad_parents_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-2/simbad_parents_starD.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3187434)
```

## 236. 2026-12-11T23:19:33Z  `audit/NM-2/simbad_allids_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/NM-2/simbad_allids_starD.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3187434)
```

## 237. 2026-12-11T23:19:33Z  `audit/NM-2/HuntReffert2023_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 12
- saved: work/trapezium/queries/audit/NM-2/HuntReffert2023_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 238. 2026-12-11T23:19:35Z  `audit/NM-2/HuntReffert2023_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/HuntReffert2023_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 239. 2026-12-11T23:19:37Z  `audit/NM-2/HuntReffert2023_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/HuntReffert2023_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 240. 2026-12-11T23:19:38Z  `audit/NM-2/HuntReffert2023_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/HuntReffert2023_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 241. 2026-12-11T23:19:40Z  `audit/NM-2/HuntReffert2023_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/HuntReffert2023_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 242. 2026-12-11T23:19:41Z  `audit/NM-2/GoepplPreibisch2022_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/NM-2/GoepplPreibisch2022_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 243. 2026-12-11T23:19:44Z  `audit/NM-2/GoepplPreibisch2022_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/GoepplPreibisch2022_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 244. 2026-12-11T23:19:45Z  `audit/NM-2/GoepplPreibisch2022_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/GoepplPreibisch2022_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 245. 2026-12-11T23:19:47Z  `audit/NM-2/GoepplPreibisch2022_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/GoepplPreibisch2022_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 246. 2026-12-11T23:19:48Z  `audit/NM-2/GoepplPreibisch2022_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/GoepplPreibisch2022_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 247. 2026-12-11T23:19:49Z  `audit/NM-2/Goeppl2025_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/NM-2/Goeppl2025_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 248. 2026-12-11T23:19:52Z  `audit/NM-2/Goeppl2025_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/Goeppl2025_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 249. 2026-12-11T23:19:53Z  `audit/NM-2/Goeppl2025_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/Goeppl2025_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 250. 2026-12-11T23:19:55Z  `audit/NM-2/Goeppl2025_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/Goeppl2025_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 251. 2026-12-11T23:19:56Z  `audit/NM-2/Goeppl2025_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/Goeppl2025_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 252. 2026-12-11T23:19:57Z  `audit/NM-2/ChandraGum31_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraGum31_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 253. 2026-12-11T23:19:58Z  `audit/NM-2/ChandraGum31_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraGum31_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 254. 2026-12-11T23:19:59Z  `audit/NM-2/ChandraGum31_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraGum31_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 255. 2026-12-11T23:20:00Z  `audit/NM-2/ChandraGum31_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraGum31_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 256. 2026-12-11T23:20:02Z  `audit/NM-2/ChandraGum31_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraGum31_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 257. 2026-12-11T23:20:03Z  `audit/NM-2/ChandraNGC3293_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 16
- saved: work/trapezium/queries/audit/NM-2/ChandraNGC3293_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 258. 2026-12-11T23:20:05Z  `audit/NM-2/ChandraNGC3293_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraNGC3293_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 259. 2026-12-11T23:20:06Z  `audit/NM-2/ChandraNGC3293_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/NM-2/ChandraNGC3293_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 260. 2026-12-11T23:20:08Z  `audit/NM-2/ChandraNGC3293_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraNGC3293_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 261. 2026-12-11T23:20:09Z  `audit/NM-2/ChandraNGC3293_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/ChandraNGC3293_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 262. 2026-12-11T23:20:10Z  `audit/NM-2/VCNS_IRexcess_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VCNS_IRexcess_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 263. 2026-12-11T23:20:14Z  `audit/NM-2/VCNS_IRexcess_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VCNS_IRexcess_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 264. 2026-12-11T23:20:15Z  `audit/NM-2/VCNS_IRexcess_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VCNS_IRexcess_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 265. 2026-12-11T23:20:16Z  `audit/NM-2/VCNS_IRexcess_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VCNS_IRexcess_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 266. 2026-12-11T23:20:17Z  `audit/NM-2/VCNS_IRexcess_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VCNS_IRexcess_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 267. 2026-12-11T23:20:19Z  `audit/NM-2/HerschelYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/HerschelYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 268. 2026-12-11T23:20:24Z  `audit/NM-2/HerschelYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/HerschelYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 269. 2026-12-11T23:20:26Z  `audit/NM-2/HerschelYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/HerschelYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 270. 2026-12-11T23:20:28Z  `audit/NM-2/HerschelYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/HerschelYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 271. 2026-12-11T23:20:29Z  `audit/NM-2/HerschelYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/HerschelYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 272. 2026-12-11T23:20:31Z  `audit/NM-2/PanCarinaYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/PanCarinaYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 273. 2026-12-11T23:20:33Z  `audit/NM-2/PanCarinaYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/PanCarinaYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 274. 2026-12-11T23:20:34Z  `audit/NM-2/PanCarinaYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/PanCarinaYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 275. 2026-12-11T23:20:35Z  `audit/NM-2/PanCarinaYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/PanCarinaYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 276. 2026-12-11T23:20:36Z  `audit/NM-2/PanCarinaYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/PanCarinaYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 277. 2026-12-11T23:20:37Z  `audit/NM-2/VVVX_YSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VVVX_YSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 278. 2026-12-11T23:20:39Z  `audit/NM-2/VVVX_YSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VVVX_YSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 279. 2026-12-11T23:20:42Z  `audit/NM-2/VVVX_YSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VVVX_YSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 280. 2026-12-11T23:20:43Z  `audit/NM-2/VVVX_YSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VVVX_YSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 281. 2026-12-11T23:20:44Z  `audit/NM-2/VVVX_YSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/VVVX_YSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 282. 2026-12-11T23:20:47Z  `audit/NM-2/CCCP_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/CCCP_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 283. 2026-12-11T23:20:49Z  `audit/NM-2/CCCP_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/CCCP_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 284. 2026-12-11T23:20:15Z  `gaia_tiles_orion/gaia_orion_tile_0_0`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 5644
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_0_0.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 82.66300 AND ra < 83.47349 AND dec >= -6.53794 AND dec < -5.95714
```

## 285. 2026-12-11T23:20:50Z  `audit/NM-2/CCCP_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/CCCP_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 286. 2026-12-11T23:20:51Z  `audit/NM-2/CCCP_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/CCCP_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 287. 2026-12-11T23:20:53Z  `audit/NM-2/CCCP_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/CCCP_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 288. 2026-12-11T23:20:54Z  `audit/NM-2/MYStIX_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MYStIX_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.938846+-58.241631&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 289. 2026-12-11T23:20:57Z  `audit/NM-2/MYStIX_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MYStIX_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 290. 2026-12-11T23:20:59Z  `audit/NM-2/MYStIX_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MYStIX_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 291. 2026-12-11T23:21:01Z  `audit/NM-2/MYStIX_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MYStIX_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 292. 2026-12-11T23:21:02Z  `audit/NM-2/MYStIX_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/MYStIX_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 293. 2026-12-11T23:21:04Z  `audit/NM-2/2MASS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/2MASS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 294. 2026-12-11T23:21:11Z  `audit/NM-2/2MASS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/2MASS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 295. 2026-12-11T23:21:12Z  `audit/NM-2/2MASS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/2MASS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 296. 2026-12-11T23:21:14Z  `audit/NM-2/2MASS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/NM-2/2MASS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 297. 2026-12-11T23:20:51Z  `gaia_tiles_orion/gaia_orion_tile_0_1`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 3345
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_0_1.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 82.66300 AND ra < 83.47349 AND dec >= -5.95714 AND dec < -5.37635
```

## 298. 2026-12-11T23:21:17Z  `audit/NM-2/VCNS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/VCNS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.935974+-58.241750&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 299. 2026-12-11T23:21:21Z  `audit/NM-2/VCNS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/VCNS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.938364+-58.241426&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 300. 2026-12-11T23:21:25Z  `audit/NM-2/VCNS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/VCNS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.940378+-58.240921&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 301. 2026-12-11T23:21:28Z  `audit/NM-2/VCNS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/NM-2/VCNS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.940668+-58.242428&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 302. 2026-12-11T23:21:31Z  `audit/T1-WDS10358-5814/WDS_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/WDS_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 303. 2026-12-11T23:21:34Z  `audit/T1-WDS10358-5814/WDS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/WDS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 304. 2026-12-11T23:21:36Z  `audit/T1-WDS10358-5814/WDS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/WDS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 305. 2026-12-11T23:21:38Z  `audit/T1-WDS10358-5814/WDS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/WDS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 306. 2026-12-11T23:21:40Z  `audit/T1-WDS10358-5814/WDS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/WDS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 307. 2026-12-11T23:21:17Z  `gaia_tiles_orion/gaia_orion_tile_0_2`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 4039
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_0_2.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 82.66300 AND ra < 83.47349 AND dec >= -5.37635 AND dec < -4.79555
```

## 308. 2026-12-11T23:21:41Z  `audit/T1-WDS10358-5814/MSC_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MSC_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 309. 2026-12-11T23:21:43Z  `audit/T1-WDS10358-5814/MSC_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MSC_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 310. 2026-12-11T23:21:45Z  `audit/T1-WDS10358-5814/MSC_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MSC_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 311. 2026-12-11T23:21:47Z  `audit/T1-WDS10358-5814/MSC_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MSC_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 312. 2026-12-11T23:21:49Z  `audit/T1-WDS10358-5814/MSC_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MSC_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 313. 2026-12-11T23:21:50Z  `audit/T1-WDS10358-5814/AbtCorbally2000_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/AbtCorbally2000_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 314. 2026-12-11T23:21:54Z  `audit/T1-WDS10358-5814/AbtCorbally2000_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/AbtCorbally2000_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 315. 2026-12-11T23:21:56Z  `audit/T1-WDS10358-5814/AbtCorbally2000_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/AbtCorbally2000_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 316. 2026-12-11T23:21:58Z  `audit/T1-WDS10358-5814/AbtCorbally2000_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/AbtCorbally2000_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 317. 2026-12-11T23:22:01Z  `audit/T1-WDS10358-5814/AbtCorbally2000_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/AbtCorbally2000_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 318. 2026-12-11T23:21:41Z  `gaia_tiles_orion/gaia_orion_tile_0_3`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 3651
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_0_3.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 82.66300 AND ra < 83.47349 AND dec >= -4.79555 AND dec < -4.21476
```

## 319. 2026-12-11T23:22:02Z  `audit/T1-WDS10358-5814/ElBadry2021_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ElBadry2021_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 320. 2026-12-11T23:22:04Z  `audit/T1-WDS10358-5814/ElBadry2021_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ElBadry2021_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 321. 2026-12-11T23:22:06Z  `audit/T1-WDS10358-5814/ElBadry2021_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ElBadry2021_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 322. 2026-12-11T23:22:08Z  `audit/T1-WDS10358-5814/ElBadry2021_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ElBadry2021_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 323. 2026-12-11T23:22:10Z  `audit/T1-WDS10358-5814/ElBadry2021_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ElBadry2021_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 324. 2026-12-11T23:22:13Z  `audit/T1-WDS10358-5814/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 39
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_centroid30.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9477296, -58.2369136)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9477296, -58.2369136, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 325. 2026-12-11T23:22:13Z  `audit/T1-WDS10358-5814/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_ident_starA.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447238444357760'
```

## 326. 2026-12-11T23:22:13Z  `audit/T1-WDS10358-5814/simbad_starA3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_starA3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9439557, -58.2366617)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9439557, -58.2366617, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 327. 2026-12-11T23:22:13Z  `audit/T1-WDS10358-5814/simbad_parents_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_parents_starA.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3186471)
```

## 328. 2026-12-11T23:22:14Z  `audit/T1-WDS10358-5814/simbad_allids_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 29
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_allids_starA.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3186471)
```

## 329. 2026-12-11T23:22:14Z  `audit/T1-WDS10358-5814/simbad_ident_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_ident_starB.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447234127452672'
```

## 330. 2026-12-11T23:22:14Z  `audit/T1-WDS10358-5814/simbad_starB3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_starB3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9509809, -58.2379234)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9509809, -58.2379234, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 331. 2026-12-11T23:22:14Z  `audit/T1-WDS10358-5814/simbad_parents_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 6
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_parents_starB.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3185866,3188744,23987975)
```

## 332. 2026-12-11T23:22:15Z  `audit/T1-WDS10358-5814/simbad_allids_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 35
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_allids_starB.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3185866,3188744,23987975)
```

## 333. 2026-12-11T23:22:15Z  `audit/T1-WDS10358-5814/simbad_ident_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_ident_starC.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447238427079936'
```

## 334. 2026-12-11T23:22:15Z  `audit/T1-WDS10358-5814/simbad_starC3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_starC3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9517225, -58.2373763)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9517225, -58.2373763, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 335. 2026-12-11T23:22:15Z  `audit/T1-WDS10358-5814/simbad_parents_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 6
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_parents_starC.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3185866,3188744,23987975)
```

## 336. 2026-12-11T23:22:16Z  `audit/T1-WDS10358-5814/simbad_allids_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 35
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_allids_starC.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3185866,3188744,23987975)
```

## 337. 2026-12-11T23:22:16Z  `audit/T1-WDS10358-5814/simbad_ident_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_ident_starD.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5351447238427051136'
```

## 338. 2026-12-11T23:22:16Z  `audit/T1-WDS10358-5814/simbad_starD3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_starD3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 158.9442596, -58.2356929)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 158.9442596, -58.2356929, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 339. 2026-12-11T23:22:16Z  `audit/T1-WDS10358-5814/simbad_parents_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_parents_starD.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (13697858)
```

## 340. 2026-12-11T23:22:16Z  `audit/T1-WDS10358-5814/simbad_allids_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/simbad_allids_starD.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (13697858)
```

## 341. 2026-12-11T23:22:17Z  `audit/T1-WDS10358-5814/HuntReffert2023_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HuntReffert2023_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 342. 2026-12-11T23:22:21Z  `audit/T1-WDS10358-5814/HuntReffert2023_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HuntReffert2023_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 343. 2026-12-11T23:22:03Z  `gaia_tiles_orion/gaia_orion_tile_1_0`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 2134
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_1_0.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 83.47349 AND ra < 84.28399 AND dec >= -6.53794 AND dec < -5.95714
```

## 344. 2026-12-11T23:22:24Z  `audit/T1-WDS10358-5814/HuntReffert2023_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HuntReffert2023_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 345. 2026-12-11T23:22:27Z  `audit/T1-WDS10358-5814/HuntReffert2023_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HuntReffert2023_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 346. 2026-12-11T23:22:30Z  `audit/T1-WDS10358-5814/HuntReffert2023_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HuntReffert2023_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 347. 2026-12-11T23:22:32Z  `audit/T1-WDS10358-5814/GoepplPreibisch2022_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/GoepplPreibisch2022_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 348. 2026-12-11T23:22:37Z  `audit/T1-WDS10358-5814/GoepplPreibisch2022_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/GoepplPreibisch2022_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 349. 2026-12-11T23:22:40Z  `audit/T1-WDS10358-5814/GoepplPreibisch2022_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/GoepplPreibisch2022_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 350. 2026-12-11T23:22:44Z  `audit/T1-WDS10358-5814/GoepplPreibisch2022_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/GoepplPreibisch2022_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 351. 2026-12-11T23:22:24Z  `gaia_tiles_orion/gaia_orion_tile_1_1`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 2939
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_1_1.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 83.47349 AND ra < 84.28399 AND dec >= -5.95714 AND dec < -5.37635
```

## 352. 2026-12-11T23:22:47Z  `audit/T1-WDS10358-5814/GoepplPreibisch2022_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/GoepplPreibisch2022_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 353. 2026-12-11T23:22:56Z  `audit/T1-WDS10358-5814/Goeppl2025_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/Goeppl2025_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 354. 2026-12-11T23:23:01Z  `audit/T1-WDS10358-5814/Goeppl2025_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/Goeppl2025_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 355. 2026-12-11T23:23:05Z  `audit/T1-WDS10358-5814/Goeppl2025_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/Goeppl2025_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 356. 2026-12-11T23:23:08Z  `audit/T1-WDS10358-5814/Goeppl2025_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/Goeppl2025_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 357. 2026-12-11T23:23:10Z  `audit/T1-WDS10358-5814/Goeppl2025_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/Goeppl2025_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 358. 2026-12-11T23:22:48Z  `gaia_tiles_orion/gaia_orion_tile_1_2`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 3624
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_1_2.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 83.47349 AND ra < 84.28399 AND dec >= -5.37635 AND dec < -4.79555
```

## 359. 2026-12-11T23:23:13Z  `audit/T1-WDS10358-5814/ChandraGum31_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraGum31_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 360. 2026-12-11T23:23:17Z  `audit/T1-WDS10358-5814/ChandraGum31_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraGum31_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 361. 2026-12-11T23:23:21Z  `audit/T1-WDS10358-5814/ChandraGum31_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraGum31_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 362. 2026-12-11T23:23:25Z  `audit/T1-WDS10358-5814/ChandraGum31_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraGum31_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 363. 2026-12-11T23:23:28Z  `audit/T1-WDS10358-5814/ChandraGum31_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraGum31_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 364. 2026-12-11T23:23:31Z  `audit/T1-WDS10358-5814/ChandraNGC3293_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 28
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraNGC3293_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 365. 2026-12-11T23:23:33Z  `audit/T1-WDS10358-5814/ChandraNGC3293_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraNGC3293_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 366. 2026-12-11T23:23:36Z  `audit/T1-WDS10358-5814/ChandraNGC3293_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraNGC3293_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 367. 2026-12-11T23:23:39Z  `audit/T1-WDS10358-5814/ChandraNGC3293_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraNGC3293_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 368. 2026-12-11T23:23:41Z  `audit/T1-WDS10358-5814/ChandraNGC3293_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/ChandraNGC3293_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 369. 2026-12-11T23:23:44Z  `audit/T1-WDS10358-5814/VCNS_IRexcess_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_IRexcess_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 370. 2026-12-11T23:23:48Z  `audit/T1-WDS10358-5814/VCNS_IRexcess_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_IRexcess_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 371. 2026-12-11T23:23:16Z  `gaia_tiles_orion/gaia_orion_tile_1_3`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 4600
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_1_3.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 83.47349 AND ra < 84.28399 AND dec >= -4.79555 AND dec < -4.21476
```

## 372. 2026-12-11T23:23:51Z  `audit/T1-WDS10358-5814/VCNS_IRexcess_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_IRexcess_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 373. 2026-12-11T23:23:55Z  `audit/T1-WDS10358-5814/VCNS_IRexcess_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_IRexcess_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 374. 2026-12-11T23:24:01Z  `audit/T1-WDS10358-5814/VCNS_IRexcess_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_IRexcess_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 375. 2026-12-11T23:24:07Z  `audit/T1-WDS10358-5814/HerschelYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HerschelYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 376. 2026-12-11T23:24:12Z  `audit/T1-WDS10358-5814/HerschelYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HerschelYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 377. 2026-12-11T23:24:17Z  `audit/T1-WDS10358-5814/HerschelYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HerschelYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 378. 2026-12-11T23:23:53Z  `gaia_tiles_orion/gaia_orion_tile_2_0`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 3782
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_2_0.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 84.28399 AND ra < 85.09448 AND dec >= -6.53794 AND dec < -5.95714
```

## 379. 2026-12-11T23:24:23Z  `audit/T1-WDS10358-5814/HerschelYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HerschelYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 380. 2026-12-11T23:24:27Z  `audit/T1-WDS10358-5814/HerschelYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/HerschelYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 381. 2026-12-11T23:24:32Z  `audit/T1-WDS10358-5814/PanCarinaYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/PanCarinaYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 382. 2026-12-11T23:24:34Z  `audit/T1-WDS10358-5814/PanCarinaYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/PanCarinaYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 383. 2026-12-11T23:24:35Z  `audit/T1-WDS10358-5814/PanCarinaYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/PanCarinaYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 384. 2026-12-11T23:24:36Z  `audit/T1-WDS10358-5814/PanCarinaYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/PanCarinaYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 385. 2026-12-11T23:24:38Z  `audit/T1-WDS10358-5814/PanCarinaYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/PanCarinaYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 386. 2026-12-11T23:24:41Z  `audit/T1-WDS10358-5814/VVVX_YSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VVVX_YSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 387. 2026-12-11T23:24:45Z  `audit/T1-WDS10358-5814/VVVX_YSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VVVX_YSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 388. 2026-12-11T23:24:24Z  `gaia_tiles_orion/gaia_orion_tile_2_1`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 3222
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_2_1.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 84.28399 AND ra < 85.09448 AND dec >= -5.95714 AND dec < -5.37635
```

## 389. 2026-12-11T23:24:49Z  `audit/T1-WDS10358-5814/VVVX_YSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VVVX_YSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 390. 2026-12-11T23:24:53Z  `audit/T1-WDS10358-5814/VVVX_YSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VVVX_YSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 391. 2026-12-11T23:25:01Z  `audit/T1-WDS10358-5814/VVVX_YSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VVVX_YSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 392. 2026-12-11T23:25:03Z  `audit/T1-WDS10358-5814/CCCP_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/CCCP_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 393. 2026-12-11T23:25:06Z  `audit/T1-WDS10358-5814/CCCP_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/CCCP_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 394. 2026-12-11T23:25:08Z  `audit/T1-WDS10358-5814/CCCP_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/CCCP_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 395. 2026-12-11T23:25:10Z  `audit/T1-WDS10358-5814/CCCP_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/CCCP_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 396. 2026-12-11T23:24:50Z  `gaia_tiles_orion/gaia_orion_tile_2_2`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 4598
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_2_2.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 84.28399 AND ra < 85.09448 AND dec >= -5.37635 AND dec < -4.79555
```

## 397. 2026-12-11T23:25:12Z  `audit/T1-WDS10358-5814/CCCP_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/CCCP_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 398. 2026-12-11T23:25:15Z  `audit/T1-WDS10358-5814/MYStIX_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MYStIX_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.947730+-58.236914&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 399. 2026-12-11T23:25:17Z  `audit/T1-WDS10358-5814/MYStIX_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MYStIX_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 400. 2026-12-11T23:25:19Z  `audit/T1-WDS10358-5814/MYStIX_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MYStIX_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 401. 2026-12-11T23:25:21Z  `audit/T1-WDS10358-5814/MYStIX_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MYStIX_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 402. 2026-12-11T23:25:24Z  `audit/T1-WDS10358-5814/MYStIX_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/MYStIX_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 403. 2026-12-11T23:25:25Z  `audit/T1-WDS10358-5814/2MASS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/2MASS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 404. 2026-12-11T23:25:27Z  `audit/T1-WDS10358-5814/2MASS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/2MASS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 405. 2026-12-11T23:25:29Z  `audit/T1-WDS10358-5814/2MASS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/2MASS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 406. 2026-12-11T23:25:32Z  `audit/T1-WDS10358-5814/2MASS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/2MASS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 407. 2026-12-11T23:25:33Z  `audit/T1-WDS10358-5814/VCNS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.943956+-58.236662&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 408. 2026-12-11T23:25:36Z  `audit/T1-WDS10358-5814/VCNS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.950981+-58.237923&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 409. 2026-12-11T23:25:38Z  `audit/T1-WDS10358-5814/VCNS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.951722+-58.237376&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 410. 2026-12-11T23:25:39Z  `audit/T1-WDS10358-5814/VCNS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10358-5814/VCNS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=158.944260+-58.235693&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 411. 2026-12-11T23:25:14Z  `gaia_tiles_orion/gaia_orion_tile_2_3`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 5343
- saved: work/trapezium/queries/gaia_tiles_orion/gaia_orion_tile_2_3.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE ra >= 84.28399 AND ra < 85.09448 AND dec >= -4.79555 AND dec < -4.21476
```

## 412. 2026-12-11T23:25:43Z  `gaia_orion`
- service: note
- status: 
- rows: n/a
- saved: work/trapezium/gaia_orion.parquet
- query / URL:
```
merged 12 Gaia tiles -> 46921 unique sources (Orion, program 1083 bounding box + 4')
```

## 413. 2026-12-11T23:25:42Z  `audit/T1-WDS10374-5837/WDS_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/WDS_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 414. 2026-12-11T23:25:45Z  `audit/T1-WDS10374-5837/WDS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/WDS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 415. 2026-12-11T23:25:47Z  `audit/T1-WDS10374-5837/WDS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/WDS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 416. 2026-12-11T23:25:49Z  `audit/T1-WDS10374-5837/WDS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/WDS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 417. 2026-12-11T23:25:50Z  `audit/T1-WDS10374-5837/WDS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/WDS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 418. 2026-12-11T23:25:52Z  `audit/T1-WDS10374-5837/MSC_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MSC_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 419. 2026-12-11T23:25:54Z  `audit/T1-WDS10374-5837/MSC_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MSC_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 420. 2026-12-11T23:25:55Z  `audit/T1-WDS10374-5837/MSC_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MSC_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 421. 2026-12-11T23:25:57Z  `audit/T1-WDS10374-5837/MSC_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MSC_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 422. 2026-12-11T23:25:58Z  `audit/T1-WDS10374-5837/MSC_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MSC_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 423. 2026-12-11T23:26:00Z  `audit/T1-WDS10374-5837/AbtCorbally2000_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/AbtCorbally2000_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 424. 2026-12-11T23:26:02Z  `audit/T1-WDS10374-5837/AbtCorbally2000_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/AbtCorbally2000_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 425. 2026-12-11T23:26:03Z  `audit/T1-WDS10374-5837/AbtCorbally2000_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/AbtCorbally2000_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 426. 2026-12-11T23:26:06Z  `audit/T1-WDS10374-5837/AbtCorbally2000_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/AbtCorbally2000_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 427. 2026-12-11T23:26:08Z  `audit/T1-WDS10374-5837/AbtCorbally2000_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/AbtCorbally2000_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 428. 2026-12-11T23:26:10Z  `audit/T1-WDS10374-5837/ElBadry2021_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ElBadry2021_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 429. 2026-12-11T23:26:12Z  `audit/T1-WDS10374-5837/ElBadry2021_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ElBadry2021_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 430. 2026-12-11T23:26:13Z  `audit/T1-WDS10374-5837/ElBadry2021_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ElBadry2021_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 431. 2026-12-11T23:26:14Z  `audit/T1-WDS10374-5837/ElBadry2021_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ElBadry2021_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 432. 2026-12-11T23:26:15Z  `audit/T1-WDS10374-5837/ElBadry2021_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ElBadry2021_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 433. 2026-12-11T23:26:23Z  `audit/T1-WDS10374-5837/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 24
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_centroid30.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 159.3413415, -58.6222598)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.3413415, -58.6222598, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 434. 2026-12-11T23:26:23Z  `audit/T1-WDS10374-5837/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_ident_starA.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5350671494307479808'
```

## 435. 2026-12-11T23:26:23Z  `audit/T1-WDS10374-5837/simbad_starA3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_starA3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 159.3427738, -58.6230021)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.3427738, -58.6230021, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 436. 2026-12-11T23:26:23Z  `audit/T1-WDS10374-5837/simbad_parents_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_parents_starA.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3185981,5475340)
```

## 437. 2026-12-11T23:26:24Z  `audit/T1-WDS10374-5837/simbad_allids_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 46
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_allids_starA.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3185981,5475340)
```

## 438. 2026-12-11T23:26:24Z  `audit/T1-WDS10374-5837/simbad_ident_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_ident_starB.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5350671498620168448'
```

## 439. 2026-12-11T23:26:24Z  `audit/T1-WDS10374-5837/simbad_starB3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_starB3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 159.3456266, -58.6230317)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.3456266, -58.6230317, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 440. 2026-12-11T23:26:24Z  `audit/T1-WDS10374-5837/simbad_parents_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_parents_starB.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3186713)
```

## 441. 2026-12-11T23:26:24Z  `audit/T1-WDS10374-5837/simbad_allids_starB`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 20
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_allids_starB.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3186713)
```

## 442. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_ident_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_ident_starC.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5350671498628525824'
```

## 443. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_starC3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_starC3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 159.3411158, -58.6194391)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.3411158, -58.6194391, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 444. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_parents_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_parents_starC.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (3186723,9892923)
```

## 445. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_allids_starC`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 13
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_allids_starC.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (3186723,9892923)
```

## 446. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_ident_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_ident_starD.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5350671494313891584'
```

## 447. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_starD3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_starD3.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 159.3358499, -58.6235662)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 159.3358499, -58.6235662, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 448. 2026-12-11T23:26:25Z  `audit/T1-WDS10374-5837/simbad_parents_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_parents_starD.csv
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (8223620,17825766)
```

## 449. 2026-12-11T23:26:26Z  `audit/T1-WDS10374-5837/simbad_allids_starD`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 11
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/simbad_allids_starD.csv
- query / URL:
```
SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (8223620,17825766)
```

## 450. 2026-12-11T23:26:26Z  `audit/T1-WDS10374-5837/HuntReffert2023_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HuntReffert2023_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 451. 2026-12-11T23:26:28Z  `audit/T1-WDS10374-5837/HuntReffert2023_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HuntReffert2023_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 452. 2026-12-11T23:26:30Z  `audit/T1-WDS10374-5837/HuntReffert2023_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HuntReffert2023_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 453. 2026-12-11T23:26:32Z  `audit/T1-WDS10374-5837/HuntReffert2023_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HuntReffert2023_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 454. 2026-12-11T23:26:35Z  `audit/T1-WDS10374-5837/HuntReffert2023_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HuntReffert2023_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 455. 2026-12-11T23:26:37Z  `audit/T1-WDS10374-5837/GoepplPreibisch2022_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/GoepplPreibisch2022_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 456. 2026-12-11T23:26:39Z  `audit/T1-WDS10374-5837/GoepplPreibisch2022_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/GoepplPreibisch2022_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 457. 2026-12-11T23:26:41Z  `audit/T1-WDS10374-5837/GoepplPreibisch2022_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/GoepplPreibisch2022_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 458. 2026-12-11T23:26:43Z  `audit/T1-WDS10374-5837/GoepplPreibisch2022_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/GoepplPreibisch2022_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 459. 2026-12-11T23:26:44Z  `audit/T1-WDS10374-5837/GoepplPreibisch2022_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/GoepplPreibisch2022_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 460. 2026-12-11T23:26:46Z  `audit/T1-WDS10374-5837/Goeppl2025_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/Goeppl2025_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 461. 2026-12-11T23:26:48Z  `audit/T1-WDS10374-5837/Goeppl2025_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/Goeppl2025_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 462. 2026-12-11T23:26:49Z  `audit/T1-WDS10374-5837/Goeppl2025_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/Goeppl2025_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 463. 2026-12-11T23:26:53Z  `audit/T1-WDS10374-5837/Goeppl2025_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/Goeppl2025_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 464. 2026-12-11T23:26:55Z  `audit/T1-WDS10374-5837/Goeppl2025_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/Goeppl2025_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 465. 2026-12-11T23:26:57Z  `audit/T1-WDS10374-5837/ChandraGum31_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 21
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraGum31_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 466. 2026-12-11T23:27:00Z  `audit/T1-WDS10374-5837/ChandraGum31_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraGum31_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 467. 2026-12-11T23:27:04Z  `audit/T1-WDS10374-5837/ChandraGum31_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraGum31_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 468. 2026-12-11T23:27:07Z  `audit/T1-WDS10374-5837/ChandraGum31_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraGum31_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 469. 2026-12-11T23:27:10Z  `audit/T1-WDS10374-5837/ChandraGum31_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraGum31_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 470. 2026-12-11T23:27:13Z  `audit/T1-WDS10374-5837/ChandraNGC3293_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraNGC3293_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 471. 2026-12-11T23:27:15Z  `audit/T1-WDS10374-5837/ChandraNGC3293_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraNGC3293_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 472. 2026-12-11T23:27:16Z  `audit/T1-WDS10374-5837/ChandraNGC3293_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraNGC3293_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 473. 2026-12-11T23:27:18Z  `audit/T1-WDS10374-5837/ChandraNGC3293_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraNGC3293_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 474. 2026-12-11T23:27:19Z  `audit/T1-WDS10374-5837/ChandraNGC3293_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/ChandraNGC3293_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 475. 2026-12-11T23:27:22Z  `idcheck/J_MNRAS_506_2269_vizier.cds.unistra.fr`
- service: vizier.cds.unistra.fr
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/idcheck/J_MNRAS_506_2269_vizier.cds.unistra.fr.tsv
- query / URL:
```
https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-meta.all=1
```

## 476. 2026-12-11T23:27:21Z  `audit/T1-WDS10374-5837/VCNS_IRexcess_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_IRexcess_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 477. 2026-12-11T23:27:24Z  `audit/T1-WDS10374-5837/VCNS_IRexcess_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_IRexcess_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 478. 2026-12-11T23:27:25Z  `audit/T1-WDS10374-5837/VCNS_IRexcess_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_IRexcess_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 479. 2026-12-11T23:27:23Z  `idcheck/J_MNRAS_506_2269_vizier.u-strasbg.fr`
- service: vizier.u-strasbg.fr
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/idcheck/J_MNRAS_506_2269_vizier.u-strasbg.fr.tsv
- query / URL:
```
https://vizier.u-strasbg.fr/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-meta.all=1
```

## 480. 2026-12-11T23:27:26Z  `audit/T1-WDS10374-5837/VCNS_IRexcess_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_IRexcess_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 481. 2026-12-11T23:27:29Z  `audit/T1-WDS10374-5837/VCNS_IRexcess_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_IRexcess_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 482. 2026-12-11T23:27:28Z  `idcheck/J_MNRAS_506_2269_vizier.cfa.harvard.edu`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/idcheck/J_MNRAS_506_2269_vizier.cfa.harvard.edu.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-meta.all=1
```

## 483. 2026-12-11T23:27:30Z  `audit/T1-WDS10374-5837/HerschelYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HerschelYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 484. 2026-12-11T23:27:32Z  `audit/T1-WDS10374-5837/HerschelYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HerschelYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 485. 2026-12-11T23:27:33Z  `audit/T1-WDS10374-5837/HerschelYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HerschelYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 486. 2026-12-11T23:27:35Z  `audit/T1-WDS10374-5837/HerschelYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HerschelYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 487. 2026-12-11T23:27:36Z  `audit/T1-WDS10374-5837/HerschelYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/HerschelYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 488. 2026-12-11T23:27:38Z  `audit/T1-WDS10374-5837/PanCarinaYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/PanCarinaYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 489. 2026-12-11T23:27:40Z  `audit/T1-WDS10374-5837/PanCarinaYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/PanCarinaYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 490. 2026-12-11T23:27:41Z  `audit/T1-WDS10374-5837/PanCarinaYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/PanCarinaYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 491. 2026-12-11T23:27:43Z  `audit/T1-WDS10374-5837/PanCarinaYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/PanCarinaYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 492. 2026-12-11T23:27:46Z  `audit/T1-WDS10374-5837/PanCarinaYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/PanCarinaYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 493. 2026-12-11T23:27:48Z  `audit/T1-WDS10374-5837/VVVX_YSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VVVX_YSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 494. 2026-12-11T23:27:49Z  `audit/T1-WDS10374-5837/VVVX_YSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VVVX_YSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 495. 2026-12-11T23:27:52Z  `audit/T1-WDS10374-5837/VVVX_YSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VVVX_YSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 496. 2026-12-11T23:27:54Z  `audit/T1-WDS10374-5837/VVVX_YSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VVVX_YSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 497. 2026-12-11T23:27:56Z  `audit/T1-WDS10374-5837/VVVX_YSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VVVX_YSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 498. 2026-12-11T23:27:59Z  `audit/T1-WDS10374-5837/CCCP_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/CCCP_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 499. 2026-12-11T23:28:00Z  `audit/T1-WDS10374-5837/CCCP_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/CCCP_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 500. 2026-12-11T23:28:02Z  `audit/T1-WDS10374-5837/CCCP_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/CCCP_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 501. 2026-12-11T23:28:03Z  `audit/T1-WDS10374-5837/CCCP_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/CCCP_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 502. 2026-12-11T23:28:05Z  `audit/T1-WDS10374-5837/CCCP_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/CCCP_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 503. 2026-12-11T23:28:06Z  `audit/T1-WDS10374-5837/MYStIX_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MYStIX_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=159.341342+-58.622260&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 504. 2026-12-11T23:28:08Z  `audit/T1-WDS10374-5837/MYStIX_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MYStIX_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 505. 2026-12-11T23:28:12Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.nao.ac.jp/viz-bin/asu-tsv?-source=J/MNRAS/506/2269&-meta.all=1 failed: ConnectTimeout(MaxRetryError("HTTPSConnectionPool(host='vizier.nao.ac.jp', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=J%2FMNRA
```

## 506. 2026-12-11T23:28:10Z  `audit/T1-WDS10374-5837/MYStIX_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MYStIX_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 507. 2026-12-11T23:28:12Z  `audit/T1-WDS10374-5837/MYStIX_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MYStIX_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 508. 2026-12-11T23:28:14Z  `audit/T1-WDS10374-5837/MYStIX_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/MYStIX_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 509. 2026-12-11T23:28:15Z  `audit/T1-WDS10374-5837/2MASS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/2MASS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 510. 2026-12-11T23:28:17Z  `audit/T1-WDS10374-5837/2MASS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/2MASS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 511. 2026-12-11T23:28:18Z  `audit/T1-WDS10374-5837/2MASS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/2MASS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 512. 2026-12-11T23:28:20Z  `audit/T1-WDS10374-5837/2MASS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/2MASS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 513. 2026-12-11T23:28:21Z  `audit/T1-WDS10374-5837/VCNS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=159.342774+-58.623002&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 514. 2026-12-11T23:28:24Z  `audit/T1-WDS10374-5837/VCNS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=159.345627+-58.623032&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 515. 2026-12-11T23:28:25Z  `audit/T1-WDS10374-5837/VCNS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=159.341116+-58.619439&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 516. 2026-12-11T23:28:26Z  `audit/T1-WDS10374-5837/VCNS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/audit/T1-WDS10374-5837/VCNS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=159.335850+-58.623566&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 517. 2026-12-11T23:28:53Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.iucaa.in/viz-bin/asu-tsv?-source=J/MNRAS/506/2269&-meta.all=1 failed: ConnectTimeout(MaxRetryError("HTTPSConnectionPool(host='vizier.iucaa.in', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=J%2FMNRAS
```

## 518. 2026-12-11T23:28:53Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.china-vo.org/viz-bin/asu-tsv?-source=J/MNRAS/506/2269&-meta.all=1 failed: ConnectionError(MaxRetryError('HTTPSConnectionPool(host=\'vizier.china-vo.org\', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=J%
```

## 519. 2026-12-11T23:28:53Z  `idcheck/J_MNRAS_506_2269_vizier.idia.ac.za`
- service: vizier.idia.ac.za
- status: 200
- rows: n/a
- saved: work/trapezium/queries/idcheck/J_MNRAS_506_2269_vizier.idia.ac.za.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-meta.all=1
```

## 520. 2026-12-11T23:28:55Z  `idcheck/V_44_vizier.cds.unistra.fr`
- service: vizier.cds.unistra.fr
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/idcheck/V_44_vizier.cds.unistra.fr.tsv
- query / URL:
```
https://vizier.cds.unistra.fr/viz-bin/asu-tsv?-source=V%2F44&-meta.all=1
```

## 521. 2026-12-11T23:28:55Z  `idcheck/V_44_vizier.u-strasbg.fr`
- service: vizier.u-strasbg.fr
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/idcheck/V_44_vizier.u-strasbg.fr.tsv
- query / URL:
```
https://vizier.u-strasbg.fr/viz-bin/asu-tsv?-source=V%2F44&-meta.all=1
```

## 522. 2026-12-11T23:28:55Z  `idcheck/V_44_vizier.cfa.harvard.edu`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/idcheck/V_44_vizier.cfa.harvard.edu.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V%2F44&-meta.all=1
```

## 523. 2026-12-11T23:29:57Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.nao.ac.jp/viz-bin/asu-tsv?-source=V/44&-meta.all=1 failed: ConnectTimeout(MaxRetryError("HTTPSConnectionPool(host='vizier.nao.ac.jp', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=V%2F44&-
```

## 524. 2026-12-11T23:30:38Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.iucaa.in/viz-bin/asu-tsv?-source=V/44&-meta.all=1 failed: ConnectTimeout(MaxRetryError("HTTPSConnectionPool(host='vizier.iucaa.in', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=V%2F44&-m
```

## 525. 2026-12-11T23:30:39Z  `idcheck`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
GET https://vizier.china-vo.org/viz-bin/asu-tsv?-source=V/44&-meta.all=1 failed: ConnectionError(MaxRetryError('HTTPSConnectionPool(host=\'vizier.china-vo.org\', port=443): Max retries exceeded with url: /viz-bin/asu-tsv?-source=V%
```

## 526. 2026-12-11T23:30:39Z  `idcheck/V_44_vizier.idia.ac.za`
- service: vizier.idia.ac.za
- status: 200
- rows: n/a
- saved: work/trapezium/queries/idcheck/V_44_vizier.idia.ac.za.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=V%2F44&-meta.all=1
```

## 527. 2026-12-11T23:31:02Z  `elbadry/first_row`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/elbadry/first_row.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-out.max=1&-out.all=1&-out.add=_RAJ2000%2C_DEJ2000
```

## 528. 2026-12-11T23:32:21Z  `elbadry/first_row`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/elbadry/first_row.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-out.max=1&-out.all=1&-out.add=_RAJ2000%2C_DEJ2000
```

## 529. 2026-12-11T23:32:22Z  `elbadry/control_cone`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 1
- saved: work/trapezium/queries/elbadry/control_cone.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=42.177319+%2B53.951668&-c.rs=5.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 530. 2026-12-11T23:32:24Z  `elbadry/NM-1_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/NM-1_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.988567+-58.250682&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 531. 2026-12-11T23:32:26Z  `elbadry/NM-2_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/NM-2_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.938846+-58.241631&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 532. 2026-12-11T23:32:28Z  `elbadry/T1-WDS10358-5814_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/T1-WDS10358-5814_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=158.947730+-58.236914&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 533. 2026-12-11T23:32:29Z  `elbadry/T1-WDS10374-5837_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/T1-WDS10374-5837_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=159.341342+-58.622260&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 534. 2026-12-11T23:32:30Z  `elbadry/theta1Ori_A-E_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/theta1Ori_A-E_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=83.817887+-5.387246&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 535. 2026-12-11T23:42:25Z  `other_fields/simbad_ident_theta1Ori_A`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 1
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_A.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364132050194688'
```

## 536. 2026-12-11T23:42:58Z  `other_fields/simbad_parents_theta1Ori_A`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_parents_theta1Ori_A.csv.error
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (800621)
```

## 537. 2026-12-11T23:45:35Z  `other_fields/simbad_parents_theta1Ori_A`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_parents_theta1Ori_A.csv.error
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (800621)
```

## 538. 2026-12-11T23:46:35Z  `other_fields/simbad_parents_theta1Ori_A_retry1`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_parents_theta1Ori_A_retry1.csv.error
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (800621)
```

## 539. 2026-12-11T23:47:35Z  `other_fields/simbad_parents_theta1Ori_A_retry2`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_parents_theta1Ori_A_retry2.csv.error
- query / URL:
```
SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (800621)
```

## 540. 2026-12-11T23:50:59Z  `bucket_downloads`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
Data files (not catalogue queries) fetched by HTTPS GET from the public bucket https://stpubdata.s3.amazonaws.com/roman/public/<program>/L2/ are not logged one line each: 2592 '_wcs.asdf' files of program 1059 and 4320 of program 1083 (lists with times and sky polygons: work/trapezium/l2_index_1059.csv, l2_index_1083.csv), 2142 '_wcs.asdf' files of other programs (work/trapezium/other_fields/wcs/, list in other_fields/coverage.csv), and HTTP range requests into '_cal.asdf' files for small cutouts (exposure names in work/trapezium/pixel_checks.csv, deliverables/track1_orion_pixel_checks.csv and work/trapezium/orion_products.json).
```

## 541. 2026-12-11T23:50:59Z  `removed_file`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
The raw error response work/trapezium/queries/gaia_count.csv.error (HTTP 408 from the first Gaia COUNT(*) attempt, 276 bytes) was deleted during clean-up; its log record above is kept.
```

## 542. 2026-12-11T23:50:59Z  `cached_responses`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
qlog caches by tag: a query whose raw response file already exists is not sent again when a script is re-run, so each distinct query appears once in this log with the time it was actually sent.
```

## 543. 2026-12-11T23:53:14Z  `other_fields/simbad_ident_theta1Ori_B`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_B.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364132049943680'
```

## 544. 2026-12-11T23:54:14Z  `other_fields/simbad_ident_theta1Ori_B_retry1`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_B_retry1.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364132049943680'
```

## 545. 2026-12-11T23:55:14Z  `other_fields/simbad_ident_theta1Ori_B_retry2`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_B_retry2.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364132049943680'
```

## 546. 2026-12-11T23:56:18Z  `other_fields/simbad_ident_theta1Ori_C`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_C.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330718080'
```

## 547. 2026-12-11T23:58:08Z  `survey_apt/roman_1420`
- service: www.stsci.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/survey_apt/roman_1420.aptx
- query / URL:
```
https://www.stsci.edu/roman-program-info/download/roman/apt/1420/
```

## 548. 2026-12-11T23:58:08Z  `survey_apt/roman_1430`
- service: www.stsci.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/survey_apt/roman_1430.aptx
- query / URL:
```
https://www.stsci.edu/roman-program-info/download/roman/apt/1430/
```

## 549. 2026-12-11T23:58:10Z  `survey_apt/roman_1400`
- service: www.stsci.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/survey_apt/roman_1400.aptx
- query / URL:
```
https://www.stsci.edu/roman-program-info/download/roman/apt/1400/
```

## 550. 2026-12-11T23:57:18Z  `other_fields/simbad_ident_theta1Ori_C_retry1`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_C_retry1.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330718080'
```

## 551. 2026-12-11T23:58:18Z  `other_fields/simbad_ident_theta1Ori_C_retry2`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_C_retry2.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330718080'
```

## 552. 2026-12-11T23:59:19Z  `other_fields/simbad_ident_theta1Ori_D`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_D.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330465152'
```

## 553. 2026-12-12T00:00:24Z  `survey_systems/wds_00593S0550`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_00593S0550.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=16.091338+-5.296606&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 554. 2026-12-12T00:00:26Z  `survey_systems/wds_system_01044-0518`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_01044-0518.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=01044-0518&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 555. 2026-12-12T00:00:27Z  `survey_systems/gaia_cone_01044-0518`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 48
- saved: work/trapezium/queries/survey_systems/gaia_cone_01044-0518.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 16.101250, -5.302639, 0.06667))
```

## 556. 2026-12-12T00:00:38Z  `survey_systems/wds_02345S2836`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_02345S2836.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=39.715705+-28.168235&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 557. 2026-12-12T00:00:40Z  `survey_systems/wds_system_02389-2810`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_02389-2810.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=02389-2810&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 558. 2026-12-12T00:00:41Z  `survey_systems/gaia_cone_02389-2810`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 36
- saved: work/trapezium/queries/survey_systems/gaia_cone_02389-2810.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 39.717083, -28.166027, 0.06667))
```

## 559. 2026-12-12T00:00:48Z  `survey_systems/wds_02534S2882`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_02534S2882.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=44.415319+-28.965257&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 560. 2026-12-12T00:00:50Z  `survey_systems/wds_system_02577-2858`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_02577-2858.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=02577-2858&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 561. 2026-12-12T00:00:52Z  `survey_systems/gaia_cone_02577-2858`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 52
- saved: work/trapezium/queries/survey_systems/gaia_cone_02577-2858.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 44.409832, -28.980556, 0.06667))
```

## 562. 2026-12-12T00:01:04Z  `survey_systems/wds_09029S0644`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_09029S0644.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=136.958969+-7.136197&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 563. 2026-12-12T00:01:06Z  `survey_systems/wds_system_09079-0708`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_09079-0708.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=09079-0708&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 564. 2026-12-12T00:01:09Z  `survey_systems/gaia_cone_09079-0708`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 125
- saved: work/trapezium/queries/survey_systems/gaia_cone_09079-0708.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 136.968674, -7.138861, 0.06667))
```

## 565. 2026-12-12T00:01:18Z  `survey_systems/wds_09214S0229`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/survey_systems/wds_09214S0229.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=141.614202+-2.915972&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 566. 2026-12-12T00:00:19Z  `other_fields/simbad_ident_theta1Ori_D_retry1`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_D_retry1.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330465152'
```

## 567. 2026-12-12T00:01:19Z  `survey_systems/wds_10314S5924`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_10314S5924.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=158.779151+-59.917508&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 568. 2026-12-12T00:01:21Z  `survey_systems/wds_system_10351-5955`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_system_10351-5955.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=10351-5955&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 569. 2026-12-12T00:01:23Z  `survey_systems/gaia_cone_10351-5955`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 3822
- saved: work/trapezium/queries/survey_systems/gaia_cone_10351-5955.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 158.782501, -59.918556, 0.06667))
```

## 570. 2026-12-12T00:01:34Z  `survey_systems/wds_10390S5941`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_10390S5941.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=160.705137+-60.207423&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 571. 2026-12-12T00:01:35Z  `survey_systems/wds_system_10428-6012`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_10428-6012.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=10428-6012&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 572. 2026-12-12T00:01:37Z  `survey_systems/gaia_cone_10428-6012`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 5618
- saved: work/trapezium/queries/survey_systems/gaia_cone_10428-6012.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 160.689667, -60.200359, 0.06667))
```

## 573. 2026-12-12T00:02:00Z  `survey_systems/wds_10408S5850`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_10408S5850.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=161.173018+-59.358915&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 574. 2026-12-12T00:02:01Z  `survey_systems/wds_system_10447-5921`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_10447-5921.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=10447-5921&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 575. 2026-12-12T00:02:03Z  `survey_systems/gaia_cone_10447-5921`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2741
- saved: work/trapezium/queries/survey_systems/gaia_cone_10447-5921.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 161.182785, -59.356972, 0.06667))
```

## 576. 2026-12-12T00:02:14Z  `survey_systems/wds_10412S5910`
- service: vizier.idia.ac.za
- status: 200
- rows: 18
- saved: work/trapezium/queries/survey_systems/wds_10412S5910.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=161.270447+-59.692565&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 577. 2026-12-12T00:02:16Z  `survey_systems/wds_system_10451-5941`
- service: vizier.idia.ac.za
- status: 200
- rows: 16
- saved: work/trapezium/queries/survey_systems/wds_system_10451-5941.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=10451-5941&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 578. 2026-12-12T00:01:20Z  `other_fields/simbad_ident_theta1Ori_D_retry2`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_D_retry2.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330465152'
```

## 579. 2026-12-12T00:02:17Z  `survey_systems/gaia_cone_10451-5941`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 3245
- saved: work/trapezium/queries/survey_systems/gaia_cone_10451-5941.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 161.264755, -59.684418, 0.06667))
```

## 580. 2026-12-12T00:02:34Z  `survey_systems/wds_10434S5934`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_10434S5934.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=161.824158+-60.094306&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 581. 2026-12-12T00:02:35Z  `survey_systems/wds_system_10473-6006`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_10473-6006.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=10473-6006&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 582. 2026-12-12T00:02:36Z  `survey_systems/gaia_cone_10473-6006`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2753
- saved: work/trapezium/queries/survey_systems/gaia_cone_10473-6006.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 161.818420, -60.094444, 0.06667))
```

## 583. 2026-12-12T00:02:48Z  `survey_systems/wds_11108S6043`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/survey_systems/wds_11108S6043.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=168.776025+-61.261900&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 584. 2026-12-12T00:02:49Z  `survey_systems/wds_system_11151-6116`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/survey_systems/wds_system_11151-6116.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=11151-6116&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 585. 2026-12-12T00:02:54Z  `survey_systems/gaia_cone_11151-6116`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4616
- saved: work/trapezium/queries/survey_systems/gaia_cone_11151-6116.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 168.780624, -61.260418, 0.06667))
```

## 586. 2026-12-12T00:03:12Z  `survey_systems/wds_11542S6213`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_11542S6213.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=179.815497+-62.773541&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 587. 2026-12-12T00:03:15Z  `survey_systems/wds_system_11592-6247`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_11592-6247.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=11592-6247&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 588. 2026-12-12T00:02:23Z  `other_fields/simbad_ident_theta1Ori_E`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_E.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364127743288704'
```

## 589. 2026-12-12T00:03:19Z  `survey_systems/gaia_cone_11592-6247`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 6113
- saved: work/trapezium/queries/survey_systems/gaia_cone_11592-6247.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 179.809463, -62.776859, 0.06667))
```

## 590. 2026-12-12T00:03:34Z  `survey_systems/wds_11596S6126`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_11596S6126.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=181.190605+-61.990239&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 591. 2026-12-12T00:03:36Z  `survey_systems/wds_system_12048-6200`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_12048-6200.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=12048-6200&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 592. 2026-12-12T00:03:40Z  `survey_systems/gaia_cone_12048-6200`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 1870
- saved: work/trapezium/queries/survey_systems/gaia_cone_12048-6200.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 181.195755, -61.996834, 0.06667))
```

## 593. 2026-12-12T00:03:55Z  `survey_systems/wds_12106N0085`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_12106N0085.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=183.930158+%2B0.860741&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 594. 2026-12-12T00:03:57Z  `survey_systems/wds_system_12157+0051`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_12157+0051.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=12157%2B0051&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 595. 2026-12-12T00:03:58Z  `survey_systems/gaia_cone_12157+0051`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 54
- saved: work/trapezium/queries/survey_systems/gaia_cone_12157+0051.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 183.927048, 0.849750, 0.06667))
```

## 596. 2026-12-12T00:04:09Z  `survey_systems/wds_13104S5918`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_13104S5918.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=199.179828+-59.828497&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 597. 2026-12-12T00:04:10Z  `survey_systems/wds_system_13167-5950`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_13167-5950.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=13167-5950&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 598. 2026-12-12T00:04:12Z  `survey_systems/gaia_cone_13167-5950`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4254
- saved: work/trapezium/queries/survey_systems/gaia_cone_13167-5950.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 199.175461, -59.823917, 0.06667))
```

## 599. 2026-12-12T00:04:32Z  `survey_systems/wds_14039S5950`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_14039S5950.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=212.766566+-60.306318&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 600. 2026-12-12T00:04:33Z  `survey_systems/wds_system_14110-6018`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_14110-6018.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=14110-6018&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 601. 2026-12-12T00:04:34Z  `survey_systems/gaia_cone_14110-6018`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 3458
- saved: work/trapezium/queries/survey_systems/gaia_cone_14110-6018.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 212.764130, -60.310471, 0.06667))
```

## 602. 2026-12-12T00:04:47Z  `survey_systems/wds_14204S5911`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_14204S5911.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=216.934753+-59.633818&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 603. 2026-12-12T00:04:49Z  `survey_systems/wds_system_14278-5938`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_system_14278-5938.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=14278-5938&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 604. 2026-12-12T00:03:27Z  `other_fields/simbad_ident_theta1Ori_E_retry1`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_E_retry1.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364127743288704'
```

## 605. 2026-12-12T00:04:50Z  `survey_systems/gaia_cone_14278-5938`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 3094
- saved: work/trapezium/queries/survey_systems/gaia_cone_14278-5938.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 216.944748, -59.632389, 0.06667))
```

## 606. 2026-12-12T00:05:01Z  `survey_systems/wds_15075S5842`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_15075S5842.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=228.840026+-59.073709&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 607. 2026-12-12T00:05:02Z  `survey_systems/wds_system_15154-5904`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_15154-5904.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=15154-5904&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 608. 2026-12-12T00:04:16Z  `survey_gaia/gaia_cone_Deep_Spec_Acrux`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 32318
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Acrux.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 186.935833, -63.038306, 0.233333))
```

## 609. 2026-12-12T00:05:03Z  `survey_systems/gaia_cone_15154-5904`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 7688
- saved: work/trapezium/queries/survey_systems/gaia_cone_15154-5904.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 228.850372, -59.074806, 0.06667))
```

## 610. 2026-12-12T00:05:20Z  `survey_systems/wds_15538S5352`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_15538S5352.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=240.390981+-54.150015&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 611. 2026-12-12T00:05:21Z  `survey_systems/wds_system_16016-5409`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_16016-5409.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16016-5409&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 612. 2026-12-12T00:05:23Z  `survey_systems/gaia_cone_16016-5409`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4868
- saved: work/trapezium/queries/survey_systems/gaia_cone_16016-5409.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 240.400909, -54.143166, 0.06667))
```

## 613. 2026-12-12T00:05:36Z  `survey_systems/wds_15579S4914`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_15579S4914.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=241.320229+-49.508459&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 614. 2026-12-12T00:05:38Z  `survey_systems/wds_system_16053-4931`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_16053-4931.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16053-4931&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 615. 2026-12-12T00:05:16Z  `survey_gaia/gaia_cone_Deep_Spec_NGC5269_NGC5281`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 27516
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_NGC5269_NGC5281.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 206.525000, -62.761028, 0.233333))
```

## 616. 2026-12-12T00:05:39Z  `survey_systems/gaia_cone_16053-4931`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 1953
- saved: work/trapezium/queries/survey_systems/gaia_cone_16053-4931.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 241.328796, -49.502251, 0.06667))
```

## 617. 2026-12-12T00:05:54Z  `survey_systems/wds_16114S5009`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_16114S5009.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=244.732125+-50.395982&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 618. 2026-12-12T00:05:55Z  `survey_systems/wds_system_16189-5024`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_16189-5024.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16189-5024&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 619. 2026-12-12T00:04:59Z  `other_fields/simbad_ident_theta1Ori_E_retry2`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_E_retry2.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364127743288704'
```

## 620. 2026-12-12T00:05:56Z  `survey_systems/gaia_cone_16189-5024`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2397
- saved: work/trapezium/queries/survey_systems/gaia_cone_16189-5024.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 244.730743, -50.391834, 0.06667))
```

## 621. 2026-12-12T00:06:05Z  `survey_systems/wds_16322S4909`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_16322S4909.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=249.934234+-49.349673&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 622. 2026-12-12T00:06:06Z  `survey_systems/wds_system_16397-4921`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_16397-4921.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16397-4921&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 623. 2026-12-12T00:06:08Z  `survey_systems/gaia_cone_16397-4921`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4875
- saved: work/trapezium/queries/survey_systems/gaia_cone_16397-4921.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 249.931702, -49.350498, 0.06667))
```

## 624. 2026-12-12T00:06:26Z  `survey_systems/wds_16338S4834`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/survey_systems/wds_16338S4834.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=250.323468+-48.762754&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 625. 2026-12-12T00:06:27Z  `survey_systems/wds_system_16413-4846`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/survey_systems/wds_system_16413-4846.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16413-4846&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 626. 2026-12-12T00:06:28Z  `survey_systems/gaia_cone_16413-4846`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4124
- saved: work/trapezium/queries/survey_systems/gaia_cone_16413-4846.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 250.335083, -48.762974, 0.06667))
```

## 627. 2026-12-12T00:05:51Z  `survey_gaia/gaia_cone_Deep_Spec_Window_319_5_0_2`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 41647
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Window_319_5_0_2.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 226.178750, -58.726917, 0.233333))
```

## 628. 2026-12-12T00:06:44Z  `survey_systems/wds_16365S4719`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_16365S4719.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=250.975397+-47.506703&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 629. 2026-12-12T00:06:46Z  `survey_systems/wds_system_16439-4730`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_16439-4730.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16439-4730&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 630. 2026-12-12T00:06:47Z  `survey_systems/gaia_cone_16439-4730`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 9771
- saved: work/trapezium/queries/survey_systems/gaia_cone_16439-4730.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 250.969421, -47.510944, 0.06667))
```

## 631. 2026-12-12T00:07:03Z  `survey_systems/wds_16500S4021`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_16500S4021.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=254.235487+-40.509418&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 632. 2026-12-12T00:07:05Z  `survey_systems/wds_system_16569-4031`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_system_16569-4031.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=16569-4031&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 633. 2026-12-12T00:07:07Z  `survey_systems/gaia_cone_16569-4031`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2017
- saved: work/trapezium/queries/survey_systems/gaia_cone_16569-4031.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 254.227799, -40.512333, 0.06667))
```

## 634. 2026-12-12T00:07:19Z  `survey_systems/wds_17075S3939`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_17075S3939.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=258.607836+-39.768259&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 635. 2026-12-12T00:06:44Z  `survey_gaia/gaia_cone_Deep_Spec_G333`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 42352
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_G333.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 245.164583, -50.715889, 0.233333))
```

## 636. 2026-12-12T00:07:20Z  `survey_systems/wds_system_17145-3946`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_17145-3946.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=17145-3946&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 637. 2026-12-12T00:07:21Z  `survey_systems/gaia_cone_17145-3946`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 9391
- saved: work/trapezium/queries/survey_systems/gaia_cone_17145-3946.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 258.615204, -39.766640, 0.06667))
```

## 638. 2026-12-12T00:07:43Z  `survey_systems/wds_17282S3231`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/survey_systems/wds_17282S3231.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=263.683619+-32.585831&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 639. 2026-12-12T00:07:44Z  `survey_systems/wds_system_17347-3235`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_system_17347-3235.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=17347-3235&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 640. 2026-12-12T00:07:21Z  `survey_gaia/gaia_cone_Deep_Spec_ASSC_85`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 27734
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_ASSC_85.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 251.934583, -45.582861, 0.233333))
```

## 641. 2026-12-12T00:07:45Z  `survey_systems/gaia_cone_17347-3235`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 1299
- saved: work/trapezium/queries/survey_systems/gaia_cone_17347-3235.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 263.677032, -32.581669, 0.06667))
```

## 642. 2026-12-12T00:08:09Z  `survey_systems/wds_17374S3236`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_17374S3236.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=265.986094+-32.646920&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 643. 2026-12-12T00:08:10Z  `survey_systems/wds_system_17439-3239`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_17439-3239.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=17439-3239&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 644. 2026-12-12T00:07:58Z  `survey_gaia/gaia_cone_Deep_Spec_Teutsch_84`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 20287
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Teutsch_84.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 256.090000, -42.076167, 0.233333))
```

## 645. 2026-12-12T00:08:11Z  `survey_systems/gaia_cone_17439-3239`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 5812
- saved: work/trapezium/queries/survey_systems/gaia_cone_17439-3239.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 265.974945, -32.652611, 0.06667))
```

## 646. 2026-12-12T00:08:28Z  `survey_systems/wds_17565S2415`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_17565S2415.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=270.656760+-24.251067&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 647. 2026-12-12T00:08:30Z  `survey_systems/wds_system_18026-2415`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_18026-2415.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18026-2415&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 648. 2026-12-12T00:08:31Z  `survey_systems/gaia_cone_18026-2415`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 1729
- saved: work/trapezium/queries/survey_systems/gaia_cone_18026-2415.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 270.660919, -24.255362, 0.06667))
```

## 649. 2026-12-12T00:08:48Z  `survey_systems/wds_18048S1647`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_18048S1647.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=272.648658+-16.764638&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 650. 2026-12-12T00:08:49Z  `survey_systems/wds_system_18106-1645`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_system_18106-1645.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18106-1645&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 651. 2026-12-12T00:08:25Z  `survey_gaia/gaia_cone_Deep_Spec_NGC6357_Lobster`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 6915
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_NGC6357_Lobster.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 261.207083, -34.247333, 0.233333))
```

## 652. 2026-12-12T00:08:51Z  `survey_systems/gaia_cone_18106-1645`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 4076
- saved: work/trapezium/queries/survey_systems/gaia_cone_18106-1645.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 272.639832, -16.749277, 0.06667))
```

## 653. 2026-12-12T00:09:11Z  `survey_systems/wds_18059S1607`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_18059S1607.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=272.916577+-16.095334&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 654. 2026-12-12T00:09:13Z  `survey_systems/wds_system_18117-1605`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_system_18117-1605.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18117-1605&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 655. 2026-12-12T00:09:14Z  `survey_systems/gaia_cone_18117-1605`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 3127
- saved: work/trapezium/queries/survey_systems/gaia_cone_18117-1605.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 272.930237, -16.079361, 0.06667))
```

## 656. 2026-12-12T00:09:25Z  `survey_systems/wds_18078S1537`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_18078S1537.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.386251+-15.590747&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 657. 2026-12-12T00:09:26Z  `survey_systems/wds_system_18136-1536`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_18136-1536.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18136-1536&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 658. 2026-12-12T00:09:28Z  `survey_systems/gaia_cone_18136-1536`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 7037
- saved: work/trapezium/queries/survey_systems/gaia_cone_18136-1536.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.397888, -15.598361, 0.06667))
```

## 659. 2026-12-12T00:09:58Z  `survey_systems/wds_18078S2105`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_18078S2105.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.445210+-21.057129&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 660. 2026-12-12T00:08:57Z  `survey_gaia/gaia_cone_Deep_Spec_Window_355_0_3`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 50000
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Window_355_0_3.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 263.596250, -33.331194, 0.233333))
```

## 661. 2026-12-12T00:09:59Z  `survey_systems/wds_system_18138-2104`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_system_18138-2104.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18138-2104&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 662. 2026-12-12T00:09:14Z  `other_fields/simbad_ident_theta1Ori_BCDE`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_BCDE.csv.error
- query / URL:
```
SELECT i.id, b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id IN ('Gaia DR3 3017364132049943680','Gaia DR3 3017364063330718080','Gaia DR3 3017364063330465152','Gaia DR3 3017364127743288704')
```

## 663. 2026-12-12T00:10:19Z  `other_fields/simbad_cds_ident_theta1Ori_BCDE`
- service: https://simbad.cds.unistra.fr/simbad/sim-tap/sync
- status: 404  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_cds_ident_theta1Ori_BCDE.csv.error
- query / URL:
```
SELECT i.id, b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id IN ('Gaia DR3 3017364132049943680','Gaia DR3 3017364063330718080','Gaia DR3 3017364063330465152','Gaia DR3 3017364127743288704')
```

## 664. 2026-12-12T00:10:00Z  `survey_systems/gaia_cone_18138-2104`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 6143
- saved: work/trapezium/queries/survey_systems/gaia_cone_18138-2104.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.440887, -21.058832, 0.06667))
```

## 665. 2026-12-12T00:10:33Z  `survey_systems/wds_18079S1849`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_18079S1849.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.445301+-18.790340&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 666. 2026-12-12T00:10:34Z  `survey_systems/wds_system_18138-1847`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_18138-1847.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18138-1847&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 667. 2026-12-12T00:10:36Z  `survey_systems/gaia_cone_18138-1847`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2733
- saved: work/trapezium/queries/survey_systems/gaia_cone_18138-1847.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.442871, -18.810110, 0.06667))
```

## 668. 2026-12-12T00:10:46Z  `survey_systems/wds_18094S1861`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/survey_systems/wds_18094S1861.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.822387+-18.986690&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 669. 2026-12-12T00:10:47Z  `survey_systems/wds_system_18153-1900`
- service: vizier.idia.ac.za
- status: 200
- rows: 10
- saved: work/trapezium/queries/survey_systems/wds_system_18153-1900.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18153-1900&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 670. 2026-12-12T00:10:49Z  `survey_systems/gaia_cone_18153-1900`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 5266
- saved: work/trapezium/queries/survey_systems/gaia_cone_18153-1900.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.819824, -18.992750, 0.06667))
```

## 671. 2026-12-12T00:10:00Z  `survey_gaia/gaia_cone_Deep_Spec_VVV_CL001_UKS_1`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 42283
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_VVV_CL001_UKS_1.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 268.648750, -24.077861, 0.233333))
```

## 672. 2026-12-12T00:11:14Z  `survey_systems/wds_18276S0849`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_18276S0849.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=278.266156+-8.743181&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 673. 2026-12-12T00:11:16Z  `survey_systems/wds_system_18331-0845`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_18331-0845.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18331-0845&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 674. 2026-12-12T00:11:18Z  `survey_systems/gaia_cone_18331-0845`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2420
- saved: work/trapezium/queries/survey_systems/gaia_cone_18331-0845.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 278.266418, -8.749056, 0.06667))
```

## 675. 2026-12-12T00:11:28Z  `survey_systems/wds_18301S1251`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/survey_systems/wds_18301S1251.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=278.931218+-12.770306&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 676. 2026-12-12T00:11:29Z  `survey_systems/wds_18413S0064`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_18413S0064.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=281.615574+-0.960696&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 677. 2026-12-12T00:11:30Z  `survey_systems/wds_system_18465-0058`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_18465-0058.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18465-0058&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 678. 2026-12-12T00:11:33Z  `survey_systems/gaia_cone_18465-0058`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2327
- saved: work/trapezium/queries/survey_systems/gaia_cone_18465-0058.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 281.619080, -0.961639, 0.06667))
```

## 679. 2026-12-12T00:11:49Z  `survey_systems/wds_22238S0987`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_22238S0987.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=337.270615+-9.938887&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 680. 2026-12-12T00:11:51Z  `survey_systems/wds_system_22290-0956`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_22290-0956.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=22290-0956&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 681. 2026-12-12T00:11:14Z  `survey_gaia/gaia_cone_Deep_Spec_M17_Omega`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 11237
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_M17_Omega.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 275.154583, -16.213167, 0.233333))
```

## 682. 2026-12-12T00:11:52Z  `survey_systems/gaia_cone_22290-0956`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 68
- saved: work/trapezium/queries/survey_systems/gaia_cone_22290-0956.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 337.261047, -9.935778, 0.06667))
```

## 683. 2026-12-12T00:12:01Z  `survey_systems/wds_22396S0431`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_22396S0431.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=341.194649+-3.991589&-c.rs=180.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 684. 2026-12-12T00:12:02Z  `survey_systems/wds_system_22448-0359`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_22448-0359.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=22448-0359&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 685. 2026-12-12T00:12:04Z  `survey_systems/gaia_cone_22448-0359`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 67
- saved: work/trapezium/queries/survey_systems/gaia_cone_22448-0359.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 341.193970, -3.983417, 0.06667))
```

## 686. 2026-12-12T00:12:16Z  `survey_systems/wds_Trap_25__CD-26__445_A`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_Trap_25__CD-26__445_A.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=20.464125+-25.738889&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 687. 2026-12-12T00:12:18Z  `survey_systems/wds_system_01219-2545`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_01219-2545.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=01219-2545&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 688. 2026-12-12T00:12:19Z  `survey_systems/gaia_cone_01219-2545`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 37
- saved: work/trapezium/queries/survey_systems/gaia_cone_01219-2545.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 20.464083, -25.738861, 0.06667))
```

## 689. 2026-12-12T00:12:29Z  `survey_systems/wds_Trap_38__BD-03__251_C`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_Trap_38__BD-03__251_C.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=26.384208+-2.403667&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 690. 2026-12-12T00:12:30Z  `survey_systems/wds_system_01456-0224`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_system_01456-0224.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=01456-0224&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 691. 2026-12-12T00:12:32Z  `survey_systems/gaia_cone_01456-0224`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 40
- saved: work/trapezium/queries/survey_systems/gaia_cone_01456-0224.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 26.384209, -2.403639, 0.06667))
```

## 692. 2026-12-12T00:12:38Z  `survey_systems/wds_Trap_40__BD-21__296_A`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_Trap_40__BD-21__296_A.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=26.776167+-20.745583&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 693. 2026-12-12T00:12:39Z  `survey_systems/wds_system_01470-2045`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_01470-2045.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=01470-2045&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 694. 2026-12-12T00:12:41Z  `survey_systems/gaia_cone_01470-2045`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 29
- saved: work/trapezium/queries/survey_systems/gaia_cone_01470-2045.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 26.776125, -20.745556, 0.06667))
```

## 695. 2026-12-12T00:12:49Z  `survey_systems/wds_Trap_73__CD-29_1096`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_73__CD-29_1096.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=44.409833+-28.980556&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 696. 2026-12-12T00:12:50Z  `survey_systems/wds_Trap_100__HD__27438`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_Trap_100__HD__27438.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=64.720625+-26.733528&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 697. 2026-12-12T00:12:51Z  `survey_systems/wds_system_04189-2644`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_04189-2644.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=04189-2644&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 698. 2026-12-12T00:12:53Z  `survey_systems/gaia_cone_04189-2644`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 42
- saved: work/trapezium/queries/survey_systems/gaia_cone_04189-2644.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 64.720543, -26.733473, 0.06667))
```

## 699. 2026-12-12T00:13:00Z  `survey_systems/wds_Trap_124__ADS__3819`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_124__ADS__3819.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=78.482625+-22.988472&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 700. 2026-12-12T00:13:01Z  `survey_systems/wds_system_05139-2259`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_05139-2259.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=05139-2259&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 701. 2026-12-12T00:13:02Z  `survey_systems/gaia_cone_05139-2259`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 91
- saved: work/trapezium/queries/survey_systems/gaia_cone_05139-2259.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 78.482582, -22.988501, 0.06667))
```

## 702. 2026-12-12T00:13:09Z  `survey_systems/wds_Trap_337__BD-01_2219_A`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_337__BD-01_2219_A.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=138.318292+-2.312083&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 703. 2026-12-12T00:13:11Z  `survey_systems/wds_system_09133-0219`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_09133-0219.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=09133-0219&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 704. 2026-12-12T00:13:12Z  `survey_systems/gaia_cone_09133-0219`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 100
- saved: work/trapezium/queries/survey_systems/gaia_cone_09133-0219.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 138.318588, -2.311917, 0.06667))
```

## 705. 2026-12-12T00:12:00Z  `survey_gaia/gaia_cone_Deep_Spec_Trumpler_35`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 37460
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Trumpler_35.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 280.755833, -4.228889, 0.233333))
```

## 706. 2026-12-12T00:13:19Z  `survey_systems/wds_Trap_337__BD-01_2219_C`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_337__BD-01_2219_C.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=138.323417+-2.305528&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 707. 2026-12-12T00:13:21Z  `survey_systems/wds_Trap_432__BDp01_2673_A`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_432__BDp01_2673_A.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=183.927083+%2B0.849750&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 708. 2026-12-12T00:13:23Z  `survey_systems/wds_Trap_432__BDp01_2673_C`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_432__BDp01_2673_C.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=183.926958+%2B0.844722&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 709. 2026-12-12T00:13:25Z  `survey_systems/wds_Trap_582__ADS__...`
- service: vizier.idia.ac.za
- status: 200
- rows: 9
- saved: work/trapezium/queries/survey_systems/wds_Trap_582__ADS__....tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=270.757833+-22.554222&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 710. 2026-12-12T00:13:28Z  `survey_systems/wds_system_18030-2233`
- service: vizier.idia.ac.za
- status: 200
- rows: 9
- saved: work/trapezium/queries/survey_systems/wds_system_18030-2233.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18030-2233&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 711. 2026-12-12T00:13:31Z  `survey_systems/gaia_cone_18030-2233`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 2227
- saved: work/trapezium/queries/survey_systems/gaia_cone_18030-2233.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 270.757843, -22.554222, 0.06667))
```

## 712. 2026-12-12T00:13:42Z  `survey_systems/wds_Trap_593__HD_166286`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_Trap_593__HD_166286.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=272.639875+-16.749306&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 713. 2026-12-12T00:13:44Z  `survey_systems/wds_Trap_594__BD-16_4746`
- service: vizier.idia.ac.za
- status: 200
- rows: 5
- saved: work/trapezium/queries/survey_systems/wds_Trap_594__BD-16_4746.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=272.930250+-16.079361&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 714. 2026-12-12T00:13:45Z  `survey_systems/wds_Trap_597__ADS__...`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_Trap_597__ADS__....tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.308833+-23.864306&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 715. 2026-12-12T00:13:46Z  `survey_systems/wds_system_18132-2352`
- service: vizier.idia.ac.za
- status: 200
- rows: 2
- saved: work/trapezium/queries/survey_systems/wds_system_18132-2352.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18132-2352&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 716. 2026-12-12T00:13:21Z  `survey_gaia/gaia_cone_Deep_Spec_W40`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 398
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_W40.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 277.836250, -2.027861, 0.233333))
```

## 717. 2026-12-12T00:13:47Z  `survey_systems/gaia_cone_18132-2352`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 7214
- saved: work/trapezium/queries/survey_systems/gaia_cone_18132-2352.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.308777, -23.864306, 0.06667))
```

## 718. 2026-12-12T00:14:00Z  `survey_systems/wds_Trap_598__ADS__...`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_Trap_598__ADS__....tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=273.333458+-23.038889&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 719. 2026-12-12T00:14:01Z  `survey_systems/wds_system_18134-2302`
- service: vizier.idia.ac.za
- status: 200
- rows: 6
- saved: work/trapezium/queries/survey_systems/wds_system_18134-2302.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=18134-2302&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 720. 2026-12-12T00:14:02Z  `survey_systems/gaia_cone_18134-2302`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 9791
- saved: work/trapezium/queries/survey_systems/gaia_cone_18134-2302.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 273.331177, -23.041721, 0.06667))
```

## 721. 2026-12-12T00:14:15Z  `survey_systems/wds_Trap_630__ADS__...`
- service: vizier.idia.ac.za
- status: 200
- rows: 4
- saved: work/trapezium/queries/survey_systems/wds_Trap_630__ADS__....tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=278.266458+-8.749139&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 722. 2026-12-12T00:14:16Z  `survey_systems/wds_Trap_911__HD_213563_AP`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/survey_systems/wds_Trap_911__HD_213563_AP.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=338.111083+-10.940694&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 723. 2026-12-12T00:14:17Z  `survey_systems/wds_system_22324-1056`
- service: vizier.idia.ac.za
- status: 200
- rows: 7
- saved: work/trapezium/queries/survey_systems/wds_system_22324-1056.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=22324-1056&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 724. 2026-12-12T00:13:47Z  `survey_gaia/gaia_cone_Deep_Spec_W44`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 6501
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_W44.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 284.022083, 1.391028, 0.233333))
```

## 725. 2026-12-12T00:14:19Z  `survey_systems/gaia_cone_22324-1056`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 77
- saved: work/trapezium/queries/survey_systems/gaia_cone_22324-1056.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 338.111084, -10.940694, 0.06667))
```

## 726. 2026-12-12T00:14:27Z  `survey_systems/wds_Trap_966__ADS_17121`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_Trap_966__ADS_17121.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=359.346542+-16.095694&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 727. 2026-12-12T00:14:29Z  `survey_systems/wds_system_23574-1606`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/survey_systems/wds_system_23574-1606.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds%2Fwds&WDS=23574-1606&-out.all=1&-out.max=200&-out.add=_RAJ2000%2C_DEJ2000
```

## 728. 2026-12-12T00:14:30Z  `survey_systems/gaia_cone_23574-1606`
- service: https://gea.esac.esa.int/tap-server/tap/sync
- status: 200
- rows: 73
- saved: work/trapezium/queries/survey_systems/gaia_cone_23574-1606.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig, visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error, phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error, non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 359.346375, -16.095694, 0.06667))
```

## 729. 2026-12-12T00:14:21Z  `survey_gaia/gaia_cone_Deep_Spec_W51`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 17052
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_W51.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 290.718333, 14.519028, 0.233333))
```

## 730. 2026-12-12T00:15:58Z  `survey_gaia/gaia_cone_Deep_Spec_Window_355_0_3_full`
- service: https://gea.esac.esa.int/tap-server/tap/async
- status: COMPLETED
- rows: 69014
- saved: work/trapezium/queries/survey_gaia/gaia_cone_Deep_Spec_Window_355_0_3_full.csv
- query / URL:
```
SELECT source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 263.596250, -33.331194, 0.233333))
```

## 731. 2026-12-12T00:19:26Z  `audit/T2-SURVEY-1/WDS_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/WDS_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 732. 2026-12-12T00:19:27Z  `audit/T2-SURVEY-1/WDS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/WDS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 733. 2026-12-12T00:19:29Z  `audit/T2-SURVEY-1/WDS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/WDS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 734. 2026-12-12T00:19:30Z  `audit/T2-SURVEY-1/WDS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/WDS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 735. 2026-12-12T00:19:31Z  `audit/T2-SURVEY-1/WDS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/WDS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B%2Fwds&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 736. 2026-12-12T00:19:32Z  `audit/T2-SURVEY-1/MSC_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MSC_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 737. 2026-12-12T00:19:34Z  `audit/T2-SURVEY-1/MSC_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MSC_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 738. 2026-12-12T00:19:35Z  `audit/T2-SURVEY-1/MSC_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MSC_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 739. 2026-12-12T00:19:36Z  `audit/T2-SURVEY-1/MSC_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MSC_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 740. 2026-12-12T00:19:37Z  `audit/T2-SURVEY-1/MSC_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MSC_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F235%2F6&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 741. 2026-12-12T00:19:39Z  `audit/T2-SURVEY-1/AbtCorbally2000_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/AbtCorbally2000_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 742. 2026-12-12T00:19:41Z  `audit/T2-SURVEY-1/AbtCorbally2000_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/AbtCorbally2000_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 743. 2026-12-12T00:19:42Z  `audit/T2-SURVEY-1/AbtCorbally2000_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/AbtCorbally2000_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 744. 2026-12-12T00:19:43Z  `audit/T2-SURVEY-1/AbtCorbally2000_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/AbtCorbally2000_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 745. 2026-12-12T00:19:44Z  `audit/T2-SURVEY-1/AbtCorbally2000_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/AbtCorbally2000_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJ%2F541%2F841&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 746. 2026-12-12T00:19:45Z  `audit/T2-SURVEY-1/ElBadry2021_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ElBadry2021_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 747. 2026-12-12T00:19:47Z  `audit/T2-SURVEY-1/ElBadry2021_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ElBadry2021_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 748. 2026-12-12T00:19:47Z  `audit/T2-SURVEY-1/ElBadry2021_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ElBadry2021_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 749. 2026-12-12T00:19:48Z  `audit/T2-SURVEY-1/ElBadry2021_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ElBadry2021_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 750. 2026-12-12T00:19:49Z  `audit/T2-SURVEY-1/ElBadry2021_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ElBadry2021_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 751. 2026-12-12T00:20:32Z  `manual/web_search_survey_footprints`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
Web search (assistant search tool, not a catalogue query) for machine-readable footprints of the Roman community-defined surveys; the exact query string was not retained. Result used: pointer to the roman-docs page and the STScI program pages. No row count.
```

## 752. 2026-12-12T00:20:32Z  `manual/web_fetch_roman_docs_surveys`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
Page read through the assistant's page-fetch tool: https://roman-docs.stsci.edu/roman-community-defined-surveys . Finding: no machine-readable footprints or coordinate boundaries on the page; the surveys are defined through APT programs 1400 (HLWAS), 1410 (HLTDS), 1420 (GBTDS), 1430 (GPS). Response not saved (tool returns a summary only).
```

## 753. 2026-12-12T00:20:32Z  `manual/web_fetch_program_info_1420`
- service: note
- status: 
- rows: n/a
- saved: (nothing saved)
- query / URL:
```
Page read through the assistant's page-fetch tool: https://www.stsci.edu/roman-program-info/program/?program=1420 . Finding: the APT file is at /roman-program-info/download/roman/apt/<program>/ ; the APT files of 1400, 1420, 1430 were then downloaded with qlog.http_get (logged separately, saved under queries/survey_apt/). Program 1410 (High-Latitude Time-Domain Survey) was not downloaded.
```

## 754. 2026-12-12T00:19:51Z  `audit/T2-SURVEY-1/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_centroid30.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 206.4389853, -62.9134959)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 206.4389853, -62.9134959, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 755. 2026-12-12T00:22:03Z  `audit/T2-SURVEY-1/simbad_centroid30`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_centroid30.csv
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 206.4389853, -62.9134959)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 206.4389853, -62.9134959, 0.008333)) = 1 ORDER BY sep_arcsec
```

## 756. 2026-12-12T00:22:11Z  `audit/T2-SURVEY-1/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_ident_starA.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5864667964577792896'
```

## 757. 2026-12-12T00:23:12Z  `audit/T2-SURVEY-1/HuntReffert2023_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 3
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HuntReffert2023_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 758. 2026-12-12T00:23:15Z  `audit/T2-SURVEY-1/HuntReffert2023_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HuntReffert2023_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 759. 2026-12-12T00:23:19Z  `audit/T2-SURVEY-1/HuntReffert2023_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HuntReffert2023_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 760. 2026-12-12T00:22:28Z  `other_fields/simbad_ident_theta1Ori_B`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_B.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364132049943680'
```

## 761. 2026-12-12T00:23:27Z  `audit/T2-SURVEY-1/HuntReffert2023_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HuntReffert2023_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 762. 2026-12-12T00:23:30Z  `audit/T2-SURVEY-1/HuntReffert2023_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HuntReffert2023_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F673%2FA114%2Fmembers&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 763. 2026-12-12T00:23:32Z  `audit/T2-SURVEY-1/GoepplPreibisch2022_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/GoepplPreibisch2022_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 764. 2026-12-12T00:23:36Z  `audit/T2-SURVEY-1/GoepplPreibisch2022_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/GoepplPreibisch2022_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 765. 2026-12-12T00:23:38Z  `audit/T2-SURVEY-1/GoepplPreibisch2022_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/GoepplPreibisch2022_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 766. 2026-12-12T00:23:45Z  `audit/T2-SURVEY-1/GoepplPreibisch2022_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/GoepplPreibisch2022_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 767. 2026-12-12T00:23:47Z  `audit/T2-SURVEY-1/GoepplPreibisch2022_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/GoepplPreibisch2022_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F660%2FA11&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 768. 2026-12-12T00:23:50Z  `audit/T2-SURVEY-1/Goeppl2025_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/Goeppl2025_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 769. 2026-12-12T00:23:52Z  `audit/T2-SURVEY-1/Goeppl2025_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/Goeppl2025_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 770. 2026-12-12T00:23:54Z  `audit/T2-SURVEY-1/Goeppl2025_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/Goeppl2025_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 771. 2026-12-12T00:23:56Z  `audit/T2-SURVEY-1/Goeppl2025_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/Goeppl2025_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 772. 2026-12-12T00:23:57Z  `audit/T2-SURVEY-1/Goeppl2025_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/Goeppl2025_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F695%2FA48&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 773. 2026-12-12T00:23:59Z  `audit/T2-SURVEY-1/ChandraGum31_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraGum31_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 774. 2026-12-12T00:24:00Z  `audit/T2-SURVEY-1/ChandraGum31_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraGum31_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 775. 2026-12-12T00:24:02Z  `audit/T2-SURVEY-1/ChandraGum31_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraGum31_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 776. 2026-12-12T00:24:04Z  `audit/T2-SURVEY-1/ChandraGum31_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraGum31_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 777. 2026-12-12T00:24:05Z  `audit/T2-SURVEY-1/ChandraGum31_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraGum31_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F564%2FA120&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 778. 2026-12-12T00:24:07Z  `audit/T2-SURVEY-1/ChandraNGC3293_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraNGC3293_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 779. 2026-12-12T00:24:09Z  `audit/T2-SURVEY-1/ChandraNGC3293_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraNGC3293_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 780. 2026-12-12T00:24:10Z  `audit/T2-SURVEY-1/ChandraNGC3293_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraNGC3293_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 781. 2026-12-12T00:24:12Z  `audit/T2-SURVEY-1/ChandraNGC3293_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraNGC3293_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 782. 2026-12-12T00:24:13Z  `audit/T2-SURVEY-1/ChandraNGC3293_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/ChandraNGC3293_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F605%2FA85&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 783. 2026-12-12T00:24:14Z  `audit/T2-SURVEY-1/VCNS_IRexcess_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_IRexcess_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 784. 2026-12-12T00:24:15Z  `audit/T2-SURVEY-1/VCNS_IRexcess_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_IRexcess_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 785. 2026-12-12T00:24:17Z  `audit/T2-SURVEY-1/VCNS_IRexcess_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_IRexcess_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 786. 2026-12-12T00:24:19Z  `audit/T2-SURVEY-1/VCNS_IRexcess_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_IRexcess_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 787. 2026-12-12T00:24:21Z  `audit/T2-SURVEY-1/VCNS_IRexcess_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_IRexcess_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F585%2FA49&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 788. 2026-12-12T00:24:22Z  `audit/T2-SURVEY-1/HerschelYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HerschelYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 789. 2026-12-12T00:24:25Z  `audit/T2-SURVEY-1/HerschelYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HerschelYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 790. 2026-12-12T00:23:28Z  `other_fields/simbad_ident_theta1Ori_C`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_C.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330718080'
```

## 791. 2026-12-12T00:24:27Z  `audit/T2-SURVEY-1/HerschelYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HerschelYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 792. 2026-12-12T00:24:30Z  `audit/T2-SURVEY-1/HerschelYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HerschelYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 793. 2026-12-12T00:24:32Z  `audit/T2-SURVEY-1/HerschelYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/HerschelYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F549%2FA67&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 794. 2026-12-12T00:24:36Z  `audit/T2-SURVEY-1/PanCarinaYSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/PanCarinaYSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 795. 2026-12-12T00:24:39Z  `audit/T2-SURVEY-1/PanCarinaYSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/PanCarinaYSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 796. 2026-12-12T00:24:43Z  `audit/T2-SURVEY-1/PanCarinaYSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/PanCarinaYSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 797. 2026-12-12T00:24:46Z  `audit/T2-SURVEY-1/PanCarinaYSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/PanCarinaYSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 798. 2026-12-12T00:24:49Z  `audit/T2-SURVEY-1/PanCarinaYSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/PanCarinaYSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F14&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 799. 2026-12-12T00:24:50Z  `audit/T2-SURVEY-1/VVVX_YSO_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VVVX_YSO_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 800. 2026-12-12T00:24:52Z  `audit/T2-SURVEY-1/VVVX_YSO_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VVVX_YSO_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 801. 2026-12-12T00:24:55Z  `audit/T2-SURVEY-1/VVVX_YSO_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VVVX_YSO_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 802. 2026-12-12T00:24:57Z  `audit/T2-SURVEY-1/VVVX_YSO_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VVVX_YSO_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 803. 2026-12-12T00:25:00Z  `audit/T2-SURVEY-1/VVVX_YSO_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VVVX_YSO_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FAJ%2F170%2F135&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 804. 2026-12-12T00:25:02Z  `audit/T2-SURVEY-1/CCCP_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/CCCP_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 805. 2026-12-12T00:25:10Z  `audit/T2-SURVEY-1/CCCP_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/CCCP_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 806. 2026-12-12T00:25:12Z  `audit/T2-SURVEY-1/CCCP_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/CCCP_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 807. 2026-12-12T00:25:15Z  `audit/T2-SURVEY-1/CCCP_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/CCCP_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 808. 2026-12-12T00:25:17Z  `audit/T2-SURVEY-1/CCCP_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/CCCP_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F194%2F2&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 809. 2026-12-12T00:25:20Z  `audit/T2-SURVEY-1/MYStIX_centroid30`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MYStIX_centroid30.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=206.438985+-62.913496&-c.rs=30.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 810. 2026-12-12T00:25:30Z  `audit/T2-SURVEY-1/MYStIX_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MYStIX_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 811. 2026-12-12T00:25:35Z  `audit/T2-SURVEY-1/MYStIX_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MYStIX_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 812. 2026-12-12T00:25:37Z  `audit/T2-SURVEY-1/MYStIX_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MYStIX_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 813. 2026-12-12T00:25:40Z  `audit/T2-SURVEY-1/MYStIX_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/MYStIX_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FApJS%2F209%2F32&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 814. 2026-12-12T00:25:41Z  `audit/T2-SURVEY-1/2MASS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/2MASS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 815. 2026-12-12T00:25:43Z  `audit/T2-SURVEY-1/2MASS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/2MASS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 816. 2026-12-12T00:25:44Z  `audit/T2-SURVEY-1/2MASS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/2MASS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 817. 2026-12-12T00:25:46Z  `audit/T2-SURVEY-1/2MASS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 1
- saved: work/trapezium/queries/audit/T2-SURVEY-1/2MASS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II%2F246&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 818. 2026-12-12T00:25:48Z  `audit/T2-SURVEY-1/VCNS_starA3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_starA3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=206.436866+-62.913665&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 819. 2026-12-12T00:25:50Z  `audit/T2-SURVEY-1/VCNS_starB3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_starB3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=206.441186+-62.913201&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 820. 2026-12-12T00:25:52Z  `audit/T2-SURVEY-1/VCNS_starC3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_starC3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=206.442141+-62.914848&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 821. 2026-12-12T00:25:53Z  `audit/T2-SURVEY-1/VCNS_starD3`
- service: vizier.idia.ac.za
- status: 200
- rows: 0
- saved: work/trapezium/queries/audit/T2-SURVEY-1/VCNS_starD3.tsv
- query / URL:
```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J%2FA%2BA%2F572%2FA116&-c=206.435748+-62.912270&-c.rs=3.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 822. 2026-12-12T00:24:29Z  `other_fields/simbad_ident_theta1Ori_D`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_D.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364063330465152'
```

## 823. 2026-12-12T00:26:20Z  `elbadry/first_row`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: n/a
- saved: work/trapezium/queries/elbadry/first_row.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-out.max=1&-out.all=1&-out.add=_RAJ2000%2C_DEJ2000
```

## 824. 2026-12-12T00:26:22Z  `elbadry/T2-SURVEY-1_centroid60`
- service: vizier.cfa.harvard.edu
- status: 200
- rows: 0
- saved: work/trapezium/queries/elbadry/T2-SURVEY-1_centroid60.tsv
- query / URL:
```
https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F506%2F2269&-c=206.438985+-62.913496&-c.rs=60.00&-out.max=unlimited&-out.all=1&-out.add=_r%2C_RAJ2000%2C_DEJ2000&-sort=_r&-c.eq=J2000
```

## 825. 2026-12-12T00:26:01Z  `other_fields/simbad_ident_theta1Ori_E`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_ident_theta1Ori_E.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 3017364127743288704'
```

## 826. 2026-12-12T00:26:52Z  `audit/T2-SURVEY-1/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_ident_starA.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5864667964577792896'
```

## 827. 2026-12-12T00:28:48Z  `audit/T2-SURVEY-1/simbad_ident_starA`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_ident_starA.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 5864667964577792896'
```

## 828. 2026-12-12T00:29:48Z  `audit/T2-SURVEY-1/simbad_starA3`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/audit/T2-SURVEY-1/simbad_starA3.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', 206.4368656, -62.9136649)) * 3600 AS sep_arcsec FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 206.4368656, -62.9136649, 0.000833)) = 1 ORDER BY sep_arcsec
```

## 829. 2026-12-12T00:31:16Z  `other_fields/simbad_cone16_theta1Ori`
- service: https://simbad.cfa.harvard.edu/simbad/sim-tap/sync
- status: 504  (FAILED)
- rows: n/a
- saved: work/trapezium/queries/other_fields/simbad_cone16_theta1Ori.csv.error
- query / URL:
```
SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', 83.8185, -5.3875, 0.0045)) = 1
```
