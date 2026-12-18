# Program 1043 detector-to-detector crosstalk measurement — frozen rules

Date frozen: 2026-12-14, before any program-1043 victim-detector pixel flux,
crosstalk coefficient, or ghost-position measurement is computed for this
analysis. The only program-1043 data examined before freezing are exposure
metadata (pointing centres, times, filters) in the read-only sibling
inventory `work/muse_1043persistence/inventory.csv` (191 F062/F158 exposures,
2026-09-20 to 2026-12-06). The crosstalk geometry tested here is taken from
the project code for the program-1062 candidates D1062_017/018
(`code/transients2/d1062_xtalk.py`, mirror positions 4087-x / 4087-y, and
`code/transients2/d1062_shape.py`, readout geometry) and from the sibling
unfinished template `code/muse_1007crosstalk/RULES.md` (program 1007, no
measurements yet); no 1043 victim flux from those scripts exists.

## Novelty / dedup (checked 2026-12-14 before freezing)
- `grep -ri crosstalk` over code/, work/, skydex/ (this checkout and kurn):
  only the program-1062 candidate tests above and the unfinished
  `muse_1007crosstalk` template folder (empty work folder, no entry). No
  crosstalk coefficient measurement, per-detector-pair table, or 1043
  crosstalk entry exists.
- Sibling 1043 agents on disk (alert4, brightflux, colvar213, deepvar, ebls,
  persistence, skyflat): none measures crosstalk. Persistence/latents
  (`muse_1043persistence`, same detector, later exposure) are a different
  mechanism and are not pooled or re-measured here; crosstalk is
  simultaneous electrical coupling between detectors in the same exposure.
- Published Skydex findings for program 1043 (index at staging): no
  crosstalk-coefficient entry in any program.

## Question (frozen)
In a single Roman WFI exposure all 18 detectors are read out together. A
bright source on a source detector S may leave an electrical ghost at the
corresponding readout position on another detector V, with flux
approximately c(S->V) times the source flux. This measurement estimates
c(S->V) for all 18x17 = 306 ordered detector pairs in program 1043, from
forced Level-2 pixel photometry at the four candidate readout mappings
(same, x-mirrored, y-mirrored, both-mirrored), against shifted-pixel
controls on the victim detector. It is a measurement/limits entry: no new
source is claimed under any outcome, and no detector-pair correction is
recommended unless it passes the frozen gate below.

## Sample (frozen algorithm, from the read-only inventory only)
- Program 1043 main pointing only (sibling inventory rows with median
  catalogue RA in [294.0, 294.8] deg and Dec in [46.0, 46.9] deg; the one
  stray-tile exposure near RA 270 is excluded).
- Filters f062 and f158 only (the filters of the sibling compact cache;
  stated limitation). Epochs are the sibling blocks E1 (date <= 2026-10-08),
  E2 (2026-10-14..2026-11-06), E3 (date >= 2026-11-11).
- Per (epoch, filter): exposures sorted by mid-time; take sorted indices
  0 and len//2. Expected: 12 exposures (3 epochs x 2 filters x 2), all 18
  detectors, 216 detector-exposures. Deviations are reported, not patched.

## Source targets (from the L4 catalogue of the source detector-exposure)
Per sampled detector-exposure, from catalogue columns x_psf, y_psf,
kron_flux, psf_flux, aper02_flux, aper04_flux, aper04_flux_err,
image_flags, ra_psf, dec_psf:
- bright (primary): finite x_psf/y_psf in [80, 4008] px, kron_flux > 0,
  AB_kron = 31.4 - 2.5*log10(kron_flux) < 16.0; no other catalogue source
  with kron_flux > 1% of the target within 12 px on the source detector;
  at most 6 per (exposure, detector), the 6 brightest by kron_flux.
- mid control: AB_kron in [17, 18), same geometry/isolation; at most 2 per
  (exposure, detector), seeded shuffle seed 20261214.
- faint control: AB_kron in [19, 20), same geometry/isolation; at most 2
  per (exposure, detector), seeded shuffle seed 20261214.
Saturation flag: catalogue image_flags bit 2 (saturated), as in PR920.

## Measurement (forced L2 pixel photometry, per target)
L2 *_cal.asdf data+dq read by HTTP range requests (own calio.py copy;
nothing written to disk for images). data * njy_per_pix = nJy per pixel.
Aperture flux: pixel-centre aperture sums at r = 1.818 px (primary,
aper02-equivalent) and r = 3.636 px (secondary), sky per pixel =
iteratively 3-sigma-clipped MEAN of the 10-16 px annulus excluding pixels
within 3 px of any victim-detector catalogue source centre; error from
the clipped-annulus MAD propagated through the aperture.
Measured at every target:
- source aperture fluxes on S (centre only);
- for each victim V != S and each mapping m in {same (x,y),
  xmirror (4087-x,y), ymirror (x,4087-y), both (4087-x,4087-y)}: victim
  aperture fluxes at the mapped position and at shifted controls
  (+37,-29) px and (-29,+41) px relative to the mapped centre, provided
  the mapped centre is in [64,4024] px and both shifted controls are in
  [24,4064] px (else the row is skipped and counted in the log);
