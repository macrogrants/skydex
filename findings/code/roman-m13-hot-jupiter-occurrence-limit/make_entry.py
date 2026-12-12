"""Assemble the draft Skydex entry for the M13 hot-Jupiter occurrence limit (null result) from body.md and plot_series.json.
usage (from the project root): python skydex/exoplanet/m13-hot-jupiter-limit/make_entry.py"""
import json, yaml
D = 'skydex/exoplanet/m13-hot-jupiter-limit/'
ID = 'roman-m13-hot-jupiter-occurrence-limit'
series = json.load(open(D + 'plot_series.json'))
for s in series: s['style'] = 'points'
front = dict(
    id=ID, name='M13 hot-Jupiter limit from 34 hours of Roman time series', batch_count=136685,
    short_description='No hot Jupiter transits among 136,685 M13 main-sequence stars in 34 h of Roman data; occurrence below 0.07 to 0.11 %',
    claim='Among 136,685 main-sequence stars of the globular cluster M13 searched in 34 hours of Roman F146 time series on two dates, no transit-shaped signal of a 0.8 to 2 Jupiter-radius companion with a period of 1 to 10 '
          'days was found other than one ambiguous grazing event. With the measured injection efficiency the fraction of stars with such a companion (periods uniform in log) is below 0.071 percent at 95 percent confidence '
          'if that event is not a planet, and below 0.112 percent if it is counted; untested allowances for grazing orientations and metal-poor stellar radii could raise these to 0.11 and 0.18 percent. '
          'The program 1092 stare and the foreground dwarfs of the LMC field are also null but not constraining (limits of 3.1 and 6.1 percent).',
    claim_type='null-result', status='candidate', kind='transiting-planet-occurrence-null-result', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutout=None, cutout_label=None, fov_arcsec=36, survey='auto', blink_surveys=[], scale_label=None, figure=None, figure_caption=None),
    coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
    identifiers=['M13 (NGC 6205), main-sequence stars with F146 of 18.6 to 24.5 within 14 arcmin of the centre', 'Roman program 1055', 'Roman program 1092 (secondary)', 'Roman program 1018 (secondary)'],
    summary_rows=[
        dict(label='searched', value='163,994 light curves, 136,685 stars', dim='M13 main sequence; 720 + 728 exposures of 66 s; 17.5 h on 2026-10-02, 16.7 h on 2026-11-04/05'),
        dict(label='survivors, main sequence', value='6: five eclipsing binaries, one ambiguous', dim='controls: single events 5 real / 1 inverted / 0 scrambled; periodic 1 / 0 / 1'),
        dict(label='efficiency', value='0.66 to 0.84', dim='0.7 to 1.4 Jupiter radii, periods 0.3 to 8 d, given a transit in the series; about 0 below 0.35 Jupiter radii'),
        dict(label='limit, 1 to 10 d', value='< 0.071 % (no detection)', dim='< 0.112 % with the ambiguous event counted; 0.8 to 2 Jupiter radii; 95 percent confidence'),
        dict(label='limit, 1 to 3 d / 3 to 10 d', value='< 0.039 % / < 0.28 %', dim='0.061 % / 0.44 % with one detection'),
        dict(label='limit, 0.4 to 1 d', value='< 0.009 %', dim='0.014 % with the ambiguous event counted (its period most likely lies here)'),
        dict(label='systematic allowance', value='up to 1.6 times weaker', dim='grazing orientations not injected (up to 1.37); metal-poor radii (about 1.18); neither tested'),
        dict(label='secondary samples', value='not constraining', dim='M13 field dwarfs < 1.2 %; program 1092 stare < 3.1 %; LMC foreground dwarfs < 6.1 %')],
    viewer_data=dict(export_pill='No hot Jupiters among 136,685 M13 stars: below 0.07 to 0.11 percent',
                     plot=dict(mode='scatter', x_label='Orbital period (days)', y_label='Fraction of injected transits recovered (transit inside the series)', x_log=True, y_ref=0,
                               legend_pos='bottom-left', series=series)))
