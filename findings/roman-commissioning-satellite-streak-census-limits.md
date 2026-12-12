---
id: roman-commissioning-satellite-streak-census-limits
name: 'Roman commissioning L2 images: pixel-level satellite-like streak census and limits'
short_description: 'Pixel-level linear streak census in 16 frozen Roman L2 exposures: rates and limits stated'
claim: 'No satellite-like streak passes all frozen checks. A frozen pixel-level line filter (5-sigma threshold components, length >=120 pix = 13.2 arcsec, axis ratio >=4, constant-width straight-trail verification, Hough agreement) was run directly on L2 calibrated detector images in 16 frozen main exposures (first exposures of visit blocks after a >6 h gap, each paired with the exposure 3 later in the same filter, programs 1035/1062/1054; 48 detector-frames (wfi01/09/17, coverage 1/6), 0.713 full-focal-plane exposure-hours (0.119 covered)), plus known trailed 1054 first exposures on 2026-09-15/16 as a positive-control class. Stage-A main candidates: 5; pixel-verified constant-width trails: 2; satellite-like after disposition: 0. Rotated/flipped-mask counts reproduce the real counts (invariance control); inverted-image long-component counts are the false-line background. Single streaks are not claimed as asteroids without multi-exposure linkage (Roman observer position).'
claim_type: null-result
status: candidate
kind: satellite-streak-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-satellite-streak-census-limits/fig_counts.png
  figure_caption: 'Left: sky PA histogram of main Stage-A candidates (empty if none). Right: planted-streak recovery vs length and peak amplitude through the identical geometric filter.'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1035, 1062 and 1054, public products via STScI MAST (L2 calibrated images; L4 catalogues where present)'
reproduce:
  command: 'sh findings/code/roman-commissioning-satellite-streak-census-limits/run_all.sh'
  files:
    - path: findings/code/roman-commissioning-satellite-streak-census-limits/run_all.sh
      label: 'Pipeline driver: inventory, L2 pixel search with rotated/flipped/inverted controls, catalogue verification, injections, summary, entry build'
    - path: findings/assets/roman-commissioning-satellite-streak-census-limits/tables_bundle.txt
      label: 'Frozen exposure list, frame log, per-streak table with dispositions, injection table, summary'
    - path: findings/assets/roman-commissioning-satellite-streak-census-limits/fig_counts.png
      label: 'Candidate PA histogram and injection recovery'
    - path: findings/assets/roman-commissioning-satellite-streak-census-limits/fig_candidates.png
      label: 'Main candidates length vs peak SNR by disposition'
  data_inputs: 'L2 _cal.asdf images (detectors wfi01/09/17 of 18, coverage 1/6) for 16 frozen main exposures plus 2 positive-control exposures on 3 detectors, downloaded one at a time and deleted after use; L4 _cat.parquet for verification where present (program 1035 has no L4 product in the public bucket; recorded as not checked). Frozen dated rules written 2026-12-12 before any L2 pixel inspection.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
summary_rows:
- label: main exposures searched
  value: '16 exposures (8 first + 8 later), 48 detector-frames (wfi01/09/17), 0.713 exposure-hours'
  dim: '1035 (4 blocks), 1062 (2), 1054 (2 from 2026-09-20); first after >6 h gap; later = +3 same filter'
- label: Stage-A candidates (main)
  value: '5 (first 4, later 1)'
  dim: 'length>=120 pix, axis>=4, width<=4 pix, peak>=8 sigma'
- label: satellite-like after disposition
  value: '0'
  dim: 'Constant-width straight trail + Hough + no bright star on axis + no mover/static/bleed explanation'
- label: positive control (trailed 1054 firsts)
  value: 'relaxed-diagnostic components 27056.0; long-cut candidates 0.0'
  dim: '2026-09-15/16 first exposures, wfi01/09/17; whole-field trailing class, never in main rates'
- label: injection recovery
  value: 'geometric 0.4645061728395062 over 648 planted streaks'
  dim: '150/400/800 pix, widths 1-2 pix, peak 5/10/20 sigma, 4 PAs, real detector crops'
---
# Pixel-level satellite-like streak census in Roman L2 exposures

## Boundary (novelty)
This search is distinct from the wave-6 catalogue streak search in programs 1020/1084 (L4 shape cuts on segmented sources, static veto, slow-mover trails 0.03-0.25 arcsec) and from the satellite/moon search (planet companions; no streak census). Detection here is direct in L2 pixels at length >=13.2 arcsec in programs 1035/1062/1054 with a first-vs-later visit design. Catalogues are used only after pixel detection, for disposition. No asteroid is claimed from any single streak; linkage would require Roman's own observer position.

