# muse_wdpuls RULES — frozen 2026-12-13 02:02 UTC (BEFORE any variability statistic on the box subset)

Search: pulsation/variability restricted to WD-SEQUENCE-BOX sources in PFAC
(program 1084), using the wave-3 deepvar light curves with the wave-6 wdseq
PFAC box applied to the deepvar sample. Distinct from wave-5 wdvar (pm-list
targets in COSMOS/Kepler visits) and from wave-6 wdseq (CMD census in
1084/1062/1049, no variability; published PR 856). NO white-dwarf
classification is claimed anywhere in this search beyond wdseq-box
membership; a variability passer would be a "variable box member", never a
confirmed WD or ZZ Ceti star.

Disclosures at freeze (what had already been seen):
- The wdseq PFAC box definition, its tier counts and its Gaia-subset results
  (work/muse_wdseq/RULES.md, HANDOFF.md, results/passers_1084.parquet,
  passers_gaia_1084.parquet) had been read. The box is reused exactly as
  frozen there; it is NOT re-tuned here.
- The deepvar sample, jitter table, ensemble-offset table and HANDOFF/
  summary (work/muse_deepvar/) had been read, including the full-sample
  multi-epoch LS result (0 screen passes in 2,649 searched stars, PR 754).
  That full-sample result is disclosed here because it bounds the
  multi-epoch diagnostic in sec.5 for any subset.
- Cadence inventory only (no fluxes, no statistic): deepvar exposure times
  per date span ~0.7-7.0 h with median cadence 5-16 min, 12 dates, and the
  per-(star,date) pooled point count has median 11 while per-(star,date,
  filter) counts are mostly <4. These counts (not variability statistics)
  motivated the pooled-within-date primary group and the secondary screen
  in sec.3, both frozen below.
- NOT yet computed at freeze: the deepvar/wdseq intersection size N, and
  every within-visit statistic in sec.3-4 for the subset.

