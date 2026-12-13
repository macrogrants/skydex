# muse_gaia4pm — frozen rules

Date frozen: 2026-12-13 05:35 UTC, BEFORE any Gaia DR4 matching for this
search (Roman-side sample/epoch inventory and prior-work reading below are
done and disclosed; no DR4 row has been matched to any Roman position yet).
Worker cap (task brief): **1 computing worker**, launch only while 1-min
load <35 re-checked per launch, keep 1 core on kurn free, `nice -n 19
ionice -c3`, thread vars OMP/OPENBLAS/MKL/NUMEXPR=1 set before numpy,
<=~20 GB. Folders ONLY: `code/muse_gaia4pm/`, `work/muse_gaia4pm/`,
`skydex/muse_gaia4pm/`. No git/PRs/submissions; nothing to MPC.

## Question
Gaia DR4 proper motions correlated with Roman positions/fluxes in deep
fields 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC):
(a) high-proper-motion Roman sources carrying DR4 PMs, not in pm lists;
(b) PM-anomaly candidates — Roman–Gaia long-baseline displacement
inconsistent with the DR4 PM (acceleration/binary or mismatched source —
the two are distinguished only as far as the stated baselines allow).

## Prior work seen and disclosed (read before freeze, 2026-12-13)
- `work/muse_gaiaorphans/RULES.md` (frozen 2026-12-12 + amendments A1–A5),
  `HANDOFF.md`, `summary.txt`: 20,374 bright point-like Roman sources
  (F158<=20; 1049: 3,372, 1062: 2,902, 1084: 14,100), DR3-propagated
  matching recipe (1.0" primary on PM-propagated positions, 2-param at
  catalogue position, 1–5" extended tier reported separately,
  ±60" shifted controls), 0 novel orphan candidates, limits entry PR 825
  (merged 2026-12-12). That recipe is reused here for DR4, read-only.
- `work/muse_astrompm/RULES.md` + HANDOFF (PR 906
  `roman-gaia-pm-anomaly-census-measurement`, merged): a DR3-based
  Roman–Gaia PM-anomaly RATE census for 1049+1062 only (1084 excluded, no
  pm products), Method A = local-frame-corrected residual of Roman vs
  DR3-propagated positions within a 0.5" match (headline |A|>=2 mas/yr,
  S>=5; rates per 1000, CLEAN 3/261 in 1049 and 2/347 in 1062), Method B =
  pm_all Roman PM vs Gaia PM. It listed 5 pixel-checked follow-up
  candidates (`work/muse_astrompm/candidates_pixel.csv`, 4 PASS 1 FAIL,
  no individual claim). **This search isDR4-specific and distinct**: DR4
  table/epoch/PMs, all three fields including 1084, a high-PM-not-in-pm-
  lists subset (a), and the extended-tier long-baseline anomaly (b)
  defined below. The 5 astrompm candidates (by Gaia source_id and by
  position) will be flagged "known astrompm follow-up, not re-claimed"
  and excluded from any new-candidate list. Its aggregate DR3 rates are
  prior art, not re-derived here.
- Wave-8 `muse_gaia4new` (in progress, read before freeze):
  `work/muse_gaia4new/RULES.md` froze 2026-12-13 05:13 UTC (DR4-new vs
  DR3 matches, parallax/PM-supported), and its TAP inventory is running
  (parallel agent): its log already shows `gaiadr4.gaia_source` and
  `gaiadr4.all_source_astrometry` listed in TAP_SCHEMA with columns
  including pmra/pmdec + errors, parallax, ref_epoch. That inventory is
  NOT trusted here until this search's own inventory + controls pass
  (below); no gaia4new match result exists yet to copy. gaia4new and
  this search are complementary (theirs: DR4-vs-DR3 novelty; ours:
  DR4-PM high-motion subset + PM anomalies), positions will be
  cross-flagged if both survive.
- pm mover lists (read-only, flagged known, NEVER re-claimed):
  PR 532 COSMOS fast WD J100000-023101, PR 533 COSMOS faint PM batch
  (`work/pm/cosmos/products/cosmos_candidates_final.csv`),
  PR 564 EDFS PM batch (`work/pm/edfs1062/products/edfs_candidates.csv`),
  preliminary Kepler list
  (`work/pm/kepler1087/products/kepler_candidates.csv`, field 1087 —
  position dedupe run anyway, no overlap expected), and gaiaorphans
  known-pm triage rows. 1084 has no pm list (no first-epoch catalogue);
  stated, so "not in pm lists" for 1084 means exactly that absence.

