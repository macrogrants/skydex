"""Assemble the Skydex entry for the pulsating white dwarf candidate RLMCV 09-011245 from body.md and plot_series.json.
usage (from the project root): python skydex/lmcvar_zzceti/roman-j052051-691151-pulsating-white-dwarf-candidate/make_entry.py"""
import json, os, yaml
import pandas as pd
ID = 'roman-j052051-691151-pulsating-white-dwarf-candidate'; D = 'skydex/lmcvar_zzceti/%s/' % ID; ZZ = 'work/lmcvar/zz/'
series = json.load(open(D + 'plot_series.json'))
# slim copy of the Roman-minus-Gaia position table (the full table is over the 500 KB limit)
m = pd.read_csv(ZZ + 'roman_minus_gaia_2arcmin.csv')
m[['source_id', 'sid', 'phot_g_mean_mag', 'rmag', 'ruwe', 'pmra', 'pmra_error', 'pmdec', 'pmdec_error', 'dx', 'dy']].round(4).to_csv(D + 'roman_minus_gaia_2arcmin_slim.csv', index=False)
A = 'findings/assets/%s/' % ID
front = dict(
    id=ID, name='Roman J052051.34-691151.7',
    short_description='A star 267 pc away, in front of the LMC, pulses at 420 s and 330 s in Roman data; candidate pulsating white dwarf',
    claim='A G = 18.9 star seen against the Large Magellanic Cloud, which Gaia DR3 places at 267 (+22, -19) pc (parallax 3.75 ± 0.29 mas; proper motion 10.7 sigma from the LMC and confirmed by the Roman position), varies with two periods, 419.9 s and 330.3 s, at amplitudes of 0.42 ± 0.03 and 0.35 ± 0.03 percent in the Roman F146 time series of 2026-11-29/30; the 420 s signal is recovered in independent Roman data of 2026-11-09/10 (p = 0.0014). Its absolute magnitude (M_G = 11.81 ± 0.17) and Roman colours fit a hydrogen-atmosphere white dwarf of 10,500 to 11,000 K inside the ZZ Ceti instability strip. The white dwarf nature is inferred from the Gaia parallax and proper motion and the Roman colours; there is no spectrum, the Roman colours alone do not distinguish it from an LMC main-sequence star, and a neighbour 1.16 arcsec away may affect the Gaia astrometry.',
    claim_type='new discovery', status='candidate', kind='pulsating-white-dwarf-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[
        dict(src=A + 'roman_f062.webp', label='F062 (0.62 micron) · 2026-11-09/10 · N up, E left'),
        dict(src=A + 'roman_f106.webp', label='F106 (1.06 micron) · same field'),
        dict(src=A + 'roman_f158.webp', label='F158 (1.58 micron) · same field'),
        dict(src=A + 'roman_f213.webp', label='F213 (2.13 micron) · the star fades toward the red faster than its neighbours')],
        cutout_label='Roman WFI program 1006 · median of three 66 s exposures per filter · the star is at the centre · the brighter star 1.3 arcsec to its north-north-east is the Gaia neighbour discussed in the text', fov_arcsec=9.0, scale_label='1" (9 Roman pixels)'),
    coords=dict(ra_deg=80.213913, dec_deg=-69.197687, epoch_mjd=61374.4168),
    identifiers=['RLMCV 09-011245 (own catalogue label)', 'Roman program 1018 wfi09 star 11245', 'Gaia DR3 4658274112845803520', 'OGLE-III LMC100.3.34474', 'ICRS 80.213913 -69.197687'],
    summary_rows=[
        dict(label='periods', value='419.9 s and 330.3 s', dim='F146, 2026-11-29/30; 646 exposures over 21.2 h'),
        dict(label='amplitudes', value='0.42 ± 0.03 % and 0.35 ± 0.03 %', dim='half of peak-to-peak; same in pixel apertures and in both halves of the night'),
        dict(label='second date', value='420.2 s at p = 0.0014', dim='2026-11-09/10, eight filters; the 330 s signal is marginal there'),
        dict(label='distance', value='267 (+22, -19) pc', dim='Gaia DR3 parallax 3.75 ± 0.29 mas; a neighbour 1.16 arcsec away'),
        dict(label='absolute magnitude', value='M_G = 11.81 ± 0.17', dim='published ZZ Ceti stars: 11.57 to 13.02'),
        dict(label='model fit', value='10,550 K, 0.57 solar masses', dim='hydrogen white dwarf, Roman bands + parallax; 11,050 K with Gaia G (inferred)'),
        dict(label='spectrum', value='none', dim='white dwarf nature inferred, not observed')],
    viewer_data=dict(export_pill='Two pulsation periods, 420 s and 330 s · Roman WFI',
                     plot=dict(mode='spectrum', x_label='Frequency (cycles per day)', y_label='Detection statistic Z (the search threshold was 19)', legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('lightcurve.csv', 'Light curve of 2026-11-29/30: detrended fractional flux, catalogue PSF and own pixel apertures of 1.5 and 2.5 pixels'),
         ('periodogram.csv', 'Periodogram of 2026-11-29/30 (the plotted curves)'), ('multiband_periodogram.csv', 'Periodogram of 2026-11-09/10 with the comparison-star median and 99th percentile'),
         ('pulsation_fits.csv', 'Two-frequency fits: whole night, each half, each photometry'), ('pulsation.json', 'Sampling, pattern frequencies, blind halves, similar stars, shuffles, amplitude map, matched filter'),
         ('extra.json', 'Pointing-cycle fold, neighbours, off-harmonic census, companion search'),
         ('multiband_lightcurve.csv', 'Program 1006 light curve, 480 exposures in eight filters'), ('multiband_test.json', 'Pre-registered independent-epoch test and injections'), ('multiband_amp_by_filter.csv', 'Amplitude by filter'),
         ('sed_roman.csv', 'Mean Roman magnitudes by program and filter'), ('sed_model.csv', 'Observed and model magnitudes'), ('sed_fit.json', 'White dwarf model and blackbody fits, field-star colours, published ZZ Ceti sample ranges'),
         ('vincent2020_gaia.csv', 'Tables 2 and 3 of Vincent et al. (2020) as parsed, with Gaia DR3 values for the same stars'),
         ('gaia_cone5_full.csv', 'Full Gaia DR3 records within 5 arcsec'), ('gaia_distance.csv', 'Bailer-Jones et al. (2021) distance'), ('gaia_parallax_significance_counts.csv', 'Parallax significance of Gaia sources within 6 arcmin'),
         ('astrometry.json', 'Local LMC proper motion and the Roman-epoch position test'), ('roman_minus_gaia_2arcmin_slim.csv', 'Roman minus Gaia positions of stars within 2 arcmin (mas)'), ('gaia_pairs_test.csv', 'Close-pair calibration of the position shift (post hoc)'),
         ('known_checks.csv', 'Known-object checks with controls and times'), ('known_checks_rows.txt', 'Rows returned by the known-object checks'), ('query_log.csv', 'Gaia archive queries'),
         ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_index_cone.txt', 'Skydex position index check, with the control'),
         ('CUTS.md', 'Search rules with dated amendments; rules Z1 to Z3 govern this follow-up'), ('assets.json', 'Metadata of the cutouts'), ('run_all.sh', 'Command sequence'),
         ('make_assets.py', 'Cutouts and plot series'), ('make_entry.py', 'Assembles this entry'), ('tns_mirror.py', 'Cone search of the Fink copy of the Transient Name Server catalogue'),
         ('22_pulsation.log', 'Log of step 22'), ('25_multiband_test.log', 'Log of step 25'), ('26_sed.log', 'Log of step 26'), ('27_extra.log', 'Log of step 27'), ('21b_pairs.log', 'Log of step 21b')] + \
        [(f + '.py', l) for f, l in [('vlib', 'Shared library of the catalogue search (detrending, periodogram)'), ('07_pixverify', 'Pixel-level light curves'), ('01_search', 'The period search that found the star'),
         ('20_zz_gaia', 'Gaia record and variability tables'), ('21_zz_astrometry', 'Parallax and proper-motion tests'), ('21b_zz_pairs', 'Close-pair calibration'), ('22_zz_pulsation', 'Pulsation tests'),
         ('23_zz_multiband', 'Fluxes in other programs'), ('24_zz_known', 'Known-object checks'), ('25_zz_multiband_test', 'Independent-epoch test'), ('26_zz_sed', 'Model fits and published sample'), ('27_zz_extra', 'Remaining checks'),
         ('common', 'Bucket access helpers (from the earlier LMC search)'), ('calcut', 'Cutouts from calibrated images (from the earlier LMC search)')]]
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs="Roman WFI program 1018 (CAR 166: Crowded Field Time Series), 648 F146 exposures of 2026-11-29/30, L4 per-exposure catalogues and L2 calibrated images; program 1006, 480 exposures in eight filters on 2026-11-09/10; programs 1028, 1029 and 1041 for mean magnitudes; public bucket s3://stpubdata/roman/public/ (anonymous HTTPS), as listed on 2026-12-11. Gaia DR3 (ESA archive), OGLE-III photometric maps, Bergeron et al. pure-hydrogen white dwarf model table, SVO Filter Profile Service transmission curves, Vincent et al. 2020 (arXiv:2010.02376) and Gentile Fusillo et al. 2021 (arXiv:2106.07669) read from ar5iv.")
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 'CAR 166: Crowded Field Time Series' (PI Thomas Barclay), with programs 1006, 1028, 1029 and 1041; data processed and served by the Roman Science Operations Center at STScI (MAST). Astrometry from the ESA Gaia mission (DR3).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1018 (LMC crowded-field time series)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-11', sources=[
    'SIMBAD (TAP at the CfA mirror, 22:52 UT): nothing within 5 arcsec; nearest object OGLE LMC-LPV-43858 at 16.9 arcsec. Control: ZZ Cet returned',
    'AAVSO VSX (VizieR table B/vsx at the IDIA mirror, and the VSX query interface): nothing within 10 arcsec. Control: ZZ Cet returned by both',
    'Gaia EDR3 white dwarf catalogue (Gentile Fusillo et al. 2021) and its DR2 predecessor (VizieR, IDIA mirror): not listed within 10 arcsec. Control: Ross 548 (ZZ Cet) returned. The star has no BP or RP photometry, which the catalogue requires',
    'Gaia DR3 (ESA archive): source 4658274112845803520 at 0.08 arcsec; variability flag not available; no row in the variability summary, classifier, short-timescale, rotation or eclipsing-binary tables. Control: a known variable returned',
    'OGLE-III photometric map (field LMC100.3, files from the OGLE archive): source 34474 at 0.11 arcsec, V 19.17, V-I 0.28. OGLE-III and OGLE-IV variable-star collections (local copies): none within 5 arcsec, nearest OGLE-LMC-LPV-43858 at 16.9 arcsec; path confirmed on OGLE-LMC-RRLYR-12118',
    'EROS-2 periodic variables (Kim et al. 2014; VizieR and local copy), MACHO variables, VMC variables and Gaia DR3 variables (local copies fetched for the catalogue search): none within 5 arcsec; nearest 16.8, 62, 62 and 29.9 arcsec; path confirmed on OGLE-LMC-RRLYR-12118',
    '2MASS point sources: none within 3 arcsec (expected at this brightness). Control: 50 rows returned at a nearby position',
    'Transient Name Server, checked through the Fink mirror (current to 2026-12-10; control AT 2026amvp returned): nothing within 30 arcsec; nearest AT 2024iib at 35 arcmin. The Transient Name Server itself refuses scripted requests and was not queried directly',
    'Skydex position index (commit bc60130, 449 findings; control roman-j052226-692032-hour-long-brightening returned): no entry within 30 arcsec',
    'NOT CHECKED: Montreal White Dwarf Database (interactive search page; no scripted query attempted). Magellanic Clouds Photometric Survey, SkyMapper DR4, VMC DR4 source catalogue, IRSF and GALEX: the control query returned nothing on the mirror used, so their empty results are not meaningful. Hubble archive coverage and OGLE-IV photometric maps: not queried'],
    result='No catalogued variable star, white dwarf or transient at this position in the catalogues that could be reached. The star itself is a catalogued Gaia and OGLE source with no variability or white dwarf classification.')
front['reported_to'] = 'not yet'
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series], os.path.getsize(D + ID + '.md'))
