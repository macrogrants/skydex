# Persistence lag-5 latent TEMPLATE MAPS, LMC fields 1006/1018 — frozen rules
Date frozen: 2026-12-14 (kurn), BEFORE any lag-5 successor-image pixel
stamp for this task is read or stacked, and before target selection for
lag 5. (Exposure-header inventory, catalogue-file existence counts in
data/index/keys.tsv, and the published lag-1/lag-2/lag-4 tables were used
only to design the pair/target selection and planted levels; no lag-5
successor pixel statistic of any target has been looked at. The audit
script is code/muse_lag5mapslmc/00_audit_pairs.py, outputs
work/muse_lag5mapslmc/pair_audit.csv and audit_summary.txt.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- roman-lmc-persistence-latent-template-maps (muse_lmcpersistencemap,
  lag-1 maps complete, quantified null): 2D lag-1 maps for 1006/1018.
  Its RULES/entry state lag>=2 excluded. Lag 1 is the reference here,
  not re-stamped.
- muse_lag2mapslmc (lag-2/lag-3 LMC maps): its RULES scope states
  "lag>=4 and lag-1 re-measurement are out of scope". This task is
  the distinct lag-5-only LMC product it left out.
- muse_lag4mapslmc (wave 48, in progress at freeze time): lag-4 ONLY
  for LMC 1006/1018 (its RULES state "lag>=5 ... out of scope").
  Its HANDOFF/RULES were read read-only; no lag-4 stamp of this task
  is re-used and no lag-5 product from it exists.
- muse_lag4mapsdeep (wave 47): lag-4..9 maps for deep fields
  1049/1062/1084 only, disjoint fields. muse_lag5mapsdeep stopped
  as duplicate of that product (deep fields only, no LMC scope).
  Parallel wave-49/50 lag-5 agents cover Kepler/bulge/M13/1061/1007/
  1043/ecliptic fields only.
- PR920 roman-wfi-persistence-decay-law: forced APERTURE medians at
  lags 1-3 for deep fields 1049/1084 only. No LMC lag-5 measurement,
  no 2D map at lag 5 for LMC. Quoted as prior, not refit.
- Grep (2026-12-14) of skydex_repo/findings and of muse_lag5mapslmc
  neighbourhood folders for lag-5 LMC products returned nothing;
  progress-muse.md contains only the wave-50 launch line for this
  task. NO LMC lag-5 template-map product exists. Proceeded; if one
  appears in a later folder this task stops and says so.

## Separated lag-5 pair audit (headers only, frozen outcome)
Criteria: consecutive exposures in the program sequence, same filter
as predecessor, exptime within 2%, every step gap <15 min, cumulative
pointing shift from predecessor >60 arcsec.
- Program 1006: 744 exposures, 8 filters x 93, 66.41 s (60.09 s F146),
  step shifts median 66.8 arcsec. All-pred lag-5 windows: 664/739 pass.
  Frozen 16 lag-1 pairs (earliest two separated pairs per filter,
  work/muse_lmcpersistencemap/pairs_selected.csv grp=1006): 16/16 pass
  at lag 5 (cumulative shift 285.9-333.9 arcsec, dt 9.05-9.79 min,
  step gaps 1.79-2.10 min, all same filter / equal exptime).
- Program 1018: 865 F146 exposures, three segments (216 + 1 tile jump
  + 648) at different pointings/rolls. Within-segment shifts median
  0.30 arcsec = same pointing (latent under star, inseparable, excluded
  by design). All-pred lag-5 windows: 0/860 pass. Separated transition
  windows fail the rule: segA-last-4 -> tile jump at lag 5 fails eqx
  (66.41 -> 18.97 s); windows crossing tile-jump -> segment B fail
  every-step-gap (12.0 days) and/or eqx; tile-jump pred at lag 5 fails
  eqx+gaps. Program 1018 therefore has NO qualifying separated lag-5
  pair and is NOT measured at lag 5: a stated coverage gap. No 1018
  successor stamp is read. No cross-filter / unequal-exptime /
  long-gap successor is substituted.
- Catalogue inventory (keys.tsv only): all lag-1..5 successor
  catalogues for the 16 frozen 1006 pairs, all 18 detectors, exist
  (0 missing of 1008 det-exp checks over 56 successor exposures).

## Pairs (frozen)
- 1006 (only measured program): exact 16 lag-1 pairs of
  muse_lmcpersistencemap; lag-5 successor = pred+5 in the 1006
  sequence (audit above). Headline pooled = program 1006, lag 5 only.
- 1018: zero qualifying lag-5 pairs (0/860). Stated gap.
- Lag 1 is not re-stamped; lags 2-4 are not re-stamped here either
  (muse_lag2mapslmc / muse_lag4mapslmc products, quoted only where
  published/in hand). Published lag-1 tables
  (work/muse_lmcpersistencemap, read-only) are the lag-1 reference
  for decay ratios; paired diagnostic uses its aperture scalars
  (aperture_scalars.npz, read-only).

## Targets (frozen; identical to lag-1/lag-2/lag-4 LMC maps)
- Predecessor rows exactly muse_lmcpersistencemap targets_all.csv
  restricted grp==1006 (10296 rows: 5976 primary saturated AB16-18,
  4320 nullpop unsaturated AB19-21 capped 30/(filter,detector));
  tid = original row index. No target enters/leaves due to lag-5 pixels.
- Catalogue-only lag-5 contamination exclusions (frozen now): exclude
  if (a) lag-5 successor catalogue (same detector) has a source within
  2.5 px of predecessor pixel with aper04 > 0.005*pred_kron and
  aper04 > 10*aper04_err, or (b) ANY intervening successor catalogue
  (lags 1,2,3,4; each pred+k in 1006 sequence) has a source within 3 px
  passing same flux test. Excluded rows counted/flagged, not dropped.

## Stamp measurement (frozen; identical stamps_lib)
L2 *_cal.asdf data+dq by HTTP range (calio pattern, nothing written);
nJy/pixel = conversion * pixel_area. Per kept target at lag 5 and two
shifted controls (+37,-29), (-29,+41) px in SAME successor image:
- stamp 41x41 centred (floor(x+0.5),floor(y+0.5)) detector coords;
- sky = median of pixels 16 <= r < 20.5 px excl dq!=0/non-finite;
  stamp -= sky; dq!=0 -> NaN;
- INVALID if crosses edge, <100 sky-ring usable, any r<=3 px NaN, or
  >20% stamp NaN. Centre/controls independent.
Raw and kron-normalised stamps retained in work/ (not staged).

## Stacking and amplitudes (frozen; identical estimators)
Groups (lag=5, filter, detector, sample) and pooled per-(detector),
per-(filter), per-(program=1006) and overall:
- signal_mean = nanmean(centre) - nanmean(all valid controls)
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 r<=1.818 px; A04 r<=3.636 px; peak max r<=2 px; radial means
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors bootstrap over targets (seed 20261214, 200 resamples; target
  carries its controls), 1-sigma A02/A04 (and normalised A02).
- MEASURED only if n_valid_centre >= 15; else insufficient (counts).
- DETECTED iff A02 > 3*sigma_boot AND control-only A02 within
  3*sigma_boot of zero. Otherwise a limit (A02 +/- sigma_boot).
- Decay (diagnostic): lag5/lag1 = median-stack A02 at lag5 / lag-1
  median-stack A02 of muse_lmcpersistencemap, per pooled/filter/
  detector group; paired per-target median of (centre-control A02 at
  lag5)/(at lag1) on valid intersection, lag1 paired A02 > 30 nJy.

## Planted latent recovery (frozen)
Empirical stamps from brightest isolated catalogue source in same
image (outer-ring sky via extract(); DQ/non-finite set 0 only inside
source stamp before scaling; expected A02 from filled stamp), planted
at pixels no catalogue source within 15 px, DQ clean r<=5 px, >30 px
from edges, plants >=60 px apart; source isolation >12 px (dense-field
geometry frozen in advance, lag-1 LMC amendment precedent). Images:
first 3 lag-5 successor detector-images of 1006 sample (sorted keys).
- Frozen latent set: expected A02 cycling 10/20/40 nJy, 12/image,
  36 total (same levels as lag-2/lag-4 LMC tasks so stack ratio
  comparable; deep decay expectation at lag5 is <= lag-2 level,
  order a few nJy on LMC lag-1 median +29 nJy, so 10/20/40 brackets).
- FROZEN VERDICT: PASS iff STACK ratio (mean measured/mean expected,
  36 plants) in [0.80,1.25]. Median/per-image ratios reported anyway.
  Rationale: single-stamp A02 scatter was ~275 nJy in lag-1 LMC
  planted test, >> 10-40 nJy plants, so single-stamp median ratio is
  noise-dominated by construction. A FAIL is reported as run.
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02,
  4/image), original median-ratio band [0.80,1.25] reported separately.

