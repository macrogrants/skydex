"""Assemble the Skydex draft entry for the two-visit object in Roman program 1020 stare r141 from body.md and the fit products.
usage (from the project root): python skydex/movers_r141/make_entry.py"""
import json, yaml, pandas as pd
ID = 'roman-1020-two-visit-object-52au'; D = 'skydex/movers_r141/'; W = 'work/movers/r141/'
J = json.load(open(W + 'fit_r141_horizons.json')); d = pd.read_csv(D + 'detections.csv'); v1 = d[d.visit == 1]; v2 = d[d.visit == 2]
A = 'findings/assets/%s/' % ID; F = 'findings/code/%s/' % ID
cut = [dict(src=A + 'v1_track.webp', label='2026-10-24 · stack along the track · 24 exposures, six filters', crosshair=[0.5, 0.5]),
       dict(src=A + 'v1_same_sky_on_v2.webp', label='the same sky positions on 2026-11-01 · 24 exposures, same stretch', crosshair=[0.5, 0.5]),
       dict(src=A + 'v2_track.webp', label='2026-11-01 · stack along the track · 18 exposures, six filters', crosshair=[0.5, 0.5]),
       dict(src=A + 'v2_same_sky_on_v1.webp', label='the same sky positions on 2026-10-24 · 18 exposures, same stretch', crosshair=[0.5, 0.5])]
r = J['r']; rho = J['rho']; inc = J['inc']; a = J['a']
front = dict(
    id=ID, name='MOV-1020-G: a moving object seen on two dates, about 52 au away',
    short_description='A faint point seen by Roman on two dates eight days apart; one orbit fits both, about 52 au from the Sun',
    claim='An uncatalogued point source of AB 25.6 to 26.1 moves at 0.99 and 0.64 arcsec per hour in Roman WFI program 1020 images of 2026-10-24 and 2026-11-01; the 36 positions fit a single bound orbit %.0f au from the Sun (%.0f to %.0f) with inclination %.0f degrees (%.0f to %.0f) and semi-major axis above %.0f au, while eccentricity is not constrained by the eight-day arc.' % (
        r['best'], r['lo9'], r['hi9'], inc['best'], inc['lo9'], inc['hi9'], a['lo9']),
    claim_type='new discovery', status='candidate', kind='trans-neptunian-object-candidate', moving=True,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='solar-orbit',
    images=dict(cutouts=cut, cutout_label='Roman WFI · medians of calibrated-image cutouts resampled north up, east left · 9 arcsec across', fov_arcsec=9.0, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=round(float(v1.ra_deg.mean()), 5), dec_deg=round(float(v1.dec_deg.mean()), 5), epoch_mjd=round(float(v1.mjd_utc.mean()), 4)),
    identifiers=['MOV-1020-G (own label)', 'Roman program 1020, stare at RA 140.84 Dec +26.88, visits of 2026-10-24 and 2026-11-01'],
    summary_rows=[
        dict(label='detections', value='21 on 2026-10-24, 15 on 2026-11-01', dim='catalogue detections; arcs 2.3 and 2.4 h, 7.7 days apart'),
        dict(label='motion', value='0.993 then 0.643 arcsec/h', dim='as seen from Roman; 151 arcsec between the visits'),
        dict(label='brightness', value='AB 25.6 to 26.1', dim='six filters, F062 to F184, on 2026-10-24; forced photometry'),
        dict(label='distance from the Sun', value='%.0f au (%.0f to %.0f)' % (r['best'], r['lo9'], r['hi9']), dim='orbit fit, bound orbits, delta chi-squared 9'),
        dict(label='inclination', value='%.0f deg (%.0f to %.0f)' % (inc['best'], inc['lo9'], inc['hi9']), dim='same fit'),
        dict(label='semi-major axis', value='above %.0f au' % a['lo9'], dim='upper end and eccentricity not constrained'),
        dict(label='fit', value='chi-squared %.1f for 72 values' % J['chi2'], dim='rms %.3f arcsec' % J['rms'])],
    viewer_data=dict(export_pill='MOV-1020-G · Roman WFI · two visits, 7.7 days', default_r_au=round(r['best'], 1),
                     dots=[[round(float(v1.ra_deg.mean()), 5), round(float(v1.dec_deg.mean()), 5), round(r['best'], 1)], [round(float(v2.ra_deg.mean()), 5), round(float(v2.dec_deg.mean()), 5), round(r['best'], 1)]]))
