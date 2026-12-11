"""Assemble the Skydex entry for the LMC-field brightening (program 1018, wfi04 star 46793) from body.md and plot_series.json.
usage (from the project root): python skydex/lmc46793/make_entry.py"""
import json, yaml
ID = 'roman-j052226-692032-hour-long-brightening'
series = json.load(open('skydex/lmc46793/plot_series.json'))
col = {'Single exposures': '#94a3b8', '5-exposure means': '#dc2626'}
for s in series: s['color'] = col.get(s['label'], '#2563eb'); s['style'] = 'points'
front = dict(
    id=ID, name='Roman J052226.92-692032.8',
    short_description='A faint red star toward the LMC brightened by 10 percent for one hour, with a flat-topped symmetric profile',
    claim='A faint, very red star in the Roman LMC time series (F146 AB 22.1; colours of an ultracool dwarf near L0 at 630 to 810 pc) brightened by 10.2 ± 0.4 percent for 1.1 hours on 2026-11-30 in a symmetric flat-topped pulse seen at pixel level on 13 different pixels; a moving object and instrument causes are excluded by the tests run, and whether it is an unusual flare or gravitational lensing is not decided.',
    claim_type='new discovery', status='candidate', kind='short-brightening-event-candidate', moving=False,
    discoverer='@pmcao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[
        dict(src='findings/assets/%s/direct_baseline.webp' % ID, label='F146 · mean of 557 exposures outside the event (N up, E left)'),
        dict(src='findings/assets/%s/diff_in_event.webp' % ID, label='Difference image · 27 exposures at the peak, 2026-11-30 11:08 UT'),
        dict(src='findings/assets/%s/diff_out_of_event.webp' % ID, label='Difference image · 27 exposures three hours later, same stretch')],
        cutout_label='Roman WFI F146 · the star is at the centre · the spot 1.5 arcsec to the north in both difference images is an unrelated variable star', fov_arcsec=9.0, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=80.612182, dec_deg=-69.342433, epoch_mjd=61374.4643),
    identifiers=['Roman program 1018 wfi04 star 46793', 'ICRS 80.612182 -69.342433'],
    summary_rows=[
        dict(label='pulse', value='+10.2 ± 0.4 % for 1.12 ± 0.04 h', dim='F146; peak 2026-11-30 11:08 UT; symmetric, flat-topped'),
        dict(label='star', value='F146 AB 22.14', dim='F087 23.99, F213 21.77, F062 > 27.75'),
        dict(label='likely type', value='ultracool dwarf near L0', dim='630 to 810 pc from colours alone (inferred)'),
        dict(label='moving object', value='excluded', dim='drift < 0.057 arcsec/h (3 sigma); 0.26 arcsec/h needed'),
        dict(label='repeats', value='none seen', dim='periods 0.05 to 0.53 d excluded'),
        dict(label='cause', value='undetermined', dim='unusual flare, or lensing; shapes fit equally')],
    viewer_data=dict(export_pill='10 percent brightening for one hour · 2026-11-30',
                     plot=dict(mode='timeseries', x_label='Hours since 2026-11-29 23:23 UTC', y_label='Fractional flux excess (F146)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('lightcurve.csv', 'Light curve of the night: catalogue PSF and pixel aperture flux ratios (the plotted points)'),
         ('followup_rules.json', 'Follow-up tests and pass/fail rules, written before the tests, with dated amendments'),
         ('mover_c46793.json', 'Moving-object tests on the star, controls and injections'), ('mover_c46793_tests.csv', 'Moving-object test table'),
         ('models_c46793.json', 'Pulse-shape and lens model fits, inferred lens quantities'), ('models_c46793_fits.csv', 'Model comparison table'),
         ('sed_c46793.json', 'Forced photometry, colour fits, point-source test, motion'), ('sedfit_c46793.csv', 'Template fit table'),
         ('repeat_c46793.json', 'Search for other pulses and excluded periods'), ('instr_c46793.json', 'Instrument, neighbour and detector-wide checks'),
         ('ext_summary.csv', 'External catalogue matches with control stars'), ('xmatch_summary.csv', 'Variable-star and microlensing catalogue checks for the search candidates'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'),
         ('cuts.json', 'Search cuts'), ('cutflow_E.csv', 'Real, inverted and scrambled counts at each cut'), ('eff_summary.csv', 'Injection efficiency by event duration'),
         ('candidates_final.csv', 'The search survivors'), ('assets.json', 'Metadata of the cutouts'),
         ('run_all.sh', 'Command sequence'), ('make_entry.py', 'Assembles this entry'), ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue')] + \
        [(f + '.py', l) for f, l in [('common', 'Shared helpers'), ('lcsearch', 'Light-curve search library'), ('shapes', 'Pulse shapes'), ('calcut', 'Cutouts from calibrated images'), ('fu_pix', 'Pixel-level photometry helpers'), ('vizier', 'Catalogue queries'),
         ('01_build_lc', 'Build light curves'), ('02_ogle_catalog', 'OGLE variables'), ('03_search', 'Search'), ('03_run_all', 'Search driver'), ('04_select', 'Selection and controls'), ('05_efficiency', 'Injection efficiency'), ('06_variables', 'Variable-star flags'),
         ('07_make_lists', 'Vetting lists'), ('07_vet', 'Pixel-level vetting'), ('08_crossmatch', 'Catalogue cross-matches'), ('09_candidate_fig', 'Figures'), ('10_colors_1006', 'Colours from program 1006'), ('11_report_tables', 'Report tables'),
         ('12_fu_cutouts', 'Follow-up cutouts'), ('13_fu_mover', 'Moving-object tests'), ('14_fu_forced', 'Forced photometry in all programs'), ('15_fu_external', 'External catalogues'), ('16_fu_templates', 'Dwarf templates'),
         ('17_fu_sed', 'Colour fits'), ('18_fu_repeat', 'Repeat search'), ('19_fu_models', 'Model fits'), ('20_fu_instrument', 'Instrument checks'), ('21_fu_vmc_pm', 'Earlier-epoch positions'), ('22_fu_assets', 'Cutouts and plot for this page')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1018 (CAR 166: Crowded Field Time Series), 865 F146 exposures of 2026-11-17 and 2026-11-29/30, L4 per-exposure catalogues and L2 calibrated images; programs 1006, 1008, 1028 and 1029 for colours and other epochs; public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. VMC DR7, SAGE, unWISE, Gaia DR3 and OGLE catalogues.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 'CAR 166: Crowded Field Time Series' (PI Thomas Barclay), with programs 1006, 1008, 1028 and 1029; data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products', found_by='@pmcao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1018 (LMC crowded-field time series)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD, AAVSO VSX, Gaia DR3 (source, variability classes and summary): no match; each query path confirmed on a known object',
    'OGLE Collection of Variable Stars (local copy): no match within 5 arcsec. OGLE list of LMC microlensing events (local copy): none within 5 arcsec, nearest OGLE-LMC-18 at 9.4 arcmin',
    'MACHO variables and EROS-2 periodic variables: no match within 2 arcsec (nearest catalogue row 20 arcsec)',
    'VMC DR7, Spitzer SAGE, unWISE, Gaia DR3: no counterpart within 0.5 arcsec, with a control star recovered in each; the nearest VMC source, 0.59 arcsec away, is an unresolved blend of neighbours',
    'Hubble Source Catalog v3: no sources within 72 arcsec (the same query returns 681 at SN 1987A)',
    'Transient Name Server, through the public copy held by the Fink broker (current to 2026-12-10; control AT 2026amvp returned): nothing within 30 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'Skydex position index (commit 52581c5, 385 findings): no entry within 30 arcsec; the nearest, roman-lmc-15min-ir-variable, is 651 arcsec away and is a different star',
    'NOT CHECKED: the VizieR tables of OGLE-II/III/IV, MACHO and EROS-2 microlensing events toward the LMC (their query controls failed); SMASH, DELVE, NOIRLab Source Catalog and DES (service errors); MAST Hubble footprints (timeout); CatWISE (control star not recovered)'],
    result='No catalogued variable, transient or infrared source at this position in the catalogues that could be reached.')
front['reported_to'] = 'not yet'
open('skydex/lmc46793/%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open('skydex/lmc46793/body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series])
