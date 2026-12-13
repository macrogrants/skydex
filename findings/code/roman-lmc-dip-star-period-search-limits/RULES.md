# muse_lmcdipperiods — dated rules, frozen BEFORE any period search

Date frozen: 2026-12-12 (kurn date), before any BLS/periodogram was run on the
dip-star light curves in this task. Seen before freezing: AGENTS_COMMON.md,
progress-muse.md lmceclipse STOP note, code/lmcvar/CUTS.md, and inventory
counts/columns of work/lmcvar/catalogue/eclipse_events.csv (2,074 rows),
dips_dateA_only_unvetted.csv (233 rows), sel/catalogue_dips.parquet,
sel/dips_dateA_only_unvetted.parquet, s1 meta/stars shapes, and the PR540
skydex body text. No period, BLS peak, folded curve, or survivor for any dip
star had been inspected.

## Novelty / distinctness from PR540
PR540 (roman-lmc-short-period-variable-candidates, code/lmcvar) catalogued
2,074 date-B eclipse-like dip stars WITHOUT periods (rule in CUTS.md section E:
"a period is quoted only if >=2 eclipses are seen") plus 233 date-A-only
unvetted dips. This task is the authorised follow-up: period search and
rigorous period limits/exclusions for exactly those 2,307 dip entries, on
date-A+B combined light curves. It does not re-census periodic EA/EW stars
(PR540 has 804 EA + 1,800 EW with periods) and does not re-select dips.

## Sample (frozen)
All 2,074 rows of work/lmcvar/sel/catalogue_dips.parquet (date B) plus all 233
rows of work/lmcvar/sel/dips_dateA_only_unvetted.parquet (date A only) = 2,307
entries. No star is dropped for any period-search outcome; entries with no
cross-date counterpart simply have a one-date light curve. Cross-date matching:
lmcvar 10_classify.py rule (0.3 arcsec position match to the date-B reference
list; B_det/B_sid columns are reused read-only for date-A rows). For date-B
rows the date-A counterpart is found here by the identical 0.3 arcsec rule
against the concatenated date-A s1 star lists.

## Light curves (frozen)
lmcvar detrended PSF residuals work/lmcvar/s1/{det}_d{date}_r.npy at meta
"good" exposures, combined date A (216 exp, 6.9 h, MJD 61361.676-61361.963)
then date B (648 exp, 21.2 h, MJD 61373.975-61374.858), span 13.18 d,
separation of window starts 12.30 d. Per-date sigma from the s1 stars table
("sig" column) is the dy for BLS and for window-depth errors. No new
detrending. Aperture residuals (s1_d*_rap.npz) are used only as the secondary
check on top passers (step 07).

## BLS grid (frozen)
astropy BoxLeastSquares, objective="snr".
Periods: frequencies 1/12.0 to 1/0.25 c/d step 1/(5*13.18) c/d (249 periods,
P=0.25-12 d). Durations (absolute, days): [0.04, 0.07, 0.11, 0.16]
(0.96-3.84 h, bracketing the catalogue dip durations 0.98-3.28 h of date-B
and 0.16-2.29 h of date-A-only rows). No period below 6 h is searched: the
lmcvar dip table itself excludes dips shorter than ~1 h.

## Controls (frozen)
(a) Time-scrambled: y permuted within each date segment of the same star
(times and dy fixed), seeds 20261212, +1, +2 (3 scrambles/star).
(b) Flux-inverted: y -> -y (1/star).
(c) Injections: box eclipses multiplied into scrambled dip-star curves
(seed 777 base scramble), periods [0.3,0.6,1.2,2.5,5,10] d x depths
[0.08,0.25] x 40 random stars/phases = 480 trials; duration =
clip(0.05*P, 0.04, 0.16) d. Recovery = BLS best period within 1% of injected
(precise), within 1% of 2P or P/2 (harmonic), and full passer criteria below.

## Passer (period-claim candidate) — frozen, applied identically to real,
scrambled, inverted and injected curves at their own BLS best ephemeris
All must hold:
P1 SNR_fold >= 10, where depth_fold = -(median in-eclipse y) (baseline is the
   detrended ~0 level) and SNR_fold = depth_fold/(median dy/sqrt(N_in)).
P2 BLS power (snr objective) >= 10.
P3 >=2 confirmed cycles: predicted centres tc=t0+kP with >=40% of the
   expected in-window points (expected = dur/median intra-date cadence,
   >=8 points) and window median depth >=0.5*depth_fold and >=4 sigma_win.
P4 0 contradicted cycles: a covered cycle (same >=40% rule) with window depth
   <0.3*depth_fold and depth_fold-depth_win >5 sigma_win forbids a claim.
P5 0.4 <= depth_fold/depth_cat <= 2.0 where depth_cat is the catalogue dip
   depth of that entry (own-date depth; the combined fold must agree with
   the event that selected the star).
P6 alias uniqueness: the highest BLS power at a period NOT within 3% of the
   best period nor within 3% of ratios 0.5,2,1/3,3,2/3,3/2 of it is <0.85x
   the best power.
P7 a single eclipse event NEVER yields a period claim (implied by P3, stated
   plainly): stars whose only confirmed cycle is the selecting dip fail P3.

## Per-star period exclusions (frozen)
For each trial period on the BLS grid, phase anchored at the catalogue
strongest-event mid-time t_anchor, window width 1.5*dur_h (dur_h = catalogue
duration), a predicted primary eclipse at t_anchor+kP (k!=0) with
>=40% expected coverage counts as covered. The period is EXCLUDED for that
star if any covered k!=0 window has depth_win <0.35*depth_cat with
(depth_cat-depth_win) >5 sigma_win. Secondary eclipses (k+0.5) are never used
for exclusion (depth unknown). Periods with no covered k!=0 primary are
UNCONSTRAINED for that star. Aggregate by period bins
[0.25,0.5,1,2,4,8,12] d over all 2,307 entries.

## Top-passer checks (frozen trigger)
Top 10 passers by SNR_fold: (i) aperture-series fold depth at the same
ephemeris must be >=5 sigma and within [0.5,2]x the PSF depth;
(ii) lmcvar pixel-strip result from work/lmcvar/pix/verify_dips.csv if the
star is in a strip (dip_ok and on_target), else recorded not_in_strips;
(iii) OGLE disposition: OGLE-IV eclipsing-binary period (on-disk
work/lmcvar/ext/ogle4/ecl_ecl.dat) for xmatch_dips OGLE names, and cone
matches to the lmcvar-built xm_OGLE4 table for date-A-only entries; an OGLE
period agreeing within 1% (or factor 2, recorded) makes the BLS period a
catalogue recovery, not a new claim. Latent-image test: not applicable to a
dimming of a catalogued star (persistence adds flux); stated in the entry.

## Reporting
Counts real vs scrambled vs inverted at the frozen passer; injection recovery
(precise/harmonic/passer) vs period and depth; exclusion fractions vs period;
OGLE recovery rate among OGLE-matched dip stars. A null result with these
quantified limits is the expected honest outcome for most single-event stars.
