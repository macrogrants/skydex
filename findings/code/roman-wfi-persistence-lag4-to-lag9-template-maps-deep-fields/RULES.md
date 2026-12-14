# Persistence lag-4..9 latent TEMPLATE MAPS, deep fields 1049/1062/1084 - frozen rules
Date frozen: 2026-12-16 (kurn), BEFORE any lag>=4 successor-image pixel
stamp for this task is read or stacked. (Exposure-header inventory from
data/index/exposures_*.csv, catalogue-file existence counts, and the
published lag-1/lag-2 template tables were used only to design the
pair/target selection and the planted levels; no lag>=4 successor pixel
statistic of any target has been looked at. The audit script is
code/muse_lag4mapsdeep/00_audit_pairs.py, output
work/muse_lag4mapsdeep/pair_audit.csv + 00_audit.log.)

## Novelty / dedup (checked 2026-12-16 on kurn; stop-check first)
- PR1546 muse_persistencemapsdeep (roman-wfi-persistence-latent-template-
  maps-deep-fields): 2D lag-1 template MAPS for 1049/1062/1084. Its RULES
  and entry state lag>=2 templates were NOT measured.
- muse_lag2mapsdeep (wave 44, roman-wfi-persistence-lag2-lag3-template-
  maps-deep-fields draft): lag-2/lag-3 maps for the same fields, same
  frozen stacking method; its RULES scope section explicitly excludes
  lag>=4 ("lag>=4 and lag-1 re-measurement are out of scope"). This task
  is the distinct lag>=4 map product that task left out.
- PR920 roman-wfi-persistence-decay-law (muse_persistence): forced
  APERTURE medians at lags 1-3 for 1049/1084 only (no lag>=4, no 1062
  lag>=2, no 2D template map at any lag). Quoted as prior, not refit.
- Grep (2026-12-16) of skydex_repo/findings (no lag-4/lag>=4 map filename
  or content), of work/muse_lag2maps*/RULES.md (all state lag>=4 out of
  scope), and of progress-muse.md (only wave-47 launch lines for this
  task and the Kepler-only muse_lag4mapskep): NO lag>=4 template-map
  product for programs 1049/1062/1084 exists. muse_lag4mapskep covers
  Kepler tile 1087 only (distinct field/product, stated there). If a
  lag>=4 deep-field map product appears in a later folder this task
  stops and says so. Proceeded.

## Pairs (frozen; audited from exposure headers only, see pair_audit.csv)
Same frozen stacking method as PR1546/lag2mapsdeep, successors extended
to lags 4-9. A measured (predecessor -> lag-L successor) pair must
satisfy ALL of: consecutive exposures in the program exposure sequence
(time-sorted data/index/exposures_<prog>.csv order; lag = exposure
count from the predecessor), same filter as the predecessor, exposure
time within 2% of the predecessor, every step gap < 15 min, elapsed
dt from predecessor < 90 min, and cumulative pointing-centre shift
from the predecessor > 60 arcsec (so the latent pixel looks at
different sky; a step shift of ~0 between successive successors is
allowed, as in the 1062 pattern at lag 2).
Audit horizon: lags 4-9 inclusive are audited and measured wherever
the criteria pass. Lag >= 10 is out of scope even where a sequence
would pass (stated coverage limit, frozen here before stamps).
- 1049 (4 PR920 triples, 60 s): lag 4 passes 4/4; lags 5, 6, 7 pass
  2/4 (the two triples whose filter block continues); lag 8, 9 pass
  0/4 (next filter block or next visit, step gap ~7.5 h).
- 1084 (8 PR920 triples, 294 s): lag 4 passes 3/8 (five triples are
  4-exposure pointing cycles: lag 4 returns to the predecessor
  pointing, cumulative shift ~0 arcsec, excluded by the >60 arcsec
  rule); lags 5, 6, 7 pass 8/8; lag 8 passes 3/8 (the cycle triples
  return to the predecessor pointing again at lag 8); lag 9 passes
  7/8 (one triple reaches the next visit, step gap ~85 h).
- 1062 (6 earliest separated lag-1 pairs of PR1546, 306.8/408.0 s):
  lags 4-9 pass 0/6 at every lag (pred+4 onward is the next filter
  block, a return to the predecessor pointing, or unequal exptime).
  Program 1062 therefore contributes NO lag>=4 template at any lag;
  stated as a frozen coverage gap. No cross-filter successor is
  substituted (the nJy/pixel conversion is filter-bound, as in
  PR920/PR1546/lag2mapsdeep).
