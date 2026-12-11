"""Assemble the Skydex entry for S00200 from body.md, plot_series.json and the fixed header below.
usage (from the project root): python skydex/s00200/make_entry.py"""
import json, yaml
ID = 'roman-j174700-285411-microlensing-candidate'
j = json.load(open('skydex/s00200/plot_series.json'))
def conv(rows):   # magnitude difference -> flux ratio relative to the 2026-09-29/30 level
    return [[round(r[0], 4), round(float(10 ** (-0.4 * r[1])), 4)] + ([round(float(10 ** (-0.4 * r[1]) * 0.921 * r[2]), 4)] if len(r) > 2 else []) for r in rows]
col = {'F146': '#0f766e', 'F213': '#b91c1c', 'F184 (tied)': '#d97706'}
lab = {'F146': 'F146 (2 nights)', 'F213': 'F213 (4 nights)', 'F184 (tied)': 'F184 (2 nights; tied to F213 on Oct 8)'}
series = [dict(label=lab[s['name']], color=col[s['name']], style='points', points=conv(s['rows'])) for s in j['series']]
series.append(dict(label='Illustrative point-lens curve (no blending)', color='#64748b', style='line', points=conv(j['model_curve']['rows'][::2])))
front = dict(
    id=ID, name='Roman J174700.75-285411.4',
    short_description='Star near the Galactic centre brightened five-fold over three weeks, equally in every infrared filter',
    claim='Candidate microlensing event: a star 0.3 degrees from the Galactic centre, constant in VVV from 2010 to 2019, rose and fell by about 1.8 mag in public Roman WFI images between 2026-09-15 and 2026-10-20 with the same change in F146, F184 and F213; with five dates a symmetric non-lensing outburst is not excluded.',
    claim_type='new discovery', status='candidate', kind='microlensing-event-candidate', moving=False,
    discoverer='@pmcao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f213_2026-09-16', '2026-09-16 · F213 (N up, E left)'), ('f213_2026-09-30', '2026-09-30 · F213, 0.73 mag brighter'),
        ('f213_2026-10-08', '2026-10-08 · F213, near peak'), ('f213_2026-10-19', '2026-10-19 · F213, fading'),
        ('f184_2026-10-07', '2026-10-07 · F184, near peak'), ('f184_2026-10-20', '2026-10-20 · F184, 1.23 mag fainter')]],
        cutout_label='Roman WFI single exposures · same linear stretch per filter', fov_arcsec=20.48, scale_label='5" (45 Roman pixels)'),
    coords=dict(ra_deg=266.753121, dec_deg=-28.903165, epoch_mjd=61320.4),
    identifiers=['VIRAC2 13530075010182', 'Roman program 1054 two-epoch candidate S00200', 'ICRS 266.753121 -28.903165 (l = 0.19, b = -0.24)'],
    summary_rows=[
        dict(label='peak', value='about 1.76 mag above baseline (F213)', dim='peak near 2026-10-07; baseline from VVV 2010-2019, uncertain by 0.13 mag'),
        dict(label='colour change', value='none: 0.013 ± 0.043 and 0.003 ± 0.017 mag', dim='F146 vs F213 on the rise; F184 vs F213 on the fall'),
        dict(label='pre-event', value='Ks = 15.20, rms 0.07 mag', dim='223 VVV detections on 99 nights, 2010-08 to 2019-03'),
        dict(label='point-lens fit', value='tE = 18.9 d (17.2-21.0), u0 = 0.19', dim='illustrative, no blending; chi-square 2.0 for 4 degrees of freedom'),
        dict(label='dates', value='5 independent dates', dim='2026-09-15/16, 09-29/30, 10-07/08, 10-12, 10-19/20'),
        dict(label='alternative', value='symmetric outburst fits about as well', dim='Gaussian chi-square 4.4 for 4 degrees of freedom')],
    viewer_data=dict(export_pill='Five-fold achromatic brightening · 5 dates · Roman F146/F184/F213',
                     plot=dict(mode='timeseries', x_label='Days since 2026-09-15 00:00 UTC (MJD 61298.0)', y_label='Flux relative to 2026-09-29/30 in the same filter',
                               y_ref=0.41, legend_pos='top-left',
                               annotations=[dict(x=3.0, y=0.33, text='reference level: pre-event brightness from VVV 2010-2019 (±13%)', align='left')],
                               series=series)))
