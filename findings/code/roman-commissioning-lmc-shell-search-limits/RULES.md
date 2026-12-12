# muse_snr — LMC large low-surface-brightness shells (program 1018) RULES

Frozen 2026-12-12T11:37Z, before any candidate list was produced.
Search agent folders only: code/muse_snr/, work/muse_snr/, skydex/muse_snr/.
Cap: 2 computing workers (raised from 1 by dated amendment 2026-12-12),
launch only while 1-min load <26 (re-checked per launch, keep 1 core free),
nice -n 19 ionice -c3, thread env vars =1 before numpy/scipy, <=~20 GB/process,
retained disk <30 GB (target <1 GB: one coadd at a time, deleted after binning).

## 1. Data used (inventory, from data/index/keys.tsv, 2026-12-12)

- Program 1018 (LMC crowded-field time series, F146 only in L3).
- L3 in keys.tsv: 85,775 *_coadd.asdf files, all filter f146, in 856 distinct
  visit-group tokens (v01003.../v01004.../v02001...), covering 262 distinct
  sky cells (082m68x<27..68>y<25..75>). No F087 L3 coadds exist for 1018
  (filter census of keys.tsv: f146 only).
- Each coadd ASDF (verified on one plumbing file, decoded and deleted, no
  candidate search on it): roman.data/err 5000x5000 float32, pixel scale
  0.055 arcsec, single member exposure per its _asn.json
  (e.g. r0101801003001001001_0001_wfi18_f146_cal.asdf), exposure time 66.4 s,
  TAN sky-cell WCS. So each L3 "coadd" here is one exposure resampled onto
  the sky cell; visit counts per source = 1 exposure unless a second,
  independent visit token is explicitly re-downloaded for verification.
- Per sky cell, exactly one coadd is used for the search: the file whose
  visit-group token is the median (sorted order) of all visit tokens that
  contain that cell in keys.tsv. Deterministic; avoids first-exposure edges;
  every one of the 262 cells is covered exactly once. The _asn.json member
  count and coadd_info.exposure_time are recorded per cell during processing;
  if a chosen asn has !=1 member that fact is recorded (expected: 1).
- Nominal cell area: 5000*0.055 = 275 arcsec side, 21.0 sq arcmin;
  262 cells gross = 1.53 sq deg before detector-coverage losses (measured
  per cell from finite pixels and recorded).

## 2. Primary shell-detection method (frozen, one primary)

Ring/annulus matched filter on masked, downsampled maps, per sky cell:

1. Load sci (nJy/pixel, 0.055 arcsec pixels) and err. Native mask:
   non-finite sci or err.
2. Bright-star mask (native): pixels with sci > 50 nJy/pixel, dilated by
   30 native pixels (1.65 arcsec). Recorded as extra invalid pixels.
3. Bin 20x20 native pixels (1.10 arcsec bins, 250x250 per cell): bin value =
   mean of valid native pixels; bin valid if >=180/400 native pixels valid
   and not bright-masked >=20%. Binned err = sqrt(sum(err^2))/n_valid.
   Bin median subtracted per cell; values winsorized to [-1, +20] nJy/pix
   (caps residual stellar peaks; shells sought are <<1 nJy/pix).
   Retained per cell: binned map + valid mask + centre RA/Dec + WCS corner
   transform parameters (small .npz files, ~65 MB total).
4. For each radius R in {12, 18, 27, 40, 60} arcsec:
   ring annulus [R-w/2, R+w/2], w = max(3, 0.30R) arcsec;
   background annulus [1.35R, 1.85R].
   Filtered map S = (masked convolution means) ring_mean - bg_mean,
   via FFT convolution of value*valid and valid with each annulus kernel.
   A centre is evaluated only if ring valid fraction >=0.85, bg valid
   fraction >=0.85, and centre is >=1.95R from every cell edge
   (the stated searched area is the union over cells of those centres;
   shells centred outside it are not searched — a stated limitation).
5. z = S / sigma_robust, sigma = 1.4826*MAD of S over evaluated centres
   for that (cell, R).
6. Peaks: local maxima of z (3x3) with z >= 10 AND S >= 0.020 nJy/pixel
   (6.6 nJy/arcsec^2; AB ~25.9 mag/arcsec^2 excess over local background).
   Non-maximum suppression within R/2, keeping the highest z.
   Both thresholds frozen here, before seeing any survivor list.

## 3. Controls (same code path, same thresholds)

C1 inverted map: -(map) after median subtraction (pre-winsorize sign flip,
   winsorize symmetrically) — primary null.
