# Program 1043 persistence latent TEMPLATE MAPS (tile-step geometry) — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. Exposure headers, predecessor catalogues, the
PR1412 pair/target selection and its published bracket amplitudes were
used only to design the sample; no template stamp statistic of any target
has been looked at for this task.

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1412, Skydex `roman-1043-persistence-latent-measurement`
  (code/muse_1043persistence): forced aperture BRACKETS (diff-of-medians
  and paired-difference medians, r=1.818 px aperture, clipped-mean sky)
  for the program-1043 main pointing only, in the tile-step geometry
  below (Sample A detected saturated AB<15: DOM 19.9 +/- 3.4 nJy,
  n=385; AB15-16: DOM 10.0 +/- 2.7 nJy, n=397; Sample B days-lag
  saturated AB<18 DOM F062 -2 +/- 4, F158 -1 +/- 8 nJy). That entry
  publishes no 2D stacked template map, no radial profile of a stacked
  map and no per-detector template-map amplitude. Its bracket amplitudes
  are quoted here, not refitted as the headline.
- PR1546, `roman-wfi-persistence-latent-template-maps-deep-fields`
  (code/muse_persistencemapsdeep): the same stamp-template method on
  programs 1049/1062/1084. The per-program map agents
  (bulge 1054, M13 1055, Kepler 1087) cover disjoint programs. No
  1049/1062/1084/1054/1055/1087 target or number is re-measured or
  pooled here. Distinct deliverable: 2D lag-1 latent template maps for
  program 1043 ONLY, in PR1412's tile-step-separated geometry (the only
  separated-repeat geometry in this program; within-date repeats are
  same-pointing and are excluded, as in PR1412).
- PR920 decay law (1084/1049) and the other per-program bracket agents
  (1006/1018, 1061, 1007, 1026, Kepler, bulge, ecliptic, EDF): aperture
  measurements, no 1043 template map. Skydex index `--program 1043`
  (commit 6811e07d, checked on kurn 2026-12-14) contains no
  persistence-template-map entry. Own folders verified absent on kurn
  before starting. PLAN_BACKGROUND.md and the progress-muse.md tail
  were read on kurn.

## Pairs (frozen; PR1412 geometry, work/muse_1043persistence/pairs.csv read-only)
- Sample A (headline geometry): the 3 within-epoch tile steps.
  Predecessor = last F158 repeat of tile A; lag-1 successor = first
  F062 exposure of tile B (A1 r0104304001001005001_0004 ->
  r0104304002001001001_0001; A2 r0104305001001005001_0004 ->
  r0104305002001001001_0001; A3 r0104306001001005001_0004 ->
  r0104306002001001001_0001), all 18 detectors, start-to-start
  34.5-35.1 min. The predecessor pixel was re-illuminated at the same
  pointing by the intervening tile-A filters; the last tile-A exposure
  ended 8.5-9.7 min before the successor starts. The measured latent is
  therefore the combined decayed latent of the tile-A sequence with an
  elapsed-time bracket of about 10-11 min (since last tile light) to
  35 min (since the F158 predecessor), reported as such, never as a
  clean single-exposure lag-1 decay point and never pooled with PR920.
- Sample B (separate days-lag bracket, never pooled with A): the 3
  cross-date tile jumps within epoch blocks, x2 filters (B1/B2/B3,
  F062 and F158), elapsed 3.4-6.8 days, same filter predecessor and
  successor, detector blocks of six rotating so all 18 detectors are
  sampled. Expected latent effectively zero under any minutes-scale
  decay; reported as a bracket, never in a decay ratio.
- Lag 1 only (the successor of PR1412). Lag>=2, same-pointing repeats
  and same-tile cross-filter steps are excluded (PR1412 Sample C
  geometry); PR1412 lag-2 decay ratios are quoted, not refitted.
- Samples A and B are NEVER pooled. Detector, pair and filter are
  partially confounded in Sample B (rotating blocks of six) and Sample
  A is a single cross-filter combination (F158 -> F062); stated
  wherever pooled values are quoted. No hardware correction is
  recommended from pooled values.

