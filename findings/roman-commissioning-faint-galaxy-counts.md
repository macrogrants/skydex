---
id: roman-commissioning-faint-galaxy-counts
name: "Roman commissioning deep fields: F158 faint galaxy number counts and completeness limits"
short_description: "F158 galaxy counts in COSMOS, EDFS and PFAC to the reliable limit; catalogue-level completeness stated"
claim: "F158 (kron AB) galaxy number counts are measured in programs 1049 (COSMOS, 0.79 deg2), 1062 (EDFS, 0.73 deg2) and 1084 (PFAC, 2.07 deg2) in 0.5 mag bins, with a morphology-based galaxy cut calibrated on bright sources and frozen before counting. Catalogue-level injections (bright-galaxy and bright-star templates dimmed with measured noise/scatter; no pixel re-detection) give completeness and a measured stellar pass rate per field and magnitude; bins with completeness below 0.30, star pass rate above 0.20, or fewer than 20 raw galaxies are flagged unreliable. Reliable ranges are COSMOS 20.0-25.0, EDFS 20.0-26.5 and PFAC 20.0-27.0 mag. Corrected densities at 24.25 mag are 7.217e+04, 1.106e+05 and 1.138e+05 per deg2 per mag. Field differences are consistent with single-pointing cosmic variance (not modelled). No individual object is claimed."
claim_type: null-result
status: candidate
kind: faint-galaxy-counts-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-faint-galaxy-counts/counts_completeness.webp
    label: "Top: completeness-corrected F158 galaxy counts per deg2 per mag (solid reliable; open grey unreliable). Bottom: catalogue-level galaxy recovery and star pass rate vs true magnitude per field."
  - src: findings/assets/roman-commissioning-faint-galaxy-counts/recovery_vs_size.webp
    label: "Catalogue-level recovery vs magnitude for small/mid/large bright-template size terciles, per field"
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
- Roman WFI program 1084
summary_rows:
- label: Fields and F158 areas
  value: "COSMOS 0.794, EDFS 0.730, PFAC 2.069 deg2"
  dim: catalogue-density coverage proxy (highz 14_area method); see rules
- label: Reliable F158 range
  value: "COSMOS 20.0-25.0, EDFS 20.0-26.5, PFAC 20.0-27.0"
  dim: completeness at least 0.30, star pass rate at most 0.20, at least 20 raw galaxies per bin
- label: Corrected density at 24.25 mag
  value: "7.22e+04 / 1.11e+05 / 1.14e+05 per deg2 per mag"
  dim: COSMOS / EDFS / PFAC; errors in attached counts table
- label: Completeness at 24.25 (catalogue level)
  value: "0.58 / 0.918 / 0.946"
  dim: dimmed bright-galaxy templates through S/N+morphology cuts; pixel detection not modelled
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: F158 counts to the reliable limit per field; completeness is catalogue-level only
  plot:
    mode: line
    x_label: True/injected F158 magnitude (catalogue-level injections)
    y_label: Fraction of injected galaxies recovered
    y_ref: 0.5
    series:
    - label: "COSMOS 1049"
      color: "#257de0"
      points:
      - [20.25, 0.996, 0.0]
      - [20.75, 0.992, 0.0]
      - [21.25, 0.986, 0.0]
      - [21.75, 0.978, 0.0]
      - [22.25, 0.962, 0.0]
      - [22.75, 0.924, 0.0]
      - [23.25, 0.866, 0.0]
      - [23.75, 0.758, 0.0]
      - [24.25, 0.580, 0.0]
      - [24.75, 0.302, 0.0]
      - [25.25, 0.120, 0.0]
      - [25.75, 0.040, 0.0]
      - [26.25, 0.007, 0.0]
      - [26.75, 0.001, 0.0]
    - label: "EDFS 1062"
      color: "#f47230"
      points:
      - [20.25, 0.989, 0.0]
      - [20.75, 0.989, 0.0]
      - [21.25, 0.993, 0.0]
      - [21.75, 0.991, 0.0]
      - [22.25, 0.992, 0.0]
      - [22.75, 0.979, 0.0]
      - [23.25, 0.970, 0.0]
      - [23.75, 0.945, 0.0]
      - [24.25, 0.918, 0.0]
      - [24.75, 0.888, 0.0]
      - [25.25, 0.827, 0.0]
      - [25.75, 0.707, 0.0]
      - [26.25, 0.493, 0.0]
      - [26.75, 0.277, 0.0]
    - label: "PFAC 1084"
      color: "#2aa56b"
      points:
      - [20.25, 0.997, 0.0]
      - [20.75, 0.997, 0.0]
      - [21.25, 0.995, 0.0]
      - [21.75, 0.996, 0.0]
      - [22.25, 0.993, 0.0]
      - [22.75, 0.988, 0.0]
      - [23.25, 0.981, 0.0]
      - [23.75, 0.969, 0.0]
      - [24.25, 0.946, 0.0]
      - [24.75, 0.910, 0.0]
      - [25.25, 0.860, 0.0]
      - [25.75, 0.760, 0.0]
      - [26.25, 0.640, 0.0]
      - [26.75, 0.438, 0.0]
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the public L3 sky-cell L4 catalogues."
  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues (anonymous read-only); cached read-only in the project tree"
---

## What was measured

