---
id: roman-commissioning-psf-shape-census-ellipticity
name: 'Roman commissioning WFI PSF-shape census: per-detector ellipticity, spatial variation and filter dependence'
short_description: 'Per-detector PSF ellipticity census: locus amplitude, PA, spatial and filter dependence from L4 shape columns'
claim: 'A calibration census of Roman WFI PSF shapes from the Level-4 catalogue shape columns (ellipticity, orientation, semimajor/semiminor axes, FWHM, sharpness) for bright isolated stars (AB 17.5-21.0, S/N>50, nearest neighbour beyond 1 arcsec) in 52 commissioning exposures and 328,279 primary rows across programs 1049 (COSMOS, F062/F158), 1062 (F062/F087/F106/F129/F158/F184, matched tile) and 1018 (LMC, F146), all 18 detectors. Per detector and filter the pooled median ellipticity vector has amplitude 0.02209 (detector-filter range 0.00282 to 0.08237) with robust per-component scatter sigma_e median 0.03440. Quadrant (half-detector) locus amplitudes within a detector typically span 0.01214. Filter dependence within a program is small compared with the star-to-star scatter (see Measured). Uniform-PA null controls (x20 random PA per row) collapse the detector coherence to the sampling-noise level, a planted ellipticity vector is recovered, and odd/even exposure split halves reproduce the locus. No source candidate is claimed; this entry is the reference baseline other searches can cite for what a single star shape does in these data.'
claim_type: measurement
status: candidate
kind: psf-shape-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-psf-shape-census-ellipticity/fig_per_detector.png
    label: 'Per-detector ellipticity locus amplitude |e_med| (top) and robust scatter sigma_e (bottom) for each program-filter group, pooled over exposures. Detector-medians are of order 0.01-0.03 in amplitude; sigma_e is the per-component scatter of individual star shapes.'
  - src: findings/assets/roman-commissioning-psf-shape-census-ellipticity/fig_filter.png
    label: 'Filter dependence within a program. Left: 1062 sigma_e relative to F062 on the same detectors (matched tile). Right: change in |e_med| relative to F062 on the same detector (1049 F158-F062; 1062 all filters).'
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
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1018
summary_rows:
- label: Sample
  value: 52 exposures, 3 programs, 9 program-filter groups x 18 detectors; 328,279 primary rows
  dim: 'AB 17.5-21.0, S/N>50, neighbour >1 arcsec, not extended, 20 pix from edge; no flag cuts'
- label: Locus amplitude |e_med|
  value: 'median 0.02209 over detector-filter groups; range 0.00282 to 0.08237'
  dim: 'median complex ellipticity vector pooled over exposures; PA per detector in tables'
- label: Star-to-star scatter sigma_e
  value: 'median 0.03440 per component (robust MAD)'
  dim: 'baseline for any single-star elongation claim; see stellar_locus_baseline.csv'
- label: Controls
  value: 'Uniform-PA null x20 median |e_med| 0.00323 vs real 0.02209; planted err median 0.0e+00'
  dim: 'split-half exposure diff median in tables; planted +0.05 at PA 30 deg recovered'
