# RULES — muse_lmcebls (two-eclipse template search, LMC programs 1018+1006)

Frozen: 2026-12-14, BEFORE any two-eclipse statistic, depth, or survivor for
this search is computed. Step-zero audit only before this freeze:
AGENTS_COMMON.md; progress.md tail; sibling muse_1043ebls RULES/HANDOFF/entry
(PR1405 method: frozen BLS gates E1-E6+F1+S1+P1+K1, scrambles, planted boxes,
pixel+latent, Gaia DR4/SIMBAD/Skydex canary-first cones); code/lmcvar
vlib/CUTS and code/lmc common/01_build_lc descriptions; cadence/count audits
run on kurn (1018 date B = 648 exposures/detector, span 0.884 d, MJD
61373.975-61374.858; date A = 216 exposures, span 0.287 d; lmcvar searched
date-B parent = 1,462,535 stars over 18 detectors; 1006 catalogue key list
13,392 rows in work/lmc/ext/p1006_cat_keys.csv). No template grid was run, no
depth distribution inspected, no candidate seen.
Amendments: appended dated, with reason and what had already been seen. No
frozen gate is loosened after seeing survivors.

## Host and machine gates (brief; overrides older AGENTS_COMMON load gate)
- Runs on kurn only (the kurn project root there). No compute on the
  coordinator's Mac; this synced tree is for editing/viewing only. Initial
  audit reads above were cadence/count glances only.
- 1 worker process. Start a worker only while 1-minute load < 40; wait while
  >= 40; NEVER start at >= 48. run_all.sh rechecks before every launch.
- nice -n 19 ionice -c3 on kurn; OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in
  shell and at the top of every script before numpy import. No git/PRs.
- Own folders code/muse_lmcebls/, work/muse_lmcebls/, skydex/muse_lmcebls/.
  Sibling caches are read-only reuse, documented; never edited.

## Dedup (checked first, 2026-12-14)
- ebls series (muse_1007ebls, muse_1043ebls/PR1405, muse_1061ebls,
  muse_m13ebls): single-box BLS on other fields/programs. THIS search is
  distinct by observable: a TWO-eclipse template (primary + secondary box at
  phase separation 0.5, separately fitted depths) on LMC programs 1018/1006.
  No single-box headline row is claimed here.
- lmcebsat (brief cites PR1346) and lmcvarnative: folders do NOT exist on
  this host (find, 2026-12-14). Row-level dedup against their object lists is
  therefore NOT CHECKED (stated in entry); dedup here is by observable
  (two-eclipse template vs their native/sine observables) + the lmcvar
  catalogue + lmc by-catch eclipse table + Skydex index, each flagged per
  candidate (sec. Known checks / Verdicts).
- lmcvar (PR540 catalogue): sinusoid LS on date B + separate dip filter.
  Overlap of every finalist with work/lmcvar/catalogue/periodic_ea.csv,
  periodic_ew.csv, eclipse_events.csv and work/lmc/results/
  bycatch_eclipses.csv is computed and flagged per candidate. A repeat is
  reported, not hidden; it does not by itself change the gates verdict.
- PLAN_BACKGROUND.md and progress-muse.md do not exist on this host
  (glob-checked 2026-12-14; same finding as sibling muse_* agents).

## Question
In program 1018 (F146, LMC field), do searched point sources contain a
periodic TWO-box signature — a primary faintward box plus a secondary
faintward box half a cycle later, each of duration fraction q — that
(a) passes frozen depth/duration/coverage/secondary gates,
(b) beats within-series scrambles (empirical FAP),
(c) is stable across split halves and in the aperture series,
(d) is recovered by planted two-eclipse injections at a stated efficiency,
(e) is pixel-verified in primary-eclipse vs out-of-eclipse F146 stamps with
    the latent/persistence predecessor check, and
(f) has no Gaia DR4 variable (eclipsing highlighted), SIMBAD variable, or
    Skydex counterpart in the catalogues actually queried?
Headline = UNKNOWN table: rows passing every frozen gate, worded
"two-eclipse-template candidates, disposition UNKNOWN". No
eclipsing-binary claim is made for any row beyond these gates; periods are
grid best fits reported with alias families, never unique periods.
Program 1006 (8 filters, 2026-11-09/10) supplies per-finalist colours and a
diagnostic F146 epoch test only (sec. 1006 diagnostic); it cannot create or
rescue a headline row.

