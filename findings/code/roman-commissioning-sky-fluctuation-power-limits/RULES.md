# muse_diffusebg - diffuse sky-background fluctuation power - FROZEN RULES

Frozen 2026-12-12, BEFORE any binned-variance / structure-function value
was computed for this search. No fluctuation spectrum, block variance,
or scale-dependent scatter from the analysis sample had been looked at
when this file was written. Read at freeze time: AGENTS_COMMON.md,
progress-muse.md, work/muse_skybg/HANDOFF.md and
code/muse_skybg/RULES.md with Amendments 1-3 (scalar levels only),
work/muse_cirrus/HANDOFF.md and its RULES.md (L3 smoothed-filament
search, PR 917 queue), skydex_repo findings list for sky-background
and cirrus entries.

## Novelty gate (checked first, 2026-12-12)
- muse_skybg (PR 921, roman-commissioning-sky-background-levels):
  scalar median level, pixel scatter sigma and 128-pixel plane gradient
  per detector-exposure. No variance-versus-angular-scale measurement,
  no power spectrum, no structure function. This search measures the
  scale dependence those scalars summarise at one pixel scale only.
- muse_cirrus (PR 917 queue): smoothed L3 coadds in two 4x4 blocks,
  elongated Galactic filament candidates at sigma 3-24 arcsec on a
  ~158 arcsec background. Different data level (L3 coadd), different
  question (individual filaments vs statistical fluctuation power
  per exposure), different estimator. No overlap claimed.
- Skydex findings grep for sky-background / cirrus found only the
  skybg entry above and the cirrus limits entry on the cirrus side.
  No Roman diffuse-background fluctuation-power entry exists.
STOP condition (duplicate) is NOT triggered. If the summary stage
finds the primary quantity is already tabulated in PR 921, this
search stops and reports that.

## Question and claim discipline
Measure the spatial fluctuation amplitude of masked sky pixels as a
function of angular scale, per program and filter, in the Roman
commissioning deep fields. Report what remains after the frozen
masking. NO extragalactic background light (EBL) detection will be
claimed from this estimator alone under any outcome: unresolved
faint galaxies below the catalogue mask limit, bright-source wings,
persistence and trails all produce real fluctuation power with the
same estimator, and the nulls below cannot separate an extragalactic
diffuse component from those. Default outcome wording is a scoped
measurement / upper-limit-style report on residual fluctuation power
after masking, with systematics stated. An excess over the white-noise
expectation is reported as observed residual power, attributed only
to the extent a named control supports it.

## Sample (frozen algorithm; identical deep-field subset to muse_skybg)
Programs 1049, 1062, 1084 only (1018 excluded: skybg Amendment 2 showed
the primary disc mask leaves essentially no usable pixels there).
Per imaging filter present in data/index/exposures_<prog>.csv
(PRISM excluded): first quality-OK exposure on the earliest date and
first quality-OK exposure on the latest date for that filter.
Detectors: earliest-date exposures all 18 (wfi01..wfi18); latest-date
exposures the frozen subset wfi01, wfi04, wfi07, wfi10, wfi13, wfi16.
Expected: 13 earliest exposures x 18 + 13 latest x 6 = 312
detector-exposures, 26 exposures (1049: 2 filters, 1062: 6, 1084: 5
imaging). The manifest script implements exactly this and lists any
deviation; deviations are reported, not patched.

## Units (frozen; skybg Amendment 3)
L2 _cal.asdf data, dq, dq2 blocks by HTTP range requests (no frame
retained). Surface brightness
SB [nJy/arcsec^2] = data * conversion_megajanskys * 1e15 / 206264.806^2
with the per-frame header conversion_megajanskys. Raw cal median and
robust sigma are tabulated alongside. Pixel scale 0.1092 arcsec/pixel.

## Masking (frozen)
A pixel is usable before clipping only if all hold:
1. data finite;
2. dq == 0 and dq2 == 0;
3. outside the L4 catalogue mask: for every row with finite
   x_psf/y_psf, disc radius by AB mag m = 31.4 - 2.5log10(psf_flux):
   m<17: 20, <18: 12, <19: 8, <20: 5, <21: 3, <22: 2, <24: 1.2,
   else 0.8 arcsec, UNION the source bounding box expanded by 2 px.
4. Persistence (latent) mask: discs of radius 2.0 arcsec around every
   source with m < 19 in the L4 catalogue of the immediately preceding
   exposure of the same program on the same detector (preceding =
   largest start time before this exposure in exposures_<prog>.csv,
   any filter; detector pixel coordinates are comparable directly).
   Added masked-pixel count and time gap are recorded per frame.
   If the preceding catalogue cannot be fetched, the frame is flagged
   persist_unknown and no persistence disc is applied; it stays in
   the sample and the flag is reported.
Satellite trails are NOT explicitly masked (stated limitation);
mitigation is the clipping below plus block-coverage requirements,
and any trail-driven power is a named systematic, not a detection.
After (1)-(4): two symmetric robust clipping passes
(median +/- 5 * 1.4826 * MAD, recomputed each pass); clipped fraction
recorded. Frames with usable fraction after (1)-(4) < 0.20 or with
fewer than 20 kept blocks at 256 px are flagged BADQ and excluded
from group aggregates (still listed).

