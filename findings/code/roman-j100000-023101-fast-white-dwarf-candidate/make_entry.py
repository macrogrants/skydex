"""Assemble the draft Skydex entry for the fast white-dwarf candidate Roman J100000.94+023101.1 from body.md, the tables
written by make_tables.py and the cutouts. usage (from the project root): python skydex/pm/cosmos-fast-wd/make_entry.py"""
import json, yaml, shutil, os
ID = 'roman-j100000-023101-fast-white-dwarf-candidate'
D = 'skydex/pm/cosmos-fast-wd/'
series = json.load(open(D + 'plot_series.json')); m = json.load(open(D + 'motion.json')); fit = m['fit']
for a, b in [('W17_acs_f814w_2004.webp', 'acs_f814w_2004.webp'), ('W17_roman_f158_2026.webp', 'roman_f158_2026.webp'), ('W17b_roman_f062_2026.webp', 'roman_f062_2026.webp')]:
    if os.path.exists('work/pm/cosmos/cutouts/' + a): shutil.copy('work/pm/cosmos/cutouts/' + a, D + b)
A = 'findings/assets/%s/' % ID
cut = [dict(src=A + 'acs_f814w_2004.webp', label='HST ACS F814W · 2004-05-09 · star at the orange ticks'),
       dict(src=A + 'roman_f158_2026.webp', label='Roman WFI F158 · median of 4 exposures, 2026-11-12 and 12-08 · star at the cyan ticks')]