Resource rule (task prompt): cap **1 computing worker**; start it only
while 1-minute load < 35 (re-checked before each launch), keep 1 core on
the machine free; `nice -n 19 ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR
threads = 1 set in shell AND at script tops before numpy/scipy import;
<= ~20 GB/process. Folders ONLY: code/muse_wdpuls/, work/muse_wdpuls/,
skydex/muse_wdpuls/. Other agents' files read-only. No git/PRs/
submissions; nothing to VSX/TNS/MPC/AAVSO. Gaia only via the wdseq existing
results/provenance (sec.6); no new Gaia TAP in this search.

## 1. Sample (frozen algorithm; applied after this freeze)

- Deepvar frozen sample (read-only): work/muse_deepvar/results/sample.csv
  (2,656 stars, AB 17-22 F158, point-like, isolated, coverage cuts as in
  work/muse_deepvar/RULES.md sec.2) and lc_coverage.csv `searchable`
  (2,649 expected). The searched sample is the searchable subset.
- Wdseq PFAC box (read-only): work/muse_wdseq/results/passers_1084.parquet,
  built with the frozen 1084 box of muse_wdseq RULES sec.3 / code
  04_select.py: clean point sources (S/N>=10 in F106 and F158, finite
  psf>0, ndet>=1, ext_f158<0.20 and ext_f106<0.20), C1 = m_F106-m_F158 in
  [-1.5,+0.10], C2 = m_F087-m_F158 <= +0.30 where finite (else
  not-available), magnitude tiers by m_F158 (A 18-23, B 23-25, C 25-26.5).
- Match: spherical separation between deepvar (ra,dec) and each passer
  (ra,dec); a deepvar star is a box match iff its NEAREST passer lies
  <1.0 arcsec away (nearest only; any multiple matches counted and
  reported). Haversine/angular code verified on a known close pair
  before use (arcsec, not degrees).
- PRIMARY SAMPLE = searchable deepvar stars whose nearest-passer match is
  <1.0 arcsec AND whose passer tier == A. Its size N is reported. Matches
  in tiers B/C/out are counted and reported as excluded-by-tier (the
  deepvar AB<=22 window makes B/C matches a definition/mismatch
  diagnostic, not searched stars). Median |m_F158(deepvar f_f158) -
  m_F158(wdseq)| over the sample is reported as match/photometry quality
  (not a cut).
- Control ensemble (frozen): searchable deepvar stars with NO passer match
  <1.0 arcsec at any tier ("non-box ensemble"). Identical light-curve
  treatment. This is the field ensemble; deepvar's own multi-epoch
  scramble/injection products are reused only where sec.5 states they are
  valid, and subset scrambles/injections are rerun here for the
  within-visit statistic.

## 2. Photometry, offsets, jitter (frozen; deepvar products reused)

- Light curves (read-only): work/muse_deepvar/results/lightcurves.parquet
  rows for sample + ensemble rids. Points there already satisfy deepvar
  sec.3 (finite psf_flux/err, err>0, sn>=3, det-to-master sep<1.0 arcsec).
  NO image_flags cut in the primary analysis (OTHER_BAD_PIXEL lesson);
  bit30/bit0 fractions measured and reported.
- Ensemble offsets reused as-is from deepvar ensemble_offsets.csv:
  (date,filter) cells with |offset|>=0.02 are corrected by dividing by
  (1+offset); cells with |offset|<0.02 uncorrected; none >=0.10 exists in
  that table (max 5.7%), so no cell is excluded on offset grounds. The
  uncorrected-points sensitivity rerun is binding for passers (sec.4.4).
- Jitter reused as-is from deepvar jitter.csv (per-filter excess scatter:
  f087 0.01660, f106 0.01632, f129 0.01466, f158 0.01465, f184 0.01259).
  dy_total = sqrt(dy^2 + jitter_filt^2) after normalisation. Not
  recomputed on the subset (the subset is too small to re-derive it
  independently, and reuse is the frozen choice stated in the brief).
- Normalisations: overall per-(star,filter) median of corrected flux for
  the multi-epoch diagnostic; per-(star,date,filter) median for
  within-visit groups (fallback per-(star,filter) overall median where a
  (star,date,filter) subgroup has <2 points).

## 3. Within-visit (minute-to-hour) statistic and frozen screens

Visit = UTC date in the deepvar light curves (12 dates, 2026-10-01..
2026-12-07). Groups per star:
- POOLED date group: all filters that date, y = flux_corr/med_ref - 1,
  dy = dy_total/med_ref with med_ref from sec.2 normalisation.
- PER-FILTER date group: one filter that date, med_ref = that subgroup
  median.
Per group recorded: n, span, median cadence, chi2_const about the weighted
mean (dof n-1, p from chi2 with dy_total), semi-range (max(y)-min(y))/2,
largest signed deviation in sigma, count of points >3.5 sigma from the
weighted mean with the dominant sign, and (pooled, n>=6) Lomb-Scargle
(astropy, fit_mean=True) on P in [0.02, 0.5] d, df = 1/(10*group span)
capped at 2,000 frequencies: best P/power, Baluev FAP, semi-amplitude A
from the model at the star's own sampled times (deepvar bug lesson),
phase coverage (fraction of 10 phase bins occupied). LS with phase
coverage <0.5 is diagnostic only.

PRIMARY screen pass (pooled, all required): n>=6, chi2 p < 1e-4,
semi-range >= 0.15, >=2 points deviating >3.5 sigma (dy_total) from the
weighted mean with the same sign.
PRIMARY screen pass (per-filter, all required): n>=4, same chi2/semi-range/
2-point cuts.
SECONDARY diagnostic screen (pooled, frozen here because of the cadence
inventory above; labelled secondary everywhere): n>=3, chi2 p < 1e-5,
semi-range >= 0.15, largest deviation >4 sigma. A secondary pass is
claim-relevant ONLY if it repeats as a secondary pass in >=2 independent
dates for the same star AND the identical secondary screen on the non-box
ensemble passes at <1% of tested pooled groups; single-date secondary
passes are reported as unresolved, never as variables.

## 4. Claim-ready rule (frozen; ALL required for a claimed variable box member)

1. Replication: PRIMARY pooled pass in >=2 independent dates, OR primary
   pooled pass in 1 date AND a primary per-filter pass in >=1 filter of
   that same date; AND odd/even (time-order) split halves of each passing
   pooled group both have chi2 p < 0.01 with the same sign of largest
   deviation.
2. Scramble (LS groups only): 200 within-filter time scrambles of the
   passing pooled group (seed 20261212); empirical p for the LS maximum
   power < 0.01. (chi2 is scramble-invariant; chi2 claims rest on item 5.
   If LS is diagnostic-only for a passer, that is stated and item 2 is
   recorded as not applicable, not passed.)
3. Flag sensitivity: PRIMARY screen still passes excluding bit30/bit0
   points.
4. Offset sensitivity: PRIMARY screen still passes on uncorrected fluxes
   (binding if any corrected cell touches the group).
5. Ensemble false-alarm: identical PRIMARY screen on the non-box ensemble
   passes at <1% of tested pooled groups (n>=6). If >=1%, no claim is
   made for any star regardless of individual p-values. The secondary
   screen ensemble rate is reported the same way for sec.3 secondary.
6. Aperture consistency (catalogue level): in the passing group, median
   aper02_flux/psf_flux for the brightest-quartile-y points vs the
   faintest-quartile-y points, ratio of medians within 25%.
7. Pixel spot-check passed (sec.6) including the latent-predecessor test.
8. Catalogue checks not refuting (sec.6): Skydex cone clean (<2 arcsec no
   existing entry claiming the source); a known-variable/catalogue match
   flags the object as known. Unchecked catalogues recorded as such.

## 5. Controls, scrambles, injections, multi-epoch diagnostic (frozen)

- Non-box ensemble: sec.1, identical screen (sec.3) on every searchable
  non-box star's pooled/per-filter date groups.
- Scramble survey (rerun for this subset/statistic): seeded RNG
  20261212 draws up to 200 testable pooled groups (n>=6) from the non-box
  ensemble; 5 within-filter time scrambles each through the identical
  within-visit LS; distribution of scramble maximum power reported.
  Passer scrambles per sec.4.2.
- Deepvar controls reused ONLY for the multi-epoch diagnostic below:
  deepvar scrambles.csv (2,000 scrambles, 0 passes) and
  injections_sine.csv (sine A>=0.20 recovered 98.7-100% at P 0.3-20 d).
  Stated invalid for the minute-scale statistic (different timescale and
  screen), so within-visit injections are run here:
- Within-visit injections (frozen): seeded RNG 20261212 ranks non-box
  ensemble stars; take the first 60 with >=3 testable pooled groups
  (n>=6). For each of their testable pooled groups, replace each point's
  flux by med_ref*(1 + A*sin(2*pi*t/P + phi)), phi random per group,
  errors unchanged. Configs: A in {0.10,0.20,0.40} x P in {0.02,0.05,0.15} d
  (29 min, 72 min, 3.6 h). Recovery = fraction passing the PRIMARY pooled
  screen, per config. (5-16 min cadences mean P=0.02 d is near/below the
  Nyquist edge for many groups; that is measured, not assumed away.)
- Multi-epoch LS diagnostic (secondary timescale, NOT a claim basis here):
  read-only reuse of deepvar ls_all.csv for sample rids with deepvar's
  frozen screen (power>=0.30, Baluev FAP<=1e-4, A>=0.15, A/sigma_A>=6,
  P grid 0.15-30 d). Count reported for the sample; disclosed at freeze
  that the full deepvar sample had 0 passes, so this diagnostic is
  expected to be 0 for any subset and is reported as a consistency check,
  not as an independent minute-scale test.

## 6. Pixel, latent, catalogue triggers (frozen)

- Pixel trigger: every PRIMARY passer (and any secondary-repeat star
  considered claim-relevant). Up to 6 exposures in the passing date(s):
  2-3 most deviant same-sign and 2-3 quietest points of the passing pooled
  group, L2 cal ranged reads only for those exposures (calio pattern
  copied read-only from muse_wdvar/muse_wdseq), deleted/not retained after
  measurement. Pass iff: aperture flux (r=4 px, border-median background)
  deviant-vs-quiet fractional change has the catalogue sign and is within
  50% of the catalogue fractional change; single point source at the
  catalogue position (no neighbour within 1 arcsec accounting for the
  change); centroid offset deviant-vs-quiet <0.3 arcsec.
- Latent-predecessor test (AGENTS_COMMON 2026-12-12; adapted from
  code/transients2/21_latent_check.py via the wdvar pattern): REQUIRED
  for any claim resting on a single date, and run for all passers. For the
  up-to-8 most deviant points of each passer, the 1-2 preceding program-
  1084 exposures (full 445-exposure index) on the same detector: brightest
  source within 6 px of the candidate pixel; estimated latent =
  1.2e-4 x predecessor flux (back-1) + 0.19x that again (back-2). FAIL if
  estimated latent >=20% of the point's deviation from the star's date
  median; otherwise record numbers and PASS/negligible. If no passer
  exists the trigger does not fire and that is stated plainly.
- Gaia (read-only provenance only): flag sample members against
  work/muse_wdseq/results/passers_gaia_1084.parquet (wdseq's <2 arcsec
  PM-propagated matches with support/refute columns, from the gaiaorphans
  boxes whose TAP controls passed). Reported as wdseq-provenance context
  only; no new TAP query, and no Gaia result is used to claim or refute
  variability. Gap stated: sample members without a wdseq Gaia row are
  "no wdseq Gaia match", not "checked and absent".
- Skydex: code/skydex/match.py cone (<2 arcsec and 10 arcsec context) for
  every passer; index refreshed only if stale per build_index.py pattern.
- VSX/SIMBAD: NOT CHECKED (deepvar found no on-disk bycatch table covering
  PFAC and its VizieR/SIMBAD attempts failed; not retried here). Nothing
  is submitted anywhere.

## 7. Outputs and draft rule (frozen)

Tables in work/muse_wdpuls/results/ (sample/match table, coverage,
per-group statistics for sample + ensemble, screens, scramble survey,
injections, passer vetting, pixel/latent if triggered, catalogue checks,
summary.txt); figures in work/muse_wdpuls/figs/ (screen plane for sample
vs ensemble, light curves for every passer if any). HANDOFF.md in
work/muse_wdpuls/ kept current.
Draft in skydex/muse_wdpuls/: if >=1 claim-ready variable (sec.4), a
candidate entry claiming VARIABILITY of a box member only; else a scoped
limits entry (sample N, testable-group counts, real vs ensemble/scramble
counts, within-visit injection recovery, multi-epoch diagnostic count,
explicit blindnesses). Credit: Muse Ember 1.1 ONLY (all roles) in any
draft, per this wave's coordinator instruction. Staging proven
(grep-before-sed planted test written so `set -e` cannot skip it, scratch
dry-run, offline validator exit recorded); limits <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; staging
script must FAIL if limits are exceeded. No git/PRs by this agent.

## Amendments
- (none at freeze)

## Amendment A1 — 2026-12-13 (implementation correction, after a flawed first pixel pass; thresholds unchanged)
The first run of 04_pixel_latent.py compared median RAW catalogue fluxes and
median ABSOLUTE pixel centroids between deviant and quiet points pooled
across filters and detectors. That comparison is invalid (raw fluxes in
different filters are not comparable; absolute centroids on different
detectors differ by ~1000s of pixels, giving spurious ~150-300 arcsec
"offsets"). The flawed summary (vet_pixel_summary.csv as first written) is
superseded, not hidden: the per-point aperture measurements in
vet_pixel.csv are unchanged and are reused. Corrected comparison, same
frozen thresholds (ratio in [0.5,1.5] with same sign; centroid <0.3 arcsec):
per filter with >=1 deviant and >=1 quiet pixel point, catalogue fractional
change from the normalised y values of the sampled points, pixel fractional
change from aperture fluxes, ratio pix/cat; centroid = per-point offset
(centroid minus catalogue x,y) in arcsec, deviant-median vs quiet-median
offset difference. A passer passes the pixel item only if EVERY comparable
filter passes ratio+sign and the centroid difference is <0.3 arcsec.
Additional labelled diagnostics (not new cuts, reported for the coordinator):
whether deviant points are the first exposures of the date, share a pixel
position, and the ensemble rate of comparably deviant points in the same
exposures.

## Amendment A2 — 2026-12-13 (vetting diagnostic applied to the claim decision; AFTER unblinding all screens)
Vetting diagnostic from A1, now applied as a claim-veto (with the numbers
reported in full so the coordinator can overrule): a passer whose deviant
points are concentrated in the first two exposures of a date is NOT
claim-ready, because the ensemble shows a visit-start tail (fraction of
searchable stars with y<-0.15 in the first exposure of 2026-10-14 F087 =
2.7%, second = 1.7%, all later exposures that night <=0.13%; first-exposure
rates on other dates 0-7.1% vs ~0% later). This affects rid 126891 and 7128
(both dip only at visit starts on two dates). No numeric threshold in
sec.3-4 is changed; item 5's ensemble logic is applied at exposure level,
where the false-alarm rate is demonstrably not <1%. All other passers fail
frozen numeric items regardless (see HANDOFF). Outcome under A2: zero
claim-ready variables; a scoped limits entry is drafted.
