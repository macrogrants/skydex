# Adapted 2026-12-14 on kurn from work/muse_lag6maps1061/RULES.md (method template): lag-6 headline replaced by lag-7, lag-6 added as quoted reference; thresholds/stacking identical numbers to lag-6 (seed formula unchanged). Header audit for lag-7 (00_audit_pairs.py, headers only) was run before this freeze; no lag-7 successor stamp read.

# Persistence lag-7 latent TEMPLATE MAPS, program 1061 Sample A — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-7 successor-image pixel
stamp for this task is read or stacked, and before any lag-7
catalogue contamination flag is computed. (Exposure-header audit
00_audit_pairs.py -> work/muse_lag7maps1061/pair_audit.csv, and the
published PR1575 lag-1, muse_lag2maps1061 lag-2/lag-3,
muse_lag4maps1061 lag-4, muse_lag5maps1061 lag-5 and muse_lag6maps1061 lag-6 template values,
were used only to design the pair/target selection and the planted
levels; no lag-7 successor pixel statistic of any target has been
looked at.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- PR1575 muse_1061persistencemap (roman-1061-persistence-latent-
  template-maps): 2D lag-1 template MAPS for program 1061 Sample A.
  Its RULES/HANDOFF state lag>=2 excluded. Lag 1 is not re-stamped here.
- muse_lag2maps1061 (roman-1061-persistence-lag2-lag3-template-maps):
  lag-2/lag-3 template maps for program 1061 Sample A, same frozen
  stacking method; its RULES state lag>=4 out of scope.
- muse_lag4maps1061 (roman-1061-persistence-lag4-template-maps):
  lag-4-only template maps for program 1061 Sample A, same frozen
  stacking; its RULES state lag>=5 out of scope for that task.
- muse_lag5maps1061 (roman-1061-persistence-lag5-template-maps):
  lag-5-only template maps for program 1061 Sample A, same frozen
  stacking; its RULES state "Lag >= 6 is out of scope for this task
  (horizon: lag 5 only, as briefed)". Lag >= 6 was out of scope
  for that task.
- muse_lag6maps1061 (roman-1061-persistence-lag6-template-maps):
  lag-6-only template maps for program 1061 Sample A, same frozen
  stacking; its RULES state "Lag >= 7 is out of scope for this task
  (horizon: lag 6 only, as briefed)". This task is the distinct
  lag-7 map product that task left out: lag-7 ONLY, no
  lag-1/2/3/4/5/6 re-stamping.
- PR1418 muse_1061persistence (roman-1061-persistence-latent-
  measurement): forced APERTURE brackets at lags 1-3 for 1061
  Sample A + cross-filter Sample B. Aperture scalars, not 2D stacked
  template maps, and no lag-6 or lag-7 map. Quoted as priors, not refit.
- muse_lag4mapsdeep covers lags 4-9 for deep fields 1049/1062/1084
  only; muse_lag5mapsdeep stopped on dedup against it. muse_lag5mapskep
  and muse_lag4mapskep are Kepler 1087 only. Neither covers program
  1061. Listing of code/, work/, skydex/ muse_*1061 folders on kurn
  before this task returned only muse_lag2maps1061, muse_lag4maps1061,
  muse_lag5maps1061 and muse_lag6maps1061; no lag-7-for-1061 product.
  Own folders (code/muse_lag7maps1061, work/muse_lag7maps1061,
  skydex/muse_lag7maps1061) did not exist before this task.
  Proceeded; if a 1061 lag-7 map product appears in a later folder
  this task stops and says so.
- Distinct deliverable: the 2D lag-7 latent TEMPLATE map per
  (filter, detector) from stacked lag-7 successor stamps at the exact
  predecessor detector pixel minus stacked shifted-control stamps
  from the same successor images, with template amplitudes, radial
  profiles, bootstrap errors, a frozen null-population template at
  lag 7, lag7/lag-1 decay diagnostics against the PR1575 lag-1
  templates (and quoted lag-2, lag-3, lag-4, lag-5 and lag-6 median
  templates from muse_lag2maps1061, muse_lag4maps1061,
  muse_lag5maps1061 and muse_lag6maps1061 as adjacent-lag references), and planted
  recovery at lag>=4 flux levels through the same stamp pipeline.
  Lag 7 only; lags 1-6 are quoted, never pooled across lags.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method as PR1575/muse_lag2maps1061/
muse_lag4maps1061/muse_lag5maps1061/muse_lag6maps1061, successor extended to lag 7
(the seventh following exposure, i.e. the eighth consecutive exposure
after the predecessor). A measured (predecessor -> lag-L successor)
pair must satisfy ALL of: consecutive exposures in the program
exposure sequence (steps of one exposure each, lag = exposure count
from the predecessor), same filter as the predecessor at every step,
exposure time within 2% of the predecessor at every step, every step
gap < 15 min, and cumulative pointing-centre shift from the
predecessor > 60 arcsec (so the latent pixel looks at different sky).
- Sample A only: the 10 same-filter separated quadruples A0-A9 of
  work/muse_1061persistence/quads.csv (read-only): four consecutive
  exposures in one imaging filter (F213/F062/F106/F158/F146, two quads
  per filter), equal exptime within a quad (192.91069 s
  F213/F106/F158, 224.53539 s F062, 151.79858 s F146), detector blocks
  rotating in sixes by quad (wfi01-06, wfi07-12, wfi13-18), so all 18
  detectors incl. wfi06 are sampled at lags 1-4. Lag 7 successor = the
  eighth consecutive exposure after the predecessor (one exposure
  beyond the lag-6 successor of muse_lag6maps1061), still required to
  be in the same filter block by the frozen pair rule above.
- Header audit (00_audit_pairs.py, exposures_1061.csv; run before this
  freeze, headers only): at lag 7, 5/10 quads pass (A0 F213, A2 F062,
  A4 F106, A6 F158, A8 F146 — the first quad in each filter block,
  the same passing set as at lags 5 and 6; cumulative shift 290.3
  arcsec for A0/A4/A6/A8 and 410.4 arcsec for A2, at dt 21.85-29.13
  min for the passing quads; every step gap < 15 min). The other
  five fail the frozen rule and are excluded by design, stated here
  in advance: A1, A3, A5, A7 reach the first exposures of the next
  filter block by the eighth position (different filter), and A9
  reaches a GRISM exposure after an ~11.9-day gap. Lags 1-6 sequence
  positions verified against quads.csv / pair_audit.csv (lag-5 and
  lag-6 passing sets identical: A0/A2/A4/A6/A8). Only the five
  lag-7-passing quadruples enter this sample; no cross-filter
  successor is substituted.
- Lag 1 is not re-stamped. PR1575 lag-1 template amplitudes (published
  tables, read-only) are the lag-1 reference for decay ratios; a
  paired per-target lag7/lag-1 diagnostic uses the PR1575 aperture
  scalars (work/muse_1061persistencemap/aperture_scalars.npz,
  read-only) on the intersection of valid targets, labelled
  diagnostic. Lag-2/lag-3 median-template amplitudes from
  muse_lag2maps1061 (overall primary median-stack A02 lag2 16.3 nJy,
  lag3 7.5 nJy, read-only tables), the lag-4 median-stack template
  from muse_lag4maps1061 (overall primary median-stack A02 lag4
  9.0 nJy, read-only table) and the lag-5 median-stack template from
  muse_lag5maps1061 (overall primary median-stack A02 lag5 4.6 nJy,
  read-only table) and the lag-6 median-stack template from
  muse_lag6maps1061 (overall primary median-stack A02 lag6 2.9 nJy,
  read-only table) are quoted as the adjacent-lag references in the
  entry; lag7/lag2, lag7/lag3, lag7/lag4, lag7/lag5 and lag7/lag6
  template-median ratios are arithmetic on those quoted medians,
  labelled as such.
- Cross-filter Sample B transitions, same-pointing repeats (0.1 arcsec
  steps inside quads) and GRISM pairs: EXCLUDED (PR1418 brackets
  quoted). Lag >= 8 is out of scope for this task (horizon: lag 7
  only, as briefed).

## Targets (frozen)
- Predecessor target rows are exactly the PR1575 target list
  (work/muse_1061persistencemap/targets_all.csv, read-only): 2106 rows
  (409 PRIMARY = saturated flag image_flags bit 2 and
  16 <= AB_kron < 18; 507 BRIGHT = saturated and AB_kron < 16,
  secondary slice never pooled into the primary; 1190 NULLPOP = not
  saturated and 19 <= AB_kron < 21, capped at 30 per (filter,detector)
  in PR1575), isolated, lag-1 successor-catalogue contamination flag
  false. Restricted to the five lag-7-passing quadruples (A0/A2/A4/
  A6/A8) by the frozen pair rule above — this restriction is from
  exposure headers only, and no target enters or leaves because of its
  lag-7 pixels.
- Additional catalogue-only lag-7 contamination exclusions (PR920
  rules, frozen here before stamps; computed in 01_select.py from
  public L4 catalogues by range reads): exclude a target from the
  lag-7 sample if (a) the lag-7 successor catalogue (same detector)
  has a source within 2.5 px of the predecessor pixel with
  aper04 > 0.005*pred_kron and aper04 > 10*aper04_err, or (b) ANY
  intervening successor catalogue (lags 1, 2, 3, 4, 5 and 6, each at its
  own exposure in the quad sequence) has a source within 3 px passing
  the same flux test (a bright star that sat on the pixel intervening
  would inject its own latent into lag 7). Excluded rows are counted
  and flagged, not dropped silently.

## Stamp measurement (frozen; identical to PR1575 stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion *
pixel_area. For each target at lag 7 and for two shifted controls at
(+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in
  PR1575);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding
  dq!=0 and non-finite pixels; stamp -= sky; units nJy/pixel;
  dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring pixels
  usable, any pixel within r<=3 px of centre NaN/non-finite, or >20%
  of stamp pixels NaN. Centre and controls judged independently.
Raw stamps and kron-normalised stamps both retained in work/ (not
staged).

## Stacking and amplitudes (frozen; identical estimators to PR1575)
For lag 7 (never pooled with any other lag) and group (overall per
sample; per filter pooled over detectors per sample; per detector
pooled over filters per sample; per (filter,detector) per sample; AB
sub-slices pooled):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214+len(idx) as PR1575,
  200 resamples; a resampled target carries its valid control
  stamps), 1-sigma on A02/A04 (raw and kron-normalised).
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule (per group): DETECTED iff A02 > 3*sigma_boot
  AND control-only A02 within 3*sigma_boot of zero (mean stack).
  Otherwise reported as a limit (A02 +/- sigma_boot), not a detection.
