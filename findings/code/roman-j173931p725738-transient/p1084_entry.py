"""Assemble the draft Skydex entries for the two PFAC-field candidates P1084_T57 and P1084_T60 from body.md, plot_series.json and the
fixed headers below; also writes class_fit.webp (the template-fit figure) next to the entry.
usage (from the project root): python code/transients2/p1084_entry.py P1084_T57|P1084_T60"""
import sys, json, yaml
from PIL import Image
OBJ = sys.argv[1]
MIRROR = ('Transient Name Server, checked through the Fink mirror on 2026-12-12 02:46 UT (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; '
          'the control AT 2026amvp is returned at 0.03 arcsec): nothing within 30 arcsec; nearest AT 2026ebu (ZTF26aahkasy, discovered 2026-02-23) at %s arcsec. '
          'The Transient Name Server itself refuses scripted requests and was not queried')
NOT = ('NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (%s); XMM archive (down); SMOKA (connection failed); NOIRLab catalogue service (database error); '
       'VizieR at CDS (timeout; a mirror was used); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); eROSITA-DE DR1 (no coverage of this half of the sky); '
       'pre-event Legacy Surveys, Pan-STARRS, GALEX, ZTF and WISE images (not inspected); the Transient Name Server directly')
SSO = ("Solar System, at %s UT: JPL SB-ident from Roman's own position (Horizons -211), 0.5 deg box: 0 known objects. SkyBoT: 0. MPChecker (geocentric, 30 arcmin, V < 26): 0. "
       'MPC isolated tracklets within 0.6 deg and 3 days: 0. The position is at ecliptic latitude +83 degrees and the source is stationary for 38.5 days')
