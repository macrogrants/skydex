# Persistence lag-2/lag-3 latent TEMPLATE maps, Kepler tile program 1087 — frozen rules
Date frozen: 2026-12-14 (kurn, before any succ2/succ3 successor-image pixel
stamp for this task is read or stacked). Design inputs only up to this
point: the prior bracket catalogue table and quadruple list
(work/muse_keppersistence/targets.csv, quads.csv, read-only), the lag-1
template-map task's frozen geometry and published/quoted summary numbers
(work/muse_keppersistencemap/, read-only), and the skydex_repo finding
list. No lag-2 or lag-3 stamp statistic of any target in this task has
been looked at.

## Novelty / dedup (checked 2026-12-14 on kurn)
- muse_keppersistencemap (roman-wfi-persistence-latent-template-maps-
  kepler-tile-1087, lag-1 maps, PR1572 batch10 in progress-muse; cf brief
  PR1575 batch11 lag-1 maps of other fields): 2D lag-1 latent template
  MAPS for Kepler tile 1087. Lag 1 only; its HANDOFF lists lag>=2
  templates as not checked. Distinct product here: lag-2 and lag-3 maps.
- muse_keppersistence (roman-wfi-persistence-kepler-tile-1087-
  measurement, PR1408): forced-aperture brackets / diff-of-medians and
  paired medians at lags 1-3 for 1087 (pooled saturated AB<19 centre DOM
  lag1 17.8, lag2 3.1, lag3 -2.3 nJy; quoted here, not refit as headline).
  It publishes no 2D stacked template map at any lag.
- muse_persistencemapsdeep (PR1546) and muse_lag2mapsdeep (empty stub
  folder on disk at freeze time: only calio.py/stamps_lib.py/run_gated.sh
  copied there, no scripts, results or entry): deep-field (1049/1062/1084)
  lag-1 and lag-2 map products. No Kepler-tile lag-2/lag-3 map exists.
- skydex_repo/findings (1004 md files at freeze time): no Kepler-tile
  lag-2/lag-3 persistence template map; grep by filename for lag/persist
  returns only roman-wfi-persistence-decay-law.md (deep-field decay law).
- Own folders code/work/skydex muse_lag2mapskep did not exist before this
  task (verified; wave-44 launch line in progress-muse.md).

## Pairs (frozen; geometry identical to muse_keppersistencemap)
- The 16 quadruples (work/muse_keppersistence/quads.csv, read-only): four
  consecutive 1087 F146 exposures (28.46223 s), equal exptime, step gaps
  <15 min, pointing shifts >60 arcsec per step (separated pointing only).
- LAG 2 pairs: pred -> succ2 (third exposure of each quadruple);
  elapsed pred->succ2 gaps dt2 = 2.80-4.70 min (design table).
- LAG 3 pairs: pred -> succ3 (fourth exposure); elapsed gaps dt3 =
  4.06-6.99 min except quad A3 at 16.54 min (design table).
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12, wfi13-18);
  all 18 detectors incl. wfi06 sampled, each in 5-6 quads. F146 only for
  the whole program; per-detector groups are the (filter, detector)
  groups. Lag 1 is NOT re-measured here (quoted from the lag-1 map task).
- 96 successor detector-images per lag (192 total).

## Targets (frozen; identical sample to the lag-1 map task)
- Rows of work/muse_keppersistence/targets.csv (read-only) with
  contam1 == False, exactly as muse_keppersistencemap/01_select.py:
  PRIMARY saturated (image_flags bit 2) 15 <= AB_kron < 17 (1416);
  BRIGHT slice saturated AB_kron < 15 (465, secondary, never pooled);
  NULLPOP not saturated 19 <= AB_kron < 21 capped 30/detector by seeded
  shuffle (seed 20261214, detector order; 540). Total 2421 target rows,
  replicated per lag (succ_exp = succ2_exp for lag 2, succ3_exp for
  lag 3; pred pixel, kron, AB, sat, det identical). No target enters
  because of its lag-2/lag-3 successor pixel values.
- Contamination flags from the design table are carried per row:
  contam_mid1 (catalogue source within 3 px of the pred pixel in succ1
  above the prior flux cut: intermediate illumination that can refresh
  a lag-2 latent, and chain into lag 3) and contam_mid2 (same, in succ2:
  direct sky source at the pred pixel in the lag-2 image, and
  intermediate illumination for lag 3). No direct-succ3 contamination
  flag exists in the design table; that limitation is stated.
- CLEAN diagnostic subset (predeclared, pooled primary only, in addition
  to the headline identical-sample groups): lag 2: primary rows with
  contam_mid1 == False AND contam_mid2 == False; lag 3: primary rows
  with contam_mid1 == False AND contam_mid2 == False (succ3 direct
  contamination unflagged, stated). Headline groups always use the
  identical full sample so lag 1/2/3 are directly comparable.

## Stamp measurement (frozen, identical to muse_keppersistencemap)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied
unchanged); nJy/pixel = conversion * pixel_area. Nothing written to disk.
For each target and for two shifted controls at (+37,-29) and (-29,+41)
px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre is
  NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and each
  control judged independently.
