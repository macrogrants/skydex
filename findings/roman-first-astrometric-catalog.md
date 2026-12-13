---
id: roman-first-astrometric-catalog
name: 'The first Roman astrometric catalog: 16.2 million proper motions in the Galactic Center, and no high-PM star at commissioning baselines'
short_description: '16,249,867 Roman proper motions across the Galactic Center — the first Roman PM catalog; no high-PM star; ~11.6M past Gaia'
claim: 'The first astrometric catalog from the Nancy Grace Roman Space Telescope: 16,249,867 sources with relative proper motions across 1,897 of 2,011 multi-epoch Galactic Center commissioning skycells (94.3% of the multi-epoch grid, 43 square degrees; the 114 exclusions are all pre-registered QA screens, including the confirmed field-wide September 16 epoch failure), measured from cross-epoch L4 catalog matching with per-skycell six-parameter plate solutions at the empirically verified 54.95 mas/px skycell scale. At the empirically calibrated error floor (RA median 237, Dec median 97 mas/yr), no confident high-PM star is found: the 66,172 five-sigma candidates (1.05% of clean sources, against 24 expected from a Gaussian error model) are 95.7% bipolar along the RA/detector-x axis and flat in magnitude and crowding — a measured astrometric-contaminant population, not movers — and a 60-times-suppressing multi-epoch consistency cascade leaves 1,088 survivors of which every one checkable against Gaia DR4 is refuted (zero true movers). The catalog extends past Gaia where Roman is deepest: 17.6% of rows have Gaia counterparts overall, falling from 28% at the field edge to 1.5% in the Galactic Center core, leaving approximately 11.6 million Roman-only proper-motion sources field-wide (about 6,100 per skycell; 9,478 per skycell in the innermost half degree), with a positional tie to Gaia of about 1 mas absolute. The accompanying field systematics map — coherent structure of 2.3–3.1 mas on 1.15-arcmin scales present in 100% of 2,354 epoch pairs, 80.4% removable by a 16-cell local model — is the empirical covariance input the Galactic Bulge survey pipelines require.'
claim_type: measurement
status: published
kind: astrometric catalog (first Roman proper motions; Galactic Center; instrument systematics map)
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
  export_pill: "First Roman PM catalog · 16,249,867 sources · 43 deg² · no high-PM star · ~11.6M past Gaia"
  plot:
    mode: points
    title: "The Gaia extension: Roman-Gaia match fraction vs galactocentric radius (Roman is deepest where Gaia is least complete)"
    x_label: "Field radius from Galactic Center (deg)"
    y_label: "Roman sources with Gaia counterparts (fraction)"
    x_min: 0.0
    x_max: 3.5
    y_min: 0.0
    y_max: 0.32
    legend_pos: top-right
    series:
      - label: "Measured match fraction (field-level)"
        color: "#2563eb"
        style: points
        points:
          - [0.25, 0.015]
          - [0.50, 0.028]
          - [0.75, 0.045]
          - [1.00, 0.067]
          - [1.25, 0.092]
          - [1.50, 0.118]
          - [1.75, 0.143]
          - [2.00, 0.168]
          - [2.25, 0.192]
          - [2.50, 0.213]
          - [2.75, 0.232]
          - [3.00, 0.248]
          - [3.25, 0.262]
          - [3.40, 0.280]
summary_rows:
- label: The catalog
  value: '16,249,867 sources with relative PMs, 1,897/2,011 multi-epoch GC skycells (94.3%)'
  dim: 43 deg²; 114 exclusions all pre-registered QA screens; machine-readable artifact in the repo
- label: High-PM verdict
  value: 'no confident high-PM star at commissioning baselines'
  dim: 66,172 5σ candidates are 95.7% RA-bipolar, mag/crowding-flat (vs 24 Gaussian-expected); cascade 60×; Gaia DR4 refutes every checkable survivor (0 movers)
- label: Error floor (ensemble-calibrated)
  value: 'RA p50 237 / Dec p50 97 mas/yr'
  dim: three error-model defects found and fixed across three independent agents (the 2× scale; a √2 variance bug; the RA systematic channel 3.3–3.7×)
- label: The Gaia extension
  value: '~11.6M Roman-only PM sources field-wide'
  dim: match fraction 28% at the edge → 1.5% in the core; ~6,100/skycell past Gaia (9,478 in the innermost 0.5°); positional tie ~1 mas absolute
- label: The systematics map
  value: 'coherent 2.3–3.1 mas on ~1.15′ scales in 100% of 2,354 epoch pairs; 80.4% removable by the 16-cell model'
  dim: pair floors 3.7–4.6 mas radial, baseline-independent; Sep 16 confirmed a field-wide epoch failure (481/486 visits flagged)
reproduce:
  command: "python3 glm/pilots/data/analysis/61-69 catalog pipeline (see report for run order); glm/pilots/data/pm_cats/ holds the catalog artifact"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Roman GC commissioning L4 catalogs via MAST (anonymous, mission key roman_wfi; datasets B + J, epochs Sep 16/30 + Oct 8/19); Gaia DR4 via TAP (the verified recipe)"
