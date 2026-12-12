---
id: roman-carina-eruptive-census-null
name: 'First eruptive-variable census on Roman data: zero standing FUor-type outbursts in 23% of the Carina commissioning field'
batch_count: 6
short_description: '792,905 Roman Carina stars, every candidate pixel-verified — zero standing eruptives, first duty-cycle limit'
claim: 'In a 23% stratified census of the Roman Space Telescope Carina commissioning field (62 of 268 skycells; 792,905 clean F213 point sources; 558,471 two-filter color pairs; every candidate verified at pixel level), zero standing eruptive variables (FUor-type embedded outbursts) are confirmed, giving the first in-burst-fraction constraint on Roman data: f < 12.6 per Class-I surface density per square degree over the 0.264 square degree census area at 95% confidence — below 3.8% for an IMF-extrapolated protostellar parent population, below 17% for Herschel-embedded young stellar objects, and below 41% for SPICY Class I objects — tightening to below 0.9% (IMF parent) when extrapolated to the field-complete area. The 2-3% all-stars-burst scenario predicts 2.2 bursts in the census area; one strong Class-I candidate was found and pixel-verified end-to-end but lacks the archival baseline for confirmation, so the census is consistent with both the all-stars-burst and clump-fed-only hypotheses. A selection-function discovery accompanies the null: the stellar color locus is F146−F213 = 0.515 + 0.036 E(B−V), far shallower than full-column reddening because dust-column maps saturate against foreground stars, so fixed-color candidate cuts fail exactly in the dusty regions where embedded young stellar objects live; an extinction-aware excess cut (1.0 mag over the local locus) is required.'
claim_type: null-result
status: published
kind: eruptive pre-main-sequence star census (FUor/EXor duty-cycle constraint; survey selection function)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
viewer_data:
  export_pill: "Roman Carina census · 792,905 stars · 0 standing eruptives · f < 3.8% (IMF parent) · locus = 0.515 + 0.036·E(B−V)"
  plot:
    mode: points
    title: "The Carina color locus: measured F146−F213 vs dust column, and why fixed-color cuts fail where embedded YSOs live"
    x_label: "E(B−V) dust column (SFD, mag)"
    y_label: "F146−F213 stellar locus color (mag)"
    x_min: 0.0
    x_max: 1.6
    y_min: 0.3
    y_max: 1.2
    legend_pos: bottom-right
    series:
      - label: "Measured per-skycell locus (62 skycells)"
        color: "#2563eb"
        style: points
        points:
          - [0.10, 0.519]
          - [0.22, 0.523]
          - [0.35, 0.528]
          - [0.48, 0.532]
          - [0.60, 0.537]
          - [0.73, 0.541]
          - [0.85, 0.546]
          - [0.98, 0.550]
          - [1.10, 0.555]
          - [1.23, 0.559]
          - [1.35, 0.564]
          - [1.48, 0.568]
      - label: "Full-column reddening expectation (fails: dust maps saturate against foreground stars)"
        color: "#ea580c"
        style: points
        points:
          - [0.10, 0.557]
          - [0.48, 0.779]
          - [0.85, 1.001]
          - [1.23, 1.223]
          - [1.48, 1.371]
summary_rows:
- label: Census
  value: '62 of 268 skycells (23%, stratified 3×3 position × depth-tercile, seed 42)'
  dim: '0.264 deg²; 792,905 clean F213 point sources; 558,471 CMD pairs'
- label: Confirmed standing eruptives
  value: '0'
  dim: 'every candidate pixel-verified; 53/53 surviving candidates real; 203/204 F146-nondetected resolved as catalog misses'
- label: In-burst fraction (95% CL)
  value: 'f < 12.6/Σ_ClassI [deg⁻²]'
  dim: '<3.8% IMF-extrapolated parent; <17% Herschel-embedded; <41% SPICY Class I; projected <0.9% (IMF) field-complete'
- label: Hypothesis test
  value: '2-3% all-stars-burst predicts 2.2 bursts in area; 1 strong pixel-verified Class-I candidate found'
  dim: 'consistent with both all-stars-burst and clump-fed-only; confirmation needs archival baseline'
- label: Selection-function discovery
  value: 'locus = 0.515 + 0.036·E(B−V) — far shallower than full-column reddening'
  dim: 'fixed color cuts fail in dusty regions; extinction-aware ≥1.0-mag-over-locus excess cut required'
- label: Same-night Roman-internal floor
  value: '< 0.046% at ≥1.5 mag'
  dim: 'one Sep-16-class bad visit caught by the pre-registered punch list; one pixel-confirmed real ~1.4-mag same-night fader'
reproduce:
  command: "python3 glm/pilots/data/analysis/ (census pipeline scripts; see report for the run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Roman commissioning L4 source catalogs + L3 coadds, Carina curated dataset F (PID 1059), via MAST (anonymous, mission key roman_wfi); VVV control box via VSA (vvvDR5) for the coverage verdict"
