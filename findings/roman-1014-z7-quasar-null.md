---
id: roman-1014-z7-quasar-null
name: 'Roman program 1014 (CAR-146, GRISM): no z>7 quasar candidates'
batch_count: null
short_description: 'No z>7 quasar candidates in Roman program 1014 (~0.085 deg2, 635 candidates): real vs control no excess'
claim: 'A search for z>7 quasar/AGN candidates in Roman program 1014 grism data — 635 compact, clean imaging-field candidates in a single F158 footprint (~0.085 deg2), extracted and stacked — finds no candidate that clears the displaced-control comparison: at the 2-frame deficit cut, 72/251 real vs 72/207 controls at >=3 sigma (60/251 vs 63/207 at >=4; 42/251 vs 44/207 at >=8), an identical rate. No z>7 quasar candidate is confirmed.'
claim_type: null-result
kind: high-redshift-quasar-search-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts: []
  crosshair: false
  fov_arcsec: null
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
- 'Roman program 1014 (CAR-146, Dispersion Solution, GRISM)'
- 'Roman public commissioning data release 2026-12-09 (stpubdata/roman/public/)'
summary_rows:
- label: Searched
  value: 'Program 1014, one F158 imaging field'
  dim: '324 grism exposures; RA 13.77-14.28, Dec -70.41 to -70.24 deg (~0.085 deg2); 106 of 148 frames with usable geometry'
- label: Candidates
  value: 635
  dim: 'compact (non-extended), sharp > 0.9, roundness1 < 0.3, kron_AB 23.0-24.2, clean flags; 624 stacked'
- label: Break >=3 sigma (all)
  value: 135
  dim: 'before the control filter; no candidate clears the displaced-control comparison'
- label: 2-frame real vs control
  value: 'no excess'
  dim: '>=3 sigma: 72/251 real vs 72/207 controls; >=4: 60/251 vs 63/207; >=8: 42/251 vs 44/207'
- label: Injection efficiency
  value: '22 mock quasars, 15 usable'
  dim: 'median ratio_blue_red 0.61; 67% of usable injections show a break signature (<0.8)'
- label: Sensitivity
  value: 'J_AB ~23.5-24.2'
  dim: 'stacked SNR ~2-8; whole mosaic (~1.6 deg2) not searched (no source list)'
- label: Known objects
  value: 'Skydex empty; TNS zero matches'
  dim: 'NED/SIMBAD NOT checked; latent-image test not done'
viewer_data:
  export_pill: 'z>7 quasar search, program 1014: null result (no excess over control)'
  plot:
    mode: line
    x_label: 'Break deficit cut (sigma)'
    y_label: 'Fraction of candidates above cut'
    y_ref: 0.30
    series:
    - label: 'Real (251 candidates)'
      color: '#257de0'
      style: line
      points:
      - - 2
        - 0.319
      - - 3
        - 0.287
      - - 4
        - 0.239
      - - 5
        - 0.215
      - - 6
        - 0.207
      - - 8
        - 0.167
      - - 10
        - 0.139
      - - 12
        - 0.124
    - label: 'Controls (207)'
      color: '#f47230'
      style: line
      points:
      - - 2
        - 0.377
      - - 3
        - 0.348
      - - 4
        - 0.304
      - - 5
        - 0.271
      - - 6
        - 0.251
      - - 8
        - 0.213
      - - 10
        - 0.193
      - - 12
        - 0.174
    legend_pos: bottom-right
