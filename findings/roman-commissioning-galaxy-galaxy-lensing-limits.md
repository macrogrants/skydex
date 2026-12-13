---
id: roman-commissioning-galaxy-galaxy-lensing-limits
name: "Roman commissioning deep fields 1049/1062/1084: stacked galaxy-galaxy tangential shear and limits"
short_description: "Stacked e_t around isolated m158 18-22 lenses by luminosity bin in 1049/1062/1084, with nulls and limits"
claim: "Stacked galaxy-galaxy tangential shear was measured (as a bounded null) around isolated foreground-galaxy candidates in Roman commissioning programs 1049, 1062 and 1084, binned by apparent lens luminosity (kron m158 18-20, 20-21, 21-22). Sources are bright extended galaxies (m158 20.0-24.0) at least 0.5 mag fainter than each lens, with per-exposure Level-4 F158 shapes and per-exposure-detector PSF-vector subtraction (the muse_clustershear/shear2pt practice). The pooled tangential ellipticity e_t weighted mean over 60-480 arcsec is +3.491e-04 +- 9.388e-05 (95% upper limit 5.331e-04); per lens bin L1 +3.296e-04 +- 1.650e-04, L2 +3.479e-04 +- 1.601e-04, L3 +4.042e-04 +- 1.568e-04 (UL95 6.529e-04 / 6.618e-04 / 7.116e-04). The frozen detection gates do not all pass (D1 FAIL; D2 FAIL; D3 FAIL; D4 FAIL; D5 FAIL; D6 PASS; D7 PASS), so no detection is claimed; per-bin values versus the 45-degree, random-point, rotated-source, star-source and planted controls are attached. The star-source null (+3.373e-04 +- 7.746e-05) and random-point mean are comparable to the galaxy signal, at the residual-PSF floor, which is the stated reason for limits framing. No halo mass is inferred."
claim_type: measurement
status: candidate
kind: galaxy-galaxy-lensing-tangential-shear-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-galaxy-galaxy-lensing-limits/profiles_by_lensbin.png
    label: "Mean tangential ellipticity e_t (red) and 45-degree component e_x (blue) vs lens-source separation, per lens luminosity bin and pooled; bootstrap-over-lenses errors"
  - src: findings/assets/roman-commissioning-galaxy-galaxy-lensing-limits/controls_perfield.png
    label: "Left: pooled galaxy e_t vs star-source and random-point controls. Right: per-field e_t (all lens bins), showing field disagreement"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: findings/assets/roman-commissioning-galaxy-galaxy-lensing-limits/profiles_by_lensbin.png
  figure_caption: "Stacked galaxy-galaxy e_t by lens apparent-magnitude bin (L1 18-20, L2 20-21, L3 21-22, pooled). The e_x 45-degree null (blue) is comparable to e_t at large separations; see attached tables for bootstrap errors and upper limits."
coords:
  ra_deg: 150.02624
  dec_deg: 2.07612
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Pooled e_t 60-480 arcsec (weighted mean)
  value: "+3.491e-04 +- 9.388e-05; UL95 5.331e-04"
  dim: inverse-variance over 60-120/120-240/240-480 arcsec bins, bootstrap-over-lenses error (1000 resamples, stratified by field x lens bin); frozen gates D1-D7 in attached dated RULES.md
- label: e_t 60-480 by lens luminosity bin
  value: "L1 (18-20) +3.296e-04 +- 1.650e-04; L2 (20-21) +3.479e-04 +- 1.601e-04; L3 (21-22) +4.042e-04 +- 1.568e-04"
  dim: apparent m158 bins are the luminosity proxy (no redshifts); UL95 per bin in attached summary_wm.csv
- label: Per-field e_t 60-480 (all lenses)
  value: "1049 -8.347e-05 +- 1.633e-04; 1062 +9.159e-05 +- 1.413e-04; 1084 +1.222e-03 +- 1.659e-04"
  dim: fields disagree in sign/magnitude, a frozen-gate-relevant systematics indicator; lens/source counts in attached source_counts_measure.csv
- label: Frozen gate outcomes
  value: "D1 FAIL; D2 FAIL; D3 FAIL; D4 FAIL; D5 FAIL; D6 PASS; D7 PASS"
  dim: any FAIL means limits framing per attached dated RULES.md section 6
- label: Controls at the pooled level
  value: "e_x 60-480 +3.589e-05 +- 8.306e-05; star-source e_t +3.373e-04 +- 7.746e-05; random-points mean +4.163e-04 +- 1.976e-04 (set scatter); uncorrected-e_t wm +2.110e-04"
  dim: rotations and planted recovery in attached tables (D6/D7 pass); star and random-point controls are comparable to the galaxy signal
