# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS at lag 2 and lag 3 — frozen rules

Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. Exposure-header audit
(00_audit_pairs.py -> work/muse_lag2mapsecliptic/pair_audit.csv),
cached predecessor catalogues' contamination flags from PR1417, and the
already-published lag-1 template tables of
`muse_eclipticpersistencemap` were used only to design the pair/target
selection and the planted levels; no lag-2/lag-3 successor pixel
statistic of any target has been looked at for this task.

## Novelty / dedup (checked 2026-12-14 on kurn)
- `muse_eclipticpersistencemap` (ecliptic 1020/1083 lag-1 template maps,
  lag 1 only; its RULES state "Lag 1 only... Lag >= 2 templates are out
  of scope (PR1417 decay brackets are quoted, not refitted)" and its
  HANDOFF lists "lag>=2 templates" under Not checked): 2D lag-1 maps per
  exposure-time class/sample S120/S294/S307/S307Q, never pooled. This
  task is the distinct lag-2/lag-3 extension of that frozen stacking
  method to the same ecliptic samples, per exposure-time class.
- PR1417 `muse_eclipticpersistence` (aperture brackets at lags 1-3,
  saturated lag2/lag1 about 0.10-0.31): forced aperture scalars only, no
  2D stacked template map, radial profile, or per-detector map amplitude
  at lag >= 2 for the ecliptic fields. Its separated-step target list
  (succ1/succ2/succ3 exposures, contam_mid1/contam_mid2 intervening
  catalogue flags) and successor catalogue-position cache are reused
  read-only; its lag-2/lag-3 aperture values are quoted as priors, not
  refitted as headlines. Lag 1 is not re-stamped here: the published
  lag-1 map amplitudes are the lag-1 reference for decay ratios.
- `muse_lag2mapsdeep`: lag-2/lag-3 template maps for the deep fields
  1049/1062/1084 only (its dedup notes every other persistencemap
  product, ecliptic included, is lag-1 only). No ecliptic lag>=2 map
  product exists there. Its frozen lag>=2 planted-level rationale
  (stack-ratio verdict) is adopted here by design, stated in advance.
- Distinct deliverable: 2D lag-2 and lag-3 latent template maps for
  ecliptic 1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE AND PER LAG,
  NEVER POOLED across samples, exposure times, or lags (S120, S294,
  S307, S307Q are never pooled with each other, including the two
  306.76 s samples; lag 2 and lag 3 are never pooled with each other,
  and lag 1 is never refitted). Separated steps only: every measured
  successor is >60 arcsec cumulative pointing shift from the
  predecessor (header audit, pair_audit.csv). The 1083 single-pointing
  stare (120 exposures at 303.187,-19.973, zero separated steps) is
  EXCLUDED and stated as excluded wherever the sample is described; no
  same-pointing repeat is used, and no stare exposure enters any pair
  (the S294 strip sample is the 1083 separated-step strip, not the stare).

## Pairs (frozen; audited from headers only, see pair_audit.csv)
The lag-2/lag-3 successors of the four PR1417 samples
(work/muse_eclipticpersistence/quads.csv, read-only): a measured
(predecessor -> lag-L successor) pair must satisfy same filter as the
predecessor, exposure time within 2% of the predecessor, and cumulative
pointing-centre shift from the predecessor > 60 arcsec. Audit result:
- S120 lag 2 passes 7/7 items, lag 3 passes 7/7 (same filter, equal
  120.17 s exptime; dt 7.7-8.0 / 10.6-10.9 min; cumulative shifts large,
  the lag-2 successor is the first exposure of the next strip tile).
- S294 lag 2 passes 5/5, lag 3 passes 5/5 (294.11 s; dt 11.1 / 16.8-16.9
  min; cumulative shifts 473 / 1414 arcsec).
- S307 lag 2 passes 7/7 (306.76 s; dt 10.85 min; cumulative shift
  237 arcsec: lag-2 successor _0004 is at pointing B like lag-1 _0003,
  the step shift lag1->lag2 is ~0, allowed as in the deep-field lag-2
  pattern). S307 lag 3 does not exist in the PR1417 sample (no succ3;
  the next exposure is the following segment at pointing A in a new
  filter): S307 lag 3 is NOT measured, stated as a coverage gap wherever
  lag-3 coverage is described. No substitute successor is used.
- S307Q lag 2 passes 7/7, lag 3 passes 7/7 (306.76 s; dt 11.9-12.3 /
  17.8-18.3 min; cumulative shifts 290 / 205 arcsec).

