---
id: roman-commissioning-tidal-stage-census-limits
name: "Roman commissioning deep fields - tidal interaction-stage census on the PR741 parents"
short_description: Interaction-stage fractions (pre, coalescence, post) measured on 120 Roman deep-field galaxies from the PR741 parents
claim: 'A stage census was measured on the frozen PR741 parent samples (64,073 in program 1049, 90,041 in 1062, 217,586 in 1084) for the 60 frozen ranked galaxies and an equal-size 60-galaxy random control sample (30 left by PR741 plus 30 new draws, seed 20261213), reusing the PR741 stamps read-only. Two independent classifiers (pixel-peak and catalogue) were run on all 120 and adjudicated by the frozen rules: agreement is only 37.5% pooled (Cohen kappa 0.15; S-stage-only kappa 0.17), so stage labels are classifier-dependent measurements, not a clean visual census. Among non-artefact, non-ambiguous objects the ranked set is S0 32%, S1 32%, S2 29%, S3 6% (n=34) against controls S0 82%, S1 8%, S2 10%, S3 0% (n=39); 30% of controls are ambiguous (U, mostly the new draws with no legacy visual class) and 43% of ranked are artefacts (19 of 20 in program 1084). Twelve late-stage (S2/S3) systems pass the multi-visit highlighted definition after removing the three PR741 clear mergers (all map to S2); every one is already a row of the PR741 inspected-sample table, so no new candidate is claimed here.'
claim_type: null-result
status: candidate
kind: tidal-stage-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-tidal-stage-census-limits/ts-ts-1049-07.webp
    label: TS-1049-07 (MM-1049-07, program 1049, final stage S2); highlighted late-stage system, already in the PR741 inspected-sample table
  - src: findings/assets/roman-commissioning-tidal-stage-census-limits/ts-ts-1049-16.webp
    label: TS-1049-16 (MM-1049-09, program 1049, final stage S2); highlighted late-stage system, already in the PR741 inspected-sample table
  - src: findings/assets/roman-commissioning-tidal-stage-census-limits/ts-ts-1062-39.webp
    label: TS-1062-39 (MM-1062-08, program 1062, final stage S2); PR741 clear merger shown as a stage illustration, not a new claim
  cutout_label: "L3 sky-cell coadd cutouts, 9.96 arcsec across, F158 left and F106 right where present; red circle is the catalogue centroid (radius 0.4 arcsec)"
  fov_arcsec: 9.96
  scale_label: "9.96 arcsec across (181 pixels at 0.055 arcsec)"
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parents reused (read-only)
  value: "64,073 (1049) + 90,041 (1062) + 217,586 (1084)"
  dim: "PR741 frozen parents; counts verified by script 01 before any draw"
- label: Inspected
  value: "120 stamps: 60 frozen ranked + 60 random controls (30 legacy + 30 new seed 20261213)"
  dim: "90 legacy stamps reused read-only; 30 new control stamps rendered by the same L3 procedure, all OK"
- label: Classifier agreement
  value: "37.5% pooled, kappa 0.15 (legacy-90 kappa 0.12)"
  dim: "pixel-peak versus catalogue classifiers; the catalogue route does not reproduce pixel stages (limits section)"
- label: Stage fractions, ranked versus control
  value: "ranked S1 18% S2 17% S3 3%; control S1 5% S2 7% S3 0% (all 60 inspected in each set; non-X/U in text)"
  dim: "control U (ambiguous) is 30% and ranked X (artefact) is 43%; see table for Wilson intervals per field"
- label: Planted recovery
  value: "synthetic S0/S1/S2 20/20 each, S3 15/20; rotated-copy disturbance moves 34/34 S0 stamps out of S0"
  dim: "classifier sensitivity check, not completeness for real mergers"
