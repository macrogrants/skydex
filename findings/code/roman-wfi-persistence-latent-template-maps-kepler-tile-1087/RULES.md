# Persistence latent TEMPLATE maps, Kepler tile program 1087 — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. (Only the predecessor catalogue table of the
prior bracket agent and the exposure/quad list were used to design the
sample; no successor stamp statistic of any target in this task has
been looked at. The prior bracketed aperture results in
work/muse_keppersistence/ are quoted for comparison only and are not
re-measured as the headline here.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- muse_persistencemapsdeep (roman-wfi-persistence-latent-template-maps-
  deep-fields, PR1546): 2D lag-1 latent template MAPS per detector/filter
  for deep fields 1049/1062/1084 (297 s / 306.8 s / 60 s regimes). No
  1087 map exists there.
- muse_keppersistence (roman-wfi-persistence-kepler-tile-1087-
  measurement, the bracket product batched as PR1408): forced aperture
  photometry brackets / diff-of-medians and paired medians at the
  predecessor pixel for program 1087 F146 28.46223 s, lags 1-3, with
  per-detector brackets. It publishes NO 2D stacked template map, no
  radial profile of a stacked map, and no map aperture amplitude
  (A02/A04 of a centre-minus-control stacked image). Distinct product
  here, as briefed: yours Kepler tile 1087 2D latent template maps.
- Other muse_*persistence agents (1007/1026/1043/1061/LMC/M13/bulge/
  ecliptic/edf) are aperture brackets in other programs. Grep of the
  muse_*persist* folders for a 1087 latent map/template/stack product
  returned none. Folders code/work/skydex muse_keppersistencemap did
  not exist before this task.

## Pairs (frozen)
- The 16 lag-1 pairs (pred -> succ1) of the muse_keppersistence
  quadruples (work/muse_keppersistence/quads.csv, read-only): four
  consecutive 1087 F146 exposures, equal exptime 28.46223 s, step gaps
  <15 min, pointing shifts >60 arcsec per step (separated-pointing
  samples only; same-pointing repeats excluded by construction).
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12,
  wfi13-18), so all 18 detectors incl. wfi06 are sampled; each
  detector appears in 5-6 quads. Lag 1 only. Lag>=2, cross-filter
  (none exists in 1087) and same-pointing pairs excluded.
- Single filter F146 for the whole program: there is no per-filter
  split; per-detector groups are the (filter, detector) groups.

## Targets (frozen)
- Rows of work/muse_keppersistence/targets.csv (read-only) with
  contam1 == False (successor-catalogue contamination flag from the
  prior catalogue-based selection; isolation/edge rules as frozen
  there). No target enters because of its successor pixel values.
- PRIMARY sample: saturated flag (image_flags bit 2) and
  15 <= AB_kron < 17. The AB window is the 28 s saturated population
  (catalogue counts: 870 targets AB15-16 and 546 AB16-17 before the
  contam cut, 62-104 per detector); the brighter saturated AB<15
  population is kept as a separate secondary slice (below) rather
  than pooled into the primary, because at fixed saturation the
  kron-normalised latent of very bright predecessors need not follow
  the AB15-17 population.
- BRIGHT slice (secondary, tabulated and mapped pooled only):
  saturated and AB_kron < 15.
- NULLPOP sample: not saturated and 19 <= AB_kron < 21, capped at
  30 per detector by seeded shuffle (seed 20261214, groups in
  detector order). Control population; prior brackets predict near
  zero there.
- AB sub-slices of the primary (15-16, 16-17) and of the null
  (19-20, 20-21) are tabulated at the pooled level only, from the
  same stamps; no stamp is re-selected.

## Stamp measurement (frozen, identical to the deep-fields map task)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (nothing
written to disk); nJy/pixel = conversion * pixel_area.
For each target and for two shifted controls at (+37,-29) and
(-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as a
  small template blurring, common to centre and controls);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding
  dq!=0 and non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre
  is NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and
  each control are judged independently.
Raw stamps (nJy) and kron-normalised stamps (raw / pred_kron_flux)
are both retained in work/ (not staged).