## Figures (frozen plan)
Fig1: lag-5 pooled primary MEAN (headline), pooled primary MEDIAN,
pooled nullpop MEAN, plus median maps for largest measured lag-5
(filter,detector) groups; common scale nJy/pixel. Fig2: per-detector
lag-5 primary A02 (normalised top, raw primary vs nullpop bottom)
with bootstrap errors. Fig3: pooled radial profiles (primary signal,
nullpop signal, lag-5 primary control stack).

## Scope limits stated in advance
Program 1006 only at lag 5 (same-filter equal-exptime separated
successors, earliest-two-pairs-per-filter sample; remaining ~648
passing all-pred lag-5 windows not stacked); program 1018 NO lag-5
pair (0/860; within-epoch same-pointing excluded; tile-jump/12-day
transitions fail eqx/step-gap, stated gap); lags 1-4 re-measurement,
lag>=6, cross-filter, unequal-exptime/long-gap successors out of
scope. Detector/filter confounded in pooled groups (F146 60.09 s,
others 66.41 s); integer-centre rounding <0.5 px; predecessor peak
fluence not measured (saturation flag + kron AB); lag count and
elapsed time confounded (~1.9 min cadence, lag-5 dt 9.1-9.8 min);
dense-field suppression documented at lag 1 may persist (median and
nullpop diagnostics reported alongside frozen mean headline); four
intervening exposures can inject latents to same pixel (guarded by
catalogue exclusion (b), not pixel separation).

## Machine / deliverables
1 worker, gate wait while 1-min load >=40, never start >=48;
nice -n 19 ionice -c3; threads=1 before numpy. Own folders only:
code/muse_lag5mapslmc, work/muse_lag5mapslmc, skydex/muse_lag5mapslmc.
No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, dated below with reasons.
