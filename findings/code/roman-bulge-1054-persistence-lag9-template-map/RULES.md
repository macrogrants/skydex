# Persistence lag-9 latent TEMPLATE MAP, bulge 1054 — frozen rules

Date frozen: 2026-12-14 (kurn), BEFORE any lag-9 successor-image pixel
stamp for this task is read or stacked, and before the lag-9 successor
catalogues are read for target selection. Exposure headers
(data/index/exposures_1054.csv), the predecessor target/contamination
tables of muse_bulgepersistence, the published lag-1 bulge template
table of muse_bulgepersistencemap, the final lag-2/lag-3 bulge template
table of muse_lag2mapsbulge, the final lag-4 bulge template table of
muse_lag4mapsbulge, the final lag-5 bulge template table of
muse_lag5mapsbulge, the final lag-6 bulge template table of
muse_lag6mapsbulge, the final lag-7 bulge template table of
muse_lag7mapsbulge, the final lag-8 bulge template table of
muse_lag8mapsbulge (quoted only, see entry), and the frozen methods of muse_lag8mapsbulge
(bulge lag-8 maps, crowded controls) were used only to design the
sample; no lag-9 successor pixel statistic of any target has been
looked at for this task. The pair audit (00_audit_pairs.py ->
work/muse_lag9mapsbulge/pair_audit.csv) uses headers only and was run
before this freeze; the target selection (01_select.py) uses catalogue
contamination flags and the lag-9 successor catalogue cache built by
this task from the public Level-4 catalogues only, no pixels.

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- muse_lag8mapsbulge (roman-bulge-1054-persistence-lag8-template-map):
  lag-8-only bulge template map. Its RULES state "Lag 8 only is
  measured here; lags >=9 ... are out of scope" and its HANDOFF lists
  "lags >=9 templates" under Not checked. This task is the distinct
  lag-9-only bulge product that task left out; lags 1/2/3/4/5/6/7/8 are
  quoted from their final tables, not re-stamped.
- muse_lag7mapsbulge (roman-bulge-1054-persistence-lag7-template-map):
  lag-7-only bulge template map. Its RULES state "Lag 7 only is
  measured here; lags >=8 ... are out of scope" there.
- muse_lag6mapsbulge (roman-bulge-1054-persistence-lag6-template-map):
  lag-6-only bulge template map, lags >=7 out of scope there.
- muse_lag5mapsbulge (roman-bulge-1054-persistence-lag5-template-map):
  lag-5-only bulge template map, lags >=6 out of scope there.
- muse_lag4mapsbulge (roman-bulge-1054-persistence-lag4-template-map):
  lag-4-only bulge template map, lags >=5 out of scope there.
- muse_lag2mapsbulge (roman-bulge-1054-persistence-lag2-lag3-template-maps):
  lag-2/lag-3 bulge template maps only, lag >=4 out of scope there.
- muse_bulgepersistencemap (roman-bulge-1054-persistence-latent-template-map):
  lag-1 bulge maps only, lag>=2 out of scope there. Lag-1 numbers quoted
  for decay denominators, not re-stamped.
- muse_bulgepersistence brackets (lags 1-4): forced-aperture brackets,
  no 2D template map at any lag; quoted as priors, not refitted.
- muse_lag4mapsdeep covers lags 4-9 for deep fields 1049/1062/1084 only
  (sparse-field median ring sky, no crowded-field sky or crowding-split
  gate); not bulge 1054. muse_lag6mapskep covers Kepler 1087 only.
- Own folders code/muse_lag9mapsbulge/, work/muse_lag9mapsbulge/,
  skydex/muse_lag9mapsbulge/ verified absent on kurn before this task
  (directory listing 2026-12-14); no lag-9 bulge 1054 template-map
  product found in skydex_repo/findings listings or in the lag-8
  bulge HANDOFF/RULES (which leave lag >=9 not checked). Proceeded.

