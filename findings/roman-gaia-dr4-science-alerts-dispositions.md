---
id: roman-gaia-dr4-science-alerts-dispositions
name: 'Gaia DR4 science alerts inside Roman commissioning footprints: Roman and catalogue dispositions for every alert in the cones'
short_description: 'Gaia DR4 science alerts in Roman cones: 15 in 1054, 0 elsewhere; Roman/TNS dispositions, 0 unknown-novel'
claim: 'Measurement only, no new object claimed. Frozen 0.45-degree cone tiles over Roman programs 1049/1062/1084/1018/1054 (25 tiles) were queried in gaiadr4.science_alerts (10,856 rows; name/source_id/transit_id only, joined to gaiadr4.gaia_source for position) via ESA TAP on 2026-12-13, with +0.5-degree declination-shifted control cones. Distinct science alerts in real cones: 15 ({1054: 15} by program; all in 1054 bulge, none in 1049/1062/1084/1018), versus 14 distinct in shifted cones. Roman L4 catalogue extraction (proper-motion propagated, position-clustered) gives a <2 arcsec counterpart cluster for 14 of 15 alerts (3 saturation-suspect: Gaia G at least 4 mag brighter than the Roman cluster median); Gaia18ajn has no covering catalogue (detector-gap checked by _wcs footprints for the 10 nearest distinct pointings). All 15 alerts carry Transient Name Server AT names (internalname equals the Gaia alert name) in the Fink-mirror TNS tables 2016-2020 fetched 2026-12-13, with SIMBAD and NED 10-arcsec cone dispositions tabulated; 0 alert(s) pass the frozen UNKNOWN-NOVEL gates. Roman epoch variability at the frozen gate: 1 VARIABLE-CANDIDATE (Gaia19epj in F213, catalog-level latent test passed), the rest not tested or no variability in the cached bulge epochs. SSO observation cones are reported as counts only (sibling SSO work owns that topic). Gaia alert epochs are 2014-2020 while Roman visits are 2026-09 to 2026-12, so Roman data characterize the present-day counterpart, not the alert event.'
claim_type: measurement
status: candidate
kind: gaia-dr4-alert-roman-dispositions
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-gaia-dr4-science-alerts-dispositions/fig_skymap.png
  figure_caption: '1054 bulge cone tiles (0.45 deg) with real Gaia DR4 science alerts (red stars, 15 distinct) and declination-shifted control alerts (grey crosses). No real alerts were found in the 1049, 1062, 1084 or 1018 cones.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 gaiadr4.science_alerts (10,856 alerts), gaiadr4.alerts_mixedin_sourceids, gaiadr4.sso_alerts/sso_observation via ESA TAP, queried 2026-12-13
- Roman programs 1049, 1062, 1084, 1018, 1054 public commissioning release (L4 catalogues)
summary_rows:
- label: 'Distinct DR4 science alerts in real cones'
  value: '15 (1054: 15; 1049/1062/1084/1018: 0)'
  dim: '25 frozen 0.45deg tiles; shifted controls: 14 distinct'
- label: 'Roman counterpart clusters (<2 arcsec)'
  value: '14 of 15'
  dim: '3 saturation-suspect; 1 no-coverage (Gaia18ajn, gap-checked)'
- label: 'UNKNOWN-NOVEL verdicts'
  value: '0 of 15'
  dim: 'all 15 have TNS AT names via Fink mirror (internalname = Gaia name)'
- label: 'Roman VARIABLE-CANDIDATE'
  value: '1 (Gaia19epj, F213)'
  dim: '14.18 to 16.38 mag between 2026-10-08 and 10-19; latent catalog test passed'
- label: 'Rules frozen'
  value: '2026-12-13'
  dim: 'before cone counts; Amendments A1-A3 (schema/client/scope) dated in RULES'