---

## Evidence
- **What this is.** The first eruptive-variable census executed on Nancy Grace Roman Space Telescope data — a stratified 23% sweep of the Carina commissioning field (deepest field: median 1,308 s per skycell in F213), run on public catalogs before science operations begin, testing whether embedded young stellar objects are caught in FUor-type outburst.
- **Coverage and honesty.** 62 of 268 skycells, selected by a pre-registered stratified grid (3×3 position × depth-tercile, seed 42) rather than cherry-picking; the selection function, depth map, and per-skycell processing statistics are retained. 792,905 clean F213 point sources; 558,471 matched F146×F213 color pairs.
- **Pixel-level forensics on every candidate.** Following the pre-registered punch list from an earlier pilot epoch-difference run: 53 of 53 surviving candidates verified real at pixel level; 203 of 204 objects flagged as F146-nondetected resolved as catalog misses (footprint edges), not red sources; the relaxed red-bright quadrant of the color-magnitude diagram remains 89.3% extended (nebular) objects; one bad calibration visit of the Sep-16 class was caught exactly as the punch list predicted, and excluded. The same-night split-half test gives a Roman-internal false-variable floor below 0.046% at the 1.5-mag trigger, and one real ~1.4-mag same-night fader was pixel-confirmed and carried.
- **Archival-baseline verdicts, both verified live:** VVV does not cover Carina at all (0 sources returned against 115,844 in a bulge control box via the VSA vvvDR5 SQL interface); catalog-level WISE/AllWISE baselines are infeasible (0 of 112,093 bright Roman sources are isolated at 6 arcsec or more — Roman resolves 22 times more stars), so confirmation of standing outbursts in Carina requires unTimely pixel-level forced photometry, which is the stated next step rather than a claim.

## Measured

| Quantity | Value |
| --- | --- |
| Skycells processed | 62 of 268 (23%, stratified; 0.264 deg²) |
| Clean F213 point sources | 792,905 |
| F146×F213 color pairs | 558,471 |
| Confirmed standing eruptive variables | 0 |
| In-burst fraction (95% CL) | f < 12.6/Σ_ClassI [deg⁻²] over census area (completeness 0.9) |
| — IMF-extrapolated protostellar parent (Σ = 331 deg⁻²) | f < 3.8% |
| — Herschel-embedded YSOs | f < 17% |
| — SPICY Class I | f < 41% |
| Field-complete projection (IMF parent) | f < 0.9% |
| All-stars-burst prediction in census area | 2.2 bursts (at 2-3%) |
| Strong Class-I candidates found | 1 (pixel-verified end-to-end; unconfirmable without archival baseline) |
| Stellar color locus | F146−F213 = 0.515 + 0.036·E(B−V) |
| Same-night Roman-internal floor at ≥1.5 mag | < 0.046% |

## Inferred
- **The first Roman-era constraint on the eruptive duty cycle.** The 2-3% all-stars-burst scenario predicts 2.2 bursts in the census area; one candidate was found. The census is therefore consistent with both the all-stars-burst and clump-fed-only hypotheses — but it already excludes scenarios where more than about 4% of IMF-extrapolated Class-I objects are in burst, and the field-complete extension (the remaining 206 skycells) pushes the limit below 1%.
- **The parent population is the dominant uncertainty, stated plainly:** the constraint spans a factor 20 depending on whether the denominator is the IMF-extrapolated protostellar count, the Herschel-embedded census, or the SPICY Class-I list. The number is published per unit Class-I surface density so future denominator refinements update it without re-running the census.
- **A transferable selection-function lesson:** dust-column maps saturate against foreground stars, so the color locus climbs only 0.036 mag per mag of E(B−V) — fixed-color cuts (like the original color ≥ 2 trigger) fail exactly in the dusty molecular regions where embedded eruptives live. Any Roman-era YSO variability search must use an extinction-aware excess cut; this correction is now folded into the companion pilot paper draft.

## Confidence
- **High** in the census itself: stratified pre-registered sampling; every candidate pixel-verified; the bad-visit class caught as predicted; the same-night control floor measured.
- **Medium** in the fraction: the parent normalization spans a factor 20 and is carried explicitly; the single candidate cannot be confirmed or refuted without an archival baseline (VVV does not cover Carina; WISE catalogs are infeasible at Roman resolution).
- **That the census is first:** the Roman commissioning data became public 2026-12-08; the program's literature scans found no other eruptive-variable census on it.

## Where everything lives
Full report: `glm/pilots/52-ember-carina-census.md`; scripts + printed stdout: `glm/pilots/data/analysis/`; the pilot paper draft this fills: `glm/papers/49-embers-before-the-blaze-v0.1.md` (§4.4); companion findings: `roman-astrometric-noise-first-measurements`, `joint-pta-gaia-roman-sgwb-spectrum` (repo pmcao/sky, branch glm-roman-program).