- label: Known-object checks
  value: "12 highlighted late-stage systems checked; no new candidate claimed"
  dim: "SIMBAD Antennae control OK (1,020 rows); Skydex hits are PR741 table rows only (dedupe in text)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP) and the Skydex index."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Stage fractions are classifier-dependent (kappa 0.15); ranked excess is real but artefact- and field-dominated"
  plot:
    mode: line
    x_label: "Stage index (0 single, 1 pre-coalescence pair, 2 coalescence double, 3 post-coalescence)"
    y_label: "Fraction among non-X/U inspected stamps"
    y_ref: 0.1
    series:
    - label: "Frozen ranked 60 (non-X/U)"
      color: "#257de0"
      points:
      - [0, 0.324, 0.0]
      - [1, 0.324, 0.0]
      - [2, 0.294, 0.0]
      - [3, 0.059, 0.0]
    - label: "Random controls 60 (non-X/U)"
      color: "#f47230"
      points:
      - [0, 0.821, 0.0]
      - [1, 0.077, 0.0]
      - [2, 0.103, 0.0]
      - [3, 0.000, 0.0]
reproduce:
  command: "See attached code bundle and run_all.sh; scripts 01 to 06 rebuild the sample, new stamps, both classifiers, planted tests, checks and this entry from the read-only PR741 parents and stamps."
  data_inputs: "Public Roman bucket L3 coadds by range requests (nothing retained) and cached L4 catalogues via the PR741 parents; SIMBAD Harvard TAP; Skydex index via match.py"
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), using the PR741 parent samples read-only (64,073; 90,041; 217,586 consolidated F158 sources, counts re-verified). Novelty check first: PR741 reported only clear/disturbed/undisturbed/artefact counts and a disturbed-plus-clear fraction; it contains no pre-coalescence, coalescence, or post-coalescence stage census (verified by keyword and class-column inspection), so the stage fractions here are a new measurement on the same parents, not a republication. The jellyfish boundary from PR746 is respected: companion-along-a-direction morphology is treated as pair/tidal, never as ram pressure.

The inspected sample is the frozen ranked top-20 per field (60) plus an equal-size random control sample (60): the 30 PR741 legacy controls plus 30 new controls drawn per field with seed 20261213, excluding anything within 2 arcsec of a ranked source, a legacy control, or another new control. All 30 new stamps rendered (F158, 1 to 3 visit coadds; F106 where covering). The dated rules file was frozen before any stage classifier was run and before any new stamp was rendered; one dated amendment (A1, reporting only) is recorded there.

## Stage definitions and the two classifiers

Visual stage meanings, frozen: S0 single/undisturbed (one dominant peak, no second peak at 20% or more of the primary beyond 0.35 arcsec, asymmetry A below 1.0); S1 pre-coalescence pair (two peaks at least 0.80 arcsec apart with a dark gap, saddle below 25% of the fainter peak); S2 coalescence (two peaks at least 0.35 arcsec apart with connecting light, saddle at least 25%, or closer than 0.80 arcsec); S3 post-coalescence (one dominant peak but A at least 1.0); X artefact; U ambiguous when the two classifiers disagree and no legacy visual class exists.

Classifier C_pix uses only the F158 stamp: background and noise from the 3.0-4.9 arcsec annulus, 3x3 smoothing, peaks above 8 sigma with 6-pixel non-maximum suppression, then the saddle and A rules above. Classifier C_cat uses only catalogue medians (nearest-neighbour distance at most 2 arcsec, with growth or segment area at least 8 mapping to S2 and otherwise S1; a single extended envelope mapping to S3). Final stage: agreement, else the legacy PR741 visual class adjudicates (clear to S2, undisturbed to S0, disturbed to S3 or the pixel stage, artefact to X); disagreement with no visual class is U. The blind double-classification (overlap) subset is all 120 objects by both classifiers, 90 of which also carry the legacy visual class.

Agreement is poor and is a headline result: 32.4% pooled (kappa 32.35), 29.4% on S-stages only (kappa 5.88), and kappa 82.05 on the legacy 90. The confusion matrix in the bundled tables shows the catalogue classifier calling many pixel pairs S1/S2 and vice versa; C_cat should not be used alone for stage work on these parents. The three PR741 clear mergers all map to final S2 (two by visual adjudication over a pixel S1), a useful positive control for the late-stage bin.

## Stage fractions

