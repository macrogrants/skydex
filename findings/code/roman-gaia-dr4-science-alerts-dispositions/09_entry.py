import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import pandas as pd,shutil,ast
Q=chr(39)
ID='roman-gaia-dr4-science-alerts-dispositions'
W='work/muse_gaiadr4alert'
U=pd.read_csv(f'{W}/unknown_objects_table.csv')
A=pd.read_csv(f'{W}/alerts_real.csv'); S=pd.read_csv(f'{W}/alerts_shifted.csv')
ncp=int((U.roman_disp=='COUNTERPART').sum()); nsat=int(U.mag_flag.fillna('').str.contains('SATURATION').sum())
short='Gaia DR4 science alerts in Roman cones: 15 in 1054, 0 elsewhere; Roman/TNS dispositions, 0 unknown-novel'
assert len(short)<=120,(len(short),short)
def y(s): return Q+str(s).replace(Q,Q+Q)+Q
claim=(f"Measurement only, no new object claimed. Frozen 0.45-degree cone tiles over Roman programs 1049/1062/1084/1018/1054 (25 tiles) were queried in gaiadr4.science_alerts (10,856 rows; name/source_id/transit_id only, joined to gaiadr4.gaia_source for position) via ESA TAP on 2026-12-13, with +0.5-degree declination-shifted control cones. Distinct science alerts in real cones: {len(A)} ({A.groupby('prog').size().to_dict()} by program; all in 1054 bulge, none in 1049/1062/1084/1018), versus {len(S)} distinct in shifted cones. Roman L4 catalogue extraction (proper-motion propagated, position-clustered) gives a <2 arcsec counterpart cluster for {ncp} of 15 alerts ({nsat} saturation-suspect: Gaia G at least 4 mag brighter than the Roman cluster median); Gaia18ajn has no covering catalogue (detector-gap checked by _wcs footprints for the 10 nearest distinct pointings). All 15 alerts carry Transient Name Server AT names (internalname equals the Gaia alert name) in the Fink-mirror TNS tables 2016-2020 fetched 2026-12-13, with SIMBAD and NED 10-arcsec cone dispositions tabulated; {int((U.verdict.str.contains('UNKNOWN-NOVEL')).sum())} alert(s) pass the frozen UNKNOWN-NOVEL gates. Roman epoch variability at the frozen gate: 1 VARIABLE-CANDIDATE (Gaia19epj in F213, catalog-level latent test passed), the rest not tested or no variability in the cached bulge epochs. SSO observation cones are reported as counts only (sibling SSO work owns that topic). Gaia alert epochs are 2014-2020 while Roman visits are 2026-09 to 2026-12, so Roman data characterize the present-day counterpart, not the alert event.")
head=[]
head.append('---'); head.append('id: '+ID)
head.append('name: '+y('Gaia DR4 science alerts inside Roman commissioning footprints: Roman and catalogue dispositions for every alert in the cones'))
head.append('short_description: '+y(short)); head.append('claim: '+y(claim))
head.append('claim_type: measurement'); head.append('status: candidate'); head.append('kind: gaia-dr4-alert-roman-dispositions'); head.append('moving: false')
head.append('discoverer: '+y('@pmcao, Anna Cao, Alex Cao')); head.append('discovered_date: '+y('2026-12-13'))
head.append('viewer: figure'); head.append('images:'); head.append('  cutout: null'); head.append('  cutout_label: null'); head.append('  fov_arcsec: 36'); head.append('  survey: auto'); head.append('  blink_surveys: []'); head.append('  scale_label: null')
head.append('  figure: findings/assets/'+ID+'/fig_skymap.png')
head.append('  figure_caption: '+y('1054 bulge cone tiles (0.45 deg) with real Gaia DR4 science alerts (red stars, 15 distinct) and declination-shifted control alerts (grey crosses). No real alerts were found in the 1049, 1062, 1084 or 1018 cones.'))
head.append('coords:'); head.append('  ra_deg: null'); head.append('  dec_deg: null'); head.append('  epoch_mjd: null')
head.append('identifiers:')
head.append('- Gaia DR4 gaiadr4.science_alerts (10,856 alerts), gaiadr4.alerts_mixedin_sourceids, gaiadr4.sso_alerts/sso_observation via ESA TAP, queried 2026-12-13')
head.append('- Roman programs 1049, 1062, 1084, 1018, 1054 public commissioning release (L4 catalogues)')
head.append('summary_rows:')
for lab,val,dim in [
 ('Distinct DR4 science alerts in real cones', f"{len(A)} (1054: {int((A.prog==1054).sum())}; 1049/1062/1084/1018: 0)", '25 frozen 0.45deg tiles; shifted controls: %d distinct'%len(S)),
 ('Roman counterpart clusters (<2 arcsec)', f'{ncp} of 15', f'{nsat} saturation-suspect; 1 no-coverage (Gaia18ajn, gap-checked)'),
 ('UNKNOWN-NOVEL verdicts', '0 of 15', 'all 15 have TNS AT names via Fink mirror (internalname = Gaia name)'),
 ('Roman VARIABLE-CANDIDATE', '1 (Gaia19epj, F213)', '14.18 to 16.38 mag between 2026-10-08 and 10-19; latent catalog test passed'),
 ('Rules frozen', '2026-12-13', 'before cone counts; Amendments A1-A3 (schema/client/scope) dated in RULES')]:
    head.append('- label: '+y(lab)); head.append('  value: '+y(val)); head.append('  dim: '+y(dim))
