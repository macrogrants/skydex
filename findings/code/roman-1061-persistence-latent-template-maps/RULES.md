# Persistence latent TEMPLATE maps, program 1061 — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. (Only the predecessor catalogue table and quad
list of the prior bracket agent, and catalogue counts from them, were
used to design the sample; no successor stamp statistic of any target
in this task has been looked at. The prior bracketed aperture results
in work/muse_1061persistence/ are quoted for comparison only and are
not re-measured as the headline here.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- muse_1061persistence (roman-1061-persistence-latent-measurement,
  PR1418): forced aperture photometry BRACKETS (diff-of-medians, paired
  medians) at the predecessor pixel for program 1061 sequential filter
  blocks, same-filter Sample A and cross-filter Sample B, lags 1-3.
  It publishes NO 2D stacked template map, no radial profile of a
  stacked map, and no map aperture amplitude (A02/A04 of a
  centre-minus-control stacked image). Distinct product here, as
  briefed: 1061 2D latent template maps; brackets are a distinct
  product and are quoted, not refit.
- PR1546 muse_persistencemapsdeep (1049/1062/1084), PR1572
  muse_m13persistencemap (1055) and the Kepler-tile 1087 map
  (muse_keppersistencemap): same stamp-template method in other
  programs. No 1061 template map exists there. Grep of code/, work/,
  skydex/ muse_*persist* folders and skydex_repo findings for a 1061
  latent-template-map product returned none. Own folders did not
  exist before this task.

## Pairs (frozen)
- Sample A only: the 10 same-filter separated quadruples A0-A9 of
  work/muse_1061persistence/quads.csv (read-only): four consecutive
  exposures in one imaging filter (F213/F062/F106/F158/F146, two
  quads per filter), equal exptime within a quad (192.91069 s F213/
  F106/F158, 224.53539 s F062, 151.79858 s F146), lag-1 header shift
  205 arcsec (>60 arcsec separated-pointing requirement), lag-1 gaps
  3.37-4.58 min. Lag 1 only.
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12,
  wfi13-18), so all 18 detectors incl. wfi06 are sampled; each
  detector appears in 3-4 quads (confounding stated below).
- Cross-filter Sample B transitions, lag>=2, same-pointing repeats
  (0.1 arcsec steps inside quads) and GRISM pairs: EXCLUDED from the
  headline maps by design (bracket decay/cross-filter numbers of
  PR1418 are quoted; no map is claimed for them).

## Targets (frozen)
- Rows of work/muse_1061persistence/targets.csv (read-only) with
  sample == "A" and contam1 == False (lag-1 successor-catalogue
  contamination flag from the prior catalogue-based selection;
  isolation/edge rules as frozen there: >25 px from edge, no
  neighbour with kron >1% of target within 12 px). Pre-freeze
  catalogue inventory (targets.csv only, no pixels): 3728 clean
  Sample-A rows; primary 409, bright 507, nullpop before cap 1190;
  60 successor detector-images (10 quads x 6 detectors).
- PRIMARY sample: saturated flag (image_flags bit 2) and
  16 <= AB_kron < 18 (the persistencemapsdeep primary definition,
  adopted verbatim for cross-field comparability).
- BRIGHT slice (secondary, tabulated and mapped pooled only):
  saturated and AB_kron < 16. Never pooled into the primary.
- NULLPOP sample: not saturated and 19 <= AB_kron < 21, capped at
  30 per (filter, detector) by seeded shuffle (seed 20261214, groups
  in (filter,detector) order). Control population.
- AB sub-slices of the primary (16-17, 17-18), of the bright slice
  (<15, 15-16) and of the nullpop (19-20, 20-21) are tabulated at
  the pooled level only, from the same stamps; no stamp is
  re-selected. No target enters because of its successor pixels.

## Stamp measurement (frozen, identical to the deep/kep/m13 map tasks)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (nothing
written to disk); nJy/pixel = conversion * pixel_area.
For each target and for two shifted controls at (+37,-29) and
(-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as a
  small template blurring, common to centre and controls);
- sky = median of stamp pixels with 16 <= r < 20.5 px (r from stamp
  centre), excluding dq!=0 and non-finite pixels; stamp -= sky;
  units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre
  is NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and
  each control are judged independently.
