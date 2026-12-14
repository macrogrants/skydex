# Persistence lag-8 latent TEMPLATE MAPS, LMC fields 1006/1018 — frozen rules
Date frozen: 2026-12-14 (kurn), BEFORE any lag-8 successor-image pixel
stamp for this task is read or stacked, and before target selection for
lag 8. (Exposure-header inventory, catalogue-file existence counts in
data/index/keys.tsv, and the published lag-1/lag-2/lag-4/lag-5/lag-6
tables were used only to design the pair/target selection and planted
levels; no lag-8 successor pixel statistic of any target has been
looked at. The audit script is code/muse_lag8mapslmc/00_audit_pairs.py,
outputs work/muse_lag8mapslmc/pair_audit.csv and audit_summary.txt.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- roman-lmc-persistence-latent-template-maps (muse_lmcpersistencemap,
  lag-1 maps complete, quantified null): lag>=2 excluded there.
- muse_lag2mapslmc: lag-2/lag-3 only, excludes lag>=4.
- muse_lag4mapslmc: lag-4 only, excludes lag>=5.
- muse_lag5mapslmc: lag-5 only, excludes lag>=6.
- muse_lag6mapslmc: lag-6 only, excludes lag>=7 (HANDOFF/RULES read
  read-only; this is the distinct lag-8-only product it left out).
- muse_lag7mapslmc: lag-7 only, excludes lag>=8 (RULES read read-only;
  its audit was run 2026-12-14; no lag-7 numbers used here).
- muse_lag4mapsdeep: lag-4..9 deep fields 1049/1062/1084 only, disjoint.
  Parallel wave-53 lag-8 agents cover other fields only.
- PR920 roman-wfi-persistence-decay-law: lags 1-3 deep fields only.
- Grep/ls (2026-12-14) of skydex_repo/findings (lmc+lag and lag8) and of
  code/work/skydex muse_*lag8* folders: no muse_lag8mapslmc existed,
  no lag-8 LMC entry (wave-53 lag8 agents for bulge/M13/Kepler only).
  Proceeded; stop-and-report if one appears in a later folder.

## Separated lag-8 pair audit (headers only, frozen outcome)
Criteria: consecutive, same filter as pred, exptime within 2%, every
step gap <15 min, cumulative shift from pred >60 arcsec.
- 1006: 744 exp, 8 filters x 93, 66.41 s (60.09 s F146), step shifts
  median 66.8 arcsec. All-pred lag-8 windows: 616/736 pass. Frozen 16
  lag-1 pairs: 16/16 pass at lag 8 (cum shift 101.2-351.3 arcsec, dt
  14.63-15.73 min, step gaps 1.79-2.10 min, steps 65.3-66.8 arcsec).
- 1018: 865 F146 exp, three segments (216 + 1 tile jump + 648).
  Within-segment median step shift 0.30 arcsec = same pointing
  (excluded by design). All-pred lag-8 windows: 0/857 pass. Tile-jump
  (18.97 s, gap 10.71 min, shift 72833.8 arcsec) fails eqx; tile-jump
  to segment B fails eqx + 12.0-day step gap; other transition windows
  fail cum>60 or gaps (detail in audit_summary.txt). Program 1018 has
  NO qualifying separated lag-8 pair, NOT measured at lag 8: stated
  coverage gap, as found. No 1018 successor stamp is read. No
  cross-filter / unequal-exptime / long-gap successor substituted.
- Catalogue inventory (keys.tsv only): lag-1..8 successors of the 16
  frozen pairs: 80 distinct successor exposures (128 pair-lag slots),
  1440 distinct det-exp checks (80 x 18), 0 missing.

## Pairs (frozen)
- 1006 only measured: exact 16 lag-1 pairs; lag-8 successor = pred+8.
  Headline pooled = program 1006, lag 8 only.
- 1018: zero qualifying lag-8 pairs (0/857). Stated gap.
- Lags 1-7 not re-stamped; published lag-1 tables read-only decay
  reference (aperture_scalars.npz).

## Targets (frozen; identical to lag-1..7 LMC maps)
- Exact muse_lmcpersistencemap targets grp==1006 (10296 rows: 5976
  primary saturated AB16-18, 4320 nullpop unsaturated AB19-21).
- Catalogue-only lag-8 exclusions: (a) lag-8 successor catalogue
  source within 2.5 px of pred pixel, aper04 > 0.005*pred_kron and
  > 10*aper04_err; or (b) ANY intervening lags 1-7 catalogue source
  within 3 px passing same flux test. Flagged, not dropped silently.

## Stamp measurement (frozen; identical stamps_lib)
L2 *_cal.asdf data+dq by HTTP range; nJy/pix = conversion*pixel_area.
41x41 stamp centred floor(x+0.5),floor(y+0.5); sky median 16<=r<20.5
excl dq!=0/non-finite; stamp-=sky; dq!=0 -> NaN; INVALID if crosses
edge, <100 sky-ring usable, any r<=3 NaN, or >20% NaN. Controls
(+37,-29), (-29,+41) px same image.

## Stacking and amplitudes (frozen; identical estimators)
Groups (lag=8, filter, detector, sample), pooled per-detector,
per-filter, per-program and overall:
- signal_mean = nanmean(centre) - nanmean(all valid controls)
- signal_median diagnostic; A02 r<=1.818 px; A04 r<=3.636 px;
  peak max r<=2 px; radial [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20).
- Bootstrap over targets (seed 20261214, 200 resamples), 1-sigma.
- MEASURED iff n_valid_centre >= 15; else insufficient (counts).
- DETECTED iff A02 > 3*sigma_boot AND control-only A02 within
  3*sigma_boot of zero. Otherwise a limit.
- Decay diagnostic vs lag-1: template-median ratio + paired
  per-target median (lag1 paired A02 > 30 nJy).

## Planted latent recovery (frozen)
Empirical stamps, dense-field geometry as lag-1..7 LMC tasks.
Images: first 3 lag-8 successor detector-images (sorted keys).
Frozen set: expected A02 cycling 10/20/40 nJy, 12/image, 36 total.
FROZEN VERDICT: PASS iff STACK ratio (mean meas/mean expected,
36 plants) in [0.80,1.25]. Median/per-image reported anyway.
Supplementary bright set (0.001/0.003/0.01/0.03 of source A02,
4/image), original median band [0.80,1.25] reported separately.

## Figures (frozen plan)
Fig1: lag-8 pooled primary MEAN, pooled primary MEDIAN, pooled
nullpop MEAN + median maps largest measured (filter,detector) groups.
Fig2: per-detector A02 (normalised top, raw primary vs null bottom).
Fig3: pooled radial profiles (primary, null, control stack).

## Scope limits stated in advance
1006 only at lag 8 (earliest-two-pairs-per-filter sample; remaining
616 passing all-pred windows not stacked); 1018 NO lag-8 pair (0/857;
tile-jump/12-day transitions fail eqx/step-gap, stated gap); lags 1-7
re-measurement, lag>=9, cross-filter, unequal-exptime/long-gap out.
Filter/detector confounded pooled (F146 60.09 s, others 66.41 s);
integer-centre <0.5 px; peak fluence not measured; lag vs elapsed
time confounded (~1.9 min cadence, lag-8 dt 14.6-15.7 min); dense-field
suppression may persist (median/null diagnostics alongside headline);
seven intervening exposures can inject latents to same pixel (guarded
by catalogue exclusion (b), not pixel separation).

## Machine / deliverables
1 worker, gate wait while 1-min load >=40, never start >=48;
nice -n 19 ionice -c3; threads=1 before numpy. Own folders only.
No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, dated below with reasons.
