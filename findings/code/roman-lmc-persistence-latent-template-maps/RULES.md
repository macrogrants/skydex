# Persistence latent TEMPLATE MAPS, LMC fields 1006/1018 — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. The separated-repeats header audit
(00_audit.py, outputs work/muse_lmcpersistencemap/audit_summary.txt and
pairs_selected.csv) and the dedup checks below were used only to design
the pair/target selection; no successor pixel statistic of any target
has been looked at.

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR920 roman-wfi-persistence-decay-law (muse_persistence): aperture-median
  decay law, 1084/1049, rotating detector blocks (wfi06 absent).
- roman-wfi-persistence-latent-template-maps-deep-fields
  (muse_persistencemapsdeep, published in batch PR1546): 2D lag-1 latent
  TEMPLATE maps per detector/filter for the deep fields 1049/1062/1084,
  from stacked successor-minus-shifted-control stamps. This task is the
  same map product for the DISJOINT LMC fields (programs 1006 and 1018)
  only; no deep-field target, stamp or number is re-measured or pooled.
- roman-lmc-persistence-latent-measurement (muse_lmcpersistence):
  aperture bracket measurement in 1006 (12 quadruples, lags 1-3) and
  1018 (tile jump + 12-day successor), with the dense-field
  predecessor-pixel suppression documented. It publishes no 2D stacked
  template map, radial profile or map amplitude. Its bracket medians are
  quoted for comparison, not refitted as the headline.
- Grep of work/skydex_index/findings.csv for "template" returned no LMC
  map entry; grep for "persist" returned only the PR920 decay-law entry
  in the index snapshot. If an LMC latent-map product appears in later
  folders this task stops and says so.

## Separated-repeats audit (frozen outcome, 00_audit.py)
Header inventory only (exposure times, filters, pointings, via
data/index/exposures_1018.csv and the release visit index for 1006):
- Program 1006: 744 exposures, 2026-11-09 to 2026-11-10, 8 filters x 93,
  66.41 s (60.09 s for the F146 block), gaps 1.8-2.3 min (mid-exposure
  times), consecutive pointing shifts 65.3-2497 arcsec (median 66.8);
  743 consecutive pairs shift>60 arcsec and gap<15 min, of which 728 are
  same-filter with exposure times equal within 2 percent. Separated
  lag-1 repeats are therefore abundant in 1006.
- Program 1018: 865 F146 exposures in three segments at three different
  pointings/rolls: segment r010180100300 (216 exposures, 2026-11-17,
  roll 153.5-153.8 deg), the single tile-jump exposure
  r0101801004001001001_0001 (19.0 s, roll 114.8 deg), and segment
  r010180200100 (648 exposures, 2026-11-29/30, roll 166.4 deg).
  Within-segment consecutive shifts are 0.0-0.39 arcsec (median 0.30):
  within-epoch repeats are same-pointing, so at lag 1 the star itself
  sits on the predecessor pixel and a latent template cannot be
  separated there. Only two consecutive transitions shift by >60 arcsec:
  (a) last segment-A exposure -> tile-jump exposure, gap 10.71 min,
  shift 72834 arcsec, exposure times 66.41 -> 18.97 s (unequal);
  (b) tile-jump exposure -> first segment-B exposure, gap 17285.6 min
  (12.0 days), shift 72355 arcsec. There is NO same-filter
  equal-exposure-time separated lag-1 pair in program 1018.

## Pairs (frozen)
- 1006 (primary): greedy non-overlapping consecutive separated lag-1
  pairs per filter from the audit: same filter, exposure times equal
  within 2 percent, mid-exposure gap in (0,15) min, pointing shift
  >60 arcsec; the EARLIEST TWO such pairs per filter (8 filters x 2 =
  16 pairs; in practice the first two pairs of each filter block,
  shifts 66.8 arcsec, gaps about 1.9 min), all 18 detectors.
- 1018jump (separate group, never pooled into the 1006 headline):
  predecessor r0101801003001001216_0001 (66.41 s) -> successor
  r0101801004001001001_0001 (18.97 s), gap 10.71 min. Exposure-time
  ratio 0.29 stated wherever this group is quoted.
- 1018long (separate long-gap control group): predecessor the
  tile-jump exposure (18.97 s) -> successor
  r0101802001001001001_0001 (66.41 s), 12.0 days. Expected latent is
  effectively zero; reported as a time control.
- 1018 within-segment repeats: EXCLUDED from the separated template
  (same pointing; see audit). This exclusion, and the epoch/roll
  structure above, are stated in the entry.
- Lag 1 only. Cross-filter pairs (except the two frozen 1018 groups,
  which are same-filter F146), lag>=2: excluded from the headline.

