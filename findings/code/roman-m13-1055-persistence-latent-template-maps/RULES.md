# M13 1055 lag-1 persistence latent TEMPLATE MAPS (separated mosaic predecessors only) — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. (Exposure-inventory and predecessor-catalogue
counts from the published PR1419 target list were used only to design the
selection; no successor pixel statistic of any target has been looked at
for this task.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1419, Skydex `roman-m13-persistence-latent-measurement`
  (code/muse_m13persistence): aperture BRACKET medians (diff-of-medians,
  paired medians) vs predecessor AB/saturation, lags 1-3, from the same
  ten separated-pointing predecessors inside the 1055 F146 stare series.
  That is the bracket product; it publishes no 2D stacked template map,
  no radial profile of a stacked map, and no per-detector template-map
  amplitude. Its lag-1 bracket amplitudes are quoted here, not refit as
  the headline.
- PR1546, `roman-wfi-persistence-latent-template-maps-deep-fields`
  (code/muse_persistencemapsdeep): the same stamp-template method on
  programs 1049/1062/1084. Distinct product here: program 1055 (M13),
  F146 only, 66.41 s exposures, separated predecessors taken from inside
  the stare series itself. No 1049/1062/1084 target or number is
  re-measured or pooled.
- PR920 decay law (1084/1049) and the other per-program bracket agents
  (1006/1018, 1061, 1007, 1026, 1043, Kepler, bulge, ecliptic, EDF):
  aperture measurements, no 1055 template map. Skydex index (commit
  6811e07d, 2026-12-14) program-1055 rows contain no persistence-map
  entry. Own folders verified absent before starting. If an M13 1055
  latent-template-map product appears in later folders this task stops
  and says so.

## Pairs (frozen)
- Predecessors: the ten Sample-A predecessors of PR1419
  (work/muse_m13persistence/pairs.csv, read-only): oct block indices
  1,3,5,7 (205 arcsec opening-mosaic steps) and 443,444 (18.8 arcsec
  repointing); nov block indices 2,5,8,11 (205 arcsec opening-mosaic
  steps). Lag-1 successor only, with the additional frozen requirement
  header separation pred->succ1 > 10 arcsec (all ten pass; minimum
  18.7 arcsec). Same filter (F146) and equal exposure time (66.41 s)
  throughout.
- Lag >= 2: excluded from the headline maps (the PR1419 bracket decay
  ratios are quoted). One lag-2 separation in the inventory returns to
  0.19 arcsec (oct idx443), which the lag-1-only rule also avoids.
- SEPARATED MOSAIC PREDECESSORS ONLY. The same-pointing stare runs
  themselves (the remaining ~1458 F146 exposures of the two blocks,
  where successive pointings differ by sub-pixel to ~1.6 px drift) are
  EXCLUDED by design and stated as excluded in the entry: a latent
  there sits under its own star (PR1419 Sample C shows centre flux
  dominated by the star itself), so no same-pointing latent template is
  measured or claimed here. Cross-filter pairs are likewise excluded.

## Targets (frozen)
- Read-only rows of work/muse_m13persistence/targets.csv with
  sample == "A", contam1 == False (no lag-1 successor catalogue source
  within 2.5 px above the PR1419 contamination thresholds), and
  sep1_arcsec > 10. Selection of those rows (isolation, edge distance,
  seeded caps) is PR1419's, reused unchanged.
- PRIMARY sample: saturated (image_flags bit 2) and 16 <= AB_kron < 18
  (the persistencemapsdeep primary definition, adopted verbatim).
- NULLPOP ("nullpop") sample: not saturated and 19 <= AB_kron < 21.
  No further cap (the PR1419 per-(predecessor, detector, AB-bin) cap of
  5 already bounds this sample; inventory count below).
- Pre-freeze inventory counts (targets.csv only, no pixels): Sample A
  clean rows 4749 of 5776; primary 918 (oct 503, nov 415); nullpop 1430;
  unique successor detector-images 175. No target enters because of its
  successor pixel values.