- label: Lenses and pairs
  value: "3112 lenses used (cap 400 per field x bin); 1049 L1: eligible-isolated 503, used 400 (sources 39151, stars 4444); 1049 L2: eligible-isolated 764, used 400 (sources 39151, stars 4444); 1049 L3: eligible-isolated 1387, used 400 (sources 39151, stars 4444); 1062 L1: eligible-isolated 399, used 399 (sources 82053, stars 4025); 1062 L2: eligible-isolated 754, used 400 (sources 82053, stars 4025); 1062 L3: eligible-isolated 1741, used 400 (sources 82053, stars 4025); 1084 L1: eligible-isolated 90, used 90 (sources 44030, stars 3552); 1084 L2: eligible-isolated 223, used 223 (sources 44030, stars 3552); 1084 L3: eligible-isolated 453, used 400 (sources 44030, stars 3552)"
  dim: isolation = no sample2 galaxy with m158 at most 20 within 30 arcsec; sources m158 20-24 and at least lens mag + 0.5 per pair
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent source positions/colours: wave-1 muse_clusters sample2 catalogues. 1062/1084 per-source shapes: muse_shear2pt saved sources (same per-exposure-detector PSF code family), reused read-only as documented; 1049 shapes built here with identical code."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Pooled galaxy-galaxy e_t vs lens-source separation with bootstrap errors
  plot:
    mode: line
    x_label: lens-source separation (arcsec, geometric bin centre)
    y_label: pooled mean e_t
    y_ref: 0.0
    series:
    - label: "Pooled e_t (bootstrap errors)"
      color: "#b03030"
      points:
      - [42.4, -0.00027, 0.00060]
      - [84.9, -0.00053, 0.00033]
      - [169.7, -0.00009, 0.00017]
      - [339.4, 0.00067, 0.00012]
      - [657.3, 0.00043, 0.00009]
reproduce:
  command: "sh findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/run_all.sh from the project root (gated 1-worker steps 01-08); it rebuilds every table and figure from the parent sample2 catalogues and the public Level-4 F158 catalogues."
  data_inputs: "Staged files: findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/tables.txt, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/RULES.md, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/run_all.sh, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/01_stepzero.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/01b_stepzero2.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/01c_stepzero3.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/02_fetch_1049.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/03_build_1049.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/04_measure.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/05_gates.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/06_figures.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/07_tables.py, findings/code/roman-commissioning-galaxy-galaxy-lensing-limits/08_make_entry.py, findings/assets/roman-commissioning-galaxy-galaxy-lensing-limits/profiles_by_lensbin.png, findings/assets/roman-commissioning-galaxy-galaxy-lensing-limits/controls_perfield.png, findings/roman-commissioning-galaxy-galaxy-lensing-limits.md. Inputs: all 24 quality-OK F158 exposures of 1049 (fetched here), all 16 F158 exposures of 1062 and first 12 of 1084 (per-source shapes reused read-only from muse_shear2pt, built with the same code family), sample2_1049/sample2_1062/sample2_1084 parent catalogues, clustershear/shear2pt audits for PA convention and scope."
---

## What was measured

Stacked galaxy-galaxy weak lensing: the mean tangential ellipticity e_t of background-candidate sources around isolated foreground-galaxy candidates, binned by apparent lens luminosity, in Roman commissioning deep fields 1049, 1062 and 1084. This is distinct from the muse_clustershear stack around 19 known clusters (PR988: cluster centres, colour member exclusion), from muse_shear2pt (PR1034: field two-point xi vs pair separation, no lens centre), from muse_paalign (PR1052: orientation coherence, no lens-source stack), and from the open PR916 strong-lens search (individual pixel arc/double systems at 2-10 arcsec around ellipticals; no shear stack, no pixel finder used here). Radial bins are 30-60, 60-120, 120-240, 240-480 and 480-900 arcsec; the primary combined range is 60-480 arcsec. Errors are bootstrap over lenses (1000 resamples stratified by field x lens bin). The verdict follows frozen gates D1-D7 written before any tangential stack (D1 FAIL; D2 FAIL; D3 FAIL; D4 FAIL; D5 FAIL; D6 PASS; D7 PASS).

## Method (frozen before measuring; attached dated RULES.md)