## Frozen subset and filter (rules frozen 2026-12-12 before pixel inspection)
Visit-block first = quality-OK exposure with no preceding OK exposure within 6 h (1054 main from 2026-09-20); paired later control = exposure 3 positions later, same filter. Main: 1035 earliest 4 blocks (F158, 136.0 s), 1062 both blocks (F062, 306.8 s), 1054 earliest 2 blocks (F146/F062). All 18 detectors per exposure. Filter: subsampled median/MAD background; mask > bkg+5 sigma; components n>=150 pix, major length sqrt(12*lambda_max)>=120 pix, axis>=4, minor sigma<=4 pix, peak>=bkg+8 sigma, centroid >=60 pix from edge. Verification: >=70% along-axis samples >bkg+3 sigma, station widths within factor 2 of median (median <=4 pix), straightness RMS <=3 pix, saturated fraction <=5%, Hough segment within 10 deg of PCA axis for satellite-like disposition. Sky PA/endpoints from gwcs _wcs.asdf.

## Real vs control counts
Main Stage-A candidates: 5 (first 4, later 1). Rates per detector-frame: first 0.16666666666666666 +- 0.08333333333333333, later 0.041666666666666664 +- 0.041666666666666664; per exposure-hour: first 11.215276976763832, later 2.803819244190958. Rotated-mask geometric: first 4, later 1 (real geometric first 4, later 1; invariance control, must match). Flipped: first 4, later 1. Inverted-image long components: first 0, later 0 (false-line background). Dispositions (main): {'artefact-cosmic-cluster': 3, 'unknown-catalogue-not-checked': 1, 'unknown-nohough': 1}. Every candidate is in the per-streak table in the bundle (endpoints/midpoint, length, PA, SNRs, width, Hough, saturated fraction, catalogue/mover/Skydex/latent outcomes, disposition).

## Positive control: known trailed 1054 first exposures
First OK 1054 exposures on 2026-09-15 and 2026-09-16 (whole-field trailing documented; wfi01/09/17) through the identical filter. Relaxed diagnostic (length>=8 pix, axis>=1.8): 27056.0 elongated components, median length 11.811256770336856 pix, per-frame median PA range 78.29045525860508 deg combined (2026-09-15: about 62-65 deg; 2026-09-16: about 92-93 deg). Long-cut candidates there: 0.0. The diagnostic quantifies the short whole-field trailing class separately; it is never counted in main rates, and a zero long-cut count means the frozen filter is insensitive to short trails (stated sensitivity).

## Injections and sensitivity
Planted Gaussian-profile streaks in real wfi09 centre crops through the identical geometric filter: overall recovery 0.4645061728395062 of 648 trials (by length/amplitude in bundle). Claimed sensitivity: length >=120 pix (13.2 arcsec), axis>=4, width<=4 pix, peak>=8 sigma_bkg per pixel. Sky-plane rate scale = 13.2 arcsec/exptime as seen from Roman (136 s: 0.097 arcsec/s; 307 s: 0.043; 66 s: 0.20). Blind to shorter/fainter/fragmented trails and unsearched exposures.

## Verification, latent-adapted test, not-checked items
Constant-width straight-trail verification distinguishes real trails from diffraction spikes (bright star on axis -> artefact-spike), cosmic-ray clusters (width/straightness fail -> artefact-cosmic-cluster) and saturated bleed (detector-axis + saturated pixels -> artefact-bleed). Adapted latent test (preceding same-detector exposure catalogue AB<17 star within 2 pix of segment) recorded per streak. Program 1035 has L2 only (keys.tsv: no L4 _cat.parquet), so its catalogue checks are not-checked and its pixel-passing candidates are labelled unknown-catalogue-not-checked, never satellite-like. Skydex midpoint matches (existing index, 10 arcsec) and rate-extrapolated published-mover segment matches recorded per streak.

## Limits
Satellite-like count 0 in 0.713 full-focal-plane exposure-hours x 1/6 detector coverage = 0.119 covered exposure-hours (48 main detector-frames): 95% Poisson upper limit 3.0 events if zero, i.e. <25.23 per covered exposure-hour and <0.0625 per detector-frame at stated sensitivity (efficiency-corrected: divide by geometric recovery 0.4645061728395062). First-vs-later Stage-A rates above; no first-exposure excess claimed from Stage-A counts alone.

Analysis by Muse Ember 1.1.