C2 block-shuffled map: shuffle 25x25-bin (27.5 arcsec) blocks within the
   cell with a fixed seed (destroys rings of radius >=12 arcsec while
   preserving the binned stellar-density distribution) — primary null.
C3 rotated 180 deg and C4 rolled by (+120,+170) bins with wrap —
   implementation/geometry sanity controls (expected to reproduce real
   counts modulo mask/edges; reported, not used as a null).
Real vs C1/C2 candidate counts reported per radius and in total at the
frozen threshold. No threshold tuning after seeing real counts; any
amendment is dated below with what had been seen.

Injections: synthetic Gaussian-annulus shells (radial sigma 0.15R,
amplitudes 0.02/0.05/0.10 nJy/pixel at the ring) injected into retained
binned maps of a fixed subset (every 13th cell, 21 cells), R in {18, 40},
20 trials per (cell,R,amplitude) at valid interior positions away from
cell edges; recovery = frozen-threshold peak within R/2 of injected centre.
Reported as efficiency vs amplitude/radius; injections are into the
already-binned maps (stated limitation, not native-pixel injections).

Positive controls: known LMC supernova remnants from SIMBAD (query path
validated on a must-return control, see §5) whose centres fall inside the
searched footprint; whether the frozen search recovers them is reported.
Known-object recovery is assessed after the blind candidate list exists.

## 4. Pixel-verification criteria (per candidate passing §2)

Re-download the search coadd (full resolution) and, where the same sky
position is covered by another visit token for that cell, one additional
independent-exposure coadd (median token != search token). Extract cutouts
via the cell WCS. Criteria, all measured on 1.10-arcsec-binned cutouts with
the bright-star mask applied, in 12 azimuthal sectors:
- ring mean (at fitted R, width 0.30R) exceeds interior mean (<0.7R) and
  exterior annulus mean ([1.35R,1.85R]) each by >=3 times the sector-to-sector
  scatter of the ring mean / sqrt(12);
- azimuthal completeness >=9/12 sectors with sector ring mean > sector
  background mean (background from the same sector's exterior annulus);
- radial profile peaks within a factor 1.5 of the filter radius;
- no single masked bright star / detector edge / cell edge accounts for the
  ring signal (checked by re-measuring with the bright-star mask dilated
  by a further 5 arcsec; signal must survive at >=70% amplitude).
Classification: known SNR / known nebula (PN, HII, cluster glow) /
new shell candidate (passes all above and no catalogue match, §5) /
artefact (bright-star halo, cluster glow, edge, stellar-density blob:
fails radial/azimuthal/mask-survival tests).

## 5. Catalogue checks (read-only, generic UA, dated)

- SIMBAD TAP (Harvard mirror https://simbad.harvard.edu/simbad/sim-tap/sync,
  which answered for this project before; CDS endpoint as fallback):
  cone radius max(R, 60 arcsec) per candidate, object types retained.
  Must-return control first: cone on N132D (RA 81.2567, Dec -69.6447,
  r=60 arcsec) must return rows before any empty result is trusted.
  Query date recorded per run.
- VizieR: known LMC SNR/PN lists used only if their TAP query passes its
  own must-return control; failures recorded as "not checked".
- Skydex index: code/skydex/build_index.py then match.py cones per
  candidate (and --program 1018 census quoted in entry if drafting).

## 6. Latent (persistence) test statement

Sources rest on single-exposure L3 coadds (multi-visit stacking is NOT
available per sky cell in this release; each token has 1 asn member).
The classic latent test (saturated star at same detector pixel in the
preceding exposure) targets point-like fake sources; a 12–60 arcsec ring
cannot be produced by latents of individual pixels. Nevertheless: any
candidate claimed as new must also be visible (same §4 ring tests, relaxed
to >=2.5 sigma ring excess) in the independent second-exposure cutout of
§4, which excludes single-exposure detector artefacts including latents.
If no second token covers a candidate, it is reported as single-exposure
only and not drafted as a discovery.

## 7. Draft / limits outcome

New shell candidates passing §2+§4+§5 (no known match): draft in
skydex/muse_snr/ with staging script (proven planted-file test, scratch
dry-run, offline validator, <=95 files and <4 MB enforced, default
three-name credit). Otherwise a scoped limits entry is drafted for the
coordinator to decide (stated area, radii, surface-brightness floor,
real vs control counts, injection efficiency, positive-control recovery).

## Amendments

- 2026-12-12 (user, via coordinator): computing-worker cap raised 1 -> 2.
  No threshold or method change. Nothing searched yet at amendment time.