reproduce:
  command: sh findings/code/roman-gaia-dr4-science-alerts-dispositions/run_all.sh
  files:
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/tables.txt
    label: 'Concatenated tables: unknown-objects table, cone/TAP logs, known-object logs, and the latent/gap check log'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/queries_index.txt
    label: 'Every TAP query text actually sent (inventory, canaries, cones, by-id lookups), concatenated'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/cone_responses.txt
    label: 'Science-alert cone response CSVs concatenated (real and shifted tiles)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/skydex_grep.txt
    label: 'Read-only grep of the Skydex findings for the 15 Gaia alert and AT names (Skydex match.py index was empty)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/run_all.sh
    label: 'Gated chain (1 worker, load<27 start, never >=32): inventory, plan, cones, Roman extraction, Gaia stats, known cones, checks, table, Skydex grep, figures, entry'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/00_inventory.py
    label: 'TAP_SCHEMA inventory of gaiadr4 alert tables and columns, plus table counts'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/01_plan.py
    label: 'Frozen cone-tile plan from per-exposure pointing centres (greedy 0.45deg cover)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/02_cones.py
    label: 'First cone run (superseded; client error-test bug discarded responses, Amendment A2)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/02b_cones.py
    label: 'Active science-alert JOIN-cone queries (real and shifted), cached CSV+ADQL per tile'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/03b_roman.py
    label: 'Roman L4 extraction: proper-motion propagation, footprint coverage, nearest sources and position clusters'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/04_known.py
    label: 'SIMBAD/NED 10-arcsec cones, TNS mirror cones with control, Skydex match'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/04b_retry.py
    label: 'Retry of transiently failed SIMBAD cones'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/05_gaia_stats.py
    label: 'By-source_id gaiadr4.all_source_photometry flux ranges and mixed-in source-id lookup'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/06_table.py
    label: 'Unknown-objects table builder (frozen gates, cluster counterparts, colours, epoch variability)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/07_checks.py
    label: 'Gaia19epj latent/persistence catalog test; Gaia18ajn WCS footprint check'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/07b_18ajn.py
    label: 'Gaia18ajn footprint check over the 10 nearest distinct pointings (180 WCS files)'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/08_figs.py
    label: 'Sky-map and Roman-magnitude figures; queries_index.txt and cone_responses.txt bundles'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/08b_skydex_grep.py
    label: 'Read-only Skydex findings grep for the 15 alert/AT names'
  - path: findings/code/roman-gaia-dr4-science-alerts-dispositions/09_entry.py
    label: 'This entry generator'
  data_inputs: ESA Gaia DR4 TAP (gaiadr4.science_alerts, gaiadr4.gaia_source, gaiadr4.all_source_photometry, gaiadr4.alerts_mixedin_sourceids, gaiadr4.sso_observation) queried 2026-12-13 with a generic client name; Roman public commissioning L4 catalogues (1054 via cached per-detector extracts, 1049/1062/1084 via cached per-exposure catalogues; Gaia18ajn via public-bucket _wcs/_cat downloads 2026-12-13); SIMBAD TAP and NED TAP cones 2026-12-13; TNS through the Fink mirror (tables 2016-2020 fetched 2026-12-13, control AT 2026amvp passed)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, programs 1049, 1062, 1084, 1018 and 1054 (public commissioning release); Gaia DR4 (ESA)'
reported_to: not yet
---

# Gaia DR4 science alerts inside Roman footprints: every alert dispositioned

## Unknown-objects table (headline)
Every distinct DR4 science alert in the frozen real cones (15, all in program 1054). Roman disposition uses proper-motion-propagated positions and position-clustered catalogue sources; SIMBAD/NED are 10-arcsec TAP cones; TNS is through the Fink mirror. Full columns (colours, epoch medians, Gaia flux ranges, separations) are in tables.txt.

