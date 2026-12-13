---
id: roman-commissioning-bulge-single-cluster-brightening-limits
name: 'Roman program 1054 bulge single-cluster brightening search: limits'
short_description: 'Single-cluster brightening search in 1054 bulge night 2; 0 claim-ready candidate(s), limits stated'
claim: 'A frozen single-cluster brightening search was run on Roman program 1054 night-2 F146 light curves (108 units, 2282987 searched star-units with sigma_frac<=0.025 of 3669710 usable of 3939712 catalogue stars; 35 exposures per unit in 10 clusters, event clusters are the five 5-exposure clusters). Rules were frozen on 2026-12-13 before any single-cluster statistic was computed (Amendment A1 correcting the cluster inventory only). An event requires a cluster-median excess of at least 30% at significance at least 8, at least three points at least 15% elevated, neighbouring clusters below 35% of the excess (fast decline), no other cluster at least half the excess, aperture confirmation, and a catalogue centroid cut; inverted and shuffled-epoch controls went through the identical pipeline. C1-C6 passers: real 0, inverted 1, shuffled 0; all-catalogue-cut passers: real 0, inverted 0, shuffled 0. Pixel vetting on Level-2 stamps (cap 20) and on-disk known-variable checks leave 0 claim-ready single-cluster brightening candidate(s); no supernova type or rate is claimed for an hour-scale event. Catalogue-level injections give: A=0.30: 1541/4800 (0.321); A=0.60: 4349/4800 (0.906); A=1.20: 4288/4800 (0.893).'
claim_type: null-result
status: candidate
kind: bulge-single-cluster-brightening-limits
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
  figure: findings/assets/roman-commissioning-bulge-single-cluster-brightening-limits/stage_counts.webp
  figure_caption: 'Stage counts: C1-C3 triggers, C1-C6 passers and all-catalogue-cut passers for real, inverted and shuffled-epoch data through the identical pipeline.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 night 2 (2026-09-29/30), F146, 108 units x 35 exposures
summary_rows:
- label: 'searched star-units (real)'
  value: '2282987'
  dim: 'of 3669710 usable of 3939712 catalogue stars; 108 units x 5 multi-exposure clusters'
- label: 'C1-C6 passers real / inverted / shuffled'
  value: '0 / 1 / 0'
  dim: 'deduped real passers in tables; pixel-pass 0; claim-ready 0'
- label: 'cuts frozen'
  value: '2026-12-13 05:11 UTC'
  dim: 'before any single-cluster statistic; A1 05:20 UTC inventory correction only'
- label: 'injection recovery (all catalogue cuts)'
  value: 'A=0.30: 1541/4800 (0.321); A=0.60: 4349/4800 (0.906); A=1.20: 4288/4800 (0.893)'
  dim: 'catalogue-level, pixel stage excluded; full cells in tables'
reproduce:
  command: sh findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/run_all.sh
  files:
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/tables.txt
    label: 'tables.txt'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/run_all.sh
    label: 'run_all.sh'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/run_queue.py
    label: 'run_queue.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/01_search.py
    label: '01_search.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/prep_lib.py
    label: 'prep_lib.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/02_collect.py
    label: '02_collect.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/03_inject.py
    label: '03_inject.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/04_pixelvet.py
    label: '04_pixelvet.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/05_catalogue.py
    label: '05_catalogue.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/06_figures.py
    label: '06_figures.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/07_entry.py
    label: '07_entry.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/calcut.py
    label: 'calcut.py'
  - path: findings/code/roman-commissioning-bulge-single-cluster-brightening-limits/common.py
    label: 'common.py'
  data_inputs: 'Existing bulge night-2 light-curve products (read only) and public Level-2 cal images for pixel vetting; on-disk bycatch and passF tables for known checks; no new external catalogue queries except the Fink TNS mirror for pixel passers'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge single-cluster brightening search: limits

## What was searched

Program 1054 night 2 (2026-09-29/30), F146: 108 field-detector units, 35 exposures each in 10 clusters (five clusters of five exposures at 1.37-minute cadence, then five pairs about 20 minutes apart). Night 1 is excluded (trailed first exposures; stated limit). Existing light-curve products were reused read-only with the occulters/eclipse detrending: PSF flux primary (OTHER_BAD_PIXEL not rejected), per-exposure common mode subtracted, per-star MAD sigma; aperture02 as confirmation. Of 3939712 catalogue stars 3669710 are usable and 2282987 meet sigma_frac<=0.025 (searched).

