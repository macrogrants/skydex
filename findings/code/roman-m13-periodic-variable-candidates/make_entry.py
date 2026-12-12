"""Assemble the draft Skydex entry for the M13 variable-star candidates (program 1055) from body.md, the object tables of
15_entry_tables.py and plot_series.json.  usage (from the project root): python skydex/m13var/make_entry.py"""
import json, os, yaml
import numpy as np, pandas as pd
D = 'skydex/m13var/'
ID = 'roman-m13-periodic-variable-candidates'
obj = pd.read_csv(D + 'objects.csv'); rec = pd.read_csv(D + 'independent_recoveries.csv')
ps = json.load(open(D + 'plot_series.json')); series = ps['series']
meta = json.load(open(D + 'assets.json'))
NA = int((obj.tier == 'A').sum()); NB = int((obj.tier == 'B').sum()); NC = int((obj.tier == 'C').sum()); N = len(obj); NP = int(obj.period_measured.sum())
assert (N, NA, NB, NC, NP, len(rec)) == (27, 11, 6, 10, 17, 5), (N, NA, NB, NC, NP, len(rec))


def short(s):
    for a, b in (('SX Phe-like', 'SX Phe-like'), ('short-period sinusoid', 'short sinusoid, nature open'), ('contact or ellipsoidal', 'contact or ellipsoidal binary'), ('detached eclipsing', 'detached eclipsing'),
                 ('eclipsing (deep minima)', 'eclipsing, deep'), ('other: sinusoidal', 'other: sinusoid of 2.5 h or more'), ('other: variation', 'other: slow, no period')):
        if s.startswith(a): return b
    return s


def fnum(v, n=2): return '–' if not np.isfinite(v) else f'{v:.{n}f}'


