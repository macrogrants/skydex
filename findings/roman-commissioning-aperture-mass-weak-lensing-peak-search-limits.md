---
id: roman-commissioning-aperture-mass-weak-lensing-peak-search-limits
name: "Roman deep fields 1049/1062/1084: aperture-mass weak-lensing peak search and limits"
short_description: "Aperture-mass peak counts vs rotated-source noise in 1049, 1062 and 1084; no claim-ready peak"
claim: "Aperture-mass Gaussian-weighted tangential-shear weak-lensing peak search in Roman commissioning deep fields 1049, 1062 and 1084 at kernel scales sigma 60, 120 and 240 arcsec. Bright extended galaxies (kron m158 20.0-24.0, per-exposure-detector PSF-vector-corrected Level-4 F158 shapes) give 5 catalogue peaks at SNR>=4 and 1 at SNR>=5 across all fields and scales, against 0.2 expected >=4 peaks summed over the same field and scales from 100 rotated-source noise realisations; B-mode peaks >=4 total 3 and stellar-shape map peaks >=4 total 1. Maximum SNR_E per field: 1049 4.37, 1062 5.25, 1084 3.67. Frozen claim gates C1-C7 leave 0 claim-ready peaks, so no new cluster or mass overdensity is claimed; this is a search and limits measurement with per-peak disposition (0 of 5 catalogue peaks within 2 sigma of a known cluster, disposition only)."
claim_type: measurement
status: candidate
kind: aperture-mass-weak-lensing-peak-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-aperture-mass-weak-lensing-peak-search-limits/snr_maps.png
    label: "SNR_E aperture-mass maps for 1049, 1062 and 1084 at sigma 60, 120 and 240 arcsec; white x peaks >=4, red circles >=5, cyan + known clusters for disposition only"
  - src: findings/assets/roman-commissioning-aperture-mass-weak-lensing-peak-search-limits/counts_planted.png
    label: "Left: real vs rotation-mean peak counts >=4 per field and scale. Right: catalogue-level planted tangential pattern at field centre cells (sigma 120)"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 58.83131
  dec_deg: -49.36678
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Catalogue peaks >=4 / >=5 (all fields, all scales)
  value: "5 / 1; rotation >=4 expectation summed 0.2"
  dim: 1049 primary 39151, stars 4444; 1062 primary 82053, stars 4025; 1084 primary 44030, stars 3552; frozen catalogue rule in attached RULES sections 3-4
- label: Counts by field and scale (>=4)
  value: "1049-60 1 real vs rotation mean 0.06 (p95 1, max 1) at >=4; 0 at >=5 vs rotation p95 0; 1062-120 2 real vs rotation mean 0.02 (p95 0, max 1) at >=4; 1 at >=5 vs rotation p95 0"
  dim: full table in attached peak_counts.csv (9 field/scale rows)
- label: B-mode and stellar null peaks >=4
  value: "B-mode 3 total; stellar-shape maps 1 total"
  dim: 45-degree component map and point-source shape map, identical kernel, in attached tables
- label: Planted catalogue-level recovery (sigma 120)
  value: "1049: SNR -2.84 to 0.57, frac_err 0.000; 1062: SNR -2.89 to 0.94, frac_err 0.000; 1084: SNR 0.08 to 4.67, frac_err 0.000"
  dim: synthetic tangential pattern at field centre cells; tests sign, scale and kernel only
- label: Disposition of catalogue peaks
  value: "0 of 5 peaks within 2 sigma of a known cluster"
  dim: known-cluster centres in scope for disposition only; per-peak overdensity and bright-star flags in attached disposition.csv
- label: Claim-ready peaks (frozen gates C1-C7)
  value: "0"
  dim: C7 pixel disposition attempted only for the sole C1-C6 candidate; the L3 mosaic stamp reached 9.4 arcsec half-width at a tile corner junction, so C7 fails as inconclusive; no cluster or mass claim
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent positions and colours: muse_clusters sample2 catalogues. 1062/1084 shape products: muse_shear2pt, reused read-only as documented. Shape audit and PA calibration: muse_clustershear."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Real aperture-mass peaks >=4 vs kernel scale
  plot:
    mode: line
    x_label: kernel sigma (arcsec)
    y_label: real peak count >=4
    y_ref: 0.0
    series:
    - label: "1049 real peaks >=4 (rotation p95-mean error)"
      color: "#b03030"
      points:
      - [60, 1, 0.94]
      - [120, 0, 0.50]
      - [240, 0, 0.50]
    - label: "1062 real peaks >=4 (rotation p95-mean error)"
      color: "#2060a0"
      points:
      - [60, 1, 0.50]
      - [120, 2, 0.50]
      - [240, 1, 0.50]
    - label: "1084 real peaks >=4 (rotation p95-mean error)"
      color: "#2a7a2a"
      points:
      - [60, 0, 0.50]
      - [120, 0, 0.50]
      - [240, 0, 0.50]
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds every table from the sample2 catalogues, the muse_shear2pt 1062/1084 source products and the public Level-4 F158 catalogues for 1049."
  data_inputs: "1049: all 24 quality-OK F158 exposures fetched slim from the public Level-4 bucket; 1062 all 16 and 1084 first 12 F158 quality-OK exposures via muse_shear2pt source products; sample2 parents; known-cluster centres for disposition only."
---

## What was measured