F = 'findings/code/%s/' % ID
files = [('PREREG_2026-12-11.md', 'Search definition, cuts and threshold rule written before the survivors were read; dated thresholds, three amendments and a note on later checks'),
         ('efficiency_radius_period.csv', 'Recovered fraction against companion radius and period, with counts and errors (the plotted points)'),
         ('limit_vs_period.csv', 'Expected detections per unit occurrence and 95 percent limits by period range'),
         ('shape_dependence.json', 'Efficiency for box and limb-darkened injections and against impact parameter; share of grazing orientations'),
         ('m13_yield.txt', 'Star-weighted yields for M13 main sequence and field dwarfs'), ('s1092_yield.txt', 'The same for the program 1092 stare'), ('lmc_yield.txt', 'The same for the LMC foreground dwarfs'),
         ('m13_efficiency.txt', 'Injection-recovery tables, M13'), ('s1092_efficiency.txt', 'Injection-recovery tables, program 1092'), ('lmc_efficiency.txt', 'Injection-recovery tables, LMC foreground'),
         ('m13_cutflow_se.csv', 'M13 single events: real, inverted and scrambled counts at each cut'), ('m13_cutflow_bls.csv', 'M13 periodic search: the same'),
         ('m13_controls_se.csv', 'M13 single events: counts against threshold'), ('m13_controls_bls.csv', 'M13 periodic search: counts against threshold'),
         ('s1092_cutflow_se.csv', 'Program 1092 single events: cut flow'), ('s1092_cutflow_bls.csv', 'Program 1092 periodic: cut flow'),
         ('s1092_controls_se.csv', 'Program 1092 single events: counts against threshold'), ('s1092_controls_bls.csv', 'Program 1092 periodic: counts against threshold'),
         ('lmc_cutflow_se.csv', 'LMC foreground single events: cut flow'), ('lmc_cutflow_bls.csv', 'LMC foreground periodic: cut flow'),
         ('lmc_controls_se.csv', 'LMC foreground single events: counts against threshold'), ('lmc_controls_bls.csv', 'LMC foreground periodic: counts against threshold'),
         ('m13_survivors_single.csv', 'M13 single-event survivors with fitted depth, duration, shape and companion radius'), ('m13_survivors_periodic.csv', 'M13 periodic survivors'),
         ('s1092_survivors_single.csv', 'Program 1092 single-event survivors'), ('s1092_survivors_periodic.csv', 'Program 1092 periodic survivors'), ('lmc_survivor.csv', 'The one LMC foreground survivor'),
         ('m13_select_noext.txt', 'Post-hoc repeat of the M13 selection without the extended flag: control counts and cut flows'),
         ('m13_known.txt', 'Recovery of catalogued M13 variables by type'), ('s1092_known.txt', 'Recovery of the published program 1092 candidates'), ('lmc_known.txt', 'Recovery of OGLE eclipsing binaries at predicted times'),
         ('kepler1087_PREREG_2026-12-11.txt', 'Kepler-field recovery test: rules written beforehand'), ('kepler1087_testA_summary.txt', 'Kepler-field test A'), ('kepler1087_testB_summary.txt', 'Kepler-field test B and its controls'),
         ('systematics_summary.csv', 'Pointing and common-mode statistics per detector and date'),
         ('LITERATURE.md', 'Published results used for comparison and where each number was read'), ('skydex_match.txt', 'Skydex index: entries for the three programs and matches of every survivor'), ('arxiv_abstracts.txt', 'The abstracts as returned by the arXiv API, and the title queries'),
         ('run_all.sh', 'Command sequence'), ('run_sets.sh', 'Runs the search sets with a fixed number of workers'), ('make_entry.py', 'Assembles this entry')] + \
        [(f + '.py', l) for f, l in [('tlib', 'Detrending, box searches, injection and transit-model library'), ('01_build_lc_1092', 'Light curves of the program 1092 stare'), ('02_gaia_fields', 'Gaia DR3 boxes'),
         ('03_known_planets', 'Known planets in the footprints'), ('04_targets', 'Target populations and stellar radii'), ('05_search', 'Search, scrambled control and injections'),
         ('06_select', 'Cuts, control counts, thresholds, survivors'), ('07_efficiency', 'Injection efficiency'), ('15_yield', 'Star-weighted yield'), ('20_limit_products', 'Tables and plot series of this entry'),
         ('09_systematics', 'Per-exposure systematics'), ('10_known', 'Blind recovery of known variables'), ('11_characterise', 'Trapezoid fits and per-flux depths of survivors'),
         ('12_catalogs', 'Catalogue checks with controls'), ('common', 'Bucket and catalogue helpers of the M13 pipeline'), ('vizier', 'Catalogue query helpers')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI commissioning programs 1055 (M13: 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05), 1092 (104 F184 exposures of 2026-11-12/13) and 1018 (LMC: 864 F146 exposures of '
                                      '2026-11-17 and 2026-11-29/30): L4 per-exposure catalogues in the public bucket s3://stpubdata/roman/public/ (anonymous HTTPS, range requests); Gaia DR3 and NASA Exoplanet Archive through their public TAP services')
front['credit'] = dict(observed_by="NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay), 1092 'CAR-218: Parallels to CGI Limited HOWFSC Test' "
                                   "(PI James Rhoads) and 1018 'CAR 166: Crowded Field Time Series' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, programs 1055 (M13), 1092 and 1018', release='First public commissioning release; bucket contents as of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket.')
front['known_check'] = dict(date='2026-12-12', sources=[
    'arXiv listing API, title queries for a transit search of M13 ("M13" or "NGC 6205" with "transit"; "M13" with "planet" and "globular"): no result. A title search only, not a literature review',
    'Abstracts, through the arXiv API, of Gilliland et al. 2000 and Weldrake et al. 2005 (47 Tucanae transit nulls) and of Wright et al. 2012, Zhou et al. 2019, Gan et al. 2023 and Bryant et al. 2023 (field hot-Jupiter rates); the papers themselves were not read',
    'Skydex index (commit 1be0beb0 of 2026-12-12 00:06 UTC, 463 findings): one program-1055 entry (roman-m13-v55-period-correction, a variable-star period); one program-1092 entry (roman-1092-stare-variables, whose ten candidates were used here as positive controls); four program-1018 entries (variable stars and one brightening); no transit-search or occurrence-limit entry for these programs. Of the 34 survivors, 8 positions match rows of roman-1092-stare-variables and none matches anything else',
    'Survivors checked against AAVSO VSX (live API), SIMBAD (CfA mirror), Gaia DR3 variability, NASA Exoplanet Archive planets and TESS objects of interest, each query path confirmed on a known object',
    'NASA Exoplanet Archive box queries of every footprint for known planets and candidates: one in the M13 field (TOI-4076.01, saturated), none usable as a control',
    'NOT CHECKED: Masuda and Winn 2017, Nascimbeni et al. 2012 and Wallace et al. 2020 (queries returned nothing); SIMBAD at CDS (HTTP 404) and VizieR (timeouts) on 2026-12-11; metal-poor isochrones (MIST and PARSEC servers did not answer)'],
    result='No earlier transit search of M13 was found by title. The null results in 47 Tucanae are the closest published work; this entry adds a limit for a second cluster, on lower-mass stars and shorter periods.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), len(front['claim']), [len(s['points']) for s in series])