## Stamp measurement (frozen, 02_stack.py; stamps_lib.py/calio.py copied
## from muse_persistencemapsdeep)
L2 *_cal.asdf data+dq by HTTP range requests (nothing written to disk);
nJy/pixel = conversion * pixel_area. For each target and for two shifted
controls at (+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky = median of pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite; stamp -= sky; units nJy/pixel; dq!=0 set NaN;
- a stamp is INVALID if it crosses the image edge, fewer than 100
  sky-ring pixels are usable, any pixel within r<=3 px of centre is
  NaN/non-finite, or >20% of stamp pixels are NaN. Judged independently
  for centre and each control.
Raw stamps (nJy) and kron-normalised stamps (raw / pred kron) retained
in work/, not staged.

## Stacking and amplitudes (frozen, 03_templates.py)
For each group and sample:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  [FROZEN HEADLINE ESTIMATOR, as persistencemapsdeep]
- signal_median = nanmedian(centre) - nanmedian(control) [diagnostic]
- A02 = sum of signal over r <= 1.818 px; A04 = r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04 raw and on normalised A02.
- Groups: overall (all), per block (oct/nov), per detector pooled over
  blocks, and per (block, detector). A group template is MEASURED only
  if n_valid_centre >= 15; otherwise listed as insufficient.
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero. Otherwise reported
  as a limit (A02 +/- sigma_boot), not a detection.
- Headline per-detector amplitude = normalised A02 (fraction of pred
  kron) of the PRIMARY sample; raw nJy tabulated alongside. AB mix
  (median AB, fraction AB16-17) tabulated per group.

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 successor detector-images (sorted keys of targets_all):
source stamp = empirical 41x41 stamp of the brightest primary target
of that (succ_exp, det) group, extracted from its PREDECESSOR image
with the same extract() (top 20 by kron, first valid stamp; DQ/non-finite
pixels set to 0 before scaling, expected A02 recomputed from the filled
stamp). Plants scaled to expected A02 of 20/40/80 nJy (4 each per image
in cycle, 12 frozen plants) at pixels with no successor-catalogue source
within 30 px (PR1419 catxy cache, read-only), no planted neighbour within
60 px, DQ clean within r<=5 px, >60 px from edges; recovered with the same
extract()/aperture code on the injected successor image. PASS iff median
recovered/expected A02 of the frozen set is in [0.80, 1.25]; the stack
ratio (mean measured / mean expected) is also reported. A supplementary
bright set (expected A02 = 0.001/0.003/0.01/0.03 of the source stamp A02,
4 per image) is reported separately as kind=bright, as run.

## Figures (frozen plan)
Fig1 maps: pooled primary mean map (headline), pooled primary median
map, pooled nullpop mean map, per-block primary median maps, and median
maps for the largest measured per-detector primary groups; common colour
scale. Fig2: per-detector normalised primary A02 (top) and raw primary
vs nullpop A02 (bottom) with bootstrap errors. Fig3: pooled radial
profiles (primary signal, nullpop signal, primary control stack).

## Scope limits stated in advance
Separated mosaic lag-1 predecessors only; same-pointing stare runs
EXCLUDED (stated above); lag>=2 and cross-filter pairs excluded;
crowded M13 field (shifted controls can land on real sources; the median
diagnostic and null population are the safeguards, and mean-stack
per-group amplitudes at small n will be outlier-sensitive — reported as
run); detector and block partially confounded (oct contributes 6
predecessors, nov 4; opening-mosaic cadence differs, 104-107 s oct vs
123-136 s nov, so block amplitudes mix elapsed time with any block
effect); integer-centre rounding <0.5 px; predecessor peak fluence not
measured (saturation flag + kron AB, as PR920/PR1419/persistencemapsdeep);
kron AB<15 saturated group is mis-binned in this crowded field (PR1419
amendment) and is excluded from the primary AB16-18 sample by design.

## Machine / deliverables
1 worker, gate: wait while 1-min load >= 40, never start at >= 48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import in every script. Own folders only:
code/muse_m13persistencemap, work/muse_m13persistencemap,
skydex/muse_m13persistencemap. No git/PR. Compute on kurn only (no Mac
compute). House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI
agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (planted-proof mechanics, after the first 04_planted.py
run): no source stamp was found on any of the three images because the
brightest PRIMARY (saturated) predecessor stamps fail the frozen extract()
validity rule at their saturated cores (DQ within r<=3 px), so the
primary-only candidate list (top 20 by kron) contains no valid stamp.
Source candidates are therefore broadened to the top 60 target rows by
kron flux in the same (succ_exp, det) group regardless of sample, first
valid extract() stamp wins, exactly as in muse_persistencemapsdeep. The
filled-stamp expected A02, plant levels (20/40/80 nJy frozen, bright
supplementary), placement rules, recovery code and the PASS band are
unchanged; no template statistic is affected. The same first run also
crashed writing the summary on an empty planted frame; the frame columns
are now explicit. Template tables (03/03b/03c) were already complete at
amendment time and are unchanged by it.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1/fig2):
the fig1 gridspec was written for 3 panel columns plus a colourbar column
but 8 panels were plotted, so the 4th and 8th panels collided with the
colourbar; restored to 4 panel columns plus colourbar (the
persistencemapsdeep layout). Fig2 top panel y-range is clipped to the
bulk of detectors with wfi18 (mean normalised A02 -40 +/- 63 in units of
1e-5, tabulated in full) annotated as off scale. No statistic, threshold
or headline number changes.
