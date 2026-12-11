"""Assemble the draft Skydex batch entry for the COSMOS proper-motion candidates from body.md and the files written by
make_tables.py. usage (from the project root): python skydex/pm/cosmos-pm-batch/make_entry.py"""
import json, yaml, os
ID = 'roman-hst-cosmos-faint-proper-motion-candidates'
D = 'skydex/pm/cosmos-pm-batch/'
series = json.load(open(D + 'plot_series.json'))
A = 'findings/assets/%s/' % ID
front = dict(
    id=ID, name='Faint moving stars in COSMOS: HST 2004 to Roman 2026', batch_count=47,
    short_description='47 stars too faint for Gaia seen moving over 22 years: white dwarfs, L dwarfs and fast halo stars',
    claim=('Comparing Roman positions of 2026 with HST ACS positions of 2003 to 2005 in the COSMOS field gives 3,812 significant proper motions (floor 0.3 to 1.4 mas/yr), 2,626 of them for stars without a Gaia motion. '
           'Among these, 47 objects not known as stars with motions pass an independent third-epoch test: 34 white-dwarf candidates, 7 L-dwarf candidates, 4 fast M dwarfs or subdwarfs and 2 objects that are either cool white dwarfs or extreme subdwarfs. '
           'The known T5 dwarf CFBDS J100113+022622 and four known white dwarfs were recovered blind.'),
    claim_type='new discovery', status='candidate', kind='proper-motion-catalog', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src=A + 'lead_acs_f814w_2004.webp', label='Lead L-dwarf candidate · HST ACS F814W · 2004-04 · object at the orange ticks'),
                         dict(src=A + 'lead_roman_f158_2026.webp', label='Lead L-dwarf candidate · Roman WFI F158 · median of 4 exposures, 2026 · object at the cyan ticks')],
                cutout_label='Roman J100010.66+020636.9 · N up, E left, 8 arcsec across · orange ticks: position in 2004 · cyan ticks: position in 2026', crosshair=False, fov_arcsec=8.0, scale_label='0.95" moved in 22.6 yr'),
    coords=dict(ra_deg=150.044407, dec_deg=2.110240, epoch_mjd=61358.0),
    identifiers=['Roman J100010.66+020636.9 (lead object)', 'Roman J100000.94+023101.1 (fastest white-dwarf candidate; separate entry)', 'COSMOS field, Roman program 1049'],
    summary_rows=[
        dict(label='baseline', value='21.5 to 23.1 yr', dim='HST ACS F814W 2003–05 to Roman F062/F158 2026'),
        dict(label='significant motions', value='3,812 stars', dim='2,626 without a Gaia DR3 motion; F814W 16.5 to 26.1'),
        dict(label='noise floor', value='0.3 to 1.4 mas/yr', dim='per axis, from galaxies, F814W 20 to 26'),
        dict(label='Gaia control', value='slope 0.999, scatter 0.55 mas/yr', dim='1,260 stars'),
        dict(label='candidates', value='34 white dwarfs, 7 L dwarfs, 6 others', dim='each on track at a third epoch (COSMOS2020 or a second HST visit)'),
        dict(label='lead L dwarf', value='42.1 ± 1.2 mas/yr', dim='F814W 25.5, F158 21.4; HST-only 2004–2012 agrees')],
    viewer_data=dict(export_pill='47 faint moving stars · HST 2004 to Roman 2026',
                     plot=dict(mode='scatter', x_label='F814W − F158 (AB)', y_label='Reduced proper motion H = F814W + 5 log μ + 5', invert_y=True, legend_pos='bottom-left', series=series)))