stamps_lib.py copied unchanged (HALF=20, RING, AP02 r<=1.818, AP04
r<=3.636). Raw stamps retained in work/ per lag (not staged).

## Stacking and amplitudes (frozen, identical to lag-1 map task)
For each lag separately, for each group (overall per sample; per
detector per sample; AB sub-slices pooled; clean_pooled primary):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps)  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214+group size as in the
  lag-1 code, 200 resamples; a resampled target carries its valid
  control stamps), 1-sigma on A02/A04 raw and kron-normalised.
- A group is MEASURED only if n_valid_centre>=15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero (mean stack).
  Otherwise reported as a limit (A02 +/- sigma_boot).
- Headline per-detector amplitude = normalised A02 of the PRIMARY
  sample per detector; raw nJy A02 alongside.
- Lag ladder: lag-2 and lag-3 pooled amplitudes are compared with the
  quoted lag-1 map numbers (mean A02 7.5+/-21.5 nJy, median-stack
  23.5 nJy, primary; HANDOFF/summary.json of muse_keppersistencemap)
  and the quoted bracket DOMs. No lag-1 stamp is re-read here.

## Planted latent recovery (frozen, identical to lag-1 map task, per lag)
On the first 3 successor detector-images (sorted keys) of EACH lag:
empirical stamps from the brightest isolated catalogue source in that
successor image itself (catxy cache of muse_keppersistence, outer-ring
sky subtracted via extract(), DQ/non-finite filled 0 only inside the
source stamp before scaling; expected A02 from that filled stamp),
scaled to expected A02 of 10/20/40 nJy, planted at pixels with no
catalogue source within 30 px, DQ clean within r<=5 px, >30 px from
edges, plants >=60 px apart. Recovered with the same stamp code.
- FROZEN VERDICT per lag: PASS iff median recovered/expected in
  [0.80,1.25] AND stack ratio reported.
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02,
  4 per image) reported separately, as in the lag-1 task (v2 source
  definition). The 10/20/40 nJy levels test the real lag-1 latent
  level of this field; at lag 2/3 the physical signal may be below
  them (bracket DOMs quoted above), so planted results are a pipeline
  recovery statement with single-stamp scatter, not a detection claim.

## Controls (frozen)
- Two shifted controls per target in the same successor image (above);
  control-only stack A02 tabulated per group and used in the detection
  rule. Null population (unsaturated AB19-21) measured identically.
  Clean_pooled diagnostic (above) guards intermediate/direct catalogue
  contamination. No new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps: per lag (rows): pooled primary mean (headline), pooled
primary median (diagnostic), pooled null median, pooled bright median;
common scale set by the pooled primary median maps (mean panels
saturate under single-stamp outliers, captioned). Fig2: per-detector
lag-2 and lag-3 primary A02 (raw, mean stack with bootstrap errors and
median-stack markers) and normalised primary A02 per lag. Fig3: pooled
radial profiles per lag (primary/bright/null median-stack profiles,
primary mean profile) with the quoted lag-1 primary median profile as
a reference curve read from the lag-1 task's median_maps.npz.

## Scope limits stated in advance
1087 F146 28.46223 s only; lags 2 and 3 only (lag 1 quoted); separated
pointing only (shifts >60 arcsec/step); detector rotation confounds
per-detector groups with quad/date (5-6 quads per detector); integer-
centre rounding blurs template by <0.5 px; predecessor peak fluence not
measured (saturation flag + kron AB); elapsed-time versus exposure-
count separation is weak (dt2 2.8-4.7 min, dt3 mostly 4.1-7.0 min, both
lag count and elapsed time increase together; quad A3 dt3=16.5 min is
the only long lag-3 gap); direct succ3 catalogue contamination is
unflagged in the design table (clean diagnostic covers succ1/succ2
flags only); intermediate-exposure refresh is flagged only above the
prior catalogue flux cut within 3 px.

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40 before each compute step,
never start at >=48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads =1 set before numpy import (in every script and the launcher).
Own folders only on kurn: code/muse_lag2mapskep,
work/muse_lag2mapskep, skydex/muse_lag2mapskep. NO Mac compute (Mac used
only to transfer text scripts/figures). No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Entry: claim:/reproduce: complete (every staged file named);
images.figure set; staging limits <=95 files, <4 MB total, <=500 KB
per file, <=150 KB per image; planted-bad-file staging test must trip;
offline validator exit 0. Amendments, if any, dated below with reasons.

Amendment 2026-12-14 (mechanics only, after 02_stack lag3 DONE): the first
run_all chain was terminated when its launching SSH session closed, after
both 02_stack steps completed (96+96 stamp files, log ends DONE, no
traceback) and before 03_templates produced output. The remaining steps
(03, 03b, 03c, 04 per lag, then 05, 06) are relaunched detached (setsid,
stdin from /dev/null) via code/muse_lag2mapskep/run_resume.sh; 02_stack
reruns are no-ops over existing stamp files and are not part of the
resume chain. No threshold, group, lag, target or verdict changes.