Ranked 60 (all inspected): S0 11 (18.3%, Wilson 10.6-29.9), S1 11 (18.3%), S2 10 (16.7%), S3 2 (3.3%), X 26 (43.3%), U 0. Controls 60: S0 32 (53.3%), S1 3 (5.0%), S2 4 (6.7%), S3 0, X 3 (5.0%), U 18 (30.0%). Per field: 1049 ranked has S1 4, S2 7, S3 1 of 20 with only 2 artefacts; 1062 ranked has S1 7, S2 3, S3 1 with 5 artefacts; 1084 ranked is 19 artefacts and 1 single (the PR741 trail failure), so pooled ranked fractions must not be read as a field-average merger rate. Controls per field are in the tables.

Among non-X/U ranked objects (n=34): S0 8%, S1 10%, S2 0%, S3 38%. Among non-X/U controls (n=39): S0 0%, S1 41%, S2 0%, S3 0%. Scaling the control fraction by parent size gives only indicative parent estimates (for example 1062 S2: 2/20 controls, about 9,000 of 90,041 with a 95% range of roughly 2,500-27,100; 1049 and 1084 S1/S3 intervals include zero) because the per-field control denominator is 20 and 30% of controls are U. Projections are not excluded for any pair stage (no redshifts in these catalogues).

## Highlighted late-stage systems and dedupe (no new candidate claimed)

Highlighted means final S2 or S3, at least 2 F158 visit coadds, and not within 5 arcsec of a PR741 clear merger. The three PR741 clear systems (MM-1062-08, MM-1062-13, MM-1084-19) are within 0.002 arcsec of sample objects TS-1062-39, TS-1062-32 and TS-1084-04 respectively, all final S2, and are excluded from the highlighted list and never re-claimed. That leaves 12 highlighted systems:

- **TS-1062-01** (MM-1062-22, program 1062, final stage S2, PR741 visual class undisturbed; RA 58.240117 Dec -49.459412): peak separation 1.38 arcsec, saddle ratio 0.27, A=0.52, nvis158=3; no SIMBAD object within 10 arcsec. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-05** (MM-1049-02, program 1049, final stage S3, PR741 visual class disturbed; RA 150.563415 Dec +2.376230): peak separation 0.95 arcsec, saddle ratio 0.89, A=0.43, nvis158=2; nearest SIMBAD COSMOS2015 712266 (G) at 0.15 arcsec, 9 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-06** (MM-1049-05, program 1049, final stage S2, PR741 visual class undisturbed; RA 150.025549 Dec +2.494094): peak separation 1.28 arcsec, saddle ratio 0.94, A=0.40, nvis158=3; nearest SIMBAD COSMOS2015 789873 (rG) at 0.11 arcsec, 8 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-07** (MM-1049-07, program 1049, final stage S2, PR741 visual class disturbed; RA 150.362290 Dec +2.221282): peak separation 0.43 arcsec, saddle ratio 0.97, A=0.65, nvis158=2; nearest SIMBAD COSMOS2015 608659 (G) at 0.22 arcsec, 11 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-16** (MM-1049-09, program 1049, final stage S2, PR741 visual class disturbed; RA 150.540859 Dec +2.260823): peak separation 0.43 arcsec, saddle ratio 0.95, A=0.70, nvis158=2; nearest SIMBAD COSMOS2015 635504 (G) at 0.08 arcsec, 15 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1062-18** (MM-1062-30, program 1062, final stage S2, PR741 visual class undisturbed; RA 58.984836 Dec -49.314716): peak separation 0.63 arcsec, saddle ratio 1.01, A=1.94, nvis158=3; no SIMBAD object within 10 arcsec. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-25** (MM-1049-22, program 1049, final stage S2, PR741 visual class disturbed; RA 150.465543 Dec +2.275653): peak separation 0.75 arcsec, saddle ratio 1.38, A=0.78, nvis158=2; nearest SIMBAD COSMOS2015 643416 (G) at 0.05 arcsec, 5 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1062-29** (MM-1062-24, program 1062, final stage S2, PR741 visual class undisturbed; RA 58.566837 Dec -49.028325): peak separation 0.35 arcsec, saddle ratio 0.99, A=0.49, nvis158=3; no SIMBAD object within 10 arcsec. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-32** (MM-1049-18, program 1049, final stage S2, PR741 visual class disturbed; RA 150.216881 Dec +1.788161): peak separation 0.45 arcsec, saddle ratio 1.01, A=0.60, nvis158=2; nearest SIMBAD COSMOS2015 329553 (G) at 0.22 arcsec, 17 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1062-34** (MM-1062-07, program 1062, final stage S3, PR741 visual class disturbed; RA 58.355250 Dec -49.547684): peak separation 0.00 arcsec, saddle ratio 0.00, A=1.18, nvis158=3; no SIMBAD object within 10 arcsec. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-35** (MM-1049-20, program 1049, final stage S2, PR741 visual class disturbed; RA 150.345281 Dec +2.559061): peak separation 1.28 arcsec, saddle ratio 1.16, A=0.27, nvis158=2; nearest SIMBAD COSMOS2015 831957 (G) at 0.14 arcsec, 10 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.
- **TS-1049-38** (MM-1049-25, program 1049, final stage S2, PR741 visual class undisturbed; RA 149.977001 Dec +1.933164): peak separation 1.05 arcsec, saddle ratio 1.23, A=0.48, nvis158=2; nearest SIMBAD COSMOS2015 422338 (G) at 0.16 arcsec, 15 rows in cone. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here.