## Targets (frozen)
- Read-only rows of work/muse_1043persistence/targets.csv with
  contam1 == False (no lag-1 successor catalogue source within 2.5 px
  above the PR1412 contamination thresholds: aper02 > 0.005*pred_psf
  and > 10 sigma) AND per-(pair, detector) matched displacement
  disp_px >= 20 px (finite; rows with disp_px < 20 or NaN — the
  non-overlapping detector blocks of a tile step — are excluded,
  as PR1412 excluded sub-20 px rows from its fits). Selection of those
  rows (isolation, edge distance 60-4030 px, seeded caps) is PR1412's,
  reused unchanged; no target enters because of its successor pixel
  values in this task.
- Samples by predecessor catalogue AB_psf (31.4 - 2.5log10(psf_flux);
  the 1043 compact cache has no kron columns, as in PR1412) and
  saturation flag (image_flags bit 2):
  - primary: saturated, AB_psf < 16 (the range PR1412 detected at
    tile-step lag 1; adopted here from the published PR1412 result,
    as the M13 map agent adopted PR1419's selection);
  - sat1618: saturated, 16 <= AB_psf < 18 (the persistencemapsdeep /
    M13 primary definition verbatim, for cross-program comparability;
    PR1412 found no bracket detection in AB16-17);
  - nullpop: not saturated, 19 <= AB_psf < 21 (frozen null population).
- Normalisation flux = pred psf_flux (stated everywhere; PR1412 and
  this program use psf, not kron). AB sub-bins <15 / 15-16 of primary
  are tabulated as a subgroup level.
- Predecessor-successor catalogue covariates (from the PR1412 catxy
  cache, read-only): successor catalogue distance to centre and to each
  shifted pixel, used for the ring-sky exclusion and reported counts;
  symclean3 = all three distances > 3 px.

## Stamp measurement (frozen, stamps_lib.py copied verbatim from
## muse_bulgepersistencemap; calio.py copied from muse_1043persistence)
L2 *_cal.asdf data+dq read by HTTP range requests (nothing written to
disk); nJy/pixel = conversion * pixel_area. For each target and for two
shifted controls at (+37,-29) and (-29,+41) px in the SAME successor
(lag-1) image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-1 successor catalogue
  source (PR1412 catxy cache). The clipped-mean ring (not the
  deep-fields median ring) is frozen here from the outset because it
  is the PR1412 estimator for this program and the bulge map agent
  showed the median ring is biased low in dense fields; the difference
  from persistencemapsdeep/M13 is stated in the entry;
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, fewer than 100 ring pixels are usable, any pixel within
  r <= 3 px of centre is NaN/non-finite, or >20% of stamp pixels are
  NaN. Centre and each control are judged independently.
Raw stamps (nJy) and psf-normalised stamps (raw / pred psf_flux) are
retained in work/, not staged.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
For each group (samp x sample, and the levels below):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) [FROZEN HEADLINE ESTIMATOR, as persistencemapsdeep];
- signal_median = nanmedian(centre) - nanmedian(controls) (diagnostic,
  03b_median.py);