## Pairs (frozen; audited from headers only)
The 12 Sample-A sequences of muse_bulgepersistence (seqs.csv, read-only):
same filter and exposure time for predecessor and every successor,
step gaps < 5 min, detector blocks of six rotating over all 18
detectors, 60.1 s (2026-10-07/08/12) and 66.4 s (2026-09-29/30). The
lag-9 successor must be the 9th consecutive exposure after the
predecessor in the same filter block sequence (the next exposure
after the lag-8 exposure i+8 of muse_lag8mapsbulge in the exposure
index sorted by mjd_mid; 00_audit_pairs.py asserts succ1-4 of
seqs.csv are exposures i+1..i+4 and takes i+9), same filter,
exposure time equal to the predecessor (audit tolerance within 2%),
succ8-to-lag-9 step gap < 5 min, cumulative pointing shift from the
predecessor > 60 arcsec, and predecessor-to-lag-9 elapsed dt < 17 min.
Structural adaptation, recorded here BEFORE this freeze and before
any lag-9 catalogue or stamp was read: the audit form used for lags
4, 5, 6, 7 and 8 bound dt < 15 min. At lag 9 the six October
sequences S6-S11 reach dt 15.30-15.56 min (one cadence step beyond
their lag-8 dt of 13.60-13.76 min), so the verbatim 15 min bound
would exclude exactly half the sequences by date/exptime class
alone, not by any pairing failure. The dt bound is therefore raised
one step to < 17 min; every other audit criterion (same filter,
equal exptime within 2%, step gap < 5 min, cumulative shift
> 60 arcsec) is identical to lag 8. Audit result
(00_audit_pairs.py, headers only, run before this freeze): all 12
sequences pass at lag 9, cumulative shifts 2942-4538 arcsec, dt from
predecessor 13.85-15.56 min, succ8 to lag-9 gaps 1.37-1.90 min, same
filter and equal exptime in every case. Lag 9 only is measured here;
lags >=10, cross-filter successors, and same-pointing returns as
the separation are out of scope. Lags 1, 2, 3, 4, 5, 6, 7 and 8 are
not re-stamped.

## Targets (frozen)
Base pool is exactly the muse_bulgepersistencemap target pool
(read-only): Sample-A rows of work/muse_bulgepersistence/targets.csv
with contam1_25 == False, labelled primary (saturated, 16 <= AB_kron
< 18), bright (saturated, AB < 16) or nullpop (not saturated,
19 <= AB < 21); 1515 rows (214 primary, 741 bright, 560 nullpop). No
target enters because of its lag-9 pixels. A target-lag row at lag 9
is KEPT only if additionally (catalogue-only exclusions frozen here
before stamps, nearest successor source within the stated radius with
aper04 > 0.005*pred_kron and aper04 > 10*aper04_err):
- lag 9: contam9_25 == False AND contam1_3 == False AND
  contam2_3 == False AND contam3_3 == False AND contam4_3 == False
  AND contam5_3 == False AND contam6_3 == False AND
  contam7_3 == False AND contam8_3 == False (successor at lag 9
  within 2.5 px; intervening lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8
  successors within 3 px).
This is the muse_lag8mapsbulge / muse_bulgepersistence fit rule
applied at lag 9 with all eight intervening lags. contam9_25, contam8_3, contam7_3, contam6_3
and contam5_3 are recomputed by this task (01_select.py) from the
public Level-4 lag-9, lag-8, lag-7, lag-6 and lag-5 successor catalogues with the
identical nearest-source test (2.5 px at lag 9, 3 px at lags 5, 6, 7 and 8),
because the muse_bulgepersistence catalogue cache and targets.csv end
at lag 4; the test, radii and flux thresholds are unchanged. Excluded
rows are counted and flagged in targets_by_lag.csv, not dropped
silently. Crowding covariates are recomputed at the lag-9 successor
from the lag-9 catxy cache built by 01_select.py (present for all 72
lag-9 successor detector-images, all 12 sequences having passed
audit): nearest successor catalogue distance to centre and to each
shifted pixel, successor sources within 16 px of centre,
symclean3 = all three distances > 3 px, plus predecessor
pred_nneigh12 / pred_nndist.