C = {
 'P1084_T57': dict(
    dir='skydex/p1084-t57/', id='roman-j174023p730300-transient', name='Roman J174023.13+730300.6', ra=265.096375, dec=73.050169, mjd=61342.54,
    short='New red point of light by a faint galaxy in Roman images: absent to 14 Oct 2026, rising 29 Oct to 7 Dec; type unknown',
    claim=('Candidate transient: a stationary point source that is absent in Roman WFI images of 2026-10-01 to 2026-10-14 (15 ± 5 nJy in F158, ten exposures) and present from '
           '2026-10-29, rising to 177 ± 14 nJy in F158 (AB 25.78 ± 0.09, 2026-12-07) and 232 ± 18 nJy in F184 (AB 25.49 ± 0.09, 2026-12-01); detected on four dates, in four filters '
           '(F106 to F184) and on five detectors, not detected in F087; 0.78 arcsec from a compact galaxy of unknown redshift. Supernova templates of four classes fit at redshift '
           '1.4 or above and are not separated; no spectrum, no measured redshift.'),
    cut=[('f158_before', '2026-10-01 to 10-14 · F158, mean of 10 exposures (N up, E left)'), ('f158_d1029', '2026-10-29 · F158, 2 exposures (same pointing as 10-14)'),
         ('f158_d1106', '2026-11-06 · F158, 2 exposures'), ('f158_d12', '2026-12-07 · F158, 2 exposures'), ('f158_diff', 'F158 · all from 2026-10-29 minus before'),
         ('f184_before', '2026-10-01 to 10-14 · F184, mean of 10 exposures'), ('f184_d12', '2026-12-01 · F184, 2 exposures'), ('f184_diff', 'F184 · all from 2026-10-29 minus before'),
         ('f129_diff', 'F129 · 2026-11-06 and 12-01 minus 2026-10-03 and 10-07'), ('f106_d12', '2026-12-01 · F106, 2 exposures'), ('f087_d12', '2026-12-06 · F087, 2 exposures (not detected)')],
    cutlabel='Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre; the compact galaxy is 0.78" to the south-south-east, the larger galaxy 4.6" to the west (right)',
    rows=[dict(label='brightness', value='AB 25.78 ± 0.09 (F158, 2026-12-07)', dim='F184 25.49 ± 0.09 and F129 25.65 ± 0.07 and F106 26.20 ± 0.10 (2026-12-01); F087 not detected (18 ± 10 nJy, 2026-12-06)'),
          dict(label='before', value='15 ± 5 nJy in F158 (AB > 27.7)', dim='ten exposures, 2026-10-01 to 10-14; bound = measured flux + 3 sigma; F184 17 ± 9, F129 17 ± 9 nJy'),
          dict(label='rise', value='98 -> 163 -> 177 nJy in F158', dim='2026-10-29, 11-06, 12-07; F184 92 -> 157 -> 232 nJy (10-29, 11-06, 12-01); still rising at the last date'),
          dict(label='detections', value='4 dates, 4 filters, 5 detectors', dim='WFI04, WFI13, WFI11, WFI14, WFI01; rise of 4.7 sigma in F158 between two dates with identical roll and pixel position'),
          dict(label='motion', value='< 0.0015 arcsec/day', dim='2 sigma, 15 exposures over 38.5 days; ecliptic latitude +83 deg'),
          dict(label='location', value='0.78 arcsec from a compact galaxy', dim='not adopted as host (5.2 times its size); redshift unknown; Galactic latitude +31 deg'),
          dict(label='class', value='not determined', dim='Ia, II, IIn and stripped-envelope templates all fit, at redshift 1.4 to 2.5 (inferred); superluminous stand-in excluded')],
    pill='Absent on five dates to 2026-10-14 · rising on four dates from 2026-10-29 · red',
    ymin=-60, ymax=290, near='641', ant='HTTP 500', t='2026-10-29 13:03',
    cats=['SIMBAD (30 arcsec): none. NED (15 arcsec): two WISE sources at 9.9 and 13.5 arcsec, no redshift. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none',
          'Legacy Surveys DR10 (5 arcsec): one source 4.6 arcsec away (the larger galaxy; g 24.2, r 22.9, z 22.3), with a DR8 photometric redshift of 0.50 ± 0.18 (Duncan 2022, through a VizieR mirror). Pan-STARRS DR2 stack catalogue (5 arcsec): the same galaxy at 4.3 arcsec. SDSS DR16 (10 arcsec, VizieR mirror): none. DESI DR1 (10 arcsec): none. Euclid Q1/DR1 (5 arcsec): none',
          'Rubin alerts (ALeRCE, Fink; 5 arcsec): none; declination +73 is outside the Rubin survey area (the ALeRCE control object was returned). ZTF alerts: Fink none within 5 arcsec; ALeRCE lists ZTF20aauxlyw 4.0 arcsec away, a single r = 19.1 alert on 2020-04-15 with real-bogus score 0.23 (not this source)'],
    skydex='Skydex position index (commit cc2d46c, 494 findings): no entry within 10 arcsec. Within 120 arcsec: three rows of roman-wfi-hot-pixel-false-transients at about 90 arcsec; none is this source',
    known='Lists of known transients kept for this search (the reported PFAC-field transients and the mirror tables): none within 5 arcsec; nearest AT 2026amvq at 1052 arcsec',
    extra=[('ztf_alerce.json', 'The single ZTF alert object 4.0 arcsec away, as returned by ALeRCE')]),
 'P1084_T60': dict(
    dir='skydex/p1084-t60/', id='roman-j173931p725738-transient', name='Roman J173931.87+725738.7', ra=264.882793, dec=72.960745, mjd=61342.55,
    short='New point of light by faint galaxies in Roman images: absent to 14 Oct 2026, bright from 29 Oct; fits a Type Ia SN',
    claim=('Candidate supernova: a stationary point source that is absent in Roman WFI images of 2026-10-01 to 2026-10-14 (31 ± 4 nJy of underlying light in F158, ten exposures) and '
           'present from 2026-10-29 (237 ± 14 nJy in F158), brightest in F158 on 2026-11-06 (328 ± 13 nJy, AB 25.11 ± 0.04) and at AB 24.32 ± 0.02 in F106 on 2026-12-01; detected on '
           'five dates, in five filters and on five detectors, 0.39 arcsec from a faint extended source of unknown redshift. Of five supernova classes only a Type Ia template fits '
           '(chi-square 13.2 for 15 degrees of freedom at a fitted redshift of 0.95); no spectrum and no host redshift, so the class is not confirmed.'),
    cut=[('f158_before', '2026-10-01 to 10-14 · F158, mean of 10 exposures (N up, E left)'), ('f158_d1029', '2026-10-29 · F158, 2 exposures (same pointing as 10-14)'),
         ('f158_d1106', '2026-11-06 · F158, 2 exposures'), ('f158_d12', '2026-12-07 · F158, 2 exposures'), ('f158_diff', 'F158 · all from 2026-10-29 minus before'),
         ('f184_diff', 'F184 · all from 2026-10-29 minus before'), ('f129_before', '2026-10-03 and 10-07 · F129, mean of 4 exposures'), ('f129_d12', '2026-12-01 · F129, 2 exposures'),
         ('f106_diff', 'F106 · 2026-12-01 minus 2026-10-10 and 10-17'), ('f087_before', '2026-10-14 · F087, 2 exposures'), ('f087_d12', '2026-12-06 · F087, 2 exposures')],
    cutlabel='Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre; a faint extended source lies 0.39" to its east (left), a compact galaxy 1.0" to the north-west',
    rows=[dict(label='brightness', value='AB 25.11 ± 0.04 (F158, 2026-11-06)', dim='F184 25.20 ± 0.07 and F129 24.76 ± 0.03 (2026-11-06); F106 24.32 ± 0.02 (2026-12-01); F087 24.68 ± 0.02 (2026-12-06)'),
          dict(label='before', value='31 ± 4 nJy in F158 (AB 27.7)', dim='ten exposures, 2026-10-01 to 10-14: steady light of the faint extended source beside it; no catalogue source at the position'),
          dict(label='light curve', value='237 -> 328 -> 257 nJy in F158', dim='2026-10-29, 11-06, 12-07; F184 215 -> 302 -> 254 nJy (10-29, 11-06, 12-01)'),
          dict(label='detections', value='5 dates, 5 filters, 5 detectors', dim='WFI04, WFI13, WFI14, WFI17, WFI10; rise of 9.4 and 6.9 sigma in F158 between two dates with identical roll and pixel position'),
          dict(label='motion', value='< 0.0009 arcsec/day', dim='2 sigma, 20 exposures over 38.5 days; ecliptic latitude +83 deg'),
          dict(label='location', value='0.39 arcsec from a faint extended source', dim='AB 25.4 in F158, redshift unknown; compact galaxy 1.02 arcsec away; Galactic latitude +31 deg'),
          dict(label='class', value='fits Type Ia only (not confirmed)', dim='chi-square 13.2/15 at fitted redshift 0.95 ± 0.06 (inferred); II, IIn, stripped-envelope and superluminous stand-in excluded (chi-square worse by 37.7 or more)')],
    pill='Absent on five dates to 2026-10-14 · present from 2026-10-29 · peak in F158 near 2026-11-06',
    ymin=-80, ymax=760, near='545', ant='connection failed', t='2026-10-29 13:03 and 13:19',
    cats=['SIMBAD (30 arcsec): none; the variable star GT Dra (Gaia G 8.2) is 84.5 arcsec away. NED (15 arcsec): one WISE source at 14.0 arcsec, no redshift. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none',
          'Legacy Surveys DR10 (5 arcsec): one source 0.99 arcsec away (the compact galaxy to the north-west; g 24.25, r 24.63, z 24.68). Legacy Surveys DR8 photometric redshifts (Duncan 2022, through a VizieR mirror; 10 arcsec): none. Pan-STARRS DR2 stack catalogue (5 arcsec): none. SDSS DR16 (10 arcsec, VizieR mirror): none. DESI DR1 (10 arcsec): none. Euclid Q1/DR1 (5 arcsec): none',
          'Rubin alerts (ALeRCE, Fink; 5 arcsec): none; declination +73 is outside the Rubin survey area (the ALeRCE control object was returned). ZTF alerts (ALeRCE, Fink; 5 arcsec): none'],
    skydex='Skydex position index (commit cc2d46c, 494 findings): no entry within 10 arcsec. Within 120 arcsec: two rows of roman-pfac-t-dwarf-candidates at 32 and 34 arcsec and table rows of roman-j173416p731800-lens-candidate at 78 to 117 arcsec; none is this source',
    known='Lists of known transients kept for this search (the reported PFAC-field transients and the mirror tables): none within 5 arcsec; nearest AT 2026amvq at 1110 arcsec',
    extra=[])}