| Alert | Gaia G | Roman | Roman mags (AB) | SIMBAD (10as) | NED (10as) | TNS mirror |
|---|---|---|---|---|---|---|
| Gaia16bsf | 17.9 | COUNTERPART (n=3, 3 clusters) | {'f184': 17.96, 'f213': 17.59} | Gaia 16bsf (CV?) | 2MASS J17452876-2809220 | 266.369836 -28.156171: 1 within 10 arcsec; nearest AT 2016hyx at 0.1 arcsec |
| Gaia17ahr | 19.2 | COUNTERPART (n=9, 3 clusters) | {'f062': 24.62, 'f184': 16.9, 'f213': 16.89} | 2MASS J17402991-2908070 (LP*) | AT 2017ahs | 265.124668 -29.135318: 1 within 10 arcsec; nearest AT 2017ahs at 0.1 arcsec |
| Gaia17cac | 19.7 | COUNTERPART (n=8, 2 clusters) | {'f184': 19.02, 'f213': 18.57} | 2MASS J17445820-2947540 (Y*?) | AT 2017gaf | 266.242542 -29.798367: 1 within 10 arcsec; nearest AT 2017gaf at 0.1 arcsec |
| Gaia18ajn | 19.2 | NO-COVERAGE-CACHED (n=0, 0 clusters) | {} | ASASSN -17no (ev) | 2MASS J17493622-3055443 | 267.400348 -30.929168: 1 within 10 arcsec; nearest AT 2018tm at 0.1 arcsec |
| Gaia18cfk | 19.1 | COUNTERPART (n=3, 1 clusters) | {'f087': 20.37, 'f213': 18.02} | no match within 10 arcsec | WISEA J175026.14-293658.5 | 267.609173 -29.617079: 1 within 10 arcsec; nearest AT 2018fdq at 0.2 arcsec |
| Gaia18cfl | 13.7 | COUNTERPART (n=3, 1 clusters) | {'f062': 24.01, 'f184': 18.37, 'f213': 18.42} | [B61]  9 (Em*) | 2MASS J17455517-2658108 | 266.479920 -26.969681: 1 within 10 arcsec; nearest AT 2018fdr at 0.1 arcsec |
| Gaia18cxt | 20.5 | COUNTERPART (n=2, 1 clusters) | {'f213': 16.93} | no match within 10 arcsec | WISEA J175158.42-282220.7 | 267.991677 -28.370724: 1 within 10 arcsec; nearest AT 2018her at 0.0 arcsec |
| Gaia19axw | 16.9 | COUNTERPART (n=2, 4 clusters) | {'f087': 21.43} | OGLE-2019-BLG-0140 (*) | 2MASS J17532742-2819115 | 268.364201 -28.319921: 1 within 10 arcsec; nearest AT 2019brx at 0.0 arcsec |
| Gaia19bht | 18.1 | COUNTERPART (n=3, 1 clusters) | {'f213': 18.97} | 2MASS J17553529-2900083 (LP?) | 2MASS J17553524-2900186 | 268.896678 -29.004813: 1 within 10 arcsec; nearest AT 2019djz at 0.0 arcsec |
| Gaia19bhw | 19.6 | COUNTERPART (n=1, 1 clusters) | {'f213': 18.83} | no match within 10 arcsec | 2MASS J17491770-3051066 | 267.323085 -30.851471: 1 within 10 arcsec; nearest AT 2019dla at 0.1 arcsec |
| Gaia19dru | 16.6 | COUNTERPART (n=3, 4 clusters) | {'f087': 14.95, 'f213': 16.05} | no match within 10 arcsec | 2MASS J17542210-2842596 | 268.591837 -28.715348: 1 within 10 arcsec; nearest AT 2019ony at 0.0 arcsec |
| Gaia19dsl | 18.3 | COUNTERPART (n=3, 1 clusters) | {'f213': 18.74} | OGLE BLG-ECL-172476 (EB*) | 2MASS J17542154-2917106 | 268.589878 -29.288295: 1 within 10 arcsec; nearest AT 2019orr at 0.1 arcsec |
| Gaia19eom | 17.6 | COUNTERPART (n=3, 1 clusters) | {'f213': 18.81} | OGLE BLG-LPV-103956 (LP*) | 2MASS J17534439-2951114 | 268.434914 -29.853246: 1 within 10 arcsec; nearest AT 2019sri at 0.1 arcsec |
| Gaia19epj | 16.6 | COUNTERPART (n=4, 1 clusters) | {'f213': 14.19} | no match within 10 arcsec | 2MASS J17471968-3001268 | 266.832031 -30.024144: 1 within 10 arcsec; nearest AT 2019srz at 0.0 arcsec |
| Gaia19epl | 10.8 | COUNTERPART (n=2, 1 clusters) | {'f213': 19.17} | HD 316359 (Em*) | WISEA J174819.56-303046.4 | 267.081538 -30.512958: 1 within 10 arcsec; nearest AT 2019ssb at 0.0 arcsec |