## Targets (frozen; deep-fields template-map algorithm)
Per pair and detector, from the cached/remote L4 predecessor catalogue:
finite x_psf/y_psf, kron>0, >25 px from every edge, no neighbour with
kron >1% of target within 12 px; contamination flag = successor-
catalogue source within 2.5 px with aper04 > 0.005*pred_kron and
aper04 > 10*aper04_err (flagged rows excluded). At most 25 targets per
(pair, detector, AB bin) for AB bins 16-17, 17-18, 19-20, 20-21, by
seeded shuffle (seed 20261214).
- PRIMARY sample: saturated flag (image_flags bit 2) and 16 <= AB_kron < 18.
- NULL sample: not saturated and 19 <= AB_kron < 21, capped at 30 per
  (group, filter, detector) by the same seeded shuffle.
- No target enters because of its successor pixel values.

## Stamp measurement (frozen, 02_stack.py; identical to the deep-fields map method)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (nothing
written to disk); nJy/pixel = conversion * pixel_area.
For each target and for two shifted controls at (+37,-29) and (-29,+41) px
in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre is
  NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and each
  control are judged independently.
Raw stamps (nJy) and kron-normalised stamps (raw / pred_kron_flux) are
both retained in work/ (not staged).
Dense-field caveat stated in advance: the LMC fields are far more
crowded than the deep fields, and the muse_lmcpersistence aperture
measurement documented a 100-200 nJy predecessor-pixel suppression in
dense-field aperture sums. The stamp method here uses per-stamp ring
medians and centre-minus-control stacks with no catalogue-source
masking of the ring; the radial profile and the control stack are
reported so any such suppression is visible, and the median-stack
diagnostic is reported alongside the frozen mean headline.

## Stacking and amplitudes (frozen, 03_templates.py / 03b_median.py)
Headline pooling is program 1006 only; the two 1018 groups are reported
at program and (group,filter,detector) level and never pooled in.
For each group and sample:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal_mean over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on A02/A04.
- A group template is MEASURED only if n_valid_centre>=15; otherwise it
  is listed as insufficient in the coverage table.
- Frozen detection rule: DETECTED if A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero. Otherwise the group
  is reported as a limit (A02 +/- sigma_boot), not a detection.
- Group levels: (group,filter,detector) for all three groups;
  det_pooled, prog_filt and overall for 1006 only; program per group.
- Headline per-detector amplitude = normalised A02 of the PRIMARY
  sample, pooled per detector (1006); raw nJy A02 tabulated alongside.
  AB mix (16-17 vs 17-18) tabulated per group.

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 successor detector-images of the 1006 primary sample
(sorted keys): 12 empirical stamps (isolated bright catalogue source
cutouts from the same image, outer-ring sky subtracted) scaled to
expected A02 of 40/80/160 nJy (4 each), planted at pixels with no
catalogue source within 30 px, dq clean within r<=5 px, >30 px from
edges. Recovered with the same stamp code. PASS if median
recovered/expected A02 is in [0.80, 1.25]. The mean planted stack A02
vs mean expected is also reported. A supplementary bright set
(expected A02 = 0.001/0.003/0.01/0.03 of source stamp A02, 4 per image)
is reported separately, as in the deep-fields measurement.

## Figures (frozen plan)
Fig1 maps: 1006 primary pooled mean (headline) and median maps, null
pooled mean map, median maps for the largest measured 1006
(group,filter,detector) groups, and the 1018jump median map if measured.
Fig2: per-detector normalised A02 amplitudes (1006 primary vs null).
Fig3: radial profiles (1006 primary, 1006 null, control stack, and the
two 1018 primary groups).

## Scope limits stated in advance
Same-filter equal-exptime lag-1 pairs for the 1006 headline; the 1018
groups have unequal exposure times and long/unequal gaps and are never
pooled in. 1018 within-epoch repeats are same-pointing and excluded.
Detector, filter, pair and exposure time are partially confounded in
pooled groups (F146 block is 60.09 s, others 66.41 s). Integer-centre
rounding blurs the template by <0.5 px. Predecessor peak fluence not
measured (catalogue saturation flag + kron AB used). Dense-field
crowding inflates single-stamp scatter relative to the deep fields;
mean stacks may be outlier-dominated at group level (median diagnostic
reported). No hardware correction recommended from pooled values alone.

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_lmcpersistencemap,
work/muse_lmcpersistencemap, skydex/muse_lmcpersistencemap.
No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (planted-proof mechanics, after the first 04_planted.py
run): in these dense LMC images no bright catalogue source is isolated by
>25 px with a valid stamp, and pixels with no catalogue source within
30 px are effectively unattainable, so the first planted run found no
source stamp and crashed on the empty frame. Source isolation is relaxed
to >12 px (the target-isolation radius used in selection) and plant
placement to no catalogue source within 15 px; expected fluxes, the
frozen [0.80,1.25] band and all recovery code are unchanged. A nearby
source at 15-30 px lies outside the A02 aperture and mostly outside the
sky ring core; any residual bias is reported via the bright supplementary
set. No threshold, target, stamp or stacking change.
