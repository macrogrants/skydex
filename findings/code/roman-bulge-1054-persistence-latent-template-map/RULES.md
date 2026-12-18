# Bulge 1054 persistence latent TEMPLATE MAPS — frozen rules

Date frozen: 2026-12-14, before any successor-image pixel stamp for this
task is read or stacked. Exposure headers, predecessor catalogues and the
already-published predecessor-pixel aperture brackets of
`muse_bulgepersistence` were used only to design the sample; no template
stamp statistic of any target has been looked at for this task. (The
predecessor agent's aperture medians at the same pixels are quoted for
comparison, not refitted as the headline.)

## Novelty / dedup (checked 2026-12-14)
- PR920 `roman-wfi-persistence-decay-law` (muse_persistence): aperture
  medians, programs 1084/1049. No 2D template map.
- `muse_persistencemapsdeep`: 2D lag-1 latent template maps per
  (program, filter, detector) for deep fields 1049/1062/1084, frozen mean
  stack headline, median diagnostic, null population AB19-21, planted
  recovery. Pooled primary A02 80 +/- 8 nJy (median stack 64 nJy), null
  5.6 +/- 3.2 nJy. No bulge (1054) template map exists.
- `muse_bulgepersistence`: program 1054 bracketed aperture limits, lags
  1-4, no detection under its frozen gate; saturated AB<19 pooled
  diff-of-medians -2,278 +/- 423 nJy and unsaturated AB19-21 control
  -1,915 +/- 345 nJy, i.e. predecessor-pixel suppression of order 1-2
  microJy in bulge aperture sums with shifted-control raw medians
  +438..+473 nJy at lag 1; mandatory crowding controls (symmetric-clean
  DOM -1,120 nJy vs not-symclean -6,578 nJy for saturated AB<19). Its
  Sample-A sequences/targets and catxy successor-catalogue cache are
  reused read-only here. No lag>=2, no aperture-median headline, and no
  pooled numbers from any other program are used.
- Distinct deliverable here: 2D lag-1 template maps for bulge 1054 only
  (stacked successor stamps at the exact predecessor pixel minus stacked
  shifted-control stamps from the same images), with radial profiles,
  bootstrap errors, a frozen null population, shifted controls, crowding
  splits as headline caveats (not footnotes), and planted recovery
  through the same stamp pipeline.

## Pairs and targets (frozen)
- Pairs: the 12 lag-1 pairs of Sample A in
  `work/muse_bulgepersistence/seqs.csv` (read-only): same filter and
  exposure time, gaps about 1.6-2.3 min, pointing shifts over 60 arcsec
  (about 1470 arcsec Sep, 406 arcsec 2026-10-07/08, 237 arcsec
  2026-10-12), detector blocks of six rotating over all 18 detectors,
  60.1/66.4 s. Lag 1 only.
- Targets: rows of `work/muse_bulgepersistence/targets.csv` (read-only)
  with sample A and contam1_25 == False (no lag-1 successor catalogue
  source within 2.5 px with aper04 > 0.005*pred_kron and >10 sigma).
  Samples, by predecessor kron AB and saturation flag (image_flags bit 2,
  the `sat` column):
  - primary: saturated, 16 <= AB < 18 (same definition as the deep maps);
  - bright: saturated, AB < 16 (secondary; expected latent flux larger,
    predecessor-pixel suppression also expected from the brackets);
  - nullpop: not saturated, 19 <= AB < 21 (frozen null population; the
    bulge brackets predict it sits at the same suppression level as
    saturated groups, so it is a suppression control as much as a latent
    null — stated in advance).
  No target enters because of its successor pixel values.
- Crowding covariates (computed in 01_select.py from the successor
  catxy cache, predecessor catalogues only otherwise): nearest lag-1
  successor catalogue distance to the centre pixel and to each shifted
  pixel, count of successor catalogue sources within 16 px of centre,
  symclean3 = all three distances > 3 px, plus the predecessor
  `pred_nneigh12` and `pred_nndist` columns.

## Stamp measurement (frozen, stamps_lib.py)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied from
muse_bulgepersistence; nothing written to disk for images);
nJy/pixel = conversion * pixel_area. For each target and for two shifted
controls at (+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 clipping rounds,
  MAD-based, as in muse_bulgepersistence frozen estimator) of ring pixels
  16 <= r < 20.5 px, excluding dq!=0, non-finite, and pixels within 3 px
  of any lag-1 successor catalogue source (catxy cache). The clipped
  mean with catalogue exclusion, not the deep-field median ring, is
  frozen here from the outset because the bulge brackets showed the
  median sky is biased low by 150-200 nJy in dense fields;
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, if fewer than 100 ring pixels are usable, if any pixel within
  r <= 3 px of centre is NaN/non-finite, or if >20% of stamp pixels are
  NaN. Centre and each control are judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
For each group and sample:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) — frozen headline estimator, as in the deep maps;
- signal_median = nanmedian(centre) - nanmedian(controls) — diagnostic;
- A02 = sum of signal over r <= 1.818 px, A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px, for mean and median;
- raw nJy maps and kron-normalised maps (raw / pred_kron) separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets (links the map to the bulge bracket estimators);
- centre raw median A02 tabulated (bounds latent + crowding at centre);
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on mean
  A02/A04 raw and A02 normalised.
