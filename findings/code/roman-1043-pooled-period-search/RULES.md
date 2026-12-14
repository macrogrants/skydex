# RULES — muse_1043deepvar (Roman-native period search, program 1043, F062+F158 pooled)

Frozen: 2026-12-13, BEFORE any light curve is built, any Lomb-Scargle
periodogram is run, or any survivor is seen.  Step-zero only before this
freeze: the public bucket key listing for program 1043 (counts of L4
per-exposure catalogues by filter), the release visit index
(`work/transients/followup/CT1_third_roman_visits.csv`: dates, filters,
exposure mid-times for 1043), one test catalogue read to learn the schema
(file deleted after), and the Skydex index program query for 1043.
No source fluxes were clustered, no variability statistic was computed.

Amendments: appended dated, with reason and what had already been seen.
No frozen gate is loosened after seeing survivors.

## Dedup vs kepcolvar (checked first, on this host, 2026-12-13)
- `code/muse_kepcolvar*/`, `work/muse_kepcolvar*/`, `skydex/muse_kepcolvar*/`,
  `PLAN_BACKGROUND.md` and `progress-muse.md` do NOT exist on this host
  (glob + find over the working tree and home, 2026-12-13).  The only
  kep-family folders present are `muse_keporphanx` (1087 orphans) and the
  empty `muse_gaiadr4epochvar`.  kepcolvar's colour-change entry (brief:
  PR1360, program-1043 overlap pointings) is therefore NOT re-derived here
  and its object list is NOT available to dedupe against row-by-row;
  this is recorded as a limitation, not papered over.
- Distinct observable (brief): kepcolvar = colour change (F062-F158
  colour vs epoch).  This search = pooled-normalised *periods and
  variability amplitudes* (a single combined F062+F158 fractional light
  curve per source, Lomb-Scargle).  No colour-change gate is used here,
  and no colour-change claim is made.  Any source found here is
  cross-checked against the Skydex position index (10 arcsec) before
  any UNKNOWN verdict; a hit is reported as a repeat, not re-claimed.
- Program 1043 in the local Skydex index (commit a43b032, 2026-12-12):
  `roman-wfi-blazar-1043-hendrik` (1043_42467), the trapezium search and
  `roman-wfi-transients-hendrik`.  Finalists are matched, not assumed new.

## Question
In program 1043 (one repeatedly visited pointing, RA~294.37 Dec~46.32,
2026-09-20 to 2026-12-06; "CAR-201 Ice Characterization (Imaging)"),
are there point sources whose F062 and F158 fluxes, each normalised by
its own per-filter median and pooled into one fractional light curve,
show a Lomb-Scargle period that (a) passes a frozen false-alarm gate,
(b) beats time-scramble controls on the same cadence, (c) is recovered
by injections at a stated efficiency, (d) survives pixel vetting, and
(e) has no Gaia DR4 variable or SIMBAD variable counterpart?  Periods
are reported with their alias families; with this cadence (tight
intra-night clusters, days-to-weeks gaps) most short periods are
expected to be aliased, and that limit is part of the result.

## Data (frozen)
- Program 1043 per-exposure L4 catalogues (`_cat.parquet`, the
  `r01043..._<expnum>_wfiNN_<filt>_cat.parquet` files only; sky-cell
  coadd catalogues are NOT used), filters F062 and F158 only, all
  18 detectors, all visits in the public release as listed on
  2026-12-13.  Raw parquet files are streamed, reduced to the columns
  below, and deleted; the compact per-exposure tables are the cache.