## Data (frozen; read-only sibling reuse, documented)
- Headline series: sibling lmcvar detrended fractional residuals
  work/lmcvar/s1/<det>_d1_r.npy (date B, 648 exposures), times/good mask in
  <det>_d1_meta.npz, per-star sid/ra/dec/x/y/mag/sig/nval/searched/satfrac
  in <det>_d1_stars.parquet. Detrending (common mode + pointing-nuisance
  projection) is the sibling's frozen build (code/lmcvar/vlib.py); a
  source-level error there propagates here (stated limitation).
- y (mag) = -2.5*log10(1+r); points with 1+r <= 0 are invalid and masked
  (sibling PR1405 amendment adopted before any run here). sigma_y per star
  (constant per row) = sqrt((1.0857*sig)^2 + 0.01^2) mag, 1% floor stated;
  weight w = 1/sigma_y^2 at finite points in good exposures of that date.
- Aperture confirmation series: work/lmc/lc/<det>_d1_ap02.npy raw aperture
  fluxes for finalists only; y_a = -2.5*log10(ap02/median_ap02) minus the
  per-exposure median fractional residual of searched stars of that
  detector (common-mode scalar, computed in 02_exact.py); sigma_ya from the
  per-star MAD of y_a (floor 0.01 mag). This simpler aperture detrend is
  stated; it is a confirmation, not the headline series.
- Date A (d0, 216 exposures) and program 1006 are diagnostics for finalists
  (sec. below), not headline series: date A is 0.287 d against date B
  0.884 d, and a fixed-ephemeris extrapolation over 12-13 d is alias-prone
  for short periods. Their outcomes are reported per finalist verbatim.

## Searched sample (frozen)
All lmcvar-searched date-B stars (stars.parquet `searched` true; expected
1,462,535 over 18 detectors, verified in 00_audit.py). Exact re-measurement
(sec. below) runs for every source with coarse two-box SR >= 20 (computing
trigger, not a gate; count reported).

## Two-eclipse template: coarse screen and exact fit (frozen)
- Coarse binned two-box screen (adapted from muse_1043ebls/blslib.py
  batch_coarse, copied as blslib2.py with provenance): per-filter demeaning
  degenerates to one filter (F146), so global weighted demeaning per row.
  Frequencies f = 2.22 to 25.0 /d (P = 0.040-0.450 d), step
  df = 1/(6*Tspan) with Tspan = 0.8836 d (df = 0.1886 /d); identical grid
  for real, scramble, control, injection data. Phase bins NB = 20;
  per-eclipse duration qb in {1,2,3} bins (q = 0.05, 0.10, 0.15). For a
  primary start bin s, the secondary window is s+10 bins (phase +0.5).
  Coarse statistic SR2 = SR1 + SR2sec where SRk = sk^2/(rk(1-rk/W)) over
  faintward (positive) windows with >=2 points in each window; if either
  window is not faintward the pair score is 0. Best (f, q, start) per row.
- Exact fit at a candidate (f, q, start fraction): weighted least squares
  with columns [mean, I1, I2] (I1 primary window, I2 window half a cycle
  later, same q); depths D1, D2 (mag, faintward positive), sigma_D1,
  sigma_D2, dchi2 = chi2(mean only) - chi2(mean+D1+D2). Frequency
  refinement (frozen): exact fit re-evaluated at f_best + k*df/10,
  k = -10..10, same q and start fraction; refined best replaces coarse.
  Cycle of an in-eclipse point = floor(t*f - startfrac) (primary) resp.
  floor(t*f - startfrac - 0.5) (secondary).
- Diagnostics per exact-measured source (not gated): odd/even primary-cycle
  depths; D2/D1 ratio. For every E-pass finalist: top-5 coarse peaks
  (>=0.5/d apart is meaningless at this df, so peaks >=5*df apart in f)
  and the alias family (f_best +- k/day k=-3..3; f_best +- k/Tspan
  k=-3..3; P/2 and 2P harmonic flags) are reported. Flag ALIAS_FAMILY on
  every row.

## Frozen gates (PASS = E1..E6 + F1 + S1 + P1 + K1)
- E1 primary depth: dchi2(two-depth) >= 50 AND D1 >= 0.15 mag AND
  D1/sigma_D1 >= 6.
- E2 secondary depth (the template-distinct gate): D2 >= 0.05 mag AND
  D2/sigma_D2 >= 3 AND D2 <= 2.5*D1 (a secondary deeper than 2.5x the
  primary means the "primary" label/period is a half-period alias; such
  rows are labelled SECONDARY-DOMINATED, not PASS).