A group is MEASURED only if n_valid_centre >= 15. A measured group is
called DETECTED (positive latent template) iff ALL hold: mean A02 > 0;
mean A02 > 3 x bootstrap sigma; control-only mean A02 within 3 sigma of
zero; median-stack A02 > 0; paired-median A02 > 0. For the pooled
overall groups, DETECTED additionally requires the symmetric-clean
primary/bright mean A02 > 0 (crowding gate from the bulge brackets).
Groups failing any item are reported as bracketed template limits
(mean +/- sigma, median, paired median, raw centre median), never as
detections.

## Groups and crowding controls (frozen; mandatory)
Levels: overall per sample; per-detector pooled; per-filter pooled;
per-sequence pooled; per (filter, detector) pooled. Detector, sequence
and filter are partially confounded (rotating blocks of six; each
sequence has one filter), stated wherever pooled values are quoted; no
hardware correction is recommended from pooled values.
Crowding splits for pooled primary (and symclean split for bright):
symclean3 vs not; successor density within 16 px split at its median;
predecessor neighbours within 12 px (0 vs >=1); nearest successor
catalogue distance to centre (<=3, 3-5, >5 px). Each split reports the
same mean/median/paired A02 estimators. No latent value is headlined
from a group whose crowding splits disagree in sign without stating so.
Lag >= 2 templates are out of scope (the bulge bracket decay table is
quoted, not refitted).

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 successor detector-images (sorted keys) of this sample:
empirical stamps (the highest-A02 valid isolated catalogue-source stamp
in the same image, sampled from the catxy positions, outer-ring
clipped-mean sky subtracted via the same extract code, DQ/non-finite
pixels filled 0 before scaling) scaled to expected A02 of 40/80/160 nJy
(frozen set, 4 per image) and, separately labelled, a bright set at
0.001/0.003/0.01/0.03 of the source stamp A02 (4 per image). Plants sit
at pixels >=30 px from any successor catalogue source, >=60 px from
edges, DQ-clean within r <= 5 px, >=60 px from each other. Recovered
with the same stamp code. PASS (frozen band) if the frozen-set median
recovered/expected A02 is in [0.80, 1.25]; the stack ratio (mean
measured / mean expected) and the bright-set verdict are reported
alongside, as run, pass or fail.

## Figures (frozen plan)
Fig1 maps: pooled overall mean and median signal maps for primary,
bright and nullpop, plus primary symclean and not-symclean mean maps
(common scale). Fig2: per-detector mean A02 (primary, bright, nullpop,
bootstrap errors) and the crowding-split A02 points. Fig3: pooled
radial profiles (mean signal per sample, primary control stack).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_bulgepersistencemap/, work/muse_bulgepersistencemap/,
skydex/muse_bulgepersistencemap/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (planted-proof mechanics, after the first 04_planted.py
run returned NO SOURCE on all 3 images and crashed on the resulting empty
frame, before any template result was used): the frozen >=25 px isolation
for the empirical source stamp is unattainable in bulge fields (the first
run screened 300 catalogue positions per image and found none isolated;
successor catalogue density makes the typical nearest-neighbour distance
smaller than 25 px). Source-stamp isolation is relaxed to >=12 px and
plant placement to >=25 px from any successor catalogue source (ring
pixels are still >3 px from every catalogue source at that distance, and
the expected A02 is computed from the same filled stamp, so
recovered/expected remains a clean test of the extraction code). No
planted flux, band, aperture or extraction rule changes. The empty-frame
crash guard is also added.

Amendment 2026-12-14 v2 (planted-proof mechanics, after the >=12 px
rerun still returned NO SOURCE on all 3 images): diagnosed on kurn
(2026-12-14) that bright catalogue-source stamps in these images fail
the frozen stamp-validity core rule because their central pixels carry
DQ flags (saturation), not because of the isolation or ring rules —
39 isolated candidates tried, 0 valid, all failing in the core with
stamp NaN fractions of only 6-13%. The empirical source stamp is
therefore taken with the same slice, catalogue-excluded clipped-mean
ring sky, and aperture code, but without the validity gate, with
DQ/non-finite pixels filled 0 before scaling (as already frozen for
the filled stamp). Plant placement and the recovered-stamp extraction
keep the frozen rules unchanged (DQ-clean core at the plant site).
No planted flux, band or expected-A02 definition changes; the expected
A02 is computed from the same filled stamp that is planted.

Amendment 2026-12-14 v3 (planted-proof diagnostic, after the v2 run):
the frozen absolute planted recovery fails catastrophically in these
crowded images (frozen-set median ratio -27.4, bright-set median -10.2;
measured A02 values cluster near -3,000 nJy almost independent of the
planted flux). Diagnosis: at the frozen >=25 px-from-catalogue plant
sites the aperture sits in an inter-source valley while the 16-20.5 px
sky ring still contains source wings, so the absolute aperture sum
carries a local-background offset of thousands of nJy — the same
crowding offset the shifted-control stacks are designed to cancel.
The frozen absolute test and its band are kept and reported as run
(FAIL). As an additional, clearly labelled diagnostic, 04_planted.py
now also records the unplanted A02 at the identical pixel (same
extract code, before planting) and the differential ratio
(planted minus unplanted)/expected, which isolates the pipeline
response to the planted stamp from the local crowding offset. The
differential diagnostic does not change the frozen verdict.
