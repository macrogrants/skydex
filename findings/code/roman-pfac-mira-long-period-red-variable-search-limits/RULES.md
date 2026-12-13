# muse_miradeep RULES — frozen 2026-12-13 (before any long-period/trend search)

Search: long-period (>30 d) red variable candidates (Mira/long-period-variable
candidates) in PFAC program 1084, reusing read-only the wave-3 deepvar light
curves (`work/muse_deepvar/results/lightcurves.parquet`, 250 exposures,
12 nights 2026-10-01..12-07, MJD span ~66.7 d, filters F087/F106/F129/F158/F184).
Deepvar searched P=0.15-30 d only (screen: 0 passes; PR 754); the wave-5 BLS
and wave-6 microlens follow-ups were also on these curves but are not this
search (period/type disjoint). Nothing is reported to VSX/TNS/MPC/GCN.

Machine rules (task brief, binding): at most 1 computing worker, launch only
while 1-minute load < 35 (re-checked before each launch), keep 1 core on kurn
free, `nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before
numpy import, <= ~20 GB/process. Folders ONLY code/muse_miradeep/,
work/muse_miradeep/, skydex/muse_miradeep/. No git/PRs/submissions.
Skydex index only via code/skydex/match.py. Outside queries read-only, generic
UA, only with must-return controls or on-disk bycatch; failures = not checked.

Novelty pre-check (2026-12-13, before search): Skydex match.py at a PFAC
field centre (264.5, 73.1, 10 arcsec) returns only the published TDE/
variable-nuclei table rows for pfac1084_40899; no long-period/red-variable
entry for program 1084 exists in the index. Every passer's position will be
checked individually (sec. 7).

## 1. Sample (frozen)

Universe: the 2,649 searchable deepvar stars (lc_coverage.csv searchable=True;
>=40 points, >=6 dates, >=3 filters with >=5 points). The long-period search
(sec. 3-4) is executed on ALL 2,649; the primary (candidate-claim) sample is
the red subset below. Non-red passers are counted and tabulated but not
claimed as Mira candidates (they bound the false-positive rate).

Red primary sample (colour cuts stated, from deepvar sample.csv master
median fluxes f_f087/f_f129/f_f158/f_f184; AB mag = 31.4-2.5*log10(flux nJy);
all four fluxes finite and required):
- F087-F158 >= 0.80 mag, AND
- F129-F158 >= 0.10 mag.
Sample stars already satisfy deepvar frozen cuts (F158 AB 17-22, point-like
ext_f158 <= 0.2, isolated nn >= 1.5 arcsec, edge_min >= 10). Colour-count
inspection before freezing (no variability statistic had been computed):
this cut gives 85 of 2,656 frozen-sample stars (49 searchable-red expected
to be confirmed in the build; exact searchable count reported). Rationale:
F087-F158 >= 0.8 is the top ~12% of the sample colour distribution (median
0.58) and F129-F158 >= 0.10 is above the 90th percentile (0.128 is the 90th
percentile; 0.10 keeps a monotone red slope through F129->F158 typical of
cool/reddened sources and rejects F087-dropout artefacts with flat
F129-F158). Sensitivity tiers reported but NOT claim-eligible: (i) very red
F087-F158 >= 1.0 (89 stars); (ii) broad red F087-F158 >= 0.8 alone (320).

## 2. Normalisation (reused from deepvar, frozen)

Per star and filter: y = flux_corr/median_flux_corr(filter) - 1,
dy = err_corr/median_flux_corr(filter), flux_corr = flux/(1+offset) with the
deepvar ensemble offsets (work/muse_deepvar/results/ensemble_offsets.csv;
correction applied only to cells with |offset| >= 0.02: 5 cells, max -5.7%,
none excluded). Total error dy_tot = sqrt(dy^2 + jitter_filt^2) using the
deepvar jitter.csv values verbatim (f087 0.01660, f106 0.01632, f129 0.01466,
f158 0.01465, f184 0.01259). No image_flags cut in the primary analysis
(OTHER_BAD_PIXEL lesson). Uncorrected fluxes retained for the sec. 5 check.

## 3. Long-period statistic (frozen grid)

Weighted Lomb-Scargle (astropy, fit_mean=True, standard normalisation) on the
combined normalised series, period grid P = 30..150 d, frequency step
df = 1/(20*T), T = 66.7 d (df ~ 0.00075/d, ~76 frequencies). Recorded per star:
P_best, power, Baluev FAP, semi-amplitude A sampled at the star's own times
(deepvar amendment), A_full, A/sigma_A, phase coverage (10 bins), n_cycles
= T/P_best. Also a second peak outside +/-5% in frequency.

## 4. Trend tests vs constant (frozen)

Weighted least squares with dy_tot on the same y series:
- constant model chi2_c (1 par);
- linear model (2 par): slope b (per day), total change b*Tspan, sigma_b,
  dchi2_lin = chi2_c - chi2_lin;
- quadratic model (3 par): model range at sampled times, dchi2_quad.
Wild cells recorded per star: (date,filter) cells with >=3 points whose
median |y| > 0.25 (deepvar vetting analogue).

## 5. Screen pass (frozen; either route)

LS route (all): power >= 0.30 AND Baluev FAP <= 1e-4 AND A_sampled >= 0.15
AND A/sigma_A >= 6, with P_best in [30,150] d.
Trend route (either): (linear) dchi2_lin >= 35 AND |b|*Tspan >= 0.30 AND
|b|/sigma_b >= 6; OR (quadratic) dchi2_quad >= 45 AND model range >= 0.30.
Screen passers among the red primary sample are the vetting pool; screen
passers in the full 2,649 are counted as the constant-ensemble/control rate.

## 6. Claim-ready vetting (frozen; all required)

1. Screen pass (sec. 5) in the red primary sample.
2. Replication: at least two of these subgroups each show the same-sign
   linear slope with |slope_group|*Tspan >= 0.15 (subgroups with >=20 points):
   blue filters (F087+F106+F129), red filters (F158+F184), odd dates,
   even dates. For LS-route passers with P_best <= 75 d, additionally at
   least one subgroup >=20 points has its own long-grid LS best period
   within 25% of the combined P_best.
3. Scramble test: 200 within-filter permutations of y (seed 20261213);
   empirical p = (1 + #scrambles with statistic >= real)/201 < 0.01, for BOTH
   the LS max power and dchi2_lin statistics.
4. Flag sensitivity: excluding bit30 (1<<30) and bit0 points, the passing
   route retains >= 50% of its amplitude statistic (A or |b|*Tspan) and the
   same route still screens at amplitude level >= 0.12 with same-sign slope
   (trend) or period within 25% (LS, P<=75 d).
5. Ensemble sensitivity: same test on uncorrected fluxes retains >= 50% of
   the amplitude statistic with same-sign slope / period within 25%.
6. Wild-cell sensitivity: dropping the single most deviant (date,filter)
   cell (median |y|, n>=3) retains >= 50% of the amplitude statistic.
7. Aperture consistency: median aper02/psf ratio (bright half vs faint half
   of the fitted model, by sampled times) agrees within 25%.
8. Pixel spot-check (trigger: passes 1-7): up to 6 L2 cal exposures (2 early/
   trend-start or LS-min phase, 2 late/max phase, same filter preferred,
   1-2 in a second filter), ranged reads, not retained. Pass iff aperture
   (r=4 px) fractional change has catalogue sign and is within 50% of the
   catalogue change, source is a single point source at the position (no
   neighbour <1 arcsec accounting for the change), centroid bright-vs-faint
   offset < 0.3 arcsec.
9. Latent test: required only if a claim rests on a single visit set/date
   (per AGENTS_COMMON; adapted from code/transients2/21_latent_check.py,
   deepvar numeric form in sec. 6 of deepvar RULES). Multi-date long-period
   claims spanning >=6 dates are not single-visit claims; the numeric
   predecessor estimate is still recorded for the top deviant points if
   pixel work is triggered, and FAIL only if estimated latent >= 20% of the
   point deviation. Sample stars are AB>=17, so self-latents expected
   negligible; neighbour latents are what this catches.
10. Catalogue checks (sec. 7): Skydex match.py for every vet pool star;
    a known-variable match flags the object known, not new.

Tentative class: "Mira/long-period-variable candidate" framed by period
(30-150 d) and red colour only; morphology (sinusoid vs trend segment of a
longer cycle) stated as measured vs inferred. Periods > Tspan are reported
as trend-segment periods, not established cycles.

## 7. Catalogue checks (frozen)

Skydex via match.py (cone + offsets) every screen passer. SIMBAD/VSX:
on-disk bycatch tables first (work/bulge/ext/vsx_*.tsv, work/lmcvar/ext/
vsx.tsv, work/m13/ext/*) with PFAC coverage checked before use; TAP cone
queries only with a must-return control position queried first (generic UA,
read-only); any failure recorded as "not checked". Nothing submitted.

## 8. Controls and injections (frozen)

(a) Constant ensemble: identical screen on all 2,649 real curves (most are
constant); pass rate reported for red primary, broad-red, and non-red.
(b) Scrambles: red primary stars x 20 within-filter time scrambles; all
other searchable stars x 3 scrambles (seed 20261213); identical LS+trend
screen; pass counts and maxima distributions reported real-vs-control.
(c) Injections: seeded subset of 150 searchable stars with constant-fit
(dy_tot) chi2/dof < 2 (seed 20261213), into their real times/errors/filters:
sinusoids P = 35, 50, 80, 120 d x A = 0.10/0.20/0.40 (random phase);
linear trends total |change| = 0.2/0.4/0.8 over the span (random sign);
quadratic arcs range 0.4. Recovery = screen pass, per type/period/amplitude;
period-within-20% reported separately for P <= 80 d.

## 9. Outputs and draft rule (frozen)

Tables in work/muse_miradeep/results/; folded/trend figures for every red
screen passer (viewed) in figs/. HANDOFF.md kept current.
Draft in skydex/muse_miradeep/ if >=1 claim-ready candidate (candidate
entry); else a scoped limits entry (sensitivity from sec. 8 + ensemble rate).
Draft limits: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars; staging proven (grep-before-sed planted-bad-
file scratch dry-run, offline validator exit 0, staging script fails if
either limit exceeded). Credit lines: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". No git/PRs by this search.

## Amendments
- 2026-12-13 (documentation correction, after the real search but before
  controls/injections were read in detail; no threshold or grid change): sec. 3
  said "~76 frequencies" for df=1/(20*T), P=30-150 d. The arithmetic count is
  (1/30-1/150)/(1/(20*66.7)) ~ 36 frequencies, and 36 is what the code ran
  (freq_grid.npy, len=36). The frozen step formula df=1/(20*T) is unchanged;
  only the parenthetical count in sec. 3 was wrong.
