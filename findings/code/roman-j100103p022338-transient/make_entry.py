"""Assemble the draft Skydex entry for the program-1049 (COSMOS) candidate C1049_T08 from body.md, plot_series.json, the Rubin nightly
table and the fixed header below.
usage (from the project root): python skydex/cosmos-t08/make_entry.py"""
import json, math, os, yaml, pandas as pd
ID = 'roman-j100103p022338-transient'; CID = 'C1049_T08'; D = 'skydex/cosmos-t08/'; W = 'work/transients2/cosmos_t/'
series = json.load(open(D + 'plot_series.json'))
# Rubin difference fluxes of the same UT date (forced photometry served by the ALeRCE broker), errors scaled by the scatter within the night
LAM = dict(g=0.480, r=0.622, i=0.754, z=0.869)
N = pd.read_csv(W + 'rubin/%s_rubin_nightly.csv' % CID); N = N[(N.source == 'forced') & N.band.isin(list(LAM))]; N = pd.concat([N[N.date == '2026-12-08'], N[(N.date == '2026-12-07') & N.band.isin(['g', 'z'])]])
pts = [[LAM[r.band], round(r.flux_njy, 1), round(r.err_njy * max(1.0, math.sqrt(r.chi2 / max(r.n - 1, 1))), 1)] for r in N.itertuples()]
series.append(dict(label='Rubin difference flux: r, i 2026-12-08; g, z 2026-12-07 (ALeRCE)', color='#2563eb', style='points', points=sorted(pts)))
front = dict(
    id=ID, name='Roman J100103.52+022338.9',
    short_description='New point of light 0.85 arcsec from a z = 0.73 galaxy in COSMOS, absent 26 days before; also in Rubin alerts',
    claim='Candidate supernova in the COSMOS field: a stationary point source 0.85 arcsec south of a galaxy with spectroscopic redshift 0.7285, at AB 24.11 (F062) and 24.50 (F158) in the flux gained by 2026-12-08, fainter than AB 26.5 in F062 on 2026-11-12 and than 26.3 on 2026-10-24. The Rubin alert stream holds the same source from 2026-12-06 (39 alerts in r and i over three days, labelled bogus by the broker classifier); it is not on the Transient Name Server as checked through a mirror. If at the redshift of the galaxy its absolute magnitude is about -19 (inferred). One Roman date on one detector, two filters, no spectrum.',
    claim_type='independent detection of an unreported Rubin alert object', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_2026-10-24', '2026-10-24 · F062, mean of 4 exposures (N up, E left)'), ('f062_2026-11-12', '2026-11-12 · F062, mean of 4 exposures'),
        ('f062_2026-12-08', '2026-12-08 · F062, mean of 4 exposures'), ('f062_diff', 'F062 · 2026-12-08 minus the earlier dates'),
        ('f158_2026-10-24', '2026-10-24 · F158, mean of 4 exposures'), ('f158_2026-11-12', '2026-11-12 · F158, mean of 4 exposures'),
        ('f158_2026-12-08', '2026-12-08 · F158, mean of 4 exposures'), ('f158_diff', 'F158 · 2026-12-08 minus the earlier dates')]],
        cutout_label='Roman WFI, detector WFI02 · one linear stretch per filter · flagged pixels (do-not-use, cosmic-ray, hot, warm) left out · the galaxy 0.85 arcsec to the north has z = 0.7285', fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=150.264663, dec_deg=2.394148, epoch_mjd=61382.12),
    identifiers=['Roman program 1049 transient candidate C1049_T08', 'ICRS 150.264663 +2.394148', 'Rubin diaObject 171303969238286480 (ALeRCE)'],
    summary_rows=[
        dict(label='brightness', value='AB 24.11 ± 0.05 (F062), 24.50 ± 0.10 (F158)', dim='flux gained by 2026-12-08 02:53 to 03:06 UT; direct F062 24.07 ± 0.03; the F158 aperture also holds galaxy light'),
        dict(label='before', value='AB > 26.5 (F062) on 2026-11-12', dim='3 sigma; > 26.3 on 2026-10-24; 26.1 and 44.6 days earlier'),
        dict(label='detections', value='2 filters, 1 detector, 8 exposures', dim='four pixel positions; signal-to-noise 33 (F062) and 11 (F158, gained flux); one Roman date'),
        dict(label='motion', value='< 0.3 arcsec/h (Roman, 0.22 h)', dim='< 0.005 arcsec/h from 38 Rubin alert positions over 3.04 days (2 sigma); ecliptic latitude -9 deg'),
        dict(label='Rubin alerts', value='from 2026-12-06 06:55 UT', dim='r 24.0, i 23.5 on 2026-12-08; broker classifier label: bogus (0.44)'),
        dict(label='host', value='galaxy 0.85 arcsec north, z = 0.7285 (zCOSMOS)', dim='6 kpc in projection; i = 21.8; photometric redshifts 0.60 to 0.72; association inferred (chance alignment about 0.2 percent)'),
        dict(label='class', value='supernova candidate, class not known', dim='absolute magnitude about -19 at the host redshift; a Type Ia supernova before maximum fits (inferred)')],
    viewer_data=dict(export_pill='New source beside a z = 0.73 galaxy on 2026-12-08 · absent 26 days earlier · Rubin alerts from 2026-12-06',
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
         ('rubin_nightly.csv', 'Rubin fluxes per UT date and band'), ('rubin_alert_detections.csv', 'The 39 Rubin alert detections with positions'),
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
    'Rubin alert brokers (2026-12-11 23:08 to 23:16 UT): ALeRCE lists one Rubin object within 5 arcsec, diaObject 171303969238286480, 0.07 arcsec from the Roman position, 39 alert detections from 2026-12-06 06:55:07 to 2026-12-09 07:49:13 UT in r and i, broker stamp-classifier label bogus (probability 0.44). The Fink broker returns no Rubin alert within 5 arcsec (its control passed). The source is therefore already public in the Rubin alert stream, two days before the Roman date',
    'Transient Name Server, through the public copy held by the Fink broker (2026-12-11 22:43 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec; within 300 arcsec AT 2026ejm (127 arcsec, 2026-02-25) and AT 2026ajoc (299 arcsec, Rubin, 2026-11-11), neither this source. The copy holds 2,745 objects reported by Rubin in 2026 (71 with discovery dates from 2026-12-06 on); none carries this diaObject number. The Transient Name Server itself refuses scripted requests and was not queried',
    'SIMBAD and NED (2026-12-11 22:43 to 22:50 UT): the galaxy 0.8 to 0.9 arcsec north (COSMOS2015 722944; zCOSMOS 830919, spectroscopic redshift 0.7285); a second zCOSMOS entry 2.5 arcsec away (z = 0.796, listed as a galaxy pair) and a galaxy with photometric redshift 2.44 at 2.1 arcsec; nothing at the position. Gaia DR3 (5 arcsec): none. CatWISE, Legacy Surveys DR10 and Pan-STARRS: the same galaxy only',
    'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts, Chandra COSMOS-Legacy and VLA 3 GHz catalogues at IRSA (6 arcsec cones, 2026-12-11 22:52 UT): the host galaxy at 0.8 arcsec; no X-ray and no radio source; no DEIMOS redshift',
    'ZTF alerts (ALeRCE, Fink), Chandra Source Catalog 2, eROSITA-DE DR1: none',
    'Solar System (2026-12-08 03:00 UT): JPL SB-ident from the spacecraft position, 24 known objects within 0.25 deg, nearest 254 arcsec away; MPChecker (geocentric, 30 arcmin, V < 26): 75 objects, nearest 285 arcsec; MPC isolated tracklets within 0.6 deg and 3 days: none; SkyBoT: nearest 284 arcsec. The source is stationary over three days in the Rubin alerts in any case',
    'Skydex position index (commit f61701e, 438 findings, 2026-12-11 22:42 UT): no entry within 30 arcsec; the moving object roman-cosmos-distant-object-ct1 was about 170 arcsec away on that night',
    'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (HTTP 500); Lasair and the Rubin Science Platform (accounts needed); XMM archive (down); VizieR TAP (connection timed out; the COSMOS catalogues were read at IRSA instead); NOIRLab catalogue service (database error); DESI redshifts; HSC-SSP (account needed); the confidence class of the zCOSMOS redshift; Gemini and CFHT exposures of 2026-11 and all other pre-event and contemporaneous images listed by the archives (not inspected)'],
    result='Not on the Transient Name Server as checked through the mirror, and no catalogued source at the position other than the neighbouring galaxy. The same source is in the public Rubin alert stream from 2026-12-06, labelled bogus by the ALeRCE classifier. Queries were validated on known objects.')
front['reported_to'] = 'not yet'
assert len(front['short_description']) <= 120, len(front['short_description'])
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series], len(files), 'files listed')