## Estimator (frozen): binned variance vs scale, plane-detrended
No FFT: with source masks covering a large pixel fraction, an FFT
power spectrum needs mask-correction assumptions that would dominate
the systematics. Binned variance on non-overlapping blocks handles
the mask directly; the cost (block-window convolution of the true
spectrum) is stated wherever results are quoted.
Block sizes B = 1, 2, 4, 8, 16, 32, 64, 128, 256 pixels
(0.109 to 28.0 arcsec block width). For each B, blocks tile from the
origin over the largest multiple of B fitting 4088 px. Block value =
mean of clipped usable pixels in the block; kept if coverage
(usable / B^2) >= 0.50.
Per frame and scale record: n blocks kept, mean coverage,
raw std of block values, robust sigma (1.4826*MAD) of block values,
and the PRIMARY quantity: std after subtracting an OLS plane fitted
to the kept block values in block-centre coordinates (per scale),
plus its robust-sigma counterpart, plus the white-noise expectation
sigma_white_block = sigma_pix * sqrt(mean(1/n_usable_in_block))
using the frame robust pixel sigma sigma_pix. Excess variance =
detrended variance - sigma_white_block^2; excess std =
sqrt(max(excess variance, 0)) with the sign of the excess kept in a
separate column (negative excess reported as negative variance).
Aggregation per program/filter (earliest+latest pooled; tier split
also tabulated): median across detector-exposures of each quantity
per scale, MAD across frames, number of frames. Aggregation is over
frames, never over pooled blocks.

## Nulls and controls (frozen; computed in the same pass)
N1 Pixel shuffle: clipped usable pixel values permuted among usable
positions (seed fixed per frame from 20261212 + frame index), same
blocks and estimator. Destroys all spatial correlation; preserves
the pixel distribution and block counts. Expected: white scaling.
N2 Synthetic white Gaussian field: mean = frame median, sigma =
frame robust sigma, realised on the usable pixels only, same
estimator. Expected: tracks sigma_white_block.
N3 Rotated mask: usable mask (post-clipping) rotated 180 degrees,
intersected with finite and dq==0 pixels of the same frame, same
estimator on the same data values. Breaks source-mask alignment at
fixed detector geometry; inflation at small scales diagnoses
mask-edge / source-leakage power in the real measurement.
N4 Cross-time mask swap (time-shuffled exposures): on the
6-detector subset, the earliest-date usable mask (post (1)-(4),
pre-clipping, with the other frame's own clipping applied to the
crossed values) applied to the latest-date frame and vice versa,
same estimator. Breaks mask-to-source registration across dates at
fixed detector.
N5 Split consistency: earliest vs latest tier medians per
program/filter/scale tabulated side by side; a scale-dependent
feature present in only one tier is reported as such, never pooled
away silently.
Planted positive control (frozen): a synthetic 1024x1024 field with
white noise sigma 300 nJy/arcsec^2 plus a blocky correlated component
(random per-32px-block values, sigma 50), masked with 30% random
holes, run through the identical block estimator. Recovery criterion:
detrended std at B=32 exceeds the white expectation by > 3x and the
B=32 excess std is within a factor 2 of 50. Failure of the planted
test voids any excess claim and is reported as an estimator failure.

## Decision rules (frozen)
- Residual fluctuation power is quantified per program/filter/scale
  as median detrended std, median white expectation, and median
  excess variance, with the four null medians alongside.
- No EBL or diffuse-background detection claim (see claim discipline).
- If the real detrended std does not exceed the null medians at any
  scale >= 8 px in any program/filter, the result is reported as
  consistency with the nulls plus numeric upper envelopes (median
  excess variance + frame-to-frame MAD) per scale.
- Systematics stated in any draft: faint-galaxy leakage below the
  mask limit, bright wings beyond disc radii, persistence residuals
  beyond the bright-source discs, unmasked trails, block-window
  convolution, plane detrending removing genuine >detector-scale
  power, per-frame conversion factor, and the earliest/latest
  pointings differing (dither/mosaic) so detector-fixed and
  sky-fixed power are not separated by this estimator except through
  N4.

## Machine discipline
1 worker process; nice -n 19, ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR
threads = 1 set in shell and at the top of every script before numpy
import; worker launches only while 1-min load < 27, nothing at
load >= 32; no process above ~20 GB; no retained frames or catalogues
(range reads only). Retained footprint tables/figures only.

## Deliverables
Per-frame per-scale table (real + N1-N4), per-program/filter/scale
summary table, planted-test result, figure (detrended std and excess
vs scale per program/filter with nulls), draft Skydex entry under
skydex/muse_diffusebg/ staged <=95 files, <4 MB total, <=150 KB per
image, with planted-path proof of the staging test and offline
validator exit 0; HANDOFF.md in work/muse_diffusebg/.
Credit for the draft entry, exactly: discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and
Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent)
on the public products".
