"""Assemble the draft Skydex entry for the program-1049 (COSMOS) candidate C1049_T07 from body.md, plot_series.json, the Rubin nightly
table and the fixed header below.
usage (from the project root): python skydex/cosmos-t07/make_entry.py"""
import json, math, os, yaml, pandas as pd
ID = 'roman-j095945p022342-transient'; CID = 'C1049_T07'; D = 'skydex/cosmos-t07/'; W = 'work/transients2/cosmos_t/'
series = json.load(open(D + 'plot_series.json'))
# Rubin difference fluxes of the same UT date (forced photometry served by the ALeRCE broker), errors scaled by the scatter within the night
LAM = dict(g=0.480, r=0.622, i=0.754, z=0.869)
N = pd.read_csv(W + 'rubin/%s_rubin_nightly.csv' % CID); N = N[(N.source == 'forced') & (N.date == '2026-12-08') & N.band.isin(list(LAM))]
pts = [[LAM[r.band], round(r.flux_njy, 1), round(r.err_njy * max(1.0, math.sqrt(r.chi2 / max(r.n - 1, 1))), 1)] for r in N.itertuples()]
series.append(dict(label='Rubin g, r, i, z difference flux, 2026-12-08 06-08 UT (ALeRCE)', color='#2563eb', style='points', points=sorted(pts)))
front = dict(
    id=ID, name='Roman J095945.84+022342.1',
    short_description='New point of light in the COSMOS field on 2026-12-08, absent 26 days before; also in Rubin alerts; supernova candidate',
    claim='Candidate extragalactic transient in the COSMOS field: a stationary point source at AB 23.76 (F062) and 24.44 (F158) on 2026-12-08, on two Roman detectors, fainter than AB 26.5 in F062 on 2026-11-12. The Rubin alert stream holds the same source from 2026-12-06 (63 alerts in r and i over three days, labelled bogus by the broker classifier); it is not on the Transient Name Server as checked through a mirror. No catalogued galaxy within 1 arcsec. Class not known; a Type Ia supernova near maximum at redshift 0.85 to 1.0 fits (inferred). One Roman date, two filters, no spectrum.',
    claim_type='independent detection of an unreported Rubin alert object', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_2026-11-12', '2026-11-12 · F062, mean of 4 exposures (N up, E left)'), ('f062_2026-12-08', '2026-12-08 · F062, mean of 3 exposures on 2 detectors'),
        ('f062_diff', 'F062 · 2026-12-08 minus the earlier dates'), ('f158_2026-11-12', '2026-11-12 · F158, mean of 3 exposures'),
        ('f158_2026-12-08', '2026-12-08 · F158, mean of 3 exposures on 2 detectors'), ('f158_diff', 'F158 · 2026-12-08 minus the earlier dates')]],
        cutout_label='Roman WFI · one linear stretch per filter · flagged pixels (do-not-use, cosmic-ray, hot, warm) left out · the edge-on galaxy at upper left is 3.7 arcsec away (z = 0.758)', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=149.940998, dec_deg=2.395029, epoch_mjd=61382.12),
    identifiers=['Roman program 1049 transient candidate C1049_T07', 'ICRS 149.940998 +2.395029', 'Rubin diaObject 171303966952914962 (ALeRCE)'],
    summary_rows=[
        dict(label='brightness', value='AB 23.76 ± 0.03 (F062), 24.44 ± 0.09 (F158)', dim='2026-12-08 02:46 to 03:14 UT; flux gained since 2026-11-12: 23.83 ± 0.05 and 24.69 ± 0.15'),
        dict(label='before', value='AB > 26.5 (F062) on 2026-11-12', dim='3 sigma; > 26.0 in F158; 26.0 days earlier; 2.2 and 2.6 sigma of flux at the position'),
        dict(label='detections', value='2 filters, 2 detectors, 6 exposures', dim='signal-to-noise 32 (F062) and 12 (F158); one Roman date'),
        dict(label='motion', value='< 0.07 arcsec/h (Roman, 0.46 h)', dim='< 0.002 arcsec/h from 63 Rubin alert positions over 3.05 days (2 sigma); ecliptic latitude -9 deg'),
        dict(label='Rubin alerts', value='from 2026-12-06 06:39 UT', dim='r 23.7, i 23.1, z 23.3, steady over three days; broker classifier label: bogus (0.64)'),
        dict(label='host', value='none catalogued within 1 arcsec (COSMOS2020)', dim='faint objects 2.3 to 2.6 arcsec away, photometric redshift 0.8 to 1.0; edge-on galaxy 3.7 arcsec away at z = 0.758'),
        dict(label='class', value='supernova candidate, class not known', dim='Type Ia near maximum at redshift 0.85 to 1.0 fits the Roman and Rubin fluxes (inferred)')],
    viewer_data=dict(export_pill='New source in two Roman filters on 2026-12-08 · absent 26 days earlier · Rubin alerts from 2026-12-06',
                     plot=dict(mode='spectrum', x_label='Filter pivot wavelength (micron)', y_label='Flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
def nparts(path, rows, cls=None):
    d = pd.read_csv(path, usecols=['cls'] if cls else [0], low_memory=False); n = int((d.cls == cls).sum()) if cls else len(d); return math.ceil(n / rows)
files = [('photometry.csv', 'Forced photometry per date, detector and filter (the plotted Roman points)'),
         ('forced_summary.csv', 'Forced photometry per date and filter: fluxes, limits, exposures used'),
         ('forced_gained.csv', 'Flux gained between the dates in 0.2 and 0.4 arcsec apertures, aperture ratio'),
         ('forced_exposures.csv', 'Forced photometry per exposure with detector, pixel position, flags and centroid'),
         ('measure.txt', 'Time ranges, exposures set aside, per-filter results, motion fit, ecliptic and Galactic coordinates'),
         ('stack_centroids.txt', 'Aperture sums and centroids on the stacked and difference cutouts'),
         ('neighbours.txt', 'Roman catalogue rows at the position and within 3 arcsec, per date'),
         ('catalogue_rows_1arcsec.txt', 'Pipeline catalogue rows within 1 arcsec, per date and filter (both candidates of this field)'),
         ('motion_expected.txt', 'Expected rates of Solar System bodies at this place and date; colour of sunlight in the Roman bandpasses'), ('motion_expected.csv', 'The same rates as a table'),
         ('rubin.txt', 'Rubin alert object at the position (ALeRCE): dates, positions, drift, fluxes per date and band'),
         ('rubin_nightly.csv', 'Rubin fluxes per UT date and band'), ('rubin_alert_detections.csv', 'The 63 Rubin alert detections with positions'),
         ('rubin_alerce_object.json', 'ALeRCE object record as returned'), ('rubin_alerce_lightcurve.json', 'ALeRCE light curve as returned (alerts and forced photometry)'),
         ('interp.txt', 'Absolute magnitudes and supernova-template check, Roman fluxes only'), ('interp_rubin.txt', 'The same with the Rubin fluxes of 2026-12-08 added')]
for t, lab in (('', 'Roman only'), ('_rubin', 'Roman and Rubin')):
    for k, kl in (('Ia', 'Type Ia'), ('II', 'Type II'), ('IIn', 'Type IIn'), ('SE', 'stripped-envelope types')):
        for i in range(nparts(W + '%s_sn_grid%s.csv' % (CID, t), 5000, k)):
            files.append(('sn_grid%s_%s_part%02d.csv' % (t, k, i), 'Supernova-template grid, %s, %s, part %d' % (lab, kl, i + 1)))
files += [('host.json', 'COSMOS2020, COSMOS2015, DEIMOS, Chandra and VLA catalogue cones (IRSA), NED cone and dust value, both candidates'),
          ('xmatch.json', 'SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls, both candidates'),
          ('archive_summary.csv', 'Which public archives and alert brokers cover the position, with control results')]
# full archive row list not attached (pull-request size limit); see archive_summary.csv
files += [('spec_coverage_summary.csv', 'Roman prism and grism exposures containing the position (none)'),
          ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex index check'),
          ('cutflow_T_cosmos1049.csv', 'Real versus scrambled-epoch and same-night control counts at each cut, program 1049'),
          ('amend_counts_cosmos1049.csv', 'Counts after the dated amendments'), ('cat_candidates_cosmos1049.csv', 'Catalogue-level candidate list of the field'),
          ('CUTS_v2_2026-12-11.txt', 'Cuts frozen before unblinding, with dated amendments'), ('CUTS_v2_2026-12-11.json', 'The same cuts as read by the code'),
          ('run_cosmos_t.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'), ('body.md', 'Text of this entry'),
          ('t2lib.py', 'Shared helpers'), ('fields2.py', 'Field definitions'), ('calio.py', 'Range reads of calibrated images'), ('s3util.py', 'Public bucket access'),
          ('03_fetch_catalogs.py', 'Download per-exposure catalogues'), ('04b_gaia.py', 'Gaia stars for vetoes'), ('05_search.py', 'Appear/disappear and flux-change selection with controls'),
          ('07_post.py', 'Frozen cuts and cut flow'), ('07b_amend.py', 'Dated amendments'), ('10_list.py', 'Candidate list'), ('09_cand_rows.py', 'Catalogue rows at a position'),
          ('cls_cover.py', 'Exposures covering a position'), ('cls_lightcurve.py', 'Forced photometry on calibrated images'), ('cls_measure.py', 'Aperture measurement and calibration'),
          ('cos_measure.py', 'Per-date results, gained flux, aperture ratio, motion'), ('cos_assets.py', 'Stacks, difference stacks and cutouts'), ('cos_host.py', 'Host-catalogue and extinction queries'),
          ('cos_neighbours.py', 'Roman catalogue neighbourhood'), ('cos_motion.py', 'Expected Solar System rates and solar colour'), ('cos_rubin.py', 'Rubin alert records from ALeRCE'),
          ('cos_interp.py', 'Supernova-template checks'), ('cls_fit.py', 'Template classes and luminosity ranges used by cos_interp.py'),
          ('12_crossmatch.py', 'Catalogue cross-matches'), ('spec_coverage.py', 'Dispersed-exposure coverage'),
          ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'), ('coverage.py', 'Archive and broker coverage check')]
front['reproduce'] = dict(command='sh %srun_cosmos_t.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1049 (RAPID CAR-198 Implementation), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24, 2026-11-12 and 2026-12-08, public bucket s3://stpubdata/roman/public/1049/ (anonymous HTTPS), as listed on 2026-12-11. Rubin alert records from the public ALeRCE broker. Catalogue and archive queries as logged in the files above.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson); data processed and served by the Roman Science Operations Center at STScI (MAST). Rubin alert records: Vera C. Rubin Observatory alert stream as served by the ALeRCE broker.",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1049 (COSMOS field)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images. Rubin alert photometry is quoted from the public ALeRCE broker.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Rubin alert brokers (2026-12-11 23:03 to 23:16 UT): ALeRCE lists one Rubin object within 5 arcsec, diaObject 171303966952914962, 0.03 arcsec from the Roman position, 63 alert detections from 2026-12-06 06:38:55 to 2026-12-09 07:49:13 UT in r and i, broker stamp-classifier label bogus (probability 0.64). The Fink broker returns no Rubin alert within 5 arcsec (its control passed). The source is therefore already public in the Rubin alert stream, two days before the Roman date',
    'Transient Name Server, through the public copy held by the Fink broker (2026-12-11 22:43 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 300 arcsec; nearest AT 2026akgk at 424 arcsec. The copy holds 2,745 objects reported by Rubin in 2026 (71 with discovery dates from 2026-12-06 on); none carries this diaObject number. The Transient Name Server itself refuses scripted requests and was not queried',
    'SIMBAD (2026-12-11 22:43 to 22:50 UT): only COSMOS galaxies, nearest 2.3 arcsec away. NED: nearest entry COSMOS 2016060 (galaxy, photometric redshift 1.02) at 1.1 arcsec; nothing at the position. Gaia DR3 (5 arcsec): none. CatWISE and Legacy Surveys DR10: only the galaxies 3.6 to 3.9 arcsec away',
    'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts, Chandra COSMOS-Legacy and VLA 3 GHz catalogues at IRSA (6 arcsec cones, 2026-12-11 22:52 UT): nearest catalogued objects at 2.3 arcsec; no X-ray source; one radio source 3.75 arcsec away (the edge-on galaxy)',
    'ZTF alerts (ALeRCE, Fink): one single-detection alert 3.0 arcsec away on 2023-10-15 (magnitude 19.6), not at the position. Chandra Source Catalog 2 and eROSITA-DE DR1: none',
    'Solar System (2026-12-08 03:00 UT): JPL SB-ident from the spacecraft position, 20 known objects within 0.25 deg, nearest 154 arcsec away; MPChecker (geocentric, 30 arcmin, V < 26): 81 objects, nearest 441 arcsec; MPC isolated tracklets within 0.6 deg and 3 days: none; SkyBoT: nearest 442 arcsec. The source is stationary over three days in the Rubin alerts in any case',
    'Skydex position index (commit f61701e, 438 findings, 2026-12-11 22:42 UT): no entry within 30 arcsec',
    'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (HTTP 500); Lasair and the Rubin Science Platform (accounts needed); XMM archive (down); VizieR TAP (connection timed out; the COSMOS catalogues were read at IRSA instead); NOIRLab catalogue service (database error); DESI redshifts; HSC-SSP (account needed); HST ACS images of 2026-11-20 to 11-22 and all other pre-event and contemporaneous images listed by the archives (not inspected)'],
    result='Not on the Transient Name Server as checked through the mirror, and no catalogued source at the position. The same source is in the public Rubin alert stream from 2026-12-06, labelled bogus by the ALeRCE classifier. Queries were validated on known objects.')
front['reported_to'] = 'not yet'
assert len(front['short_description']) <= 120, len(front['short_description'])
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series], len(files), 'files listed')