F = 'findings/code/%s/' % ID
files = [('cosmos_candidates.csv', 'The 47 candidates, 7 recovered known objects and 22 unverified objects: positions at both epochs, motions, colours, tests, inferred distances'),
         ('cosmos_pm_catalog.csv', 'All 3,812 stars with motions significant at 5 sigma'),
         ('RULES_preregistered_2026-12-11.txt', 'Rules written before any displacement was computed, with dated amendments'),
         ('cutflow.txt', 'Cut flow: stars and galaxy control'), ('noise_model.csv', 'Galaxy displacement scatter against magnitude'), ('gaia_control.txt', 'Gaia positive control'),
         ('chance_default.txt', 'Chance pairings from displaced lists'), ('wide_control.txt', 'Wide channel: real against shifted controls'), ('injection_efficiency.txt', 'Injection efficiency'),
         ('verify_summary.txt', 'COSMOS2020 epoch test'), ('hsc_check.txt', 'Hubble Source Catalog second-epoch test'), ('final_counts.txt', 'Counts by class and test'),
         ('simbad_recovery.txt', 'Blind recovery of SIMBAD objects'), ('final_known_known.csv', 'SIMBAD, CatWISE, Gaia and Skydex checks for the 47, with controls'),
         ('run_all.sh', 'Command sequence'), ('make_tables.py', 'Tables of this page'), ('make_entry.py', 'Assembles this entry')] + \
        [(f + '.py', l) for f, l in [('pmlib', 'Shared helpers'), ('pmcore', 'Frame tie, noise model, classes'), ('01_fetch_acs', 'COSMOS ACS catalogue'), ('02_fetch_gaia', 'Gaia DR3'), ('03_roman_master', 'Roman master catalogue'),
                                     ('04_prep_acs', 'First-epoch catalogue'), ('05_cosmos_pm', 'Default channel and controls'), ('06_cosmos_wide', 'Wide channel'), ('07_gaia_control', 'Gaia control'),
                                     ('08_fetch_cosmos2020', 'COSMOS2020'), ('09_cosmos_chance_default', 'Chance pairings'), ('10_cosmos_inject', 'Injections'), ('11_cosmos_verify', 'COSMOS2020 epoch test'),
                                     ('12_known_checks', 'Known-object checks'), ('13_cosmos_products', 'Tables and figures'), ('14_cutouts', 'Cutouts'), ('15_simbad_recovery', 'SIMBAD recovery'),
                                     ('16_cosmos_candidates', 'Candidate table'), ('18_hsc_check', 'Hubble Source Catalog epoch test'), ('19_cosmos_final', 'Final table')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1049 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1049); COSMOS ACS F814W catalogue and mosaics, COSMOS2020 Classic, Chandra COSMOS Legacy identifications (IRSA); Hubble Source Catalog v3 (MAST); Gaia DR3 (ESA); SIMBAD')
front['credit'] = dict(observed_by='Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 "RAPID CAR-198 Implementation" (PI Jacob Jencson), COSMOS field, data processed and served by STScI/MAST; Hubble Space Telescope ACS COSMOS survey (programs 9822 and 10092, PI N. Scoville), catalogue by Leauthaud et al. 2007 (IRSA); Hubble Source Catalog v3 (MAST); COSMOS2020 (Weaver et al. 2022); Gaia DR3 (ESA)',
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1049 (COSMOS), with HST ACS COSMOS imaging as the first epoch', release='First public Roman commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and the public COSMOS ACS mosaics.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD (Harvard mirror): cone of 5 to 8 arcsec around each of the 47 (control position returned rows). Only galaxy-class entries from COSMOS photometric catalogues, except three objects catalogued as stars without type or motion (COSMOS J100022.50+021636.7, J095920.99+021055.2, J100042.14+021710.2)',
    'SIMBAD box query of all white dwarfs, brown dwarfs, low-mass and proper-motion stars in the field (166 objects), matched at the positions predicted for 2000 and 2016: 5 matched (4 white dwarfs or white-dwarf candidates and the T5 dwarf) and are listed as known, not as candidates; 2 more are listed as known because they have Gaia sources',
    'Gaia DR3 (ESA archive, control returned a row): none of the 47 has a source; objects with any Gaia source are listed as known',
    'CatWISE2020 (IRSA, control returned a row): 13 of the 47 have a source within the search radius, among them the L-dwarf candidates; the CatWISE motions have errors of 60 to 260 mas/yr and decide nothing',
    'Hubble Source Catalog v3 (MAST): used for the second-epoch test; it lists no proper motions',
    'Skydex position index (commit 7cf99fb, 443 findings, refreshed 2026-12-11): none of the 47 within 30 arcsec of an entry. The entry cosmos2025-665004 (a T8 dwarf in COSMOS) is a different object',
    'NOT CHECKED: the COSMOS-Web (COSMOS2025) catalogue (server did not answer); VizieR (the CDS service returned "Page unavailable"); published lists of COSMOS brown-dwarf or white-dwarf candidates not in SIMBAD; the Montreal White Dwarf Database; the Transient Name Server (not relevant to constant stars, and it refuses scripted requests)'],
    result='None of the 47 is in SIMBAD as a white dwarf, brown dwarf or proper-motion star, and none is in Gaia DR3. Three are catalogued in SIMBAD as stars without a type or motion. Literature not indexed by SIMBAD was not searched.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), os.path.getsize(D + ID + '.md'))
