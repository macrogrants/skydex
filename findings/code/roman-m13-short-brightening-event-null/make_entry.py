"""Assemble the draft Skydex entry for the M13 short-brightening null result (program 1055) from body.md and plot_series.json.
usage (from the project root): python skydex/m13null/make_entry.py"""
import json, yaml
D = 'skydex/m13null/'
ID = 'roman-m13-short-brightening-event-null'
series = json.load(open(D + 'plot_series.json'))
A = 'findings/assets/%s/' % ID
front = dict(
    id=ID, name='M13: no short symmetric brightenings in 34 hours of Roman time series',
    batch_count=344092,
    short_description='No microlensing-like brightening among 180,221 and 163,871 stars near M13; under 0.01 per star per year for 0.1 to 4 h',
    claim='A search of two Roman F146 time series of the globular cluster M13 (17.5 h on 2026-10-02 and 16.7 h on 2026-11-04/05, one exposure every 82 s) for symmetric brightenings lasting minutes to hours '
          'found none among 180,221 and 163,871 stars, with cuts frozen before the real survivors were read. The same selection applied to the inverted data finds 9 eclipses; to time-scrambled data, none. '
          'Injected point-lens events are recovered at 0.44 to 0.80 for Einstein times of 0.1 to 4 h, so events with impact parameter up to 1 occur less often than 0.006 to 0.010 per star per year '
          '(95 percent). As a microlensing constraint this excludes nothing that is expected: a dark halo made entirely of Earth-mass objects would have given 0.2 events.',
    claim_type='null-result', status='candidate', kind='short-timescale-brightening-null-result', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutout=None, cutout_label=None, fov_arcsec=36, survey='auto', blink_surveys=[], scale_label=None,
                figure=A + 'near_miss_wfi14_16873.webp',
                figure_caption='The strongest near-miss and why it is not an event (detector 14, 2026-11-04/05, star 16873, F146 20.68). Top left: the catalogue flux jumps by 45 percent in isolated exposures. '
                               'Middle: the pixel aperture and the difference image show no change at those times. Bottom: a neighbour 0.44 arcsec away; the catalogue deblending moves flux between the two. Working vetting sheet, not redrawn.'),
    coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
    identifiers=['M13 (NGC 6205) field, stars with F146 of 15.5 to 25 on all 18 detectors', 'Roman program 1055, F146 time series of 2026-10-02 and 2026-11-04/05'],
    summary_rows=[
        dict(label='events found', value='0', dim='180,221 stars on 2026-10-02 and 163,871 on 2026-11-04/05; 5.89 million star-hours'),
        dict(label='controls', value='inverted 9, scrambled 0', dim='the 9 are real eclipses seen as brightenings in the inverted data'),
        dict(label='efficiency', value='0.58 to 0.80 at 0.1 to 2 h', dim='point-lens injections, impact parameter 0 to 1; 0.44 to 0.47 at 2 to 4 h; 0.17 at 4 to 8 h; 0.11 to 0.17 at 3 to 6 min'),
        dict(label='exposure', value='2.7 to 4.7 million star-hours', dim='efficiency-weighted, Einstein times of 0.1 to 4 h'),
        dict(label='rate limit', value='< 0.006 to 0.010 per star per year', dim='95 percent: the rate giving 3.0 expected events; Einstein times of 0.1 to 4 h'),
        dict(label='lens masses probed', value='about 0.1 to 10 Earth masses', dim='inferred: lens half-way to M13 at 200 km/s; point-source assumption fails below 0.2 to 0.5 h'),
        dict(label='constraint on lens populations', value='none', dim='an all-Earth-mass dark halo predicts 0.2 events; cluster-member lenses give no point-lens event at these durations'),
        dict(label='cuts frozen', value='2026-12-11 22:49:59 UTC', dim='tuned on controls and injections; two later amendments do not touch the event selection')],
    viewer_data=dict(export_pill='No short brightening among 344,092 light curves of M13 stars · efficiency 0.6 to 0.8 at 6 min to 2 h',
                     plot=dict(mode='scatter', x_label='Einstein time of the injected point-lens event (hours)', y_label='Fraction recovered by the full selection',
                               x_log=True, y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('cutflow_E.csv', 'Real, inverted and scrambled counts at each cut'), ('cutflow_E_by_date.csv', 'The same, per date'),
         ('efficiency.txt', 'Injection-recovery tables: by width and peak height, by Einstein time and magnitude, efficiency-weighted star-hours and rate limits (and the tables of the other selections of the same search)'),
         ('lens_scale.txt', 'Conversion of Einstein times to lens masses, finite-source ratios and optical depths, with the assumptions'), ('lens_scale.csv', 'The same as a table'),
         ('near_misses.csv', 'The six strongest near-misses with catalogue and pixel-level flux changes and the reason each fails'),
         ('pixel_vetting_events.csv', 'Pixel-level vetting output for the event-list objects'), ('vetlist_event.csv', 'Fit parameters of the objects sent to pixel vetting'),
         ('survivors_D_inv.csv', 'The 9 survivors of the inverted control (eclipses)'),
         ('leftover_two_date_changes.csv', 'NOT EXAMINED: 420 stars whose flux differs between the dates'), ('leftover_one_date_sources.csv', 'NOT EXAMINED: 85 sources catalogued on one date only'),
         ('leftover_unchecked_dips.csv', 'NOT EXAMINED at pixel level: 9 single dips'),
         ('cuts_frozen_20261211T224959Z.json', 'Cuts as frozen, with the tuning history, the disclosure of what had been seen, and the dated amendments'),
         ('LITERATURE.txt', 'arXiv title and abstract queries made, records used, and what was not read'), ('datamap.txt', 'What the release contains for program 1055'),
         ('minor_tables.txt', 'Precision against magnitude, astrometry check, per-detector data map, survivor lists of the real and scrambled samples, loose-dip cut flow, and the control and injection counts printed at each tuning step'),
         ('plot_series.json', 'The plotted points'), ('make_entry.py', 'Assembles this entry'), ('run_all.sh', 'Command sequence'), ('cuts.json', 'Cuts file read by the scripts')] + \
        [(f + '.py', l) for f, l in [('common', 'Bucket access and shared constants'), ('calcut', 'Range-request reader for calibrated images'), ('vizier', 'Catalogue query helpers'), ('pixlib', 'Cutouts, aperture and difference photometry'),
         ('perlib', 'Light-curve access and sinusoid fits'), ('lcsearch', 'Detrending, triggers, point-lens and flare fits'), ('01_build_lc', 'Light-curve matrices from the per-exposure catalogues'), ('01b_quicklook', 'First look at precision'),
         ('03_search', 'Per-set search with inverted, scrambled and reversed controls and injections'), ('03_run_all', 'Runs the 36 sets'), ('04_select', 'Applies the frozen cuts; cut flow'), ('04b_tune', 'Tuning on controls and injections only'),
         ('05_startable', 'Star table'), ('05b_efficiency', 'Injection efficiency, star-hours and rate limits'), ('07_vet', 'Pixel-level vetting of events, including the moving-object test'), ('08_datamap', 'Data map'),
         ('18_lens_scale', 'Lens masses and optical depths'), ('20_null_assets', 'Plot series, near-miss table and leftover lists of this entry'), ('12b_inline_tables', 'Table steps first typed inline, collected so they can be re-run: dip by-catch, Gaia short-period check, Skydex columns, leftover lists'), ('19_entry_bundle', 'Collects the attached files')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI commissioning program 1055 (M13), 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05: L4 per-exposure catalogues and, for the vetting, L2 calibrated images in the public bucket '
                                      's3://stpubdata/roman/public/1055/ (anonymous HTTPS, range requests). The light-curve matrices (14 GB) are rebuilt by steps 1 to 3 and are not attached.')
front['credit'] = dict(observed_by="NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1055 (M13)', release='First public commissioning release; bucket contents as of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket.')
front['known_check'] = dict(date='2026-12-12', sources=[
    'arXiv listing interface, title and abstract queries (22 queries; list in LITERATURE.txt): "M13" or "NGC 6205" with "microlensing": no record. A title-and-abstract search only, not a literature review; the papers themselves were not read',
    'Abstracts read through that interface: Paczynski 1994 (astro-ph/9407096), Gaudi 2002 (astro-ph/0108301), Sahu, Anderson and King 2002 (astro-ph/0112264), Pietrukowicz et al. 2005 (astro-ph/0509797) and 2012 (1112.0562), '
    'Kains et al. 2016 (1605.03580) and 2018 (1810.01417), Kiroglu et al. 2022 (2111.14866); all concern M22 or 47 Tucanae or rate predictions',
    'Skydex index (commit e307c097 of 2026-12-12 03:22 UTC, 500 findings): four program-1055 entries (roman-m13-v55-period-correction, roman-j164117-363601-transit-like-eclipses, roman-m13-hot-jupiter-occurrence-limit, '
    'roman-wise-infrared-excess-dimming-null); none is a search for short brightenings',
    'The six near-miss positions (2026-12-12): no entry within 1 to 2.5 arcsec, the radius depending on the catalogue, in the Clement catalogue, VSX, GCVS, Gaia DR3 variability, SIMBAD, ZTF (Chen et al. 2020), ATLAS (Heinze et al. 2018), '
    'Kopacki et al. 2003, Pan-STARRS RR Lyrae, Catalina, Chandra CSC2, 4XMM-DR13 or the Skydex index, each path confirmed on a known object; '
    'Transient Name Server checked through the public copy held by the Fink broker (control AT 2026amvp returned): nothing within 5 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'NOT CHECKED: Sahu et al. 2001 (Nature; known here only through the abstracts that discuss it); journals without arXiv records; full-text search services; the bulge-survey literature on free-floating planets; '
    'no query for known minor planets at the near-miss positions and times'],
    result='No earlier short-brightening or microlensing search of M13 was found by title and abstract. Short events once reported toward M22 were withdrawn by their authors as cosmic rays; the one confirmed cluster lens (M22) lasted 15.9 days. '
           'This entry adds a rate limit for a second cluster at durations of minutes to hours; it is not a competitive microlensing constraint.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), len(front['claim']), [len(s['points']) for s in series], len(files), 'files listed')
