# Persistence lag-8 latent TEMPLATE map, Kepler tile program 1087 — frozen rules
Status: FROZEN 2026-12-14 on kurn, after 00_audit.py (headers/keys only) and
BEFORE any lag-8 successor-image pixel stamp is read or stacked. Audit outcome
filled in below from pair_audit_lag8.csv; 01_select onward runs only after
this freeze.
Design inputs only up to freeze: the prior bracket catalogue table and quadruple
list (work/muse_keppersistence/targets.csv, quads.csv, read-only), the lag-1,
lag-2/lag-3, lag-4, lag-5, lag-6 and lag-7 template-map tasks frozen geometry
and quoted summary numbers (work/muse_keppersistencemap/,
work/muse_lag2mapskep/, work/muse_lag4mapskep/, work/muse_lag5mapskep/,
work/muse_lag6mapskep/, work/muse_lag7mapskep/, read-only), the skydex_repo
finding list, and the header/keys-only geometry audit of this task
(code/muse_lag8mapskep/00_audit.py, output
work/muse_lag8mapskep/pair_audit_lag8.csv).
No lag-8 stamp statistic of any target in this task has been looked at at freeze.

## Novelty / dedup (re-verified on kurn at freeze, before any stamp)
- Skydex main (skydex_repo/findings listing, 1038 top-level finding files):
  no entry id roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087
  and no findings file matching lag8 at all; program-1087 list has no
  persistence template-map entry at lag 8 (lag-1..6 published/batch Kepler map
  entries are other lags; the published persistence entry
  roman-wfi-persistence-decay-law is programs 1084/1049, a different field).
- All code/, work/, skydex/ muse_* folders on kurn at freeze: no
  muse_lag8mapskep folder existed before this task created it; no Kepler-tile
  (program 1087) lag-8 template-map product anywhere (text grep for
  lag8/lag-8 combined with 1087/Kepler over the prior Kepler persist/map
  folders and skydex_repo findings: no hits). Lag-8 map folders for other
  fields exist (muse_lag8mapsbulge program 1054, muse_lag8mapsm13 program
  1055) and are disjoint fields; never pooled here.
- progress-muse.md at freeze: lag8mapskep briefed (wave 53); no other agent
  lag-8 Kepler completion.
- Prior Kepler tasks re-checked read-only: muse_keppersistencemap lag-1 only;
  muse_lag2mapskep lag-2/3 only; muse_lag4mapskep lag-4 only (any lag beyond 4
  in Left out); muse_lag5mapskep lag-5 only (on kurn at freeze: audit output
  only, no templates/summary/entry); muse_lag6mapskep lag-6 only (any lag
  beyond 6 in Left out, HANDOFF verified); muse_lag7mapskep lag-7 only
  (stamps run in progress at freeze, no summary/entry yet on disk; its
  geometry is pred+7, quoted here only at generation time if its summary is
  then on disk). muse_keppersistence (PR1408): aperture brackets at lags 1-3
  for 1087; no 2D stacked template map at any lag, and no lag-8 bracket.
- STOP-AND-REPORT if a 1087 Kepler-tile lag-8 persistence template map is
  found anywhere before completion.

## Lag-8 successor geometry (definition frozen before stamps)
Lag 8 means EIGHT exposures after the predecessor on the SAME detector:
succ8 = the exposure at E-index pred+8 in the sorted 1087 exposure sequence
(work/transients/followup/CT1_third_roman_visits.csv by mjd_mid). Since each
prior quadruple is four consecutive exposures (pred..pred+3), pred+4 is the
first exposure of the next consecutive quadruple block (pred+4..pred+7), and
succ8 (pred+8) is the FIRST exposure of the following consecutive block
(pred+8..pred+11). Equivalently, succ8 is the fifth exposure after the
predecessor quadruple end (pred+3), exactly as succ7 in the lag-7 audit is
the fourth exposure after the quadruple end and succ6 is the third. Rows of
quads.csv are sampled quadruples spaced ~64 exposures apart; the pred+4..
pred+11 blocks of four consecutive exposures need not be listed quads.

