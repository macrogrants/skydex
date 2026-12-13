---
id: roman-within-visit-zeropoint-drift-measurement
name: 'Roman commissioning within-visit photometric zeropoint drift measurement'
short_description: 'Within-visit zeropoint drift vs time per detector/filter in 1049/1062/1084; no drift above 0.02 mag'
claim: 'A frozen within-visit zeropoint drift measurement was made on Roman commissioning programs 1049, 1062 and 1084 using Level-4 detection tables already on disk. For bright unsaturated repeat stars (S/N at least 20, point-like, edge at least 20 px, group-median magnitude 17 to 22, at least 3 detections per star/filter/detector/epoch group), the per-exposure median magnitude offset relative to each star group median was fitted against exposure time (mjd) separately per detector and filter and pooled over detectors. Of 774 detector series (108+216+450), 609 are measurable at the frozen counts (1049: 2 of 108, 1062: 212 of 216, 1084: 395 of 450). No measurable detector or pooled series passes the frozen drift flag (amplitude over the observed span above 0.02 mag, |t| at least 3, time-shuffle p at most 0.01): 0 of 609 detector series and 0 of 43 pooled series. The largest measurable detector amplitudes are 0.0078 mag (1049, only 2 measurable series over spans of about 0.2 h; pooled 1049 max 0.0074 mag), 0.0144 mag in 1062 (spans about 3.3 h) and 0.0188 mag in 1084 (spans 0.7 to 4.1 h). No within-visit zeropoint drift above 0.02 mag over the observed spans is established in any program/filter/detector tested; the limits are much weaker for 1049 per-detector series, which are mostly unmeasurable at the frozen star counts. No candidate is claimed.'
claim_type: null-result
status: candidate
kind: zeropoint-drift-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-within-visit-zeropoint-drift-measurement/fig_pooled_offsets.png
    label: 'Pooled per-exposure magnitude offsets (median delta versus star group median, mag) versus hours since the first exposure of each (epoch, filter) series, per program. Thick lines are the fitted WLS slopes. Offsets stay within about 0.01 mag in 1062/1084; 1049 spans are only about 0.2 h.'
  - src: findings/assets/roman-within-visit-zeropoint-drift-measurement/fig_amplitudes.png
    label: 'Top: per-detector drift amplitude (slope times observed span, mag) for every measurable series, grouped by program/filter; red dashed lines are the frozen 0.02 mag flag (no red flagged triangles exist). Bottom: sorted limits envelope per program.'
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
- label: Detector drift series flagged (frozen rule)
  value: '0 of 609 measurable series (1049: 0/2, 1062: 0/212, 1084: 0/395)'
  dim: 'Flag requires |amplitude| > 0.02 mag, |t| >= 3 and time-shuffle p <= 0.01; no measurable series reaches 0.02 mag'
- label: Largest measurable detector amplitude
  value: '1049 0.0078 mag (n=2); 1062 0.0144 mag; 1084 0.0188 mag'
  dim: 'Median |amplitude|: 1049 0.0076, 1062 0.0019, 1084 0.0031 mag (note: 1049 detector level is mostly unmeasurable)'
- label: Pooled (all-detector) series
  value: '0 of 43 flagged; max |amplitude| 1049 0.0074, 1062 0.0035, 1084 0.0106 mag'
  dim: 'Sub-threshold pooled slopes at the few-millimagnitude level exist in 1084 (see Measured); none crosses the frozen amplitude rule'
