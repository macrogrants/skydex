# Program 1061 detector-to-detector crosstalk measurement — frozen rules

Date frozen: 2026-12-14, before any program-1061 victim-detector pixel flux,
crosstalk coefficient, or ghost-position measurement is computed for this
analysis. The only program-1061 data examined before freezing are exposure
metadata in the read-only inventory `data/index/exposures_1061.csv` (filter
counts, times, pointings, exposure times, quality flags) and file-existence
keys in `data/index/keys.tsv`. No 1061 Level-2 pixel, victim aperture, shifted
control value, or catalogue target list for this analysis has been computed
yet. The crosstalk geometry tested here is taken from the project code for
the program-1062 candidates D1062_017/018 (`code/transients2/d1062_xtalk.py`,
mirror positions 4087-x / 4087-y, and `code/transients2/d1062_shape.py`,
readout geometry); no 1061 victim flux from those scripts exists.

## Novelty / dedup (checked 2026-12-14 before freezing)
- Skydex index (`work/skydex_index/findings.csv`, checked 2026-12-14):
  zero findings match "crosstalk". No crosstalk coefficient measurement,
  per-detector-pair table, or 1061 crosstalk entry exists on Skydex.
- Sibling crosstalk agents on disk measure other programs only:
  `muse_1007crosstalk` (program 1007), `muse_bulgecrosstalk` (bulge field),
  `muse_kepcrosstalk` (Kepler tile 1087). None uses program 1061 data, and
  no coefficient from those programs is pooled or re-measured here.
- The geometry source `code/transients2/d1062_xtalk.py` is transient
  vetting for two named program-1062 difference candidates (D1062_017/018):
  it asks whether a saturated star on another detector could explain those
  candidates. This measurement is distinct: a coefficient census over
  program 1061, with frozen gates fixed before counting, mirrored versus
  shifted controls, per-pair coefficients by filter, and a planted-recovery
  test. No transient candidate is vetted or claimed here, and the 1062
  candidate test measured no coefficient.
- Sibling muse_1061* agents on disk (alert4, brightflux, colvar, cosmic,
  ebls, flare, hotpixels, nss, orphan, persistence, pmroman, psfspatial,
  readnoise, skyflat, varnative, widebin): none measures crosstalk.
  Persistence/latents (same detector, later exposure) are a different
  mechanism and are not pooled or re-measured here; crosstalk is
  simultaneous electrical coupling between detectors in the same exposure.

## Question (frozen)
In a single Roman WFI exposure all 18 detectors are read out together. A
bright source on a source detector S may leave an electrical ghost at the
corresponding readout position on another detector V, with flux
approximately c(S->V) times the source flux. This measurement estimates
c(S->V) for all 18x17 = 306 ordered detector pairs in program 1061, from
forced Level-2 pixel photometry at the four candidate readout mappings
(same, x-mirrored, y-mirrored, both-mirrored), against shifted-pixel
controls on the victim detector. It is a measurement/limits entry: no new
source is claimed under any outcome, and no detector-pair correction is
recommended unless it passes the frozen gate below.

## Sample (frozen algorithm, from the read-only inventory only)
- Program 1061 only; imaging filters present in the inventory
  (f062, f106, f146, f158, f213); quality-OK exposures only. GRISM
  exposures are excluded (stated limitation: dispersed traces are not
  point-source images on the detectors, so the point-source ghost
  geometry is not applied to them).
- Per filter, exposures in chronological order; selected indices
  (0-based) = unique(round(linspace(0, n-1, 4))) for that filter's n
  quality-OK exposures (f062 n=36 gives [0,12,23,35]; each other imaging
  filter n=18 gives [0,6,11,17]). Expected: 20 exposures
  (5 filters x 4), all 18 detectors, 360 detector-exposures. Deviations
  are reported, not patched.
- Splits (frozen): sel_idx 0..3 per filter; early = sel_idx [0,1],
  late = sel_idx [2,3]; per-filter splits by all 5 imaging filters.
  Detector pairs are never pooled across filters into a single
  coefficient without the per-filter-by-pair table being reported
  alongside (same estimator and gate; see below).

## Source targets (from the L4 catalogue of the source detector-exposure)
Per sampled detector-exposure, from catalogue columns x_psf, y_psf,
kron_flux, psf_flux, aper02_flux, aper04_flux, image_flags, ra_psf, dec_psf:
- bright (primary): finite x_psf/y_psf in [80, 4008] px, kron_flux > 0,
  AB_kron = 31.4 - 2.5*log10(kron_flux) < 16.0; no other catalogue source
  with kron_flux > 1% of the target within 12 px on the source detector;
  at most 6 per (exposure, detector), the 6 brightest by kron_flux.