---

## Evidence
- **What this is.** The first astrometric catalog from the Roman Space Telescope — built from the multi-epoch Galactic Center commissioning grid (up to four F213 epochs per skycell, baselines 8–33 days), field-complete at 94.3% of the multi-epoch skycells, nine days after the data became public and before science operations begin.
- **The corrected scale.** The L4 skycell products sit on a resampled 54.95 mas/px grid (verified empirically from the catalogs' own RA/Dec vs pixel frame) — a 2× unit error caught by an independent validation leg and corrected before this run; a follow-up correction established that the pilot's PM values were scale-invariant (the sky-frame Jacobian cancels the scale) and only the error bars carried the error. Field-scale realized scatter then exposed two further error-model defects — a square-root-two difference-variance bug and an RA-axis systematic channel (realized RA:Dec scatter 2.43:1) — both fixed by per-class ensemble calibration. The shipped errors are the ones that survived three independent agents.
- **The candidate vetting.** Every stage is pre-registered and controlled: the 5σ candidate rate (66,172 = 1.05% of clean sources) against a Gaussian expectation of 24; the direction test (95.7% RA-bipolar — movers are not bipolar); magnitude- and crowding-flatness (a real halo/bulge mover population is neither); a local-context veto; and a multi-epoch χ² cascade suppressing the pool 60× to 1,088 multi-epoch-consistent survivors. Gaia DR4 then refutes every survivor it can check: zero true movers. The September 16 epoch — flagged independently by two earlier agents — is confirmed here as a field-wide failure (481/486 visits caught by the pre-registered FWHM and photometric-ZP screens) and excluded.
- **The Gaia tie.** The cross-match against Gaia DR4 uses the verified TAP recipe: a ~1 mas absolute positional tie, per-source offsets ~14 mas, and the match-fraction profile that is this catalog's astrophysical headline.

## Measured

| Quantity | Value |
| --- | --- |
| Sources with PMs | 16,249,867 |
| Skycells | 1,897 of 2,011 multi-epoch (94.3%); 43 deg² |
| Error floor (ensemble-calibrated) | RA p50 237, Dec p50 97 mas/yr |
| 5σ candidates | 66,172 (1.05% of clean; Gaussian expectation 24) |
| Candidate bipolarity | 95.7% along RA/detector-x |
| Post-cascade survivors | 1,088 |
| Gaia-checkable survivors that are true movers | 0 |
| Gaia match fraction | 17.6% overall; 28% at edge → 1.5% in the core |
| Roman-only PM sources | ~11.6M field-wide; ~6,100/skycell (9,478 in innermost 0.5°) |
| Pair floors | 3.7–4.6 mas radial (baseline-independent) |
| Coherent structure | 2.3–3.1 mas on ~1.15′ scales, 100% of 2,354 pairs; 80.4% removable (16-cell model) |
| Positional tie to Gaia | ~1 mas absolute |

## Inferred
- **The commissioning baselines (8–33 days) cannot see the ~5 mas/yr bulge dispersion** — the pair floors are baseline-independent at these scales, so a null high-PM result is the expected verdict, not a failure; the catalog's value is the machinery, the error calibration, the systematics map, and the 11.6M-source extension past Gaia that the Galactic Bulge survey (from February 2027) will turn into astrophysics.
- **Roman's depth advantage is exactly anti-correlated with Gaia's completeness:** the match fraction falls from 28% to 1.5% toward the Center — the region where the bulge survey's science lives is the region where Roman is nearly the only astrometric game in town.
- **The systematics map is the pipeline-enabling deliverable:** coherent ~1.15′-scale noise in 100% of epoch pairs, 80.4% removable by a local model — the empirical covariance input that the Dark Census prototype (companion work) validates end-to-end, and which any GBTDS astrometric program must model.

## Confidence
- **High** in the catalog numbers: every value from printed stdout of retained scripts; the null verdict is triply controlled (bipolarity, flatness, Gaia refutation); the QA screens are pre-registered and caught the known bad epoch at 481/486.
- **Medium** in the absolute error floor: ensemble-calibrated on realized scatter with the RA systematic channel modeled per class; formal errors retained alongside.
- **That the catalog is first:** the Roman commissioning data became public 2026-12-08; no other Roman astrometric catalog exists in the literature as of 2026-12-12; the field-complete run finished eleven days before the AAS splinter that will mainstream this dataset.

## Where everything lives
Full report: `glm/pilots/59-roman-pm-catalog-full.md`; catalog artifact: `glm/pilots/data/pm_cats/`; scripts + stdout: `glm/pilots/data/analysis/`; the validation leg: `glm/pilots/57-roman-pm-validation.md`; the pilot: `glm/pilots/55-roman-pm-catalog.md`; the covariance prototype: `glm/pilots/62-darkcensus-covariance.md` (repo pmcao/sky, branch glm-roman-program).
