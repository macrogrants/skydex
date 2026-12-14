# Persistence lag-4 latent TEMPLATE map, Kepler tile program 1087 — frozen rules
Date frozen: 2026-12-14 (kurn, BEFORE any lag-4 successor-image pixel
stamp for this task is read or stacked). Design inputs only up to this
point: the prior bracket catalogue table and quadruple list
(work/muse_keppersistence/targets.csv, quads.csv, read-only), the lag-1
and lag-2/lag-3 template-map tasks' frozen geometry and published/
quoted summary numbers (work/muse_keppersistencemap/,
work/muse_lag2mapskep/, read-only), the skydex_repo finding list, and
the header/keys-only geometry audit of this task
(code/muse_lag4mapskep/00_audit.py, output
work/muse_lag4mapskep/pair_audit_lag4.csv). No lag-4 stamp statistic of
any target in this task has been looked at.

## Novelty / dedup (checked 2026-12-14 on kurn)
- muse_keppersistencemap (lag-1 Kepler maps): HANDOFF lists lag>=2
  templates as not checked. No lag-4 map.
- muse_lag2mapskep (lag-2/lag-3 Kepler maps): 2D template maps at lags
  2 and 3 only; its RULES/entry state lag-1 quoted and no lag beyond 3
  ("any lag beyond 3" in Left out). No Kepler lag-4 template map.
- muse_keppersistence (PR1408): aperture brackets at lags 1-3 for 1087
  (pooled saturated AB<19 centre DOM lag1 17.8, lag2 3.1, lag3 -2.3 nJy);
  no 2D stacked template map at any lag, and no lag-4 bracket.
- muse_lag2mapsdeep (PR1546-family deep fields 1049/1062/1084 lag-1 and
  lag-2/lag-3 maps): disjoint programs.
- skydex_repo/findings and all code/work/skydex muse_*persist* /
  muse_*lag* folders on kurn at freeze time: no Kepler-tile lag-4
  persistence template map (filename/content grep for lag4/lag-4
  returned none; the parallel lag4mapsdeep folder did not exist).
  Own folders code/work/skydex muse_lag4mapskep did not exist before
  this task (wave-47 launch, progress-muse.md; verified absent).

## Geometry audit first (frozen outcome, headers/keys only)
00_audit.py, run before this freeze, on the 1087 exposure sequence
(work/transients/followup/CT1_third_roman_visits.csv sorted by mjd_mid,
988 exposures) and data/index/keys.tsv:
- Each of the 16 prior quadruples (four consecutive exposures, F146,
  28.46223 s, step gaps <15 min, per-step pointing shifts >60 arcsec)
  has a fourth following exposure (E index pred+4): the first exposure
  of the next consecutive quadruple block in the exposure sequence
  (exposures pred+4..pred+7), read on the same detector (every 1087
  exposure has all 18 detector L2 files in the bucket index; the
  six-detector blocks in quads.csv are the prior tasks' sampling
  rotation, not an exposure readout restriction), at separated sky
  (cumulative pred->succ4 pointing shift 2625-22973 arcsec, >>60).
- Lag-4 audit (00_audit.py pass rule: same filter, exptime within 2%,
  every step gap pred->succ1->succ2->succ3->succ4 in (0,15) min,
  cumulative shift >60 arcsec, L2 present for the target's detector):
  16/16 quadruples PASS. Same filter F146 and equal exptime 28.46223 s
  throughout; elapsed pred->succ4 gaps dt4 = 5.65-18.49 min (the
  18.49 min case is quad A3, whose succ2->succ3 step alone is
  13.25 min, already inside the frozen quadruple).
- REJECTED alternative, recorded: the next quadruple IN quads.csv
  sharing the same detector block (quad index +3, because blocks
  rotate 1-6/7-12/13-18) is 192-204 exposures later in the sequence
  (elapsed 5.0 h to 24.4 d). That is not a lag-4 (four-exposure)
  successor by any exposure-count definition, so it is NOT used.
  Lag 4 here means four exposures after the predecessor on the same
  detector, the first exposure after the predecessor quadruple.
- 96 successor detector-images (16 quadruples x 6 sampled detectors);
  all 18 detectors present in every succ4 exposure (18/18 keys).

## Pairs (frozen)
- LAG 4 pairs: pred -> succ4 (fourth following exposure on the same
  detector, E index +4), for all 16 audited quadruples above. Step
  gaps <15 min each; cumulative separated pointing >60 arcsec.
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12,
  wfi13-18) as in the lag-1/2/3 map tasks; all 18 detectors incl.
  wfi06 sampled, each in 5-6 quads. F146 only. Lags 1-3 are NOT
  re-measured here (quoted from the lag-1 and lag-2/lag-3 map tasks).
- 96 successor detector-images.

## Targets (frozen; identical sample to the lag-1/2/3 map tasks)
- Rows of work/muse_keppersistence/targets.csv (read-only) with
  contam1 == False, exactly as muse_keppersistencemap/01_select.py:
  PRIMARY saturated (image_flags bit 2) 15 <= AB_kron < 17 (1416);
  BRIGHT slice saturated AB_kron < 15 (465, secondary, never pooled);
  NULLPOP not saturated 19 <= AB_kron < 21 capped 30/detector by seeded
  shuffle (seed 20261214, detector order; 540). Total 2421 target rows
  (succ_exp = succ4_exp from the audit; pred pixel, kron, AB, sat, det
  identical). No target enters because of its lag-4 successor pixels.