if os.path.exists(D + 'roman_f062_2026.webp'): cut.append(dict(src=A + 'roman_f062_2026.webp', label='Roman WFI F062 · median of 4 exposures, 2026 · star at the cyan ticks'))
front = dict(
    id=ID, name='Roman J100000.94+023101.1',
    short_description='A 23rd-magnitude star in COSMOS that moved 2.4 arcseconds in 22 years: a fast, cool white dwarf candidate',
    claim=('A faint point source in the COSMOS field (F814W AB 23.0) moves %.0f mas/yr, measured on one straight line in HST images of 2004 and 2011, the COSMOS2020 catalogue and Roman images of 2026. '
           'Its motion and faintness put it on the white-dwarf sequence; for a normal-mass cool white dwarf it lies at roughly 400 to 550 pc and crosses the sky at 200 to 280 km/s (inferred), '
           'which would make it a halo or thick-disc white dwarf. It is too faint for Gaia and has no proper motion in SIMBAD.') % fit['total'],
    claim_type='new discovery', status='candidate', kind='high-proper-motion-white-dwarf-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=cut, cutout_label='N up, E left, 12 arcsec across, centred midway between the two positions · orange ticks: position in 2004 · cyan ticks: position in 2026',
                crosshair=False, fov_arcsec=12.0, scale_label='2.4" moved in 22.5 yr'),
    coords=dict(ra_deg=150.0039237, dec_deg=2.5169638, epoch_mjd=61358.0),
    identifiers=['COSMOS2020 Classic 1157764', 'Hubble Source Catalog v3 MatchID 74787331 (2004) and 53341926 (2011)', 'ICRS 150.0039237 +2.5169638 (epoch 2026.87)'],
    summary_rows=[
        dict(label='proper motion', value='%.1f mas/yr' % fit['total'], dim='(%+.1f, %+.1f) ± 1 mas/yr in RA cos Dec, Dec; position angle %.0f°' % (fit['pmra_cosdec'], fit['pmdec'], fit['pa_deg'])),
        dict(label='epochs', value='2004, 2011, 2009–19, 2026', dim='HST ACS twice, COSMOS2020, Roman three visits; fit residuals 0.6 to 3.4 mas'),
        dict(label='brightness', value='F814W 23.0 AB', dim='Roman F062 23.36, F158 23.11; g 24.2, r 23.5, J 23.1, Ks 23.7'),
        dict(label='reduced proper motion', value='H = 23.15', dim='a main-sequence star would need 8,000 km/s or more'),
        dict(label='distance (inferred)', value='400 to 550 pc', dim='0.6 solar-mass cool white dwarf assumed; no parallax'),
        dict(label='tangential velocity (inferred)', value='200 to 280 km/s', dim='130 to 180 km/s if the white dwarf is heavy')],
    viewer_data=dict(export_pill='%.0f mas/yr · HST 2004 and 2011, Roman 2026' % fit['total'],
                     plot=dict(mode='timeseries', x_label='Year', y_label='Offset from the 2026 position (arcsec)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('epoch_positions.csv', 'Positions at every epoch, with sources (the plotted points)'), ('photometry.csv', 'Photometry from HST, Roman and COSMOS2020'),
         ('roman_photometry_by_epoch.csv', 'Roman magnitudes by epoch and filter'), ('motion.json', 'Straight-line fit, search-pipeline motion, HST-only and Roman-only motions'),
         ('RULES_preregistered_2026-12-11.txt', 'Search rules written before any displacement was computed, with dated amendments'),
         ('cutflow.txt', 'Cut flow of the default channel: stars and galaxy control'), ('wide_control.txt', 'Wide channel: real against shifted-control counts'),
         ('gaia_control.txt', 'Gaia positive control: slope, offset and scatter'), ('injection_efficiency.txt', 'Injection efficiency against motion and magnitude'),
         ('verify_summary.txt', 'Three-epoch test with COSMOS2020'), ('hsc_check.txt', 'Hubble Source Catalog second-epoch test'), ('simbad_recovery.txt', 'Blind recovery of SIMBAD objects'),
         ('cosmos_wide_pairs.csv', 'All 49 wide-channel pairings'), ('run_all.sh', 'Command sequence'), ('make_tables.py', 'Tables of this page'), ('make_entry.py', 'Assembles this entry')] + \
        [(f + '.py', l) for f, l in [('pmlib', 'Shared helpers'), ('pmcore', 'Frame tie, noise model, classes'), ('01_fetch_acs', 'COSMOS ACS catalogue from IRSA'), ('02_fetch_gaia', 'Gaia DR3'),
                                     ('03_roman_master', 'Roman master catalogue'), ('04_prep_acs', 'First-epoch catalogue'), ('05_cosmos_pm', 'Default channel and controls'), ('06_cosmos_wide', 'Wide channel'),
                                     ('07_gaia_control', 'Gaia control'), ('08_fetch_cosmos2020', 'COSMOS2020 from IRSA'), ('09_cosmos_chance_default', 'Chance pairings'), ('10_cosmos_inject', 'Injections'),
                                     ('11_cosmos_verify', 'COSMOS2020 epoch test'), ('12_known_checks', 'Known-object checks with controls'), ('14_cutouts', 'Two-epoch cutouts'),
                                     ('15_simbad_recovery', 'SIMBAD recovery'), ('16_cosmos_candidates', 'Candidate table'), ('18_hsc_check', 'Hubble Source Catalog epoch test'), ('19_cosmos_final', 'Final table')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1049 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1049); COSMOS ACS F814W catalogue and mosaics, COSMOS2020 Classic (IRSA); Hubble Source Catalog v3 (MAST); Gaia DR3 (ESA)')
front['credit'] = dict(observed_by='Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 "RAPID CAR-198 Implementation" (PI Jacob Jencson), COSMOS field, data processed and served by STScI/MAST; Hubble Space Telescope ACS, programs 9822 (COSMOS, PI N. Scoville) and 12328, catalogues from the COSMOS team (IRSA) and the Hubble Source Catalog (MAST); COSMOS2020 (Weaver et al. 2022); Gaia DR3 (ESA)',
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1049 (COSMOS), with HST ACS COSMOS imaging as the first epoch', release='First public Roman commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and the public COSMOS ACS mosaics.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD (Harvard mirror, cone 7.9 arcsec; control position returned rows): only galaxy-class entries from COSMOS photometric catalogues (nearest COSMOS2015 802134 at 1.3 arcsec, COSMOS 2379839 at 2.4 arcsec); no star, white dwarf or proper-motion entry',
    'SIMBAD box query of all white dwarfs, brown dwarfs, low-mass and proper-motion stars in the field (166 objects): none at this position at any epoch between 2000 and 2026',
    'Gaia DR3 (ESA archive, control returned a row): no source within 7.9 arcsec',
    'CatWISE2020 (IRSA, control returned a row): no source',
    'Hubble Source Catalog v3 (MAST): two detections, 2004 and 2011, used above; no proper motion is given there',
    'Skydex position index (commit 7cf99fb, 443 findings, refreshed 2026-12-11): no entry within 30 arcsec',
    'NOT CHECKED: the COSMOS-Web (COSMOS2025) catalogue (server did not answer); VizieR (the CDS service returned "Page unavailable"); the Montreal White Dwarf Database; the Transient Name Server (not relevant to a constant star, and it refuses scripted requests)'],
    result='No earlier report of this object as a star or of its motion in the catalogues that could be reached. Gaia-based white-dwarf catalogues cannot contain it (it is about 3 magnitudes below the Gaia limit).')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [(c['src'], os.path.getsize(D + os.path.basename(c['src']))) for c in cut])