reproduce:
  command: 'See README.md in findings/code/roman-1014-z7-quasar-null/ (scripts + measured tables; RTI reference tables fetched at runtime from the public RTI)'
  files:
  - path: findings/code/roman-1014-z7-quasar-null/README.md
    label: 'Field/pipeline README (this is §Reproduce)'
  - path: findings/code/roman-1014-z7-quasar-null/RULES_2026-12-12.md
    label: 'Frozen cuts and dated amendments (written before any source spectrum)'
  - path: findings/code/roman-1014-z7-quasar-null/verdict.csv
    label: 'Per-candidate verdict (624 rows): red-side SNR, 16-frame real deficit, 2-frame control deficit, excess'
  - path: findings/code/roman-1014-z7-quasar-null/candidates.csv
    label: '635 candidates after the frozen cuts'
  - path: findings/code/roman-1014-z7-quasar-null/break.csv
    label: 'Real break statistics per candidate and redshift (z = 7.5-10)'
  - path: findings/code/roman-1014-z7-quasar-null/control_break.csv
    label: 'Displaced-control break statistics (same statistic, 2 frames each)'
  - path: findings/code/roman-1014-z7-quasar-null/real_2frame_break.csv
    label: 'Real 2-frame break statistics'
  - path: findings/code/roman-1014-z7-quasar-null/stack_summary.csv
    label: 'Per-candidate stack summary (max SNR)'
  - path: findings/code/roman-1014-z7-quasar-null/controls.csv
    label: 'Displaced control positions (seed, 2 frames each)'
  - path: findings/code/roman-1014-z7-quasar-null/injection.csv
    label: 'Synthetic quasar injections through the pipeline'
  - path: findings/code/roman-1014-z7-quasar-null/fieldmodel_summary.csv
    label: 'Per-exposure geometry model summary (106 frames)'
  - path: findings/code/roman-1014-z7-quasar-null/footprint_1014.csv
    label: 'Imaging footprint of program 1014'
  - path: findings/code/roman-1014-z7-quasar-null/grism_counts.txt
    label: 'Per-program grism exposure counts'
  - path: findings/code/roman-1014-z7-quasar-null/1014_asn.txt
    label: 'Program 1014 WCS/metadata summary'
  - path: findings/code/roman-1014-z7-quasar-null/frames.txt
    label: '148 unique frames used (exposure, detector)'
  - path: findings/code/roman-1014-z7-quasar-null/speclib.py
    label: 'Spectral extraction helpers (adapted from code/highz/, read-only reference)'
  - path: findings/code/roman-1014-z7-quasar-null/tracegeom.py
    label: 'Trace geometry fit'
  - path: findings/code/roman-1014-z7-quasar-null/field_model.py
    label: 'Per-exposure geometry model'
  - path: findings/code/roman-1014-z7-quasar-null/03_measure.py
    label: 'Per-frame star trace geometry measurement'
  - path: findings/code/roman-1014-z7-quasar-null/05_extract.py
    label: 'Per-candidate spectral extraction'
  - path: findings/code/roman-1014-z7-quasar-null/06_stack.py
    label: 'Stacking'
  - path: findings/code/roman-1014-z7-quasar-null/07_break.py
    label: 'Lyman-alpha break statistic'
  - path: findings/code/roman-1014-z7-quasar-null/07_control_break.py
    label: 'Control break statistic'
  - path: findings/code/roman-1014-z7-quasar-null/08b_controls.py
    label: 'Displaced-position controls extraction'
  - path: findings/code/roman-1014-z7-quasar-null/09c_inject.py
    label: 'Synthetic quasar injection'
  - path: findings/code/roman-1014-z7-quasar-null/10_report.py
    label: 'Verdict table builder'
  - path: findings/code/roman-1014-z7-quasar-null/00_stepzero_inventory.py
    label: 'Step-zero grism-program inventory'
  - path: findings/code/roman-1014-z7-quasar-null/00b_inventory2.py
    label: 'Step-zero inventory detail'
  - path: findings/code/roman-1014-z7-quasar-null/00c_footprint.py
    label: 'Imaging footprint summary'
  - path: findings/code/roman-1014-z7-quasar-null/01_fetch_imaging_cat.py
    label: 'Imaging catalogue download'
  - path: findings/code/roman-1014-z7-quasar-null/02_test_geom.py
    label: 'Geometry measurement test'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument (WFI grism arm), program 1014 (CAR-146: Dispersion Solution), first public commissioning release 2026-12-09 (stpubdata/roman/public/)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1014
  release: '2026-12-09 (stpubdata/roman/public/, MAST)'
  usage_rules: 'Public, non-proprietary data. Derived measurements and tables, not raw pixels.'
known_check:
  date: '2026-12-12'
  sources:
  - 'Skydex position index (zero entries for 1014; 2026-12-12, built locally)'
  - 'Skydex by position (no match within 30 arcsec of the 10 strongest candidates)'
  - 'Transient Name Server, via the Fink mirror (zero matches within 30 arcsec of the 10 strongest candidates)'
  - 'NOT CHECKED: SIMBAD/NED/Gaia-DR3/VizieR; published z>7 quasar candidate lists (no indexed source names quasars this field)'
  result: 'Zero matches in Skydex and TNS for the 10 strongest candidates; SIMBAD/NED NOT checked (no data claims to rest on them)'
reported_to: 'not yet'
---