F = 'findings/code/%s/' % ID
files = [('lightcurve.csv', 'Pixel-level photometry per date and filter, with non-detection limits and the VVV baseline'),
         ('lightcurve_f146_visits.csv', 'F146 within-night series on 2026-09-29/30'),
         ('fits_S00200.json', 'Point-lens, Gaussian and exponential fits with MCMC ranges; within-night slope; baseline estimates'),
         ('forced_S00200.csv', 'Forced aperture photometry in all 77 exposure-detectors that contain the position'),
         ('coverage_S00200.csv', 'Every Roman exposure and detector containing the position'),
         ('chromatic_pixel.csv', 'Colour-change test on 28 catalogued variables measured the same way'),
         ('chromatic_null.csv', 'Colour-change null from constant stars in the same stamps'),
         ('chromatic_controls2.txt', 'Summary of the colour-change controls'),
         ('archives.json', 'Archive and catalogue queries with times, radii and control results'),
         ('twoepoch_cutflow.csv', 'Two-date selection counts, real and split-night controls'),
         ('tierA_pspl_screen.csv', 'Point-lens screen of the 126 sources that passed vetting'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'),
         ('cutouts.json', 'Metadata of the cutouts on this page'),
         ('run_s00200.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry and its plot from the tables'),
         ('common.py', 'Shared helpers'), ('lcproc.py', 'Light-curve helpers'),
         ('07_twoepoch.py', 'Night-1 versus night-2 catalogue photometry'), ('11_twoepoch_select.py', 'Two-date selection and controls'),
         ('17_twoepoch_vet.py', 'Vetting tiers'), ('12_multiband.py', 'Measurements in other filters'), ('21_tierA_pspl_screen.py', 'Achromatic point-lens screen'),
         ('18_pixel2.py', 'Pixel-level check of the two-date change'), ('22_s00200_coverage.py', 'Coverage search over all programs'),
         ('23_s00200_archives.py', 'Archive and catalogue queries'), ('24_forced_phot.py', 'Forced pixel photometry'),
         ('25_s00200_lightcurve.py', 'Epoch table, within-night slope, model fits'), ('26_chromatic_control.py', 'Colour-change controls'),
         ('28_s00200_virac.py', 'VVV baseline, astrometric identity, calibration transfer'), ('27_s00200_assets.py', 'Cutouts and tables for this page')]
front['reproduce'] = dict(command='sh %srun_s00200.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1054 (CAR-910 Early GBTDS observations), L2 calibrated images and L4 per-exposure catalogues, public bucket s3://stpubdata/roman/public/1054/ (anonymous HTTPS), as listed on 2026-12-11. VVV VIRAC2 time series from the ESO catalogue TAP service.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 'CAR-910 Early GBTDS observations'; data processed and served by the Roman Science Operations Center at STScI (MAST). Pre-event baseline: VISTA Variables in the Via Lactea survey (ESO), VIRAC2 catalogue.",
                       measured_by='@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products', found_by='@pmcao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1054 (Galactic bulge)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD: nothing within 5 arcsec; within 120 arcsec a YSO candidate (25 arcsec), Mira candidates (37 arcsec) and the X-ray burster SAX J1747.0-2853 (77 arcsec, a different object)',
    'OGLE Early Warning System 2026 and KMTNet 2026 event lists: no event within 2 arcsec',
    'AAVSO VSX, VIVACE, two VVV microlensing lists, Gaia DR3, 2MASS, Pan-STARRS, Hubble Source Catalog, GALACTICNUCLEUS: no entry (each query path confirmed on a known object)',
    'VVV VIRAC2: source 13530075010182 at 0.05 arcsec is the same star (0.025 arcsec after aligning frames on 90 stars); constant from 2010 to 2019',
    'Chandra CSC 2.1: no source within 9.5 arcsec. 4XMM-DR13: nothing within 10 arcsec. Swift 2SXPS J174700.9-285414 lies 4.0 arcsec away (90% error 5.6 arcsec, poor-detection flag); association cannot be excluded on position alone',
    'Skydex position index (commit aa1cdf0, 376 findings): no entry within 60 arcsec; the nearest bulge entry is a microlensing candidate 0.48 degrees away listed in roman-wfi-blazar-1043-hendrik',
    'Transient Name Server, through the public copy held by the Fink broker (82,360 objects of 2024 to 2026, latest discovery 2026-12-10; the control AT 2026amvp is returned): nothing within 60 arcsec, nearest AT 2024rzs at 777 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'NED (run by the Skydex checker): two 2MASS point sources at 4.1 and 5.9 arcsec; these are neighbouring stars in this crowded field, not the target',
    'NOT CHECKED: MOA 2026 and PRIME alert pages (host timed out), Gaia Science Alerts (connection timeout), Muno 2006 and 1SXPS X-ray catalogues (control query returned nothing)',
    'Weak check: the ESO VVV variable table has no entry within 157 arcsec, but coverage at this position was not demonstrated'],
    result='No catalogued variable, transient or microlensing event at this position in the sources that could be queried. Several microlensing alert lists could not be reached, so an existing alert is not excluded.')
front['reported_to'] = 'not yet'
open('skydex/s00200/%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open('skydex/s00200/body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
