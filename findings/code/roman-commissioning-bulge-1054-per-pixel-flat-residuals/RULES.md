# muse_bulgeflatpix -- per-pixel flat-field gain (residual) measurement, bulge program 1054 -- FROZEN RULES

Frozen 2026-12-14 (kurn clock date), BEFORE any per-pixel flat statistic
was computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail (kurn copies);
read muse_bulgeskyflat RULES.md/HANDOFF.md and 02_measure.py in full
(the 1054 skyflat sample, grids, frames and crowded masking adopted
read-only below); inventoried that sample (32 exposures, 576
detector-exposures, 8 filters x 4 exposures, frames status OK, usable
fractions min 0.197 median 0.678 as already reported by that search);
swept the Skydex findings listing (1009 findings) and code/muse_* names
for flat observables. No 1054 per-pixel value, stack, covariance or
gain statistic has been computed or viewed for this search.

## Novelty gate (checked first, 2026-12-14) -- PASS, duplicate stop NOT triggered
- muse_bulgeskyflat (1054, THIS field): post-plane residual PATTERNS at
  128-px-block / arcminute scale per (filter,detector), block medians
  over >=1000 px. Native per-pixel gains are averaged away by
  construction; no pixel-to-pixel statistic. Quoted here as the
  large-scale prior and as the source of the reused sample/grids/planes,
  NOT re-measured as a headline.
- muse_bulgegain (1054, THIS field): per-amplifier segment LEVEL STEPS
  across 31 channel boundaries from those block grids. Segment scale,
  not per-pixel gains.
- muse_skyflat (PR1428, deep fields 1049/1062/1084): same block/arcmin
  pattern observable as bulgeskyflat, disjoint programs.
- muse_starflat (PR1076, deep fields 1049/1062/1084): multiplicative
  point-source sensitivity S(detector, coarse position bin) from L4
  catalogue fluxes of repeat stars; explicitly catalogue level, never
  native pixels, never 1054. Distinct observable and sample.
- muse_bulgehotpixels (1054): static sharp-defect census (hot/dead
  pixel counts above empirical thresholds). Counts of defective pixels,
  not the RMS/covariance of the per-pixel gain distribution; extreme
  defective pixels are clipped out of the present estimator (stated
  limit) exactly because they are that other census observable.
- muse_bulgereadnoise / readnoise family: noise sigma and lag-1
  covariance bands, not gains. muse_bulgecrosstalk: channel coupling
  coefficients, not gains. muse_skybg/skyslope/diffusebg: scalar/plane/
  fluctuation-power terms removed here per frame, not per-pixel gains.
- Skydex findings (1009): no file name for a per-pixel flat / pixel
  gain measurement in 1054 or elsewhere; targeted greps found only the
  block-scale skyflat and segment-step entries above. This is a
  non-positional instrument measurement, so no cone search applies;
  the index was NOT rebuilt (read-only sweep recorded here).
Minimal overlap with the siblings is the crowded-masking/sample
machinery (adopted read-only, credited); the observable (native-pixel
split-half covariance) is disjoint. If the coordinator judges this
duplicative, the STOP rule applies.

## Question (frozen)
L2 _cal products are already pipeline flat-corrected with a reference
flat the public files do not carry as a separable array in this
measurement, so the absolute QE flat cannot be recovered here. What
CAN be measured, and is the frozen question: after masking sources in
L2 exposures of program 1054 (Galactic bulge, crowded field) and
removing each detector-exposure scalar level and plane (the
sky-background-level and sky-slope terms, planes refitted from the
reused muse_bulgeskyflat block grids), is there a reproducible
PER-PIXEL (native 4088x4088 pixel) multiplicative gain-deviation
pattern per (filter,detector) in the DETECTOR frame -- i.e. does the
same pixel sit systematically high/low, fractionally, across
exposures taken at different pointings/subfields? Passing groups are
residual per-pixel gain-deviation MEASUREMENTS (candidate residual
flat systematics in the L2 cal products as traced by masked sky
background); no astrophysical source, diffuse-background claim,
absolute-QE claim, or cause is claimed under any outcome. No object
is claimed; the UNKNOWN-OBJECTS table is expected empty and the
headline is the per-(filter,detector) verdict table.

