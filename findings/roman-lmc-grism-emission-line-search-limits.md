---
id: roman-lmc-grism-emission-line-search-limits
name: 'Roman LMC grism field: emission-line search limits (geometry not validated)'
short_description: '1028 LMC grism geometry fails frozen wave-1 validation on all detectors; no search run'
claim: 'The wave-1 (PFAC, program 1088) hierarchical grism geometry model does not transfer to the program 1028 LMC field under its own frozen usability criteria. On the only two 1028 grism exposures (2026-10-04, 97.7 s each, centre 80.389, -69.431), per-detector leave-one-out MADs of the trace offset and wavelength zero point are 7.8-24.5 px and 93.3-196.6 px among detectors with a finite LOO value (the rest are undefined/infinite with under 5 pool stars per exposure) (frozen limit 8 px each; wave-1 PFAC usable detectors measured 2.0-3.9 px in t_ref), and no detector reaches the frozen minimum of 40 tightened pool stars with a passing MAD. Because no detector passes, the pre-set positive-control and candidate search were not run: the 37 SIMBAD-known PN/HII/Em* sources matched in the footprint were catalogued but not extracted, and no emission-line candidate and no sensitivity limit are claimed for this field. The failure is specific and documented: in this crowded field (~15,000 F146 sources per detector) the wave-1 per-star wavelength fits pile up on grid edges and the catalogue-isolation criterion admits 0 of 84 pilot stars, whereas the sparse PFAC field validated cleanly.'
claim_type: null-result
status: candidate
kind: grism-emission-line-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-grism-emission-line-search-limits/strip_wfi01.webp
    label: 'WFI01 grism strip of the one clean pilot star (program 1028, _0001): the trace is one of dozens of near-vertical neighbour traces in the 130 px window'
  - src: findings/assets/roman-lmc-grism-emission-line-search-limits/loo_mads.webp
    label: 'Leave-one-out MADs per detector for the 1028 grism hierarchical model against the frozen 8 px limit'
  crosshair: false
  fov_arcsec: 14
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1028
summary_rows:
- label: Searched for geometry
  value: 36 detector-exposures (2 grism exposures x 18 detectors)
  dim: '2026-10-04T04:30:22 and 04:32:26 UTC, 97.682 s each, centre RA 80.3893 Dec -69.4311 roll 95.09; sources from the same-pointing F146 catalogues (295,523 sources)'
- label: Detectors passing frozen geometry criteria
  value: '0 of 18'
  dim: 'Frozen (wave-1 verbatim): pool >=40, LOO MAD a<=8 px, t_ref<=8 px, sig_centre<=3.2 px, k 0.9-1.2; observed LOO MADs are tens to hundreds of px'
- label: Candidate search run
  value: 'None (0 stacks)'
  dim: 'Stopped at the geometry gate per the pre-written rules; no candidate, control or injection spectrum was extracted for the search'
- label: Known emitters in footprint
  value: 37 matched in SIMBAD
  dim: '8 PN, 6 HII, 20 Em*, 2 Be*, 1 QSO within 2 arcsec of an F146 source (Harvard TAP cone, NGC 6543 control returned); catalogued, not extracted'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1028 (CAR-086 alignment field in the LMC); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-emitter positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1028
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Geometry fails frozen validation on all 18 detectors; no LMC grism search run
  plot:
    mode: line
    x_label: Detector
    y_label: Leave-one-out MAD (px), capped at 200
    y_ref: 8
    series:
    - label: "a (trace offset)"
      color: "#257de0"
      points: [[1, 24.5, 0.0],[2, 19.2, 0.0],[3, 15.9, 0.0],[4, 17.1, 0.0],[5, 200.0, 0.0],[6, 200.0, 0.0],[7, 200.0, 0.0],[8, 200.0, 0.0],[10, 22.9, 0.0],[11, 13.1, 0.0],[12, 7.8, 0.0],[13, 13.6, 0.0],[14, 200.0, 0.0],[15, 200.0, 0.0],[16, 15.6, 0.0],[17, 200.0, 0.0],[18, 200.0, 0.0]]
    - label: "t_ref (wavelength zero point)"
      color: "#f47230"
      points: [[1, 122.8, 0.0],[2, 164.5, 0.0],[3, 101.0, 0.0],[4, 149.1, 0.0],[5, 200.0, 0.0],[6, 200.0, 0.0],[7, 200.0, 0.0],[8, 200.0, 0.0],[10, 146.1, 0.0],[11, 131.1, 0.0],[12, 196.6, 0.0],[13, 93.3, 0.0],[14, 200.0, 0.0],[15, 200.0, 0.0],[16, 114.9, 0.0],[17, 200.0, 0.0],[18, 200.0, 0.0]]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the public bucket and the local index.'
  data_inputs: 'Public Roman bucket program 1028 L2 grism frames and L4 F146 catalogues (anonymous read-only); SIMBAD Harvard TAP cone searches'
