# muse_cvnovae RULES — frozen 2026-12-13T14:04Z (before any outburst screening of the sample)

Search: dwarf-nova-like outburst candidates in PFAC (program 1084) deepvar
light curves — isolated multi-point brightenings lasting 1-3 sampled nights,
recurring or single, pixel-verified. Distinct from muse_flare (wave 7 sibling:
single-epoch spikes, pixel/latent falsified both candidates; this search
requires sustained >=1-night elevated states in >=2 consecutive exposures/
filters and recurrence tests), from muse_deepvar (PR 754 periodic sine search,
0 passes), muse_pfaceclipse (PR 849 BLS dips) and muse_microlens (PR 850).
Nothing is reported to VSX/TNS/MPC/GCN by this search.

Machine rules (task brief, wave 9): at most **1 computing worker**, start a
worker only while 1-minute load < 35 (re-checked per launch), keep 1 core
free, `nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set
before numpy/scipy import, no process above ~20 GB. Folders ONLY:
`code/muse_cvnovae/`, `work/muse_cvnovae/`, `skydex/muse_cvnovae/`.
No git/PRs/submissions. Skydex novelty via `code/skydex/match.py`;
SIMBAD/VSX only with a working control query or an on-disk table covering
PFAC, else recorded "not checked".

## 1. Sample (frozen; read-only reuse with provenance)

Reuse the muse_deepvar products read-only (never edited), sha256 recorded in
`work/muse_cvnovae/input_sha256.txt` (2026-12-13):
- `work/muse_deepvar/results/lightcurves.parquet` (328,365 points),
- `work/muse_deepvar/results/sample.csv` (2,656 frozen-sample stars: AB 17-22
  in F158, point-like ext_f158<=0.2, isolated nn>=1.5 arcsec, edge>=10,
  coverage cuts of deepvar RULES sec.2),
- `work/muse_deepvar/results/lc_coverage.csv` (2,649 stars meet >=40 points,
  >=6 dates, >=3 filters with >=5 points — the **searched sample, N=2,649**),
- `work/muse_deepvar/results/jitter.csv` (per-filter jitter 0.0126-0.0166),
- `work/muse_deepvar/results/ensemble_offsets.csv` (60 date-filter cells;
  5 cells with |offset|>=0.02 corrected in deepvar, worst -5.7% 2026-12-06
  F087; none >=0.10),
- `work/muse_deepvar/RULES.md` / `HANDOFF.md` and `work/muse_flare/RULES.md` /
  `HANDOFF.md` (provenance: source work/ucd/p1084_p00, 250 cached exposures,
  12 nights 2026-10-01..12-07, MJD 61314.33-61381.06, filters
  F087/F106/F129/F158/F184; the full 445-exposure 1084 index contains 195
  exposures not in the cached curve set — a stated coverage limit).
Visit cadence (epoch inventory only, seen before freezing): each sampled
night spans ~1-7 h of sequential filter blocks (12 exposures/filter block,
~5 min apart), so a >=2-3 h sustained span within one night is observable.

## 2. Normalisation (frozen, identical to muse_flare sec.2 / deepvar sec.3-4)

Per star and filter: median offset-corrected flux `med` (cells with
|ensemble offset|>=0.02 divided by (1+offset), exactly as deepvar).
`y = flux_corr/med - 1`, `dy = err_corr/med`,
`dyt = sqrt(dy^2 + jitter_filt^2)` from the deepvar jitter table;
`yaper` likewise from aper02. All cuts use `y` (signed-variable `ys` in
controls, sec.5) and `dyt`. No `image_flags` cut in the primary screen
(OTHER_BAD_PIXEL lesson); flag fractions at peak points are reported.

## 3. Outburst definition (frozen screen)

Points are sorted per star by mjd (all filters together).

- **Elevated point:** `y >= 0.30` (30% above the per-filter median,
  ~0.28 mag) AND `z = y/dyt >= 6`.
- **Run:** a maximal sequence of **consecutive** points (in time order, no
  non-elevated point interleaved) that are all elevated. Runs are recorded
  for every star in real and control modes; every run with n_elev>=2 is
  tabulated so screen costs are measured. For each run record: n_elev,
  span_hours = (last-first mjd)*24, n_dates, n_filters, peak_y, peak_z,
  median_elev_y, peak exposition (exp/date/filt/det/x_psf/y_psf/ie),
  first/last mjd, elev_ys/mjds, n_aper_ok (elevated points with
  `yaper >= 0.15` and `yaper >= 0.4*y`), peak_aper_ok, immediate
  predecessor/successor point y (baseline context), recurrence count
  (sec.3c), cell medians (sec.4), ensemble flags (sec.4b).

### 3a. Tier A — claim-ready screen (all required)
1. n_elev >= 3 consecutive elevated points;
2. span >= 3.0 hours;
3. peak_y >= 0.50 and peak_z >= 8;
4. median_elev_y >= 0.35;
5. **Breadth:** n_filters >= 2 OR n_dates >= 2;
6. n_dates <= 3 (a run over >3 sampled nights is a long brightening,
   tabulated with flag `long_run`, not a 1-3-night outburst);
7. peak_aper_ok AND n_aper_ok >= 2;
8. Not wild-cell vetoed (sec.4a), not an ensemble fail (sec.4b),
   not a dedupe-excluded rid (sec.8).

### 3b. Tier B — single-night / single-filter screen (separate tier, all required)
Runs failing Tier A only on breadth (n_filters==1 AND n_dates==1) and/or on
the Tier-A amplitude/span floors, but with:
1. n_elev >= 3 consecutive elevated points;
2. span >= 2.0 hours;
3. peak_y >= 0.30 and peak_z >= 8;
4. median_elev_y >= 0.30;
5. peak_aper_ok;
6. Not wild-cell vetoed, not an ensemble fail, not dedupe-excluded.
Tier B is reported separately and is **not** claim-ready, however clean;
it becomes a candidate only under a dated amendment with pixel evidence.

### 3c. Recurrence test (frozen)
For each star, count distinct Tier-A/B screen runs separated by >=1.0 d
(end of one to start of next) with at least one non-elevated point between
runs (guaranteed by maximality). `n_recurring_runs >= 2` flags the star
`recurring=True`. Recurrence is a recorded property, not a screen cut:
single outbursts remain in scope. A recurring star's runs are vetted as
independent events; a claim needs the pixel/latent pass on the claimed run.

### 3d. Shape note
No rise/decay shape cut (a dwarf-nova plateau, a box, or a Gaussian peak
sampled sparsely can all present flat or rising runs over 3 h); shape is
described from the recorded elev_ys. This is the deliberate difference
from muse_flare's single/decay shape rule.

## 4. Artefact rules (frozen)

**(a) Wild date-filter cells.** Cell = (star,date,filter); cell median y and
n_cell computed from the normalized curves exactly as deepvar/muse_flare
(deepvar vet definition: |cell median|>=0.25 marks a wild cell; deepvar
diagnostics rid 61772 / 72628 / 99675 / 134116 carry wild cells, see
work/muse_deepvar/results/vet_diagnostics.csv). A run is **wild-vetoed**
(cannot be a candidate in either tier) iff EITHER:
  (i) ALL elevated points of the run lie in a single (date,filter) cell
      with n_cell>=2 and cell median_y >= +0.25 (a whole-cell shift:
      catalogue/linkage artefact by default, however sustained it looks —
      a real one-night outburst confined to one filter block is exactly
      this pattern, and is therefore vetoed by design and counted, not
      silently dropped); OR
  (ii) the run includes any point of the frozen positive wild-cell
      exclusion list built from the deepvar vet table before screening:
      (rid 61772, 2026-10-14, f087) median +1.03 n=12 — the only positive
      wild cell in that table; all other listed wild cells are negative
      (recorded for the inverted control, sec.5).
Multi-cell runs whose every cell is wild are **not** vetoed by (i) (the
pixel test must decide), but each cell median is reported and the entry
must state it. Single-point cells (n=1) cannot be wild by this definition.

**(b) Ensemble cells:** any elevated point in a (date,filter) cell whose
ensemble offset has |offset|>=0.02 is flagged `ens_flag`; if any has
|offset|>=0.10 the run fails (`ens_fail`; none exists in deepvar).

**(c) Cosmic rays / single-pixel events:** decided at pixel level (sec.6).

**(d) Latent (persistence) images — MANDATORY per candidate** (sec.6):
predecessor same-pixel saturated-star test adapted from
`code/transients2/21_latent_check.py`. No candidate is claimed without it.

## 5. Controls and injections (frozen; identical screen, identical code path)

- **Scrambled:** per star-filter, ONE joint permutation of (y,yaper) among
  that star's times within filter (seed 20261213, muse_flare convention);
  full screen re-applied. Destroys time clustering, preserves the marginal
  outlier/wild population. Wilson: scrambles preserve per-filter medians,
  so a scramble run of >=3 consecutive elevated points measures chance
  clustering of the outlier population.
- **Inverted (dips):** ys=-y, yapers=-yaper through the identical screen
  (elevated = ys>=0.30 & z>=6 with z=ys/dyt; wild cell median <=-0.25 in
  original y). Sustained dips measure the symmetric artefact rate
  (negative wild cells are common in deepvar).
- **Ensemble:** constant-star bulk over all 2,649 stars (robust MAD scatter,
  max y/z) plus star-hours = sum of per-star (last-first mjd) spans.
- **Injections:** seeded subset (seed 20261213) of 150 stars with robust
  scatter <0.05 in y, at their real times/errors, injecting in y/yaper
  space (additive, per muse_flare precedent; per-filter medians NOT
  recomputed — stated approximation):
  * box1n: +A on all points of one randomly chosen sampled date;
  * box2n: +A on points of that date and the star's next sampled date;
  * gauss05: A*exp(-0.5*((t-t0)/0.5d)^2), t0 = mean mjd of the chosen date;
  * gauss1d: same with sigma 1.0 d;
  at A = 0.3 (box1n only), 0.5 and 1.0. Recovery = fraction passing Tier A
  (reported per tier and config). This bounds the rate-limit sensitivity;
  it is not a completeness claim beyond tested shapes/amplitudes.

Real-vs-control counts are reported at each stage: elevated points, runs
n>=2, Tier-A screen, Tier-B screen, after wild/ensemble vetoes, after
pixel, after latent, per tier.

## 6. Pixel verification and latent test (frozen; every Tier A/B passer)

Trigger: **every** Tier-A or Tier-B screen passer surviving sec.4
(wild-/ensemble-vetoed and dedupe-excluded runs are tabulated with their
catalogue numbers; they are not pixel-claimed unless a dated amendment
precedes pixel inspection of them). Dedupe-excluded rids (sec.8) that pass
the screen ARE pixel-vetted for the record but can never be claimed new.

Needed exposures only: for each passer measure up to 3 distinct elevated
exposures — the peak exposure, the first elevated exposure, and the last
elevated exposure (unique exps). For each, the baseline is the nearest
same-star, same-filter point with |y|<0.05 in time (same detector
preferred when available; mosaic nights put the star on different
detectors, and same-detector baselines may not exist — stated per row).
L2 `_cal.asdf` fetched by ranged read (copy of muse_flare calio pattern),
measured, **deleted/not retained** (nothing touches disk except stamp
PNGs <=150 KB). Aperture r=4 px minus border-median background at the
catalogue (x_psf,y_psf); centroid by positive-weight moments in 9x9 px.

Pixel **pass per exposure** iff ALL hold:
1. Aperture fractional change elevated vs baseline (F_elev-F_base)/F_base
   has the catalogue sign and is within 50% of that exposure's catalogue y
   (ratio 0.5-1.5) and >=0.15 absolute;
2. Whole-PSF: brightest excess pixel <70% of summed positive excess in
   central 5x5 px, and r=1px-aperture excess <85% of r=4px excess;
3. Centroid of the peak-exposure stamp within 0.5 px of catalogue position
   and bright-vs-baseline shift <1.0 px when a same-detector baseline
   exists (else recorded n/a as in muse_flare).
Pixel **pass overall** iff the peak exposure passes AND >=2 of the measured
elevated exposures (peak included) pass; if only one elevated exposure
could be measured/fetch-failed, overall = peak result and the shortfall is
recorded. Fetch failures are recorded per exposure, never as passes.

**Latent test (mandatory, per candidate):** adapted from
`code/transients2/21_latent_check.py` via the muse_flare pattern: from the
full program-1084 exposure table (`data/index/exposures_1084.csv`, 445
exposures), for EACH measured elevated exposure (per-pixel above; at
minimum the peak), take the 1st and 2nd preceding exposures **on the same
detector** (any filter/target) and fetch their L4 `_cat.parquet` (same
detector only, in memory, not retained), listing sources within 6 px of
the candidate's detector pixel and within 40 px, AB from psf_flux
(AB=31.4-2.5log10 flux). Estimated latent at the elevated exposure =
1.2e-4 * (brightest within-6px flux, back-1) + 1.2e-4*0.19 * (brightest
within-6px flux, back-2), evaluated per exposure against that exposure's
excess (flux_corr - per-filter median flux_corr, nJy).
**FAIL** if estimated latent >=20% of the excess at any measured exposure,
**or** a within-6px predecessor source is brighter than AB 17 with
estimated latent >=10% of that exposure's excess. Otherwise record all
numbers and PASS/negligible. Predecessor failures recorded per exposure;
the visit signature (absent in exposure 1, present in 2/3) is recorded
where applicable. **Latent pass overall** requires every measured
exposure to pass with >=1 successful predecessor fetch each; any
NOT_CHECKED exposure leaves the candidate latent-unchecked (not claimed).

## 7. Catalogue / novelty checks (frozen)

- Skydex index (`code/skydex/match.py`, cones 10 arcsec and 2 arcsec) for
  every Tier-A/B screen passer and every pixel+latent passer.
- SIMBAD/VSX: check on-disk bycatch tables first and state their PFAC-1084
  coverage (deepvar/flare precedent: VSX bycatch tables cover bulge/LMC
  only, no PFAC coverage; Harvard SIMBAD TAP HTTP 400 in both predecessor
  searches, 2026-12-12/13). A fresh query is attempted only with a working
  control (a known object that must return rows); if the control fails,
  record "not checked" verbatim, never "no match". Nothing submitted.

## 8. Dedupe (frozen)

Passers are deduped by rid and by 2-arcsec position against: muse_flare
candidates/diagnostics (rid 61772, rid 134116 — **never claimed as new
dwarf-nova candidates in this search**, however they screen here; they are
tabulated and, if screen-passing, pixel/latent-vetted for the record),
deepvar vet diagnostics (11 rids), muse_pfaceclipse passers
(rid 61772/78397/819559), muse_microlens passers. A deduped rid is reported
with its history and is not double-counted as a new candidate; only the
Tier-A pixel+latent passers outside this set can be claim-ready.

## 9. Draft rule (frozen)

Draft `skydex/muse_cvnovae/` **iff** >=1 Tier-A run passes frozen screen +
pixel + latent and is not dedupe-excluded: candidate entry/entries with
per-candidate epochs, amplitudes, pixel and latent numbers. Else a scoped
limits entry with rates per star-hour (Tier-A and Tier-B passers per
star-hour searched, 95% Poisson upper limits on the outburst rate at the
injected shapes/amplitudes tested, Tier-B/tentative rows listed as such).
Either way: staging proven (grep-before-sed planted-bad-file test in a
scratch dry run, offline validator, <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image, short_description <=120 chars, staging script fails if
limits exceeded), credit wording mirroring the coordinator's Muse-wave
precedent: `discoverer: '@pmcao, Anna Cao, Alex Cao'`,
`found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'`,
`measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products'`.
No git/PRs by this search. HANDOFF.md in work/muse_cvnovae/ kept current.

## Amendments
- 2026-12-13 (after the real/scrambled/inverted screen, before any pixel
  inspection; no threshold changed): the real screen produced exactly 2
  runs with n_elev>=2, both rid 61772 on 2026-10-14/f087 (wild-vetoed by
  sec.4a(i)+(ii) and dedupe-excluded by sec.8, span 0.09-0.18 h, so they
  fail Tier A/B on span as well), and 0 Tier-A/B passers in any mode
  (inverted Tier A is rid 72628, a dedupe rid). Frozen sec.6 pixel trigger
  therefore fires on nobody. Amendment: those 2 wild runs will receive a
  **diagnostic-only** pixel + latent check (peak/first/last elevated
  exposures vs same-filter quiet baseline), recorded as diagnostics that
  can never promote the runs to candidates (wild veto + dedupe stand
  regardless of outcome). Reason: they are the only multi-point elevated
  runs in the real sample, and the limits entry must state what they are
  at pixel level rather than only asserting the catalogue veto.