- victim catalogue contamination covariates: nearest victim-catalogue
  source distance and aper04_flux at the centre and at each shifted
  control, and DQ counts in each aperture.
A row is clean for the primary fit iff: no DQ flag (dq != 0) inside the
r = 1.818 px aperture at centre, shiftA, or shiftB on the victim, and the
victim centre is not contaminated (no victim-catalogue source within
2.5 px of the centre with aper04_flux > 0.005 * source kron_flux and
aper04_flux > 10 * its error). A row is symmetric-clean iff additionally
no victim-catalogue source lies within 3 px of centre, shiftA, or shiftB.

## Estimator and frozen gate (per detector pair and mapping)
Primary excess per row: E = victim_flux02 - mean(shiftA02, shiftB02);
ratio R = E / source_flux02 (rows with source_flux02 > 0 only).
Per (source, victim, mapping) group over the pooled bright sample:
- n_clean, diff-of-medians DOM = median(victim02) - median(shift-mean02),
  paired-diff median = median(E), coeff = median(R), each with a seeded
  bootstrap standard error (400 resamples, seed 20261214) over targets;
  the symmetric-clean DOM is also computed.
- A (pair, mapping) pooled coefficient is a crosstalk DETECTION iff ALL
  hold: n_clean >= 20; DOM > 0; paired-diff median > 0; coeff > 0;
  DOM > 3 x bootstrap SE(DOM); coeff > 2 x bootstrap SE(coeff);
  symmetric-clean DOM > 0; AND the pooling rule below allows pooling.
  306 pairs x 4 mappings = 1224 tests; the 3-sigma DOM arm gives an
  expected false-positive count below about 2 under the null, and the
  observed count is reported against that expectation with no post-hoc
  threshold change. Everything failing any arm is a bracketed limit
  (coeff and DOM tabulated with errors), not a detection.
- Per-epoch stability (frozen pooling rule): per (pair, mapping, epoch)
  the identical estimator is computed. Pooling across epochs is allowed
  for a (pair, mapping) iff all three epoch DOMs are > 0, no epoch DOM is
  below -2 x its bootstrap SE, and the chi-square of the three epoch
  coeff values about their inverse-variance mean (bootstrap SEs) has
  p > 0.01. A pooled coefficient failing the pooling rule is tabled as
  "unstable pooled" and is never headlined; the per-epoch values are
  headlined instead. Pooled-by-mapping and other pooled summaries state
  what fraction of their contributing (pair, mapping) groups pass the
  pooling rule.
- Per-epoch detection: identical gate with n_clean >= 12 in that epoch.
- Per-filter, per-(saturation x AB-bin) and pooled-by-mapping coefficients
  use the identical estimator and are reported with the identical gate
  (n >= 20 arm included for pooled groups); splits are descriptive unless
  they pass it. No per-pair coefficient is headlined from a split whose
  clean and symmetric-clean DOMs disagree in sign without stating so.
- Secondary (tabulated only): r = 3.636 px coefficients by the same
  estimator; a through-origin least-squares slope of E vs source_flux02
  per pooled-by-mapping group with bootstrap error.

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
- Planted recovery (standalone script, before headline use): a real
  bright-star stamp from a source image, scaled by known coefficients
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
import in every script. Own folders only: code/muse_1043crosstalk/,
work/muse_1043crosstalk/, skydex/muse_1043crosstalk/. No git, no PR, no
publication by the agent. Retained footprint <= 2 GB; no cal images
retained.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made. None at
freeze time.
Amendment 2026-12-14 (select-summary mechanics; after 02_select.py had
written targets.csv and cats.csv.gz but before any pixel measurement): the
summary lines used T.sample (the DataFrame method) instead of the sample
column, raising KeyError after both output files were written. Fixed to
bracket access and select rerun cleanly from the public catalogues; no
sample, cap, threshold or measurement changed.
Amendment 2026-12-14 (planted-test mechanics; after the first planted run
returned FAIL with median ratio 0.642 at coefficient 2e-4, and before any
victim coefficient was examined — the measure step had completed 1 of 216
images and no victim flux had been inspected): the first planted run
placed stamps at integer pixels while the expected flux was measured at
the source star's fractional centre, so the test compared two different
aperture geometries. The stamp is now planted at the star's fractional
offset, with all PASS thresholds unchanged. Both runs are preserved in
planted_summary.txt; the first run's FAIL is reported in the entry
alongside the corrected run, and detection language is used only if the
corrected run passes and the statement of both runs is kept.
