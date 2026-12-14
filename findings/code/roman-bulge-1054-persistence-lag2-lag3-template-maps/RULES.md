# Persistence lag-2/lag-3 latent TEMPLATE MAPS, bulge 1054 — frozen rules

Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. Exposure headers (data/index/
exposures_1054.csv), the predecessor target/contamination tables of
muse_bulgepersistence, the published lag-1 bulge template table of
muse_bulgepersistencemap, and the frozen methods of muse_lag2mapsdeep
(deep-field lag-2/lag-3 maps) and muse_bulgepersistencemap (bulge lag-1
maps) were used only to design the sample; no lag-2/lag-3 successor pixel
statistic of any target has been looked at for this task. The pair audit
(00_audit_pairs.py -> work/muse_lag2mapsbulge/pair_audit.csv) uses headers
only and is run before the stack.

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- muse_bulgepersistencemap (roman-bulge-1054-persistence-latent-template-map):
  2D lag-1 template maps for bulge 1054 only. Its RULES state "Lag >= 2
  templates are out of scope (the bulge bracket decay table is quoted, not
  refitted)" and its HANDOFF lists "lag>=2 templates" under Not checked.
  This task is the distinct lag-2/lag-3 extension of that frozen bulge
  stacking method; lag 1 is not re-stamped.
- muse_bulgepersistence (bulge brackets, lags 1-4): forced-APERTURE
  brackets, no 2D template map at any lag; its lag-2/lag-3 aperture values
  are quoted as priors, not refitted.
- muse_lag2mapsdeep: lag-2/lag-3 template maps for deep fields
  1049/1062/1084 only (median ring sky, sparse fields); not bulge 1054,
  and its method has no crowded-field sky or crowding-split gate.
- muse_lag2mapskep covers Kepler 1087 lag>=2 maps only.
- Grep (2026-12-14) of skydex_repo/findings for any bulge/1054 lag-2 or
  lag-3 template-map entry, and of all muse_*lag2* / muse_*persist*
  folders: no bulge 1054 lag>=2 map product exists; no
  code/muse_lag2mapsbulge folder existed before this task. Proceeded.

## Pairs (frozen; audited from headers only)
The 12 Sample-A sequences of muse_bulgepersistence (seqs.csv, read-only):
same filter and exposure time for predecessor and every successor,
step gaps < 5 min, detector blocks of six rotating over all 18 detectors,
60.1 s (2026-10-07/08/12) and 66.4 s (2026-09-29/30). A lag-L successor
(L=2,3) must be the L-th consecutive exposure after the predecessor in
the same filter block sequence (succL_exp of seqs.csv), same filter,
exposure time equal to the predecessor, and cumulative pointing shift
from the predecessor > 60 arcsec (lag-1->lag-2 step shifts of ~0 arcsec
in the 2026-09 blocks are allowed, as in muse_lag2mapsdeep). Audit result
(expected; 00_audit_pairs.py must reproduce it): all 12 sequences pass
for BOTH lag 2 and lag 3 — cumulative shifts 473-1511 arcsec at lag 2
and 1416-1511 arcsec at lag 3 (2026-10 blocks) / 1471 arcsec (2026-09
blocks), dt from predecessor 3.3-3.6 min at lag 2 and 4.9-5.3 min at
lag 3. Headline pooled groups are per lag (lag 2 and lag 3 never pooled
together). Lag 4 is out of scope (bulge bracket decay table quoted).

## Targets (frozen)
Base pool is exactly the muse_bulgepersistencemap target pool (read-only):
Sample-A rows of work/muse_bulgepersistence/targets.csv with
contam1_25 == False, labelled primary (saturated, 16 <= AB_kron < 18),
bright (saturated, AB < 16) or nullpop (not saturated, 19 <= AB < 21);
1515 rows (214 primary, 741 bright, 560 nullpop). No target enters
because of its lag-2/lag-3 pixels. For each lag L=2,3 a target-lag row
is KEPT only if additionally (catalogue-only exclusions frozen here
before stamps, from the predecessor tables, nearest successor source
within the stated radius with aper04 > 0.005*pred_kron and
aper04 > 10*aper04_err):
- lag 2: contam2_25 == False AND contam1_3 == False (successor at lag 2
  within 2.5 px; intervening lag-1 successor within 3 px);
- lag 3: contam3_25 == False AND contam1_3 == False AND
  contam2_3 == False (successor at lag 3 within 2.5 px; intervening
  lag-1/lag-2 successors within 3 px).
This is the muse_lag2mapsdeep / muse_bulgepersistence fit rule
(04_fit.py lines 25-26) applied to the bulgepersistencemap pool.
Excluded rows are counted and flagged in targets_by_lag.csv, not dropped
silently. Expected kept counts from the catalogue flags alone (audit,
before stamps): lag 2 = 1389 (194 primary, 701 bright, 494 nullpop),
lag 3 = 1305 (185 primary, 675 bright, 445 nullpop); 72 successor
detector-images per lag. Crowding covariates are recomputed at the
lag-L successor from the muse_bulgepersistence catxy cache (read-only;
present for all 144 lag-2/lag-3 successor detector-images): nearest
successor catalogue distance to centre and to each shifted pixel,
successor sources within 16 px of centre, symclean3 = all three
distances > 3 px, plus predecessor pred_nneigh12 / pred_nndist.

## Stamp measurement (frozen, identical to muse_bulgepersistencemap)
L2 *_cal.asdf data+dq by HTTP range requests via copied calio (nothing
written to disk); nJy/pixel = conversion * pixel_area. For each kept
target-lag row and for two shifted controls at (+37,-29) and (-29,+41) px
in the SAME lag-L successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds, MAD-based)
  of ring pixels 16 <= r < 20.5 px, excluding dq!=0, non-finite, and
  pixels within 3 px of any lag-L successor catalogue source (catxy
  cache). The crowded-field clipped-mean sky is the bulge frozen
  estimator, NOT the deep-field median ring of muse_lag2mapsdeep;
