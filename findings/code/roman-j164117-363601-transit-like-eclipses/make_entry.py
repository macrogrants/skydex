"""Assemble the draft Skydex entry for the M13 transit-like signal (program 1055, wfi12 star 1850 / wfi15 star 6072)
from body.md and plot_series.json.  usage (from the project root): python skydex/exoplanet/m13-transit-candidate/make_entry.py"""
import json, yaml
D = 'skydex/exoplanet/m13-transit-candidate/'
ID = 'roman-j164117-363601-transit-like-eclipses'
series = json.load(open(D + 'plot_series.json'))
col = ['#94a3b8', '#60a5fa', '#dc2626']
for s, c in zip(series, col): s['color'] = c; s['style'] = 'points'
A = 'findings/assets/%s/' % ID
front = dict(
    id=ID, name='Roman J164117.35+363601.5',
    short_description='M13 main-sequence star dims 8.5% for 55 min, twice, 33 d apart: grazing M-dwarf pair likely; companion at least 1.2 RJ',
    claim='A main-sequence star of the globular cluster M13 (F146 AB 21.9, about 0.44 solar radii) dims by 8.5 percent for 0.9 hours in two Roman time series 33.2388 days apart, on two detectors and on the star '
          'at pixel level. The most likely explanation is a grazing eclipsing pair of M dwarfs; what cannot be excluded is a transit-like signal from a planet-size companion candidate of at least 1.24 ± 0.19 '
          'Jupiter radii (no mass measured; period known only as 33.2388 d / N). The first event passed a search registered in advance; the second was found outside the registered sample, by looking the star up.',
    claim_type='new discovery', status='candidate', kind='transit-like-eclipse-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[
        dict(src=A + 'direct_out_of_transit.webp', label='F146 · mean of 39 exposures outside the event, 2026-11-04 (N up, E left)'),
        dict(src=A + 'direct_in_transit.webp', label='F146 · mean of 24 exposures inside the event, same stretch'),
        dict(src=A + 'difference_out_minus_in.webp', label='Difference, outside minus inside · white = light missing during the event')],
        cutout_label='Roman WFI F146 · staring visit of 2026-11-04 · the star is at the centre · the speck 2.7 arcsec away in the difference image is a flickering detector pixel flagged by the pipeline, not a source',
        fov_arcsec=8.0, scale_label='1" (9.5 Roman pixels)'),
    coords=dict(ra_deg=250.322290, dec_deg=36.600407, epoch_mjd=61348.79345),
    identifiers=['Roman program 1055 wfi12 star 1850 (2026-10-02)', 'Roman program 1055 wfi15 star 6072 (2026-11-04)', 'ICRS 250.322290 +36.600407',
                 'M13-R257646 (the project\'s M13 variable-star list)'],
    summary_rows=[
        dict(label='dip', value='8.5 ± 0.4 % for 0.90 ± 0.03 h', dim='F146; mid-events 2026-10-02 13:17:16 and 2026-11-04 19:02:34 UTC'),
        dict(label='star', value='F146 AB 21.9', dim='M13 main sequence by colour; 0.44 ± 0.07 solar radii (inferred)'),
        dict(label='companion radius', value='≥ 1.24 ± 0.19 Jupiter radii', dim='lower limit; grazing geometry allowed, so no upper limit'),
        dict(label='period', value='33.2388 d / N, N = 1 to 83', dim='not determined; longer than 9.6 h; 0.40 to 1.07 d fit the stellar density'),
        dict(label='secondary eclipse', value='< 1.0 % (3 sigma)', dim='tested for periods of 9.61 to 18.13 h only'),
        dict(label='second filter', value='none', dim='both events fall in the F146 series; no other Roman program covers the star'),
        dict(label='registration', value='first event registered, second not', dim='second event lost to a star-level flag; recovered by lookup and a post-hoc repeat'),
        dict(label='most likely', value='grazing M-dwarf binary', dim='a judgment; a substellar companion is not excluded')],
    viewer_data=dict(export_pill='8.5 percent dip for 55 minutes · seen twice, 33.24 days apart',
                     plot=dict(mode='timeseries', x_label='Hours from mid-event (each date centred on its own event)', y_label='Fractional flux change (F146, 0.2 arcsec aperture)',
                               y_ref=0, legend_pos='bottom-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('lightcurve.csv', 'Light curves of both dates in three flux measures (the plotted points come from this table)'),
         ('PREREG_2026-12-11.md', 'Search definition, cuts and threshold rule written before the survivors were read, with dated thresholds and amendments'),
         ('m13_cutflow_se.csv', 'Real, inverted and scrambled counts at each cut'), ('m13_controls_se.csv', 'Control counts against threshold'),
         ('survivors_characterised.csv', 'All single-event survivors of the M13 search with fitted depth, duration and shape'),
         ('c1850_fit.json', 'Joint limb-darkened fit: chi-square profile in radius ratio, grazing and non-grazing solutions, mid-times'),
         ('c1850_aliases.csv', 'Allowed periods (event spacing / N), which are excluded by a missing event, and the stellar density each needs'),
         ('c1850_secondary.csv', 'Depth at half a period from the events for each allowed period'), ('c1850_sinusoid.csv', 'Sinusoid amplitude at the event spacing'),
         ('c1850_edge_aliases.csv', 'Shortest aliases: partial eclipses at the edges of the series'),
         ('c1850_dithered_f146.csv', 'Per-exposure photometry in the dithered F146 blocks, baseline and mid-event controls'), ('c1850_dithered_f146_summary.csv', 'Block means'),
         ('c1850_dithered_f146_aliases.csv', 'Dithered block against each short alias'),
         ('c1850_periodic_check.json', 'Sinusoid at the period given in the M13 variable list, with and without the dip'),
         ('c1850_bracket_blocks.json', 'Times of the multi-filter blocks relative to the events and date-to-date flux ratios against comparison stars'),
         ('c1850_sed_radius.json', 'Black-body radius check and colour offsets from the cluster main sequence'),
         ('pixvet_2026-10-02.json', 'Pixel-level photometry and difference-image centroid, first date'), ('pixvet_2026-11-04.json', 'The same, second date'),
         ('fit_figure.png', 'Light curves with the fitted models'),
         ('m13_efficiency.txt', 'Injection-recovery tables'), ('m13_m13_ms_eff_radius_period.csv', 'Efficiency against companion radius and period'), ('m13_yield.txt', 'Star-weighted expected detections and occurrence limits'),
         ('catalog_matches.csv', 'Catalogue matches for every survivor'), ('catalog_query_log.csv', 'Every catalogue query with time, status and control result'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with its control'), ('skydex_match.txt', 'Skydex index match'),
         ('assets.json', 'Metadata of the cutouts'), ('run_all.sh', 'Command sequence'), ('run_sets.sh', 'Runs the search sets with a fixed number of workers'), ('make_entry.py', 'Assembles this entry')] + \
        [(f + '.py', l) for f, l in [('tlib', 'Detrending, box searches, injection and transit-model library'), ('04_targets', 'Target populations and stellar radii'), ('05_search', 'Search, scrambled control and injections'),
         ('06_select', 'Cuts, control counts, thresholds, survivors'), ('07_efficiency', 'Injection efficiency'), ('15_yield', 'Star-weighted yield'), ('08_pixvet', 'Pixel-level vetting'), ('09_systematics', 'Per-exposure systematics'),
         ('10_known', 'Blind recovery of known variables'), ('11_characterise', 'Trapezoid fits and per-flux depths'), ('12_catalogs', 'Catalogue checks with controls'), ('13_fit_candidate', 'Joint fit, period aliases, secondary search'), ('16_periodic_check', 'Test of the listed 10.5-hour period'), ('17_bracket_blocks', 'Bracketing multi-filter blocks'),
         ('18_dithered_f146', 'Photometry in the dithered F146 blocks'), ('18b_dithered_aliases', 'Aliases against the dithered block'), ('19_sed_radius', 'Radius and colour check'),
         ('21_edge_aliases', 'Aliases against the edges of the series'), ('01_build_lc_1092', 'Light curves of the program 1092 stare'), ('02_gaia_fields', 'Gaia DR3 boxes'), ('03_known_planets', 'Known planets in the footprints'),
         ('common', 'Bucket and catalogue helpers of the M13 pipeline'), ('calcut', 'Cutouts from calibrated images'), ('vizier', 'Catalogue query helpers'), ('tns_mirror', 'Cone search of the Fink copy of the Transient Name Server catalogue'),
         ('14_entry_assets', 'Cutouts and plot series for this page')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI commissioning program 1055 (M13), 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05: L4 per-exposure catalogues and L2 calibrated images in the public bucket '
                                      's3://stpubdata/roman/public/1055/ (anonymous HTTPS, range requests)')
front['credit'] = dict(observed_by="NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1055 (M13)', release='First public commissioning release; bucket contents as of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'AAVSO VSX (live API; control M13 V1 returned): no match within 3 arcsec',
    'SIMBAD (CfA mirror of the TAP service; control M13 V1 returned): no object within 3 arcsec',
    'Gaia DR3 (control: the eclipsing binary Gaia DR3 1328105390891312896 returned): no source within 2 arcsec, so no variability record',
    'NASA Exoplanet Archive, confirmed planets and TESS objects of interest (box queries; controls HAT-P-7 b and TOI-4076.01 returned): none within 3 arcsec',
    'Compilation of 693 M13 variables from the Clement catalogue, VSX, SIMBAD, Gaia DR3 and the ATNF pulsar list (the project\'s local copy): nearest entry 173 arcsec away',
    'Transient Name Server, through the public copy held by the Fink broker (current to 2026-12-10; control AT 2026amvp returned): nothing within 30 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'Skydex position index (commit 1be0beb0 of 2026-12-12 00:06 UTC, 463 findings): no entry within 30 arcsec; the only program-1055 entry, roman-m13-v55-period-correction, is a different star',
    'Checked by the project\'s M13 variable-star search against its own downloaded tables, none within 1 to 3 arcsec: GCVS, ZTF periodic variables (Chen et al. 2020), ATLAS variables (Heinze et al. 2018), Catalina (Drake et al. 2014), Pan-STARRS RR Lyrae (Sesar et al. 2017), Kopacki et al. 2003, Chandra CSC2, 4XMM-DR13',
    'Other Roman programs: none of the other 52 in the release covers the star (first pointings of all 53; exposure footprints of 44)',
    'NOT CHECKED: SIMBAD at CDS (HTTP 404 on 2026-12-11; the CfA mirror was used instead); the VizieR copy of VSX and any other VizieR table (timeouts); published Hubble time-series studies of M13, which cover the core and not this star 9.7 arcmin out, were not searched by position'],
    result='No catalogued variable, planet candidate, transient or Skydex entry at this position in the catalogues that could be reached.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), len(front['claim']), [len(s['points']) for s in series])
