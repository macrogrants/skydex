# M13 crosstalk coefficient measurement (program 1055 F146 stare) - frozen rules

Date frozen: 2026-12-14, before any victim-position pixel flux is measured
for the analysis sample. The only data examined before freezing are the
program-1055 exposure table (data/index/exposures_1055.csv: pointings,
times, filters, exposure times) and the published program-1055 persistence
measurement rules (code/muse_m13persistence/RULES.md, read-only) for block
structure and the frozen aperture estimator. No victim flux, slope, or
per-pair count has been looked at.

## Novelty / dedup (checked 2026-12-14 before freezing)
- grep -ril crosstalk over code/muse_*, skydex/muse_*, skydex_repo/findings,
  README.md, progress.md, progress-muse.md finds only: (a) the
  transients2 candidate-specific vetting code
  (code/transients2/d1062_xtalk.py, d1062_shape.py) for two program-1062
  difference candidates - a yes/no contamination check on two objects, not
  a coefficient measurement; (b) a DESI laser-line FREEZE.md mentioning
  crosstalk in passing; (c) progress-muse.md Wave-30 launch line listing
  this m13crosstalk agent alongside per-field siblings for other programs
  (lmccrosstalk, kepcrosstalk, bulgecrosstalk, eclipticcrosstalk,
  1061crosstalk, 1007crosstalk, 1043crosstalk, commissioningcrosstalk),
  each restricted to its own program. No program-1055 crosstalk entry
  exists in the Skydex index (skydex_repo/findings names checked) and no
  code/muse_m13crosstalk folder existed before this one.
- This measurement is restricted to program 1055 (M13) F146 exposures only
  and re-measures no number from the transients2 vetting or from any
  sibling-field agent.

## Scope and sampled exposures (algorithm frozen here)
Program 1055 F146 exposures sorted by mjd_mid, split into oct block
(start < 2026-11-01) and nov block (start >= 2026-11-01) as in the
persistence measurement. Sampled exposures, by within-block index:
oct 1, 3, 5, 7 (the four opening-mosaic pointings, last exposure of each
pointing pair) and oct 200, nov 100, nov 300, nov 600 (stare). Eight
exposures, all 66.41 s, all 18 detectors each: 144 Level-2 detector
images. The mosaic exposures move the sky by about 205 arcsec between
pointings, which is the detector-vs-sky discrimination sample; the stare
exposures repeat the same aggressors for noise averaging. Exposure times
and filters are taken from data/index/exposures_1055.csv only.

## Geometry (frozen hypotheses, from the readout description in
## code/transients2/d1062_shape.py)
Science pixel (sx, sy); raw column rx = sx + 4 (four reference columns).
Readout segment c = floor(rx/128) (0..31), offset o = rx - 128*c.
Neighbouring outputs read in opposite directions.
- Intra-detector primary mapping: for victim segment v != c, same row
  (sy_v = sy): rx_v = 128*v + o if v and c have the same parity, else
  rx_v = 128*v + (127 - o); sx_v = rx_v - 4. (Float centroids are mapped
  with the same formulae.)
- Intra-detector alternate mapping (control family): the parity rule
  inverted (same-offset for opposite-parity segments, mirrored for
  same-parity). If the alternate family carries a signal the primary does
  not, that is reported as a parity diagnostic, not promoted.
- Inter-detector primary mapping: same science pixel (sx, sy) on each of
  the other 17 detectors of the same exposure.
- Inter-detector mirror families (diagnostics): (4087-sx, sy),
  (sx, 4087-sy), (4087-sx, 4087-sy) on the other 17 detectors.

## Aggressors (from the L4 catalogue of the same exposure/detector)
Finite x_psf/y_psf in [25, 4062] px, kron_flux > 0,
AB_kron = 31.4 - 2.5*log10(kron_flux) in bins [<15, 15-16, 16-17, 17-18],
no other catalogue source with kron > 1% of the target kron within 12 px
(isolation, as in the persistence rules). Per (exposure, detector,
AB bin) at most 3 aggressors, the three brightest by kron_flux
(deterministic; ties broken by x_psf). At most 12 per detector-exposure.
Recorded per aggressor: kron, psf, aper02/04 catalogue fluxes,
image_flags (saturated = bit 2), x_psf, y_psf, ra, dec, and angular
distance from the M13 reference position (250.42341, 36.46154 deg, the
target_ra/target_dec of the first 1055 exposure header).

## Victim positions and controls (all measured in the same exposure)
For every aggressor, on the relevant detector image(s):
- intra primary (31 segments), intra alternate (31), inter primary (17),
  inter mirrors (3 x 17);
- shifted sky controls for the intra-primary and inter-primary families:
  (+37, -29) px and (-29, +41) px from each victim centre;
- wrong-row control for intra primary: same victim x, y + 61 px
  (same segment, different row, hence read at a different time);
