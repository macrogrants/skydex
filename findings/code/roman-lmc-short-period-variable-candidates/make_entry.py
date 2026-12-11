"""Assemble the Skydex batch entry for the LMC short-period variable candidates from body.md, plot_series.json and assets.json.
usage (from the project root): python skydex/lmcvar/roman-lmc-short-period-variable-candidates/make_entry.py"""
import json, os, yaml
ID = 'roman-lmc-short-period-variable-candidates'; D = 'skydex/lmcvar/%s/' % ID; W = 'work/lmcvar/'
series = json.load(open(D + 'plot_series.json')); meta = json.load(open(D + 'assets.json')); N = meta['n_uncatalogued']; dA = meta['by_dateA']
assert N == 16978 and dA['C'] == 7028 and dA['N'] == 4904 and dA['-'] == 5046
# short record of the Transient Name Server mirror run on every catalogue position (the full per-position output is 1.8 MB)
t = open(W + 'sel/tns_mirror_all.txt').read().splitlines(); body = [l for l in t if not l.startswith('#')]
nz = [l for l in body if ': 0 within' not in l]
open(D + 'tns_mirror_summary.txt', 'w').write('\n'.join([t[0], '%d catalogue positions (periodic and eclipse-event stars) searched within 5 arcsec; %d with no object; %d with an object' % (len(body), len(body) - len(nz), len(nz))] + nz +
                                                    ['', 'control:'] + open(W + 'sel/tns_mirror_control.txt').read().splitlines()) + '\n')
A = 'findings/assets/%s/' % ID; cut = []
txt = {'RLMCV 03-062925': 'delta Scuti-like, 1.336 h, 29 % peak to peak, F146 22.1', 'RLMCV 09-051071': 'contact binary-like, orbital period 9.22 h, 52 % deep, F146 22.3',
       'RLMCV 17-017797': 'unclassified, 8.40 h, 22 %, F146 20.7', 'RLMCV 16-014835': 'red star, rotation or ellipsoidal-like, 7.31 h, 8.5 %, F146 20.5'}
for im in meta['cutouts']['images']:
    cut.append(dict(src=A + im['files'][0], label='%s · %s · mean of %d F146 exposures' % (im['id'], txt[im['id']], im['n_exposures'])))
    cut.append(dict(src=A + im['files'][1], label='%s · where the periodic signal is: amplitude at the catalogue period in each pixel, in units of its noise (peak %.0f)' % (im['id'], im['amp_map_max_sn'])))