## Samples (frozen; cached catalogues read-only)
Reuse gaiaorphans bright point-like samples unchanged:
`work/muse_gaiaorphans/sample_{1049,1062,1084}.parquet`
(F158 AB<=20, S/N>=10; 1049/1062 pm point-like cuts ext<=0.5,
0.5<=sharp<=1.1; 1084 ext<=0.5, ell<=0.5, sharp in [0.3,1.3]).
Counts: 1049: 3,372; 1062: 2,902; 1084: 14,100. All three fields searched.
Per-epoch Roman positions and their actual epochs (inventoried before
freeze, the ONLY short baselines that exist — stated exactly):
- 1049: `work/pm/cosmos/roman_master.parquet` epoch means xi_ep0/1/2
  (arcsec tangent plane, filter-pooled) at exposure epochs from
  `work/pm/cosmos/exposures.csv`: epoch 0 MJD 61337.45, epoch 1 MJD
  61356.06, epoch 2 MJD 61382.13. Span 44.7 d = 0.122 yr.
- 1062: `work/pm/edfs1062/roman_master.parquet` xi_ep0/1 at MJD
  61312.23 and 61324.85 (`work/pm/edfs1062/exposures.csv`). Span 12.6 d
  = 0.035 yr. (Master also carries an epoch-2 column in roman_det, but
  sample sources have nep<=2; only epochs 0/1 are used. Stated.)
- 1084: `work/muse_gaiaorphans/pervisit_1084.parquet` per-visit mean
  positions (lab, visit, ra, dec, mag, n). Visit MJD is obtained by
  matching the visit id to the exposure-name prefix in
  `data/index/exposures_1084.csv` (visit `02002001001001` appears in
  `r0108402002001001001_...`); per-visit MJD = median `mjd_mid` of its
  exposures. Visits span MJD 61314.3–61381.1 (66.7 d = 0.183 yr). If a
  visit has no exposure-prefix match it is dropped from the short-
  baseline fit (count stated); if the mapping fails wholesale, 1084
  short-baseline PM is NOT MEASURED (stated, not invented).
Roman positional sigma per source: 1049/1062 from roman_master
xstd/ystd (arcsec) / sqrt(nexp), floored at 0.010 arcsec; 1084 from the
scatter of its per-visit positions about their mean / sqrt(nvis),
floored at 0.010 arcsec.

## FIRST: DR4 TAP inventory + controls (before any matching)
Service: ESA Gaia TAP sync `https://gea.esac.esa.int/tap-server/tap/sync`,
generic User-Agent `sky-gaia4pm/1.0`, sequential (1 concurrent), timeout
180 s per request, max 3 attempts with 5 s back-off. Read-only, no scraping.
1. `TAP_SCHEMA.tables`/`schemas`: list all tables in schemas matching
   `%gaia%`/`%dr4%`; cache raw CSVs. Identify the DR4 astrometry table(s):
   the gaia_source-equivalent (`gaiadr4.gaia_source` expected) and
   `gaiadr4.all_source_astrometry`.
2. `TAP_SCHEMA.columns` for each candidate: record ra/dec, pmra/pmdec +
   errors, parallax + error, ref_epoch, phot_g/bp/rp_mean_mag,
   astrometric_params_solved, ruwe, ra_error/dec_error if present.
   Record the table's stated ref_epoch (per-source `ref_epoch` column if
   present, else the median of the returned rows — stated which).
3. **Must-return controls BEFORE trusting any empty result**, on the DR4
   astrometry table itself: (i) a cone on a known high-PM star — Barnard's
   star (RA 269.454, Dec +4.734, PM ~10.3 arcsec/yr): radius 0.1 deg must
   return rows, and its returned row must carry |PM| > 1000 mas/yr
   (verifies PM columns, not just row existence); (ii) a 2-arcsec cone
   round-tripping the first returned row. If either fails, DR4 empties
   are NOT trusted and the DR4 branch stops as NOT CHECKED.
