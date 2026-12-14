# Persistence lag-2/lag-3 latent TEMPLATE MAPS, program 1061 Sample A — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked, and before any lag-2/lag-3
catalogue contamination flag is computed. (Exposure-header audit
00_audit_pairs.py -> work/muse_lag2maps1061/pair_audit.csv, and the
published PR1575 lag-1 template tables / PR1418 bracket values, were
used only to design the pair/target selection and the planted levels;
no lag-2/lag-3 successor pixel statistic of any target has been looked
at.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- PR1575 muse_1061persistencemap (roman-1061-persistence-latent-template-
  maps): 2D lag-1 template MAPS for program 1061 Sample A. Its RULES and
  HANDOFF state lag>=2 excluded ("lag>=2 ... EXCLUDED from the headline
  maps by design", "Not checked: ... lag>=2 maps"). This task is the
  lag-2/lag-3 extension of that frozen stacking method: a distinct
  product, not a re-run of the lag-1 maps.
- PR1418 muse_1061persistence (roman-1061-persistence-latent-measurement):
  forced APERTURE brackets at lags 1-3 for 1061 Sample A + cross-filter
  Sample B (Sample A lag2/lag1 paired ratio 0.296). Aperture scalars, not
  2D stacked template maps. Quoted as priors, not refit as the headline.
- muse_lag2mapsdeep publishes the lag>=2 map product for the deep fields
  1049/1062/1084 only (its RULES note lag>=2 maps for the remaining
  persistencemap programs, incl. 1061, as open). Grep of code/, work/,
  skydex/ muse_*persist* and muse_*lag* folders and skydex_repo findings
  for a 1061 lag>=2 template-map product returned none. Own folders did
  not exist before this task. Proceeded; if a 1061 lag>=2 map product
  appears in a later folder this task stops and says so.
- Distinct deliverable: 2D lag-2 and lag-3 latent TEMPLATE maps per
  (lag, filter, detector) from stacked successor stamps at the exact
  predecessor detector pixel minus stacked shifted-control stamps from
  the same successor images, with template amplitudes, radial profiles,
  bootstrap errors, a frozen null-population template per lag, lag2/lag1
  and lag3/lag1 decay ratios of the template amplitudes against the
  PR1575 lag-1 templates, and planted recovery at lag>=2 flux levels
  through the same stamp pipeline.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method as PR1575, successors extended to lag 2/3.
A measured (predecessor -> lag-L successor) pair must satisfy ALL of:
consecutive exposures in the program exposure sequence (steps of one
exposure each, lag = exposure count from the predecessor), same filter
as the predecessor at every step, exposure time within 2% of the
predecessor at every step, every step gap < 15 min, and cumulative
pointing-centre shift from the predecessor > 60 arcsec (so the latent
pixel looks at different sky).
- Sample A only: the 10 same-filter separated quadruples A0-A9 of
  work/muse_1061persistence/quads.csv (read-only): four consecutive
  exposures in one imaging filter (F213/F062/F106/F158/F146, two quads
  per filter), equal exptime within a quad (192.91069 s F213/F106/F158,
  224.53539 s F062, 151.79858 s F146), detector blocks rotating in sixes
  by quad (wfi01-06, wfi07-12, wfi13-18), so all 18 detectors incl.
  wfi06 are sampled. Lag 2 successor = third exposure of the quad,
  lag 3 successor = fourth exposure.
- Header audit (00_audit_pairs.py, exposures_1061.csv): all 10 quads
  pass for BOTH lags (same filter, equal exptime, cumulative shift
  pred->lag2 205.1-205.2 arcsec at dt 6.16-8.59 min; pred->lag3
  205.1 arcsec for the two F062 quads and 410.4 arcsec otherwise, at
  dt 9.48-12.59 min; every step gap < 15 min).
- Lag 1 is not re-stamped. PR1575 lag-1 template amplitudes (published
  tables, read-only) are the lag-1 reference for decay ratios; a paired
  per-target lagL/lag-1 diagnostic uses the PR1575 aperture scalars
  (work/muse_1061persistencemap/aperture_scalars.npz, read-only) on the
  intersection of valid targets, labelled diagnostic.
- Cross-filter Sample B transitions, same-pointing repeats (0.1 arcsec
  steps inside quads) and GRISM pairs: EXCLUDED (PR1418 brackets quoted).

## Targets (frozen)
- Predecessor target rows are exactly the PR1575 target list
  (work/muse_1061persistencemap/targets_all.csv, read-only): 2106 rows
  (409 PRIMARY = saturated flag image_flags bit 2 and 16 <= AB_kron < 18;
  507 BRIGHT = saturated and AB_kron < 16, secondary slice never pooled
  into the primary; 1190 NULLPOP = not saturated and 19 <= AB_kron < 21,
  capped at 30 per (filter,detector) in PR1575), isolated, lag-1
  successor-catalogue contamination flag false. No target enters or
  leaves because of its lag-2/lag-3 pixels. Primary/bright/nullpop
  definitions are unchanged by lag.
- Additional catalogue-only lag-L contamination exclusions (PR920 rules,
  frozen here before stamps; computed in 01_select.py from public L4
  catalogues by range reads): for lag L, exclude a target from the
  lag-L sample if (a) the lag-L successor catalogue (same detector) has
  a source within 2.5 px of the predecessor pixel with aper04 >
  0.005*pred_kron and aper04 > 10*aper04_err, or (b) any intervening
  successor catalogue (lag 1 for lag 2; lags 1-2 for lag 3) has a source
  within 3 px passing the same flux test (a bright star that sat on the
  pixel intervening would inject its own lag-1 latent into this lag).
  Excluded rows are counted and flagged, not dropped silently.

## Stamp measurement (frozen; identical to PR1575 stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion * pixel_area.
For each target at each lag and for two shifted controls at (+37,-29)
and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in PR1575);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel; dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring pixels
  usable, any pixel within r<=3 px of centre NaN/non-finite, or >20%
  of stamp pixels NaN. Centre and controls judged independently.
Raw stamps and kron-normalised stamps both retained in work/ (not staged).

## Stacking and amplitudes (frozen; identical estimators to PR1575)
For each lag (2 and 3 separately, never pooled across lags) and group
(overall per sample; per filter pooled over detectors per sample; per
detector pooled over filters per sample; per (filter,detector) per
sample; AB sub-slices pooled):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214+len(idx) as PR1575, 200
  resamples; a resampled target carries its valid control stamps),
  1-sigma on A02/A04 (raw and kron-normalised).
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes). PR1575
  catalogue counts imply most per-(filter,detector) primary groups will
  again be below threshold (median 7 targets per group at lag 1); that
  coverage gap is a stated outcome, not a reason to lower the threshold.