lead = meta['cutouts']['images'][0]
front = dict(
    id=ID, name='Short-period variable star candidates in the Roman LMC time series', batch_count=N,
    short_description='16,978 uncatalogued periodic variable star candidates toward the LMC from one night of Roman F146 imaging',
    claim='16,978 stars toward the Large Magellanic Cloud vary periodically (periods 5 minutes to 19 hours, F146 AB 16 to 24) in the Roman WFI F146 time series of 2026-11-29/30 and are in none of the variable-star catalogues queried: 7,028 show the same period on 2026-11-17, 4,904 were measured then and did not confirm, 5,046 could not be measured then. They are periodic variable candidates; the classes (delta Scuti-like 10,990, contact binary-like 1,763, detached eclipsing-like 771, rotation or ellipsoidal-like 1,362, RR Lyrae-like 5, unclassified 2,087) are photometric only. In a random pixel-level sample 154 of 166 catalogue stars (92.8 percent) are confirmed on the star under the final rule, which was amended after pixel results had been seen (90.4 percent before the last amendment); a time-shuffled control yields 5 false detections against 18,496.',
    claim_type='new discovery', status='candidate', kind='variable-star-candidates', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=cut, cutout_label='Roman WFI F146, program 1018 · four example stars, each as a mean image and as a map of the periodic signal · detector orientation (not north-up) · 15 native pixels across',
                fov_arcsec=1.65, scale_label='0.5" (4.5 Roman pixels)'),
    coords=dict(ra_deg=lead['ra'], dec_deg=lead['dec'], epoch_mjd=61374.4168),
    identifiers=['RLMCV dd-ssssss (own labels: detector and reference-star number; see the periodic_*.csv tables)', 'lead cutout star RLMCV 03-062925, ICRS 79.739327 -69.362056',
                 'field centre near ICRS 80.2 -69.5 (positions span RA 79.39 to 81.16, Dec -69.99 to -69.11), 18 detectors'],
    summary_rows=[
        dict(label='candidates', value='16,978 uncatalogued periodic stars', dim='of 17,468 periodic stars found among 1,462,535 searched; 490 already catalogued'),
        dict(label='second date', value='7,028 confirmed · 4,904 not confirmed · 5,046 not measurable', dim='2026-11-17, a third as long; status is a column, not a cut'),
        dict(label='pixel-level purity', value='154 of 166 (92.8 %)', dim='final rule, amended after seeing pixel results; 150 of 166 before the last amendment'),
        dict(label='false alarms', value='5 expected', dim='time-shuffled light curves passing all rules, against 18,496 real'),
        dict(label='classes', value='10,990 delta Scuti-like', dim='1,763 contact, 771 detached, 1,362 rotation or ellipsoidal, 5 RR Lyrae-like, 2,087 unclassified; photometric only'),
        dict(label='periods', value='5 min to 19 h', dim='median 2.7 h; median peak-to-peak amplitude 1.3 %'),
        dict(label='also listed', value='2,074 eclipse-event stars', dim='dips without a period; 1,842 uncatalogued; not in the count')],
    viewer_data=dict(export_pill='16,978 periodic variable candidates · Roman WFI F146 · LMC',
                     plot=dict(mode='scatter', x_label='Period (hours; orbital period for the two eclipsing classes)', y_label='F146 magnitude (AB)', x_log=True, invert_y=True, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('periodic_dsct_dateA_confirmed.csv', 'Catalogue: delta Scuti-like, same period on date A'), ('periodic_dsct_dateA_not_confirmed.csv', 'Catalogue: delta Scuti-like, measured on date A and not confirmed'),
         ('periodic_dsct_dateA_not_measurable.csv', 'Catalogue: delta Scuti-like, not measurable on date A'), ('periodic_ew.csv', 'Catalogue: contact binary-like'), ('periodic_ea.csv', 'Catalogue: detached eclipsing-like'),
         ('periodic_rot_ell.csv', 'Catalogue: rotation or ellipsoidal-like'), ('periodic_rrl.csv', 'Catalogue: RR Lyrae-like (nearly all already known)'), ('periodic_uncl.csv', 'Catalogue: unclassified'),
         ('eclipse_events.csv', 'Second table: 2,074 stars with eclipse-like dips and no period'),
         ('positions_periodic.csv', 'Positions, class code and magnitude of all 17,468 periodic stars'), ('positions_eclipse_events.csv', 'Positions of the eclipse-event stars'),
         ('dateA_expected_but_not_confirmed.csv', 'The 446 stars that date A had the sensitivity to confirm and did not'),
         ('highlights.csv', 'Seven stars examined individually'), ('rejected_periodic.csv', 'Removed by rule: neighbour copies and aperture/PSF mismatches'),
         ('slow_variables.csv', 'Stars whose strongest variation is slower than 8.5 h (not in the catalogue, unvetted)'), ('dips_dateA_only_unvetted.csv', 'Dips seen on date A only (unvetted)'),
         ('plot_series.json', 'The plotted points (a random subsample per class, seed 20261211)'), ('assets.json', 'Counts and metadata of the cutouts'),
         ('CUTS.md', 'Rules written before the search, with eight dated amendments'),
         ('summary_cutflow.csv', 'Real, time-shuffled and block-shuffled counts at each rule'), ('summary_classes.csv', 'Counts by class'), ('summary_dateA_summary.csv', 'Date-A confirmation and mismatched-frequency control'),
         ('summary_purity.csv', 'Pixel-level purity by class, magnitude, amplitude, period, strength and date-A status'), ('summary_xmatch_catalogs.csv', 'Recovery of catalogued variables by catalogue and class'),
         ('summary_dips_cutflow.csv', 'Dip table cut-flow with the inverted control'), ('summary_eff_sin_mag_amp.csv', 'Injection recovery: sinusoids by magnitude and amplitude'),
         ('summary_eff_sin_period_amp.csv', 'Injection recovery: sinusoids by period and amplitude'), ('summary_eff_sin_snr.csv', 'Injection recovery by signal-to-noise'),
         ('summary_eff_ecl_mag_depth.csv', 'Injection recovery: eclipses by magnitude and depth'), ('summary_eff_ecl_period_depth.csv', 'Injection recovery: eclipses by period and depth'),
         ('summary_known_by_mag.csv', 'Fraction already catalogued by magnitude'), ('summary_known_by_mag_amp.csv', 'Fraction already catalogued by magnitude and amplitude'),
         ('summary_spikes.csv', 'Frequency bins with excess detections (pointing pattern)'), ('summary_skydex_matches.csv', 'Catalogue positions within 5 arcsec of a position in the Skydex index'),
         ('catalog_query_log.csv', 'External catalogue queries: time, service, rows'), ('tns_mirror_summary.txt', 'Transient Name Server check through the Fink mirror on all positions, with the control'),
         ('run_all.sh', 'Command sequence'), ('make_assets.py', 'Cutouts, plot subsample and position files'), ('make_entry.py', 'Assembles this entry'), ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue')] + \
        [(f + '.py', l) for f, l in [('vlib', 'Shared library: masks, detrending, periodogram, nuisance model'), ('extcat', 'Catalogue readers'), ('01_search', 'Detrending, periodogram, shuffles, dip filter, injections'),
         ('02_fetch_catalogs', 'External catalogues'), ('03_colors', 'Colours from program 1006'), ('03b_colors_fill', 'Colours, second pass'), ('04_select', 'Thresholds, cut-flow, date-A test, efficiency'),
         ('05_dips', 'Eclipse-like dips'), ('06_pixphot', 'Pixel stamps from the calibrated images'), ('06b_targets', 'Pixel-sample targets'), ('07_pixverify', 'Pixel-level verification'), ('07b_localise', 'Localisation'),
         ('07c_dipverify', 'Pixel-level verification of dips'), ('08_features', 'Light-curve features'), ('09_xmatch', 'Catalogue cross-match with controls'), ('10_classify', 'Classes'), ('11_highlights', 'Individual objects'),
         ('12_deliver', 'Catalogue files (column descriptions at the top)'), ('13_figures', 'Figures'), ('14_purity', 'Purity tables')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs="Roman WFI program 1018 (CAR 166: Crowded Field Time Series): 648 F146 exposures of 2026-11-29/30 and 216 of 2026-11-17, L4 per-exposure catalogues and L2 calibrated images; program 1006 for colours; public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. OGLE-III and OGLE-IV variable-star collections, Gaia DR3 variability tables, AAVSO VSX, EROS-2, MACHO, VMC and SIMBAD for the cross-match.")
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 'CAR 166: Crowded Field Time Series' (PI Thomas Barclay), with program 1006 for colours; data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1018 (LMC crowded-field time series)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'Method: every catalogue was matched to all 1,462,535 searched stars within 1.0 arcsec (0.5 arcsec for OGLE) after removing the median offset; a counterpart must be the brightest Roman star in the radius with a compatible magnitude or have an agreeing period. Every path returned the same control star (OGLE-LMC-RRLYR-12118). Chance matches were measured by displacing each catalogue 10 arcsec. A star with a counterpart in any catalogue below is excluded from the count of 16,978',
    'OGLE-IV Collection of Variable Stars (files copied from the OGLE archive 2026-12-11 13:14 UT): 2,399 variables in the footprint, 443 matched to periodic stars; chance matches 4',
    'OGLE-III catalogues of delta Scuti, RR Lyrae, eclipsing, long-period, double-periodic and R CrB stars (ogle.astrouw.edu.pl, 19:38 UT): 4,534 in the footprint, 244 matched; chance matches 15. These files carry no periods',
    'Gaia DR3 variability tables (ESA archive, 19:39 UT): 2,507 in the footprint, 118 matched; chance matches 3',
    'AAVSO VSX (VizieR B/vsx at the IDIA mirror, 19:42 UT): 2,667 in the footprint, 119 matched; chance matches 9',
    'EROS-2 periodic variables, Kim et al. 2014 (VizieR J/A+A/566/A43, IDIA mirror, 19:42 UT): 2,134 in the footprint, 114 matched; chance matches 3',
    'MACHO variables and the MACHO eclipsing-binary lists of Faccioli et al. 2007 and Derekas et al. 2007 (VizieR, IDIA mirror, 19:42 UT): 901 in the footprint, 34 matched; chance matches 2',
    'VMC RR Lyrae (Cusano et al. 2021) and Cepheids (Ripepi et al. 2022) (VizieR, IDIA mirror, 19:43 to 19:47 UT): 305 in the footprint, 52 matched; chance matches 0',
    'SIMBAD, all objects with a variable-star type in the field (TAP at the CfA mirror, 19:43 UT): 6,168 in the footprint, 250 matched; chance matches 32',
    'Transient Name Server, checked through the Fink mirror (current to 2026-12-10; control AT 2026amvp returned): none of the 19,542 catalogue positions (periodic and eclipse-event stars) has an object within 5 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'Skydex position index (commit bc60130, 449 findings, 38,108 positions; 5 arcsec): no catalogue star is the subject of an existing entry. Four coincide with rows of the candidate and control tables attached to roman-j052226-692032-hour-long-brightening (an earlier search of the same light curves by the same group); one lies 2.9 arcsec from roman-lmc-15min-ir-variable and is a different star; three lie within 5 arcsec of telescope pointing centres listed in roman-eight-distant-mover-candidates',
    'NOT CHECKED: VizieR and SIMBAD at Strasbourg (unreachable; mirrors used instead). Two VMC tables whose first query failed were re-read under other table names; the Cepheid table J/MNRAS/512/563/table1 and the RR Lyrae table J/MNRAS/504/1/table1 returned nothing on any mirror. OGLE-IV photometric maps, ASAS-SN, ATLAS, TESS and ZTF variable lists, and the literature of individual HST fields in the LMC were not queried. The full-field Gaia source table came back truncated and was not used'],
    result='490 of the 17,468 periodic stars have a catalogue counterpart and are listed with it; the other 16,978 have none in the catalogues above. Recovery of known variables is high where they are in range (OGLE-IV delta Scuti 188 of 202, RR Lyrae 173 of 187) and low for Gaia DR3 eclipsing and delta Scuti candidates, most of which are constant in these data.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), sum(len(s['points']) for s in series), len(cut), os.path.getsize(D + ID + '.md'))