- Columns kept: ra_psf, dec_psf, x_psf, y_psf, psf_flux, psf_flux_err,
  aper02_flux, aper02_flux_err, sharpness, is_extended, image_flags,
  psf_flags, label, det, filt, exp, det_exp (detector-exposure id),
  mjd_mid (from each file's `roman.meta.exposure.start/end_time`).
- Per-detection cuts (frozen, applied before clustering counts):
  psf_flux > 0 and psf_flux/psf_flux_err >= 5; sharpness in [0.3, 1.3];
  is_extended == False; (image_flags & 1) == 0; (psf_flags & BAD) == 0
  with BAD = (1<<1)|(1<<12) (the m13/lmc convention).  The
  OTHER_BAD_PIXEL bit is NOT cut on (project lesson: it costs real
  sources).  Cuts counted per stage.
- Clustering (frozen): detections grouped within 1.0 arcsec on the sky
  (greedy, position = running median; equivalent to the sibling
  1-arcsec cluster caches).  Source position = median ra_psf/dec_psf.
  One row per (source, detector-exposure): if duplicates survive
  clustering in one detector-exposure, the highest-S/N row is kept and
  the duplicate counted.

## Parent sample (frozen)
A clustered source enters the parent iff, after per-detection cuts:
  P1 n_F062 >= 8 and n_F158 >= 8 valid detections;
  P2 detections on >= 8 distinct UTC dates (either filter);
  P3 median psf_flux > 0 in each filter (AB magnitudes reported);
  P4 median nearest-neighbour distance >= 1.0 arcsec is NOT required
     (blends are flagged in the finalist table, see below, not cut).
No magnitude cut is applied at parent stage (reported by tier);
saturation is handled by the pixel vet, not by a flux cut.

## Pooled-normalised light curve (frozen)
For each parent source, per filter f in {F062, F158}:
  r_i = flux_i / median_flux_f - 1,   sigma_i = flux_err_i / median_flux_f.
Common-mode: per detector-exposure, the median of r over all parent
sources in that detector-exposure (per filter) is subtracted from every
source ("per-exposure common mode"), after one pass with the median
computed on the parent itself; sources with |r| outliers do not move a
median.  The pooled series is the concatenation of the two filters'
corrected r values at their exposure mid-times (MJD), with
sigma_i floored at 0.005 (0.5% fractional) so no point has absurd weight.
z_i = r_corr,i / sigma_star, sigma_star = 1.4826*MAD(r_corr) per source
(guard: sigma_star >= median sigma_i).  LS is run on z (m13 convention);
amplitudes are measured on r_corr.

## Variability pre-filter (frozen; gates the expensive LS, not a claim)
A parent source is LS-searched iff BOTH:
  V1 chi2 of r_corr about 0 (per-filter median already removed), with
     sigma_i as above plus sigma_star in quadrature replaced by
     max(sigma_i, sigma_star/sqrt(1)) — i.e. chi2 computed with
     effective sigma = sqrt(sigma_i^2 + (0.5*sigma_star)^2) is reported
     but the gate uses catalogue-sigma chi2: chi2_red >= 3.0, or
  V2 robust amplitude: (p90-p10 of r_corr) >= 0.10.
Counts passing V1/V2 separately and together are reported.  This
pre-filter is a computing gate; the period gates below are the claim.

## Lomb-Scargle and frozen period gates (frozen)
- Batch LS on z exactly as `code/m13/lcsearch.py:ls_batch` (classical
  normalised power, white-noise mean 1): frequency grid
  f = 0.02 to 20.0 cycles/day, step df = 1/(5*T), T = pooled baseline
  per source is replaced by the global 1043 F062+F158 baseline
  (one grid for all sources).  Top 3 well-separated peaks recorded
  (exclusion half-width 2*oversample bins, oversample=5).
- Gate L1 (power): Pmax >= 18.0.  (Independent frequencies
  ~ (20-0.02)*T ~ 1.5e3; exp(-18)*1.5e3 ~ 2e-5 per source.)
- Gate L2 (amplitude): sinusoidal semi-amplitude from a weighted
  least-squares fit at the best frequency on r_corr >= 0.03 (3%) AND
  >= 4 * its formal error.
- Gate L3 (not an edge / not a single point): best period strictly
  inside (0.05 d, 50 d); removing the single most deviant point keeps
  Pmax >= 12 (recomputed) — a one-point "period" cannot pass.
- Gate L4 (both filters): the same sinusoid (phase and period fixed
  from the pooled fit, amplitude refit per filter) has positive
  amplitude in F062 alone and in F158 alone, each >= 2 sigma.  (A
  one-filter artefact/colour event fails here; colour *change* is
  kepcolvar's observable and is not claimed either way.)
- Analytic FAP (Baluev, astropy) is computed for every L1-L4 passer
  and reported; the frozen claim gate is L1-L4 + scramble (below),
  not the analytic FAP alone.
- Alias reporting (frozen): for each passer, the top 3 LS peaks and
  the 1/day and 1/(1 d) window aliases are listed; the headline period
  is the top peak, and if the 2nd peak is within 10% in power the
  period is reported as an alias family (both values), never as a
  unique period.

## Controls (frozen)
- C1 Scramble (population): for the LS-searched set, 3 scrambles:
  within each source and filter separately, shuffle the r_corr values
  across that source's times (times, errors, filter counts fixed);
  rerun the identical batch LS and gates L1 (+L2 refit).  Report
  pass counts per scramble vs real, per gate.
- C2 Time reversal: reverse each LC in time, rerun LS; report counts.
  (A real sinusoid survives reversal at the same period; counts are a
  sanity control, not a gate.)
- C3 Matched 3-epoch x 4-repeat cadence (the kepcolvar cadence in the
  brief): take the first 3 distinct dates on which a source has both
  filters, and within each date the first 4 pooled points (chronological);
  rerun LS on that 12-point cadence for finalists and for injections.
  Efficiency/aliasing at this cadence is reported separately so the
  deeper full-cadence result can be compared with the 3x4 limits.
  If a source has <3 such dates it is excluded from C3 (counted).
- C4 Positive control: known variables.  Gaia DR4 / SIMBAD variables
  inside the parent footprint (queried at finalist stage; see below)
  that lie in the LS-searched set are reported with their catalogue
  periods vs the Roman LS period (recovery = same period or a stated
  1/day alias within 2%).  No positive-control source is tuned on.

## Injections (frozen)
- Hosts: 300 parent sources NOT passing V1/V2 (quiet), chosen by
  deterministic stride over the sorted parent ids (seed 1043, stated).
- Signals: sinusoids injected into r_corr (both filters, same phase),
  periods {0.11, 0.31, 0.97, 3.1, 9.7, 27} d x semi-amplitudes
  {0.02, 0.05, 0.15}, one (period, amplitude) per host in rotation
  (900 injections).  Injected z = (r_corr + signal)/sigma_star with
  sigma_star recomputed after injection (same code path as real).
- Recovery (frozen definition): passes L1 and L2 and the recovered
  period matches the injected period within 1% OR is a 1/day alias
  (|1/P_rec - 1/P_inj| within 2% of 1/day, or harmonic P_rec = P_inj/2
  or 2*P_inj within 1%).  "Recovered at any period" (L1+L2 only) is
  also reported.  Efficiency table by (period, amplitude) and median
  magnitude tier.  Same injections rerun on the C3 3x4 cadence.

## Pixel vetting (frozen; capped finalists)
- Finalists = L1-L4 passers (and C1-consistent, see verdicts), ranked
  by Pmax descending, tie-break source id ascending; cap 16.
- For each: fetch the L2 `_cal.asdf` of its highest-S/N detection
  (deleted after use), 61x61 px stamp at (x_psf, y_psf); plus one
  stamp from a different date (prefer a different filter/detector).
  I inspect every stamp.  PASS = on-centre point-like source on both
  stamps, no spike/bleed/trail through centre, no latent-like
  footprint (multi-date sources: latent test at catalogue level —
  predecessor exposure on the same detector/pixel checked for a
  saturated star; outcome stated).  FAIL = artefact/neighbour explains
  it.  UNCLEAR otherwise.  Only PASS can be UNKNOWN.
- Aperture confirmation: aper02 flux (same pooled recipe) refit at the
  frozen period must have the same-sign amplitude >= 2 sigma; else
  verdict PIXEL-UNCLEAR (catalogue-vs-pixel mismatch), stated.

## Known-object checks (per pixel finalist, frozen)
(a) Gaia DR4 variability: TAP cone 2 arcsec on the DR4 variable tables
    reachable at query time (table names and canary recorded in the
    script log; a canary query on a known variable must succeed first,
    else NOT CHECKED with reason).  A DR4 source within 1.5 arcsec
    with any variability flag/class, or a DR4 vari table hit within
    2 arcsec, is a KNOWN-VARIABLE disposition with its catalogue
    period when present.  A matched DR4 source with no vari flag is
    reported as matched-nonvariable (not UNKNOWN-blocking by itself,
    but stated).
(b) SIMBAD TAP cone 3 arcsec (Harvard mirror; canary first; failures
    recorded as NOT CHECKED).  Any SIMBAD object within 2 arcsec with
    a variable-star type (V*, RR*, E*, DS*, etc.) or an explicit
    period in the returned fields is KNOWN-VARIABLE; other SIMBAD
    hits are reported verbatim.
(c) Skydex index `code/skydex/match.py` cone 10 arcsec.
(d) Position dedupe: finalists within 2 arcsec of a published Skydex
    entry are REPEAT, not UNKNOWN.
Query dates, radii, generic User-Agent `deepvar1043/1.0`, <=1 concurrent
request per host, <=4 per host total pattern as in AGENTS_COMMON; all
responses cached only as the small per-finalist extracts in work/.

## Verdicts (frozen)
UNKNOWN-OBJECTS headline row iff: L1-L4 pass + C1 population scramble
count is exceeded by real at L1 (population statement; if the scramble
equals real, NO unknown is claimed from this search and the entry says
so) + pixel PASS + aper02 confirmation + (a) no DR4 variable hit +
(b) no SIMBAD variable hit + (c)/(d) no Skydex hit.
Otherwise: KNOWN-VARIABLE-<catalogue, period> / REPEAT-SKYDEX /
PIXEL-FAIL / PIXEL-UNCLEAR / LS-ALIAS-ONLY (top peaks within 10% power
and no unique period — listed, with the alias family) /
NOT-PIXEL-VETTED-CAP / NOT-CHECKED-<reason> / SINGLE-FILTER (fails L4).
No physical class is asserted for any UNKNOWN row; "unknown object"
means: a Roman point source with a gated pooled period, pixel-verified,
with no variable counterpart in the catalogues actually queried.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (rid, RA/Dec, med mags F062/F158,
  n_det, n_dates, best period d, alias family, Pmax, Baluev FAP,
  semi-amplitude, chi2_red, pixel verdict, Gaia DR4 / SIMBAD / Skydex
  dispositions) + full finalist table (all L1-L4 passers to the cap,
  and counts beyond the cap).
- Real vs C1 (3 scrambles) vs C2 counts per gate; injection efficiency
  table (full cadence and C3 3x4 cadence); positive-control recovery.
- Figures (PNG <=150 KB each, every one viewed by me):
  (1) funnel counts (catalogues -> detections -> clusters -> parent ->
      LS-searched -> L1-L4 -> pixel cap -> UNKNOWN);
  (2) LS power vs period scatter for L1 passers + window-function peaks;
  (3) folded light curves (pooled, both filters) for pixel finalists;
  (4) pixel stamp contact sheet for pixel finalists.
- Draft entry `skydex/muse_1043deepvar/<id>/` with `claim:` and
  `reproduce:` naming ALL staged files; staged payload <=95 files,
  <4 MB total, <=500 KB/file, <=150 KB/image; staging script fails on
  limits and uses the if-grep leftover-path test, proven with a planted
  bad file in a scratch dry run; offline validator exit 0 logged.
  House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
- No git/PR.  HANDOFF.md in work/muse_1043deepvar/ kept current.

## Machine gates (brief, this agent)
1 worker process; start a worker only while 1-minute load < 40, never
at >= 48; nice -n 19 ionice -c3 (macOS: nice -n 19; ionice unavailable —
recorded), OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in shell and at the
top of every script before numpy import.  Short single steps (validator,
plots, staging dry run) exempt per AGENTS_COMMON; downloads <=4
concurrent to any non-bucket host, sequential here (1 worker).

## Not checked / limitations (to state in the entry)
kepcolvar's object list and cadence file are not on this host (dedup is
by observable + Skydex index only); periods shorter than ~1 d are
expected to be heavily aliased by the nightly cluster cadence (top-peak
periods for P < 2 d are alias families, see injection table); no
spectroscopy; Gaia DR4 vari coverage is itself incomplete for faint/red
sources (a non-hit is "no DR4 variable", not "not variable"); SIMBAD
type parsing is by the returned type strings; pixel cap 16 (rest are
catalogue-level LS passers, listed with NOT-PIXEL-VETTED-CAP).

## Amendments
- 2026-12-13 (implementation, before any finalist was seen): Gaia DR4 check is
  implemented as `06b_gaia.py` — TAP at gea.esac.esa.int (fallback gaia.aip.de/tap),
  canaries on gaiadr4.vari_rrlyrae and on RR Lyrae itself; per finalist a 5-arcsec
  gaiadr4.gaia_source cone, PM-propagated to 2026.87, matched at <=2 arcsec, then
  presence queries by source_id in vari_summary and the specific vari_* tables
  listed in the script.  Injection count clarification: 900 = 300 quiet hosts x
  3 rotations (50 per period-amplitude cell), as coded in 04_injections.py.
  Nothing seen yet bears on these choices.
- 2026-12-13 (C3 cadence correction): the first C3 implementation took the first
  4 chronological points per date, which are all F062 — not the pooled cadence.
  Corrected to 2xF062 + 2xF158 per date (4 pooled points/date, 3 dates, 12 points).
  This affects only the C3 injection/finalist diagnostic, not any headline gate.
- 2026-12-13 (Gaia implementation speed, on kurn): vari_summary presence queries
  timed out repeatedly at ESA TAP (120 s) while the specific vari_* tables answered;
  vari_summary was dropped from the presence list (the specific tables are the
  disposition evidence; a vari_summary-only source would be missed — stated in the
  entry), TAP timeout lowered to 75 s, and gaia_checks.csv is checkpointed after
  each finalist. No verdict gate changed; a NOT CHECKED table is still recorded.
  Also recorded: at 12 points the normalised LS power cannot reach the frozen
  L1=18 gate (observed maximum 7.6 in 900 injections), so C3 period recovery is
  reported at the frozen gate (0%) and, as a labelled diagnostic only, the
  period-class fraction at lower powers.