- Contamination flags carried/computed per row BEFORE stamps, from
  Level-4 catalogues only (prior flux test: aper04 > 0.005*pred_kron
  AND aper04 > 10*aper04_err): contam_mid1 and contam_mid2 from the
  design table (source within 3 px of the pred pixel in succ1/succ2:
  intermediate illumination that can refresh a lag-4 latent);
  contam_mid3 (same test, succ3 catalogue, 3 px: intermediate
  illumination for lag 4); contam4_direct (same test, succ4 catalogue,
  2.5 px: direct sky source at the pred pixel in the lag-4 image).
- CLEAN diagnostic subset (predeclared, pooled primary only, in
  addition to the headline identical-sample groups): primary rows with
  contam_mid1 == contam_mid2 == contam_mid3 == contam4_direct == False.
  Headline groups always use the identical full sample so lags 1/2/3/4
  are directly comparable.

## Stamp measurement (frozen, identical to muse_keppersistencemap)
L2 *_cal.asdf data+dq read by HTTP range requests via calio; nJy/pixel
= conversion * pixel_area. Nothing written to disk. For each target
and for two shifted controls at (+37,-29) and (-29,+41) px in the SAME
successor image:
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
r<=3.636). Raw stamps retained in work/ (not staged).

## Stacking and amplitudes (frozen, identical to lag-1/2/3 map tasks)
For lag 4, for each group (overall per sample; per detector per
sample; AB sub-slices pooled; clean_pooled primary):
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
- Lag ladder: the lag-4 pooled amplitudes are compared with the
  quoted lag-1 map numbers (mean A02 7.5+/-21.5 nJy, median-stack
  23.5 nJy, primary), the quoted lag-2/lag-3 map numbers (mean
  -3.6+/-11.7 and 20.5+/-14.7 nJy; median-stack 7.0 and 2.1 nJy), and
  the quoted bracket DOMs. No lag-1/2/3 stamp is re-read here.

## Planted latent recovery (frozen, identical to lag-1/2/3 map tasks)
On the first 3 successor detector-images (sorted keys) of lag 4:
empirical stamps from the brightest isolated catalogue source in that
successor image itself (catxy cache built in 01_select for succ4
images, outer-ring sky subtracted via extract(), DQ/non-finite filled
0 only inside the source stamp before scaling; expected A02 from that
filled stamp), scaled to expected A02 of 10/20/40 nJy, planted at
pixels with no catalogue source within 30 px, DQ clean within r<=5 px,
>30 px from edges, plants >=60 px apart. Recovered with the same
stamp code.
- FROZEN VERDICT: PASS iff median recovered/expected in [0.80,1.25]
  AND stack ratio reported.
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02,
  4 per image) reported separately.

## Controls (frozen)
- Two shifted controls per target in the same successor image (above);
  control-only stack A02 tabulated per group and used in the detection
  rule. Null population (unsaturated AB19-21) measured identically.
  Clean_pooled diagnostic (above) guards intermediate/direct catalogue
  contamination. No new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps (lag-4 row): pooled primary mean (headline), pooled primary
median (diagnostic), pooled null median, pooled bright median; common
scale set by the pooled primary median map (mean panel saturates
under single-stamp outliers, captioned). Fig2: per-detector lag-4
primary A02 (raw, mean stack with bootstrap errors and median-stack
markers) and normalised primary A02. Fig3: pooled radial profiles
(primary/bright/null median-stack profiles, primary mean profile)
with the quoted lag-1, lag-2 and lag-3 primary median profiles as
reference curves read from those tasks' median_maps npz files.

## Scope limits stated in advance
1087 F146 28.46223 s only; lag 4 only (lags 1-3 quoted); separated
pointing only (cumulative shift >60 arcsec); detector-block sampling
rotation confounds per-detector groups with quad/date (5-6 quads per
detector); integer-centre rounding blurs template by <0.5 px;
predecessor peak fluence not measured (saturation flag + kron AB);
elapsed-time versus exposure-count separation is weak in the lag
ladder (dt4 5.7-18.5 min); intermediate-exposure refresh is flagged
only above the prior catalogue flux cut within 3 px; the +3-quadruple
same-block successor (192-204 exposures later) is explicitly NOT the
lag-4 successor measured here.

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40 before each compute step,
never start at >=48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads =1 set before numpy import (in every script and the launcher).
Own folders only on kurn: code/muse_lag4mapskep,
work/muse_lag4mapskep, skydex/muse_lag4mapskep. NO Mac compute (Mac
used only to transfer text scripts/figures). No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Entry: claim:/reproduce: complete (every staged file named);
images.figure set; staging limits <=95 files, <4 MB total, <=500 KB
per file, <=150 KB per image; planted-bad-file staging test must trip;
offline validator exit 0. Amendments, if any, dated below with reasons.

Amendment 2026-12-14 (figures/presentation only, after templates were computed): Fig3 title was clipped at the right edge in v1; shortened. No statistic, threshold, group or number changes. Fig3 v2 byte size 125820 B.