- Headline pooled template per lag = all programs with passing pairs
  at that lag (1049+1084 at lags 4-7; 1084 only at lags 8-9), never
  pooled across lags and never described as including 1062.
- Lag 1 is not re-stamped. PR1546 lag-1 template amplitudes (published
  tables, read-only) are the lag-1 reference for decay ratios; a
  paired per-target lagL/lag-1 diagnostic uses the PR1546 aperture
  scalars (work/muse_persistencemapsdeep/aperture_scalars.npz,
  read-only) on the intersection of valid targets, labelled diagnostic.
  Lag-2/lag-3 template amplitudes from muse_lag2mapsdeep are quoted
  as the adjacent-lag reference in the entry text (its tables on disk
  at entry-writing time; if its final table differs, the quoted
  values are taken from its final templates_table.csv, mechanics only).

## Targets (frozen)
- Predecessor target rows are exactly the PR1546 target list
  (work/muse_persistencemapsdeep/targets_all.csv, read-only): isolated
  predecessors, contam1 == False at lag 1, PRIMARY = saturated flag
  (image_flags bit 2) and 16 <= AB_kron < 18; NULLPOP = not saturated
  and 19 <= AB_kron < 21, capped at 30 per (program, filter, detector).
  No target enters or leaves because of its lag>=4 pixels.
- One target-lag row is created per (PR1546 target, lag) whose pair
  passes the audit above. Additional catalogue-only lag-L contamination
  exclusions (PR920 rules, frozen here before stamps): exclude a target
  from the lag-L sample if (a) the lag-L successor catalogue (same
  detector) has a source within 2.5 px of the predecessor pixel with
  aper04 > 0.005*pred_kron and aper04 > 10*aper04_err, or (b) ANY
  intervening successor catalogue (lags 1..L-1, each at its own filter
  from the exposure table) has a source within 3 px passing the same
  flux test (a bright star that sat on the pixel intervening - including
  the predecessor star itself if a pointing cycle returns it to the
  pixel, as at 1084 lags 4 and 8 for the cycle triples - would inject
  its own latent into this lag). If a required catalogue file were
  missing the target would be excluded as untestable (inventory on
  2026-12-16: all successor and intervening catalogues for passing
  pairs exist under work/transients/cat/, 0 missing; stated, and the
  selector asserts it). Excluded rows are counted and flagged, not
  dropped silently. Primary/nullpop definitions unchanged by lag.

## Stamp measurement (frozen; identical to PR1546/lag2mapsdeep stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion * pixel_area.
For each kept target at each lag and for two shifted controls at
(+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in PR1546);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel; dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring pixels
  usable, any pixel within r<=3 px of centre NaN/non-finite, or >20%
  of stamp pixels NaN. Centre and controls judged independently.
Raw stamps and kron-normalised stamps both retained in work/ (not staged).

## Stacking and amplitudes (frozen; identical estimators to PR1546)
For each group (lag, program, filter, detector, sample) and pooled
per-(lag,detector), per-(lag,program,filter), per-(lag,program) and
per-lag overall groups:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal_mean over centre distance <=1.818 px; A04 = r<=3.636 px;
  peak = max within r<=2 px; radial means in [0,1),[1,2),[2,3),[3,5),
  [5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on A02/A04.
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule (per group): DETECTED if A02 > 3*sigma_boot AND
  control-only A02 within 3*sigma_boot of zero. Otherwise reported as a
  limit (A02 +/- sigma_boot), not a detection.
- Decay ratios (diagnostic, from template amplitudes): lagL/lag-1 =
  median-stack A02 at lag L divided by PR1546 median-stack A02 at lag 1,
  per pooled/program/filter group; paired per-target median of
  (centre-control A02 at lag L)/(centre-control A02 at lag 1) on the
  valid intersection, restricted to lag-1 paired A02 > 30 nJy as PR920.

## Planted latent recovery (frozen)
Empirical stamps from the brightest isolated catalogue source in the
same image (outer-ring sky subtracted via extract(); DQ/non-finite
pixels set to 0 only inside the source stamp before scaling; expected
A02 from that filled stamp), planted at pixels with no catalogue source
within 30 px, DQ clean within r<=5 px of plant centre, >30 px from
edges, plants >=60 px apart. Images: the first lag-4 successor
detector-image (sorted keys) of each program WITH a lag-4 pair
(1049, 1084; 1062 has none and contributes no planted image).
- Frozen latent-level set at lag>=4 levels: expected A02 cycling
  10/20/40 nJy (the same levels as lag2mapsdeep, kept identical so the
  stack-ratio statistic is comparable across lags; the lag>=4
  expectation from PR920 decay is at or below the lag-2 level, i.e.
  of order 10 nJy in the pooled template), 12 plants per image,
  24 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 24 frozen plants) is in
  [0.80, 1.25]. The pooled median ratio and per-program stack ratios
  are reported regardless. Rationale frozen in advance (identical to
  lag2mapsdeep): PR1546 measured single-stamp A02 scatter ~107 nJy in
  the 60 s planted images, larger than a 10-40 nJy plant, so a
  single-stamp median ratio at these levels is noise-dominated by
  construction; the stack ratio is the level-recovery statistic. A
  FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the original
  median-ratio band [0.80, 1.25] as in PR1546.