## Stamp measurement (frozen, identical to muse_bulgepersistencemap, muse_lag2mapsbulge, muse_lag4mapsbulge, muse_lag5mapsbulge, muse_lag6mapsbulge, muse_lag7mapsbulge and muse_lag8mapsbulge)
L2 *_cal.asdf data+dq by HTTP range requests via copied calio (nothing
written to disk); nJy/pixel = conversion * pixel_area. For each kept
target-lag row and for two shifted controls at (+37,-29) and (-29,+41)
px in the SAME lag-9 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-9 successor catalogue
  source (catxy cache). The crowded-field clipped-mean sky is the
  mandatory bulge estimator here, NOT the deep-field median ring of
  muse_lag4mapsdeep;
- dq!=0 pixels are NaN; a stamp is INVALID if it crosses the image
  edge, fewer than 100 ring pixels usable, any pixel within r <= 3 px
  of centre NaN/non-finite, or >20% of stamp pixels NaN. Centre and
  each control judged independently.
Crowded-field controls are mandatory, not optional: the two shifted
controls in the same successor image, the unsaturated null population,
the symmetric-clean crowding gate, and every crowding split below are
part of the frozen headline, exactly as in muse_lag7mapsbulge.

## Stacking, amplitudes and detection (frozen; bulgepersistencemap estimators)
For the single lag (lag 9), for each group (level x sample):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) — frozen headline estimator;
- signal_median = nanmedian(centre) - nanmedian(controls) — diagnostic;
- A02 = sum of signal over r <= 1.818 px, A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px, for mean/median/control;
- raw nJy maps and kron-normalised maps separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets; centre raw median A02 tabulated;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on mean
  A02/A04 raw and A02 normalised.
A group is MEASURED only if n_valid_centre >= 15. A measured group is
DETECTED (positive latent template) iff ALL hold: mean A02 > 0; mean
A02 > 3 x bootstrap sigma; control-only mean A02 within 3 sigma of
zero; median-stack A02 > 0; paired-median A02 > 0. For pooled overall
groups, DETECTED additionally requires the symmetric-clean (lag-9
successor) mean A02 > 0 for that sample — the crowding gate from the
bulge brackets. Groups failing any item are reported as bracketed
template limits, never detections. Crowding splits (mandatory headline
caveats): for lag-9 primary — symclean3 vs not; successor density
within 16 px split at its lag-9 median; predecessor neighbours within
12 px (0 vs >=1); nearest lag-9 successor distance to centre (<=3, 3-5,
>5 px); plus the symclean pair for lag-9 bright. Each split reports the
same mean/median/paired estimators. No latent value is headlined from
a group whose crowding splits disagree in sign without stating so.
Levels: overall; per-detector pooled; per-filter; per-sequence; per
(filter, detector). Detector, sequence and filter are partially
confounded (rotating blocks of six; each sequence has one filter),
stated wherever pooled values quoted.

## Decay diagnostics (frozen; diagnostic only, never a detection input)
- Ratio-of-medians: lag9/lag1 = pooled median-stack A02 at lag 9
  divided by the published muse_bulgepersistencemap lag-1 pooled
  median-stack A02 (primary -91 nJy, bright +91 nJy, nullpop +30 nJy),
  per sample — reported with the small-denominator caveat and never
  quoted when the lag-1 denominator is within its own bootstrap sigma
  of zero without saying so. Mean-stack ratios lag9/lag1 likewise
  tabulated.
