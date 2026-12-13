---
id: roman-commissioning-galaxy-position-angle-alignment-limits
name: "Roman deep fields 1049/1062/1084: galaxy position-angle pairwise alignment and PA-vs-PSF null test"
short_description: "Galaxy PA alignment vs separation in 1049/1062/1084 F158, jackknife errors, PSF/star nulls, unit-weight cos2(dPA)"
claim: "Pairwise major-axis position-angle coherence was measured (as a bounded null) from bright extended galaxies (kron F158 mag 20-24, median ellipticity at least 0.20) in Roman commissioning deep fields 1049, 1062 and 1084 (F158 per-exposure Level-4 catalogues, per-exposure-detector PSF-vector subtraction, unit-weight mean cos2(deltaPA) in separation bins 30-960 arcsec). The pooled inverse-variance weighted mean A over 60-480 arcsec is +0.00052 +- 0.00028 (diagonal jackknife), 95% upper limit 0.00108; per-bin values are 30-60 arcsec A +0.00137 +- 0.00235 (npairs 109326); 60-120 arcsec A +0.00082 +- 0.00142 (npairs 427005); 120-240 arcsec A +0.00088 +- 0.00057 (npairs 1633180); 240-480 arcsec A +0.00037 +- 0.00034 (npairs 5893046); 480-960 arcsec A +0.00080 +- 0.00034 (npairs 18705268). The frozen a-priori detection gates do not all pass (G1 PASS; G2 FAIL; G3 FAIL; G4 FAIL; G5 PASS; G6 PASS), so no alignment detection is claimed; PA-versus-local-PSF-PA means, star-star alignment, PA-shuffle and sin nulls, and planted recovery are attached. This is an orientation-only (unit-weight PA) test, distinct from the scalar ellipticity amplitudes of PR1038 and the amplitude-weighted shear xi of PR1034 (1062/1084 only)."
claim_type: measurement
status: candidate
kind: galaxy-position-angle-alignment-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/roman-commissioning-galaxy-position-angle-alignment-limits/fig_pairwise.png
  figure_caption: "Left: PSF-corrected pairwise PA alignment A(r)=mean cos2(deltaPA) per field and pooled vs separation, jackknife errors. Right: pooled corrected vs raw and star-star alignment with PA-shuffle 1-sigma band."
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). PA convention check: muse_clustershear L2 GWCS test (read-only); exposure selections follow data/index exposure lists."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample (primary galaxy PA sample, F158)
  value: "1049: cells 745408, primary galaxies 31877, stars 4165; 1062: cells 382538, primary galaxies 73617, stars 2647; 1084: cells 230907, primary galaxies 43126, stars 2196"
  dim: "0.5 arcsec grid consolidation over frozen F158 exposures (1049 all 24 OK, 1062 all 16 OK, 1084 first 12 OK); kron mag 20-24, S/N at least 10, at least 2 detections, nn at least 1 arcsec, frac_extended at least 0.5, semimajor at least 0.20 arcsec, median ellipticity at least 0.20; pair subsample cap 8000/field seeded"
- label: Pooled pairwise alignment A 60-480 arcsec
  value: "+0.00052 +- 0.00028; UL95 0.00108"
  dim: "inverse-variance weighted mean over 60-120/120-240/240-480 arcsec bins, diagonal jackknife over 4x4 cells; bins: 30-60 arcsec A +0.00137 +- 0.00235 (npairs 109326); 60-120 arcsec A +0.00082 +- 0.00142 (npairs 427005); 120-240 arcsec A +0.00088 +- 0.00057 (npairs 1633180); 240-480 arcsec A +0.00037 +- 0.00034 (npairs 5893046); 480-960 arcsec A +0.00080 +- 0.00034 (npairs 18705268)"
- label: Per-field A 60-480
  value: "1049: +0.00141 +- 0.00070; 1062: +0.00108 +- 0.00072; 1084: +0.00018 +- 0.00034"
  dim: "same estimator per field; pooled is inverse-variance combination of fields, never cross-field pairs"