Alternatives audited in 00_audit.py (headers/keys only, before freeze):
- (Used) E-index pred+8 on the same detector, as defined above.
- (REJECTED) The next quadruple IN quads.csv sharing the same six-detector
  block (quad index +3, because blocks rotate 1-6/7-12/13-18): 192-204
  exposures later, elapsed 5.03 h to 586.10 h. That is not a lag-8
  (eight-exposure) successor by any exposure-count definition, so it is NOT
  used. (Same rejected alternative as in the lag-4/5/6/7 audits.)
- (REJECTED) Counting eight exposures within one predecessor quadruple
  vocabulary (pred, succ1, succ2, succ3 are only lags 1-3; a lag-8 inside one
  quadruple does not exist). Lag 8 necessarily crosses into the second
  following consecutive quadruple block, which is exactly pred+8 above.
- (REJECTED, as in the lag-6/lag-7 audits) Re-zeroing the lag count at the
  quadruple end (pred+3): the eighth exposure after the quadruple end would
  be pred+11 (lag 11 in the pred ladder). Recorded in the audit
  (alt_rezero_*; elapsed 16.09-45.78 min, all-steps-<15 true for 13 of the
  15 rows where pred+11 exists, false for A4), not used.
- (REJECTED, as in the lag-6/lag-7 audits) Inclusive counting with pred as
  the first exposure: lag 8 inclusive would be pred+7, which is exactly the
  lag-7 product succ7. Recorded in the audit (alt_inclusive_*), not used.

## Geometry audit first (frozen outcome, headers/keys only)
Audit: 00_audit.py run on kurn before this freeze, on the 1087 exposure
sequence (988 exposures) and data/index/keys.tsv. Pass rule (identical in
form to the lag-4/5/6/7 audits): same filter F146, exptime within 2% of
predecessor, every step gap pred->succ1->...->succ8 in (0,15) min,
cumulative pred->succ8 pointing shift >60 arcsec, L2 present for every
detector in the sampled block. Result (00_audit.py on kurn, log
work/muse_lag8mapskep/00_audit.log): 14/16 quadruples PASS (A0,A1,A2,A3,A5,
A6,A7,A8,A9,A10,A11,A12,A13,A14); dt8 range 11.56-26.87 min; cumulative
shift range 2625-22974 arcsec; all-18-detector L2 presence 18/18 in all 14
passing succ8 exposures, sampled-block presence 6/6. Alternatives recorded:
same-block quadruple E-index diff 192-204 (elapsed 5.03-586.10 h); rezero
pred+11 elapsed 16.09-45.78 min; inclusive pred+7 is the lag-7 succ7.
Amendment (audit-driven, before any lag-8 stamp): quadruple A4 fails
because its succ7->succ8 step gap is 24.60 min (>=15 min; its total dt8
would be 39.36 min), and quadruple A15 fails because its predecessor is at
E-index 982 of 988 and no pred+8 exists (the same structural horizon gap as
at lags 6 and 7, one rung further); only passing quadruples enter, so the
headline sample is the identical target selection restricted to passing
quadruples, stated in the entry with counts. No relaxation of the frozen
<15 min step rule is made for A4; admitting it would change the elapsed-time
definition relative to lags 1-7 and is explicitly not done.

## Pairs (frozen)
- LAG 8 pairs: pred -> succ8 (eighth following exposure on the same detector,
  E index +8), for all audited quadruples above. Step gaps <15 min each;
  cumulative separated pointing >60 arcsec.
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12, wfi13-18) as
  in the lag-1..7 map tasks; all 18 detectors incl. wfi06 sampled, each in
  4-5 passing quads (A4 removal reduces the wfi07-12 block by one quad).
  F146 only. Lags 1-7 are NOT re-measured here (quoted).
- Successor detector-images = 6 x (audit-passing quadruples) (84 if 14/16 pass).