- A02 = sum of signal over r <= 1.818 px; A04 = r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets with a valid centre and at least one valid
  control (links the map to PR1412's paired-difference brackets);
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04 raw and on normalised A02.
Levels: overall per (samp, sample); per pair; per (samp, sample,
detector) pooled; PR1412 AB subgroup (<15, 15-16) pooled per samp for
primary. A group template is MEASURED only if n_valid_centre >= 15;
otherwise listed as insufficient in the coverage table.
Frozen detection rule (deep-fields rule verbatim): DETECTED iff mean
A02 > 3*sigma_boot AND control-only A02 within 3*sigma_boot of zero.
Otherwise reported as a limit (A02 +/- sigma_boot), never a detection.
Headline amplitude = normalised A02 (fraction of pred psf_flux) of the
primary sample in Sample A; raw nJy tabulated alongside. AB mix
(median AB_psf, fraction AB<15) tabulated per group.

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 successor detector-images (sorted keys of targets_all):
source stamp = empirical stamp of the brightest target (top 60 by
psf_flux in the same (succ_exp, det) group, regardless of sample) from
its PREDECESSOR image with the same extract() (DQ/non-finite pixels
filled 0 before scaling, expected A02 recomputed from the filled
stamp; the M13/deep-fields mechanics). Plants scaled to expected A02
of 20/40/80 nJy (4 each per image in cycle, 12 frozen) at pixels with
no successor-catalogue source within 30 px (PR1412 catxy cache),
no planted neighbour within 60 px, DQ clean within r <= 5 px, >60 px
from edges; recovered with the same extract()/aperture code on the
injected successor image. PASS iff median recovered/expected A02 of
the frozen set is in [0.80, 1.25]; stack ratio also reported. A
supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
source stamp A02, 4 per image) is reported separately as kind=bright,
as run. Diagnostic (pre-frozen here, learned from the bulge map):
the unplanted A02 at the identical pixel and the differential ratio
(planted minus unplanted)/expected are recorded alongside; they do
not change the frozen verdict.

## Figures (frozen plan)
Fig1 maps: Sample-A primary mean (headline), primary median, sat1618
mean, nullpop mean, Sample-B primary mean, Sample-B nullpop mean
(common colour scale). Fig2: per-detector A02 (Sample A primary,
sat1618, nullpop; Sample B primary) with bootstrap errors, raw nJy.
Fig3: pooled radial profiles (Sample A primary signal and control
stack, Sample A nullpop, Sample B primary signal).

## Scope limits stated in advance
Tile-step lag-1 geometry only (Sample A ~35 min / ~10 min bracket,
Sample B days); same-pointing repeats EXCLUDED (stated above);
lag>=2 excluded; Sample A is cross-filter (F158 -> F062) so any
filter dependence of the latent is not separable; Samples A and B
never pooled; predecessor peak fluence not measured (catalogue
saturation flag + psf AB, as PR920/PR1412); integer-centre rounding
<0.5 px; clipped-mean ring differs from the deep-fields median ring
(stated above); per-detector groups at n~25-50 are outlier-sensitive
in the mean stack (median diagnostic reported alongside).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_1043persistencemap/, work/muse_1043persistencemap/,
skydex/muse_1043persistencemap/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (planted-proof mechanics, after the first
04_planted.py run returned NO SOURCE on all 3 images; template tables
03/03b were already complete and are unchanged by it): the brightest
targets' predecessor stamps fail the frozen extract() validity rule at
their saturated cores (DQ within r<=3 px), exactly as in the deep-fields
and M13 map amendments. The empirical source stamp is therefore taken
with the same slice, clipped-mean catalogue-excluded ring sky and
aperture code, but without the validity gate, DQ/non-finite pixels
filled 0 before scaling, and the expected A02 recomputed from the same
filled stamp that is planted (candidates tried in decreasing psf_flux
order until a filled stamp with finite A02 > 0 is found). Plant levels,
placement rules, recovery code, PASS band and differential diagnostic
are unchanged; no template statistic is affected.

Amendment 2026-12-14 v2 (figures, presentation only, after viewing
fig1/fig2): fig1's common colour scale was set by single hot pixels in
the Sample-A primary MEAN map (peak about 170 nJy/pix away from centre),
rendering the central template invisible; the common scale is now set
by the peak of the Sample-A primary MEDIAN map (hot pixels saturate
the colour scale, as run). Fig2 axes are clipped to the bulk of
detectors with an on-figure note (full values in tables.txt). No
statistic, threshold or headline number changes. At the same time the
04_planted.py rerun under the v1 amendment completed: frozen median
ratio 1.208 (PASS band 0.80-1.25), stack 1.078, differential median
1.000; bright supplementary median 1.444, stack 1.381, as run.