- Frozen detection rule (per group): DETECTED iff A02 > 3*sigma_boot AND
  control-only A02 within 3*sigma_boot of zero (mean stack). Otherwise
  reported as a limit (A02 +/- sigma_boot), not a detection.
- Headline per-detector and per-filter amplitudes = normalised A02
  (fraction of pred kron) of the PRIMARY sample; raw nJy A02 tabulated
  alongside. Median AB / kron mix tabulated per group.
- Decay ratios (diagnostic, from template amplitudes): lagL/lag-1 =
  median-stack A02 at lag L divided by PR1575 median-stack A02 at lag 1,
  per overall/filter/detector group; paired per-target median of
  (centre-control A02 at lag L)/(centre-control A02 at lag 1) on the
  valid intersection, restricted to lag-1 paired A02 > 30 nJy as PR920.

## Planted latent recovery (frozen)
Empirical stamps from the brightest isolated catalogue source in the
same image (outer-ring sky subtracted via extract(); DQ/non-finite
pixels set to 0 only inside the source stamp before scaling; expected
A02 from that filled stamp; catalogue positions from the prior bracket
agent's catxy cache, read-only), planted at pixels with no catalogue
source within 30 px, DQ clean within r<=5 px of plant centre, >30 px
from edges, plants >=60 px apart. Images: the first 3 lag-2 successor
detector-images (sorted keys) of the kept lag-2 sample.
- Frozen latent-level set at lag>=2 levels: expected A02 cycling
  10/20/40 nJy (the PR1575 lag-1 pooled median template is 57 nJy and
  the PR1418 bracket lag2/lag1 ratio is 0.296, so lag-2 expectations are
  of order 10-20 nJy), 4 plants per image, 12 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 12 frozen plants) is in
  [0.80, 1.25]. The pooled median ratio is reported regardless.
  Rationale frozen in advance: PR1575 measured single-stamp scatter
  50.5 nJy in these (152-225 s) images, larger than a 10-40 nJy lag>=2
  plant, so a single-stamp median ratio at these levels is
  noise-dominated by construction; the stack ratio is the
  level-recovery statistic at lag>=2 levels (as muse_lag2mapsdeep).
  A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the original
  median-ratio band [0.80, 1.25] as in PR1575.

## Figures (frozen plan)
Fig1 maps: per lag (2 top, 3 bottom) pooled primary MEAN (headline),
primary median, nullpop mean, bright mean; common colour scale in
nJy/pixel set by the lag-2 pooled primary median map. Fig2: per-detector
lag-2 and lag-3 primary A02 (normalised top, raw primary/bright/null +
lag3 primary bottom) with bootstrap errors, median-stack markers.
Fig3: pooled radial profiles by lag (primary signal at each lag, bright
and null signals, primary control stack, median-stack profiles dotted).

## Scope limits stated in advance
Same-filter equal-exptime separated successors only (Sample A quads);
cross-filter Sample B, lag-1 re-measurement, lag>=4, same-pointing
repeats as predecessor-successor separation and GRISM pairs excluded;
detector blocks rotate so each detector is sampled in only 3-4 of the
10 quads and per-detector groups confound quad/date/filter (filter
pooled per detector mixes 152-225 s exposure times; no hardware
correction from pooled values alone); per-(filter,detector) primary
groups mostly below n>=15 (PR1575 counts); integer-centre rounding
blurs templates by <0.5 px; predecessor peak fluence not measured
(catalogue saturation flag + kron AB, as PR920/PR1418/PR1575); elapsed
time and lag count confounded (near-constant cadence within a quad;
lag-2 dt 6.2-8.6 min, lag-3 dt 9.5-12.6 min, stated per lag).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only on kurn: code/muse_lag2maps1061,
work/muse_lag2maps1061, skydex/muse_lag2maps1061. No Mac compute. No
git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendments: none at freezing time.

Amendment 2026-12-14 (bundle mechanics only, after first staging-size check): tables.txt in the staged bundle is a slimmed concat (diagnostic columns dropped, values rounded) to meet the 500 KB per-file staging limit; full CSVs remain in work/ and are rebuilt by the scripts. No statistic, threshold, group definition or headline number changes.

Amendment 2026-12-14 (entry-generator mechanics only, before staging): token replacement in 06_entry.py now runs longest-token-first; two tokens were prefixes of others (VAL_DEC2P/VAL_DEC3P inside VAL_DEC2PN/VAL_DEC3PN, VAL_AB2_B15 inside VAL_AB2_B1516) and left stray suffixes in two prose lines. Regenerated entry only; no statistic changes.