c = C[OBJ]; D = c['dir']; ID = c['id']; tag = OBJ.lower()
assert len(c['short']) <= 120, len(c['short'])
series = json.load(open(D + 'plot_series.json'))
Image.open('work/transients2/p1084_t/fits/%s_fit.png' % OBJ).convert('RGB').save(D + 'class_fit.webp', 'WEBP', quality=70, method=6)
front = dict(
    id=ID, name=c['name'], short_description=c['short'], claim=c['claim'],
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-12', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in c['cut']], cutout_label=c['cutlabel'], fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=c['ra'], dec_deg=c['dec'], epoch_mjd=c['mjd']),
    identifiers=['Roman PFAC-field transient candidate %s' % OBJ, 'ICRS %.6f +%.6f' % (c['ra'], c['dec'])],
    summary_rows=c['rows'],
    viewer_data=dict(export_pill=c['pill'],
                     plot=dict(mode='timeseries', x_label='Days since 2026-10-01 00:00 UT (MJD 61314.0)', y_label='Forced 0.2 arcsec aperture flux (nJy)', x_min=-2, x_max=70,
                               y_min=c['ymin'], y_max=c['ymax'], y_ref=0, legend_pos='top-left', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per date and filter (the plotted points), with limits and gained flux'),
         ('forced_exposures.csv', 'Forced photometry per exposure: detector, pixel position, roll angle, flags, centroid'),
         ('reference.csv', 'Combined level and limits before the rise, per filter'),
         ('measure.txt', 'Time ranges, per-date and per-exposure results, pair consistency, aperture ratio, motion, coordinates'),
         ('motion.json', 'Motion fit over all detections and within single nights'),
         ('roll.txt', 'Roll angle per date, nearby Gaia stars and their direction in the telescope frame, identical-pointing comparison, ring test'),
         ('roll_ring.csv', 'Ring test: flux gained at twelve points 1.5 arcsec from the position'),
         ('pixels.txt', 'Pixels and flags around the position, exposure by exposure'), ('pixels.csv', 'Aperture sums on all, unflagged and flagged pixels'),
         ('neighbours.txt', 'Pipeline catalogue rows at and around the position'), ('hosts.csv', 'Nearest extended Roman catalogue sources and the association measure'),
         ('objects.csv', 'Input to the class fits (flux mode, reddening, host fields)'), ('classes.csv', 'Class verdicts with chi-square, redshift and luminosity of each best fit'),
         ('class_row.json', 'Label, confidence and Type Ia fit parameters'), ('class_fit.webp', 'Best fit of each class on the light curve'),
         ('RULES_classification.txt', 'Classification rules fixed before the fits, with dated amendments and the simulation check'),
         ('host.json', 'NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)'),
         ('host2.json', 'SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls'),
         ('xmatch.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls (both PFAC-field candidates)'),
         ('rubin_cone.csv', 'ALeRCE cone search for Rubin alert objects, with a control'),
         ('archive_summary.csv', 'Which public archives cover the position, with control results (the row lists behind it are rebuilt by coverage.py)'),
         ('spec_coverage.csv', 'Roman prism and grism exposures containing the position (listed, not reduced)'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex index check'),
         ('cutflow_T_pfac1084.csv', 'Real versus scrambled-date and same-night control counts at each cut, PFAC field'),
         ('amend_counts_pfac1084.csv', 'Counts after the dated amendments'), ('cat_candidates_pfac1084.csv', 'Catalogue-level candidate list of the field'),
         ('vet_p1084_multiepoch.csv', 'Pixel-level F158 and F184 light curves of the 65 strongest-tier positions of the field'),
         ('vet_p1084_roll.csv', 'Roll-angle test of those positions'),
         ('CUTS_v2_2026-12-11.txt', 'Cuts frozen before unblinding, with dated amendments'), ('CUTS_v2_2026-12-11.json', 'The same cuts as read by the code')] + c['extra'] + [
         ('run_%s.sh' % tag, 'Command sequence'), ('p1084_entry.py', 'Assembles this entry'),
         ('t2lib.py', 'Shared helpers'), ('fields2.py', 'Field definitions'), ('calio.py', 'Range reads of calibrated images'), ('s3util.py', 'Public bucket access'),
         ('03_fetch_catalogs.py', 'Download per-exposure catalogues'), ('04b_gaia.py', 'Gaia stars for vetoes'), ('05_search.py', 'Appear/disappear and flux-change selection with controls'),
         ('07_post.py', 'Frozen cuts and cut flow'), ('07b_amend.py', 'Dated amendments'), ('10_list.py', 'Candidate list'),
         ('19_multiepoch_verdict.py', 'Pixel-level change of each listed position'), ('20_roll_check.py', 'Roll-angle test of the listed positions'),
         ('cls_cover.py', 'Exposures covering a position'), ('cls_lightcurve.py', 'Forced photometry on calibrated images'), ('cls_measure.py', 'Aperture measurement and calibration'),
         ('cls_host.py', 'Host association from the Roman catalogues'), ('cls_classify.py', 'Class verdicts under the fixed rules'), ('cls_fit.py', 'Template classes, luminosity ranges and fitter'),
         ('p1084_measure.py', 'Per-date results, limits, pair consistency and motion'), ('p1084_roll.py', 'Roll angles, bright stars, identical pointings, ring test'),
         ('p1084_pixels.py', 'Pixel and flag check'), ('p1084_neighbours.py', 'Neighbourhood'), ('p1084_assets.py', 'Cutouts for this page'),
         ('p1084_host.py', 'Host and extinction queries'), ('p1084_host2.py', 'Redshift catalogues through endpoints that answered'),
         ('12_crossmatch.py', 'Catalogue cross-matches'), ('17_rubin_cone.py', 'Rubin alert cone search'), ('spec_coverage.py', 'Dispersed-exposure coverage'),
         ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('match.py', 'Skydex index match'), ('coverage.py', 'Archive coverage check')]
front['reproduce'] = dict(command='sh %srun_%s.sh' % (F, tag), files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs=('Roman WFI programs 1084 (CAR-917: PFAC Deep Field), 1088 and 1028, L2 calibrated images and L4 per-exposure catalogues of 2026-10-01 to 2026-12-07, '
                                       'public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. Up to two detector-exposures per filter and date were read. '
                                       'Catalogue and archive queries as logged in the files above.'))
front['credit'] = dict(observed_by=("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 'CAR-917: PFAC Deep Field' (PI Thomas Barclay), "
                                    "1088 'CAR-919: Dithered Grism Opportunity CAR' (PI James Rhoads) and 1028 'CAR-086 Alignment Star Tracker to WFI' (PI Begona Vila), titles and "
                                    "investigators as given in the image metadata; data processed and served by the Roman Science Operations Center at STScI (MAST)."),
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, programs 1084, 1088 and 1028', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-12', sources=[MIRROR % c['near']] + c['cats'] + [
    'X-ray: Chandra Source Catalog 2 and HEASARC: none', SSO % c['t'],
    'Other data at MAST: Roman WFI (the programs used here and their dispersed exposures), TESS, Pan-STARRS and GALEX; no HST or JWST observation', c['skydex'], c['known'], NOT % c['ant']],
    result='No catalogued source, alert or reported transient at this position. Queries were made on 2026-12-12 between 02:46 and 03:14 UT and validated on known objects; the Transient Name Server check is indirect.')
front['reported_to'] = 'not yet'
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(ID, 'short_description', len(front['short_description']), 'points', [len(s['points']) for s in series], 'files', len(files), 'cutouts', len(c['cut']))