head.append('reproduce:'); head.append('  command: sh findings/code/'+ID+'/run_all.sh'); head.append('  files:')
files=[('tables.txt','Concatenated tables: unknown-objects table, cone/TAP logs, known-object logs, and the latent/gap check log'),
('queries_index.txt','Every TAP query text actually sent (inventory, canaries, cones, by-id lookups), concatenated'),
('cone_responses.txt','Science-alert cone response CSVs concatenated (real and shifted tiles)'),
('skydex_grep.txt','Read-only grep of the Skydex findings for the 15 Gaia alert and AT names (Skydex match.py index was empty)'),
('run_all.sh','Gated chain (1 worker, load<27 start, never >=32): inventory, plan, cones, Roman extraction, Gaia stats, known cones, checks, table, Skydex grep, figures, entry'),
('00_inventory.py','TAP_SCHEMA inventory of gaiadr4 alert tables and columns, plus table counts'),
('01_plan.py','Frozen cone-tile plan from per-exposure pointing centres (greedy 0.45deg cover)'),
('02_cones.py','First cone run (superseded; client error-test bug discarded responses, Amendment A2)'),
('02b_cones.py','Active science-alert JOIN-cone queries (real and shifted), cached CSV+ADQL per tile'),
('03b_roman.py','Roman L4 extraction: proper-motion propagation, footprint coverage, nearest sources and position clusters'),
('04_known.py','SIMBAD/NED 10-arcsec cones, TNS mirror cones with control, Skydex match'),
('04b_retry.py','Retry of transiently failed SIMBAD cones'),
('05_gaia_stats.py','By-source_id gaiadr4.all_source_photometry flux ranges and mixed-in source-id lookup'),
('06_table.py','Unknown-objects table builder (frozen gates, cluster counterparts, colours, epoch variability)'),
('07_checks.py','Gaia19epj latent/persistence catalog test; Gaia18ajn WCS footprint check'),
('07b_18ajn.py','Gaia18ajn footprint check over the 10 nearest distinct pointings (180 WCS files)'),
('08_figs.py','Sky-map and Roman-magnitude figures; queries_index.txt and cone_responses.txt bundles'),
('08b_skydex_grep.py','Read-only Skydex findings grep for the 15 alert/AT names'),
('09_entry.py','This entry generator')]
for fn,lab in files:
    head.append('  - path: findings/code/'+ID+'/'+fn); head.append('    label: '+y(lab))