- label: Filter dependence
  value: '1049 F158-F062 median d|e_med| -0.00677'
  dim: 'per-detector differences vs F062 in filter_dependence.csv (1049 and 1062)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1018; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Per-detector PSF ellipticity locus (median amplitude over program-filter groups)
  plot:
    mode: line
    x_label: Detector (WFI number)
    y_label: Median |e_med| over program-filter groups
    y_ref: 0.02
    series:
    - label: 'Median |e_med| by detector'
      color: "#257de0"
      points:
      - [1, 0.01279, 0.0]
      - [2, 0.02164, 0.0]
      - [3, 0.02794, 0.0]
      - [4, 0.01217, 0.0]
      - [5, 0.01776, 0.0]
      - [6, 0.03490, 0.0]
      - [7, 0.02132, 0.0]
      - [8, 0.03230, 0.0]
      - [9, 0.02878, 0.0]
      - [10, 0.01414, 0.0]
      - [11, 0.01870, 0.0]
      - [12, 0.02351, 0.0]
      - [13, 0.02788, 0.0]
      - [14, 0.02146, 0.0]
      - [15, 0.02259, 0.0]
      - [16, 0.03325, 0.0]
      - [17, 0.01229, 0.0]
      - [18, 0.01716, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L4 source catalogues (anonymous read-only, downloaded per exposure-detector and deleted after slim extraction); exposure indexes in the project repository; muse_binaries locus_by_detector.csv read-only for the comparison table only'
---

## Evidence
The estimators use only Level-4 catalogue columns (ellipticity, orientation_sky/orientation_pix in degrees, semimajor, semiminor, fwhm, sharpness), after inspecting the schema first; no pixel moments were needed and none were used. Complex ellipticity is e = ellipticity x exp(2i PA). The primary sample is bright isolated stars: AB 17.5-21.0 from psf_flux, S/N>50, nearest catalogue neighbour beyond 1 arcsec, not flagged extended, at least 20 pixels from a detector edge. No catalogue flag was used as a cut (the cost of each flag bit, including OTHER_BAD_PIXEL bit 30, is measured in the tables, following the lesson recorded in AGENTS_COMMON.md). Exposures were selected by a dated, frozen rule before any star statistics were fetched: program 1049 COSMOS F062/F158 (12 each, every 2nd of the 24-pointing mosaic), program 1062 six filters on a matched tile (4 each), and program 1018 LMC F146 (4 evenly spaced from the largest pointing group); 52 exposures in total. A dated amendment (inventories only, before fetching) matched the 1062 tile across filters, because the naive every-4th rule interleaved two tiles. Per-exposure-detector-magnitude loci (the muse_binaries v1 recipe) absorb per-exposure catalogue offsets of the kind the wdvar search measured at the <2% flux level; exposure-to-exposure scatter of the locus is reported rather than hidden.

## Measured
- **1018 F146** (n=280622 rows): |e_med| [0.0092, 0.0366] median 0.0203, PA_med [3.0, 172.9] median 149.1 deg, sigma_e [0.0481, 0.0618] median 0.0553, semimajor median 0.1470, sharpness median 0.860.
- **1049 F062** (n=8164 rows): |e_med| [0.0064, 0.0431] median 0.0246, PA_med [1.2, 147.4] median 105.4 deg, sigma_e [0.0215, 0.0466] median 0.0291, semimajor median 0.1566, sharpness median 0.890.
- **1049 F158** (n=13781 rows): |e_med| [0.0107, 0.0309] median 0.0186, PA_med [11.0, 175.9] median 107.8 deg, sigma_e [0.0195, 0.0430] median 0.0305, semimajor median 0.1744, sharpness median 0.851.
- **1062 F062** (n=3031 rows): |e_med| [0.0069, 0.0400] median 0.0254, PA_med [85.4, 159.3] median 141.3 deg, sigma_e [0.0139, 0.0617] median 0.0242, semimajor median 0.2014, sharpness median 0.844.
- **1062 F087** (n=4202 rows): |e_med| [0.0082, 0.0413] median 0.0252, PA_med [105.5, 164.6] median 138.3 deg, sigma_e [0.0167, 0.0471] median 0.0290, semimajor median 0.2094, sharpness median 0.851.
- **1062 F106** (n=4492 rows): |e_med| [0.0075, 0.0376] median 0.0225, PA_med [18.8, 166.5] median 135.5 deg, sigma_e [0.0196, 0.0514] median 0.0362, semimajor median 0.2126, sharpness median 0.857.
- **1062 F129** (n=4598 rows): |e_med| [0.0028, 0.0349] median 0.0181, PA_med [25.3, 171.1] median 126.1 deg, sigma_e [0.0275, 0.0594] median 0.0373, semimajor median 0.2184, sharpness median 0.862.
- **1062 F158** (n=4701 rows): |e_med| [0.0053, 0.0424] median 0.0175, PA_med [25.7, 157.7] median 116.7 deg, sigma_e [0.0282, 0.0606] median 0.0365, semimajor median 0.2262, sharpness median 0.837.
- **1062 F184** (n=4688 rows): |e_med| [0.0141, 0.0824] median 0.0479, PA_med [28.7, 111.3] median 76.4 deg, sigma_e [0.0333, 0.0763] median 0.0495, semimajor median 0.2551, sharpness median 0.804.
- **Stellar-locus baseline.** Against per-(exposure,detector,magbin) loci, the n-weighted fractions over detectors are z_e>3: 0.1513, z_e>5: 0.0305, z_e>6: 0.0131, and |de|>0.12: 0.2424. Individual-star |e| percentiles, magnitude-bin baselines and axis-ratio cross-checks are in the attached tables (catalogue ellipticity vs 1-semiminor/semimajor correlation 1.0000).
- **Spatial variation within a detector.** Quadrant (half-detector) locus amplitudes within a single (program,filter,detector) span a median of 0.01214 (max 0.04561) in |e_med|, and 4x4 bins (n>=30 per bin) span a median of 0.02053 (max 0.04039). Full quadrant and 4x4 tables are produced by the scripts (quadrant and 4x4 tables are in the project work folder; see the bundle note). A single per-detector number therefore understates the position dependence some searches need.
- **Filter dependence.** Within 1049, F158 minus F062 on the same detector has median d|e_med| -0.00677 and median axial PA difference 6.0 deg. Within 1062 (matched tile), per-filter sigma_e ratios and PA differences against F062 are tabulated per detector; the pooled figure is in the second attached figure. Filter-to-filter changes are small next to sigma_e, the star-to-star scatter, with one exception: in 1062, F184 has median |e_med| 0.04789 vs 0.02132 for F062-F158 and a shifted median PA, and its exposures are 408 s rather than 307 s, so a wavelength effect cannot be separated from exposure mode for that filter.
- **Exposure reproducibility.** Odd/even exposure split halves reproduce the per-detector locus with median |difference| 0.00533 (max 0.03729); the per-exposure locus scatter (median over detectors) is 0.00855.
- **Controls.** Assigning each row a uniform random PA 20 times (seeds 2000-2019) collapses the median detector |e_med| from 0.02209 to a scramble median-of-medians of 0.00323 (sd 0.00025), so the detector coherence is not an artefact of the |e| distribution. (A within-(exposure,detector,magbin) PA shuffle, retained in the tables as a diagnostic, does not collapse the median - median-of-medians about 0.024 - because it preserves each cell PA histogram and hence its median vector in expectation; see the dated amendment in RULES.md.) A planted vector (+0.05 in e at PA 30 deg, added to every row and also rewritten through the ellipticity/orientation columns for one detector) is recovered with median error 0.0e+00.
- **Comparison with the close-binary search (PR708), read-only and without re-adjudicating it.** The binaries search (roman-close-binary-psf-search-limits) reported that its v1 per-exposure-detector-magbin locus failed calibration (4,799 candidates vs PA-scrambled 4,671) and that a quadrant-binned v2 locus still left 4,831 vs 4,726.9 +/- 55 scrambled, i.e. no significant excess, with most persistence detector-frame. This census confirms the ingredients of that lesson from the measurement side: detector locus amplitudes are nonzero (order 0.01-0.03), they vary within a detector, they repeat exposure to exposure, and the single-star baseline has a long tail (frac z_e>6 well above Gaussian). The attached binaries_compare table joins the overlapping detector-filter groups (1018 F146, 1049 F062/F158) to that search locus file; definitions differ (here: pooled median vector; there: median of per-cell |e_med|) and are stated in the table note. No conclusion of PR708 is changed here.

## Inferred
A single bright isolated star in these catalogues typically has |e| of order the sigma_e scatter tabulated here, around a small detector- and position-dependent mean vector. Any search that flags individual stars by ellipticity excess must beat that baseline locally (same exposure, detector, magnitude and preferably detector quadrant), not a global threshold; the binaries search found exactly that failure mode. Filter choice, within the ranges measured here, is a second-order effect compared with detector position and star-to-star scatter.

## Confidence
Confidence in the locus amplitudes is set by bootstrap errors (200 resamples, tabulated per group), the split-half exposure test, and the scramble control, all of which agree that the detector medians are measured far more precisely than the star-to-star scatter. The planted-vector test validates the estimator arithmetic, including through the catalogue columns. Remaining systematics are the catalogue shape columns themselves (their absolute calibration against pixel moments was not re-derived here), crowding below the 1-arcsec neighbour cut, and the bright-star magnitude window.

## Left out
- Faint stars, stars with a neighbour within 1 arcsec, extended sources, and stars outside AB 17.5-21.0 are outside the primary sample by construction; their shapes are not characterised here.
- Programs and filters other than 1049 F062/F158, 1062 F062/F087/F106/F129/F158/F184 and 1018 F146 are not measured; in particular the dense bulge/M13 time series behind PR708 are compared only through that search published locus file where groups overlap.
- No pixel-level re-measurement was made, so catalogue ellipticity is taken as given; the axis-ratio correlation is a sanity check, not a pixel validation.
- No latent-image test applies (no individual source is claimed or vetted), and no known-object check applies for the same reason. No candidate is claimed anywhere in this measurement.

## Open questions
- Whether a position-dependent (per-quadrant or finer) locus measured this way, applied at catalogue level, would let a future close-binary or elongation search beat its controls is left to that search; this census supplies the baseline it would need.
- The PA convention and any wavelength dependence of the locus at the few-millilevel in e are tabulated per filter here; whether they are optical or catalogue-pipeline in origin cannot be separated with catalogue columns alone.

## Reproduce
The attached code bundle contains the exposure selection, catalogue fetch/extraction, the measurement (per-detector, per-exposure, quadrant and 4x4 spatial tables, magnitude and stellar-locus baselines, filter dependence, exposure scatter, uniform-PA-null/planted/split-half controls), the read-only binaries comparison, the figure scripts and this summary/entry builder, plus the dated rules file with its amendment. run_all.sh lists the commands in order (each step gated on machine load in the original environment). Raw L4 catalogues are not bundled; the fetch step downloads only the selected exposure-detectors from the public bucket, keeps slim rows, and deletes the raw files. Output tables for every number in this entry are concatenated in the attached tables.txt; the quadrant/4x4 spatial, per-exposure and magbin dumps are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.