def table(T):
    L = ['| Name | RA, Dec (deg) | F146 | Period (min) | Semi-amplitude, date 0 / date 1 (%) | Minima, date 0 / date 1 (%) | Shape | Member | Neighbour | Pixel S/N | Next alias |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in T.itertuples():
        if r.period_measured:
            p = f'{r.P_orbital_or_pulsation_min:.2f} ± {r.e_P_orbital_or_pulsation_min:.2f}' + (' (2 × the periodogram period)' if r.two_p else '')
            mn = ' / '.join((f'{fnum(getattr(r, f"depth1_pct_d{d}"), 1)} and {fnum(getattr(r, f"depth2_pct_d{d}"), 1)}' if np.isfinite(getattr(r, f'depth1_pct_d{d}')) else '–') for d in (0, 1)) if r.two_p else '–'
        else:
            p = 'not measured'; mn = '–'
            if r.name == 'M13-R235681': mn = 'one eclipse per date: 29.8 / 26.9'
        sa = ' / '.join(fnum(getattr(r, f'semiamp_pct_d{d}')) for d in (0, 1))
        nn = [getattr(r, f'nn_arcsec_d{d}') for d in (1, 0)]; nn = next((x for x in nn if np.isfinite(x)), np.nan)
        px = ' / '.join(fnum(getattr(r, f'pix_snr_d{d}'), 1) for d in (0, 1))
        al = fnum(r.next_alias_dchi2, 1) if r.period_measured and np.isfinite(r.next_alias_dchi2) else '–'
        mem = {'member': 'yes', 'nonmember': 'no', 'no_pm': 'no Gaia motion'}[r.pm_member]
        L.append(f'| {r.name} | {r.ra:.5f}, +{r.dec:.5f} | {r.f146:.2f} | {p} | {sa} | {mn} | {short(r.shape)} | {mem} | {nn:.2f}", blend risk {r.blend_risk} | {px} | {al} |')
    return '\n'.join(L)


def rectable(T):
    L = ['| Name | F146 | Period here (min) | Minima, date 0 / date 1 (%) | Row in the published tables | What this search adds |', '|---|---|---|---|---|---|']
    add = {'M13-R035845': 'an orbital period (published row: one 4.2 % event, no period)', 'M13-R230405': 'nothing new: this is the catalogued Gaia DR3 eclipsing binary 1328105390891312896 (0.5582 d = 803.9 min), used as a control',
           'M13-R220662': 'an orbital period (published row: one 13.5 % event, no period)', 'M13-R257646': 'nothing: cross-reference only; it is the subject of roman-j164117-363601-transit-like-eclipses',
           'M13-R390552': 'an independent period (published: 3.3046 h = 198.28 min) and the unequal alternate eclipses (35.5 and 30.0 %)'}
    for r in T.itertuples():
        row = r.skydex_published_rows.split(': ')[-1] if isinstance(r.skydex_published_rows, str) else ''
        p = 'not measured (one eclipse per date)' if r.name == 'M13-R257646' else f'{r.P_orbital_or_pulsation_min:.1f} ± {r.e_P_orbital_or_pulsation_min:.1f}'
        mn = ' / '.join((f'{fnum(getattr(r, f"depth1_pct_d{d}"), 1)} and {fnum(getattr(r, f"depth2_pct_d{d}"), 1)}' if np.isfinite(getattr(r, f'depth1_pct_d{d}')) else '–') for d in (0, 1))
        L.append(f'| {r.name} | {r.f146:.2f} | {p} | {mn} | {row} | {add[r.name]} |')
    return '\n'.join(L)


body = open(D + 'body.md').read()
for k, v in (('{{TABLE_A}}', table(obj[obj.tier == 'A'])), ('{{TABLE_B}}', table(obj[obj.tier == 'B'])), ('{{TABLE_C}}', table(obj[obj.tier == 'C'])), ('{{TABLE_REC}}', rectable(rec))):
    assert k in body, k
    body = body.replace(k, v)
assert '{{' not in body

A = 'findings/assets/%s/' % ID
lab = {'r037922': 'M13-R037922 (F146 18.5, 5.60 h binary)', 'r164440': 'M13-R164440 (F146 17.9, 57.85 min)', 'r370521': 'M13-R370521 (F146 20.9, 5.56 h binary, one date)', 'r344388': 'M13-R344388 (F146 22.8, 64.9 min, one date)'}
cut = []
for im in meta['images']:
    t = im['file'].split('_')[0]; n = f"{im['n_bright']} + {im['n_faint']}"
    cut.append(dict(src=A + im['file'], label=lab[t] + (f' · F146 mean of {n} exposures' if im['file'].endswith('mean.webp') else f' · brightest-phase minus faintest-phase mean ({n} exposures) · white = light that varies')))
front = dict(
    id=ID, name='M13 field: 27 variable-star candidates from two Roman time series',
    batch_count=N,
    short_description='27 uncatalogued variable-star candidates near M13 in Roman 82-second photometry; 17 have periods of 31 min to 8.5 h',
    claim=f'Two Roman F146 time series of the globular cluster M13 (17.5 h on 2026-10-02 and 16.7 h on 2026-11-04/05) contain {N} variable-star candidates that are in none of the variable-star catalogues '
          f'that could be queried and are not rows of earlier Skydex tables: {NA} seen on both dates and confirmed on the star in the pixels, {NB} seen on one date and confirmed on the star in the pixels, and {NC} seen '
          f'on both dates in the catalogue photometry but not localised. {NP} have a measured period (31 min to 8.5 h); the other 10 vary on both dates without a period that a 17-hour series can fix. '
          'The clearest is a 5.60-hour binary with minima of 19 and 16 percent, 5.2 arcsec from the star Clement lists as the non-variable V3. All are candidates: one filter, two dates, no spectra.',
    claim_type='new discovery', status='candidate', kind='variable-star-candidates', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=cut,
                cutout_label='Roman WFI F146 · staring visit of 2026-11-04/05 · N up, E left, 6 arcsec across · each star at the centre · black specks are pixels flagged by the pipeline',
                crosshair=True, fov_arcsec=6.0, scale_label='1" (9.4 Roman pixels)',
                figure=A + 'fold_tiers_AB.webp',
                figure_caption='Binned F146 light curves of the 17 candidates confirmed on the star in the pixels (first 11: both dates; last 6: one date). Blue: 2026-10-02; orange: 2026-11-04/05. '
                               'Stars with a measured period are folded on it (phase on the x axis); the others are shown against time, the two dates side by side. Each panel has its own vertical scale, in percent.'),
    coords=dict(ra_deg=250.372364, dec_deg=36.468013, epoch_mjd=61348.8),
    identifiers=['M13 (NGC 6205) field, Roman program 1055', 'M13-R037922 (lead object; ICRS 250.372364 +36.468013; Gaia DR3 1328058111890176768 lies 0.11 arcsec away, G 19.21)',
                 'M13-R164440, M13-R344388, M13-R370521 (the other three stars shown)', 'Names M13-Rnnnnnn are the project\'s own running numbers, not catalogue designations'],
    summary_rows=[
        dict(label='candidates', value=f'{N} (tiers {NA} / {NB} / {NC})', dim='both dates and on the star in the pixels / one date and on the star / both dates, not localised'),
        dict(label='with a period', value=f'{NP} of {N}', dim='31 min to 8.5 h; longer than 10.7 h cannot be recovered from 17-hour series'),
        dict(label='searched', value='193,151 and 172,512 stars', dim='F146 about 17.5 to 25; 116,493 on both dates; one exposure of 66 s every 82 s'),
        dict(label='lead object', value='5.602 h, minima 19 and 16 %', dim='M13-R037922, F146 18.5; pixel S/N 77; the one star whose two-date period is unique'),
        dict(label='chance pairs expected', value='0.15 of 33', dim='two-date list, from pairing each star with a different star of the other date'),
        dict(label='known variables recovered', value='6 of 6 SX Phe stars', dim='V37, V46, V47, V50, V55, V56; also both real Gaia eclipsing binaries, one only through a list added after unblinding; RR Lyrae and Cepheids are saturated'),
        dict(label='already in Skydex tables', value='5 recovered, not counted', dim='two gain an orbital period here; listed separately'),
        dict(label='colour test of the variability', value='none', dim='single filter; other filters have 12 to 16 exposures and give colours only')],
    viewer_data=dict(export_pill='27 variable-star candidates near M13 · lead: a 5.60-hour binary seen on both dates',
                     plot=dict(mode='scatter', x_label='Orbital phase of M13-R037922 (period 336.13 min; two cycles shown)', y_label='Flux change (percent, F146)',
                               y_ref=0, legend_pos='bottom-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('objects.csv', 'The 27 candidates: position, F146, period and error, per-date amplitude and minima, shape, membership, neighbours, pixel test, alias penalty, tier'),
         ('independent_recoveries.csv', 'The 5 stars already in published Skydex tables, same columns'), ('excluded.csv', 'The 21 other stars of the periodic lists and why each is not counted'),
         ('lightcurves_tierA.csv', 'Light curves of the 11 tier A stars, both dates'), ('lightcurves_tierB.csv', 'Light curves of the 6 tier B stars'), ('lightcurves_tierC.csv', 'Light curves of the 10 tier C stars'),
         ('lightcurves_recovered.csv', 'Light curves of the 5 recovered stars and of M13-D231348'),
         ('fold_tier_C.webp', 'Binned folded light curves of the tier C stars'), ('fold_recovered.webp', 'Binned folded light curves of the recovered stars'),
         ('candidates_final.csv', 'All 53 stars of the periodic lists with every measured column, catalogue matches and vetting level'),
         ('pixel_vetting_periodic.csv', 'Pixel-level photometry of each star and date: amplitude, signal-to-noise, centroid of the varying flux, peak-pixel fraction'),
         ('bycatch_dips_final.csv', 'Single dips (by-product), including M13-D231348 on both dates'), ('gaia_dr3_shortperiod_check.csv', 'Gaia DR3 short-period variables of the field against the Roman series (by-product)'),
         ('v55_roman_only.txt', 'Roman-only period of V55: per-date fits, alias comb and chi-square differences (by-product)'),
         ('known_recovery.csv', 'Every catalogued variable of the field: on a detector, searched, flagged, in which list'), ('xmatch_periodic.csv', 'Catalogue matches of the 53 stars, one column per catalogue'),
         ('efficiency.txt', 'Injection-recovery tables for sinusoids and eclipses (and for the other selections of the same search)'), ('datamap.txt', 'What the release contains for program 1055'),
         ('cuts_frozen_20261211T224959Z.json', 'Cuts as frozen before the lists were read, with the tuning history and the dated amendments'),
         ('minor_tables.txt', 'Counts, thresholds, vetoed frequency bins, recovery summary, precision, astrometry, V55 alias table, query logs with controls, VSX live matches, Transient Name Server mirror check, Skydex match, positions read from Deras et al. 2019'),
         ('assets.json', 'Metadata of the cutouts'), ('plot_series.json', 'The plotted points'), ('make_entry.py', 'Assembles this entry'), ('run_all.sh', 'Command sequence'), ('cuts.json', 'Cuts file read by the scripts')] + \
        [(f + '.py', l) for f, l in [('common', 'Bucket access and shared constants'), ('calcut', 'Range-request reader for calibrated images'), ('vizier', 'Catalogue query helpers'), ('pixlib', 'Cutouts, aperture and difference photometry'),
         ('perlib', 'Light-curve access, sinusoid fits, two-date coherent fit, shape measures'), ('lcsearch', 'Detrending and search statistics'), ('01_build_lc', 'Light-curve matrices from the per-exposure catalogues'),
         ('01b_quicklook', 'First look at precision'), ('02_known_variables', 'Positive-control list of known variables'), ('02b_coadd_colors', 'Colours from the other filters'), ('02c_extra_catalogues', 'Additional catalogue tables'),
         ('02d_retry_catalogues', 'Second attempt at the tables not served, through every mirror'), ('03_search', 'Per-set search: events, flares, periodograms, controls, injections'), ('03_run_all', 'Runs the 36 sets'),
         ('04_select', 'Applies the frozen cuts'), ('04b_tune', 'Tuning on controls and injections only'), ('05_startable', 'Star table and two-date matching'), ('05b_efficiency', 'Injection efficiency'),
         ('06_variables', 'Periodic lists: two-date replication, displaced-pair control, single-date lists'), ('08_datamap', 'Data map'), ('09_vet_periodic', 'Pixel-level test of periodic candidates'),
         ('10_candidates', 'Periods, amplitudes, shapes, colours, membership'), ('11_crossmatch', 'Catalogue cross-match with a control for each path'), ('11b_vsx_live', 'AAVSO VSX live cones with control'),
         ('12_final_tables', 'Status, grouping and vetting level'), ('13_figures', 'Figures'), ('14_known_limits', 'Roman limits for catalogued short-period variables'),
         ('15_entry_tables', 'Counting rules, tiers, per-date depths, neighbours for this entry'), ('16_entry_assets', 'Light-curve tables, fold figures, plot series and cutouts of this entry'),
         ('17_v55', 'Roman-only period of V55'), ('12b_inline_tables', 'Table steps first typed inline, collected so they can be re-run: dip by-catch, Gaia short-period check, Skydex columns, leftover lists'), ('19_entry_bundle', 'Collects the attached files')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI commissioning program 1055 (M13), 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05, plus 12 to 16 exposures in each of seven other filters: '
                                      'L4 per-exposure catalogues and L2 calibrated images in the public bucket s3://stpubdata/roman/public/1055/ (anonymous HTTPS, range requests). '
                                      'The light-curve matrices (14 GB) are rebuilt by steps 1 to 3 and are not attached.')
front['credit'] = dict(observed_by="NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1055 (M13)', release='First public commissioning release; bucket contents as of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-12', sources=[
    'Every path below was first run on a known object (the SX Phe star V55 = V1580 Her unless stated) and returned it. Match radius 3 arcsec for catalogued variables; "catalogued" means within 0.6 arcsec',
    'Clement catalogue of variable stars in globular clusters, M13 file (updates to October 2025; it incorporates Kopacki et al. 2003 and 2005, Osborn et al. 2017 and 2019, Deras et al. 2019 and Violat-Bordonau 2022 to 2024): no candidate within 3 arcsec. '
    'M13-R037922 is 5.2 arcsec from V3 (Ludendorff 135), which the catalogue lists as CST, that is, not variable, and a member',
    'AAVSO VSX: VizieR copy B/vsx on 2026-12-11 and the live interface on 2026-12-12 (5 arcsec cones around all 53 stars of the lists; control V1580 Her returned): the 14 stars it returns had all been set aside already (catalogued variables, their close neighbours, and the catalogued Gaia binary among the recoveries); none of the 27',
    'Deras et al. 2019 (MNRAS 486, 2791): the VizieR table J/MNRAS/486/2791 was not served by any of eight mirrors on 2026-12-12, so the arXiv preprint 1903.01572v1 was read instead. Its variable table has no row for V3; none of the 27 candidates or 5 recoveries is within 6 arcsec '
    'of any of the 73 positions printed in the paper (variables, the 15 candidates C1 to C15, and 18 Gaia DR2 RR Lyrae); the same match returns V55, V56 and V57 at 0.1 to 0.2 arcsec',
    'GCVS; Gaia DR3 variability tables (classifier results and variability summary; control: own row); ZTF periodic variables (Chen et al. 2020); ATLAS variables (Heinze et al. 2018); Catalina (Drake et al. 2014); '
    'Pan-STARRS RR Lyrae (Sesar et al. 2017); Kopacki et al. 2003; Chandra CSC2; 4XMM-DR13; ATNF pulsars: none within 3 arcsec of the 27',
    'SIMBAD: a 0.75-degree dump taken through the TAP service on 2026-12-11 and a live cone on the control: no object of a variable type within 3 arcsec of the 27',
    'Transient Name Server, checked through the public copy held by the Fink broker (current to 2026-12-10; control AT 2026amvp returned): nothing within 5 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'Skydex position index (commit e307c097 of 2026-12-12 03:22 UTC, 500 findings; control V55 returned): none of the 27 within 10 arcsec of any entry or table row. Five other stars of the lists are rows of '
    'roman-j164117-363601-transit-like-eclipses and roman-m13-hot-jupiter-occurrence-limit and are listed as recoveries; V55 is the subject of roman-m13-v55-period-correction',
    'NOT CHECKED: Ofek et al. 2020 (J/MNRAS/499/5782; not served by any of eight mirrors on 2026-12-11 and 12); ASAS-SN variables (II/366; the query returned no rows and no control object was returned, so it counts as not checked); '
    'SIMBAD and VizieR at CDS Strasbourg directly (HTTP 404 and no answer on both days; mirrors were used); published Hubble time-series studies of the M13 core, which were not searched by position; the AAVSO VSX live interface refused scripted requests on 2026-12-11 and answered on 2026-12-12'],
    result='None of the 27 is a catalogued variable, transient or Skydex entry in the services that could be reached. That is "not in the catalogues that could be queried", not a proof that no one has seen them: '
           'ground-based studies of M13 reach the brighter ones in the core, and their unpublished or unreachable tables were not seen.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + body)
print(len(front['short_description']), len(front['claim']), [len(s['points']) for s in series], len(files), 'files listed')