- Headline per-detector and per-filter amplitudes = normalised A02
  (fraction of pred kron) of the PRIMARY sample; raw nJy A02 tabulated
  alongside. Median AB / kron mix tabulated per group.
- Decay ratios (diagnostic, from template amplitudes): lag7/lag-1 =
  median-stack A02 at lag 7 divided by PR1575 median-stack A02 at
  lag 1, per overall/filter/detector group; paired per-target median
  of (centre-control A02 at lag 7)/(centre-control A02 at lag 1) on
  the valid intersection, restricted to lag-1 paired A02 > 30 nJy as
  PR920. Lag7/lag2, lag7/lag3, lag7/lag4, lag7/lag5 and lag7/lag6
  template-median ratios use the quoted muse_lag2maps1061,
  muse_lag4maps1061, muse_lag5maps1061 and muse_lag6maps1061 overall/filter median
  stacks directly.

## Planted latent recovery (frozen)
Empirical stamps from the brightest isolated catalogue source in the
same image (outer-ring sky subtracted via extract(); DQ/non-finite
pixels set to 0 only inside the source stamp before scaling; expected
A02 from that filled stamp; catalogue positions from the lag-7
successor catalogues read in 01_select.py, cached under this task's
work/catxy/, own folder only), planted at pixels with no catalogue
source within 30 px, DQ clean within r<=5 px of plant centre, >30 px
from edges, plants >=60 px apart. Images: the first 3 lag-7 successor
detector-images (sorted keys) of the kept lag-7 sample.
- Frozen latent-level set at lag>=4 levels: expected A02 cycling
  10/20/40 nJy (the same levels as muse_lag2maps1061/muse_lag4maps1061/
  muse_lag5maps1061/muse_lag6maps1061, kept identical so the stack-ratio statistic is
  comparable across lags; the lag>=2 expectations are of order
  10 nJy — PR1575 lag-1 pooled primary median template 57.1 nJy,
  muse_lag2maps1061 lag-2 / lag-3, muse_lag4maps1061 lag-4 and
  muse_lag5maps1061 lag-5 and muse_lag6maps1061 lag-6 overall primary
  median stacks 16.3 / 7.5 / 9.0 / 4.6 / 2.9 nJy — so a lag-7
  expectation is at or below the lag-6 level), 4 plants per
  image, 12 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 12 frozen plants) is in
  [0.80, 1.25]. The pooled median ratio is reported regardless.
  Rationale frozen in advance (identical to muse_lag2maps1061,
  muse_lag4maps1061, muse_lag5maps1061 and muse_lag6maps1061): PR1575 measured
  single-stamp scatter of order 50 nJy in these (152-225 s) images,
  larger than a 10-40 nJy lag-7 plant, so a single-stamp median ratio
  at these levels is noise-dominated by construction; the stack
  ratio is the level-recovery statistic at lag>=7 levels. A FAIL is
  reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as in PR1575.