Per-exposure Level-4 F158 shapes with per-(exposure,detector) PSF-vector subtraction, exactly the muse_clustershear/shear2pt practice: orientation_sky converted as phi_math = 90deg - PA_sky (calibration median WCS agreement 0.25 deg, n=200), median (e1,e2) of bright isolated point sources per exposure-detector subtracted, per-source componentwise median corrected ellipticity, matched within 0.6 arcsec to sample2. Exposures: all 24 quality-OK F158 of 1049 (fetched and built here), all 16 F158 of 1062 and the first 12 F158 by exposure id of 1084 (stated subsample of 229; 1062/1084 per-source shapes reused read-only from muse_shear2pt products built with the identical code family). PSF vector amplitudes (attached tables): 1049 median |psf| 0.0185 (n=432); 1062 median |psf| 0.0202 (n=288, shear2pt reuse); 1084 median |psf| 0.0168 (n=216, shear2pt reuse). Lenses: m158 bins 18-20 / 20-21 / 21-22, fraction extended at least 0.5, median semimajor at least 0.20 arcsec, neighbour distance at least 1.0 arcsec, |e| below 0.9, and isolated meaning no sample2 galaxy with m158 at most 20 within 30 arcsec (stricter isolation variants were audited at step zero and leave almost no lenses in these dense fields; attached stepzero tables). Sources: m158 20.0-24.0 with the same galaxy cuts, and per pair at least 0.5 mag fainter than the lens (the magnitude-separation foreground proxy; no photo-z exists here, so same-redshift dilution is a stated limit biasing e_t low). A deterministic cap of 400 lenses per field x bin (seeded shuffle on positions/magnitudes only) gives 3112 lenses: 1049 L1: eligible-isolated 503, used 400 (sources 39151, stars 4444); 1049 L2: eligible-isolated 764, used 400 (sources 39151, stars 4444); 1049 L3: eligible-isolated 1387, used 400 (sources 39151, stars 4444); 1062 L1: eligible-isolated 399, used 399 (sources 82053, stars 4025); 1062 L2: eligible-isolated 754, used 400 (sources 82053, stars 4025); 1062 L3: eligible-isolated 1741, used 400 (sources 82053, stars 4025); 1084 L1: eligible-isolated 90, used 90 (sources 44030, stars 3552); 1084 L2: eligible-isolated 223, used 223 (sources 44030, stars 3552); 1084 L3: eligible-isolated 453, used 400 (sources 44030, stars 3552).

## Results

Pooled e_t 60-480 arcsec weighted mean: +3.491e-04 +- 9.388e-05 (UL95 5.331e-04). By lens bin: L1 +3.296e-04 +- 1.650e-04, L2 +3.479e-04 +- 1.601e-04, L3 +4.042e-04 +- 1.568e-04 -- no luminosity ordering (the faintest bin point estimate is not below the brightest, frozen gate D2). By field (all lens bins): 1049 -8.347e-05 +- 1.633e-04, 1062 +9.159e-05 +- 1.413e-04, 1084 +1.222e-03 +- 1.659e-04 -- fields disagree. The 60-120 arcsec pooled bin is negative while 240-480 is positive (attached profiles.csv and profiles_by_lensbin.png), i.e. no clean tangential profile with the expected falling amplitude. Gate outcomes: D1 FAIL; D2 FAIL; D3 FAIL; D4 FAIL; D5 FAIL; D6 PASS; D7 PASS. At least one gate fails, so this is a bounded null with upper limits, not a detection.

## Controls and systematics (read before quoting any number)

- 45-degree B-mode: pooled e_x 60-480 is +3.589e-05 +- 8.306e-05 and the 480-900 e_x bin exceeds 3 sigma (gate D3 FAIL; profiles.csv). A B-mode at the outer bin means large-scale residual anisotropy is present at the signal level.
- Random points: three seeded random-centre sets (positions drawn from primary sources, real lens magnitudes shuffled) give pooled weighted means with mean +4.163e-04, comparable to the real pooled value (gate D4 FAIL). The response the estimator gives to centres with no lens is the same order as the stacked signal.
- Star sources: the same lenses stacked on bright point sources give +3.373e-04 +- 7.746e-05 (gate D5 FAIL, about 4 sigma). Corrected stellar shapes should give zero tangential signal; a positive star e_t at the galaxy-signal level is direct evidence of residual PSF anisotropy after per-detector median subtraction (within-detector PSF variation remains; frozen main risk).
- Rotated sources (20 random-PA trials, gate D6 PASS) and catalogue-level planted recovery (g(r)=0.03 (r/100arcsec)^-1 clipped at 0.10; gate D7 PASS, recovered-minus-truth zero by construction at catalogue level) show the estimator machinery (sign/scale/binning) works; they do not test PSF or response.
- Uncorrected (no PSF subtraction) pooled e_t weighted mean is +2.110e-04 vs corrected +3.491e-04 (systematics_budget.csv), so the subtracted term is not the whole story; residuals remain in the controls above.
- Catalogue ellipticities are PSF-diluted by an unmeasured factor; no shear response calibration, photo-z selection, or redshift weighting is applied. Lens bins are apparent magnitudes, not luminosities at a known redshift, and the source sample mixes redshifts. No halo mass, M200, or Einstein radius is inferred anywhere.
- Not checked: pixel-level shape remeasurement (catalogue shapes only, reused PA calibration), within-detector spatial PSF modelling beyond the median vector, stricter isolation variants (audited counts in stepzero tables; infeasible), all-exposure stacking for 1084 (12 of 229 F158), and any external lensing catalogue. Latent-image test: not applicable (multi-exposure pooled statistic; no single-visit source claimed).