F158 galaxy number counts (kron-flux AB magnitudes, AB = 31.4 - 2.5 log10(nJy flux)) in the three Roman commissioning deep fields with L3 sky-cell catalogues: program 1049 COSMOS (0.794 deg2 in F158), program 1062 Euclid Deep Field South (0.730 deg2) and program 1084 PFAC deep field (2.069 deg2). Sources are pooled per-filter median clusters matched to F158 (see attached code); the quality sample requires F158 S/N at least 5 and median psf_flags equal to 0, with no cut on image_flags. The galaxy sample applies the frozen morphology cut r50 >= 0.15 arcsec, fwhm >= 0.22 arcsec and kron/psf flux ratio >= 1.25, calibrated on the bright sample and frozen in the attached rules file before any counts were computed. No colour cut is applied to the primary sample. Counts are in 0.5 mag bins from 20.0 to 27.0, corrected for catalogue-level completeness and an estimated stellar contamination, per square degree per magnitude. This is a measurement entry; no individual object is claimed as new.

## Star/galaxy separation and contamination

At bright magnitudes the ext158<0.5 (point-like) locus has median r50 and fwhm well below the extended population (attached bright-morphology table), which is what the frozen cut exploits. Contamination is measured, not assumed: dimmed bright-star templates injected at catalogue level pass the galaxy cut at rates (star pass rate) of 0.0275 (EDFS), 0.0478 (PFAC) and 0.015 (COSMOS) at F158 24.25, rising faintward as morphology scatter grows (scatter constants in the attached thresholds file). The correction subtracts the observed ext158<0.5 population in each bin scaled by that pass rate; the with/without-subtraction difference is carried as a separate systematic in the attached counts table. Bins where the star pass rate exceeds 0.20, where galaxy completeness falls below 0.30, or where the raw galaxy sample has fewer than 20 sources are flagged unreliable in the table and shown grey/open in the figure: reliable ranges are COSMOS 20.0-25.0, EDFS 20.0-26.5 and PFAC 20.0-27.0 (F158 mag). Fainter bins are reported for transparency but are not headline counts: honest limited counts are preferred over forced deep counts where separation collapses.

## Completeness (catalogue level only)

Synthetic galaxies and stars were built from bright templates in each field (their colours, psf/kron ratios and sizes), scaled to a grid of true F158 magnitudes, given flux errors resampled from real sources of similar magnitude in the same field/filter, and morphology scatter scaled as the fitted constants divided by S/N. Recovery through the S/N, magnitude and morphology cuts is the completeness: at F158 24.25 it is 0.58 (COSMOS), 0.918 (EDFS) and 0.946 (PFAC), and at 25.75 it is 0.0403, 0.707 and 0.76 respectively (full curves in the figure and tables). Recovery depends on template size: larger (r50 tercile) templates are recovered better than small ones (attached size-recovery figure/table). This is catalogue-level completeness only: pixel-level detection, deblending and the is_extended classifier itself are not modelled, so true end-to-end completeness at the faint end is likely lower than stated and the reliable-range cut above is the guard against over-claiming.

## Counts and field comparison

Corrected densities at F158 24.25 are 7.217e+04 (COSMOS), 1.106e+05 (EDFS) and 1.138e+05 (PFAC) per deg2 per mag, with total (Poisson plus completeness) errors of 1.12e+03, 781 and 550 respectively. The full binned table is attached. Field-to-field differences at the tens-of-percent level are within what single-pointing cosmic variance (plus the very different exposure-time mixtures inside the F158 footprint, especially in program 1084) would produce; no cosmic-variance correction is applied and no field difference is interpreted physically. The PFAC F158 area includes both the deep core and shallower surrounding visits, so its faint bins are field-averaged completeness over a non-uniform depth field and are correspondingly less secure than the EDFS bins of similar magnitude. In COSMOS the corrected density already falls in the 24.5-25.0 bin (completeness 0.30, just above the frozen threshold), which indicates pixel-detection losses beyond the catalogue-level model in that shallow field; that bin should be read as marginal/lower-bound and COSMOS counts are not claimed beyond 24.5 mag in practice.

## Literature comparison (qualitative only)

Published HST near-infrared counts in F160W (Windhorst et al. 2011 and CANDELS-era compilations) and ground-based H-band counts (for example UKIDSS DXS, McCracken et al. 2010, which are shallower) have the same rising shape with magnitude and a similar normalisation at 20-24 mag to the present F158 counts, within the tens-of-percent systematics above. This is not a precision comparison: Roman F158 (pivot about 1.58 micron) is close to but not identical with F160W, the present magnitudes are kron (extended-source) magnitudes whereas much of the literature uses aperture or AUTO magnitudes with different aperture corrections for resolved galaxies, and no literature table was digitised here (a web check for a machine-readable table was attempted and returned no usable result, recorded as not checked). No rescaling or fit to the literature is claimed.

## What was not checked

- Pixel-level injections into the L3 coadds with re-detection: not done. Detection and deblending losses beyond the catalogue S/N and morphology cuts are therefore not in the completeness.
- Counts in other bands (F062, F087, F106, F129, F184): not presented as primary results; other filters enter only through template colours.
- A counts sample defined purely by is_extended was not corrected separately; ext158 is diagnostic here.
- Areas reuse the catalogue-density coverage proxy of the highz area tables for programs 1062/1084 and the same method recomputed here for 1049; true pixel-valid area differs in detector gaps at the few-percent level.
- Cosmic variance between fields is not modelled; redshifts are not measured, so the counts are apparent-magnitude counts only.
- No single-visit source is claimed, so the latent-image test required for single-date claims is not applicable to any individual object here.

## Reproduce

The attached bundle contains the catalogue builder, bright calibration, area recomputation, the catalogue-level injection script, the counts script, plotting and this entry generator, plus the dated rules file (with its pre-counts amendment), the frozen thresholds, and the output tables (counts with errors and reliability flags, injection recovery by field/magnitude/kind/size, and the bright morphology diagnostic). run_all.sh lists the commands in order; the pooled source catalogues are rebuilt from the public L3 sky-cell L4 catalogues and are not bundled.
