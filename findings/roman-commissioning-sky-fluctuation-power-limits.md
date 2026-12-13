---
id: roman-commissioning-sky-fluctuation-power-limits
name: "Roman commissioning: diffuse sky-background fluctuation power vs angular scale in deep fields 1049, 1062 and 1084"
short_description: "Sky fluctuation std vs scale (0.11-28 arcsec) per program/filter from masked L2 pixels, vs frozen nulls"
claim: "Residual spatial fluctuation power of masked sky pixels is measured vs angular scale in Roman L2 commissioning exposures (programs 1049, 1062, 1084; frozen sample of 312 detector-exposures, 312 pass the frozen quality flags, 0 BADQ, 0 errors) with a plane-detrended binned-variance estimator at block widths 0.11 to 28 arcsec, frozen before measurement in RULES.md. Pooled over all good frames the median detrended block std at 3.5 arcsec (32 px) is 33.5 nJy/arcsec^2 against a white-noise expectation of 10.9, and at 28 arcsec (256 px) it is 18 against 1.43; median excess std from the median excess variance is 31.7 at 32 px and 18 at 256 px. Across program/filter/scale combinations at block widths of at least 8 px, the largest ratio of the real median to the white expectation is 18.02 and to the largest of the pixel-shuffled and synthetic-white null medians is 17.24 (the rotated-mask and cross-time ordinary stds are larger still, as expected when a misregistered mask admits unclipped source pixels; their robust counterparts are tabulated per mode). Excess over white or synthetic nulls is reported as observed residual fluctuation power after the frozen source, DQ and persistence masking; no extragalactic background light detection is claimed under any outcome, per the frozen rules, because faint-galaxy leakage, bright-source wings, persistence residuals and unmasked trails produce power with the same estimator. Per-program/per-filter medians, the four nulls, the tier split and the planted-field recovery are tabulated; typical robust pixel scatter is 324 nJy/arcsec^2."
claim_type: measurement
status: candidate
kind: diffuse-fluctuation-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-sky-fluctuation-power-limits/diffusebg_fig1.png
    label: "A-C: real detrended block std vs block width per program (solid, per filter), white-noise expectation (dotted) and synthetic-white null pooled per program (dashed black)."
  - src: findings/assets/roman-commissioning-sky-fluctuation-power-limits/diffusebg_fig2.png
    label: "A-C: median excess std (sqrt of median excess variance) vs block width per program and filter."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-sky-fluctuation-power-limits/diffusebg_fig1.png
  figure_caption: "Real detrended fluctuation std vs angular block width per program/filter (solid), white-noise expectation (dotted, same colour), synthetic-white null (dashed black, pooled per program). Estimator: non-overlapping block means of masked, clipped L2 pixels, per-scale plane detrended; see tables.txt for numeric values."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample measured
  value: "312 detector-exposures used of 312 in the frozen sample (26 exposures, programs 1049/1062/1084)"
  dim: BADQ/ERROR frames excluded by frozen flags only; see tables.txt frames section
- label: Pooled fluctuation at 32 px (3.5 arcsec)
  value: "detrended std 33.5 vs white 10.9 nJy/arcsec^2; excess std 31.7"
  dim: median over good frames; per program/filter in tables.txt
- label: Pooled fluctuation at 256 px (28 arcsec)
  value: "detrended std 18 vs white 1.43 nJy/arcsec^2; excess std 18"
  dim: median over good frames; largest blocks, plane detrended per scale
- label: Largest real/null ratios at >=8 px
  value: "real/white 18.02, real/shuffle-or-synth 17.24"
  dim: maximum over program/filter/scale combinations at >=8 px; rotated-mask and cross-time ordinary stds exceed real by design (misregistered masks admit unclipped sources), robust counterparts tabulated
- label: Persistence mask
  value: "median 5633 added masked pixels per frame; preceding catalogue fetched for 80.77% of good frames"
  dim: 2 arcsec discs around m<19 sources in the preceding same-detector exposure catalogue