This observable is distinct from the earlier bulge searches, which is why it was run: the bulge within-night Paczynski search required at least two significant clusters and vetoed flare-better curves (F4/F6), the bulge2 and two-epoch searches are day-scale matched epoch pairs, PR908 bulgecross is a recovery census of catalogued variables, PR850 microlens is PFAC symmetric bumps, PR903 and the bulge transit search are periodic dips, and the PR636 flare entry states program 1054 was not searched. A single-cluster event here is therefore not a re-run of any of those; it is also not evidence of a supernova by itself (a supernova does not decline within the hour), and no type or rate is claimed.

## Frozen definition (2026-12-13 05:11 UTC, before any single-cluster statistic)

Event cluster excess at least 30% (cluster median), significance at least 8, at least three points at least 15% elevated and at least half the cluster points elevated, previous and next cluster medians below 35% of the excess (fast decline), no other cluster at least half the excess, aperture02 cluster median at least 15% and at least 40% of the PSF excess, and (claim stage) centroid shift below 3 sigma and 0.25 px on both axes, plus pixel vetting. Event clusters are only the five-exposure clusters; cluster 0 (no predecessor) is diagnostic only. Amendment A1 (05:20 UTC, pilot aggregate counts only) corrected the cluster inventory (five pairs, not singles) with no threshold change.

## Real versus controls

- C1-C3 triggers: real 125, inverted 208, shuffled 80.
- C1-C6 passers: real 0, inverted 1, shuffled 0.
- All catalogue cuts: real 0, inverted 0, shuffled 0.

Controls are identical code on sign-flipped residuals (inverted) and per-star exposure permutations (shuffled, seed 20261213+crc32(unit)). Full per-unit counts are in tables.txt (stage_counts.csv). Among real C1-C3 triggers the later-cut pass counts are C4 88/125, C5 41/125 and C6 0/125 (aperture confirmation is the binding cut for real triggers; inverted C6 count is 3); per-row cut values for every C1-C3 trigger are in tables.txt (all_C123_rows.csv).

## Deduped passers

- none

## Pixel vetting

Cap 20 by cluster significance. Pass requires whole-PSF excess at least half the catalogue excess with 2.5px/6px ratio in [0.4,2.5], largest single pixel below 60% of the 6-px excess, centroid within 1 px, both orthogonal ~10-arcsec shifted apertures below 35% of the on-source excess, and the latent test passed (no saturated pixel within 3 px in the preceding exposure and estimated latent 1.2e-4 x predecessor peak below 20% of the in-event excess flux). Pixel-pass rows: 0. Per-row verdicts (P1-P5, predecessor saturation, latent estimate, shifted excesses) are in tables.txt (pixel_vet.csv); rows above the cap are listed not_vetted_cap and are not claimed.

## Injections (catalogue level)

Single-cluster multiplications (1+A) in one multi-exposure cluster of sampled searched stars, identical prep (common mode fixed from real data) and cuts, pixel stage excluded: A=0.30: 1541/4800 (0.321); A=0.60: 4349/4800 (0.906); A=1.20: 4288/4800 (0.893). Full cells by amplitude, magnitude and sigma are in tables.txt. These efficiencies bound only this exact single-cluster shape at these amplitudes; they are not a supernova rate.

## Known-object checks

Skydex index (10 arcsec, AT 2026amvp control in tables), on-disk bycatch A/B/C, bulge passF_real and muse_eclipse passers within 2 arcsec flag KNOWN (see catalogue_checks.csv in tables.txt; known<2as rows: 0). TNS was checked through the Fink mirror with the AT 2026amvp control for pixel passers only (tns_check.txt in tables.txt). SIMBAD/VSX direct were not attempted beyond the on-disk tables: not checked.

## Limits and not checked

- Night 1, the five 2-exposure clusters as event clusters, cluster 0 as a claim, stars with sigma_frac>0.025, and pixel-level injections are out of scope (stated limits).
- A stellar flare or a fast-rising variable on a catalogue star produces the same catalogue shape; pixel pass alone does not establish a supernova, and no type/rate claim is made.
- Crowding (nn_distance) and median sharpness are recorded per passer in tables.txt; no host-association claim is made beyond those recorded values and the stamp measurements.
- SIMBAD/VSX direct: not checked. TNS: mirror only, pixel passers only. Live (online) validator: not run by this agent; offline validator is run at staging.

## Artefacts in this folder

- findings/assets/roman-commissioning-bulge-single-cluster-brightening-limits/stage_counts.webp
- findings/assets/roman-commissioning-bulge-single-cluster-brightening-limits/injection_recovery.webp