head.append('  data_inputs: ESA Gaia DR4 TAP (gaiadr4.science_alerts, gaiadr4.gaia_source, gaiadr4.all_source_photometry, gaiadr4.alerts_mixedin_sourceids, gaiadr4.sso_observation) queried 2026-12-13 with a generic client name; Roman public commissioning L4 catalogues (1054 via cached per-detector extracts, 1049/1062/1084 via cached per-exposure catalogues; Gaia18ajn via public-bucket _wcs/_cat downloads 2026-12-13); SIMBAD TAP and NED TAP cones 2026-12-13; TNS through the Fink mirror (tables 2016-2020 fetched 2026-12-13, control AT 2026amvp passed)')
head.append('credit:')
head.append('  found_by: '+y('@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'))
head.append('  measured_by: '+y('@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'))
head.append('  observed_by: '+y('Nancy Grace Roman Space Telescope, programs 1049, 1062, 1084, 1018 and 1054 (public commissioning release); Gaia DR4 (ESA)'))
head.append('reported_to: not yet'); head.append('---')
body=[]; body.append('# Gaia DR4 science alerts inside Roman footprints: every alert dispositioned'); body.append('')
body.append('## Unknown-objects table (headline)')
body.append('Every distinct DR4 science alert in the frozen real cones (15, all in program 1054). Roman disposition uses proper-motion-propagated positions and position-clustered catalogue sources; SIMBAD/NED are 10-arcsec TAP cones; TNS is through the Fink mirror. Full columns (colours, epoch medians, Gaia flux ranges, separations) are in tables.txt.')
body.append('')
body.append('| Alert | Gaia G | Roman | Roman mags (AB) | SIMBAD (10as) | NED (10as) | TNS mirror |')
body.append('|---|---|---|---|---|---|---|')
for _,r in U.sort_values('name').iterrows():
    mags=r.roman_med_mag if isinstance(r.roman_med_mag,str) else '{}'
    tnsp=r.tns_mirror.split('|')[0].strip() if isinstance(r.tns_mirror,str) else ''
    nedp=str(r.ned).replace('(nan)','').strip()
    body.append(f"| {r['name']} | {float(r.G):.1f} | {r.roman_disp} (n={int(r.n_cluster_rows)}, {int(r.n_position_clusters)} clusters) | {mags} | {r.simbad} | {nedp} | {tnsp} |")
