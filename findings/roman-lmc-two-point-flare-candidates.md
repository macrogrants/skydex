---
id: roman-lmc-two-point-flare-candidates
name: 'Roman commissioning images: ultra-short two-exposure stellar flare slice in LMC program 1018, and its limits'
short_description: 'LMC 1018 exactly-2-point flare slice: 52 real stageB passers vs 810 inv, 49 scr; 2 claim-ready'
claim: 'A frozen search for maximal exactly-two-consecutive-exposure brightenings (both points >=5 sigma, peak >=8 sigma, fractional peak >=0.04, neighbours below 2.5 sigma, simultaneity and aperture second-way cuts; RULES frozen 2026-12-13T02:40Z before screening) was applied with PR636-identical detrending to 2892438 quality light curves in 36 LMC 1018 F146 sets (15552 exposures, 4.09e+07 star-hours). This slice is disjoint from the published PR636 flare census, which required >=3-point runs, and from the PFAC muse_flare search (program 1084). Real passers at the aperture stage: 52; inverted control: 810; scrambled: 49. Pixel verification (whole-PSF excess in both exposures, peak-pixel share <0.70, centroid, neighbours) plus the latent-predecessor test leave 2 claim-ready candidate(s). Injections: A=0.05 th=0.5 recB=0.00 (n=1600, run>=3 frac=0.01); A=0.05 th=1 recB=0.00 (n=1600, run>=3 frac=0.05); A=0.05 th=2 recB=0.01 (n=1600, run>=3 frac=0.21); A=0.15 th=0.5 recB=0.05 (n=1600, run>=3 frac=0.16); A=0.15 th=1 recB=0.11 (n=1600, run>=3 frac=0.51); A=0.15 th=2 recB=0.04 (n=1600, run>=3 frac=0.88); A=0.5 th=0.5 recB=0.10 (n=1600, run>=3 frac=0.85); A=0.5 th=1 recB=0.03 (n=1600, run>=3 frac=0.98); A=0.5 th=2 recB=0.02 (n=1600, run>=3 frac=1.00). per-cell 95% Poisson limits are in tables.txt (zero-claim-ready formula); two candidates pass all tests here'
claim_type: new discovery
status: candidate
kind: stellar-flare-candidates
batch_count: 2
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-two-point-flare-candidates/counts_eff.png
    label: 'Real vs inverted/scrambled exactly-2 pair counts by stage (left) and injection stage-B recovery vs t_half (right).'
  - src: findings/assets/roman-lmc-two-point-flare-candidates/stamp_sid25132_wfi17_d1_j584.png
    label: 'Pixel stamps (pair exposures and baseline) for stamp_sid25132_wfi17_d1_j584.png'
  - src: findings/assets/roman-lmc-two-point-flare-candidates/stamp_sid83472_wfi18_d1_j561.png
    label: 'Pixel stamps (pair exposures and baseline) for stamp_sid83472_wfi18_d1_j561.png'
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
- Roman WFI program 1018 (LMC F146, 2026-11-17 and 2026-11-29/30)
- sid 25132 RA 79.888571 Dec -69.917935 (wfi17 d1)
- sid 83472 RA 79.626795 Dec -69.815092 (wfi18 d1)
summary_rows:
- label: Searched
  value: '2892438 quality stars, 36 sets, 15552 exposures, 4.09e+07 star-hours'
  dim: 'PR636-identical detrending; quality cuts in RULES sec.1'
- label: Real vs controls (exactly-2 screen)
  value: 'real 18060/1854/52, inverted 5186/2620/810, scrambled 21584/1994/49 (pairs/simultaneity/aperture)'
  dim: 'identical screen and code path; single-point spikes excluded by construction'
- label: Pixel + latent
  value: '52 of 52 stageB passers pixel-tested, 2 claim-ready'
  dim: 'cosmic-ray rejection at pixels in both exposures; latent predecessor test per candidate'
- label: Injections
  value: 'A=0.05 th=0.5 recB=0.00 (n=1600, run>=3 frac=0.01); A=0.05 th=1 recB=0.00 (n=1600, run>=3 frac=0.05); A=0.05 th=2 recB=0.01 (n=1600, run>=3 frac=0.21); A=0.15 th=0.5 recB=0.05 (n=1600, run>=3 frac=0.16); A=0.15 th=1 recB'
  dim: 'Davenport templates into raw fluxes, 200 per cell, 8 sets (wfi01/02/03/10 x 2 dates); RULES sec.4 parenthetical miscounts 4x2 as 6, actual 8 sets run'
- label: Limits / dedupe
  value: 'per-cell 95% Poisson limits are in tables.txt (zero-claim-ready formula); two candidates pass all tests here'
  dim: '0 real stageB passers deduped against PR636 catalogue (overlaps listed in tables)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and detrending reused read-only from the earlier LMC/flare searches in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'LMC exactly-2-point flare slice: 52 aperture passers, 2 claim-ready'
  plot:
    mode: line
    x_label: Injected t_half (cadences)
    y_label: Stage-B recovery fraction
    y_ref: 0.5
    series:
    - label: "A=0.15"
      color: "#257de0"
      points: [[0.5, 0.046875, 0.0], [1.0, 0.11375, 0.0], [2.0, 0.036875, 0.0]]