## Targets (frozen)
- Predecessor target rows are exactly the ecliptic lag-1 template-map
  target list (work/muse_eclipticpersistencemap/targets_all.csv,
  read-only; 5339 rows: primary saturated AB16-18, bright saturated
  AB<16, nullpop unsaturated AB19-21), carried to lag 2 (all four
  samples) and lag 3 (S120/S294/S307Q only). The orig_tid of each row is
  its row index in that lag-1 list (the PR1417-row correspondence is
  reproduced by applying the identical frozen filter/labelling of the
  lag-1 task to the PR1417 target list, asserted in 01_select.py).
  No target enters or leaves because of its lag-2/lag-3 pixels.
- Additional catalogue-only lag-L contamination exclusions (PR920/PR1417
  rules, frozen here before stamps; applied per (target, lag)):
  (a) intervening successors: for lag 2, the PR1417 contam_mid1 flag
  (lag-1 catalogue source within 3 px of the predecessor pixel with
  aper04 > 0.005*pred_kron and aper04 > 10*aper04_err); for lag 3,
  contam_mid1 OR contam_mid2 (lag-2 catalogue, same test at 3 px) — a
  bright star that sat on the pixel intervening would inject its own
  latent at this lag;
  (b) the lag-L successor catalogue itself: a source within 2.5 px of
  the predecessor pixel on the same detector passing the same flux test
  (computed in 01_select.py from the public L4 catalogues by the same
  remote column-read pattern as PR1417, before any L2 stamp is read).
  Excluded rows are counted and flagged per lag, not dropped silently.
  Primary/bright/nullpop definitions are unchanged by lag.

## Crowding covariates (frozen, per lag)
Computed in 01_select.py from the PR1417 successor catalogue x/y cache
for the lag-L successor detector-image: nearest lag-L successor
catalogue distance to the centre pixel and to each shifted pixel,
count of successor catalogue sources within 16 px of centre,
symclean3_L = all three distances > 3 px.

## Stamp measurement (frozen, identical to the ecliptic lag-1 maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each kept target at each lag
and for two shifted controls at (+37,-29) and (-29,+41) px in the SAME
lag-L successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 clipping rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-L successor catalogue
  source (PR1417 catxy cache for that image);
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, if fewer than 100 ring pixels are usable, if any pixel within
  r <= 3 px of centre is NaN/non-finite, or if >20% of stamp pixels are
  NaN. Centre and each control are judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to the ecliptic lag-1 maps, for each group defined
ALWAYS within one (lag, sample) — never pooled across samples or lags:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) — frozen headline estimator;
- signal_median = nanmedian(centre) - nanmedian(controls) — diagnostic;
- A02 = sum of signal over r <= 1.818 px, A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px, for mean and median;
- raw nJy maps and kron-normalised maps (raw / pred_kron) separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets;
- centre raw median A02 tabulated;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on mean
  A02/A04 raw and A02 normalised.
A group is MEASURED only if n_valid_centre >= 15. A measured group is
called DETECTED (positive latent template) iff ALL hold: mean A02 > 0;
mean A02 > 3 x bootstrap sigma; control-only mean A02 within 3 sigma
of zero; median-stack A02 > 0; paired-median A02 > 0. For the overall
per-(lag, sample) groups, DETECTED additionally requires the
symmetric-clean (symclean3_L) mean A02 of that (lag, sample) > 0.
Groups failing any item are reported as bracketed template limits
(mean +/- sigma, median, paired median, raw centre median), never as
detections.

## Groups and controls (frozen; mandatory)
Levels, ALWAYS within a single (lag, sample) (lags and the four samples
never pooled with each other): overall per (lag, sample, mapsample);
per-detector pooled within (lag, sample); per-filter pooled within
(lag, sample); per-item pooled within (lag, sample); per
(filter, detector) pooled within (lag, sample). Detector items rotate
in blocks of six within each sample and each item has one filter, so
detector/item/filter are partially confounded within a sample, stated
wherever such values are quoted; no hardware correction is recommended
from pooled values. Crowding splits for primary within each
(lag, sample): symclean3_L vs not; successor density within 16 px split
at that (lag, sample)'s primary median. Each split reports the same
mean/median/paired A02 estimators. Lag 1 is not re-stamped; S307 lag 3
does not exist (coverage gap above); the 1083 stare is not measured in
any group.

## Decay diagnostics (frozen, in 03_templates.py; labelled diagnostic)
- Template-amplitude ratios: per (sample, mapsample), lagL/lag1 =
  lag-L overall A02 (mean stack and, separately, median stack) divided
  by the published ecliptic lag-1 map A02 of muse_eclipticpersistencemap
  (work/muse_eclipticpersistencemap/summary.json, read-only), reported
  only where both are measured, with n for both. These are ratios of
  per-class amplitudes, never a pooled decay law across classes.
