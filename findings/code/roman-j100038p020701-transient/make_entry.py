"""Assemble the draft Skydex entry for the program-1049 (COSMOS) by-product C1049_F00 from body.md, the forced light curve and the
fixed header below.  usage (from the project root): python skydex/t2bp-c1049-f00/make_entry.py"""
import yaml, pandas as pd
ID = 'roman-j100038p020701-transient'; CID = 'C1049_F00'; D = 'skydex/t2bp-c1049-f00/'
L = pd.read_csv('work/transients2/cls/vet2/lc_%s.csv' % CID)
COL = dict(f062='#257de0', f158='#008a17')
series = [dict(label='Roman %s, mean of 4 exposures per date' % f.upper(), color=COL[f], style='points',
               points=[[round(r.mjd, 3), round(r.flux_nJy, 1), round(r.err_nJy, 1)] for r in L[L.filt == f].sort_values('mjd').itertuples()])
          for f in ('f062', 'f158')]
front = dict(
    id=ID, name='Roman J100038.89+020701.3',
    short_description='Point source fading on three Roman dates in the COSMOS field, 3 arcsec from a galaxy at z = 0.25; supernova candidate',
    claim='Candidate extragalactic transient in the COSMOS field: a stationary point source that faded from AB 23.29 to 25.02 (F062) and from 23.45 to 24.55 (F158) between 2026-10-24 and 2026-12-08, on 24 Roman exposures at 12 pixel positions. No catalogued object within 3 arcsec in COSMOS2020; the nearest galaxy, 3.1 arcsec away, is at redshift 0.25. Not a latent image. Not on the Transient Name Server as checked through a mirror. Most likely a supernova after maximum (inferred); Type Ia templates do not fit; no class is claimed. No spectrum.',
    claim_type='new discovery', status='candidate', kind='transient-candidate', moving=False,
    discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-11', viewer='data-plot',
    images=dict(cutouts=[dict(src='findings/assets/%s/%s.webp' % (ID, f), label=l) for f, l in [
        ('f062_2026-10-24', '2026-10-24 · F062, mean of 4 exposures (N up, E left)'), ('f062_2026-11-12', '2026-11-12 · F062, mean of 4 exposures'),
        ('f062_2026-12-08', '2026-12-08 · F062, mean of 4 exposures'), ('f062_diff', 'F062 · 2026-10-24 minus 2026-12-08'),
        ('f158_2026-10-24', '2026-10-24 · F158, mean of 4 exposures'), ('f158_2026-11-12', '2026-11-12 · F158, mean of 4 exposures'),
        ('f158_2026-12-08', '2026-12-08 · F158, mean of 4 exposures'), ('f158_diff', 'F158 · 2026-10-24 minus 2026-12-08')]],
        cutout_label='Roman WFI · one linear stretch per filter · flagged pixels (do-not-use, jump, hot, warm) left out · the galaxy at z = 0.25 is 3.1 arcsec to the north-east, at the upper-left edge',
        fov_arcsec=6.7, scale_label='1" (18 cutout pixels of 0.055 arcsec)'),
    coords=dict(ra_deg=150.162037, dec_deg=2.117030, epoch_mjd=61337.45),
    identifiers=['Roman program 1049 by-product C1049_F00', 'ICRS 150.162037 +2.117030', 'cosmos1049_61185 in the table of roman-commissioning-tde-search-null'],
    summary_rows=[
        dict(label='brightness', value='AB 23.29 ± 0.02 (F062), 23.45 ± 0.04 (F158)', dim='2026-10-24, the first Roman date; brightest seen'),
        dict(label='fading', value='1.73 mag (F062), 1.10 mag (F158) in 44.7 days', dim='AB 25.02 ± 0.10 and 24.55 ± 0.10 on 2026-12-08; reddened by 0.84 mag in F062 - F158 by 2026-11-12'),
        dict(label='detections', value='2 filters, 3 dates, 24 exposures', dim='4 pixel positions per date, detector WFI10; signal-to-noise 11 to 46 per date and filter'),
        dict(label='motion', value='< 0.02 arcsec over 44.7 days', dim='-0.043 ± 0.062 and -0.034 ± 0.064 arcsec/yr (east, north)'),
        dict(label='latent image', value='excluded', dim='48 earlier exposures read, no saturated pixel within 6 px; largest expected latent 6 % of the signal'),
        dict(label='host', value='none catalogued within 3 arcsec (COSMOS2020)', dim='galaxy 3.1 arcsec NE, HSC r 19.66, redshift 0.247 (NED) / photometric 0.249; 12 kpc projected at that redshift'),
        dict(label='class', value='supernova candidate, class not known', dim='Type Ia templates excluded in both redshift modes; stripped-envelope and IIn fit (inferred)')],
    viewer_data=dict(export_pill='Fading point source in COSMOS · three Roman dates, two filters · 2026-10-24 to 2026-12-08',
                     plot=dict(mode='timeseries', title='Roman forced photometry at the position (0.2 arcsec aperture, corrected to total)',
                               x_label='Modified Julian Date', y_label='Flux (nJy)', y_ref=0, legend_pos='top-right', series=series)))
