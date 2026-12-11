"""Assemble the draft Skydex entry for the program-1089 candidate G1089_T01 from body.md, plot_series.json and the fixed header below.
usage (from the project root): python skydex/n1433t1/make_entry.py"""
import json, yaml
ID = 'roman-j034215-471306-transient'; D = 'skydex/n1433t1/'
series = json.load(open(D + 'plot_series.json'))
front = dict(
    id=ID, name='Roman J034215.88-471306.2',
    short_description='New point of light in the disk of galaxy NGC 1433, seen by Roman on one night, absent 11 days before; nova candidate',
    claim='Candidate transient in NGC 1433: a stationary point source at AB 24.1 (F062, F087, F106) falling to 24.8 in F184, detected in seven Roman WFI filters on 2026-11-16/17, on two detectors, absent on 2026-11-05 (AB > 26.7 in F062), 147 arcsec from the nucleus; consistent with a classical nova near maximum (absolute magnitude -5.4 to -6.9 for 8 to 15 Mpc), a background supernova not excluded; one night only, no spectrum.',
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_before', '2026-11-05 · F062, mean of 6 exposures (N up, E left)'), ('f062_after_wfi02', '2026-11-17 00:07 UT · F062, detector WFI02'),
        ('f062_after_wfi05', '2026-11-17 00:06 UT · F062, detector WFI05'), ('f106_before', '2026-11-05 · F106, mean of 18 exposures'),
        ('f106_after_wfi02', '2026-11-17 · F106, detector WFI02'), ('f087_after_wfi05', '2026-11-16 · F087, detector WFI05')]],
        cutout_label='Roman WFI · one linear stretch per filter · flagged pixels left out · the clump to the north-west and the faint red points belong to the field of NGC 1433', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=55.566163, dec_deg=-47.218395, epoch_mjd=61361.0),
    identifiers=['Roman program 1089 transient candidate G1089_T01', 'ICRS 55.566163 -47.218395'],
    summary_rows=[
        dict(label='brightness', value='AB 24.09 ± 0.05 (F062, flux gained)', dim='24.06 (F087), 24.15 (F106), 24.33 (F129), 24.68 (F158), 24.78 (F184), 24.73 (F213)'),
        dict(label='before', value='AB > 26.7 (F062) on 2026-11-05', dim='3 sigma; 26.3, 26.6, 25.9, 25.6, 25.3, 25.1 in the redder filters; two passes'),
        dict(label='detections', value='7 filters, 2 detectors, 2.7 h', dim='signal-to-noise 33 (F062) to 2.6 (F213); one night'),
        dict(label='motion', value='< 0.017 arcsec/h', dim='2 sigma, 27 exposures over 1.3 h; ecliptic latitude -64 deg'),
        dict(label='location', value='147 arcsec from the nucleus of NGC 1433', dim='inside the optical disk; z = 0.00359; 8 to 15 Mpc in SIMBAD'),
        dict(label='class', value='nova candidate', dim='absolute magnitude -5.4 to -6.9 if in NGC 1433 (inferred); background supernova not excluded')],
    viewer_data=dict(export_pill='New source in seven Roman filters on 2026-11-16/17 · absent 11 days earlier',
                     plot=dict(mode='spectrum', x_label='Filter pivot wavelength (micron)', y_label='Forced aperture flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per pass or detector and filter (the plotted points)'),
         ('forced_summary.csv', 'Forced photometry per date and filter: limits, direct and gained flux, per-detector fluxes, aperture ratio'),
         ('forced_exposures.csv', 'Forced photometry per exposure with detector, pixel position, flags and centroid'),
         ('measure.txt', 'Time ranges, per-filter and per-detector results, motion limit, ecliptic and Galactic coordinates'),
         ('neighbours.txt', 'Catalogue neighbourhood and point-source comparison'),
         ('catalogue_rows_1arcsec.txt', 'Pipeline catalogue rows within 1 arcsec, per date and filter'),
         ('interp.txt', 'Blackbody fit, absolute magnitudes, supernova-template check'), ('sn_grid_Ia.csv', 'Supernova-template grid behind interp.txt, Type Ia'), ('sn_grid_II.csv', 'The same, Type II'), ('sn_grid_IIn.csv', 'The same, Type IIn'), ('sn_grid_SE.csv', 'The same, stripped-envelope types'),
         ('host.json', 'NED, SIMBAD and dust-service queries for NGC 1433 and the position'),
         ('xmatch.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls'),
         ('archive_summary.csv', 'Which public archives cover the position, with control results'), ('archive_coverage_irsa_images_a.csv', 'Every archive row found: IRSA image search, first half'), ('archive_coverage_irsa_images_b.csv', 'The same, second half'), ('archive_coverage_other.csv', 'Every archive row found: all other archives'),
         ('spec_coverage.csv', 'Roman prism exposures containing the position'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex index check'),
         ('cutflow_T_gap1089.csv', 'Real versus scrambled-epoch and same-night control counts at each cut, program 1089'),
         ('amend_counts_gap1089.csv', 'Counts after the dated amendments'), ('cat_candidates_gap1089.csv', 'Catalogue-level candidate list of the field'),
         ('CUTS_v2_2026-12-11.txt', 'Cuts frozen before unblinding, with dated amendments'), ('CUTS_v2_2026-12-11.json', 'The same cuts as read by the code'),
         ('run_n1433t1.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'),
         ('t2lib.py', 'Shared helpers'), ('fields2.py', 'Field definitions'), ('calio.py', 'Range reads of calibrated images'), ('s3util.py', 'Public bucket access'),
         ('03_fetch_catalogs.py', 'Download per-exposure catalogues'), ('04b_gaia.py', 'Gaia stars for vetoes'), ('05_search.py', 'Appear/disappear and flux-change selection with controls'),
         ('07_post.py', 'Frozen cuts and cut flow'), ('07b_amend.py', 'Dated amendments'), ('10_list.py', 'Candidate list'), ('09_cand_rows.py', 'Catalogue rows at a position'),
         ('cls_cover.py', 'Exposures covering a position'), ('cls_lightcurve.py', 'Forced photometry on calibrated images'), ('cls_measure.py', 'Aperture measurement and calibration'),
         ('n1433_host.py', 'Host and extinction queries'), ('n1433_measure.py', 'Per-date, per-detector results and motion'), ('n1433_neighbours.py', 'Neighbourhood'),
         ('n1433_interp.py', 'Blackbody and template checks'), ('cls_fit.py', 'Template classes and luminosity ranges used by n1433_interp.py'), ('n1433_assets.py', 'Cutouts for this page'),
         ('12_crossmatch.py', 'Catalogue cross-matches'), ('spec_coverage.py', 'Dispersed-exposure coverage'),
         ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('coverage.py', 'Archive coverage check')]
front['reproduce'] = dict(command='sh %srun_n1433t1.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1089 (CAR-922: Gap Filling Opportunities 1), L2 calibrated images and L4 per-exposure catalogues of 2026-11-05 and 2026-11-16/17, public bucket s3://stpubdata/roman/public/1089/ (anonymous HTTPS), as listed on 2026-12-11. Catalogue and archive queries as logged in the files above.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1089 'CAR-922: Gap Filling Opportunities 1' (PI Christina Hedges, as listed by MAST); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1089 (field containing NGC 1433)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Transient Name Server, through the public copy held by the Fink broker (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec; nearest SN 2026ahvu (Type Ia, ATLAS26ncp, 2026-11-02) at 210 arcsec in the same galaxy. The Transient Name Server itself refuses scripted requests and was not queried',
    'SIMBAD (30 arcsec): none. NED: 18 infrared sources within 30 arcsec, nearest WISEA J034215.62-471303.8 at 3.5 arcsec (the clump to the north-west), none at the position. Gaia DR3 (5 arcsec): none. CatWISE (5 arcsec): none',
    'Legacy Surveys DR10 (5 arcsec): one source 3.2 arcsec away (r 20.5, the same clump). Euclid Q1/DR1 merged catalogue (5 arcsec): none',
    'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF and Pan-STARRS do not observe this declination',
    'X-ray: Chandra Source Catalog 2 (30 arcsec): none; eROSITA-DE DR1: nearest source 59 arcsec away',
    'Solar System: JPL SB-ident from Roman\'s own position at 2026-11-16 23:30 UT, 0 known objects within 0.25 deg; MPChecker (geocentric, 30 arcmin, V < 26): 0; MPC isolated tracklets within 0.6 deg and 3 days: 0; SkyBoT (1 deg): 0; the source is stationary over 1.3 hours in any case',
    'Other Roman programs: MAST lists Roman data at this position only from program 1089 (264 products, 2026-11-05 to 2026-11-17)',
    'Skydex position index (commit 0955318, 433 findings): no entry within 30 arcsec; roman-wfi-transients-hendrik examined program 1089 and lists five rejected detections in this field, the nearest 97 arcsec away; none is this source',
    'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, twice); ANTARES (HTTP 500); XMM archive (down); NOIRLab catalogue service (down); Lasair and Rubin Science Platform (accounts needed); pre-event Euclid, Legacy Surveys, VISTA and JWST MIRI images (not inspected); proprietary DECam and Gemini images of 2026-11; the Roman prism exposures'],
    result='No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.')
front['reported_to'] = 'not yet'
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
