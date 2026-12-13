# muse_skyslope — frozen rules, dated 2026-12-13 (written before the analysis sample was measured)

## Novelty gate (done first, 2026-12-13, before this file)
- Searched skydex_repo/findings/*.md, README.md, progress-muse.md and all
  code/muse_* folders for a dedicated sky gradient/slope entry
  (sky.*gradient, sky.*slope, background.*gradient, skyslope, plane gradient).
- Result: NO dedicated gradient/slope entry exists. The only hit is
  roman-commissioning-sky-background-levels (PR921, muse_skybg), whose primary
  claim is scalar sky LEVEL per program/filter/detector. That entry also
  reports, as one secondary row, a 128-pixel block-median plane-gradient
  magnitude (median 40.44 nJy/arcsec^2 per unit u/v, checkerboard scale 2.06)
  on 330 detector-exposures (first OK exposure on earliest date, all 18 dets;
  first OK on latest date, 6-det subset). It does not report slope DIRECTION
  distributions, per-exposure direction coherence across the 18 detectors,
  per-detector slope repeatability, rotated/flipped/shuffled nulls, or
  bright-mask sensitivity. THIS measurement is scoped to exactly those
  quantities, on DIFFERENT exposures (see Sample). PR921 level/gradient
  medians are NOT re-claimed; they are used only as an on-disk comparison
  set and as estimator justification.
- Caveat recorded plainly: because PR921 already contains a gradient
  magnitude, the coordinator may judge a focused direction/coherence
  follow-up a duplicate; that judgement is theirs. No stronger novelty
  is asserted here.
- Wave-14 "skyslope" in progress-muse.md left no code/work/skydex folders
  and no entry on disk.

## Sample (frozen algorithm, from data/index/exposures_<prog>.csv only)
- Programs 1049, 1062, 1084 only (the PR921 deep fields). 1018 excluded
  (crowded LMC; PR921 showed the primary mask leaves ~0 usable pixels).
- Per program and per imaging filter present (PRISM in 1084 excluded and
  stated): the SECOND exposure in start order with quality OK on the
  EARLIEST date for that filter. (PR921 used the FIRST such exposure.)
- Detectors: all 18 (wfi01..wfi18) for every selected exposure.
- Expected: filters 1049:2, 1062:6, 1084:5 = 13 exposures x 18 = 234
  detector-exposures. The manifest script lists exactly what is selected;
  deviations are reported, not patched.

## Estimator choice and justification from on-disk data (frozen)
Chosen: robust plane fit to 128-pixel BLOCK MEDIANS of masked sky pixels,
per detector-exposure — the same estimator as PR921 (its frozen RULES and
code/muse_skybg/02_measure.py, and its frames.csv slopes on disk).
Justification:
1. Comparability: identical block size, u/v definition and units to PR921,
   so any difference in direction/coherence results is sample/analysis,
   not an estimator change.
2. Robustness/cost: a pixel-level plane fit to ~14M usable pixels/frame is
   dominated by masked-source residuals and cosmic rays; block medians
   (32x32 blocks) are robust to the few-percent unmasked compact pixels and
   reduce each frame to <=1024 values, which also makes the nulls below
   computable from stored block grids without re-reading pixels.
Rejected: catalogue-based empty-aperture / aper_bkg grid. PR921 Amendment 3
showed aper_bkg_flux is a POST-subtraction residual on the L4 subtracted
image (median -5.246 nJy/arcsec^2), not the sky level; a slope fitted to it
would measure catalogue background-subtraction leftovers, not detector sky.
L4 catalogues are therefore used ONLY for masking (below), as in PR921.

## Measurement (frozen, per detector-exposure)
- Product: L2 _cal.asdf range-read (data, dq, dq2 blocks only; no frame
  retained), L4 _cat.parquet read in memory for masking.
- Usable pixel: finite data, dq==0 and dq2==0, outside every catalogue mask:
  magnitude-dependent disc at (x_psf, y_psf) (0-indexed) UNION expanded
  bounding box (bbox +/-2 px), radii by AB mag as frozen in PR921
  (m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec;
  1 arcsec = 1/0.1092 px). Two symmetric 5-sigma robust clipping passes.
- Blocks: 128 px edges (0,128,...,4088). Block value = median of clipped
  usable pixels, kept if >=50% of block pixels usable and >=1000 px.
- Plane: OLS equal weights, block_median = a + bx*u + by*v,
  u=(x_c-2043.5)/2043.5, v=(y_c-2043.5)/2043.5 (u,v in [-1,1]).
  Report a, bx, by in nJy/arcsec^2 per unit u/v (centre-to-edge; cal units
  converted with SB = 1e15/206264.806^2, as validated in PR921), gradient
  magnitude sqrt(bx^2+by^2), PA = atan2(by,bx) in pixel coordinates.
  Block grids (primary and bright-expanded, below) are stored per frame.
- Bright-mask sensitivity variant (systematic, frozen): the same block
  grid recomputed in the same in-memory frame with disc radii x2 for
  sources with AB mag < 19 (all else identical). Slope difference
  primary-vs-bright is reported per frame. This bounds bright-star halo /
  masking-radius leakage into the plane.
- Frame quality: BADQ if usable fraction (pre-clip) < 0.20 or kept blocks
  < 100; BADQ frames listed, excluded from aggregates. No frame excluded
  because of its slope.

## Systematics addressed (frozen)
- Persistence (latent images): latents from a saturated star in a preceding
  exposure occupy a few pixels at a dither-shifted position; 128-px block
  MEDIANS over >=1000 usable px are insensitive to sparse latents, and the
  bright-expanded mask above further removes bright-star neighbourhoods.
  No source candidate is claimed, so the single-date latent test for source
  claims does not apply; the bright-mask sensitivity is the reported bound.
  A direct preceding-exposure pixel pairing is NOT claimed (not checked).
- Bright-star masking: magnitude discs + bounding boxes (above), plus the
  x2-radius bright variant as a sensitivity control.
- Stray light / large-scale structure: NOT attributed. A coherent plane
  across a detector is reported as an instrument/product measurement only;
  no earthshine/zodiacal/stray-light cause is asserted. Direction coherence
  (below) is reported in detector/pixel coordinates only.

## Controls / nulls (frozen, computed from stored block grids)
1. Checkerboard split: plane fit on even vs odd blocks ((ix+iy)%2); slope
   differences per frame (noise scale, as PR921).
2. Block-value shuffle null: per frame, permute block values among kept
   blocks 200 times (seed 20261213, fixed RNG), refit; shuffled magnitude
   distribution vs real magnitude (spatial-structure null).
3. Rotated/flipped sanity: flip block grid in x (bx -> -bx), in y
   (by -> -by), and 180-degree rotate; fitted slopes must transform
   accordingly (sign/PA sanity, magnitude invariant). Reported as an
   arithmetic check, not as a significance null.
4. Time/detector shuffle for coherence: per exposure, coherence
   R_exp = |mean slope vector over 18 dets| / mean(slope magnitude over
   18 dets) (1 = all dets share one slope vector). Null: permute slope
   vectors among detectors across exposures of the same program/filter
   (time-shuffled pairing), 1000 permutations (seed 20261213); compare
   real R_exp distribution. Per-detector coherence R_det (same statistic
   over exposures of a program/filter for one detector) is reported
   descriptively with the same shuffle logic.
5. On-disk repeatability: match each new second-exposure frame to the
   PR921 first-exposure frame (same program/filter/detector, earliest
   date) in work/muse_skybg/frames.csv (read-only; not re-measured here);
   report bx/by correlation and median vector difference. This is a
   same-date repeatability check, labelled as using PR921 products.

## Reporting (frozen scope)
Gradient amplitude and PA distributions overall and per program/filter/
detector/exposure; R_exp and R_det vs shuffle nulls; checkerboard,
block-shuffle, flipped, bright-mask and PR921-repeatability numbers.
Instrument measurement only; no astrophysical claim, no source candidate,
no cause attributed for any slope.

## Machine discipline
1 worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in
shell and at top of every script before numpy import; launch a worker only
while 1-min load < 27, launch nothing at >= 32; <=20 GB per process;
range reads only, no frames retained; retained footprint reported with du.

## Deliverables
Scripts in code/muse_skyslope/ with run_all.sh; outputs in
work/muse_skyslope/; HANDOFF.md kept current there; draft entry in
skydex/muse_skyslope/ staged to <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image, with planted-file test and offline validator exit 0;
viewer figure viewed before reporting.
Credit (exact): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