## Targets (frozen; identical sample to the lag-1..7 map tasks)
- Rows of work/muse_keppersistence/targets.csv (read-only) with
  contam1 == False, exactly as muse_keppersistencemap/01_select.py:
  PRIMARY saturated (image_flags bit 2) 15 <= AB_kron < 17 (1416 before the
  audit restriction); BRIGHT slice saturated AB_kron < 15 (465, secondary,
  never pooled); NULLPOP not saturated 19 <= AB_kron < 21 capped 30/detector
  by seeded shuffle (seed 20261214, detector order; 540 before restriction).
  Total 2421 target rows before the audit restriction; rows in
  audit-failing quadruples (A4, A15) are excluded by 01_select.py before any
  stamp, giving the frozen headline sample stated in the entry (succ_exp =
  succ8_exp from the audit; pred pixel, kron, AB, sat, det identical). No
  target enters because of its lag-8 successor pixels.
- Contamination flags carried/computed per row BEFORE stamps, from Level-4
  catalogues only (prior flux test: aper04 > 0.005*pred_kron AND
  aper04 > 10*aper04_err): contam_mid1 and contam_mid2 from the design table
  (source within 3 px of the pred pixel in succ1/succ2: intermediate
  illumination that can refresh a lag-8 latent); contam_mid3 (succ3
  catalogue, 3 px); contam_mid4 (succ4 catalogue, 3 px, from audit
  succ4_exp); contam_mid5 (succ5, 3 px); contam_mid6 (succ6, 3 px);
  contam_mid7 (succ7 catalogue, 3 px, from audit succ7_exp);
  contam8_direct (succ8 catalogue, 2.5 px: direct sky source at the pred
  pixel in the lag-8 image).
- CLEAN diagnostic subset (predeclared, pooled primary only, in addition to
  the headline identical-sample groups): primary rows with contam_mid1 ==
  contam_mid2 == contam_mid3 == contam_mid4 == contam_mid5 == contam_mid6 ==
  contam_mid7 == contam8_direct == False. Headline groups always use the
  identical full sample so lags 1..8 are directly comparable.

## Stamp measurement (frozen, identical to muse_keppersistencemap)
L2 *_cal.asdf data+dq read by HTTP range requests via calio; nJy/pixel =
conversion * pixel_area. Nothing written to disk. For each target and for
two shifted controls at (+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre is
  NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and each
  control judged independently.
stamps_lib.py copied unchanged (HALF=20, RING, AP02 r<=1.818, AP04 r<=3.636).
Raw stamps retained in work/ (not staged).

## Stacking and amplitudes (frozen, identical to lag-1..7 map tasks)
For lag 8, for each group (overall per sample; per detector per sample; AB
sub-slices pooled; clean_pooled primary):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214+group size as in the lag-1
  code, 200 resamples; a resampled target carries its valid control stamps),
  1-sigma on A02/A04 raw and kron-normalised.
- A group is MEASURED only if n_valid_centre>=15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero (mean stack). Otherwise
  reported as a limit (A02 +/- sigma_boot).
- Headline per-detector amplitude = normalised A02 of the PRIMARY sample
  per detector; raw nJy A02 alongside.
- Lag ladder: the lag-8 pooled amplitudes are compared with the quoted lag-1
  map numbers (mean A02 7.5+/-21.5 nJy, median-stack 23.5 nJy, primary), the
  quoted lag-2/lag-3 map numbers (mean -3.6+/-11.7 and 20.5+/-14.7 nJy;
  median-stack 7.0 and 2.1 nJy), the quoted lag-4 map numbers (mean
  28.7+/-15.5 nJy, median-stack 1.9 nJy), the lag-5 and lag-7 map numbers
  read at entry generation time from work/muse_lag5mapskep/ and
  work/muse_lag7mapskep/ (read-only; fallback statement if that product is
  still unfinished on disk), the lag-6 map numbers (pooled primary mean A02
  42.2+/-44.6 nJy, median-stack 1.4 nJy), and the quoted bracket DOMs (17.8,
  3.1, -2.3 nJy at lags 1-3, pooled saturated AB<19). No lag-1..7 stamp is
  re-read here.