4. Unreachable (no table listed, or control fails after retries) =
   NOT CHECKED, stated per table; no web scraping, no DR3 substitution
   presented as DR4.
5. If controls pass: query the chosen table in the three field boxes
   (1049: RA 149.0–151.5, Dec 1.2–3.2; 1062: RA 56.5–61.0, Dec −50.8––48.0;
   1084: RA 259.5–267.5, Dec 71.5–74.5) in 0.5-deg Dec strips, sequential,
   caching per strip; state rows per box. Table choice (frozen): primary
   = `gaiadr4.gaia_source` if listed and control passes (its documented
   high-quality-astrometry subset); `all_source_astrometry` is inventoried
   and control-checked but only queried for boxes if gaia_source is absent
   — sources present only there are a stated limitation if not queried.

## Matching and propagation (frozen)
DR4 epoch: per-source `ref_epoch` if finite, else table median ref_epoch
(recorded). Roman epoch: per-field median sample MJD (1049/1062 from
sample `mjd`; 1084 = median `mjd_mid` of exposures_1084.csv, 61327.37).
Propagate each Gaia source with finite pmra/pmdec from ref_epoch to the
Roman epoch (linear, pmra is on-sky Δα*): ra += pmra*dt/(3.6e6 cos dec),
dec += pmdec*dt/3.6e6 (dt in years). 2-parameter sources (no PM) stay at
catalogue position for the catalogue tier only.
Tiers (radii frozen): propagated distance <=1.0" = primary match;
1.0–5.0" = extended pool (anomaly screening, never counted as matched);
catalogue-position distance <=1.0" for 2-param sources = catalogue match.
Nearest neighbour computed both ways; record d_prop, d_cat, both ids.
Controls (frozen): shift every Roman position by ±60" in RA and Dec
(4 shifts, cos dec applied), re-run identical matching; report real vs
each shift for (a) high-PM counts and (b) anomaly counts, per field.

## (a) High-PM subset (frozen definition)
A primary-matched (or catalogue-tier, PM n/a — excluded from (a) by
construction) Roman source is (a)-HIGH-PM iff ALL of:
- PMtot = sqrt(pmra^2+pmdec^2) > 100 mas/yr (headline threshold;
  >50 and >200 mas/yr tallied for context);
- PM S/N = sqrt((pmra/pmra_error)^2 + (pmdec/pmdec_error)^2) >= 5
  (finite errors >0 required);
- not in pm lists: no pm-list position within 2.0" (532/533 lists for
  1049, 564 for 1062, Kepler preliminary list all fields) and Gaia
  source_id not among the 5 astrompm follow-up candidates;
- parallax tier recorded: plx/parallax_error >=5 / 3–5 / <3 / missing
  (distance 1000/parallax pc quoted only if S/N>=3, flagged inferred).
(a) objects are "Roman sources with DR4 high PM, not in the Roman pm
lists" — Gaia knows these PMs; no discovery-of-motion claim is made.

## (b) PM-anomaly subsets (frozen definitions, exactly what is measurable)
SHORT baseline (Roman-epoch PMs): PM_Roman from a per-axis linear fit to
the epoch positions listed under Samples (1049: 3 epochs/44.7 d;
1062: 2 epochs/12.6 d; 1084: per-visit, only with the MJD mapping above),
errors from per-epoch scatters. SHORT anomaly iff primary-matched with
DR4 PM S/N>=5 AND Roman PM S/N>=3 AND |PM_Roman − PM_DR4| exceeds
5 sigma (2-D: sqrt(sum over axes of (diff/sigma_comb)^2) > 5, sigma_comb
= quadrature of Roman-fit and DR4 PM errors) AND |diff| > 20 mas/yr
(systematics floor). It is stated in advance that 1062's 12.6-d and
1049's 44.7-d baselines give PM errors of order (pos. sigma / span) ~
tens to hundreds of mas/yr, so SHORT anomalies are expected to be rare
or absent; counts and sensitivities are reported either way. No
acceleration is claimed from SHORT alone.
LONG baseline (Gaia→Roman residual): for extended-pool counterparts
(nearest DR4 by propagated position, 1.0" < d_prop <= 5.0", PM S/N>=5):
residual vector R = Roman − Gaia-propagated-to-Roman-epoch, corrected by
the per-field vector-median residual of that field's primary matches
(local frame offset; recorded). sigma_R per axis = sqrt(Gaia pos err^2 +
(pm err * dt)^2 + Roman sigma^2) (mas; correlations ignored, stated;
Gaia ra_error used as on-sky mas). LONG anomaly iff ALL of:
|R| > 1.0" (fails primary by construction) AND 2-D sigma_R significance
> 5 AND flux plausibility |G − F158 − field_median(G−F158)| < 2.0 mag
(median from primary matches; G missing = not claimable) AND the same
Gaia id is nearest by catalogue position too AND no other sample Roman
source lies closer (propagated) to that Gaia id (both-ways nearest).
Sub-class (only where SHORT is measured): LONG+SHORT-consistent =
Roman PM agrees with DR4 PM within 3 sigma but LONG residual >5 sigma
(constant offset: mismatched counterpart or photocentre offset —
NOT called acceleration/binary); LONG+SHORT-disagreeing = both
baselines inconsistent with the DR4 PM (acceleration/mismatch, stated
as inconsistent, no orbital claim). Without a measured SHORT, LONG is
reported as "long-baseline inconsistent, cause undetermined".
No binary/orbital claim is made anywhere in this search.