- dq!=0 pixels are NaN; a stamp is INVALID if it crosses the image edge,
  fewer than 100 ring pixels usable, any pixel within r <= 3 px of
  centre NaN/non-finite, or >20% of stamp pixels NaN. Centre and each
  control judged independently.

## Stacking, amplitudes and detection (frozen; bulgepersistencemap estimators)
For each group (level x lag x sample):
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
groups (per lag x sample), DETECTED additionally requires the
symmetric-clean (lag-L successor) mean A02 > 0 for that lag/sample —
the crowding gate from the bulge brackets, applied per lag.
Groups failing any item are reported as bracketed template limits,
never detections. Crowding splits (mandatory headline caveats, per lag):
for lag-L primary — symclean3 vs not; successor density within 16 px
split at its lag-L median; predecessor neighbours within 12 px (0 vs
>=1); nearest lag-L successor distance to centre (<=3, 3-5, >5 px);
plus the symclean pair for lag-L bright. Each split reports the same
mean/median/paired estimators. No latent value is headlined from a
group whose crowding splits disagree in sign without stating so.
Levels: overall per (lag, sample); per-detector pooled per (lag,
sample); per-filter; per-sequence; per (filter, detector). Detector,
sequence and filter are partially confounded (rotating blocks of six;
each sequence has one filter), stated wherever pooled values quoted.

## Decay diagnostics (frozen; diagnostic only, never a detection input)
- Ratio-of-medians: lagL/lag1 = pooled median-stack A02 at lag L divided
  by the published muse_bulgepersistencemap lag-1 pooled median-stack
  A02 (primary -91 nJy, bright +91 nJy, nullpop +30 nJy), per sample —
  reported with the small-denominator caveat and never quoted when the
  lag-1 denominator is within its own bootstrap sigma of zero without
  saying so. Mean-stack ratios lagL/lag1 likewise tabulated.
- Paired per-target diagnostic on the intersection of targets valid at
  lag 1 (muse_bulgepersistencemap aperture_scalars.npz, read-only,
  matched by quad_id/det/x/y) and at lag L: median of
  (centre-control A02 at lag L) and of the per-target ratio restricted
  to lag-1 paired A02 > 30 nJy (PR920 restriction), with the count of
  targets passing the restriction stated; if that count is < 15 the
  ratio is reported as unmeasured, not as a decay measurement.
- The bulge bracket lag-2/lag-3 aperture decay table and the PR920
  deep-field lag2/lag1 = 0.20 are quoted as priors, not refitted.

## Planted latent recovery (frozen; bulgepersistencemap mechanics incl. amendments v2/v3)
On the first 3 lag-2 successor detector-images (sorted keys) of the kept
lag-2 sample: empirical source stamp = highest-A02 stamp (same slice,
catalogue-excluded clipped-mean ring sky, DQ/non-finite filled 0 before
scaling, no validity gate on the source stamp per bulge amendment v2;
isolation >= 12 px per amendment v1) scaled to expected A02 of
40/80/160 nJy (frozen set, 4 per image — the same levels as the bulge
lag-1 frozen set, so the differential diagnostic is directly comparable)
and, separately labelled, a bright set at 0.001/0.003/0.01/0.03 of the
source stamp A02 (4 per image). Plants >= 25 px from any successor
catalogue source, >= 60 px from edges, DQ-clean within r <= 5 px,
>= 60 px from each other. Recovered with the same stamp code.
FROZEN VERDICT (as run, pass or fail): PASS iff the frozen-set median
recovered/expected A02 is in [0.80, 1.25]; stack ratio (mean measured /
mean expected) and bright-set verdict reported alongside. It is stated
in advance, from the bulge lag-1 amendments (not from any lag>=2 stamp),
that absolute single-stamp A02 at these plant sites carries a crowding
valley offset of thousands of nJy, so the absolute verdict is expected
to fail in crowded bulge images; the differential diagnostic
(planted minus unplanted A02 at the identical pixel)/expected is
recorded for every plant and reported as the pipeline-response
diagnostic. Neither outcome changes the frozen band.

## Figures (frozen plan)
Fig1 maps (common scale): lag-2 primary MEAN, lag-2 primary median,
lag-2 nullpop MEAN, lag-3 primary MEAN, lag-3 primary median, lag-3
nullpop MEAN, lag-2 primary symclean MEAN, lag-3 primary symclean MEAN.
Fig2: per-detector mean A02 for lag 2 and lag 3 (primary, bright,
nullpop, bootstrap errors where measured) and the per-lag crowding-split
A02 points. Fig3: pooled radial profiles per lag (primary/bright/nullpop
signal mean, primary control stack).

## Scope limits stated in advance
Same-filter equal-exptime consecutive successors only; cross-filter
successors, same-pointing repeats as the separation, lag 1
re-measurement and lag >= 4 are out of scope. Elapsed time and lag count
are confounded (near-constant cadence within a block; lag-2 dt ~3.3-3.6
min, lag-3 dt ~4.9-5.3 min); detector/program/filter/date/exptime
partially confounded in pooled groups (no hardware correction from
pooled values alone). Integer-centre rounding blurs templates by
<0.5 px; predecessor peak fluence not measured (saturation flag + kron
AB). Crowded-field predecessor-pixel suppression (bulge brackets) is
expected at lag>=2 as at lag 1 and is the null hypothesis the null
population tests.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag2mapsbulge/, work/muse_lag2mapsbulge/,
skydex/muse_lag2mapsbulge/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.
