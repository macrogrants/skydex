# muse_transits RULES — frozen 2026-12-13, BEFORE any BLS search on the bright subset

Search: small-depth exoplanet-style transit BLS search in PFAC (program 1084)
deepvar light curves, restricted to BRIGHT stars, depths 0.005-0.10, periods
0.5-10 d. This is the depth regime the two predecessor PFAC searches did not
target: muse_pfaceclipse (BLS, depth >= 0.20, SNR >= 10; 2,649 stars; 3 passers
rid61772/78397/819559 all failed pixel/scramble vetting as artefacts) and
muse_deepvar (Lomb-Scargle sine, semi-amplitude A >= 0.15). A detection here
must not be claimed as a planet without >= 2 transit events on >= 2 dates plus
a pixel whole-PSF dimming check; the word "candidate" is used throughout.

Machine rules (task brief, wave 9): **max 1 computing worker**, start it only
while 1-minute load < 35 (re-checked before launch), keep 1 core on kurn free,
`nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before
numpy/scipy import, no process above ~20 GB. Folders ONLY:
code/muse_transits/, work/muse_transits/, skydex/muse_transits/.
Read-only inputs from work/muse_deepvar (never edited, never re-run their sine
search); pfaceclipse used as method reference only. No git/PRs/submissions;
nothing sent to VSX/SIMBAD/TNS/AAVSO/GCN by this search.

## 1. Exact curve set reused (provenance)

Read-only inputs from work/muse_deepvar/results/:
- lightcurves.parquet (328,365 points; 2,656 rids; columns rid,ra,dec,ie,exp,
  date,mjd,filt,epoch,det,x_psf,y_psf,flux,err,sn,aper02,aper02_err,
  image_flags,psf_flags,sep)
- sample.csv (2,656 frozen-sample stars, AB F158 17-22)
- lc_coverage.csv (2,649 searchable == True)
- ensemble_offsets.csv (5 of 60 (date,filter) cells |offset| >= 0.02, worst
  2026-12-06 F087 -5.7%; none >= 0.10)
- jitter.csv (F087 0.01660, F106 0.01632, F129 0.01466, F158 0.01465,
  F184 0.01259)
- pfaceclipse bls_real.csv used ONLY for dedupe (rid61772, 78397, 819559).

Corrections applied EXACTLY as deepvar 02_search.py / pfaceclipse 01_bls.py:
ensemble-offset correction for cells |offset| >= 0.02 (divide flux,err by
1+offset); per-(rid,filter) median of corrected flux; y = fluxc/med - 1;
dy = errc/med; total error dyt = sqrt(dy^2 + jitter_filt^2). No image_flags
cut in the primary analysis (OTHER_BAD_PIXEL lesson). Curve set: 250
exposures, 12 nights 2026-10-01..12-07, F087-F184, MJD span 66.73 d, median
123 points/star (deepvar facts; counts re-verified at script start).

## 2. Bright subset (frozen; computed from deepvar errors before the search)

Pre-search error/scatter analysis on the full deepvar sample (catalogue
errors and robust scatter only; no period search, no survivor examined):
median catalogue dy (uncorrected for jitter) falls steeply with magnitude
(0.00168 at AB_F158 17-18, 0.00255 at 19-19.5, 0.00693 at 21-22), while the
per-star robust MAD scatter of y is FLAT with magnitude (~0.0146 at 17-18,
~0.0136-0.0139 at 19-20.5, ~0.0157 at 21-22): the scatter is jitter/systematics
dominated (per-filter jitter 0.0126-0.0166), not photon dominated. Median
dyt is ~0.0148 at every magnitude <= 20.

Detectability arithmetic (frozen, stated plainly): folded box SNR ~
depth * sqrt(N_in) / sigma_eff, sigma_eff ~ 0.0148, N ~ 130 points/star.
For duty cycle 0.05 (N_in ~ 6.5): SNR = 1.7 (depth 0.01), 5.2 (0.03),
17 (0.10). For duty 0.12 (N_in ~ 16): SNR = 2.7 (0.01), 8.0 (0.03), 27 (0.10).
CONSEQUENCE: at the frozen SNR >= 7 cut (sec. 4), 1% (0.01) depths are NOT
detectable in this data set at any brightness, because the jitter floor is
magnitude-independent; 3% depths are marginal (only favourable duty/short
period), 10% depths are detectable where phase coverage cooperates. This
search therefore measures a depth-completeness curve whose headline is the
injection recovery at 0.01/0.03/0.10 (sec. 6), not a claim of 1% sensitivity.
Brighter-than-frozen stars would not help (flat MAD) and AB < 17 saturates.

Frozen bright subset — a searchable star enters iff ALL hold:
- lc_coverage searchable == True (>= 40 points, >= 6 dates, >= 3 filters);
- AB_F158 <= 19.0 mag (f_f158 >= 92,400 nJy approx; from sample.csv f_f158,
  AB = 31.4 - 2.5 log10(f));
- median catalogue dy over the star's used points <= 0.0025 (per-point
  photon SNR >= ~400, i.e. photon noise <= 1/6 of the jitter floor, so the
  jitter model dyt is not double-counting photon noise);
- median dyt <= 0.0165 (guards a pathological filter mix).
The subset size N is computed and recorded by the search script and reported;
the FULL bright subset is searched (no top-SNR truncation at any stage).

## 3. BLS implementation and grid (frozen)

Library: astropy BoxLeastSquares, objective 'snr' (peak power is a
signal-to-noise ratio), as in pfaceclipse (astropy 8.0.3 in .venv; no new
installs). Periods 0.5-10 d only, in 3 bands (max duration < min period),
frequency step df = 1/(10*T), T = 66.73 d:
- P 0.50-1.00 d, durations [0.02, 0.04, 0.08] d
- P 1.00-3.00 d, durations [0.04, 0.08, 0.16, 0.24] d
- P 3.00-10.0 d, durations [0.08, 0.16, 0.32, 0.64] d
Band peaks combined by maximum SNR. Per star recorded: best period, SNR
power, duration, transit_time, compute_stats depth/depth_err,
depth_odd/depth_even, depth_half, in-transit counts, plus the sec.4 guard
fields (per-date/per-cycle counts, top-date fraction, depth excluding the
top date, per-date in-transit means). compute_stats failure fallback =
weighted in/out means at the identical ephemeris, flagged stats_failed
(pfaceclipse precedent).

## 4. Frozen screen pass cuts (all required; applied identically to real,
controls and injections)

1. BLS SNR power >= 7.0.
2. 0.005 <= depth <= 0.15 (the small-depth class; depth > 0.15 recorded as
   overlap diagnostic vs pfaceclipse, not a transit candidate here).
3. depth / depth_err >= 7.0.
4. n_in_eclipse >= 6 points inside the best box.
5. >= 2 distinct UTC dates among in-eclipse points.
6. >= 2 distinct eclipse cycles among in-eclipse points.
7. >= 2 distinct dates each contain an in-eclipse point with
   y <= -0.5*depth (deep-point guard, retained from pfaceclipse; weak at
   small depth, hence cut 10 is the binding version).
8. No single date contributes > 70% of in-eclipse points
   (top_date_frac <= 0.70; wild-cell guard).
9. Odd-even: if both parities have >= 2 in-eclipse points, using
   compute_stats parity depths: min/max >= 0.30 AND shallower parity depth
   >= 0.25*depth. A parity with < 2 points is recorded oe_ok = -1
   (untested by parity), not silently passed; such objects cannot be
   claim-ready (sec. 5) without a recorded parity test in vetting.
10. No-single-date dominance: weighted depth recomputed excluding the top
    date's in-eclipse points >= 0.5*depth AND >= 0.005; AND >= 2 distinct
    dates each have a weighted per-date in-transit mean <= -0.3*depth.

Claim-ready (additional vetting, sec. 5; ALL required to draft a candidate):
(a) per-star scramble test — 50 within-filter time scrambles, none reaching
the real SNR (p < 0.02 by the (1+k)/51 convention);
(b) folded curve viewed and per-event depths consistent: >= 2 distinct
transit events (cycles with in-transit data, on >= 2 dates) each with
weighted in-transit depth >= 0.4*overall depth;
(c) flat out-of-transit: OOT robust MAD of y <= 0.035, and the 8-bin OOT
phase-binned weighted-mean range <= max(0.5*depth, 0.010);
(d) no single (date,filter) wild cell drives it: removing the single
(date,filter) cell contributing most in-transit points leaves depth
>= 0.5*overall, and no OOT (date,filter) cell median <= -0.5*depth
contains in-transit points only from that cell (recorded numerically);
(e) pixel vetting (sec. 7) passes — whole-PSF dimming;
(f) latent-predecessor check (sec. 7) passes or is numerically negligible;
(g) dedupe vs pfaceclipse passers (rid61772/78397/819559 never claimed;
positions cross-checked) and Skydex index check (sec. 8) clean;
(h) odd-even testable in vetting (both parities >= 2 in-transit points and
cut 9 satisfied on the recomputed parity split).
No planet claim without >= 2 events + pixel pass (task requirement).

## 5. Vetting triggers

Every screen passer on real data gets: scramble50, per-date and per-event
depth table, flat-OOT test, wild-cell removal test, folded-curve figure.
Pixel + latent checks (sec. 7) run on every screen passer (needed exposures
only). Non-passers failing any claim-ready item are reported per-object
with the failing test named; the full bright subset is reported regardless
of SNR rank (no "top few only" stopping).

## 6. Controls and injections (frozen)

Controls (identical BLS + screen on the full bright subset):
- Time-scrambled: y permuted within filter over each star's own times
  (seed 20261213), once per star.
- Inverted: y -> -y, once per star.
Report passers and maxima distributions vs real at the frozen cuts.

Injections (headline sensitivity): constant-star subset = bright-subset
stars with jitter-error constant-fit chi2/dof < 2 (seed 20261213, 150 stars
by rng.choice from that pool). Recipe identical to pfaceclipse/deepvar:
phase = (t/P + uniform) % 1; in-transit phase < duty ->
y_inj = (1+y)*(1-depth) - 1, on the star's real times/errors (dyt).
Grid: depths {0.01, 0.03, 0.10} x periods {0.7, 2.0, 5.0, 9.0} d at duty
0.05 (the headline grid, 12 configs x 150 stars). Recovery = fraction
passing the frozen sec.4 screen; also "precise" (best period within 3% of
injected P) and "harmonic" (within 3% of P/2 or 2P, not precise). Reported
per (depth, period). No other injection grid is run.

## 7. Pixel and latent triggers (frozen; needed exposures only)

Trigger: every real screen passer. Pixel: up to 6 needed L2 exposures
(2 in-transit on distinct dates, 2 out-of-transit same filter preferred,
from the same detector/position cluster when available), ranged reads via
the pfaceclipse calio pattern copied into code/muse_transits/, never
retained on disk after measurement. Pass iff aperture flux (r = 4 px,
border-median background) fractional in-vs-out dimming has the catalogue
sign and is within 50% of the catalogue depth (whole-PSF dimming; a dip
confined to catalogue flux with constant pixel aperture FAILS, per the
rid819559 precedent), source is a single point source at the catalogue
position, centroid offset in-vs-out < 0.3 arcsec.
Latent: numeric predecessor test adapted from code/transients2/
21_latent_check.py and pfaceclipse 02_vet.py — for up to 8 most-deviant
in-transit points, same detector/pixel in the 1-2 preceding program-1084
exposures (full 445-exposure index data/index/exposures_1084.csv);
estimated latent = 1.2e-4 * predecessor flux (back-1) + 0.19x that again
(back-2). FAIL only if estimated latent >= 20% of the point's deviation
from the star median. A latent-predecessor statement is recorded for every
candidate; if predecessor catalogues cannot be obtained the item is
NOT CHECKED with the reason, and the object cannot be claim-ready on a
single-visit basis (passers already require >= 2 dates).

## 8. Catalogue checks (frozen)

- Skydex index via code/skydex/match.py for every passer (10 arcsec cone);
  pfaceclipse dedupe by rid and by position.
- SIMBAD/VSX ONLY with controls / on-disk: on-disk tables
  (work/bulge/ext/vsx_*.tsv, work/lmcvar/ext/vsx.tsv, work/m13/ext/*,
  work/highz/known/* if present) with a PFAC-box coverage check first, or
  a TAP cone query (Harvard SIMBAD mirror) per passer WITH a control
  position that must return rows. Any failure is recorded as NOT CHECKED
  with reason and date; never reported as queried-empty. Nothing is
  submitted to VSX or any index.

## 9. Outputs and draft rule (frozen)

Tables in work/muse_transits/results/ (bright_subset, bls_real,
bls_scramble, bls_inverted, injections, injection_recovery, vet,
vet_perdate, vet_perevent, vet_pixel, vet_latent, catalogue_checks.log,
summary.txt); figures in work/muse_transits/figs/ (screen plane real vs
controls, injection recovery, folded curves for every passer viewed).
HANDOFF.md kept current throughout.
Draft in skydex/muse_transits/ for transit candidates passing ALL frozen
claim-ready cuts (staging proven: `if grep ...; then exit 1; fi`
leftover-path form proven by a planted bad file in a scratch dry-run;
scratch dry-run staging; offline validator exit 0; limits <= 95 files,
< 4 MB total, <= 500 KB/file, <= 150 KB/image, short_description <= 120
chars; staging script fails if limits exceeded). If no claim-ready
candidate: a scoped limits entry with the depth completeness from sec. 6
(coordinator decides). Credit in any draft: discoverer three-name line
retained; found_by/measured_by crediting Muse Ember 1.1 (wave instruction:
Muse Ember worked completely on this entry; coordinator confirms).

## Amendments
- 2026-12-13 (frozen before searching): initial rules. Pre-search error
  analysis (sec. 2) found the jitter floor magnitude-independent, so the
  premise "1% depths detectable for bright stars" is recorded as FALSE at
  SNR >= 7; the search proceeds on the full bright subset with the
  injection completeness curve as the headline product. No threshold in
  sec. 4 was tuned on any survivor; no real BLS output had been seen.
- 2026-12-13 (reporting clarification, after the search, before drafting;
  no cut changed): injection "pass" fractions include false screen passes
  driven by the real curves' own systematics (depth-0.01 injections pass the
  frozen screen in 8-12% of trials but at the correct period in only
  0.7-4%). The headline sensitivity in the draft is therefore the PRECISE
  recovery (best period within 3% of injected), and any fraction limits are
  computed from precise efficiency, with pass fractions reported alongside
  as the false-pass-inclusive diagnostic. The 4 claim-ready candidates
  (rid41931, 126903, 448283, 527920) pass every frozen claim-ready test as
  written; their long box durations (duty ~10-15%) and the inverted-control
  pass rate (153 vs 82 real) are stated as caveats in the draft, and they
  are called dip candidates, not planets.
