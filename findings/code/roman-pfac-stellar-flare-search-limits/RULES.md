# muse_flare RULES — frozen 2026-12-13T02:02Z (before any flare screening of the sample)

Search: single-epoch stellar flare candidates — isolated brightenings in point
sources, pixel-verified — in PFAC (program 1084) deepvar light curves.
Distinct from: published flare census PR 636 (`roman-commissioning-stellar-flare-candidates`,
README: seven pixel-verified candidates in LMC/M13/program-1092 high-cadence series;
no PFAC 1084 deepvar events are claimed there), and from the deepvar periodic
search (muse_deepvar, PR 754; Lomb-Scargle sine screen, 0 passes) and the PFAC
BLS-eclipse (PR 849) / microlens (PR 850) searches on the same curves, which are
dip/sine-shaped and stated to be flare-insensitive by design. This search looks
only for positive, isolated, short brightenings.

Machine rules (task brief, wave 7): at most **1 computing worker**, start a worker
only while 1-minute load < 35 (re-checked per launch), keep 1 core free,
`nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before
numpy/scipy import, no process above ~20 GB. Folders ONLY: `code/muse_flare/`,
`work/muse_flare/`, `skydex/muse_flare/`. No git/PRs/submissions/reports.
Skydex novelty via `code/skydex/match.py`; SIMBAD/VSX only working controls /
on-disk tables, else recorded "not checked".

## 1. Sample (frozen; read-only reuse with provenance)

Reuse the muse_deepvar products read-only (never edited):
- `work/muse_deepvar/results/lightcurves.parquet` (328,365 points; sha256 in
  `work/muse_flare/input_sha256.txt`),
- `work/muse_deepvar/results/sample.csv` (2,656 frozen-sample stars: AB 17–22 in
  F158, point-like ext_f158<=0.2, isolated nn>=1.5 arcsec, edge>=10, coverage cuts
  of deepvar RULES sec.2),
- `work/muse_deepvar/results/lc_coverage.csv` (2,649 stars meet >=40 points,
  >=6 dates, >=3 filters with >=5 points — the **searched sample, N=2,649**),
- `work/muse_deepvar/results/jitter.csv` (per-filter jitter 0.0126–0.0166),
- `work/muse_deepvar/results/ensemble_offsets.csv` (60 date-filter cells; 5 cells
  with |offset|>=0.02 were corrected in deepvar),
- `work/muse_deepvar/RULES.md` / `HANDOFF.md` (provenance of the curves:
  source `work/ucd/p1084_p00` det/master + exposures, 250 cached exposures,
  12 nights 2026-10-01..12-07, MJD 61314.33–61381.06, filters F087/F106/F129/
  F158/F184; the full 445-exposure 1084 index contains 195 exposures not in the
  cached curve set — a stated coverage limit, inherited from deepvar).

Coverage/star-hours are computed from the reused curves themselves in this
search (points per star, time span, exposure intervals) and reported; the
195 missing exposures are NOT searched.

## 2. Normalisation (frozen, identical in spirit to deepvar sec.3-4)

Per star and filter: median offset-corrected flux `med` (cells with
|ensemble offset|>=0.02 divided by (1+offset), exactly as deepvar).
`y = flux_corr/med - 1`, `dy = err_corr/med`,
`dyt = sqrt(dy^2 + jitter_filt^2)` using the deepvar jitter table.
All cuts below use `y` and `dyt`. No `image_flags` cut in the primary screen
(OTHER_BAD_PIXEL lesson, AGENTS_COMMON); flag fractions at peak points are
reported and a flag-excluded rerun is a sensitivity check.

## 3. Flare event definition (frozen screen)

Points are sorted per star by mjd (all filters, normalised). An **event** is a
maximal cluster of points with `y >= 0.15` and `y/dyt >= 5`, where consecutive
such points are separated by <= 0.5 d; clusters separated by > 0.5 d are
separate events. An event is a **screen passer** iff ALL hold:

1. **Peak amplitude/significance:** the event peak point (largest y) has
   `y_peak >= 0.30` (30% brightening over the per-filter median) AND
   `y_peak/dyt_peak >= 8`.
2. **Isolation:** every point of the same star within 0.5 d before the first
   event point and within 0.5 d after the last event point (excluding event
   points) has `y < 0.15`. (The event is not the top of a longer bright phase.)
3. **Shape:** either (a) **single-point:** the event has exactly 1 point
   >=0.15 (the peak); or (b) **multi-point decay:** >=2 points >=0.15, and
   after the peak the points in time order are non-increasing within errors:
   each successive point's y <= previous y + 1.0*sqrt(dyt_i^2+dyt_prev^2),
   and the last event point is <= 0.6 * y_peak + 0.05 (it is decaying, not
   flat/rising). Points before the peak within the event must be <= peak
   (by construction of peak) and at most one pre-peak point >=0.15 is allowed
   (fast rise); more pre-peak elevated points -> fail (prolonged brightening).
4. **Aperture consistency (catalogue second way):** at the peak exposure,
   the aper02 fractional excess `y_aper = aper02_corr/median(aper02,filter)-1`
   is >= 0.15 and >= 0.4 * y_peak. (A psf-only blip with no aperture signal
   fails here and is reported.)
5. **Not a wild cell** (sec.4), **not an ensemble cell** (sec.4b).

No other cuts. The full sample is screened (no brightest-point truncation);
every event passing 1–4 is tabulated, pass or fail on 5, so the wild-cell veto
cost is measured, not assumed.

## 4. Artefact rules (frozen)

**(a) Wild date-filter cells — artefacts by default.** Deepvar found whole
per-star (date,filter) cells offset by >=25% in median (definition in
deepvar `04_vet.py`: cell median |y|>=0.25) for individual stars (e.g. rid
61772: 2026-10-07/F158 median -0.89 n=5; 2026-10-14/F087 +1.03 n=12;
2026-12-06/F087 -0.88 n=3; rid 99675 three F184 cells ~-0.38). Rule for this
search: a screen event is an **artefact (wild-cell)** and is NOT a candidate if
the peak point's own (star,date,filter) cell (computed from the reused curves
exactly as deepvar: median y over that star's points in that cell) has
`n_cell >= 2` and `median_y_cell >= +0.25`. Positive wild cells only are
vetoed here (a flare is a brightening); negative wild cells are recorded for
the inverted control. Rationale stated in advance: a whole-cell shift is a
catalogue/linkage artefact by default, however flare-like the peak looks;
such events are counted and listed, never claimed, unless a dated amendment
(with pixel evidence) says otherwise. Single-point cells (n=1) cannot be
wild by this definition — that is precisely what the pixel test must decide.

**(b) Ensemble cells:** peak in a (date,filter) cell whose ensemble offset
(deepvar table) has |offset|>=0.02 is flagged; if |offset|>=0.10 the event
fails (none exists in deepvar; stated). Offset-corrected y is used, so a
flagged-but-corrected event is reported with the flag, not silently dropped.

**(c) Cosmic ray / single-pixel events:** decided at pixel level (sec.6),
not by catalogue cuts.

**(d) Latent (persistence) images — MANDATORY per candidate** (sec.6):
predecessor same-pixel saturated-star test adapted from
`code/transients2/21_latent_check.py`. No candidate is claimed without it.

## 5. Controls (frozen; identical screen, identical code path)

- **Scrambled:** per star-filter, permute y (and dy, aper) among that star's
  times within filter (seed 20261213), 1 scramble of the full sample; the
  event grouping/shape/wild rules are re-applied. Scrambles preserve the
  marginal outlier/wild population but destroy time clustering/shape.
- **Inverted (dips):** y -> -y (dip events with y<=-0.30 etc., all thresholds
  mirrored; wild rule mirrored to median<=-0.25). Flares are positive-only, so
  inverted passers measure the symmetric artefact/outlier rate.
- **Ensemble stars:** the constant-star bulk itself — distribution of peak
  y, peak z, and per-star robust scatter over all 2,649 stars; plus the count
  of screen events per star-hour in real vs control. (Deepvar const-star
  scrambles are not reused as a control here; controls above are run fresh
  on the flare screen.)
- **Injections:** into a seeded subset (seed 20261213) of stars with robust
  scatter <0.05 in y, inject single-point flares (amplitude 0.3/0.5/1.0,
  i.e. multiply that point's flux by 1+A consistently in flux, aper02 and
  errors scaled per deepvar normalisation in the injected y-space) and
  2–3-point decaying flares (peak A, next point 0.5A, cadence as observed)
  at the stars' real times; recovery = fraction passing the full frozen
  screen (sec.3 + sec.4a/b). Reported per amplitude/shape. This bounds the
  rate limit sensitivity; it is not a completeness claim beyond tested A.

Real-vs-control counts are reported at each stage: points >= thresholds,
events, screen passers (3.1-3.4), after wild/ensemble vetoes, after pixel,
after latent.

## 6. Pixel verification and latent test (frozen; every passer)

Trigger: **every** screen passer surviving sec.4 (and, for the record, wild-
vetoed events are listed with their catalogue numbers; they are not pixel-
claimed unless an amendment is dated before pixel inspection of them).

Needed exposures only: for each passer, the peak exposure and the nearest
baseline exposure of the **same star, same filter, same detector** (preferably
adjacent in time, y<0.05), plus the exposure(s) of any other elevated event
points. L2 `_cal.asdf` files are fetched by ranged read / downloaded once per
exposure, measured, and **deleted after use** (retained footprint: stamps in
PNG only, <=150 KB each). Aperture photometry on the cal image: r=4 px
aperture minus border-median background at the catalogue (x_psf,y_psf),
centroid by weighted moments in 9x9 px.

Pixel **pass** iff ALL hold:
1. Aperture fractional change peak vs baseline (after per-filter median
   scaling cancels: (F_peak-F_base)/F_base) has the catalogue sign and is
   within 50% of catalogue y_peak (ratio 0.5–1.5, and >=0.15 absolute).
2. Whole-PSF: the excess (peak-baseline, background-subtracted stamps) is
   not single-pixel: the brightest excess pixel carries <70% of the summed
   positive excess in the central 5x5 px, and the r=1px-aperture excess is
   <85% of the r=4px excess (a cosmic ray in one pixel fails; a PSF spread
   over >=3x3 px passes).
3. Centroid of the excess within 0.5 px of the catalogue position and
   bright-vs-baseline centroid shift <1.0 px (no neighbour taking over).
4. Duration consistency: for multi-point events, any other event exposure
   measured shows excess of the catalogue sign; for single-point events the
   adjacent same-night exposures (if any exist) do not show a comparable
   (>=50% of peak) excess at a shifted position.

**Latent test (mandatory, per candidate):** adapted from
`code/transients2/21_latent_check.py`: from the full program-1084 exposure
table (`data/index/exposures_1084.csv`, 445 exposures), for the peak exposure
take the 1st and 2nd preceding exposures **on the same detector** (any filter/
target) in that table; fetch their L4 `_cat.parquet` (same detector only),
list sources within 6 px of the candidate's detector pixel (x_psf,y_psf at
peak) and within 40 px, with AB magnitudes from psf_flux/kron_flux.
Numeric rule (deepvar sec.6): estimated latent at peak =
1.2e-4 * (brightest within-6px predecessor flux, back-1)
+ 1.2e-4*0.19 * (brightest within-6px predecessor flux, back-2).
**FAIL** if estimated latent >= 20% of the candidate's excess flux
(peak flux_corr - per-filter median flux_corr, in nJy) **or** a predecessor
source within 6 px is brighter than AB 17 with estimated latent >=10% of
the excess. Otherwise record all numbers and PASS/negligible. Predecessor
fetches/failures are recorded per candidate ("not checked" only with reason).
The signature check (absent in visit exposure 1, present in 2 and 3 at
shifted pixels) is recorded where the peak is exposure 2/3 of a visit.

## 7. Catalogue / novelty checks (frozen)

- Skydex index (`code/skydex/match.py`, cone 10 arcsec and 2 arcsec) for every
  pixel+latent passer (and for the top wild-vetoed events for the record).
- SIMBAD/VSX: check on-disk bycatch tables first and state their PFAC-1084
  coverage (deepvar precedent: VSX bycatch tables do not cover PFAC; VizieR
  cone control failed; Harvard SIMBAD TAP HTTP 400, CDS 404 — all recorded
  NOT CHECKED in deepvar HANDOFF). A fresh attempt is made only with a
  working control query (a known object that must return rows); if the
  control fails, record "not checked" verbatim, never "no match".
- Pixel+latent passers with a Skydex/catalogue match to a known variable are
  reported as known, not new. Nothing is submitted anywhere.

## 8. Dedupe (frozen)

Passers are deduped against: deepvar vet diagnostics (11 stars; wild-cell
rids 61772, 72628, 99675, 134116 listed in deepvar vet table), pfaceclipse
passers (rid 61772/78397/819559), microlens passers — by rid and by position
(2 arcsec). A rid appearing there is reported with that history; it is not
double-counted as a new flare candidate.

## 9. Draft rule (frozen)

Draft `skydex/muse_flare/` **iff** >=1 event passes frozen screen + pixel +
latent: candidate entry/entries with per-candidate epoch, amplitude, pixel
and latent numbers. Else a scoped limits entry with rates per star-hour
stated (events passing each stage per star-hour searched, 95% Poisson upper
limit on the flare rate per star-hour at injected amplitudes tested).
Either way: staging proven (grep-before-sed planted-bad-file test in a
scratch dry run, offline validator, <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image, short_description <=120 chars, staging script fails if limits
exceeded), credit wording mirroring the coordinator's Muse-wave precedent
(microlens PR 850 entry): `discoverer: '@pmcao, Anna Cao, Alex Cao'`,
`found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'`,
`measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products'`.
No git/PRs by this search. HANDOFF.md in work/muse_flare/ kept current.

## Amendments
- 2026-12-13 (control-implementation bug fix, after the first screen+controls
  run but before any pixel/latent work and with no threshold changed): the
  first scramble permuted y and yaper independently, destroying their
  pairing; the frozen intent (sec.5) is a joint within-filter permutation of
  each star's points. Fixed to a single joint permutation; the full screen
  was rerun with the same seed. Real-mode events are identical (verified by
  diffing events_real.csv); only the scrambled control changed.