Raw stamps (nJy) and kron-normalised stamps (raw / pred_kron_flux)
are both retained in work/ (not staged).

## Stacking and amplitudes (frozen, BEFORE any pixel statistic)
For each group (overall per sample; per filter pooled over detectors
per sample; per detector pooled over filters per sample; per
(filter,detector) per sample; AB sub-slices pooled):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps)  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04 (raw and kron-normalised).
- A group template is MEASURED (amplitude quoted) only if
  n_valid_centre>=15; otherwise it is listed as insufficient in the
  coverage table (counts, not amplitudes). Pre-freeze catalogue
  counts imply most per-(filter,detector) primary groups will be
  below this threshold (median 7 targets per group); that coverage
  gap is a stated outcome, not a reason to lower the threshold.
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero (mean stack).
  Otherwise reported as a limit (A02 +/- sigma_boot).
- Headline per-detector and per-filter amplitudes = normalised A02
  (fraction of pred kron) of the PRIMARY sample; raw nJy A02
  tabulated alongside. Median AB / kron mix tabulated per group.

## Planted latent recovery (frozen)
On the first 3 successor detector-images (sorted keys): empirical
stamps from the brightest isolated catalogue source in the same
successor image (catxy cache of the prior bracket agent, outer-ring
sky subtracted via extract(), DQ/non-finite pixels set to 0 only
inside the source stamp before scaling; expected A02 computed from
that filled stamp), scaled to expected A02 of 20/40/80 nJy — the
latent level of this field (PR1418 brackets: saturated lag-1
aperture latent 49-125 nJy by AB bin, pooled AB<19 79 +/- 4 nJy) —
planted at pixels with no catalogue source within 30 px, DQ clean
within r<=5 px of plant centre, >30 px from edges, plants >=60 px
apart. Recovered with the same stamp code.
- FROZEN VERDICT: PASS iff median recovered/expected in [0.80,1.25]
  AND stack ratio (mean measured / mean expected) reported.
- A supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image) is reported separately.
- Latent-level sensitivity is stated honestly whatever the outcome:
  single-stamp scatter vs plant level and the stack ratio are
  reported; a FAIL at latent level with a bright PASS is a
  sensitivity statement, not a pipeline verdict, and vice versa.

## Figures (frozen plan)
Fig1 maps: pooled primary mean (headline), pooled primary median,
pooled nullpop mean, pooled bright mean, plus per-detector primary
median maps for the largest measured detector groups; common scale
set by the pooled primary median map. Fig2: per-detector normalised
primary A02 (top) and raw primary/bright/null A02 (bottom) with
bootstrap errors, primary median-stack as markers. Fig3: pooled
radial profiles (primary signal, bright signal, null signal,
primary control; median-stack profiles dotted).

## Scope limits stated in advance
Same-filter equal-exptime separated lag-1 pairs only (Sample A);
cross-filter transitions, lag>=2, same-pointing repeats and GRISM
excluded (PR1418 brackets quoted); detector blocks rotate so each
detector is sampled in only 3-4 of the 10 quads and per-detector
groups confound quad/date/filter (filter pooled per detector mixes
152-225 s exposure times; no hardware correction from pooled values
alone); per-(filter,detector) primary groups mostly below n>=15
(catalogue counts above); integer-centre rounding blurs template by
<0.5 px; predecessor peak fluence not measured (saturation flag +
kron AB, as PR920/PR1418); elapsed lag-1 gaps 3.4-4.6 min (no
elapsed-time law fitted).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only on kurn: code/muse_1061persistencemap,
work/muse_1061persistencemap, skydex/muse_1061persistencemap. No Mac
compute. No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao,
Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember
1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with
the analysis carried out by Muse Ember 1.1 (AI agent) on the public
products". Amendments, if any, dated below with reasons.

Amendments: none at freezing time.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1-fig3): fig2 plotted primary (and bright) per-detector points for groups below the frozen n>=15 measurement threshold (wfi02/10/11/12 primary), with no bootstrap error. Fig2 now plots measured groups only for every sample; unmeasured detectors are omitted and the caption/labels say so. The fig1 caption in the entry generator now notes the large-scale outlier structure in the pooled mean panels away from centre (median map is the clean template). No statistic, threshold, group definition or headline number changes.