## Stacking and amplitudes (frozen)
For each group (overall per sample; per detector per sample; AB
sub-slices pooled), frozen BEFORE any pixel statistic:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps)  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04 (raw and kron-normalised as in the deep task).
- A group is MEASURED only if n_valid_centre>=15; otherwise listed
  as insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero (mean stack).
  Otherwise reported as a limit (A02 +/- sigma_boot).
- Headline per-detector amplitude = normalised A02 (fraction of pred
  kron) of the PRIMARY sample per detector; raw nJy A02 alongside.
  Median AB / kron mix tabulated per group.

## Planted latent recovery (frozen)
On the first 3 successor detector-images (sorted keys): empirical
stamps from the brightest isolated primary target in the same image
(outer-ring sky subtracted via extract(), DQ/non-finite filled 0
only inside the source stamp before scaling; expected A02 computed
from that filled stamp), scaled to expected A02 of 10/20/40 nJy —
the latent level of this 28 s field (prior brackets: pooled
saturated lag-1 aperture latent ~17-30 nJy) — planted at pixels with
no catalogue source (catxy cache of the prior agent) within 30 px,
DQ clean within r<=5 px of plant centre, >30 px from edges, plants
>=60 px apart. Recovered with the same stamp code.
- FROZEN VERDICT: PASS iff median recovered/expected in [0.80,1.25]
  AND stack ratio (mean measured / mean expected) reported.
- A supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image) is reported separately.
- Latent-level sensitivity is stated honestly whatever the outcome:
  single-stamp scatter vs plant level, and the stack ratio,
  are reported; a FAIL at latent level with a bright PASS is a
  sensitivity statement, not a pipeline verdict, and vice versa.

## Figures (frozen plan)
Fig1 maps: pooled primary mean (headline), pooled primary median,
pooled null mean, pooled bright mean, plus per-detector primary
median maps for the largest measured detector groups; common scale.
Fig2: per-detector normalised primary A02 (top) and raw
primary/bright/null A02 (bottom) with bootstrap errors.
Fig3: pooled radial profiles (primary signal, bright signal, null
signal, primary control).

## Scope limits stated in advance
1087 F146 28.46223 s only; lag-1 only; detector rotation means each
detector is sampled in only 5-6 of the 16 quads (date/quad confounding
in per-detector groups is stated, no hardware correction from pooled
values); integer-centre rounding blurs template by <0.5 px;
predecessor peak fluence not measured (saturation flag + kron AB);
elapsed lag-1 gaps are 1.3-2.7 min in this sample (no long-gap split).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only on kurn: code/muse_keppersistencemap,
work/muse_keppersistencemap, skydex/muse_keppersistencemap.
No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, dated below with reasons.

Amendment 2026-12-14 (planted-proof mechanics, after first 04_planted run): v1 selected the source stamp at the brightest PRIMARY predecessor pixel in the successor image, but the pointing has shifted, so that stamp is a latent/noise stamp (its A02 was only ~70 nJy), making the supplementary bright fractions sub-nJy expected fluxes. Fix: source stamp is the brightest isolated valid catalogue source in the successor image itself (catxy cache), expected A02 from the same filled stamp. Frozen latent levels (10/20/40 nJy), placements rule, band [0.80,1.25] and bright fractions (0.001/0.003/0.01/0.03 of source A02) unchanged. v1 frozen set as run: median ratio -0.011, stack 0.68, scatter 86.7 nJy (n=12 prints, 11 valid ratios); the v2 rerun supersedes it and both are reported in HANDOFF/entry tables (planted.csv is v2).

Amendment 2026-12-14 (figures/presentation only, after templates were computed): Fig1 common colour scale is set by the pooled primary MEDIAN map (mean panels then saturate where single outlier stamps dominate, which is itself the point of showing them), and Fig2 bottom panel adds the per-detector primary median-stack A02 as x markers alongside the frozen mean-stack error bars. No statistic, threshold, group or headline number changes; the frozen mean-stack verdicts (pooled primary NOT detected) are stated in the entry.