F = 'findings/code/%s/' % ID
files = [('photometry.csv', 'Forced photometry per date and filter (the plotted points), with 3-sigma limits and within-date chi-square'),
         ('forced_exposures.csv', 'Forced photometry per exposure: pixel position, aperture sums, aperture corrections, relative zero points'),
         ('centroids.csv', 'Per-exposure centroids relative to the position (motion fit input)'),
         ('stacks_motion.txt', 'Aperture sums, aperture ratios and centroids on the stacked cutouts; motion fit'),
         ('latent_table.csv', 'Latent-image test per object, with the two control latent images'),
         ('latent_rows.csv', 'Latent-image test per detection exposure and earlier exposure'),
         ('host.json', 'COSMOS2020 (Classic, Farmer), COSMOS2015, DEIMOS, Chandra (IRSA), NED, SIMBAD and ALeRCE cones, dust value; with the control C1049_T07'),
         ('simbad.csv', 'SIMBAD rows within 10 arcsec (Harvard mirror)'), ('simbad_log.txt', 'SIMBAD query log with the control'),
         ('alerce_objects.json', 'ALeRCE Rubin objects within 5 arcsec as returned'), ('alerce_control_objects.json', 'The same for the control position (C1049_T07, a known Rubin object)')]
files += [('alerce_area_p%d.json' % i, 'ALeRCE Rubin objects within 3 arcmin, page %d' % i) for i in range(1, 7)]
files += [('objects.csv', 'Inputs of the light-curve fits (redshift, host, flux mode)'),
          ('fit_classes.csv', 'Light-curve fit per class and redshift mode, as the rules require (free constant per filter)'), ('fit_row.json', 'Label and summary of that fit'),
          ('fit_raw_classes.csv', 'The same without the free constants (variant, not the rules)'), ('fit_raw_row.json', 'Label and summary of the variant'),
          ('fit.png', 'Best fit per class, as the rules require'), ('fit_raw.png', 'Best fit per class, variant'),
          ('RULES_classification.txt', 'Classification rules written 2026-12-11, with dated amendments'),
          ('RULES_byproducts_2026-12-12.txt', 'Rules for drafting by-products, written 2026-12-12 after the light curves had been seen'),
          ('CUTS_v2_2026-12-11.txt', 'Catalogue-search cuts frozen before unblinding, with dated amendments'),
          ('cutflow_F_cosmos1049.csv', 'Real versus scrambled-date and same-night control counts at each cut, F channel, program 1049'),
          ('amend_counts_cosmos1049.csv', 'Counts after the dated amendments'), ('cat_candidates_cosmos1049.csv', 'Catalogue-level candidate list of the field'),
          ('tns_mirror_cone.txt', 'Transient Name Server check through the Fink mirror, with the control'), ('skydex_match.txt', 'Skydex position index check'),
          ('code.txt', 'Every script of this entry, concatenated; split at the lines "### <file name>"'), ('run.txt', 'Commands in order'),
          ('make_entry.py', 'Assembles this entry'), ('body.md', 'Text of this entry')]
front['reproduce'] = dict(command='see %srun.txt' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None,
                          data_inputs='Roman WFI program 1049 (RAPID CAR-198 Implementation), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24, 2026-11-12 and 2026-12-08, public bucket s3://stpubdata/roman/public/1049/ (anonymous HTTPS), as listed on 2026-12-11; for the latent-image test, the exposures taken before each detection exposure (programs 1049 and 1008). Catalogue and broker queries as logged in the files above.')
front['credit'] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson); data processed and served by the Roman Science Operations Center at STScI (MAST).",
                       measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products', found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = dict(survey='Roman Space Telescope WFI commissioning data, program 1049 (COSMOS field)', release='First public commissioning release; bucket listing of 2026-12-11',
                     usage_rules='Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.')
front['known_check'] = dict(date='2026-12-12', sources=[
    'Transient Name Server, through the public copy held by the Fink broker (2026-12-12 15:08 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 30 arcsec; nearest AT 2025ogt at 345 arcsec. The Transient Name Server itself was not queried',
    'Rubin alerts through ALeRCE (2026-12-12 09:24 UT; control C1049_T07, a known Rubin object, returned at 0.03 arcsec): no object within 3 arcsec; two single-detection objects 3.05 and 3.9 arcsec away, at the galaxy, both of 2026-02-19',
    'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts and Chandra COSMOS-Legacy at IRSA (2026-12-12 09:23 UT): nearest object the galaxy 3.1 arcsec away; nothing at the position; no X-ray source',
    'NED (2026-12-12 09:24 UT): nearest WISEA J100039.06+020703.1 (galaxy, z = 0.24719) at 3.2 arcsec. SIMBAD (Harvard mirror, 2026-12-12 09:30 UT; control M31 found): 12 COSMOS galaxies within 10 arcsec, none within 3 arcsec. SIMBAD at CDS answered HTTP 404',
    'Skydex position index (commit c523f90, 2026-12-12 15:09 UT): the position is in the candidate tables attached to roman-j095945p022342-transient and roman-j100103p022338-transient (as C1049_F00) and in the table of roman-commissioning-tde-search-null (as cosmos1049_61185); no entry is about the source',
    'NOT CHECKED: AAVSO VSX, Gaia, CatWISE, Legacy Surveys and ZTF at this position; Fink and other Rubin brokers; HST, JWST, Euclid, HSC and CFHT images of the position; VizieR (connection timed out); DESI redshifts'],
    result='Not on the Transient Name Server as checked through the mirror, no Rubin alert object and no catalogued source at the position. Queries were validated on known objects.')
front['reported_to'] = 'not yet'
assert len(front['short_description']) <= 120, len(front['short_description'])
open(D + '%s.md' % ID, 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + open(D + 'body.md').read())
print(len(front['short_description']), [len(s['points']) for s in series], len(files), 'files listed')