- controls are dropped when off-detector (centre outside [25, 4062] px
  in either axis); victims are dropped likewise. Intra victims within
  25 px of the aggressor centre are dropped (aggressor PSF overlap).
Recorded per victim position, from that exposure/detector catalogue:
nearest catalogue source distance (px), its aper04 flux, and the number
of catalogue sources within 16 px. Victim-clean = nearest source further
than 6 px. Symmetric-clean = victim-clean and both diagonal shifted
controls victim-clean. Cleanliness is a flag on every row, never a
post-hoc peak cut.

## Measurement (forced L2 pixel photometry, estimator copied from the
## frozen program-1055 persistence measurement)
Level-2 data+dq by HTTP range reads (own calio.py copy; nothing written
to disk). data * njy_per_pix = nJy/pixel. Primary flux: pixel-centre
aperture sum r = 1.818 px (aper02 equivalent); sky per pixel = clipped
mean of the 10-16 px annulus excluding pixels within 3 px of any
catalogue source centre (iterative 3-sigma clipping, as frozen in the
persistence measurement); error from the clipped annulus MAD. Secondary
r = 3.636 px recorded. The aggressor flux used as regressor is the same
aperture measurement on the aggressor stamp in the same image; rows
whose aggressor aperture is non-finite are excluded from fits and
counted. DQ-flagged aperture pixels (ndq > 0) are flagged on every row
and counted; victim rows with ndq > 0 are excluded from the primary
clean fits and reported in the all-rows fits.

## Estimators and detection gate (frozen before counting)
For a group of victim rows the coefficient is the slope b of an OLS fit
victim_flux02 = a + b * aggressor_flux02, with two rounds of 4-sigma
clipping (residuals), fitted on victim-clean, ndq = 0 rows. Standard
error: cluster bootstrap over aggressor instances (400 resamples,
seed 20261214; all rows of a resampled instance enter together).
Secondary estimator, reported alongside: median victim/aggressor flux
ratio for AB < 16 aggressors, minus the same median over the diagonal
shifted controls.
A group is called a crosstalk detection (nonzero coefficient) iff ALL:
(1) |b| > 3 x SE_boot; (2) the symmetric-clean subset slope has the same
sign and |b_sym| > 2 x SE_sym; (3) the pooled diagonal-control slope
satisfies |b_ctrl| <= |b|/2; (4) for intra families, the wrong-row
control slope satisfies |b_row| <= |b|/2. Groups failing any item are
reported as limits: |b| + 2 x SE_boot is the stated upper bound on
|coefficient| for that group. No coefficient is headlined from a group
whose clean and all-rows fits disagree in sign without stating so.
Reported groups: each family pooled (intra primary, intra alternate,
inter primary, inter mirrors x/mx/my/mxy); per ordered intra channel
pair (aggressor segment -> victim segment, 31 x 32 = 992 pairs pooled
over detectors/exposures, primary mapping); intra primary by relative
segment separation |v-c| = 1..31, by detector, by aggressor AB bin, by
block (mosaic oct 1/3/5/7 vs stare), by core radius (<120 arcsec vs
>=120 arcsec from the reference position), victim-clean vs not;
inter primary by ordered detector pair (306), by aggressor detector, by
victim detector, by AB bin, by core radius. Per-pair and per-detector
rows are tabulated with n, b, SE and gate outcome; with ~1000 pairs a
few 3-sigma rows are expected by chance and are labelled as such, not
promoted to detections (the pooled family gates are the headline).

## Planted recovery (standalone, before headline use)
Synthetic ghost stamps (real unsaturated-star stamps from a sampled
image, sky-subtracted, 21x21 px) scaled to known coefficients
+2e-4, -2e-4, +5e-5 are planted at primary victim positions of sampled
aggressors on pixels at least 25 px from any catalogue source, and
recovered with the identical aperture code and regression. The planted
proof is a standalone script run on its own sampled exposures. If the
+2e-4 recovered/planted slope ratio falls outside [0.7, 1.3], the entry
headlines limits only and says so.

## Machine, deliverables, credit
1 computing worker at a time; gates: wait while the 1-minute load is
>= 40 before starting a compute step, never start at >= 48 (checked in
run_gated.sh and inside the long scripts); nice -n 19 ionice -c 3 where
available; thread env vars = 1 before numpy/scipy import in every
script. Own folders only: code/muse_m13crosstalk/,
work/muse_m13crosstalk/, skydex/muse_m13crosstalk/. No git, no PR, no
publication by the agent. Draft entry credit exactly: discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex
Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the
public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made.

Amendment 2026-12-14 (figure mechanics only, after the fit, before the
entry): the stamp figure selection now requires a recorded aggressor
aperture flux over 1000 nJy (one of the six largest clean victim
apertures had a zero recorded aggressor aperture and crashed the title
formatting), and figure DPI is reduced so both PNGs are under the 150 KB
image limit. No sample, victim position, estimator, threshold, or fit
changes; the pooled and per-pair results are unchanged.