## Figures (frozen plan)
Fig1 maps: lag-7 pooled primary MEAN (headline), primary median,
nullpop mean, bright mean; common colour scale in nJy/pixel set by
the lag-7 pooled primary median map. Fig2: per-detector lag-7 primary
A02 (normalised top, raw primary/bright/null bottom) with bootstrap
errors and median-stack markers. Fig3: pooled radial profiles at
lag 7 (primary signal, bright and null signals, lag-7 primary
control stack, median-stack profile dotted).

## Scope limits stated in advance
Same-filter equal-exptime separated successors only (Sample A quads,
lag 7 = eighth consecutive exposure, five of ten quads pass the frozen
pair rule at lag 7 — one quad per filter (A0/A2/A4/A6/A8, 1048 of the
2106 PR1575 rows), so per-detector groups confound quad/date/filter
even more strongly than at lag 6: wfi07-12 are sampled in only the
single F106 quad A4, wfi01-06 in A0 (F213) and A6 (F158), wfi13-18 in
A2 (F062) and A8 (F146); per-detector measured counts will be small
and many groups will fall below n>=15);
cross-filter Sample B, lag-1/2/3/4/5/6 re-measurement, lag>=8,
same-pointing repeats as predecessor-successor separation and GRISM
pairs excluded; detector blocks rotate so each detector is sampled in
only 3-4 of the 10 quads at lags 1-4 and in one or two of the five
lag-7-passing quads (filter pooled per detector mixes 152-225 s
exposure times; no hardware correction from pooled values alone);
per-(filter,detector) primary groups mostly below n>=15 (PR1575
counts); integer-centre rounding blurs templates by <0.5 px;
predecessor peak fluence not measured (catalogue saturation flag +
kron AB, as PR920/PR1418/PR1575); elapsed time and lag count
confounded (near-constant cadence within a quad; lag-7 dt
21.85-29.13 min for the five passing quads, stated per lag); six
intervening exposures can contribute their own latents to the same
pixel (guarded by the frozen intervening-catalogue exclusion, but not
by any pixel-level separation).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only on kurn: code/muse_lag7maps1061,
work/muse_lag7maps1061, skydex/muse_lag7maps1061. No Mac compute. No
git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendments: none at freezing time.