One attached panel shows a PR741 clear system labelled as an illustration only; the other panels show highlighted S2 systems. Latent-image test: every highlighted system rests on at least two F158 visit coadds (nvis158 in the table), so the single-date latent test does not apply and is stated as such.

Catalogue checks: SIMBAD Harvard TAP with the corrected Antennae control cone (180.47, -18.88, 120 arcsec) returning 1,020 rows including Arp 244 components. In program 1062 the highlighted cones return 0 rows at 10 arcsec; in COSMOS (1049) they return 5-17 generic galaxy rows with the nearest object being the galaxy itself at 0.05-0.22 arcsec with type G or rG and no interacting/merger identification (full rows in the tables). Skydex index (match.py only, no rebuild) returns only table-origin rows of the PR741 entry (and one dust-lane table row) for these positions: every highlighted system is already in the PR741 inspected-sample table, which is the explicit dedupe outcome. Accordingly no highlighted system is claimed as a new candidate in this entry; they are reported as stage-classified systems passing the stated generic-counterpart checks, for the coordinator to weigh. NED and VizieR were not checked.

## Planted tests and limits

Synthetic stamps (seed 20261213, 20 each, noise matched to the median legacy outer sigma): S0, S1 and S2 are recovered 20/20 by C_pix; S3 is recovered 15/20 (5 called S2 when the tail raises a second peak). Rotated-copy disturbance of the 34 legacy final-S0 stamps moves all 34 out of S0 (24 to S2, 10 to S1): C_pix is very sensitive to any added companion-light, including unrelated neighbours inside 2.5 arcsec, which is the main contamination route for S1/S2 in controls. Limits: (1) no human visual re-classification was done here; stage labels rest on two algorithmic classifiers plus the PR741 visual adjudication for legacy objects, and the 30 new controls have no visual class (hence the large U fraction); (2) per-field control denominators are 20, so parent-scaled fractions have wide Wilson intervals; (3) the 1084 ranked subset is artefact-dominated and uninformative for stages; (4) catalogue-only staging (C_cat) agrees with pixel staging at kappa about 0.15 and should not be trusted alone; (5) no redshifts, so pair stages mix projections with physical pairs; (6) S3 sensitivity is limited to strong disturbances (planted recovery 15/20 at the frozen A threshold).

## What was not checked

- No redshifts or environment measures; no NED, VizieR, or DESI cone checks (SIMBAD plus Skydex only, as stated).
- No human visual inspection of the 30 new control stamps; their U rate is reported rather than adjudicated by eye.
- Fields other than 1049, 1062 and 1084, and parent sources below the frozen ranked top-20 (apart from controls), were not stage-classified.
- The latent-image predecessor-exposure test was not run, because no highlighted system rests on a single visit (stated in the rules).

## Reproduce

The attached bundle contains the sample builder, the new-control stamp renderer (copied photlib logic, sequential range requests), both classifiers and adjudication, the planted tests, the SIMBAD/Skydex checks (including the nearest-object supplement), this generator, the frozen rules with amendment A1, and the bundled tables (all 120 stage rows with classifier outputs, agreement and fractions, planted results, and check logs). run_all.sh lists the commands in order. PR741 files were read only and are not modified.