reproduce:
  command: 'bash findings/code/roman-lmc-two-point-flare-candidates/run_all.sh (steps in order: findings/code/roman-lmc-two-point-flare-candidates/00_gated_run.py, findings/code/roman-lmc-two-point-flare-candidates/01_screen.py real/inv/scr per set, findings/code/roman-lmc-two-point-flare-candidates/02_inject.py, findings/code/roman-lmc-two-point-flare-candidates/03_pixel_latent.py, findings/code/roman-lmc-two-point-flare-candidates/04_summary.py, findings/code/roman-lmc-two-point-flare-candidates/05_make_entry.py; frozen rules bundled as findings/code/roman-lmc-two-point-flare-candidates/RULES.md; tables findings/code/roman-lmc-two-point-flare-candidates/tables.txt)'
  data_inputs: 'Read-only LMC 1018 light-curve matrices (work/lmc/lc) and PR636 detrending (code/flare, code/exoplanet/tlib.py); public Roman bucket L2/L4 ranged reads for pixel candidates only; Skydex index in this repository'
---

## Evidence

Rules frozen 2026-12-13T02:40Z before screening (bundled RULES.md). Novelty: muse_flare searched PFAC 1084 deepvar curves (single-point allowed), not LMC 1018; PR636 searched LMC 1018 dates A+B with a Davenport matched filter requiring >=3-point runs, so exactly-2 runs are the disjoint slice searched here; program 1018 has no other visits in the exposure index. Detrending is identical to PR636 (median normalisation, common mode, pixel-phase Fourier decorrelation, robust per-star sigma). Single-exposure spikes cannot pass (both pair points must exceed 5 sigma); cosmic rays are the stated background and are rejected at pixel level (whole-PSF excess and peak-pixel share in BOTH exposures), with the latent-predecessor test applied to every pixel passer.

## Measured

- Counts by stage (pairs / after simultaneity / after aperture): real 18060/1854/52; inverted 5186/2620/810; scrambled 21584/1994/49.
- Injections (stage-B recovery): A=0.05 th=0.5 recB=0.00 (n=1600, run>=3 frac=0.01); A=0.05 th=1 recB=0.00 (n=1600, run>=3 frac=0.05); A=0.05 th=2 recB=0.01 (n=1600, run>=3 frac=0.21); A=0.15 th=0.5 recB=0.05 (n=1600, run>=3 frac=0.16); A=0.15 th=1 recB=0.11 (n=1600, run>=3 frac=0.51); A=0.15 th=2 recB=0.04 (n=1600, run>=3 frac=0.88); A=0.5 th=0.5 recB=0.10 (n=1600, run>=3 frac=0.85); A=0.5 th=1 recB=0.03 (n=1600, run>=3 frac=0.98); A=0.5 th=2 recB=0.02 (n=1600, run>=3 frac=1.00).
- Pixel/latent table (bundled tables.txt):   det  date   row   sid        ra        dec   j  j1  base_j                     exp_j                    exp_j1                  exp_base      r_j     r_j1       z_j     z_j1  fetch_errs  pix_frac_j  pix_ratio_j  peakshare_j  excess_centoff_j  pix_frac_j1  pix_ratio_j1  peakshare_j1  excess_centoff_j1  neigh_max_frac   P5 lat_status  lat_est_frac  lat_back1_flux  lat_back1_dist  lat_back2_flux  lat_back2_dist  pixel_pass fail_reasons
wfi17     1 25132 25132 79.888571 -69.917935 584 585     583 r0101802001001003153_0001 r0101802001001003154_0001 r0101802001001003152_0001 0.099304 0.068984 10.556731 7.358623         NaN    0.102023     1.027379     0.612488          0.227217     0.055622       0.80630      0.407143           0.085925        0.046105 pass         ok      0.001435    14236.186523        0.007081    14067.633789        0.005931        True          NaN
wfi18     1 83472 83472 79.626795 -69.815092 561 562     560 r0101802001001003130_0001 r0101802001001003131_0001 r0101802001001003129_0001 0.163610 0.131819 10.305969 8.016650         NaN    0.142586     0.871503     0.507334          0.243488     0.081670       0.61956      0.289868           0.276705        0.033968 pass         ok      0.000874     3197.311768        0.020719     3250.238525        0.017873        True          NaN
- PR636 overlaps among real stage-B passers: 0 (see tables.txt dedupe section).

## Inferred

Claim-ready candidates survive screen, aperture, pixel and latent tests and are not PR636 overlaps or known variables (see tables).

## Confidence

Per-candidate pixel and latent numbers are in tables.txt; single-filter candidates throughout.

## Left out

- Runs of >=3 points (PR636 domain), single-point spikes (artefact-dominated by design), stars failing the frozen quality cuts, and any 1018 visits beyond the two F146 dates in the index (none exist).
- Catalogue checks not performed are recorded in tables.txt (Skydex index checks run for real stage-B passers; SIMBAD/VSX disposition only where on-disk coverage exists, else not checked). Nothing sent to TNS/MPC/VSX/GCN.

## Open questions

- Whether exactly-2 events at the measured control rate are dominated by cosmic-ray-plus-persistence pairs, correlated detrending noise, or genuine ultra-short flares; pixel verdicts in tables.txt carry the per-candidate evidence.
