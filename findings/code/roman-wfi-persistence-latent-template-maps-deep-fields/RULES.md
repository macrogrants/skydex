# Persistence latent MAP templates, deep fields 1049/1062/1084 — frozen rules
Date frozen: 2026-12-14, BEFORE any successor-image pixel stamp for this
task is read or stacked. (Exposure-header inventory and predecessor
catalogue counts were used only to design the pair/target selection;
no successor pixel statistic of any target has been looked at.)

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR920 roman-wfi-persistence-decay-law (code/work/skydex muse_persistence):
  forced aperture photometry medians of lag-1 latent flux vs predecessor
  brightness/saturation/detector in programs 1084 (297 s) and 1049 (60 s).
  Detector subsets rotated per triple (wfi06 in no block); no 2D stacked
  template map, no radial profile, no per-detector template amplitude.
- muse_lmcpersistence (1018/1006), muse_1061persistence (1061),
  muse_1007/1026/1043/kep/m13/bulge/ecliptic/edf persistence agents:
  bracket aperture measurements in other programs; grep of code/, work/,
  skydex/ muse_*persist* folders and skydex_repo findings for
  "latent map/template/stack", "successor-minus-control" returned NO
  stacked per-detector latent-map product. If such a product appears in
  later folders this task stops and says so.
- Distinct deliverable here: 2D lag-1 latent TEMPLATE maps per
  (program, filter, detector) from stacked successor stamps at the exact
  predecessor detector pixel, minus stacked shifted-control stamps from
  the same successor images, with template amplitudes, radial profiles,
  bootstrap errors, a frozen null-population template, and planted
  latent recovery through the same stamp pipeline. Aperture medians of
  PR920 are quoted, not re-measured as the headline.

## Pairs (frozen)
- 1049/1084: the lag-1 pairs of the 12 PR920 triples (work/muse_persistence/
  triples.csv, read-only): same filter, equal exptime within 2%, gaps
  <15 min, pointing shift >60 arcsec. Detector blocks as in PR920
  (wfi06 not sampled in these two programs; stated as a coverage gap).
- 1062: separated lag-1 pairs defined from data/index/exposures_1062.csv
  (headers only): consecutive exposures, same filter, exptime within 2%,
  start gap in (0,15) min, pointing-centre shift >60 arcsec, greedy
  non-overlapping in mjd order; the EARLIEST such pair per filter
  (6 filters) is taken, all 18 detectors. No other 1062 pair is used.
- Lag 1 only. Cross-filter pairs, same-pointing repeats, lag>=2: excluded.

## Targets (frozen)
- 1049/1084: rows of work/muse_persistence/targets.csv (read-only) with
  contam1 == False. 1062: selected with the PR920 algorithm from the
  cached L4 catalogues in work/transients/cat/1062 (finite x_psf/y_psf,
  kron>0, >25 px from every edge, no neighbour with kron >1% of target
  within 12 px; at most 25 per detector/AB-bin/pair by seeded shuffle
  seed 20261214; contam1 flag = successor-catalogue source within 2.5 px
  with aper04 > 0.005*pred_kron and aper04 > 10*aper04_err).
- PRIMARY sample: saturated flag (image_flags bit 2) and 16 <= AB_kron < 18.
- NULL sample: not saturated and 19 <= AB_kron < 21, capped at 30 per
  (program, filter, detector) by the same seeded shuffle (control
  population; PR920 predicts <=~8 nJy median latent there).
- No target enters because of its successor pixel values.

## Stamp measurement (frozen, 02_stack.py)
L2 *_cal.asdf data+dq read by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion * pixel_area.
For each target and for two shifted controls at (+37,-29) and (-29,+41) px
in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; the sub-pixel rounding is disclosed as a
  small template blurring, common to centre and controls);
- sky = median of stamp pixels with 16 <= r < 20.5 px (r from stamp centre),
  excluding dq!=0 and non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre is
  NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and each
  control are judged independently.
Raw stamps (nJy) and kron-normalised stamps (raw / pred_kron_flux) are
both retained in work/ (not staged).

## Stacking and amplitudes (frozen, 03_templates.py)
For each group (program, filter, detector) and sample, and for pooled
per-detector and per-(program,filter) groups:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal_mean over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a resampled
  target carries its valid control stamps), 1-sigma on A02/A04.