- label: Typical robust pixel scatter
  value: "324 nJy/arcsec^2"
  dim: median over good frames of 1.4826*MAD of clipped masked pixels per frame
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Detrended fluctuation std vs block width per program; nulls and per-filter values in tables.txt"
  plot:
    mode: points
    x_label: "block width (arcsec)"
    y_label: "median detrended block std (nJy/arcsec^2)"
    series:
    - label: "program 1049"
      color: "#d1495b"
      points:
      - [0.2184, 926.994, 46.1178]
      - [0.4368, 492.042, 20.4659]
      - [0.8736, 273.893, 22.5084]
      - [1.747, 172.049, 21.0956]
      - [3.494, 126.223, 19.3086]
      - [6.989, 104.749, 19.6011]
      - [13.98, 86.6435, 21.3885]
      - [27.96, 67.7469, 18.2546]
    - label: "program 1062"
      color: "#257de0"
      points:
      - [0.2184, 176.135, 4.03101]
      - [0.4368, 96.711, 3.28409]
      - [0.8736, 57.2346, 4.17309]
      - [1.747, 38.5811, 5.55021]
      - [3.494, 29.263, 5.86548]
      - [6.989, 24.1087, 5.48982]
      - [13.98, 20.1486, 3.31509]
      - [27.96, 16.0582, 4.03667]
    - label: "program 1084"
      color: "#2ca25f"
      points:
      - [0.2184, 166.586, 7.2363]
      - [0.4368, 93.5669, 8.14115]
      - [0.8736, 58.1063, 11.2811]
      - [1.747, 41.6987, 13.1254]
      - [3.494, 32.9409, 11.4881]
      - [6.989, 26.8615, 10.3986]
      - [13.98, 23.9896, 11.7452]
      - [27.96, 17.3787, 7.78243]
reproduce:
  command: "sh code/muse_diffusebg/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/01_manifest.py
      label: Frozen sample manifest from the exposure indexes
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/02_measure.py
      label: Range-read L2 cal, frozen masking incl persistence discs, binned-variance estimator and four nulls (single gated worker)
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/03_planted.py
      label: Planted correlated-field recovery test through the identical block estimator
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/04_summary.py
      label: Per-program/filter/scale summaries, ratios vs nulls, tier split and figures
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/05_make_entry.py
      label: This entry, tables bundle and figure sizing checks
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/l3io.py
      label: HTTP range reader for public ASDF products (copied from the shared project code)
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/RULES.md
      label: Dated frozen rules written before any fluctuation spectrum was computed
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/tables.txt
      label: Sample, per-frame scalars, pooled and per-program/filter fluctuation vs scale with nulls, tier split, ratios and planted recovery
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/run_all.sh
      label: Command order; the measurement worker runs only through the load-gated launcher
    - path: findings/code/roman-commissioning-sky-fluctuation-power-limits/run_gated.sh
      label: Load-gated launcher for the single measurement worker (launch only below load 27)
  data_inputs: "Public Roman bucket L2 _cal.asdf (data, dq, dq2 blocks by HTTP range request; no frame retained on disk) and L4 _cat.parquet per detector-exposure, programs 1049, 1062, 1084, including the preceding-exposure catalogue used only for the persistence mask"
---

# Roman commissioning: diffuse sky-background fluctuation power vs angular scale

## What is measured

This entry extends the scalar sky levels of muse_skybg (PR 921) to a
scale-dependent measurement. The earlier work reported, per
detector-exposure, a median level, a pixel scatter and a 128-pixel
plane gradient. Here the same frozen deep-field sample (programs
1049, 1062, 1084; earliest-date exposures on all 18 detectors and
latest-date exposures on a 6-detector subset, 312 detector-exposures)
is used to measure how the scatter of masked sky pixels changes when
pixels are averaged into non-overlapping blocks of width 1 to 256
pixels (0.109 to 28 arcsec).