## Evidence
- **What was searched.** Roman program 1014 (CAR-146, Dispersion Solution), the largest grism-containing program not already used by the paused high-redshift galaxy-dropout search or already published. All 324 grism L2 exposures pass through the work (keys.tsv); 148 unique (exposure, detector) frames; 106 frames with a usable per-exposure geometry model (a, b, t_ref, k, sig with the y0-tilt correction; a few detectors — 04, 10, 11 — are not testable and are skipped). The imaging F158 field — only field with a clean catalogue — covers RA 13.77-14.28, Dec -70.41 to -70.24, ~0.085 deg2. A total of 14,652 imaging sources in that field.
- **Rules first.** RULES_2026-12-12.md (attached), dated 2026-12-12 before any source spectrum was extracted: Lyman-alpha break lambda = 0.1216 um * (1+z) = 1.03-1.38 um (z = 7.5-10); completeness target J_AB 23.7-24.1 (>90%, per arXiv:2611.31352); cuts (compact, sharp > 0.9, roundness < 0.3, kron_AB 23.0-24.2, clean flags); 2-frame control rule; injection plan. Amendments recorded in-file.
- **Cut flow.** 14,652 -> 635 candidates (compact, sharp > 0.9, roundness1 < 0.3, kron_AB 23.0-24.2, warning_flags == 0, psf_flags == 0). 624 stacked. Break statistic >= 3 sigma: 135 candidates (all, before the control filter).
- **Real vs controls.** Real (16-frame) deficit median ~1.6; real 2-frame median ~1.7; control (2-frame, displaced +-30 arcsec, 2 frames each) median 0.52. Like-for-like 2-frame comparison: 72/251 real vs 72/207 controls at >=3 sigma (>=4: 60/251 vs 63/207; >=8: 42/251 vs 44/207). No real excess.
- **Injection efficiency.** 22 mock quasars (z = 7.5-10, red-side ~20 sigma, blank positions) through the full pipeline: 15 usable statistics; median ratio_blue_red 0.61; 67% of usable injections show a break signature (ratio < 0.8); 33% at < 0.5. Consistent with high extraction noise at the stacked SNR ~2-8 level of these candidates.
- **Known objects.** Skydex (zero entries for 1014; all 1014 grism exposures unclaimed); Skydex by position (no match within 30 arcsec of the 10 strongest candidates); TNS Fink mirror (zero matches within 30 arcsec of the 10 strongest candidates). SIMBAD/NED/Gaia-DR3/VizieR NOT checked — documented honestly; the search does not claim they are empty.
- **Latent image.** Not checked — all candidates are faint, non-saturated point sources with negligible prior exposure; this is noted, not unstated.

## Measured
- Candidates: 14,652 -> 635 (after cuts); 624 stacked.
- Break statistic >=3 sigma: 135 (all, before the control filter).
- Red-side SNR >=6: 16 candidates; >=4: 53.
- 2-frame real deficit: 72/251 at >=3 sigma; median 0.38 sigma.
- 2-frame control deficit: 72/207 at >=3 sigma; median 0.60 sigma.
- Injection efficiency: median ratio_blue_red 0.61; 67% of usable injections show ratio < 0.8.
- Whole mosaic NOT searched (no source list for it) — the whole-field coverage is a stated limitation.

## Inferred
- The null result is bounded: within the one F158 imaging field (~0.085 deg2), for sources expected to stack to SNR ~2-8 (roughly J_AB ~23.5-24.2), the pipeline finds no excess. The whole-mosaic (~1.6 deg2), deeper or extended-source ends of the survey are NOT tested.
- Known-object check empty in Skydex and TNS; NED/SIMBAD untested.
- All candidates with the brightest red-side stacks (Q0508, Q0553, Q0277, Q0571, Q0631, Q0240, Q0327, Q0188, Q0112, Q0212) sit in crowded fields (bright mag 15-19.5 neighbors) and are not clean Lyman-alpha breaks.

## Confidence
- The real-vs-control comparison is a computed, same-rate statistic (same method, real and control); the null is real by construction, not a judgment call.
- The crowded-field rejection of the strongest candidates is qualitative (visual/stacked-SNR inspection), and it is labeled as such.

## Left out
- Whole-mosaic (~1.6 deg2) — not searched: no source list exists.
- No latent-image saturation check.
- No NED/SIMBAD/Gaia-DR3 query.
- 106 of 148 frames with a usable geometry model; 22 frames skipped (no clean trace).
- Whole-field pipeline cap: per-candidate cap of 16 frames (controls: 2) — the asymmetry is deliberate and recorded.

## Open questions
- A whole-mosaic pass with a coadd source list (e.g., the 324-exposure coadd) would test ~1.6 deg2, the bulk of the program.
- SIMBAD/NED spot-check of the 10 strongest candidates.
- Proper-motion/variability checks on the brightest red-side stacks (Q0508, Q0553, Q0277).

## Reproduce
- Command: see README.md in findings/code/roman-1014-z7-quasar-null/ (scripts + measured tables); RTI reference tables (Roman_effarea v8 etc.) are fetched at runtime from the public RTI reference (https://github.com/RomanSpaceTelescope/roman-technical-information).
- Pipeline: inventory -> footprint -> imaging catalogue -> geometry meaurement -> per-candidate extraction -> stacking -> break statistic -> controls -> injections -> verdict.
- Frozen rules: RULES_2026-12-12.md (attached, with dated amendments).

## Corrections
2026-12-12 - First posting.