files = [('detections.csv', 'The 36 detections: time, filter, detector, position, error, fit residual, flux, Roman heliocentric position (Horizons-consistent)'),
         ('pixel_photometry.csv', 'Forced photometry in every covering exposure: on the track and at the same sky positions on the other date'),
         ('RULES_r141_vetting_2026-12-11.txt', 'Pass and fail rules written before the checks, with dated amendments'),
         ('displaced_masked.txt', 'Masked displaced-track control and reference photometry for both dates'),
         ('displaced_control.webp', 'Figure: stacks on both dates and the displaced-track histograms'),
         ('fit_r141_horizons.txt', 'Joint orbit fit, Horizons observer positions (headline)'), ('fit_r141_horizons.json', 'Same, machine-readable'),
         ('fit_r141_meta.txt', 'Same fit with the exposure-metadata observer positions'), ('fit_r141_twobody.txt', 'Same fit, two-body model'),
         ('fit_r141_rescaled.txt', 'Same fit with the errors rescaled to the scatter within each visit'),
         ('frame_offset.txt', 'Astrometric frame offset between the two visits from 91 common sources'),
         ('mislink_summary.txt', 'Mis-link control: translated and mirrored second-date tracks'), ('mislink_joint_fits.csv', 'Joint fits of every link found, real and false'),
         ('known_checks.txt', 'Known-object checks for both dates, with path controls'),
         ('run_all.sh', 'Command sequence (step 11 is this object)'), ('make_assets.py', 'Cutouts and tables for this page'), ('make_entry.py', 'Assembles this entry'),
         ('19_r141_pixels.py', 'Cut-outs and forced photometry from the calibrated images'), ('20_jointfit.py', 'Joint orbit fit with ranging grid'), ('21_r141_frame.py', 'Frame offset between visits'),
         ('22_r141_displaced.py', 'Masked displaced-track control'), ('23_r141_mislink.py', 'Mis-link control'), ('27_r141_mislink_fit.py', 'Joint fits of the links'), ('24_r141_known.py', 'Known-object checks'),
         ('mlib.py', 'Search library'), ('l2lib.py', 'Roman position and Roman-centred predictions'), ('orbfit.py', 'N-body orbit fitting'), ('04_search.py', 'Linking search that found the two tracks'), ('07_orbits.py', 'Single-visit orbit ranges and the cross-visit link test')]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + x, label=y) for x, y in files], repo=None,
                          data_inputs='Roman WFI program 1020 (CAR-168: Backgrounds), stare at RA 140.84 Dec +26.88, visits of 2026-10-24 and 2026-11-01 (28 exposures of 310 s each, seven filters): L4 per-exposure catalogues and L2 calibrated images and WCS files, public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. JPL Horizons vectors of the spacecraft (-211) and small-body identification; Minor Planet Center Distant.txt and isolated-tracklet file; IMCCE SkyBoT.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1020 'CAR-168: Backgrounds' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1020', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'JPL small-body identification with Roman as the observer (Horizons state of the spacecraft), box of 0.25 degrees, both dates (queried 22:38 and 22:39 UT): 25 and 18 known objects in the boxes, the slowest moving at 20 arcsec/h; none within 600 arcsec with a rate within 0.5 arcsec/h of this object',
    'Minor Planet Center orbit file of distant objects (Distant.txt, 9554 orbits, fetched 22:39 UT), propagated to both dates as seen from Roman: the nearest is 2020 BU175, 2895 arcsec away; none within 0.5 degrees. Control: 131696, 523730 and 2001 ON108 are predicted 0.2 to 0.3 arcsec from where the same search detected them',
    'IMCCE SkyBoT cone search, geocentric, 600 arcsec, both dates (queried 22:40 UT): 7 and 6 objects, all main-belt or near-Earth with rates of 29 arcsec/h or more. Control: 131696 returned at its position',
    'Minor Planet Center isolated-tracklet file (fetched 20:17 UT): no observation within 3 degrees and 120 days of the visits. The allowed orbits were propagated to the 116 isolated observations of January to March 2026 within 3 degrees: the nearest lies 2885 arcsec from any allowed orbit',
    'Published Roman program 1020 search (roman-1020-kbo-candidates), which covered this stare on both dates: no published detection within 5 arcsec of the track on either date; the nearest published tracks are SH-R1020-054 at 208 arcsec (1.9 arcsec/h) on 2026-10-24 and SH-R1020-058 at 646 arcsec on 2026-11-01',
    'Skydex position index (commit f61701e, built 22:42 UT): no entry within 60 arcsec of either position',
    'Transient Name Server, checked through the Fink mirror (table current to 2026-12-10): no object within 30 arcsec of either position; control AT 2026amvp returned at 0.03 arcsec',
    'Skydex checker on the 2026-10-24 position: SIMBAD, Gaia DR3 and ALeRCE list nothing within 15 to 30 arcsec; NED lists galaxies at 6.6 arcsec and beyond, which are static; SkyBoT lists main-belt asteroids at 191 arcsec and beyond',
    'NOT CHECKED: the Minor Planet Center MPChecker; isolated tracklets from before 2026; Rubin alerts along the track'],
    result='No known object and no earlier report matches either apparition in the lists checked.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), len(front['claim']), front['coords'], front['viewer_data']['dots'])
