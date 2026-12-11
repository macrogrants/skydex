"""Assemble the draft Skydex entry for the program-1020 candidate C1020_T16 from body.md, plot_series.json and the fixed header below.
usage (from the project root): python skydex/c1020-t16/make_entry.py"""
import json, yaml
ID = 'roman-j092348-265845-transient'; D = 'skydex/c1020-t16/'
series = json.load(open(D + 'plot_series.json'))
front = dict(
    id=ID, name='Roman J092348.47+265845.5',
    short_description='New faint point of light beside a small galaxy, seen by Roman on one night, not detected 8 days before; class unknown',
    claim='Candidate transient: a stationary point source at AB 25.53 ± 0.07 (F062) and 25.80 ± 0.10 (F087), detected in Roman WFI images of 2026-11-01 at two detector positions (signal-to-noise 14 at each, four filters combined), not detected on 2026-10-24 (33 ± 14 nJy in F062, AB > 26.7), 0.87 arcsec from a compact galaxy of unknown redshift; two exposures per filter, one night, no spectrum, class not determined.',
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_before', '2026-10-24 · F062, mean of 2 exposures (N up, E left)'), ('f062_after_a', '2026-11-01 10:52 UT · F062, first pointing (pixel x 2023)'),
        ('f062_after_b', '2026-11-01 10:58 UT · F062, second pointing (pixel x 166)'), ('f062_diff', 'F062 · 2026-11-01 minus 2026-10-24'),
        ('f087_after_b', '2026-11-01 13:03 UT · F087, second pointing'), ('f087_diff', 'F087 · 2026-11-01 minus 2026-10-24')]],
        cutout_label='Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre, the compact galaxy 0.87" to its east (left)', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=140.951956, dec_deg=26.979311, epoch_mjd=61345.49),
    identifiers=['Roman program 1020 transient candidate C1020_T16', 'ICRS 140.951956 +26.979311'],
    summary_rows=[
        dict(label='brightness', value='AB 25.53 ± 0.07 (F062)', dim='25.80 ± 0.10 (F087), 26.24 ± 0.17 (F129), 26.49 ± 0.21 (F106); 3.3 sigma or less in F158, F184, F213'),
        dict(label='before', value='AB > 26.7 (F062) on 2026-10-24', dim='measured 33 ± 14 nJy; bound = measured flux + 3 sigma; 27.0 (F087), 26.7 (F106), 26.7 (F129)'),
        dict(label='detections', value='2 detector positions, one night', dim='signal-to-noise 14 at each (F062, F087, F106, F129 combined); two exposures per filter'),
        dict(label='motion', value='< 0.022 arcsec/h', dim='2 sigma, 5 exposures over 2.2 h; ecliptic latitude +11 deg, 84 deg from the Sun'),
        dict(label='location', value='0.87 arcsec from a compact galaxy', dim='redshift unknown; Galactic latitude +44 deg'),
        dict(label='class', value='not determined', dim='blue; a supernova luminosity if at redshift 0.3 to 1 (inferred)')],
    viewer_data=dict(export_pill='New source at two detector positions on 2026-11-01 · not detected 7.7 days earlier',
                     plot=dict(mode='spectrum', x_label='Filter pivot wavelength (micron)', y_label='Forced aperture flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per date, pointing and filter (the plotted points)'),
         ('forced_summary.csv', 'Forced photometry per date and filter: limits, direct and gained flux, per-pointing fluxes, aperture ratio'),
         ('forced_exposures.csv', 'Forced photometry per exposure with detector, pixel position, flags and centroid'),
         ('measure.txt', 'Time ranges, per-filter and per-pointing results, motion limit, ecliptic and Galactic coordinates'),
         ('motion.json', 'Motion fit'), ('pixels.txt', 'Pixels and flags around the position, exposure by exposure'), ('pixels.csv', 'Aperture sums on all, unflagged and flagged pixels'),
         ('neighbours.txt', 'Pipeline catalogue rows at and around the position'),
         ('sso_rates.txt', 'Rates a Solar System object would show at this position and time; solar colours'),
         ('interp.txt', 'Blackbody fit, absolute magnitudes at assumed redshifts, supernova-template check'),
         ('sn_grid_Ia.csv', 'Supernova-template grid behind interp.txt, Type Ia'), ('sn_grid_II_a.csv', 'The same, Type II, first half'), ('sn_grid_II_b.csv', 'Type II, second half'),
         ('sn_grid_IIn.csv', 'The same, Type IIn'), ('sn_grid_SE_a.csv', 'The same, stripped-envelope types, first half'), ('sn_grid_SE_b.csv', 'Stripped-envelope types, second half'),
         ('host.json', 'NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)'),
         ('host2.json', 'SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls'),
         ('xmatch.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls'),
         ('ztf_alerce.json', 'ALeRCE cone searches for ZTF alert objects, with a control'),
         ('archive_summary.csv', 'Which public archives cover the position, with control results'), ('archive_coverage_irsa_images.csv', 'Every archive row found: IRSA image search'),
         ('archive_coverage_ztf_a.csv', 'Every archive row found: ZTF public exposures, first half'), ('archive_coverage_ztf_b.csv', 'The same, second half'), ('archive_coverage_other.csv', 'Every archive row found: all other archives'),
         ('spec_coverage.csv', 'Roman prism and grism exposures containing the position (none)'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex index check'),
         ('cutflow_T_c1020.csv', 'Real versus scrambled-epoch and same-night control counts at each cut, program 1020'),
         ('amend_counts_c1020.csv', 'Counts after the dated amendments'), ('cat_candidates_c1020.csv', 'Catalogue-level candidate list of the field (22 positions)'),
         ('CUTS_v2_2026-12-11.txt', 'Cuts frozen before unblinding, with dated amendments'), ('CUTS_v2_2026-12-11.json', 'The same cuts as read by the code'),
         ('run_c1020_t16.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'),
         ('t2lib.py', 'Shared helpers'), ('fields2.py', 'Field definitions'), ('calio.py', 'Range reads of calibrated images'), ('s3util.py', 'Public bucket access'),
         ('03_fetch_catalogs.py', 'Download per-exposure catalogues'), ('04b_gaia.py', 'Gaia stars for vetoes'), ('05_search.py', 'Appear/disappear and flux-change selection with controls'),
         ('07_post.py', 'Frozen cuts and cut flow'), ('07b_amend.py', 'Dated amendments'), ('10_list.py', 'Candidate list'),
         ('cls_cover.py', 'Exposures covering a position'), ('cls_lightcurve.py', 'Forced photometry on calibrated images'), ('cls_measure.py', 'Aperture measurement and calibration'),
         ('c1020_measure.py', 'Per-date, per-pointing results and motion'), ('c1020_pixels.py', 'Pixel and flag check'), ('c1020_neighbours.py', 'Neighbourhood'),
         ('c1020_host.py', 'Host and extinction queries'), ('c1020_host2.py', 'Redshift catalogues through endpoints that answered'), ('c1020_sso.py', 'Solar System rates and solar colours'),
         ('c1020_ztf.py', 'ZTF alert objects from ALeRCE'), ('c1020_xm_trim.py', 'Shortens the cross-match output for attachment'),
         ('c1020_interp.py', 'Blackbody and template checks'), ('cls_fit.py', 'Template classes and luminosity ranges used by c1020_interp.py'), ('c1020_assets.py', 'Cutouts for this page'),
         ('12_crossmatch.py', 'Catalogue cross-matches'), ('spec_coverage.py', 'Dispersed-exposure coverage'),
         ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('coverage.py', 'Archive coverage check')]
front['reproduce'] = dict(command='sh %srun_c1020_t16.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1020 (CAR-168: Backgrounds), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24 and 2026-11-01, public bucket s3://stpubdata/roman/public/1020/ (anonymous HTTPS), as listed on 2026-12-11. Catalogue and archive queries as logged in the files above.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1020 'CAR-168: Backgrounds' (PI Thomas Barclay, as listed by MAST); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1020', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Transient Name Server, checked through the Fink mirror (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec; nearest AT 2024aash at 1160 arcsec. The Transient Name Server itself refuses scripted requests and was not queried',
    'SIMBAD (30 arcsec): none. NED (15 arcsec): none at the position; nearest SDSS J092348.03+265854.7 at 10.9 arcsec. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none',
    'Legacy Surveys DR10 (5 arcsec): one source 0.99 arcsec away (r 25.1, the compact galaxy to the east). SDSS DR16 (10 arcsec): none. Legacy Surveys DR8 photometric redshifts (Duncan 2022; 10 arcsec): none. Pan-STARRS DR2 stack catalogue (5 arcsec): none. Euclid Q1/DR1 merged catalogue (5 arcsec): none',
    'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF alerts (ALeRCE, Fink): none within 5 arcsec; nearest ALeRCE object ZTF26aaldzug at 11.7 arcsec, a single alert on 2026-03-14',
    'X-ray: Chandra Source Catalog 2 and HEASARC: none',
    "Solar System: JPL SB-ident from Roman's own position (Horizons -211) at 2026-11-01 11:45 UT: 19 known objects in a 0.5 deg box, nearest 114962 (2003 QM61) at 242 arcsec, moving 48 arcsec/h. Geocentric lists for the same time (parallax to Roman not applied): JPL SB-ident nearest (2023 FW53) at 351 arcsec; SkyBoT (1 deg) nearest 2017 FJ123 at 412 arcsec; MPChecker (30 arcmin, V < 26) nearest 2017 FJ123 at 413 arcsec. MPC isolated tracklets within 0.6 deg and 3 days: 0. The source is stationary over 2.2 hours",
    'Other Roman programs: MAST lists Roman sky images at this position only from program 1020 (2026-10-24 and 2026-11-01)',
    'Skydex position index (commit f3d0033, 444 findings): no entry within 30 arcsec. Within 20 arcmin: roman-1020-kbo-candidates (nearest listed position 152 arcsec), roman-eight-distant-mover-candidates (324 arcsec), roman-wfi-transients-hendrik (nearest 415 arcsec; its candidate H-C at 140.686920 +27.093573 is 15.7 arcmin away) and roman-wfi-lens-candidates-hendrik (1001 arcsec); none is this source',
    'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, on two runs); ANTARES (HTTP 500); XMM archive (down); eROSITA-DE DR1 (connection failed); SMOKA (connection failed); NOIRLab catalogue service (down); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); pre-event Legacy Surveys, Pan-STARRS, SDSS, GALEX, ZTF and SPHEREx images (not inspected)'],
    result='No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.')
front['reported_to'] = 'not yet'
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