- mid control: AB_kron in [17, 18], same geometry/isolation; at most 2 per
  (exposure, detector), seeded shuffle seed 20261214.
- faint control: AB_kron in [19, 20], same geometry/isolation; at most 2 per
  (exposure, detector), seeded shuffle seed 20261214.
Saturation flag: catalogue image_flags bit 2 (saturated), plus a
pixel-level flag from DQ bit 2 inside the source aperture.

## Measurement (forced L2 pixel photometry, per target)
L2 *_cal.asdf data+dq read by HTTP range requests (own calio.py copy;
nothing written to disk for images). data * njy_per_pix = nJy per pixel.
Aperture flux: pixel-centre aperture sums at r = 1.818 px (primary,
aper02-equivalent) and r = 3.636 px (secondary), sky per pixel =
iteratively 3-sigma-clipped MEAN of the 10-16 px annulus excluding pixels
within 3 px of any victim-detector catalogue source centre; error from
the clipped-annulus MAD propagated through the aperture.
Measured at every target:
- source aperture fluxes and peak pixel (3x3 maximum minus sky) on S;
- for each victim V != S and each mapping m in {same (x,y),
  xmirror (4087-x,y), ymirror (x,4087-y), both (4087-x,4087-y)}: victim
  aperture fluxes and peak at the mapped position, provided the mapped
  centre is in [64,4024] px and both shifted controls (+37,-29) px and
  (-29,+41) px relative to the mapped centre are in [24,4064] px (else
  the row is recorded as out of bounds and excluded from fits);
- victim catalogue contamination covariates: nearest victim-catalogue
  source distance and aper04_flux at the centre and at each shifted
  control, and DQ counts in each aperture.
A row is clean for the primary fit iff: no DQ flag (dq != 0) inside the
r = 1.818 px aperture at centre, shiftA, or shiftB on the victim, and the
victim centre is not contaminated (no victim-catalogue source within
2.5 px of the centre with aper04_flux > 0.005 * source kron_flux and
aper04_flux > 10 * its error — the PR920-style rule; a real sky source at
the ghost pixel). A row is symmetric-clean iff additionally no
victim-catalogue source lies within 3 px of centre, shiftA, or shiftB.

## Estimator and frozen gate (per detector pair and mapping)
Primary excess per row: E = victim_flux02 - mean(shiftA02, shiftB02);
ratio R = E / source_flux02 (rows with source_flux02 > 0 only).
Per (source, victim, mapping) group over the pooled bright sample:
- n_clean, diff-of-medians DOM = median(victim02) - median(shift-mean02),
  paired-diff median = median(E), coeff = median(R), each with a seeded
  bootstrap standard error (400 resamples, seed 20261214) over targets;
  the symmetric-clean DOM is also computed.
- A (pair, mapping) is a crosstalk DETECTION iff ALL hold: n_clean >= 20;
  DOM > 0; paired-diff median > 0; coeff > 0; DOM > 3 x bootstrap SE(DOM);
  coeff > 2 x bootstrap SE(coeff); symmetric-clean DOM > 0.
  306 pairs x 4 mappings = 1224 tests; the 3-sigma DOM arm gives an
  expected false-positive count below about 2 under the null, and the
  observed count is reported against that expectation with no post-hoc
  threshold change. Everything failing any arm is a bracketed limit
  (coeff and DOM tabulated with errors), not a detection.
- Pooled-by-mapping, per-filter, per-sel_idx, per-half (early/late),
  per-(saturation x AB-bin), and per-pair-by-filter coefficients use the
  identical estimator and are reported with the identical gate (n >= 20
  arm included); the per-filter/per-half/per-pair-by-filter splits are
  descriptive unless they pass it. No per-pair coefficient is headlined
  from a split whose clean and symmetric-clean DOMs disagree in sign
  without stating so.
- Secondary (tabulated only): r = 3.636 px coefficients by the same
  estimator pooled by mapping; peak-pixel ratio is not headlined.

## Controls (frozen, reported before any headline use)
- Mirrored-vs-same geometry control: the four mappings are mutually
  controlling; the pooled per-mapping coefficients show which geometry,
  if any, carries signal. A mapping is not selected post hoc per pair:
  all four are tabulated for every pair.