- E3 coverage: n_in1 >= 4 AND n_in2 >= 4 AND >= 2 distinct primary cycles
  AND >= 2 distinct secondary cycles among in-eclipse points.
- E4 split stability: exact fit (fixed refined window) on each half of the
  648-exposure series separately (first/second 324 good-exposure-ordered
  points by time): D1 > 0.05 mag AND D1/sigma >= 2 in EACH half, and
  D2 > 0 in each half.
- E5 aperture confirmation: exact two-depth fit on the aperture series at
  the fixed window: D1a >= 0.10 mag AND D1a/sigma >= 3 AND D2a > 0.
- E6 period sanity: P_best strictly inside (0.040, 0.450) d; alias family
  reported (above). Flag ALIAS_FAMILY on every row.
- F1 scramble FAP (per E-pass candidate, cap 100 by dchi2 as in PR1405
  amendment): 200 scrambles, y permuted over the valid points of that
  series (times, weights, valid mask fixed), full coarse two-box screen
  per scramble (batched); p_emp = (1 + #(SR2_scr >= SR2_real))/201 <= 0.01
  required. Rows beyond the cap: NOT-FAP-CHECKED-CAP, cannot be UNKNOWN.
- S1 population statement: an UNKNOWN row is claimed only if the real
  E-pass RATE (E-pass / searched) exceeds the global-control E-pass rate
  (control E-pass / control searched) at the same gates E1-E6; both rates
  and counts reported regardless.
- P1 pixel PASS (sec. Pixel). K1 known-object clear (sec. Known checks).

## Controls (frozen)
- C1 global control: deterministic ~2,000-source subsample of searched
  date-B stars (every k-th searched row per detector in sid order, k chosen
  in 00_audit.py once, stated in output; target total 2,000), one
  within-series permutation each, full coarse screen + exact refinement +
  gates E1-E6 (no F1, no pixel); pass count beside real at each gate.
- C2 per-candidate scrambles are F1 above.
- C3 positive control: any finalist appearing in the lmcvar EA/EW catalogue
  or the lmc season by-catch eclipse table is reported as a positive
  control for the template (catalogue class/period vs template period),
  not tuned on. Plus the planted-box recovery (sec. Injections).

## Injections — planted two-eclipse boxes (frozen)
- Hosts: 100 searched date-B sources NOT passing E1 (screen SR2 < 20),
  deterministic stride over sid-sorted quiet ids per detector pooled
  (seed 1018, stated in code/output; hosts drawn across detectors).
- Signals: +D1 mag added to y (PSF and aperture series alike, per PR1405
  amendment) at primary-window points and +D2 at secondary-window points,
  phase offset 0.13, true frequencies from the frozen grid set
  P in {0.06, 0.15, 0.35} d. Grid D1 in {0.15, 0.30, 0.60} mag x
  D2/D1 in {0.3, 0.7} x q in {0.05, 0.12} = 18 cells, every host in every
  cell (1,800 injections), through the identical coarse+exact pipeline.
- Recovery (frozen): passes E1+E2+E3+E5+E6 (E4 split and F1 not applied to
  injections, stated) AND f_rec within 2*df of f_true + k/day + m/Tspan for
  integers k in [-5,5], m in [-3,3], OR within 2*df of 2*f_true or
  f_true/2 (harmonic). "Gates-recovered at any period" also reported.
  Efficiency by (D1, D2/D1, P, q). One planted example folded/unfolded is
  plotted. Injections are catalogue-level (added to detrended magnitudes);
  pixel-level injection is NOT claimed.

## Pixel vetting (frozen; capped finalists)
- Cap 8: E+F1 PASS candidates ranked by dchi2 descending (tie sid
  ascending); if fewer than 8, slots fill with the best E1/E2/E3
  near-misses, labelled diagnostic-only (cannot become UNKNOWN).
- Per vetted object: primary-eclipse vs out-of-eclipse stamps in F146
  (only filter): faintest primary-in point vs brightest out point of the
  date-B series. Stamps from program-1018 L2 _cal.asdf streamed by
  anonymous HTTPS (never retained beyond the 61x61 px stamp at the
  catalogue x_psf/y_psf of that exposure, via the sibling lc affine
  exposure table + ref positions), aperture r=4 px minus annulus 9-13 px
  on both stamps; montage (in, out, out-in) saved and viewed by me.
- PASS iff pixel (out-in) aperture difference is positive (in-eclipse
  fainter), flux ratio 0.3-3 of the catalogue depth-implied primary drop,
  centroid within 1.5 px of the catalogue position on both stamps, no
  catalogue neighbour within 9 px, and no spike/bleed/trail through the
  centre on visual inspection. FAIL = artefact/neighbour explains it;
  UNCLEAR otherwise. Only PASS can be UNKNOWN.
- Latent/persistence catalogue check (AGENTS_COMMON 2026-12-12): for each
  stamp exposure, same detector and pixel (+-3 px) in the preceding two
  exposures on that detector (any target/filter in the lc cache): a
  predecessor ref star with AB < 17.5 at that pixel flags LATENT-RISK for
  that stamp (verdict at best UNCLEAR). Implemented with the lc exposure
  affine tables per detector-date; outcome stated per vetted object.

## 1006 diagnostic (frozen; cannot create/rescue a headline row)
For every E-pass finalist (cap 20 by dchi2 if more): (a) program-1006
median colours from the sibling lmcvar colors.parquet (m_f062..m_f213,
n per filter) joined on (det, sid); missing = NOT MEASURED. (b) F146 epoch
test: catalogue fluxes of the finalist harvested from program-1006 F146
L4 catalogues (keys in work/lmc/ext/p1006_cat_keys.csv) at the star
position (1 arcsec), per-exposure zero point from the median of searched
comparison stars in the same catalogue within the detector; exact
two-depth fit at f_best with start phase re-scanned over the 20 coarse
starts (q fixed) — reported as D1_1006, D2_1006, n_in; agreement labelled
CONFIRMS (D1 > 0.10 mag and >=3 sigma) / CONTRADICTS (D1 < 0 at >=2 sigma) /
INCONCLUSIVE otherwise. Phase extrapolation over ~9 d is alias-prone; the
label is a diagnostic statement, not a gate (stated in entry).

## Date-A diagnostic (frozen; cannot create/rescue a headline row)
For every E-pass finalist: matched date-A ref star within 0.3 arcsec
passing lmcvar searched on date A; exact two-depth fit at f_best with
start phase re-scanned over 20 starts (q fixed) on the date-A series.
Reported verbatim (D1_A, sigma, n_in1/n_in2 or NO-MATCH/NOT-SEARCHED).

## Known-object checks (per pixel-PASS finalist; also run for the pixel cap)
(a) Gaia DR4 variability: TAP (gea.esac.esa.int, fallback gaia.aip.de/tap;
    canaries first — a vari_rrlyrae TOP3 query must succeed and that source
    must appear in gaiadr4.gaia_source + vari_summary, else NOT CHECKED
    with reason). gaiadr4.gaia_source cone 5 arcsec, PM-propagated to
    2026.87, nearest propagated match <= 2 arcsec; presence by source_id in
    vari_summary and specific vari_* tables (vari_eclipsing_binary
    highlighted). Any vari hit = KNOWN-VARIABLE-GAIA; matched source with
    no vari hit reported verbatim. Query failure = NOT CHECKED-<reason>,
    never "no match".
(b) SIMBAD TAP cone 30 arcsec (Harvard mirror; canary first — Vega cone
    must return "* alf Lyr", else NOT CHECKED with reason). Any SIMBAD
    object within 2 arcsec with a variable-star type = KNOWN-VARIABLE-
    SIMBAD; all hits within 30 arcsec reported verbatim.
(c) Skydex index code/skydex/match.py cone 10 arcsec per finalist; a hit
    within 5 arcsec = REPEAT-SKYDEX. Plus the offline dedup flags vs
    lmcvar EA/EW/eclipse_events and lmc bycatch_eclipses (above), reported
    per candidate as OVERLAP-<catalogue> (not a K1 failure by itself; the
    entry headline requires K1 clear in (a)-(c) as frozen).
Generic User-Agent `lmcebls/1.0`, sequential (<=1 concurrent per host),
query dates recorded in output logs. Read-only public queries only.

## Verdicts (frozen)
UNKNOWN-OBJECTS headline row iff E1-E6 + F1 + S1 + pixel PASS + (a) no DR4
vari hit + (b) no SIMBAD variable hit within 2 arcsec + (c) no Skydex hit
within 5 arcsec. Otherwise per finalist: KNOWN-VARIABLE-GAIA /
KNOWN-VARIABLE-SIMBAD / REPEAT-SKYDEX / PIXEL-FAIL / PIXEL-UNCLEAR /
LATENT-RISK / SECONDARY-DOMINATED / SECONDARY-FAIL (fails E2) /
APER-FAIL (fails E5) / SPLIT-FAIL (fails E4) / SCRAMBLE-FAIL (fails F1) /
NOT-FAP-CHECKED-CAP / NOT-PIXEL-VETTED-CAP / NOT-CHECKED-<reason>, in the
full finalist table. No physical class and no unique period is asserted
for any row.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (det/sid, RA/Dec, F146 mag, 1006 colours,
  n_det points, P_best with alias family, q, D1, D2, dchi2, coarse SR2,
  p_emp, n_in/cycles per eclipse, split/aperture depths, 1006 and date-A
  diagnostics, lmcvar/bycatch overlap flags, pixel verdict, Gaia DR4 /
  SIMBAD / Skydex dispositions) + full finalist table (all E1+E2+E3
  passers examined, cap marked) + funnel counts at every gate.
- Real vs C1 global-control counts per gate; F1 summary per candidate;
  injection efficiency table; positive-control dispositions.
- Figures (PNG <=150 KB each, every one viewed by me): (1) funnel counts;
  (2) coarse SR2 vs period for exact-measured sources; (3) folded light
  curves at P_best for vetted objects (primary/secondary windows marked);
  (4) planted two-eclipse example folded/unfolded; (5) pixel in/out/diff
  contact sheet for vetted objects.
- Draft entry skydex/muse_lmcebls/<id>/ with claim: and reproduce: naming
  ALL staged files; staged payload <=95 files, <4 MB total, <=500 KB/file,
  <=150 KB/image; staging script fails on limits and uses the if-grep
  leftover-path test, proven with a planted bad file in a scratch dry run;
  offline validator exit 0 logged. House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
- No git/PR. HANDOFF.md in work/muse_lmcebls/ kept current.

## Not checked / limitations (to state in the entry)
lmcebsat (PR1346) and lmcvarnative object lists are not on this host
(row-level dedup NOT CHECKED; observable + Skydex + lmcvar/bycatch dedup
only). PLAN_BACKGROUND.md / progress-muse.md absent here. Periods outside
(0.040, 0.450) d, per-eclipse q outside {0.05,0.10,0.15}, depths below the
frozen floors, and eccentric secondaries not at phase 0.5 are outside the
frozen sensitivity (injection table quantifies the inside). Headline is
date B alone (0.884 d): >=2 cycles of each eclipse are required, so long
periods are excluded by construction. Date-A and 1006 epoch tests are
diagnostics (alias-prone extrapolation). Light curves reuse the sibling
lmcvar detrended build; a source-level error there propagates here.
Aperture confirmation uses a simpler detrend (stated). Gaia DR4 vari
coverage is incomplete for faint/red sources (a non-hit is "no DR4
variable", not "not variable"). SIMBAD parsing is by returned type
strings. Pixel cap 8, F1 cap 100. No spectroscopy. Latent predecessors
outside the 1018 lc cache (other programs/filters on that pixel within
72 min) are not checked.

## Amendments
- 2026-12-14 (count correction, AFTER the run; gates unchanged): the frozen
  injection grid D1{3} x D2/D1{2} x P{3} x q{2} is 36 cells, not 18 as
  mis-multiplied above; 100 hosts x 36 cells = 3,600 injections were run
  and are reported as 3,600 everywhere (entry/tables/HANDOFF corrected).
  No gate, cell value, or recovery definition changed.
- 2026-12-14 (dedup correction, BEFORE any BLS run on real data; seen so far:
  00_audit counts only + one synthetic unit-check row on kurn): the audit
  glob on kurn shows `code/work/skydex/muse_lmcebsat`, `PLAN_BACKGROUND.md`
  and `progress-muse.md` DO exist on kurn (they are absent from the
  coordinator's Mac sync, where this RULES was first written). Read on kurn:
  muse_lmcebsat HANDOFF/RULES — PR1346 is a two-epoch measurement of KNOWN
  OGLE eclipsing binaries (saturated-tier primary; no new EB candidates
  claimed or listed), distinct from this blind template search of all
  searched stars. Dedup is therefore upgraded, not merely by observable:
  every finalist is also flagged against muse_lmcebsat's matched OGLE-ECL
  table (work/muse_lmcebsat/matched_ECL_all.csv; exact (det,sid) or
  <=2 arcsec = OVERLAP-OGLE-ECL-LMCEBSAT, with its P/depths). No
  muse_lmcvarnative folder exists on kurn (varnative folders exist for
  1007/1061/Kepler only; glob-checked) — row-level dedup vs a hypothetical
  LMC varnative list remains NOT CHECKED, stated. PLAN_BACKGROUND.md
  publishing rule noted (wave-12: limits-only drafts stay local;
  coordinator-only publishing) — no effect on frozen gates.