## Figures (frozen plan)
Fig1 maps: rows = lags 4-9, columns = pooled primary MEAN stack
(headline), pooled primary median stack (diagnostic), pooled nullpop
mean stack; common colour scale in nJy/pixel; a lag with no measured
overall group shows an empty panel labelled unmeasured. Fig2:
per-detector primary A02 by lag (normalised top, raw primary vs
nullpop bottom) with bootstrap errors, as in lag2mapsdeep Fig2. Fig3:
pooled radial profiles by lag (primary signal, nullpop signal, lag-4
primary control stack as reference).

## Scope limits stated in advance
Same-filter equal-exptime separated successors only, lags 4-9;
lag>=10 not audited or measured (horizon limit stated here); cross-
filter successors, same-pointing returns (cumulative shift <=60 arcsec,
incl. 1084 cycle-triple lags 4 and 8) and lag-1/2/3 re-measurement are
out of scope; program 1062 contributes no lag>=4 pair at any lag
(audit 0/6 at lags 4-9); wfi06 absent for 1049/1084 (PR920 rotation)
and absent at lag>=4 entirely (its only deep-field rows are 1062);
detector/program/filter/date/exptime partially confounded in pooled
groups (no hardware correction from pooled values alone); integer-
centre rounding blurs templates by <0.5 px; predecessor peak fluence
not measured (catalogue saturation flag + kron AB); elapsed time and
lag count confounded (near-constant cadence within a program; lag-9
dt reaches ~65 min in 1084 vs ~14 min in 1049 at lag 7, stated per
group). Expectation stated in advance (not a result): the frozen
intervening-catalogue exclusion will remove most targets of the 1084
pointing-cycle triples at lags 5-7 and 9, because the predecessor star
itself re-sits on the pixel at lags 4 and 8; kept counts per lag are
reported in the tables either way.

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_lag4mapsdeep,
work/muse_lag4mapsdeep, skydex/muse_lag4mapsdeep. No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

## Amendment 2026-12-16 (mechanics, after stacking, before entry writing)
Figure presentation only, no threshold or estimator change: fig1 common
colour scale fixed at vmax=+3 nJy/pixel (vmin=-1.05) instead of the
data-driven peak, because mean-stack outlier pixels reach 15-73
nJy/pixel at lags 5-9 and hid the few-nJy templates; outlier pixels
saturate at the scale edge and are discussed as outlier-dominated mean
maps in the entry. The fig1 save loop gained lower dpi steps so the
file stays within the 150 KB image limit.
Entry mechanics 2026-12-16 (after first entry generation, before any
staging was kept): (1) a colon-space inside the plain-scalar claim was
reworded to a comma (YAML validity; no numbers changed) - caught by the
offline validator run with SKYDEX_REPO_ROOT set to the scratch repo,
which is the run recorded in the HANDOFF; (2) the claim phrase for the
5798 valid centre stamps was corrected from "primary" to "primary plus
null population" (5798 is the total over both samples; primary-only
per-lag counts are in the tables); (3) the bundled tables were split
into tables.txt (279 KB) and tables_radial.txt (439 KB) so each staged
file stays under the 500 KB limit. No frozen estimator, threshold,
target, pair or verdict changed in any of these.