- label: PA vs local PSF PA (C=mean cos2)
  value: "1049 galraw [C +0.0079 +- 0.0042 (n=31877)], galcorr [C -0.0187 +- 0.0042 (n=31877)], star [C +0.5796 +- 0.0093 (n=4165)]; 1062 galraw [C +0.0043 +- 0.0027 (n=73617)], galcorr [C -0.0241 +- 0.0027 (n=73617)], star [C +0.5275 +- 0.0100 (n=2647)]; 1084 galraw [C +0.0137 +- 0.0035 (n=43126)], galcorr [C -0.0108 +- 0.0035 (n=43126)], star [C +0.4518 +- 0.0132 (n=2196)]"
  dim: "galaxy raw PA and PSF-corrected PA vs per-source local PSF PA; stars are the PSF reference (their PSF vector is the per-exp-det median star vector)"
- label: Raw / star-star pooled A 60-480
  value: "raw galaxies +0.00053 +- 0.00029; star-star raw +0.32931 +- 0.01670"
  dim: "diagnostics in pair_profiles.csv; shuffle, sin-component B, detector-half and ndet>=3 sensitivities in tables/summary"
- label: PA noise (split-half median |dPA|)
  value: "1049 13.6/7.4/4.1/1.6 deg (e bins 0.1-0.2/0.2-0.3/0.3-0.5/0.5-0.9); 1062 6.6/3.8/2.2/1.0 deg (e bins 0.1-0.2/0.2-0.3/0.3-0.5/0.5-0.9); 1084 5.1/2.9/1.7/0.8 deg (e bins 0.1-0.2/0.2-0.3/0.3-0.5/0.5-0.9)"
  dim: "odd/even detection halves per source; repeat-scatter table in attached tables; PA noise dilutes A(r) toward zero and is not corrected"
- label: Frozen gates
  value: "G1 PASS; G2 FAIL; G3 FAIL; G4 FAIL; G5 PASS; G6 PASS"
  dim: "dated RULES.md written 2026-12-13 before any alignment statistic; detection only if G1-G6 all pass; planted max |rec-exp|/jk (60-480) = 1.400"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (public bucket)
reproduce:
  command: "sh findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/run_all.sh
      label: Staged code/data file run_all.sh
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/gated_run.sh
      label: Staged code/data file gated_run.sh
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/01_select_fetch.py
      label: Staged code/data file 01_select_fetch.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/02_build.py
      label: Staged code/data file 02_build.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/03_measure.py
      label: Staged code/data file 03_measure.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/04_figures.py
      label: Staged code/data file 04_figures.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/05_make_entry.py
      label: Staged code/data file 05_make_entry.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/06_tables.py
      label: Staged code/data file 06_tables.py
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/RULES.md
      label: Staged code/data file RULES.md
    - path: findings/code/roman-commissioning-galaxy-position-angle-alignment-limits/tables.txt
      label: Staged code/data file tables.txt
    - path: findings/assets/roman-commissioning-galaxy-position-angle-alignment-limits/fig_pairwise.png
      label: Figure fig_pairwise.png
    - path: findings/assets/roman-commissioning-galaxy-position-angle-alignment-limits/fig_pa_psf.png
      label: Figure fig_pa_psf.png
  data_inputs: "Public per-exposure Level-4 F158 catalogues for the frozen exposure list in exposure_selection.csv (1049 all 24 quality-OK F158, 1062 all 16, 1084 first 12), slimmed to listed columns; data/index/exposures_<prog>.csv selections. No image frames downloaded."
---

## What was measured

Unit-weight major-axis position-angle (PA) coherence of bright extended galaxies in Roman commissioning deep fields 1049, 1062 and 1084 (F158 only), as an intrinsic-alignment null test: PA distributions versus the per-exposure-detector PSF orientation (bright stars as reference), and pairwise alignment A(r) = mean cos2(PA_i - PA_j) in separation bins 30-60, 60-120, 120-240, 240-480 and 480-960 arcsec. Ellipticities enter only as PA-reliability cuts and noise bins; no ellipticity-amplitude product is claimed. This is distinct from muse_galellip/PR1038 (scalar ellipticity distribution; its cached catalogues carry no PA), from muse_shear2pt/PR1034 (amplitude-weighted cosmic-shear xi_plus/xi_minus, 1062/1084 only; per-bin xi is not reproduced here), from muse_psfshape/PR922 (star PSF census, used here only as the PSF-PA reference concept), and from muse_clustershear (cluster-centred tangential shear; its L2 GWCS PA-convention check, median agreement 0.25 deg, is reused read-only).