## What was searched
TAP_SCHEMA inventory first (gaiadr4: 120 tables): gaiadr4.science_alerts has 10,856 rows and only four columns (name, solution_id, source_id, transit_id) - no position - so cones join gaiadr4.gaia_source on source_id. gaiadr4.alerts_mixedin_sourceids has 150 rows (none of the 15 alert sources appear in it). gaiadr4.sso_alerts (22,476 rows) also has no position; its observations table gaiadr4.sso_observation was cone-queried for counts only (Amendment A3: a sibling agent owns SSO x Roman linkage): 53,142 observation rows / 5,999 distinct transits in the real cones (1049: 1,352 obs/187 transits; 1054: 51,790 obs/5,812 transits; 0 in 1062/1084/1018 cones). No gaiadr4 table named *epoch_photometry* exists; gaiadr4.all_source_photometry (per-source flux quartiles/min/max) was queried by source_id for the 15 alerts (Gaia flux-range amplitudes in tables.txt). Cone geometry: 25 tiles of radius 0.45 deg covering the per-exposure pointing centres of programs 1049 (1 tile), 1062 (1), 1084 (4), 1018 (1; the single stray pointing at RA=138.27 deg excluded) and 1054 (18), frozen in RULES.md on 2026-12-13 before any cone counts.

## Frozen rules and amendments
RULES.md froze tables in scope, the 0.45-deg tiles, shifted-cone controls (+0.5 deg in Dec), propagation from gaiadr4.gaia_source ref_epoch with pmra/pmdec per Roman exposure, the 2-arcsec counterpart / 2-5 arcsec ambiguous radii, epoch-variability gate (range >0.30 mag and >5 sigma between >2-day epoch groups), and the UNKNOWN-NOVEL gate (Roman disposition plus no SIMBAD/NED/TNS-mirror match within 10 arcsec). Novelty gate first: the Skydex gaia-dr4-unlisted-transients finding is the inverse problem (DR4 short-lived sources not in alerts, no Roman data); sibling agents cover DR4 source correlation, DR4 variability tables, NSS and SSO - no Roman-footprint Gaia-alert census exists. Amendments: A1 after inventory (join-cone because science_alerts has no ra/dec; counts separate); A2 client bug (the first cone run discarded every HTTP-200 response because its error test matched ERROR inside phot_g_mean_flux_over_error - zero counts were taken from that run - then the identical queries were re-run); A3 SSO reduced to counts. A second client bug (NaN ra_psf rows defeating argmin in the bulge extracts) was fixed before any disposition was taken.

## Roman characterisation
Of the 15 alerts, 14 have a position-clustered Roman counterpart within 2 arcsec in covering exposures; Gaia18ajn has none because no tested footprint covers it (the position falls in a detector gap for the 10 nearest distinct pointings, checked against public _wcs s_region polygons - not a non-detection limit). Crowding matters: several alerts have 2-4 position clusters within 2 arcsec across exposures (nearest-source flips), so magnitudes and colours are taken from the primary cluster only and cluster counts are tabulated. 3 alerts are saturation-suspect (Gaia G at least 4 mag brighter than the Roman cluster median: Gaia18cfl, Gaia19axw, Gaia19epl) - their Roman catalogue fluxes are unreliable and the nearest catalogue source may be a blend fragment or neighbour. Colours are primary-cluster filter medians (for example Gaia17ahr F062-F213 = 7.7, an extremely red bulge source; Gaia19dru F087-F213 = -1.1). Roman epoch coverage is thin (bulge cached catalogues cover 1-16 exposures per alert over 1-2 dates per filter), so variability is NOT-TESTED for most alerts plainly: Gaia DR4 alerts date from 2014-2020 and Roman visits from 2026-09, so Roman data cannot confirm or refute the alert event itself. The one VARIABLE-CANDIDATE at the frozen gate is Gaia19epj in F213 (14.18 mag on 2026-10-08, 16.38 on 2026-10-19, single position cluster); the catalog-level latent/persistence test passed (no AB<17 source within 2 px of the same detector pixel in the preceding two exposures; nearest such sources were at least 5 px away), but blend variability in this crowded field is not excluded and this is reported as a candidate only. No host offset is claimed: alert counterparts are point-like catalogue sources in the bulge, and no extragalactic host test was triggered.