body.append('')
body.append('## What was searched')
body.append('TAP_SCHEMA inventory first (gaiadr4: 120 tables): gaiadr4.science_alerts has 10,856 rows and only four columns (name, solution_id, source_id, transit_id) - no position - so cones join gaiadr4.gaia_source on source_id. gaiadr4.alerts_mixedin_sourceids has 150 rows (none of the 15 alert sources appear in it). gaiadr4.sso_alerts (22,476 rows) also has no position; its observations table gaiadr4.sso_observation was cone-queried for counts only (Amendment A3: a sibling agent owns SSO x Roman linkage): 53,142 observation rows / 5,999 distinct transits in the real cones (1049: 1,352 obs/187 transits; 1054: 51,790 obs/5,812 transits; 0 in 1062/1084/1018 cones). No gaiadr4 table named *epoch_photometry* exists; gaiadr4.all_source_photometry (per-source flux quartiles/min/max) was queried by source_id for the 15 alerts (Gaia flux-range amplitudes in tables.txt). Cone geometry: 25 tiles of radius 0.45 deg covering the per-exposure pointing centres of programs 1049 (1 tile), 1062 (1), 1084 (4), 1018 (1; the single stray pointing at RA=138.27 deg excluded) and 1054 (18), frozen in RULES.md on 2026-12-13 before any cone counts.')
body.append('')
body.append('## Frozen rules and amendments')
body.append('RULES.md froze tables in scope, the 0.45-deg tiles, shifted-cone controls (+0.5 deg in Dec), propagation from gaiadr4.gaia_source ref_epoch with pmra/pmdec per Roman exposure, the 2-arcsec counterpart / 2-5 arcsec ambiguous radii, epoch-variability gate (range >0.30 mag and >5 sigma between >2-day epoch groups), and the UNKNOWN-NOVEL gate (Roman disposition plus no SIMBAD/NED/TNS-mirror match within 10 arcsec). Novelty gate first: the Skydex gaia-dr4-unlisted-transients finding is the inverse problem (DR4 short-lived sources not in alerts, no Roman data); sibling agents cover DR4 source correlation, DR4 variability tables, NSS and SSO - no Roman-footprint Gaia-alert census exists. Amendments: A1 after inventory (join-cone because science_alerts has no ra/dec; counts separate); A2 client bug (the first cone run discarded every HTTP-200 response because its error test matched ERROR inside phot_g_mean_flux_over_error - zero counts were taken from that run - then the identical queries were re-run); A3 SSO reduced to counts. A second client bug (NaN ra_psf rows defeating argmin in the bulge extracts) was fixed before any disposition was taken.')
body.append('')
body.append('## Roman characterisation')
body.append(f"Of the 15 alerts, {ncp} have a position-clustered Roman counterpart within 2 arcsec in covering exposures; Gaia18ajn has none because no tested footprint covers it (the position falls in a detector gap for the 10 nearest distinct pointings, checked against public _wcs s_region polygons - not a non-detection limit). Crowding matters: several alerts have 2-4 position clusters within 2 arcsec across exposures (nearest-source flips), so magnitudes and colours are taken from the primary cluster only and cluster counts are tabulated. {nsat} alerts are saturation-suspect (Gaia G at least 4 mag brighter than the Roman cluster median: Gaia18cfl, Gaia19axw, Gaia19epl) - their Roman catalogue fluxes are unreliable and the nearest catalogue source may be a blend fragment or neighbour. Colours are primary-cluster filter medians (for example Gaia17ahr F062-F213 = 7.7, an extremely red bulge source; Gaia19dru F087-F213 = -1.1). Roman epoch coverage is thin (bulge cached catalogues cover 1-16 exposures per alert over 1-2 dates per filter), so variability is NOT-TESTED for most alerts plainly: Gaia DR4 alerts date from 2014-2020 and Roman visits from 2026-09, so Roman data cannot confirm or refute the alert event itself. The one VARIABLE-CANDIDATE at the frozen gate is Gaia19epj in F213 (14.18 mag on 2026-10-08, 16.38 on 2026-10-19, single position cluster); the catalog-level latent/persistence test passed (no AB<17 source within 2 px of the same detector pixel in the preceding two exposures; nearest such sources were at least 5 px away), but blend variability in this crowded field is not excluded and this is reported as a candidate only. No host offset is claimed: alert counterparts are point-like catalogue sources in the bulge, and no extragalactic host test was triggered.")
body.append('')
body.append('## Controls')
body.append(f"Shifted cones (+0.5 deg Dec, identical queries) returned {len(S)} distinct alerts (1054: {int((S.prog==1054).sum()) if len(S) else 0}, 1084: {int((S.prog==1084).sum()) if len(S) else 0}), comparable to the real 15 in 1054 - the bulge alert density is high everywhere in the Galactic plane and the real cones are not alert-enriched. Per-tile real vs shifted counts, all TAP retries and failures, are in tables.txt and cone_responses.txt. Canaries (must-return): gaia_source Sirius-field cone and the science_alerts JOIN top-5 both passed before bulk cones; SIMBAD/NED Sirius-field 600-arcsec controls passed; the TNS-mirror control (AT 2026amvp) passed.")
body.append('')
body.append('## Known-object dispositions')
body.append('All 15 alerts have a TNS AT name in the Fink mirror with internalname equal to the Gaia alert name (for example Gaia19axw = AT 2019brx, Gaia16bsf = AT 2016hyx) - the Gaia alerts were published to TNS, so none is unknown in that sense; the frozen UNKNOWN-NOVEL count is 0. SIMBAD 10-arcsec cones name, among others, a CV? (Gaia16bsf), ASASSN -17no (Gaia18ajn), OGLE-2019-BLG-0140 (Gaia19axw, a microlensing event), OGLE eclipsing/LPV entries offset by 5-9 arcsec (Gaia19dsl, Gaia19eom - neighbours in this crowded field, tabulated with separations), and HD 316359 (Gaia19epl, the bright saturated star). Four SIMBAD cones initially failed and were retried successfully (04b_retry.py). NED cones return 2MASS/WISEA or AT entries within 10 arcsec for every position (NED prefphytype was empty in the TAP responses, so NED rows are id+separation only); in the bulge a 10-arcsec NED hit is not by itself an identification. The Skydex match.py run reported 0 findings in its local index, so that path was not effective and is recorded as such; a read-only grep of the Skydex findings for the 15 alert/AT names is in skydex_grep.txt. Direct TNS was not scripted (it refuses scripted requests); TNS statements are through the Fink mirror, tables 2016-2020 fetched 2026-12-13.')
body.append('')
body.append('## What failed or was not checked')
body.append('ESA TAP: intermittent HTTP 503/408 responses during cones, all succeeded on retry except the discarded first run (Amendment A2); every query and response is cached in work and bundled as queries_index.txt/cone_responses.txt. Not checked: pixel-level Roman stamps (catalogue-level only; the latent test for the one variability candidate was catalog-level, as stated); Roman coverage outside the cached bulge extracts for alerts other than Gaia18ajn (the bulge cache is a subset of the 942 program-1054 exposures, so covered-exposure counts are cache-limited and stated per alert); LMC/deep-field Roman characterisation is moot (zero alerts in those cones); SSO alert-level dispositions (counts only, sibling scope); Skydex index match was ineffective as described. Query dates: ESA TAP, SIMBAD, NED 2026-12-13; TNS mirror fetch 2026-12-13.')
body.append('')
body.append('## Figures')
body.append(f"findings/assets/{ID}/fig_skymap.png: 1054 cone tiles with real (red stars) and shifted-control (grey crosses) alerts. findings/assets/{ID}/fig_roman.png: Gaia G versus Roman cluster median magnitude (red = saturation-suspect) and the Gaia19epj F213 epoch points.")
dest='skydex/muse_gaiadr4alert/'+ID
os.makedirs(dest+'/assets',exist_ok=True); os.makedirs(dest+'/code',exist_ok=True)
open(dest+'/'+ID+'.md','w').write(chr(10).join(head+['']+body)+chr(10))
for fn in ['fig_skymap.png','fig_roman.png']: shutil.copy(f'{W}/results/'+fn,dest+'/assets/'+fn)
codefiles=['00_inventory.py','01_plan.py','02_cones.py','02b_cones.py','03b_roman.py','04_known.py','04b_retry.py','05_gaia_stats.py','06_table.py','07_checks.py','07b_18ajn.py','08_figs.py','08b_skydex_grep.py','09_entry.py','run_all.sh']
for fn in codefiles: shutil.copy('code/muse_gaiadr4alert/'+fn,dest+'/code/'+fn)
shutil.copy(f'{W}/tables.txt',dest+'/code/tables.txt')
shutil.copy(f'{W}/results/queries_index.txt',dest+'/code/queries_index.txt')
shutil.copy(f'{W}/results/cone_responses.txt',dest+'/code/cone_responses.txt')
shutil.copy(f'{W}/results/skydex_grep.txt',dest+'/code/skydex_grep.txt')
print('written',dest+'/'+ID+'.md','short',len(short),'ncp',ncp,'nsat',nsat)