- Paired per-target diagnostic: per-target paired A02 at lag L
  (centre minus mean shifted, from the lag-L stamps) divided by the
  lag-1 paired A02 from the published lag-1 aperture scalars
  (work/muse_eclipticpersistencemap/aperture_scalars.npz, read-only, on
  the orig_tid intersection of valid targets), median reported,
  restricted to lag-1 paired A02 > 30 nJy as PR920. Diagnostic only.

## Planted latent recovery (frozen, 04_planted.py)
Adopting the muse_lag2mapsdeep frozen rationale, stated in advance:
the ecliptic lag-1 primary mean A02 values are 64-120 nJy and PR1417
gives saturated lag2/lag1 about 0.10-0.31, so lag>=2 templates are
expected at roughly 6-40 nJy, while single-stamp A02 scatter (controls
at every lag; measured in the planted images themselves) is of order
100 nJy. A single-stamp median ratio at 10-40 nJy plants is therefore
noise-dominated by construction; the frozen verdict statistic is the
stack ratio.
- Images: the first lag-L successor detector-image (sorted keys) of
  each (lag, sample): 4 lag-2 images (S120/S294/S307/S307Q) + 3 lag-3
  images (S120/S294/S307Q; S307 has no lag 3) = 7 images.
- Frozen latent-level set: expected A02 cycling 10/20/40 nJy, 6 plants
  per image (two cycles), 42 total, planted from empirical stamps
  (DQ/non-finite pixels filled 0 before scaling, no validity gate on
  the source stamp itself; expected A02 computed from the same filled
  stamp) at pixels >=25 px from any successor catalogue source,
  >=60 px from edges, DQ-clean within r <= 5 px, >=60 px from each
  other, >=12 px isolation for source stamps; recovered with the same
  stamp code, plus the unplanted A02 at the identical pixel for the
  differential diagnostic (planted minus unplanted)/expected.
- FROZEN VERDICT: PASS iff the pooled STACK ratio (mean measured /
  mean expected over all 42 frozen plants with valid recovery) is in
  [0.80, 1.25]. The pooled median ratio, per-(lag,sample) stack ratios,
  and differential medians are reported alongside, as run, pass or fail.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with median and
  stack ratios, no verdict attached.

## Figures (frozen plan)
Fig1 maps: per (lag, sample) primary MEAN maps (lag-2 rows and lag-3
rows; S307 lag-3 panel marked no coverage), common scale set from the
primary MEDIAN maps, plus nullpop mean maps for lag 2. Fig2:
per-detector mean A02 for primary per (lag, sample) (points without
error bars are unmeasured n<15 groups, flagged in tables) and per-
(lag, sample) symclean/not-symclean A02 points. Fig3: radial profiles
(primary signal mean, nullpop signal mean, primary control stack) per
(lag, sample). Fig4: decay diagnostic — overall primary A02 mean
+/- sigma at lag 2 and lag 3 per sample against the published lag-1
value (separate points per class, no pooled law), with template-ratio
values tabulated.

## Scope limits stated in advance
Same-filter, equal-exptime (within 2%), separated (>60 arcsec cumulative
shift) lag-2/lag-3 successors only; cross-filter successors,
same-pointing repeats as the predecessor-successor separation, lag >= 4
and lag-1 re-measurement are out of scope; S307 lag 3 does not exist in
the sample (coverage gap, no substitute); the 1083 stare is excluded
throughout; detector/item/filter/date/exptime partially confounded
within a sample (no hardware correction from pooled values alone);
integer-centre rounding blurs templates by <0.5 px; predecessor peak
fluence not measured (catalogue saturation flag + kron AB); elapsed
time and lag count confounded within a sample (near-constant cadence;
dt per lag stated per group from the audit); samples/exposure-time
classes and lags never pooled, so no single decay or fluence law is
fitted across classes.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag2mapsecliptic/, work/muse_lag2mapsecliptic/,
skydex/muse_lag2mapsecliptic/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (figures, presentation only, after templates,
planted test and fig1 v1 were run and viewed): fig1 v1 used a
4-column gridspec for 4 sample columns plus a colour bar, squeezing
the S307Q column off the figure, and the file exceeded the 150 KB
image limit at the dpi ladder then in use. Fig1 now uses a 5-column
gridspec (4 samples + colour bar) and the dpi ladder extends
downward until the staged figure is within the 150 KB image limit.
No statistic, threshold, group or headline number changes; the mean
stack remains the headline estimator in the tables and entry text,
and the common colour scale remains set from the primary median maps.
