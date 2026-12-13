# muse_eddington RULES — frozen 2026-12-12, BEFORE any injection

Topic: pixel-level injection completeness + Eddington (flux-boost) bias for the
deep-field F158 catalogues of programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC).

## Novelty gate (done before this file, 2026-12-12)
- Skydex drafts searched on kurn (`grep -ri eddington code/muse_* work/muse_*
  skydex/muse_*`): no hits. No existing Eddington-bias entry.
- `muse_faintcounts` (roman-commissioning-faint-galaxy-counts) did CATALOGUE-level
  injections only and states in its HANDOFF/entry: "Pixel-level injections: NOT
  done (catalogue-level only)". Its pixel work was spot-check stamps of real
  catalogue sources, not injections. This task is distinct: synthetic sources
  injected into real pixels, measured, with bias (not counts) as the product.
- `skydex/m13followups/.../image-level-injections` is program 1055 (M13)
  transient-event efficiency, a different field/question. `muse_binaries`
  injections calibrated a PSF-elongation search, not deep-field completeness.
  Verdict: NOVEL for 1049/1062/1084 F158. Proceed.

## Scope limitation (stated in the claim, plainly)
Full-frame blind detection rerun (rebuild SCA mosaics/coadds, run the Roman
source-detection + deblending + catalogue pipeline) is NOT done. This is a
stamp-level forced-measurement experiment: synthetic sources are injected into
real stamps at known positions and measured with (a) a Gaussian-template
amplitude fit at the true position and (b) a profile-class aperture flux.
"Recovery" therefore means forced-measurement recovery at a known position,
conditional on the stamp being real data; it does not include blind-detection
losses, deblending losses, or catalogue flag/photo-z cuts. A secondary
smoothed-peak-within-radius statistic is reported but is not the headline.

## Tiers (never pooled together)
- Tier L2 (literal detector pixels): per program, the first F158 exposure by
  sorted exposure id with quality OK in `data/index/exposures_<prog>.csv`
  (1049: 60.09 s; 1062: 306.76 s; 1084: 600.87 s — from the exposure index,
  read before freezing). Detectors wfi01..wfi06 of that exposure, `_cal.asdf`
  `data` array fetched by HTTP range (code/transients2/calio.py read_cal,
  copied logic: data*njy_per_pix = nJy/pixel, njy_per_pix =
  conversion_megajanskys * pixel_area * 1e15 from the file header).
- Tier L3 (deepest-visit coadd stamps, the images the deep catalogues were
  measured on): per program 8 family-L sky cells whose deepest-visit F158
  exptime is closest to that program's median deepest-visit exptime (ties by
  cell name; medians read from work/highz/cat/<prog>/meta_*.csv before
  freezing: 1049 ~170 s, 1062 ~613 s, 1084 ~942 s). Deepest visit = max
  exptime (tie: earliest visit string). L3 `data` fetched by range
  (code/highz/l3io.py logic). Per-image flux scale calibrated EMPIRICALLY
  before injections: for that visit's catalogue rows in
  work/highz/cat/<prog>/<cell>.parquet with psf_flux>=5000 nJy and
  nn_distance>2 arcsec, ratio = aper08_flux / (background-subtracted r=12 px
  aperture sum in data units); scale = median ratio after rejecting ratios
  >20% from the median; require >=3 calibrators else the image is skipped
  and recorded in the manifest. (Inventory test on one 1049 cell gave
  ~74 nJy per data unit for well-centred bright stars.)

## Stamp selection (per image, seed 20261212 + prog + tier)
- Stamp half-size 4.0 arcsec (L3: 73 px at 0.055"/px; L2: 36 px at 0.11"/px),
  square stamps from interior pixels only (margin half+5 px from edges;
  L3 also 100..4900 as in cellwcs convention).
- Random centres (numpy default_rng, seed above), minimum centre separation
  2*half-size px within an image, quota per image: L3 120, L2 150.
  Rejection (before any injection at that position): stamp finite fraction
  <0.80 or background-annulus finite fraction <0.80. Max 20x quota tries;
  shortfall recorded, not topped up by relaxing rules.
- Subpixel centre offset uniform(-0.5,0.5) px in each axis, drawn per
  injection from the same seeded rng stream after positions are accepted.

## Injection grid (AB mag, total flux; flux_nJy = 10**((31.4-mag)/2.5))
Profiles (Moffat beta=2.5, generated on the stamp pixel grid at the true
subpixel centre, renormalised to sum 1 over the stamp):
- point: FWHM 0.15 arcsec
- mid:   FWHM 0.40 arcsec
- large: FWHM 0.70 arcsec
Magnitude grids (step 0.5, 6 per profile; chosen from the pre-freeze exptime
inventory above so the grid brackets the expected threshold per tier/program):
- L2 1049: point 22.5-25.0, mid 22.0-24.5, large 21.5-24.0
- L2 1062: point 24.0-26.5, mid 23.5-26.0, large 23.0-25.5
- L2 1084: point 24.5-27.0, mid 24.0-26.5, large 23.5-26.0
- L3 1049: point 23.5-26.0, mid 23.0-25.5, large 22.5-25.0
- L3 1062: point 24.5-27.0, mid 24.0-26.5, large 23.5-26.0
- L3 1084: point 25.0-27.5, mid 24.5-27.0, large 24.0-26.5
Assignment: the 18 (profile,mag) combos per program/tier, shuffled with the
seeded rng, dealt cyclically to accepted positions (balanced counts).