- Adjacent-lag reference (quoted, not re-stamped): pooled lag-2/lag-3
  median-stack and mean-stack A02 from the final
  muse_lag2mapsbulge templates_table.csv, pooled lag-4 values from
  the final muse_lag4mapsbulge templates_table.csv, pooled lag-5
  values from the final muse_lag5mapsbulge templates_table.csv and
  pooled lag-6 values from the final muse_lag6mapsbulge
  templates_table.csv, pooled lag-7 values from the final
  muse_lag7mapsbulge templates_table.csv, and pooled lag-8 values from the final
  muse_lag8mapsbulge templates_table.csv, quoted in the entry text.
- Paired per-target diagnostic on the intersection of targets valid at
  lag 1 (muse_bulgepersistencemap aperture_scalars.npz, read-only,
  matched by quad_id/det/x/y) and at lag 9: median of (centre-control
  A02 at lag 9) and of the per-target ratio restricted to lag-1 paired
  A02 > 30 nJy (PR920 restriction), with the count of targets passing
  the restriction stated; if that count is < 15 the ratio is reported
  as unmeasured, not as a decay measurement.
- The bulge bracket lag-4 aperture decay table and the PR920
  deep-field lag2/lag1 = 0.20 are quoted as priors, not refitted.

## Planted latent recovery (frozen; bulgepersistencemap mechanics incl. amendments v2/v3)
On the first 3 lag-9 successor detector-images (sorted keys) of the kept
lag-9 sample: empirical source stamp = highest-A02 stamp (same slice,
catalogue-excluded clipped-mean ring sky, DQ/non-finite filled 0 before
scaling, no validity gate on the source stamp per bulge amendment v2;
isolation >= 12 px per amendment v1) scaled to expected A02 of
40/80/160 nJy (frozen set, 4 per image — the same levels as the bulge
lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 frozen sets, so the differential
diagnostic is directly comparable) and, separately labelled, a bright
set at 0.001/0.003/0.01/0.03 of the source stamp A02 (4 per image).
Plants >= 25 px from any successor catalogue source, >= 60 px from
edges, DQ-clean within r <= 5 px, >= 60 px from each other. Recovered
with the same stamp code.
FROZEN VERDICT (as run, pass or fail): PASS iff the frozen-set median
recovered/expected A02 is in [0.80, 1.25]; stack ratio (mean measured /
mean expected) and bright-set verdict reported alongside. It is stated
in advance, from the bulge lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8
amendments (not from any lag-9 stamp), that absolute single-stamp A02
at these plant sites carries a crowding valley offset of thousands of
nJy, so the absolute verdict is expected to fail in crowded bulge
images; the differential diagnostic (planted minus unplanted A02 at
the identical pixel)/expected is recorded for every plant and reported
as the pipeline-response diagnostic. Neither outcome changes the
frozen band.

## Figures (frozen plan)
Fig1 maps (common scale): lag-9 primary MEAN, lag-9 primary median,
lag-9 nullpop MEAN, lag-9 primary symclean MEAN. Fig2: per-detector
mean A02 at lag 9 (primary, bright, nullpop, bootstrap errors where
measured) and the lag-9 crowding-split A02 points. Fig3: pooled radial
profiles at lag 9 (primary/bright/nullpop signal mean, primary control
stack). Figures will be viewed by the agent after generation (copied
to the Mac for viewing only, no Mac compute).

## Scope limits stated in advance
Same-filter equal-exptime consecutive lag-9 successors only; cross-
filter successors, same-pointing repeats as the separation, lag
1/2/3/4/5/6/7 re-measurement and lags >=9 are out of scope. Elapsed time
and lag count are confounded (near-constant cadence within a block;
lag-9 dt 13.85-15.56 min); detector/program/filter/date/exptime
partially confounded in pooled groups (no hardware correction from
pooled values alone). Integer-centre rounding blurs templates by
<0.5 px; predecessor peak fluence not measured (saturation flag +
kron AB). Crowded-field predecessor-pixel suppression (bulge brackets
and the lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 maps) is expected at lag 9
as at earlier lags and is the null hypothesis the null population
tests.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag9mapsbulge/, work/muse_lag9mapsbulge/,
skydex/muse_lag9mapsbulge/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.
