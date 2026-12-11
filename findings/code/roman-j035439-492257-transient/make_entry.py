"""Assemble the Skydex entry for T03 from body.md, plot_series.json and the fixed header below.
usage (from the project root): python skydex/t03/make_entry.py"""
import json, yaml
ID = 'roman-j035439-492257-transient'
series = json.load(open('skydex/t03/plot_series.json'))
front = dict(
    id=ID, name='Roman J035439.20-492257.4',
    short_description='New point of light beside a distant galaxy, seen by Roman in six filters on one night and absent 12 days before',
    claim='Candidate extragalactic transient: a stationary point source at AB 25.7 to 26.7 in six Roman WFI filters on 2026-10-11, on two detectors 3.3 hours apart, absent on 2026-09-29 (AB > 27.6) and in Euclid images from 2024-2025, 1.3 arcsec from a galaxy with photometric redshift about 1.1; one night only, class unknown.',
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f106_before', '2026-09-29 · F106, mean of 4 exposures (N up, E left)'), ('f106_after_wfi01', '2026-10-11 18:00 UT · F106, detector WFI01'),
        ('f106_after_wfi10', '2026-10-11 21:16 UT · F106, detector WFI10'), ('f129_before', '2026-09-29 · F129'),
        ('f129_after_wfi01', '2026-10-11 · F129, detector WFI01'), ('f087_after_wfi10', '2026-10-11 · F087, detector WFI10')]],
        cutout_label='Roman WFI · one linear stretch per filter · the galaxy to the south-west is the likely host', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=58.66332, dec_deg=-49.38262, epoch_mjd=61324.85),
    identifiers=['Roman program 1062 transient candidate T03', 'ICRS 58.66332 -49.38262'],
    summary_rows=[
        dict(label='brightness', value='AB 25.70 ± 0.04 (F106)', dim='26.72 (F062), 25.83 (F087), 25.76 (F129), 25.97 (F158), 26.12 (F184)'),
        dict(label='before', value='AB > 27.6 to 28.1 on 2026-09-29', dim='3 sigma, all six filters; Euclid 2024-2025: no source'),
        dict(label='detections', value='6 filters, 2 detectors, 3.3 h apart', dim='signal-to-noise 8 to 25 per filter; one night'),
        dict(label='motion', value='< 0.006 arcsec/h', dim='2 sigma, between the two visits'),
        dict(label='likely host', value='galaxy 1.31 arcsec away', dim='photometric redshift 1.0 to 1.2; no spectroscopic redshift'),
        dict(label='class', value='unknown', dim='absolute magnitude about -17.9 if z = 1.1 (inferred)')],
    viewer_data=dict(export_pill='New source in six Roman filters on 2026-10-11 · absent 12 days earlier',
                     plot=dict(mode='spectrum', x_label='Filter pivot wavelength (micron)', y_label='Forced aperture flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per visit and filter (the plotted points)'),
         ('forced_summary.csv', 'Forced photometry per date and filter with limits'),
         ('forced_exposures.csv', 'Forced photometry per exposure'),
         ('measure_T03.txt', 'Motion limit, neighbours and host measurements, nearby Gaia stars'),
         ('shape_T03.csv', 'Aperture ratios and point-source checks'),
         ('counts_summary.csv', 'Real versus scrambled-epoch and same-epoch control counts at each selection stage'),
         ('am3_real.csv', 'Forced-photometry confirmation of the 10 real candidates'),
         ('am3_control.csv', 'The same confirmation on 8 control candidates'),
         ('CUTS_preregistered.txt', 'Cuts written before the search, with dated amendments'),
         ('xmatch_T03.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys and Solar System cross-matches'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'),
         ('t03_image_photometry.csv', 'Euclid host photometry and limits at the position'),
         ('t03_decam_forced_photometry.csv', 'Limits from public DECam exposures after the event'),
         ('nsc_dr2_near_position.csv', 'NOIRLab Source Catalog DR2 entries within 10 arcsec'),
         ('t03_lsst_alert_nights.csv', 'Rubin alert coverage near the position'),
         ('archive_summary_T03.csv', 'Which public archives cover the position, with control results'),
         ('run_t03.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'),
         ('tlib.py', 'Shared helpers'), ('fields.py', 'Field and epoch definitions'), ('s3util.py', 'Public bucket access'),
         ('01_fetch_catalogs.py', 'Download per-exposure catalogues'), ('03_select.py', 'Appear/disappear selection'), ('04_gaia.py', 'Gaia stars for vetoes'),
         ('05_veto_summary.py', 'Vetoes and real-versus-control counts'), ('05b_make_cands.py', 'Candidate lists'), ('06_forced.py', 'Forced photometry on calibrated images'),
         ('08_forced_summary.py', 'Forced-photometry confirmation'), ('07_crossmatch.py', 'Catalogue cross-matches'), ('16_t03_measurements.py', 'Motion, neighbours, host'),
         ('14_shape_checks.py', 'Point-source checks'), ('27_skycell_coverage.py', 'Coverage by other Roman programs'), ('50_skydex_t03_assets.py', 'Cutouts and plot for this page'),
         ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('followup_t03.py', 'Archive image photometry at the position')]
front['reproduce'] = dict(command='sh %srun_t03.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1062 (CAR-915: Early Demonstration of HLTDS observation strategy and performance), L2 calibrated images and L4 per-exposure catalogues of 2026-09-29 and 2026-10-11, public bucket s3://stpubdata/roman/public/1062/ (anonymous HTTPS), as listed on 2026-12-11. Euclid Q1/DR1 images and catalogues (IRSA); DECam public exposures (NOIRLab).')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062 'CAR-915: Early Demonstration of HLTDS observation strategy and performance' (PI Rebekah Hounsell); data processed and served by the Roman Science Operations Center at STScI (MAST). Pre-event images: Euclid (ESA), via IRSA.",
                       measured_by='@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products', found_by='@pmcao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1062 (HLTDS demonstration field)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Transient Name Server, through the public copy held by the Fink broker (28,369 objects of 2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec; nearest AT 2026amqv at 374 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'SIMBAD (5 arcsec): none. NED: 7 WISE sources within 30 arcsec, nearest 10.5 arcsec, none at the position. Gaia DR3: none',
    'Legacy Surveys DR10 and DES DR2: only the host galaxy, 1.37 arcsec away. CatWISE: nearest source 4.3 arcsec',
    'Rubin alerts (ALeRCE, Fink): none within 5 arcsec; no alert coverage near the event date, alerts resume 2026-10-30',
    'ZTF: does not observe this declination (the ALeRCE query run by the Skydex checker returns nothing within 15 arcsec, as expected)',
    'NOIRLab Source Catalog DR2 (6 arcsec): three single-exposure entries from 2013-12-13 and 2014-01-23 at 1.0, 2.9 and 5.7 arcsec (r 22.9, g 22.5, z 22.6), each 0.24 to 0.31 arcsec wide; none of 1,175 repeatedly detected sources within 4.8 arcmin is narrower than 0.5 arcsec, so they are read as detector artefacts or cosmic rays, not sources',
    'X-ray (HEASARC pointings, Chandra CSC, 4XMM, eROSITA-DE DR1, 2RXS): no source',
    'Solar System: JPL SB-ident (geocentric) nearest known object 1883 arcsec away; the source is stationary over 3.3 hours in any case',
    'Other Roman programs: a sky-cell search of all 53 programs finds no coverage of the position other than program 1062 on these two dates',
    'Skydex position index (commit af56481, 385 findings): no entry within 10 arcmin; roman-wfi-transients-hendrik searched the same program and does not list this source',
    'NOT CHECKED: proprietary DECam and VST images after the event; the Roman prism exposures; ASKAP radio images (login required)'],
    result='No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.')
front['reported_to'] = 'not yet'
open('skydex/t03/%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open('skydex/t03/body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
