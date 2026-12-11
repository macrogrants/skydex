"""Assemble the draft Skydex entry for the program-1020 candidate C1020_T14 from body.md, plot_series.json and the fixed header below.
usage (from the project root): python skydex/c1020-t14/make_entry.py"""
import json, yaml
ID = 'roman-j092338-265538-transient'; D = 'skydex/c1020-t14/'
series = json.load(open(D + 'plot_series.json'))
front = dict(
    id=ID, name='Roman J092338.80+265538.6',
    short_description='Point of light on a faint galaxy that tripled in brightness in 8 days in Roman images; supernova candidate',
    claim='Rising source on a galaxy, a transient candidate: a stationary point source whose flux in a 0.2 arcsec aperture rose from 825 ± 15 to 2573 ± 15 nJy in F062 between 2026-10-24 and 2026-11-01 (gained flux AB 23.29 ± 0.01, detected in seven Roman WFI filters, on two detectors), 1.13 arcsec from the centre of SDSS J092338.83+265537.7 (photometric redshift 0.47 ± 0.08, no spectroscopic redshift); compact blue light was already present at the position on the first date; consistent with a supernova before maximum (absolute magnitude -18.4 at that redshift); one night after the rise, no spectrum.',
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_before', '2026-10-24 · F062, mean of 2 exposures (N up, E left)'), ('f062_after_a', '2026-11-01 · F062, detector WFI01, mean of 2 exposures'),
        ('f062_after_b', '2026-11-01 10:58 UT · F062, detector WFI10 (near its edge)'), ('f062_diff', 'F062 · 2026-11-01 minus 2026-10-24'),
        ('f158_before', '2026-10-24 · F158, mean of 2 exposures'), ('f158_diff', 'F158 · 2026-11-01 minus 2026-10-24')]],
        cutout_label='Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels and the area off the detector left out (white) · the candidate is at the centre, the galaxy centre 1.1" to the south-south-east', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=140.911679, dec_deg=26.927392, epoch_mjd=61345.49),
    identifiers=['Roman program 1020 transient candidate C1020_T14', 'ICRS 140.911679 +26.927392', 'on SDSS J092338.83+265537.7 (WISEA J092338.80+265537.4)'],
    summary_rows=[
        dict(label='flux gained', value='AB 23.29 ± 0.01 (F062)', dim='23.52 (F087), 23.81 (F106), 24.20 (F129), 24.64 (F158), 25.00 (F184), 25.50 (F213); 2026-11-01 minus 2026-10-24'),
        dict(label='rise', value='825 to 2573 nJy in F062 in 7.7 days', dim='factor 3.1 in a 0.2 arcsec aperture that includes galaxy light; present at both dates'),
        dict(label='detections', value='7 filters, 2 detectors, 3 detector positions', dim='gained flux at signal-to-noise 83 (F062) to 3.1 (F213); one night after the rise'),
        dict(label='motion', value='< 0.010 arcsec/h', dim='2 sigma, 21 exposures over 2.7 h; ecliptic latitude +11 deg, 84 deg from the Sun'),
        dict(label='host', value='SDSS J092338.83+265537.7, 1.13 arcsec from its centre', dim='photometric redshift 0.466 ± 0.094 (SDSS), 0.467 ± 0.075 (Legacy Surveys); no spectroscopic redshift; 6.6 kpc at 0.467'),
        dict(label='class', value='supernova candidate', dim='absolute magnitude -18.4 at redshift 0.467 (inferred); Type Ia before maximum fits best; type not determined')],
    viewer_data=dict(export_pill='Rising point source on a galaxy · seven Roman filters, two detectors · 2026-10-24 to 2026-11-01',
                     plot=dict(mode='spectrum', x_label='Filter pivot wavelength (micron)', y_label='Forced aperture flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per date, detector position and filter (the plotted points)'),
         ('forced_summary.csv', 'Forced photometry per date and filter: limits, direct and gained flux, per-position fluxes, aperture ratio'),
         ('forced_exposures.csv', 'Forced photometry per exposure with detector, pixel position, flags and centroid'),
         ('measure.txt', 'Time ranges, per-filter and per-position results, motion limit, ecliptic and Galactic coordinates'),
         ('motion.json', 'Motion fit'), ('pixels.txt', 'Pixels and flags around the position, exposure by exposure'), ('pixels.csv', 'Aperture sums on all, unflagged and flagged pixels'),
         ('neighbours.txt', 'Pipeline catalogue rows at and around the position'),
         ('mirror.txt', 'Galaxy light at three other points at the same distance from the galaxy centre'), ('mirror.csv', 'The same, per exposure'),
         ('sso_rates.txt', 'Rates a Solar System object would show at this position and time; solar colours'),
         ('interp.txt', 'Blackbody fit, absolute magnitudes at the photometric redshift, supernova-template check'),
         ('sn_grid_Ia.csv', 'Supernova-template grid behind interp.txt, Type Ia'), ('sn_grid_II.csv', 'The same, Type II'),
         ('sn_grid_IIn.csv', 'The same, Type IIn'), ('sn_grid_SE.csv', 'The same, stripped-envelope types'),
         ('host.json', 'NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)'),
         ('host2.json', 'SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls'),
         ('xmatch.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls'),
         ('ztf_alerce.json', 'ALeRCE cone searches for ZTF alert objects with a control, and the record of ZTF22acahksl'),
         ('archive_summary.csv', 'Which public archives cover the position, with control results'), ('archive_coverage_irsa_images.csv', 'Every archive row found: IRSA image search'),
         ('archive_coverage_ztf_a.csv', 'Every archive row found: ZTF public exposures, first half'), ('archive_coverage_ztf_b.csv', 'The same, second half'), ('archive_coverage_other.csv', 'Every archive row found: all other archives'),
         ('spec_coverage.csv', 'Roman prism and grism exposures containing the position (none)'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex index check'),
         ('cutflow_T_c1020.csv', 'Real versus scrambled-epoch and same-night control counts at each cut, program 1020'),
         ('amend_counts_c1020.csv', 'Counts after the dated amendments'), ('cat_candidates_c1020.csv', 'Catalogue-level candidate list of the field (22 positions)'),
         ('CUTS_v2_2026-12-11.txt', 'Cuts frozen before unblinding, with dated amendments'), ('CUTS_v2_2026-12-11.json', 'The same cuts as read by the code'),
         ('run_c1020_t14.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'),
         ('t2lib.py', 'Shared helpers'), ('fields2.py', 'Field definitions'), ('calio.py', 'Range reads of calibrated images'), ('s3util.py', 'Public bucket access'),
         ('03_fetch_catalogs.py', 'Download per-exposure catalogues'), ('04b_gaia.py', 'Gaia stars for vetoes'), ('05_search.py', 'Appear/disappear and flux-change selection with controls'),
         ('07_post.py', 'Frozen cuts and cut flow'), ('07b_amend.py', 'Dated amendments'), ('10_list.py', 'Candidate list'),
         ('cls_cover.py', 'Exposures covering a position'), ('cls_lightcurve.py', 'Forced photometry on calibrated images'), ('cls_measure.py', 'Aperture measurement and calibration'),
         ('c1020_measure.py', 'Per-date, per-position results and motion'), ('c1020_pixels.py', 'Pixel and flag check'), ('c1020_neighbours.py', 'Neighbourhood'), ('c1020_mirror.py', 'Galaxy light at symmetric points'),
         ('c1020_host.py', 'Host and extinction queries'), ('c1020_host2.py', 'Redshift catalogues through endpoints that answered'), ('c1020_sso.py', 'Solar System rates and solar colours'),
         ('c1020_ztf.py', 'ZTF alert objects from ALeRCE'), ('c1020_xm_trim.py', 'Shortens the cross-match output for attachment'),
         ('c1020_interp.py', 'Blackbody and template checks'), ('cls_fit.py', 'Template classes and luminosity ranges used by c1020_interp.py'), ('c1020_assets.py', 'Cutouts for this page'),
         ('12_crossmatch.py', 'Catalogue cross-matches'), ('spec_coverage.py', 'Dispersed-exposure coverage'),
         ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('coverage.py', 'Archive coverage check')]
front['reproduce'] = dict(command='sh %srun_c1020_t14.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1020 (CAR-168: Backgrounds), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24 and 2026-11-01, public bucket s3://stpubdata/roman/public/1020/ (anonymous HTTPS), as listed on 2026-12-11. Catalogue and archive queries as logged in the files above.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1020 'CAR-168: Backgrounds' (PI Thomas Barclay, as listed by MAST); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1020', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Transient Name Server, checked through the Fink mirror (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec; nearest AT 2024aash at 933 arcsec. The Transient Name Server itself refuses scripted requests and was not queried',
    'SIMBAD (30 arcsec): none. NED (15 arcsec): the galaxy WISEA J092338.80+265537.4 at 1.04 arcsec (no redshift) and WISEA J092338.33+265545.3 at 9.3 arcsec; no transient or variable. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): the galaxy, J092338.83+265537.6 (W1 16.76, W2 16.40)',
    'Legacy Surveys DR10 (5 arcsec): the galaxy at 1.14 arcsec (r 20.30) and a point source at 5.0 arcsec (r 23.1). SDSS DR16 (10 arcsec): the galaxy at 1.02 arcsec and a second galaxy at 9.1 arcsec. Pan-STARRS DR2 stack catalogue (5 arcsec): the galaxy at 1.12 arcsec. Euclid Q1/DR1 merged catalogue (5 arcsec): none',
    'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF alerts: Fink none within 5 arcsec; ALeRCE lists ZTF22acahksl at 1.7 arcsec, a single r-band alert of 20.1 ± 0.2 mag on 2022-12-22 with real-bogus scores 0.38 and 0.004 and no other detection (see Left out); nothing in 2026',
    'X-ray: Chandra Source Catalog 2 and HEASARC: none',
    "Solar System: JPL SB-ident from Roman's own position (Horizons -211) at 2026-11-01 11:40 UT: 18 known objects in a 0.5 deg box, nearest 114962 (2003 QM61) at 120 arcsec, moving 48 arcsec/h; by linear extrapolation it passed about 36 arcsec from the position at 09:26 UT, before the exposures began. Geocentric lists for 11:45 UT (parallax to Roman not applied): JPL SB-ident nearest (2014 SP244) at 235 arcsec; SkyBoT (1 deg) nearest 2014 SP244 at 236 arcsec; MPChecker (30 arcmin, V < 26) nearest 2014 SP244 at 237 arcsec. MPC isolated tracklets within 0.6 deg and 3 days: 0. The source is stationary over 2.7 hours",
    'Other Roman programs: MAST lists Roman sky images at this position only from program 1020 (2026-10-24 and 2026-11-01)',
    'Skydex position index (commit f3d0033, 444 findings): no entry within 30 arcsec. Within 20 arcmin: roman-1020-kbo-candidates (nearest listed position 127 arcsec), roman-eight-distant-mover-candidates (261 arcsec), roman-wfi-transients-hendrik (nearest 455 arcsec; its candidate H-C at 140.686920 +27.093573 is 15.6 arcmin away) and roman-wfi-lens-candidates-hendrik (953 arcsec); none is this source',
    'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, on two runs); ANTARES (HTTP 500); XMM archive (down); eROSITA-DE DR1 (connection failed); SMOKA (connection failed); NOIRLab catalogue service (down); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); the ZTF images of 2022-12-22; pre-event Legacy Surveys, Pan-STARRS, SDSS, GALEX, ZTF and SPHEREx images (not inspected)'],
    result='The galaxy is catalogued; no transient, variable or alert of 2026 is catalogued at this position. One ZTF alert of 2022, probably spurious, lies 1.7 arcsec away. Queries were validated on known objects; the Transient Name Server check is indirect.')
front['reported_to'] = 'not yet'
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