## Controls
Shifted cones (+0.5 deg Dec, identical queries) returned 14 distinct alerts (1054: 13, 1084: 1), comparable to the real 15 in 1054 - the bulge alert density is high everywhere in the Galactic plane and the real cones are not alert-enriched. Per-tile real vs shifted counts, all TAP retries and failures, are in tables.txt and cone_responses.txt. Canaries (must-return): gaia_source Sirius-field cone and the science_alerts JOIN top-5 both passed before bulk cones; SIMBAD/NED Sirius-field 600-arcsec controls passed; the TNS-mirror control (AT 2026amvp) passed.

## Known-object dispositions
All 15 alerts have a TNS AT name in the Fink mirror with internalname equal to the Gaia alert name (for example Gaia19axw = AT 2019brx, Gaia16bsf = AT 2016hyx) - the Gaia alerts were published to TNS, so none is unknown in that sense; the frozen UNKNOWN-NOVEL count is 0. SIMBAD 10-arcsec cones name, among others, a CV? (Gaia16bsf), ASASSN -17no (Gaia18ajn), OGLE-2019-BLG-0140 (Gaia19axw, a microlensing event), OGLE eclipsing/LPV entries offset by 5-9 arcsec (Gaia19dsl, Gaia19eom - neighbours in this crowded field, tabulated with separations), and HD 316359 (Gaia19epl, the bright saturated star). Four SIMBAD cones initially failed and were retried successfully (04b_retry.py). NED cones return 2MASS/WISEA or AT entries within 10 arcsec for every position (NED prefphytype was empty in the TAP responses, so NED rows are id+separation only); in the bulge a 10-arcsec NED hit is not by itself an identification. The Skydex match.py run reported 0 findings in its local index, so that path was not effective and is recorded as such; a read-only grep of the Skydex findings for the 15 alert/AT names is in skydex_grep.txt. Direct TNS was not scripted (it refuses scripted requests); TNS statements are through the Fink mirror, tables 2016-2020 fetched 2026-12-13.

## What failed or was not checked
ESA TAP: intermittent HTTP 503/408 responses during cones, all succeeded on retry except the discarded first run (Amendment A2); every query and response is cached in work and bundled as queries_index.txt/cone_responses.txt. Not checked: pixel-level Roman stamps (catalogue-level only; the latent test for the one variability candidate was catalog-level, as stated); Roman coverage outside the cached bulge extracts for alerts other than Gaia18ajn (the bulge cache is a subset of the 942 program-1054 exposures, so covered-exposure counts are cache-limited and stated per alert); LMC/deep-field Roman characterisation is moot (zero alerts in those cones); SSO alert-level dispositions (counts only, sibling scope); Skydex index match was ineffective as described. Query dates: ESA TAP, SIMBAD, NED 2026-12-13; TNS mirror fetch 2026-12-13.

## Figures
findings/assets/roman-gaia-dr4-science-alerts-dispositions/fig_skymap.png: 1054 cone tiles with real (red stars) and shifted-control (grey crosses) alerts. findings/assets/roman-gaia-dr4-science-alerts-dispositions/fig_roman.png: Gaia G versus Roman cluster median magnitude (red = saturation-suspect) and the Gaia19epj F213 epoch points.