- A group template is MEASURED (amplitude quoted) only if n_valid_centre>=15;
  otherwise it is listed as insufficient in the coverage table.
- Frozen detection rule for a measured group: DETECTED if A02 > 3*sigma_boot
  AND the control-only A02 is within 3*sigma_boot of zero. Otherwise the
  group is reported as a limit (A02 +/- sigma_boot), not a detection.
- Headline per-detector amplitude = normalised A02 (fraction of pred kron)
  of the PRIMARY sample, pooled per detector and per (program,filter,
  detector); raw nJy A02 tabulated alongside. AB mix inside 16-18 is
  tabulated per group (the 16-17 vs 17-18 mix is a known confound).

## Planted latent recovery (frozen, 04_planted.py)
On the first 3 successor images (sorted keys): 12 empirical stamps
(isolated bright catalogue source cutouts from the same image, outer-ring
sky subtracted) scaled to expected A02 of 40/80/160 nJy (4 each), planted
at pixels with no catalogue source within 30 px, dq clean, >30 px from
edges. Recovered with the same stamp code. PASS if median
recovered/expected A02 is in [0.80, 1.25]. The mean planted stack A02 vs
mean expected is also reported.

## Figures (frozen plan)
Fig1 maps: signal_mean templates (raw nJy/pix, common colour scale) for
the largest measured primary groups plus the primary pooled map and the
null pooled map. Fig2: per-detector normalised A02 amplitudes (primary
vs null) with bootstrap errors. Fig3: pooled radial profiles (primary
centre, control, null).

## Scope limits stated in advance
Same-filter equal-exptime lag-1 pairs only; wfi06 absent for 1049/1084
(PR920 rotation) but present for 1062; detector, program, filter, date and
exptime are partially confounded in pooled groups (no hardware correction
recommended from pooled values alone); integer-centre rounding blurs the
template by <0.5 px; predecessor peak fluence not measured (catalogue
saturation flag + kron AB used, as PR920).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_persistencemapsdeep,
work/muse_persistencemapsdeep, skydex/muse_persistencemapsdeep.
No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (mechanics only, found after the first 03_templates.py run had written templates_table.csv and crashed writing summary.json): pandas read_csv interprets the sample label "null" as NaN, so null-population groups were silently dropped by the table writer (targets_all.csv on disk was correct). The label is renamed "nullpop" in targets_all.csv and the scripts; no target, stamp, threshold or estimator changes. The same first run also showed the frozen median-stack diagnostic named in the stacking section had not been computed; it is added as 03b_median.py (diagnostic only, headline mean-stack estimator unchanged).

Amendment 2026-12-14 (planted-proof mechanics): the first 04_planted.py run found no source stamp because it required a fully finite 41x41 stamp while ~2.6% of pixels carry DQ flags in these images. The source stamp is now taken from the brightest isolated valid stamp with its DQ/non-finite pixels set to 0 before scaling; the expected A02 is computed from that same filled stamp, and plants are placed only where DQ is clean, so recovered/expected remains a clean test. No threshold, expected flux, or placement rule changes.

Amendment 2026-12-14 (planted-proof mechanics v2): the v1 run (a) required a fully DQ-clean 41x41 stamp, unattainable when ~2.6% of pixels carry DQ (probability ~e^-44 per stamp), and (b) crashed on a lost summary variable. v2 requires DQ-clean only within r<=5 px of the plant centre (the recovery aperture region; extract() already handles DQ elsewhere). A supplementary bright plant set (expected A02 = 0.001/0.003/0.01/0.03 of the source stamp A02, 4 per image) is added and reported separately as kind=bright; the frozen latent-level set (40/80/160 nJy) and its median-ratio verdict are unchanged and reported as run. Single-stamp noise at 40-160 nJy in 60 s images is tens of nJy, so the stack-level ratio is also reported for the frozen set.

Amendment 2026-12-14 (figures, presentation only): per-(program,filter,detector) MEAN maps at n~50 are dominated by single-stamp outliers (real sky sources/cosmic rays), so Fig1 shows the pooled mean map (headline), the pooled median map and per-group median maps (03c_medmaps.py, diagnostic), labelled as such. Fig2 is split into normalised-primary and raw primary-vs-null panels (null normalised fractions divide by small faint kron fluxes and are not meaningful). No statistic, threshold or headline number changes.