## Per-object follow-up (frozen, in order, for (a) and (b) passers)
1. Numbers: DR4 pmra/pmdec + errors, PMtot, PM S/N, parallax + tier;
   Roman mags/colours, sharp/ext/fwhm/ell, nexp/nep/nvis, edge metrics;
   SHORT PM_Romans and epochs used where measured; d_prop/d_cat.
2. Dedupe (read-only): pm lists PR 532/533/564 + Kepler preliminary list
   (2.0"), astrompm candidate ids/positions, gaiaorphans triage classes.
   Flagged-known objects are listed as such, never re-claimed.
3. Skydex check via `code/skydex/match.py` only (record index version);
   matches within 10" recorded.
4. Pixel check for every claimed candidate: L3 coadd stamps (gaiaorphans
   photlib approach copied into code/muse_gaia4pm/, CHAIN_DIR own folder);
   needed stamps only, delete raw chain caches after, keep small PNGs.
   PASS (frozen): compact stellar PSF centred within ~2 px (~0.22") of the
   Roman catalogue cross in F158 and a second filter where available, no
   second peak >10% of main within 2". Absent/offset/blended/edge = FAIL.
5. Latent statement per claim (adapted from
   `code/transients2/21_latent_check.py`): candidates resting on >=4
   exposures in >=2 epochs/filters (catalogue samples above) are NOT
   single-visit and the latent-predecessor test is stated inapplicable to
   them; any claimed candidate with nexp<=2 or a single Roman epoch/date
   gets the predecessor test (1–2 preceding exposures, same detector,
   bright AB<~18 star at same pixel => latent-suspect => not claimed),
   outcome recorded per object.

## Skydex drafting (frozen)
Draft in `skydex/muse_gaia4pm/` ONLY for (a)/(b) objects passing the
frozen cuts + pixel PASS (+ latent where required); otherwise a scoped
matching/limits entry (coordinator decides). Credit wording (task
brief): discoverer `"@pmcao, Anna Cao, Alex Cao"`; found_by
`"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"`;
measured_by `"@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products"`.
Staging proven: grep-before-sed planted-bad-file test in a scratch
dry-run, offline validator, limits <=95 files / <4 MB / <=500 KB per
file / <=150 KB per cutout / short_description <=120 chars; staging
script fails if file-count or total-size limits are exceeded.

## Amendments
### A1 — 2026-12-13 ~05:50 UTC (control-query refinement only; NO box matching yet, NO Roman survivor seen)
Seen: first Barnard control on `gaiadr4.gaia_source` returned 20 rows
(TOP 20, arbitrary order — cone neighbours only, max PMtot 12.5 mas/yr);
Barnard (G~8.8) is evidently not in the gaia_source high-quality subset
(it has a dedicated `bright_source_astrometry` table), and the
`all_source_astrometry` control errored (HTTP 400: that table has
`raw_g_mean_mag`, not `phot_g_mean_mag`). TAP path itself returned rows,
so this is a control-design fault, not a TAP failure. Amendment:
control cones use radius 0.02 deg and TOP 50 (no arbitrary truncation);
Barnard is checked on `bright_source_astrometry` and
`all_source_astrometry` (column-correct query) as well as gaia_source;
Proxima Centauri (RA 217.427, Dec −62.680, PMtot ~3850 mas/yr, G~11) is
added as a second high-PM control star expected in gaia_source. Pass
criterion unchanged: rows returned AND a PMtot>1000 mas/yr row for the
named star. Primary table choice unchanged; box queries still wait for
a PASS. ref_epoch seen in returned rows: 2017.5.
### A2 — 2026-12-13 ~06:05 UTC (query-mechanics only; no matching yet)
Seen: the frozen 0.5-deg box-strip BETWEEN queries all fail HTTP 408
"Job timeout/aborted" at ESA (4 attempts each; same failure in the
parallel gaia4new log) — the box scan does not use the spatial index
under current load. CONTAINS/CIRCLE cone queries on the same table
succeed (Barnard controls here; parallel gaiadr4new inventory). Amendment:
query overlapping cones (radius 0.9 deg, centres on a 1.2-deg grid
covering each frozen box plus 0.3-deg margin), dedupe by source_id, then
filter to the frozen boxes locally. Boxes, columns, table and all
matching/anomaly definitions unchanged. Strips that still fail after
retries are logged as missing tiles with their cone footprints.
### A3 — 2026-12-13 ~06:25 UTC (epoch-conversion bug fix; first match run discarded)
Seen in the first 03_match run (before any candidate was used): the
MJD-to-year conversion printed roman_yr = 2042.87 for 1049 — wrong
zero-point (51544.5 is MJD 2000-01-01, not J2016.0). J2016.0 is MJD
57388.5, giving 2026.87 for MJD 61358.6. The buggy run over-propagated
Gaia PMs by ~16.4 yr (dt ~25.4 yr instead of ~9.4 yr), which moved
genuine >100 mas/yr sources out of the 1" primary radius (highpm=0
everywhere — an artefact signature). That run's outputs are discarded
in full. Fix: yr = 2016.0 + (mjd − 57388.5)/365.25 in 03 and 04
(04 slopes are offset-invariant; fixed for consistency). No cut,
radius, or definition changes. Rerun from scratch.
### A4 — 2026-12-13 ~06:40 UTC (1084 SHORT sigma fix; first 04 run discarded)
Seen in first 04 run canary (primary, Gaia PM S/N>=10): 1084 median
2-D diff-SNR 3.88 and 773 SHORT "anomalies" — the per-visit sigma used
std(visit positions)/sqrt(nvis) as the error of EACH visit position
(double-division), underestimating slope errors by ~sqrt(nvis) and
ignoring visit-to-visit mosaic frame offsets (canary median diff
+48/−30 mas/yr). 1049/1062 canaries are sane (med diff-SNR 1.95/2.23,
0 SHORT anomalies). Amendment: 1084 per-visit sigma = std of the
source's visit positions (floored 0.010"), no sqrt(nvis) division;
first 04 output discarded and rerun. No cut/definition changes; if the
corrected canary still shows median diff-SNR >>1, 1084 SHORT results
are reported as systematics-dominated with that stated.
### A5 — 2026-12-13 ~06:55 UTC (SHORT empirical recalibration; canary-driven)
Seen: after the A4 sigma fix the 1084 canary still fails (median diff-SNR
3.48, median diff +42/−29 mas/yr; 442 formal SHORT passers) — L3
per-visit mosaic frame offsets drift with time and formal errors do not
capture them (the 0.010" floor dominated both runs). 1049/1062 canaries
(median diff-SNR 1.95/2.23, n=9/14) show the same effect at ~2x. Formal-
error SHORT significance is therefore not trusted in any field.
Amendment (astrompm-style empirical calibration, population = ALL
primary-matched sources with a measured Roman PM, not the candidates):
per field, subtract the median diff vector and scale per-axis diffs by
1.4826*MAD. SHORT anomaly now requires BOTH formal 2-D diff-SNR >5 AND
empirical 2-D diff-SNR >5 AND |diff−median| >20 mas/yr AND Roman PM
S/N>=3 (formal) AND DR4 PM S/N>=5 (unchanged gates). First/second 04
runs discarded. This can only remove 1084/1049/1062 SHORT passers
relative to the formal definition; counts and canary stats are reported
for both formal and empirical significances.