## Measurement (identical code both tiers; pixel scale differs)
Work in nJy/pixel. Background = median of annulus 2.2-3.8 arcsec. Pixel noise
sigma = 1.4826*MAD of annulus pixels (after median). At the true centre:
1. Template fit: Gaussian template sigma=FWHM/2.355 of the profile class,
   unit sum, fitted pixels r <= max(2.5*FWHM, 0.5 arcsec); simultaneous
   [template, constant] least squares; flux = amplitude (nJy);
   sigma_flux = sigma_pix * sqrt(inv(A^T A)[0,0]); SNR = flux/sigma_flux.
   (Template is Gaussian, injection is Moffat: deliberate mismatch, so the
   bright-end bias is not zero by construction.)
2. Aperture: radii point 0.30", mid 0.60", large 1.00"; flux =
   (sum in aperture - bg*npix)/EE, EE = analytic Moffat(beta=2.5) enclosed
   fraction at that radius for the profile class. SNR_ap =
   flux / (sigma_pix*sqrt(npix)/EE).
3. Peak: stamp smoothed with Gaussian sigma = template sigma (min 0.7 px);
   peak SNR = max smoothed value within 0.25 arcsec of true centre divided
   by sigma_pix*sqrt(sum(kernel^2)) (kernel normalised to sum 1).

## Recovery definitions (frozen)
- Primary recovery: template SNR >= 5.
- Secondary: peak SNR >= 5 within 0.25 arcsec (matching radius frozen at
  0.25 arcsec).
- Clean subset (secondary): positions whose zero-injection control template
  SNR < 3 for that profile template. Recovery reported for all positions
  (headline) and for the clean subset.

## Bias estimators (frozen)
Per (tier, prog, profile, mag_true): n_inj, n_rec (primary), recovery fraction
and binomial error; among primary-recovered: median and mean of
delta_mag = m_obs(template) - m_true (m_obs undefined/NaN if flux<=0),
median flux ratio obs/true, 16-84th percentile of delta_mag.
Also, unconditional: median delta_mag over ALL injected with flux>0
(selection-free contrast). Also binned by OBSERVED mag (template, recovered
only): median (m_obs - m_true) per observed-mag bin — the classic Eddington
view near threshold. Aperture-flux bias reported alongside template bias in
the tables (same estimators, aperture flux).

## Controls (frozen)
Every accepted position is measured UNINJECTED first (control): template flux
and SNR for all three profile templates + apertures. Reported: per
(tier,prog,profile) control false-detection rate at SNR>=5 (template and
peak), median control flux (nJy), and the clean-subset counts above.
No position is excluded from the headline recovery denominator because of its
control value (only the pre-injection finite-fraction rule above excludes).

## Outputs and claim discipline
- results/inj_<tier>_<prog>.csv (one row per injection, control columns
  included), results/summary_recovery.csv, results/summary_bias.csv,
  results/summary_control.csv, manifest with image ids/exptimes/scales.
- Figures: recovery vs mag_true; bias (recovered median delta_mag and
  unconditional median) vs mag_true; observed-mag bias for point profile.
- The entry claim must state the stamp-level forced-measurement scope and
  that blind full-frame detection was not rerun. No object is claimed new.
- Amendments: dated notes appended below before any affected reruns.

Pre-freeze inventory (not injections): load/disk checks; exposure-index and
meta exptime medians; one L2 header+data range fetch (1049 wfi01 F158,
60.09 s, njy conversion from header); one L3 header+data range fetch and
bright-star aperture scale test (1049 cell 149p03x26y37 visit
01001001002001). No synthetic source was injected and no recovery/bias
statistic was computed before this file.

## Amendment A1 — 2026-12-12, BEFORE rerun (bug fix, no rule change of intent)
First chain (v1) completed but was discarded: diagnosis on the v1 outputs
showed the flat-vs-magnitude recovery in L3 1062 was caused by non-finite
pixels inside the template-fit window poisoning the least-squares fit
(templ_snr NaN in 341/941 L3-1062 rows; 1-4% in other tier/programs).
Fix in 01_inject.py measure(): fit only finite pixels (require >=10), and
count only finite pixels in the aperture noise. This implements the frozen
measurement as intended; grids, profiles, seeds, recovery and bias
definitions are unchanged. All tiers rerun; v1 CSVs preserved under
work/muse_eddington/v1_bug/ and excluded from summaries. No v1 recovery or
bias number is used anywhere.

## Amendment A2 — 2026-12-12, BEFORE entry generation (presentation of frozen estimators)
The clean rerun shows (a) the Gaussian-template flux carries a constant
bright-end offset of about +0.41 mag for the Moffat injections (flux ratio
~0.68-0.69 at recovery>=0.95) while the aperture flux offset is ~0.00 mag,
and (b) several deep-tier point-profile grids do not bracket 50% recovery.
Amendment: headline bias numbers are quoted for the aperture estimator and
for the template estimator relative to its bright-end offset; crossing
magnitudes are interpolated and unbracketed grids are stated as not
bracketed (no extrapolation). The observed-magnitude summary table gains
aperture-estimator rows (same frozen estimator, same injection CSVs) and
the observed-magnitude figure uses the aperture estimator. No injection,
threshold, grid or seed changes; 02_summary.py and 03_make_entry.py
regenerated from the same inj_*.csv files.