---

## What was attempted

Program 1028 has exactly two Level-2 grism exposures (36 detector-exposures including all 18 detectors), taken 2026-10-04 at 04:30:22 and 04:32:26 UTC with 97.682 s each, at centre RA 80.3893, Dec -69.4311 (roll 95.09), with same-pointing F146 imaging (60 s) and prism exposures in the same sequence. This is the LMC extension of the wave-1 PFAC grism census (program 1088, PR 726), which validated the hierarchical geometry model on WFI01-03 only (leave-one-out MAD of t_ref 2.0-3.9 px). The rules for this field were written and dated before any candidate spectrum was extracted, copying the wave-1 usability thresholds verbatim: a detector is usable only with at least 40 tightened pool stars, leave-one-out MAD at most 8 px in both the trace offset a and the wavelength zero point t_ref, centre trace width at most 3.2 px and dispersion scale k between 0.9 and 1.2. The only pre-unblinding adaptations were forced by the inventory and the field itself: at most two frames per source exist (the wave-1 eight-frame minimum is impossible), the catalogue magnitudes are single-band F146 (no F106/F129/F158/F184 imaging covers this pointing), and the per-star wavelength fit gains a free SED slope.

## Geometry validation: the documented failure point

Geometry was measured independently on all 36 detector-exposures from each detector's own bright stars (widened grid t_ref -620..-260 px, k 0.95-1.15, as required by the high-redshift handover). The failure has three measured parts, each absent or mild in PFAC. First, crowding: with about 15,000 F146 sources per detector, the wave-1 catalogue-isolation criterion (no source within 2 mag in a 12 x 1500 px window) admits 0 of the 84 pilot stars on WFI01. Second, wavelength fits: per-star t_ref and k pile up on the grid edges (87 of 99 WFI01 pilot stars wedge-flagged even after adding a free SED slope), because neighbouring traces cross the extraction strip and contaminate both the profile and its sideband background; the median stacked profile of 45 randomly aligned stars sits at 0.4-0.7 of plateau everywhere with no zero regions, and split-half zero-point estimates disagree by about 100 px. Third, counts: the tightened pool (centroid scatter <0.7 px, wavelength-fit rms <0.25, m<20) totals only about 35-40 stars per detector over both exposures on WFI01-03. The resulting hierarchical leave-one-out MADs are tens to hundreds of pixels on every detector (attached figure and tables), against the frozen 8 px limit and the 2.0-3.9 px achieved on PFAC WFI01-03. Two rescue diagnostics (per-star refits with k fixed to the PFAC surface, and median-stacked profiles) failed the same thresholds and were not adopted; the thresholds were not loosened.

## Positive controls and the search that was not run

SIMBAD (Harvard TAP, control query NGC 6543 returned) gives 586 PN/HII/WR/Em*/Be*/AGN rows within 1.3 degrees; 37 match an F146 source within 2 arcsec inside the footprint (8 PN including SMP LMC 115, 6 HII, 20 Em*, 2 Be*, 1 QSO). Per the pre-written rules these controls are extracted only after a detector passes geometry; none did, so no control, candidate or injection spectrum was extracted and no line flux, sensitivity or candidate count is claimed for this field. The latent-image test is likewise not applicable: nothing is claimed from any single visit or any visit. A future attempt would need a crowding-aware geometry (for example joint trace/profile modelling of the full strip, or geometry transferred from the PFAC detectors and re-validated by a crowding-robust statistic) — that re-validation, not airmass or exposure time, is the blocker here.

## What was not checked

- No emission-line search, continuum-star control, anti-line/blank control or pixel injection was run on 1028, because the geometry gate failed first; the wave-1 PFAC sensitivity (about 1.6e-16 erg/s/cm2 at 6 sigma in deep stacks) does not transfer to two 98 s exposures and is not quoted as a limit here.
- DESI and other external lists were not queried for this field (no candidate rests on them).
- The prism exposures at the same pointing were not used; the wave-1 prism geometry validation exists only for PFAC/EDFS detectors.

## Reproduce

The attached code bundle contains the inventory, source builder, SIMBAD cone and matching scripts, the copied wave-1 pipeline (speclib, geometry, hierarchical model, extraction, stacking) with its 1028 adaptations marked, the geometry summary and the rules file with dated amendments. `run_all.sh` lists the commands in order. Downloaded grism frames and F146 catalogues are not bundled; the scripts refetch only the needed files from the public bucket.