## Planted latent recovery (frozen, identical to lag-1..7 map tasks)
On the first 3 successor detector-images (sorted keys) of lag 8: empirical
stamps from the brightest isolated catalogue source in that successor image
itself (catxy cache built in 01_select for succ8 images, outer-ring sky
subtracted via extract(), DQ/non-finite filled 0 only inside the source
stamp before scaling; expected A02 from that filled stamp), scaled to
expected A02 of 10/20/40 nJy, planted at pixels with no catalogue source
within 30 px, DQ clean within r<=5 px, >30 px from edges, plants >=60 px
apart. Recovered with the same stamp code.
- FROZEN VERDICT: PASS iff median recovered/expected in [0.80,1.25] AND
  stack ratio reported.
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02, 4 per
  image) reported separately.

## Controls (frozen)
- Two shifted controls per target in the same successor image (above);
  control-only stack A02 tabulated per group and used in the detection rule.
  Null population (unsaturated AB19-21) measured identically. Clean_pooled
  diagnostic (above) guards intermediate/direct catalogue contamination. No
  new target selection on successor pixels.

## Figures (frozen plan; figures viewed by this agent after generation)
Fig1 maps (lag-8 row): pooled primary mean (headline), pooled primary
median (diagnostic), pooled null median, pooled bright median; common
scale set by the pooled primary median map (mean panel saturates under
single-stamp outliers, captioned). Fig2: per-detector lag-8 primary A02
(raw, mean stack with bootstrap errors and median-stack markers) and
normalised primary A02. Fig3: pooled radial profiles (primary/bright/null
median-stack profiles, primary mean profile) with the quoted lag-1, lag-2,
lag-3 and lag-4 primary median profiles as reference curves read from those
tasks median_maps npz files, the lag-6 profile read from
work/muse_lag6mapskep/median_maps_lag6.npz, and the lag-5 and lag-7 profiles
only if work/muse_lag5mapskep/median_maps_lag5.npz /
work/muse_lag7mapskep/median_maps_lag7.npz are present on kurn at figure
time (otherwise those curves are omitted and stated in the entry and fig
title). Figures are generated on kurn, copied to the agents viewer as PNG
copies only (no Mac compute), and viewed there; this viewing is recorded in
HANDOFF.md with the fig file sizes.

## Scope limits stated in advance
1087 F146 28.46223 s only; lag 8 only (lags 1-7 quoted); separated pointing
only (cumulative shift >60 arcsec); detector-block sampling rotation
confounds per-detector groups with quad/date (4-5 passing quads per
detector); integer-centre rounding blurs template by <0.5 px; predecessor
peak fluence not measured (saturation flag + kron AB); elapsed-time versus
exposure-count separation is weak in the lag ladder; intermediate-exposure
refresh is flagged only above the prior catalogue flux cut within 3 px; the
+3-quadruple same-block successor (192-204 exposures later) is explicitly
NOT the lag-8 successor measured here; quadruples A4 (step-8 gap 24.60 min)
and A15 (no pred+8 in the 988-exposure sequence) are excluded by the frozen
audit pass rule. Never pool across epochs: all 14 passing quadruples are
the same bracket sample-A design (quads.csv sample column A only), F146
only, single exposure-time class; no other epoch/filter/exposure-time
class enters.

## Machine / deliverables
1 worker, gate (this task brief): wait while 1-min load >=40 before compute,
never start at >=48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads
=1 set before numpy import (in every script and the launcher). kurn only, no
Mac compute (Mac used only for PNG viewing copies). Own folders only on
kurn: code/muse_lag8mapskep, work/muse_lag8mapskep,
skydex/muse_lag8mapskep. Retained disk footprint <=2 GB; L2 frames are
range-read over HTTP and never written to disk; stamp npz caches in work/
are the only bulk artefacts and stay under the limit. No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
Entry: claim:/reproduce: complete (every staged file named); images.figure
set; specific identifiers (entry id roman-wfi-persistence-lag8-latent-
template-maps-kepler-tile-1087, exposure ids, quads A0-A15), not generic
program strings alone; batch_count = target count (>=2). Staging limits
<=95 files, <4 MB total, <=500 KB per file, <=150 KB per image; stage script
leftover-path test written as if-grep-then-exit and proven by a planted bad
file in a scratch dry run under work/muse_lag8mapskep/ (never /tmp clones);
offline validator exit 0 in scratch.
Amendments, if any, dated below with reasons (mechanics only, pre-measurement).