- label: Controls
  value: 'Time-shuffle (200x), detector-swap (5x, 0 fake flags in 3045 fake series), colour-split and split-half: no control produces a drift; see Measured'
  dim: 'Planted +0.10 mag ramp recovered as 0.1054 mag; planted zero ramp recovered as 0.0010 mag'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only on disk: pm COSMOS roman_det for 1049, ucd edfs1062 det for 1062, ucd p1084_p00 det for 1084, with their exposures.csv time tables.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Within-visit zeropoint drift: no measurable detector series above 0.02 mag over its observed span; pooled 1084 epoch 9 F158 offsets shown'
  plot:
    mode: line
    x_label: Hours since first exposure (1084 epoch 9, F158, pooled)
    y_label: Pooled offset (mag)
    y_ref: 0.02
    series:
    - label: '1084 epoch 9 F158 pooled offsets'
      color: '#257de0'
      points:
      - [0.0000, 0.00021, 0.0]
      - [0.2669, -0.00025, 0.0]
      - [0.4478, -0.01165, 0.0]
      - [0.7156, -0.01058, 0.0]
      - [0.9834, 0.00035, 0.0]
      - [1.2704, 0.00002, 0.0]
      - [1.5575, 0.00007, 0.0]
      - [1.8463, 0.00000, 0.0]
      - [2.0368, 0.00020, 0.0]
      - [2.3231, 0.00005, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (audit, measure, figures/summary, this entry generator) and rebuilds the tables, figures and entry from the read-only pm/ucd Level-4 detection tables and exposure tables on disk. No bucket downloads were needed.'
  data_inputs: 'Read-only detection tables work/pm/cosmos (roman_det.parquet), work/ucd/edfs1062 (det.parquet) and work/ucd/p1084_p00 (det.parquet), each with exposures.csv; Skydex index in this repository for the novelty check'
---

## Evidence

This is a measurement entry. No source is claimed. Novelty was checked first (2026-12-13): no prior code/muse_zpdrift, work/muse_zpdrift or skydex/muse_zpdrift existed, and a grep of all code/muse_*/RULES.md for zeropoint drift / drift slope found no measurement. The neighbouring measurements are boundaries, not duplicates, and the distinction is load-bearing: (i) muse_zpconsist (PR 864) measured epoch-demeaned per-detector MEDIAN colour and same-star median offsets across epochs, consistent within 0.02 mag, and explicitly left per-exposure drift inside an epoch untested; (ii) muse_photrepeat (PR 1017) measured consecutive-pair scatter versus reported psf_flux_err and used per-exposure offsets only as an internal correction, reporting no offset-versus-time slope; (iii) muse_wdvar (PR 842, nearest neighbour) computed per-exposure ensemble offsets pooled over detectors for a small white-dwarf target sample in 1049/Kepler and used them as corrections, with no per-detector/filter drift slopes and no 1062/1084 series; (iv) the PR 743 family measured between-visit flux-scale ratios, not within-visit slopes. Rules were frozen in the dated RULES.md in the attached code bundle on 2026-12-13 before any offset or slope was computed, after a schema/count/timing audit only. Inputs are the on-disk Level-4 detection tables: 1049 pm roman_det (2,292,643 rows, 48 exposures, epochs 0-2, filters F062/F158, per-filter spans 0.21-0.71 h), 1062 ucd det (11,500,191 rows, 96 exposures, epochs 0-1, six filters, spans 3.25-3.75 h with one internal gap of about 2.7-3.1 h per epoch/filter), and 1084 ucd det (31,020,714 rows, 250 exposures, epochs 0-10, filters F087-F184 not all present in every epoch, spans 0.66-4.07 h). Kept repeat samples after the frozen cuts (S/N >= 20, point-like, psf_flags 0, edge >= 20 px, no image_flags cut; 47-56 per cent of kept detections carry some image flag, counted per program in the log): 1049: repeat>=3 mag17-22 kept=17136 groups=4642; 1062: repeat>=3 mag17-22 kept=95366 groups=23914; 1084: repeat>=3 mag17-22 kept=497911 groups=98596. Exposure counts per (epoch, filter) series are 8 (1049, 1062) and 4-17 (1084).

## Measured

Estimator (frozen): for each star group (epoch, filter, detector, lab) with at least 3 kept detections and group-median magnitude 17 to 22, delta_i = mag_i minus the group median. Each exposure cell (epoch, filter, detector, exposure) gives the median delta over its stars with an analytic median standard error; a weighted-least-squares slope of offset versus hours since the first exposure in the series gives slope, amplitude = slope x span, and t. A series is measurable only with at least 4 cells, median at least 30 stars per cell and minimum at least 10. DRIFT FLAG (frozen): measurable, |amplitude| > 0.02 mag, |t| >= 3, time-shuffle p <= 0.01 (200 seeded permutations), with split-half (lab parity) sign agreement reported as reproducibility.

Result: 0 flagged detector series and 0 flagged pooled series. Measurable detector series: 1049 2 of 108 (median amplitude 0.0076 mag, max 0.0078 mag, median slope error 0.01258 mag/h, spans about 0.2 h -- the 1049 per-detector test is mostly unmeasurable at the frozen counts because a typical 1049 detector/exposure cell has only about 19 repeat stars); 1062 212 of 216 (median 0.0019 mag, 90th percentile 0.0052 mag, max 0.0144 mag, median slope error 0.00029 mag/h over 3.3 h spans); 1084 395 of 450 (median 0.0031 mag, 90th percentile 0.0078 mag, max 0.0188 mag, median slope error 0.00077 mag/h). Pooled-or-detector, no measurable series reaches 0.02 mag, so the amplitude rule alone already empties the flag list; the shuffle test is nonetheless tabulated for every measurable series. Pooled series: 0 of 43 flagged (1049 max 0.0074 mag over 0.2 h, 1062 max 0.0035 mag, 1084 max 0.0106 mag). Detector-swap null (detector labels permuted within exposure, 5 realisations): 0 fake flags (amplitude and t rules) among 3045 fake measurable series; median fake RMS slopes are 1062 0.00050 and 1084 0.00396 mag/h against real RMS slopes 1062 0.00095 and 1084 0.00508 mag/h -- the real RMS is modestly above the swap RMS, but every real amplitude stays below 0.02 mag, so no detector-specific drift at the frozen threshold is established. Split-half: median |half0 - half1| slope difference 0.00079 mag/h over 609 measurable series with both halves, sign agreement 82.3%. Colour-split (star colour proxy versus F158, or F158-F106/F062 for F158 stars): 190 series measurable in both halves, median (red - blue) slope +0.00020 mag/h, correlation 0.86, sign agreement 91.6% -- no colour-dependent drift signature. Planted recovery: a +0.10 mag ramp injected over the span of the frozen-choice 1084 epoch 9 F158 detector 1 series (span 2.32 h) was recovered as amplitude 0.1054 mag (slope 0.04538 mag/h versus expected 0.04305); a zero ramp planted in 1062 epoch 0 F062 detector 1 recovered 0.0010 mag. The pipeline therefore both finds a planted drift of this size and does not manufacture one.

Two honest caveats are part of the result, not footnotes. First, sub-threshold pooled drifts exist: in 1084, 12 pooled series reach shuffle p <= 0.01 with |t| >= 3 at amplitudes of at most 0.0075 mag over about 1 h, and no pooled series in 1049 or 1062 reaches both shuffle p <= 0.01 and |t| >= 3, i.e. real few-millimagnitude common-mode slopes are present in the 1084 pooled series but an order of magnitude below the frozen 0.02 mag flag; they are reported as measured sub-threshold slopes, not as flagged drift. Second, unmeasurable series can show large nominal amplitudes and must not be read as detections: the largest are 1049 epoch 1 f062 det 3 amplitude -0.0476 mag (median 15 stars/cell, below the frozen 30); 1049 epoch 1 f062 det 12 amplitude -0.0402 mag (median 18 stars/cell, below the frozen 30); 1049 epoch 2 f062 det 3 amplitude -0.0382 mag (median 18 stars/cell, below the frozen 30); 1049 epoch 2 f062 det 12 amplitude -0.0375 mag (median 18 stars/cell, below the frozen 30); 1084 epoch 10 f158 det 15 amplitude -0.0352 mag (median 8 stars/cell, below the frozen 30); 1049 epoch 2 f062 det 6 amplitude -0.0281 mag (median 14 stars/cell, below the frozen 30). These are listed so the boundary of the measurable test is explicit.

## Inferred

What is established: over the observed within-visit spans, per-detector and pooled zeropoints in 1062 (about 3.3 h, noting the internal gap makes this largely a block contrast) and 1084 (0.7-4.1 h) do not drift by more than 0.02 mag -- in fact no measurable series exceeds 0.019 mag (1084) or 0.015 mag (1062), and median amplitudes are 0.002-0.003 mag. Combined with PR 864 (no per-detector median offset above 0.02 mag across epochs) and PR 1017 (repeat scatter versus reported errors), catalogue photometry in these commissioning fields is consistent with a stable zeropoint at the 0.02 mag level within a visit, and the few-millimagnitude pooled slopes in 1084 are the largest within-visit time terms present. What is NOT established: any per-detector drift bound in 1049 beyond the pooled level and the 2 measurable detector series (its visits span only about 13 minutes per filter, so even the pooled bound constrains only fast drift); smooth (rather than block-contrast) drift in 1062; and drift on timescales shorter than the exposure spacing or between the last exposure of one filter and the first of the next. Group-median self-inclusion shrinks amplitudes by a factor of order (n-1)/n for small groups (control series share the shrinkage, so the null comparisons are fair, but quoted amplitudes are conservative, most strongly in 1049).

## Confidence

High confidence in the 1062/1084 null at 0.02 mag (607 measurable detector series plus 37 pooled series, direct star-by-star medians, shuffle and swap controls, planted recovery at 0.10 mag). Moderate confidence in the sub-threshold pooled slopes (shuffle-significant but below the frozen amplitude; analytic errors at n of thousands per cell can still be optimistic if stars are correlated by tile position). Low confidence in any per-detector statement for 1049 (2 of 108 series measurable); the 1049 statement is a pooled, short-span limit only and is worded as such everywhere in this entry.

## Left out

- 1049 per-detector series below the frozen counts (106 of 108): tabulated with their nominal amplitudes in tables.txt (series.csv has all series in the work bundle; the draft bundle lists measurable series plus the largest unmeasurable amplitudes named in Measured). Their nominal slopes are not bounds.
- Filters/epochs with no exposures (1084 does not observe every filter in every epoch): no series exists; counted in Evidence.
- Colour-split uses a catalogue colour proxy (F158-referenced), not a spectrophotometric colour; a colour term that cancels in the proxy would be missed.
- Within-detector spatial drift (a slope that varies across the detector) is not tested: the estimator is per-detector median only.
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no statistic rests on a single date; all cells are medians over at least 10 stars (measurable: at least 30 median). Pixel checks: none; nothing rests on a detected source.
- Skydex, SIMBAD and VSX checks: not applicable to a measurement with no candidates and no coordinates; the Skydex index was grepped for novelty only, as stated in Evidence.

## Open questions

- Can 1049 per-detector drift be bounded at 0.02 mag with a lower star-count threshold or a wider magnitude window, without admitting the saturation regime PR 1017 measured below mag 17? The frozen counts were not loosened after seeing results; a future dated rule change would be needed.
- Are the few-millimagnitude pooled 1084 slopes a real common-mode zeropoint drift (for example a thermal ramp after slew) or a tile-pattern artefact of the median estimator? A per-exposure fit using pixel-level forced photometry, or splitting by tile position, would separate them; neither was in the frozen rules.
- Does the pooled slope correlate with time since slew across epochs (first-exposure effect), which the linear-in-time estimator partly absorbs? A first-exposure offset test is the natural follow-up.

## Reproduce

The attached code bundle contains the frozen dated rules, the schema/count audit, the measurement script (per-exposure cells, WLS slopes, time-shuffle, detector-swap, colour-split, split-half and planted recovery), the figure and summary script, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (summary, measurable detector series, pooled series, detector-swap table, colour-split series, planted recovery, and the per-program/filter limit envelope). Detector-level cells for all exposures (6,711 cells) are rebuilt by the measurement script; only the measurable series are bundled in the draft tables to stay under the staging size limits.