Smoothed tangential-shear (Gaussian aperture-mass) maps and their local-peak catalogues in the three Roman commissioning deep fields, at kernel scales sigma = 60, 120 and 240 arcsec, from bright extended galaxies with per-exposure-detector PSF-vector-corrected Level-4 F158 ellipticities. This is distinct from the muse_shear2pt two-point xi measurement (PR1034, pair correlations with no map centre) and from the muse_clustershear stack around known clusters: here no centre enters the estimator, and known clusters are used only afterwards as disposition matches. Under the frozen gates in the attached dated RULES.md (written 2026-12-13 before any map was computed), 0 peaks are claim-ready, and gate C7 (viewed L3 pixel disposition) was attempted for the sole C1-C6 candidate but reached only a 9.4 arcsec half-width mosaic stamp at a sky-cell corner junction (4 percent of the 240 arcsec aperture radius), so C7 fails as inconclusive and no new cluster or mass overdensity is claimed anywhere in this entry.

## Method (frozen before measuring)

Primary sources per field: sample2 kron m158 20.0-24.0, fraction extended at least 0.5, median semimajor at least 0.20 arcsec, median neighbour distance at least 1.0 arcsec, |e| below 0.9, at least one detection; no colour cut (1049 primary 39151, stars 4444; 1062 primary 82053, stars 4025; 1084 primary 44030, stars 3552). The 1062/1084 corrected ellipticities are the muse_shear2pt products (1062 all 16 F158 OK exposures; 1084 first 12 F158 OK by exposure id, a stated subsample of 229); 1049 sources were built identically here from all 24 F158 OK exposures (60 s COSMOS mosaic, shallower, stated limit). On a tangent-plane grid (step = sigma, inset 2.5 sigma), G is the Gaussian-weighted mean tangential ellipticity (kernel truncated at 2.5 sigma) and B is the 45-degree component with the same kernel; cells require effective source count at least 30 and at least 50 sources in the kernel. Per-cell noise is the standard deviation over 100 random per-source PA rotations (seed 20261213) on identical cells. Catalogue peaks are local SNR maxima at SNR>=4 with non-maximum suppression within 2 cells; the identical finder on each rotation map gives the false-peak expectation per field and scale. Stellar-shape maps (50 rotations) and the B-mode map are the systematics nulls. A catalogue-level planted tangential pattern at each field centre cell (sigma 120) tests sign, scale and kernel machinery only.

## Results

Catalogue peaks: 5 at SNR>=4 and 1 at SNR>=5 over the nine field/scale combinations, against a summed rotation expectation of 0.2 peaks >=4 (per-combination real vs rotation mean, p95 and max in peak_counts.csv and counts_planted.png). Examples: 1049 sigma60 1 real vs rotation mean 0.06 (p95 1, max 1) at >=4; 0 at >=5 vs rotation p95 0; 1062 sigma120 2 real vs rotation mean 0.02 (p95 0, max 1) at >=4; 1 at >=5 vs rotation p95 0; 1084 sigma240 0 real vs rotation mean 0.00 (p95 0, max 0) at >=4; 0 at >=5 vs rotation p95 0. B-mode peaks >=4 total 3; stellar-map peaks total 1. Maximum SNR_E per field: 1049 4.37, 1062 5.25, 1084 3.67. Planted recovery: 1049: SNR -2.84 to 0.57, frac_err 0.000; 1062: SNR -2.89 to 0.94, frac_err 0.000; 1084: SNR 0.08 to 4.67, frac_err 0.000. Disposition: 0 of 5 catalogue peaks lie within 2 sigma of a known cluster centre; per-peak match, catalogue overdensity and bright-source counts are in disposition.csv. A known-cluster match is disposition only and is never used to promote a peak.

## Controls, disposition and limits (read before quoting any number)

- Rotated-source realisations are the headline false-peak control: they preserve positions, |e| values and local source density, and destroy coherent tangential signal. Real counts must be read against them per field and scale, not against a Gaussian tail guess.
- B-mode peaks and stellar-shape peaks measure residual PSF anisotropy leaking into a peak-like map. The PSF correction removes only the per-exposure-detector median vector (audit amplitude about 0.018); within-detector PSF variation remains and is the main systematics risk.
- Claim gates C1-C7 in the attached RULES: 0 peaks pass all of them. C7, the viewed L3 pixel disposition, was attempted for the one peak passing C1-C6 (1062, sigma 120 arcsec, SNR 5.25): a multi-tile L3 F158 mosaic stamp centred on it reached only 9.4 arcsec half-width (171 pixels, 4 percent of R_ap) because the peak sits at a sky-cell corner junction with footprint holes, so the pixel disposition is inconclusive and C7 fails by the frozen rule; no peak is called a cluster candidate in this entry. Per-peak C1-C6 outcomes are in disposition.csv and the attempted stamp diagnostics in pixel_disposition.csv.
- Catalogue ellipticities are PSF-diluted by an unmeasured, size-dependent factor; no shear response calibration, photo-z selection, mass or redshift is estimated. Amplitudes are catalogue-frame. Bright m158 20-24 sources are foreground-diluted as a background shear sample (stated limit).
- 1084 uses the muse_shear2pt subsample (first 12 of 229 F158 exposures); 1049 is shallower (60 s exposures). Neither is corrected for here; sensitivities are as measured.
- Latent-image test: not applicable to the map statistic (pooled multi-exposure shapes; no single-date source is claimed); it would apply to any future pixel disposition of an individual peak.
- Not checked: pixel-level shape remeasurement and a usable L3 pixel stamp at the candidate peak (C7 above, attempted mosaic stamp inconclusive at 9.4 arcsec half-width), formal E/B decomposition beyond the 45-degree map, within-detector spatial PSF model beyond the median vector, shear calibration and response, photo-z weighting, the full 1084 exposure set, and any external weak-lensing catalogue comparison.
