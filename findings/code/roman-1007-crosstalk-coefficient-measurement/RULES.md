# Program 1007 detector-to-detector crosstalk measurement — frozen rules

Date frozen: 2026-12-14, before any program-1007 victim-detector pixel flux,
crosstalk coefficient, or ghost-position measurement is computed for this
analysis. The only program-1007 data examined before freezing are exposure
metadata (pointings, times, filters, exposure times in the read-only
inventory `work/muse_1007persistence/exposures_1007_full.csv`, built by the
persistence agent from wfi01 WCS headers; 544 exposures, 136 visits =
17 pointings x 8 filters x 4 repeats, single night 2026-11-14/15, all
engineering quality OK). The crosstalk geometry tested here is taken from
the project code for the program-1062 candidates D1062_017/018
(`code/transients2/d1062_xtalk.py`, mirror positions 4087-x / 4087-y, and
`code/transients2/d1062_shape.py`, readout geometry); no 1007 victim flux
from those scripts exists.

## Novelty / dedup (checked 2026-12-14 before freezing)
- `grep -ri crosstalk` over code/, work/, skydex/ (this checkout and kurn):
  only the program-1062 candidate tests above (`d1062_xtalk.py`,
  `d1062_shape.py`) and unrelated words in scratch Skydex clones. No
  crosstalk coefficient measurement, per-detector-pair table, or 1007
  crosstalk entry exists.
- Published Skydex findings listing swept for "crosstalk" before freezing:
  no entry measures detector-to-detector crosstalk coefficients in any
  Roman program. The 1062 tests ask only whether two named candidates
  could be ghosts; they measure no coefficient and use no 1007 data.
- Sibling muse_1007* agents on disk (alert4, brightflux, colvar, cosmic,
  ebls, hotpixels, nss, persistence, skyflat): none measures crosstalk.
  Persistence/latents (PR920, muse_1007persistence) are a different
  mechanism (same detector, later exposure) and are not pooled or
  re-measured here; crosstalk is simultaneous electrical coupling between
  detectors in the same exposure.

## Question (frozen)
In a single Roman WFI exposure all 18 detectors are read out together. A
bright source on a source detector S may leave an electrical ghost at the
corresponding readout position on another detector V, with flux
approximately c(S->V) times the source flux. This measurement estimates
c(S->V) for all 18x17 = 306 ordered detector pairs in program 1007, from
forced Level-2 pixel photometry at the four candidate readout mappings
(same, x-mirrored, y-mirrored, both-mirrored), against shifted-pixel
controls on the victim detector. It is a measurement/limits entry: no new
source is claimed under any outcome, and no detector-pair correction is
recommended unless it passes the frozen gate below.

## Sample (frozen algorithm, from the read-only inventory only)
- Program 1007 only; all 8 imaging filters (f062, f087, f106, f129, f146,
  f158, f184, f213); quality-OK exposures.
- Per filter, visits in chronological order (17 per filter). Selected
  pointing indices (0-based) = unique(round(linspace(0,16,4))) =
  [0, 5, 11, 16]; for each selected visit take repeat 2 only.
  Expected: 32 exposures (8 filters x 4 pointings x 1 repeat), all 18
  detectors, 576 detector-exposures. Deviations are reported, not patched.
- Pointing subsets (frozen): early = pointing indices [0,5], late =
  [11,16]; per-pointing splits by each of the four selected indices;
  per-filter splits by all 8 filters. Detector pairs are never pooled
  across filters into a single coefficient without the per-filter table
  being reported alongside.

## Source targets (from the L4 catalogue of the source detector-exposure)
Per sampled detector-exposure, from catalogue columns x_psf, y_psf,
kron_flux, psf_flux, aper02_flux, aper04_flux, image_flags, ra_psf, dec_psf:
- bright (primary): finite x_psf/y_psf in [80, 4008] px, kron_flux > 0,
  AB_kron = 31.4 - 2.5*log10(kron_flux) < 16.0; no other catalogue source
  with kron_flux > 1% of the target within 12 px on the source detector;
  at most 6 per (exposure, detector), the 6 brightest by kron_flux.
- mid control: AB_kron in [17, 18], same geometry/isolation; at most 2 per
  (exposure, detector), seeded shuffle seed 20261214.
- faint control: AB_kron in [19, 20], same geometry/isolation; at most 2
  per (exposure, detector), seeded shuffle seed 20261214.
Saturation flag: catalogue image_flags bit 2 (saturated), as in PR920,
plus a pixel-level flag from DQ bit 2 inside the source aperture.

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
aper04_flux > 10 * its error — the frozen PR920-style rule; a real sky
source at the ghost pixel). A row is symmetric-clean iff additionally no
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
- Pooled-by-mapping, per-filter, per-pointing-subset, per-pointing, and
  per-(saturation x AB-bin) coefficients use the identical estimator and
  are reported with the identical gate (n >= 20 arm included); the
  per-filter/per-pointing splits are descriptive unless they pass it.
  No per-pair coefficient is headlined from a split whose clean and
  symmetric-clean DOMs disagree in sign without stating so.
- Secondary (tabulated only): r = 3.636 px coefficients by the same
  estimator; a through-origin least-squares slope of E vs source_flux02
  per group with bootstrap error; peak-pixel ratio median.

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
import in every script. Own folders only: code/muse_1007crosstalk/,
work/muse_1007crosstalk/, skydex/muse_1007crosstalk/. No git, no PR, no
publication by the agent. Retained footprint <= 2 GB; no cal images
retained.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made. None at
freeze time.

Amendment 2026-12-14 (mechanics only, before any victim flux): 02_select.py
crashed after writing targets.csv/cats.csv.gz, at its summary print loop,
because DataFrame.sample is a method, not the `sample` column
(KeyError: False). Fixed to T['sample'] (and the same pattern in
04_fit/05_planted/07_entry) before 03_measure ever ran; no victim-detector
flux, coefficient, or gate outcome had been computed when the fix was made.
The completed selection outputs were reused and 03_measure onwards rerun;
run_all.sh still lists the full chain for a from-scratch rerun.
Same morning, second mechanics fix (still before any completed victim
measurement): dq_counts cast its NaN-padded stamp to int64, fixing a
bitwise_and TypeError on the first target of 03_measure.
Later mechanics amendment (2026-12-14, planted script only, before any
planted result): the planted-position search rejected every draw because
it demanded a DQ-clean 41x41 px box (97 CPU-minutes, no output; process
killed). The acceptance box was reduced to the central 11x11 px, which
covers the planted 21x21 stamp's aperture and its shifted controls are
still measured identically; no planted coefficient, position count
(12), or PASS bound changed.
Later mechanics amendment (2026-12-14, planted centring, after the first
planted+fit run): the first planted run FAILed at 2e-4 (median ratio
1.51, bound [0.7,1.3]) while 5e-5 recovered 1.03. Inspection found the
planted 21x21 stamp cut at stamp[11:32], one pixel off the 45x45 stamp
centre (index 22). The cut is corrected to [12:33]; planted
coefficients, positions, estimator, and PASS bounds are unchanged, and
the fit/measurement tables are not recomputed. This amendment is dated
after the first fit (2 pair-mapping gate passes of 1224) had been seen;
no gate or threshold was altered.