- Shifted controls: shiftA/shiftB raw medians pooled (expected ~0 after
  sky subtraction); the excess is always centre minus shifted mean.
- Faint (AB 19-20) and mid (AB 17-18) source controls: DOM and coeff by
  the identical estimator. A linear crosstalk gives a brightness-
  independent coeff and DOM scaling with source flux; a DOM that does
  not scale, or a coeff present only in the faint control, is reported
  as evidence against a genuine electrical coefficient.
- Saturation split: saturated vs unsaturated bright sources separately.
- Planted recovery (standalone script, before headline use): real
  bright-star stamps from a source image, scaled by known coefficients
  0, 5e-5 and 2e-4, added at empty (catalogue-clear, DQ-clean) pixels of
  a victim image in the same exposure, recovered with the identical
  aperture/shift estimator. PASS iff the median recovered/expected ratio
  at 2e-4 lies in [0.7, 1.3] and the pooled-nonzero median lies in
  [0.5, 1.5] with medians increasing in planted coefficient. Planted
  failure voids any detection claim (limits only).
- Within-detector channel crosstalk (32 readout outputs of one detector)
  is NOT measured here (stated limitation); latents/persistence are a
  same-detector, later-exposure effect and are separated by construction
  (simultaneous readout, different detector).

## Machine, deliverables, credit
kurn only, NO Mac compute (file writing/viewing on the Mac is not
compute). 1 computing worker. Gates: wait while the 1-minute load is
>= 40 before starting a compute step, never start at >= 48; nice -n 19
ionice -c3 where available; thread env vars = 1 set before numpy/scipy
import in every script. Own folders only: code/muse_1061crosstalk/,
work/muse_1061crosstalk/, skydex/muse_1061crosstalk/. No git, no PR, no
publication by the agent. Retained footprint <= 2 GB; no cal images
retained.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made. None at
freeze time.

## Amendment A1 (mechanical, 2026-12-14, before any victim measurement)
`02_select.py` crashed at its final summary line because `T.sample`
resolves to the DataFrame method, not the `sample` column (KeyError).
At crash time the selection tables had been written and no Level-2
victim flux, coefficient, or ghost measurement had been computed.
Fix: bracket notation `T["sample"]` in 02_select.py, 04_fit.py,
05_planted.py and 07_entry.py. No sample, threshold, gate, or estimator
change. The pipeline was relaunched from 01_manifest.py.

## Amendment A2 (mechanical, 2026-12-14, before any victim measurement)
`03_measure.py` crashed on the first source aperture: the shared
`stamp_at` helper returns a float stamp NaN-filled outside the image, so
the DQ bitwise test failed with a TypeError. No exposure was completed
and no measurement row was written. Fix: `nan_to_num` then cast to int64
inside `dq_counts` only. No sample, threshold, gate, or estimator
change. The pipeline was relaunched from 01_manifest.py.

## Amendment A3 (mechanical, 2026-12-14, before any planted measurement)
The planted-position rejection search inherited from the sparse-field
design (catalogue distance >= 30 px, DQ-clean 41x41 box, separation
>= 120 px) did not terminate in the crowded program-1061 field: the
process spun at 98% CPU for 16 minutes without placing all 12 positions,
and no planted excess had been measured (positions are all chosen before
any planting). The process was stopped by exact PID. Replacement
mechanics, same planted coefficients, estimator and frozen PASS bounds:
deterministic grid search for the 12 emptiest centres (fewest DQ-flagged
pixels in the central 21x21 stamp, preferring >= 25 px from catalogue
sources, separation >= 90 px), recording the actual DQ count and
catalogue distance at every planted position. The remaining steps were
then run in the run_all.sh order (05_planted, 04_fit, 06_fig, 07_entry);
01-03 outputs were reused via the measurements table rather than
re-measured. No threshold, gate, sample, or PASS bound changed.

## Amendment A4 (mechanical formatting, 2026-12-14, after fit crashed on bundle size)
`04_fit.py` crashed at its final size assertion: tables.txt was
559,591 bytes, over the 500 KB staged-file limit. All fit statistics,
csvs and summary.json had already been written unchanged; only the
typing of the per-pair-by-filter lines was too long. Fix: compact
space-separated columns for that section only (same values, same
bootstrap order, assert retained). No statistic, gate, or sample change.