No FFT power spectrum is attempted. With source masks removing a
large fraction of pixels, an FFT spectrum needs mask-correction
assumptions that would dominate the systematics; binned variance
handles the mask directly, at the cost that each block width is a
windowed average of the true spectrum (a blocky correlated component
injected at 32 pixels is recovered at 32 pixels in the planted test,
and leaks into neighbouring widths as the window requires).

## Method in brief (frozen 2026-12-12 in RULES.md)

- Units: L2 cal data converted per frame by
  conversion_megajanskys (the skybg Amendment 3 correction), to
  nJy/arcsec^2.
- Masking: finite, dq == dq2 == 0, outside catalogue discs and
  expanded bounding boxes, and outside 2 arcsec persistence discs
  around m < 19 sources in the preceding same-detector exposure
  catalogue; then two 5-sigma robust clipping passes. Satellite
  trails are not explicitly masked (stated limitation).
- Estimator: block means over kept blocks (coverage at least 50%);
  per scale, an OLS plane in block-centre coordinates is subtracted
  before the std is taken (the primary quantity), so a plain detector
  gradient does not count as fluctuation power. The white-noise
  expectation at each scale uses the frame robust pixel sigma and the
  actual usable counts per block. Aggregation is the median over
  detector-exposures per program/filter/scale.
- Nulls computed in the same pass: N1 pixel shuffle among usable
  positions, N2 synthetic white Gaussian field on the same mask, N3
  mask rotated 180 degrees on the same data, N4 cross-time mask swap
  between earliest and latest dates on the 6-detector subset.
- Planted test: a synthetic field with white noise sigma 300 plus a
  per-32-pixel-block component of sigma 50, with 30% random holes,
  recovers an excess std of about 51 at 32 pixels through the
  identical estimator (planted.csv in tables.txt).

## Reading the numbers

The tables give, per program/filter/scale, the real detrended std,
the white expectation, the median excess variance, and the same
detrended std for the four nulls, plus earliest-vs-latest tier
medians. Ratios of the real median to the white expectation and to
the largest null median at block widths of at least 8 pixels are
summarised in tables.txt (ratios section) and in the claim line.

An excess over the white and synthetic-white expectations and over
the pixel shuffle shows that masked sky pixels are spatially
correlated at that scale. It does not by itself identify the source
of the correlation. The rotated-mask and cross-time nulls test
mask-registration leakage; their ordinary stds exceed the real std
by design because the misregistered mask admits source pixels that
were clipped in the real mask, so the robust detrended stds
tabulated per mode are the comparable diagnostic for those two nulls; faint galaxies below the catalogue mask
limit, wings of bright sources beyond the disc radii, persistence
residuals beyond the bright-source discs, unmasked trails and
detector-fixed block structure all remain possible contributors and
are not separated by this estimator. No extragalactic background
light detection is claimed under any outcome (frozen rule); the
numbers are a scoped measurement of residual fluctuation power after
the stated masking, reported per filter so that colour-dependent
systematics remain visible.

## Relation to neighbouring entries

- muse_skybg (PR 921): scalar levels, pixel scatter and gradients.
  This entry uses its frozen sample, masking radii and unit
  correction, and adds the scale dependence. The pixel scatter there
  is the 1-pixel point of the curves here.
- muse_cirrus (PR 917 queue): a search for individual elongated
  Galactic filaments in smoothed L3 coadds. This entry is a
  statistical per-exposure measurement on L2 pixels and makes no
  filament claim; a cirrus-like correlated component, if present,
  would appear here only as generic large-scale residual power.

## Limitations

Plane detrending per scale removes genuine power on scales of the
whole detector. Block averaging convolves the true spectrum with the
block window. The earliest and latest exposures have different
pointings, so sky-fixed and detector-fixed power are separated only
through the cross-time mask null. Trails are mitigated only by
clipping and coverage cuts. The persistence mask covers bright
(m < 19) preceding sources only; fainter latents are handled only by
the robust clipping. Program 1018 is excluded because the frozen
disc mask leaves essentially no usable pixels in its dense fields
(skybg Amendment 2).