Stated discrimination limits (frozen text, carried into the entry):
(i) 1054 roll angles span only ~1.9 deg, so detector-vs-sky separation
rests mainly on the pointing/subfield changes between exposures;
a sky-fixed pixel-scale pattern would need to repeat at the same
detector pixels across subfields separated by degrees to mimic a
flat, which the split-half/shift controls test but rotation cannot
fully exclude at <=2 deg roll. (ii) Crowding: catalogue bbox masking
leaves PSF wings of the dense faint-star population partially
unmasked by design (disc masking saturates coverage at 1054
densities, muse_bulgeskyflat Amendment C1); wing leakage is bounded
by the bright-dilation variant and per-frame clipping, and a pattern
driven by wings should shrink under dilation. (iii) The estimator
clips extreme per-frame outliers, so persistently extreme defective
pixels (the hotpixels census observable) are excluded from the gain
RMS; the measurement is the distribution of ordinary pixels.

## Sample (frozen; reuse read-only, no new selection)
- The muse_bulgeskyflat frozen sample exactly: work/muse_bulgeskyflat/
  sample.csv (32 exposures, 4 per filter x 8 filters F062/F087/F106/
  F129/F146/F158/F184/F213, round-robin by date, first OK exposure per
  filter-date dropped -- which also avoids the known trailed first
  exposures of 2026-09-15/16) and work/muse_bulgeskyflat/frames_new.csv
  (576 detector-exposures, all status OK, 0 BADQ) plus grids/*.npz
  (G, Gb 32x32 block grids used ONLY to refit each frame plane with
  their plane_from_grid code). Read-only; nothing under
  work/muse_bulgeskyflat is written by this search.
- New L2 _cal.asdf range reads (data, dq, dq2) and L4 _cat.parquet
  fetches per detector-exposure, in memory only, nothing retained.
- Frame quality (mechanical, pilot-verified before the run): a frame
  is BADQ and excluded from its half if the refitted plane intercept
  a is non-finite or <=0, the grid file/frame row is missing, or a
  read fails after the helper retries. No frame is excluded because
  of its residual values.

## Per-frame estimator (frozen)
- Pixel value V = data * SB, SB = 1e15/206264.806^2 (muse_skyflat M1
  convention; per-frame scalar cancels in the fractional residual).
- Plane per frame: OLS plane a + bx*u + by*v refitted from the stored
  32x32 block grid G (and from Gb for the bright variant), their
  plane_from_grid verbatim (block-centre u,v in [-1,1]). Per-pixel
  fractional residual f = (V - (a + bx*u_xy + by*v_xy)) / a with
  u_xy = (x - 2043.5)/2043.5 per column, v_xy likewise per row.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask. PRIMARY mask (muse_bulgeskyflat Amendment C1, identical
  geometry): UNION of all L4 source bboxes expanded by 2 px, no
  magnitude discs. BRIGHT variant: primary UNION bboxes of mag<19
  sources (mag from psf_flux, AB = 31.4 - 2.5log10(flux)) expanded by
  8 px/side (their Amendment C1b). Mask stamping is implemented with
  a 2D difference array (vectorised union of the same rectangles);
  equivalence with the rectangle-stamp union is a frozen pilot gate
  (00_pilot.py must reproduce the stamp-union usable count exactly on
  its pilot frame before the main run starts).
- Clipping (frozen): on primary-usable pixels, TWO symmetric 5-sigma
  robust passes on f (median +/- 5*1.4826*MAD, recomputed per pass;
  med/MAD estimated from the deterministic every-7th usable pixel in
  raster order -- a mechanics subsample of ~1.5M values, threshold
  applied to every pixel). The resulting clip applies to both
  variants (bright = primary-usable AND clip AND outside bright mask).
- Coverage counts retained per frame (usable fractions primary/bright,
  clipped counts) and reported in aggregate.

## Stacking and per-(filter,detector) statistics (frozen)
- Group = (filter, detector), its 4 sample exposures sorted by start.
  Split halves: early = exposures 1-2, late = exposures 3-4
  (chronological). Per half and variant, the per-pixel MEAN of f over
  the half exposures where the pixel is usable; a half-mean pixel is
  valid iff usable in BOTH exposures of the half (count==2). Full mean
  = mean of the two half-means, valid iff valid in both halves.
  Accumulators are per group in memory only (float32 sums + counts);
  no frame retained.
- Common-valid set C (primary): pixels valid in both halves.
  A = early half-mean, B = late half-mean over C.
  covAB = mean((A-meanA)(B-meanB)); stdA, stdB likewise;
  r_split = covAB/(stdA*stdB); covRMS = sqrt(max(covAB,0)) -- the
  headline per-pixel gain amplitude (fractional; x1e3 reported).
  covAB is unbiased for the shared (detector-fixed) variance because
  per-exposure noise and the different-subfield sky content are
  independent between halves; raw RMS(A), RMS(B), RMS(full mean) and
  RMS(A-B) are reported alongside so the noise floor is visible.
- Bright variant: identical, giving covRMS_b, r_split_b on its own
  common set Cb, and r_brightcorr = Pearson(full-primary, full-bright)
  over pixels valid in both full maps, stride-2 subsampled.
- Shift/shuffle nulls C1 (frozen): 3 circular shifts of B by
  (+13,+29), (-41,+17), (+101,-53) px (rows,cols) and 2 seeded
  permutations of B values over C (seed 20261214 + 1000*group_index +
  realisation), cov recomputed identically (means recomputed);
  A_sh_i = sqrt(max(cov_i,0)). The operative null amplitude is
  max(A_sh_i) over the 5 controls (robust to the smooth-residual
  effective-sample-size inflation that a naive pixel-count SE ignores).
- Rotation control C4: r_rot = Pearson(full-primary, 180-deg-rotated
  full-primary) over pixels valid in both, stride-2. Descriptive flag.
- Cross-detector C2 / cross-filter C3: from stride-4 subsampled full
  primary maps saved per group during measurement (in-memory npz
  intermediates, deleted after analysis): r_xdet = median Pearson vs
  the other 17 detectors of the same filter over pixels finite in
  both; r_xfilt = median Pearson vs the same detector in the other
  7 filters. Descriptive (flags below), not gated.
- Row/column profiles (descriptive): RMS of the per-row and per-column
  MEAN profiles (values clipped at +/-0.5) of the stride-4 full map;
  separates any residual row/column organisation from pixel scatter.
- Target group for figures/planting: (F146, wfi07) if measurable, else
  first measurable in sorted (filter,detector) order. Its full-res
  full-primary map is saved during measurement (one file).

## Controls and planted tests (frozen, all computed and reported)
- C1 shift/shuffle nulls (above), per group; false-positive rate of
  gates 1+2 on the 5x144 control realisations reported in aggregate.
- C2 bright dilation variant (gate 3 below; no separate pass count).
- C5 median-stack pixel verification: for each group passing all
  gates (cap 20 in sorted order; excess reported unverified), fresh
  range reads of its 4 frames, per-pixel MEDIAN of f over usable
  frames (valid iff >=3 of 4 usable), PASS iff corr vs the frozen
  full-primary mean map >= 0.5 over common-valid stride-2 pixels.
  Groups failing are reported FAIL and excluded from the verified
  headline count. (The halves are already independent exposures; this
  is a second, robust-estimator check, not a re-averaging.)
- Planted recovery (frozen): per-pixel gain pattern P ~ Normal(0, 0.02)
  per pixel (seed 20261214, clipped to +/-0.1), added to f of ALL 4
  frames of the target group (identical masks/clipping path: plant is
  added after masking, before accumulation, in a dedicated rerun of
  that group only). Differential map D = planted full mean - real
  full mean over the common-valid set. PASS iff corr(D, P) >= 0.9 AND
  RMS(D)/RMS(P over common) in [0.5, 2.0]. Null plant P=0 reported
  (differential identically 0 by construction; operative null is C1).
  Planted failure voids any reproducible-pattern claim.
- Latent/persistence: no single-exposure feature is claimed (the
  quantity is a 4-exposure, 2-half covariance); sparse latents are
  bounded by the f-clip and the bright variant. A direct
  preceding-exposure pairing is NOT run (NOT CHECKED, reason:
  aggregate covariance measurement; crowded bulge predecessors are
  themselves crowded). Satellite trails not explicitly masked
  (stated limitation); trail pixels move between subfields and are
  expected in neither half consistently.
- Known-object/archive checks: not applicable (no objects/positions
  claimed); stated in the entry.

## Decision rules (frozen thresholds, pixel-scale numbers frozen HERE)
A group is MEASURABLE iff all 4 frames are non-BADQ AND |C| >= 500,000
pixels (of 16,711,424) AND the bright variant has |Cb| >= 500,000.
A measurable group is PIXEL-FLAT-PATTERN iff ALL:
  1. covRMS >= 2 * max(A_sh_i) over the 5 controls AND covRMS >= 1e-3
     (0.1% materiality floor, frozen; smaller shared variance is
     reported as a limit at the stated sensitivity, not a pattern);
  2. r_split >= 0.01 (frozen minimal split-half correlation; with
     >=5e5 pixels and the max-null amplitude gate this is a
     significance statement, and the control false-positive rate is
     reported -- a block-scale r>=0.5 gate would demand the flat
     dominate single-pixel noise, which is not the pixel-scale
     question and was NOT adopted);
  3. covRMS_b >= 0.5 * covRMS AND r_brightcorr >= 0.5 (bright variant
     itself measurable by the rule above).
Classification flags (descriptive): COMMON-GEOMETRY if r_xdet >= 0.5;
FILTER-COMMON if r_xfilt >= 0.5; SYMMETRIC if r_rot >= 0.5.
Filter-level ensemble: a filter has a reproducible per-pixel flat
(majority claim) iff >=5 of 18 detectors are PIXEL-FLAT-PATTERN in
that filter (same majority rule as the skyflat family). Everything
else is reported as a measured amplitude/limit with its per-group
null floor. Sensitivity floors quoted: per-group max(A_sh_i) and the
planted recovery at 2% RMS.

## Machine discipline (frozen)
kurn only, NO Mac compute. 1 computing worker. Gates: start a worker
only while 1-min load < 40; NEVER start at load >= 48 (wait and retry
later; the launcher refuses >= 40). nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell AND at top of every script before
numpy import. No frame/catalogue retained on disk; retained footprint
in work/muse_bulgeflatpix/ <= 2 GB (stride-4 intermediates deleted
after analysis). Own folders only: code/muse_bulgeflatpix/,
work/muse_bulgeflatpix/, skydex/muse_bulgeflatpix/. No git/PR.

## Deliverables (frozen)
Scripts in code/muse_bulgeflatpix/ (00_pilot, 01_measure, 02_analyze,
03_planted, 04_pixelcheck, 05_figs, 06_make_entry, l3io.py copy,
run_all.sh, run_gated.sh); outputs in work/muse_bulgeflatpix/; PNG
figures <=150 KB each (sizes checked; coordinator/agent views them);
HANDOFF.md in work/muse_bulgeflatpix/ updated per stage; draft entry
in skydex/muse_bulgeflatpix/<slug>/ with claim:, reproduce: naming
EVERY staged file, images.figure (viewer figure); staging <=95
files, <4 MB total, <=500 KB/file, <=150 KB/image enforced by the
stage script with if-grep-then-exit leftover-path test, proved with a
planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy, exit 0;
tables concatenated with ### headers. Credit exactly:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". Progress line appended to
progress-muse.md at major stages (own line only). No git/PR by agent.

## Amendment M1 (dated 2026-12-14, AFTER first analyze run, BEFORE staging; mechanics fix only)
Trigger: audit of stored control values in work/muse_bulgeflatpix/group_rows.csv
showed the first three entries of shcovs (the circular-shift controls)
are NaN for (nearly) all groups: 01_measure.py evaluated rolled-B
values at common-valid pixels without requiring the rolled source
pixel to be finite, so NaNs propagated, and the NaN-to-RMS mapping
silently set those controls to 0.0. Only the two permutation controls
were operative in the first analyze run. The real-data statistics
(covRMS, r_split, bright variant, rotation) do not use the rolled
maps and are unaffected.
Fix (mechanics only; ALL decision thresholds unchanged): new script
01b_shiftcontrols.py recomputes the three shift covs per group from
identically stacked halves, taking each cov over pixels finite in
both A and the rolled B, and verifies the recomputed covRMS matches
the as-run value. 02_analyze.py gate 1 then uses max RMS over the
three repaired shifts plus the two finite permutations. Verdicts
from the first analyze run (11 pre-pixel passers) are superseded by
the rerun; the as-run numbers are kept in the chain log and in
group_rows.csv. What had been seen at amendment time: the full first
run results, including verdicts; no threshold was widened.

## Amendment M2 (dated 2026-12-14, presentation mechanics only)
The as-run fig_map showed the full-resolution map of the planted
target group (F146,wfi07), which is unmeasurable under the frozen
common-valid rule. Figure mechanics fix: fig_map now shows the
stride-4 full-primary map of the strongest gate-passing group.
No statistic, sample or threshold changes.