## Method (frozen before measuring)

Dated rules were frozen on 2026-12-13 before any PA alignment statistic was computed (attached RULES.md, Amendment A1 clarifies only the per-field evaluation of the PA-noise gate). PA is catalogue orientation_sky (from North through East, mod 180); per detection e = ellipticity * exp(2i*(90deg-PA)). The PSF vector per (exposure, detector) is the median e-vector of bright isolated stars (psf mag 17.5-21.5, S/N above 30, nn above 1 arcsec, 20 px edge); corrected vectors subtract it per detection before consolidation on a 0.5 arcsec grid (per-source median vectors over at least 2 detections). Primary galaxies: kron F158 mag 20-24, median kron S/N at least 10, mean frac_extended at least 0.5, semimajor at least 0.20 arcsec, nn at least 1 arcsec, median ellipticity at least 0.20 (near-round PAs are noise-dominated; lower-e and ndet>=3 samples are sensitivities). Pairs use a seeded subsample of at most 8000 sources per field; errors are delete-one jackknife over 4x4 tangent-plane cells. PA noise is measured two ways (per-detection repeat scatter and odd/even split-half, by ellipticity bin) and is stated, not corrected: unit-weight A(r) is diluted toward zero by PA noise, increasingly at low ellipticity.

## Results

Pooled A weighted mean over 60-480 arcsec: +0.00052 +- 0.00028; UL95 0.00108. Per-bin pooled values: 30-60 arcsec A +0.00137 +- 0.00235 (npairs 109326); 60-120 arcsec A +0.00082 +- 0.00142 (npairs 427005); 120-240 arcsec A +0.00088 +- 0.00057 (npairs 1633180); 240-480 arcsec A +0.00037 +- 0.00034 (npairs 5893046); 480-960 arcsec A +0.00080 +- 0.00034 (npairs 18705268). Per-field weighted means: 1049: +0.00141 +- 0.00070; 1062: +0.00108 +- 0.00072; 1084: +0.00018 +- 0.00034. Gate outcomes: G1 PASS; G2 FAIL; G3 FAIL; G4 FAIL; G5 PASS; G6 PASS. The verdict in this entry follows those frozen gates: at least one gate fails, so this is reported as a bounded null with upper limits, not a detection.

## Controls and systematics (read before quoting any number)

- PA shuffles (100 seeded permutations within field, pairs fixed), the sin component B(r)=mean sin2(deltaPA), star-star A(r), and raw-vs-corrected PA comparisons are attached (shuffle_summary.csv, pair_profiles.csv, fig_pairwise.png). A global +90deg rotation of all PAs leaves pair differences unchanged by construction; the frozen rotation checks are therefore PA-vs-PSF sign flip and one-sided +90deg pair sign flip, reported in the summary tables.
- PSF leakage is the named risk: per-detector median-vector subtraction removes only the median PSF anisotropy; within-detector PSF PA variation can still correlate galaxy PAs with the PSF and between neighbours. The galaxy-raw C values, star C values, corrected C values, per-detector PSF PA table and detector-half splits measure this; see psf_compare.csv and psf_pa_by_det.csv in the bundle.
- Planted recovery: a synthetic aligned subpopulation (fraction 0.20 at PA 37deg, rest uniform) on the real positions is recovered with max |recovered-expected|/jk = 1.400 over 60-480 arcsec (planted_profiles.csv); this tests estimator machinery only, not PSF or pixel shapes.
- Catalogue PAs are taken as given from Level-4 (convention verified externally by clustershear); no pixel-level shape remeasurement was done and no individual object is highlighted, so pixel vetting and the latent-image test do not apply (consolidated multi-exposure measurement, no single-date claim).
- Not checked: second-filter PA consistency, all 229 F158 exposures of 1084 (first 12 only, stated scope), faint galaxies below the ellipticity/magnitude cuts, photo-z or environmental splits, within-detector PSF spatial modelling beyond the median vector, and any external catalogue. PA-noise dilution means the nullable A(r) is a lower-bound-style observable for any true coherence at low ellipticity.
