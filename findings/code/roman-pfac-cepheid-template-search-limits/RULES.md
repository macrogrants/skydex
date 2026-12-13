# muse_ceph RULES — frozen 2026-12-13 (before any template search)

Search: Cepheid-template (asymmetric sawtooth) search in PFAC program 1084
deepvar light curves, periods 1-50 d, with stated amplitude/colour cuts.
Distinct from wave-3 deepvar (symmetric sinusoid Lomb-Scargle, P=0.15-30 d,
screen semi-amplitude >=0.15, PR 754: 0 passers), wave-7 miradeep (red
subset, P=30-150 d trends/sines), wave-5 pfaceclipse (BLS boxes) and wave-6
microlens (single events), all on the same curves. This search tests one
waveform family (sec. 3) that a sine screen is not optimal for. No
distance or period-luminosity claim is made anywhere in this search; only
apparent template-fit quantities are reported. Nothing is reported to
VSX/TNS/MPC/GCN.

Machine rules (task brief, binding): at most 1 computing worker, launch
only while 1-minute load < 35 (re-checked before each launch), keep 1 core
on kurn free, `nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads=1
set before numpy import, <= ~20 GB/process. Folders ONLY
code/muse_ceph/, work/muse_ceph/, skydex/muse_ceph/. No git/PRs/submissions.
Skydex index only via code/skydex/match.py. SIMBAD/VSX only with a
must-return control or on-disk tables covering PFAC; else not checked.

Novelty pre-check (2026-12-13, before search; Skydex index rebuilt same
day, 845 findings): match.py at a PFAC field centre (264.5, 73.1, 10") and
`match.py --program 1084` show no Cepheid-template entry for program 1084
(closest: deepvar periodic-variable limits PR 754, miradeep limits,
pfaceclipse/microlens limits). Every passer's position will be checked
individually (sec. 7) and deduplicated against the deepvar/miradeep
diagnostic lists by rid (sec. 6.11).

## 1. Curves and normalisation (reused verbatim from deepvar/miradeep)

Read-only reuse of work/muse_deepvar/results/lightcurves.parquet (250
exposures, 12 nights 2026-10-01..12-07, MJD span T=66.7 d, filters
F087/F106/F129/F158/F184), ensemble_offsets.csv and jitter.csv, exactly as
muse_miradeep/miralib.py load(): per-filter y = flux_corr/median_flux_corr
(filter) - 1 with flux_corr = flux/(1+offset) only for cells with
|offset| >= 0.02 (5 cells, max -5.7%, none excluded);
dy_tot = sqrt(dy^2 + jitter_filt^2), jitter f087 0.01660, f106 0.01632,
f129 0.01466, f158 0.01465, f184 0.01259. Uncorrected yu/dyu retained for
the sec. 6.6 check. No image_flags cut in the primary analysis
(OTHER_BAD_PIXEL lesson). The 195 imaging exposures of the full
445-exposure 1084 index not in this cached set are a stated limitation.

## 2. Sample and tiers (frozen; colour/magnitude only, no variability info)

Universe: the 2,649 searchable deepvar stars (AB17-22 F158, point-like,
isolated, coverage cuts; lc_coverage.csv searchable=True). The template
search (sec. 3-5) is executed on ALL 2,649; the primary (claim-eligible)
sample is Tier 1 below. Passers outside Tier 1 are counted and tabulated
but not claimed as Cepheid candidates.

Colours from deepvar sample.csv master median fluxes (AB = 31.4 -
2.5 log10(flux nJy), all fluxes finite required):
c1 = F087-F158, c2 = F129-F158. Colour-distribution inspection before
freezing (percentiles of c1/c2 only; no variability statistic computed):
c1 median 0.577, 5-95% [-0.12, 0.93]; c2 median 0.070, 5-95% [-0.09, 0.14].

- Tier 1 PRIMARY (claim sample): 0.20 <= c1 <= 0.90 AND 0.00 <= c2 <= 0.20.
  Rationale: classical Cepheids are yellow (F-G) supergiants with
  intermediate colours — bluer than the red tail (very red dwarfs, Mira/
  carbon candidates, reddened galaxies, the miradeep red sample) and
  redder than the blue tail (hot subdwarfs/WDs). The exact searchable
  count is recorded at build time.
- Tier 2 BROAD (counted, not claim-eligible): -0.50 <= c1 <= 1.50, c2
  finite (contains Tier 1).
- Outside Tier 2, and stars with non-finite colours: counted, searched,
  not claim-eligible.
Magnitude tiers (F158 AB from f_f158, reported for Tier 1 and full sample;
all tiers claim-eligible within Tier 1): bright 17.0-19.0, mid 19.0-20.5,
faint 20.5-22.0.

## 3. Template family (frozen; synthetic, defined here, no external data)

Phase u = ((t - t0)/P + phi0) mod 1 with t0 = first sample time of the
star (phase origin irrelevant; phi0 absorbs it). Asymmetric piecewise-
linear "sawtooth" in fractional flux, minimum 0 at u=0, maximum 1 at
u=r (fast rise over fraction r of the cycle), linear decline back to 0
at u=1 (slow decline):

    s(u; r) = u/r              for u < r
            = (1-u)/(1-r)      for u >= r

Family members: rise fractions r in {0.15, 0.30} (two Cepheid-like
asymmetries; r=0.15 strongly skewed, r=0.30 mild). This is a stated
synthetic family inspired by the fast-rise/slow-decline Cepheid shape;
it is not an empirical Cepheid template library and no external
templates are downloaded. Model per (P, r, phi0): y = c + A_ptp * s,
weighted least squares in (c, A_ptp) with dy_tot. A_ptp is the fitted
peak-to-peak fractional amplitude (template range 0..1). phi0 grid:
0.00, 0.05, ..., 0.95 (20 values).

Period grid: P in [1, 50] d via frequencies f = 0.02..1.00 /d, step
df = 1/(10*T), T = 66.7 d (df ~ 0.00150 /d, ~654 frequencies; exact grid
saved to results/freq_grid.npy).

Per star recorded: best (P, r, phi0) maximising
dchi2_tmpl = chi2_const(weighted mean) - chi2_tmpl over the full grid;
A_ptp and sigma_A at that best fit; template_snr = A_ptp/sigma_A;
template_power = dchi2_tmpl/chi2_const; phase_cov = fraction of 10 phase
bins occupied at P_best; sine comparison at the same P_best (sec. 4);
best-at-grid-edge flag; wild (date,filter) cells (median |y| > 0.25,
n >= 3, as deepvar/miradeep).

## 4. Sine-best comparison (frozen)

At each star's template P_best, fit the fundamental-only model
y = c + a*cos(2*pi*t/P) + b*sin(2*pi*t/P) (weighted, dy_tot) and record
dchi2_sine_sameP and the implied LS-equivalent power. Also record, from
the deepvar ls_all.csv (P 0.15-30 d sine search), that star's best sine
power; implied sine dchi2 = power * chi2_const is recorded for
P_best <= 30 d diagnostics only. The frozen screen uses the same-period
comparison (sec. 5); the shape claim "template beats sine" is never made
from power alone.

## 5. Screen pass (frozen; ALL required)

- template_power >= 0.30,
- dchi2_tmpl >= 60,
- A_ptp >= 0.30 (peak-to-peak fractional; for a symmetric wave this is
  the analogue of deepvar's semi-amplitude >= 0.15),
- A_ptp > 0 and template_snr = A_ptp/sigma_A >= 8,
- dchi2_tmpl >= 1.10 * dchi2_sine_sameP (template beats sine at same P),
- phase_cov >= 0.60,
- P_best in [1, 50] d (grid; edge hits flagged, see sec. 6).

Screen passers in Tier 1 are the vetting pool; screen passers in the full
2,649 are counted as the constant-ensemble/control rate by tier.

## 6. Claim-ready vetting (frozen; ALL required)

1. Screen pass (sec. 5) in Tier 1.
2. Per-filter replication at the FIXED combined (P, r, phi0): refit
   (c, A) per filter; at least 2 filters with >= 12 points each have
   A_f >= 0.15 and A_f/sigma_f >= 3. Odd/even-date split (unique dates
   sorted, alternating): both halves refit at the fixed template have
   A >= 0.15 and A/sigma >= 3.
3. Scramble test: 200 within-filter permutations of y (seed 20261213)
   through the IDENTICAL full template search; empirical
   p = (1 + #scrambles with max dchi2_tmpl >= real)/201 < 0.01.
4. Sine-best: dchi2_tmpl >= 1.10 * dchi2_sine_sameP (sec. 5) AND, where
   the deepvar sine best exists (P <= 30 d), dchi2_tmpl exceeds the
   implied deepvar sine dchi2.
5. Flag sensitivity: excluding bit30 (1<<30) and bit0 points, fixed-
   template refit retains >= 50% of A_ptp and A >= 0.20.
6. Ensemble sensitivity: same fixed-template test on uncorrected fluxes
   (yu/dyu) retains >= 50% of A_ptp and A >= 0.20.
7. Wild-cell sensitivity: dropping the single most deviant (date,filter)
   cell (median |y|, n >= 3) retains >= 50% of A_ptp at the fixed template.
8. Aperture consistency: median aper02/psf for bright-phase (s > 0.66 at
   sampled times) vs faint-phase (s < 0.33) points agrees within 25%.
9. Pixel spot-check (trigger: passes 1-8): up to 6 L2 cal exposures (2 near
   template maximum, 2 near minimum, same filter preferred, 1-2 in a
   second filter near maximum), ranged reads, not retained. Pass iff
   aperture (r=4 px) fractional change has the catalogue sign and is
   within 50% of the catalogue change, single point source at the
   position (no neighbour < 1 arcsec accounting for the change), centroid
   bright-vs-faint offset < 0.3 arcsec.
10. Latent test (AGENTS_COMMON 2026-12-12 04:30 form, deepvar numeric
    adaptation): required in full only if a claim rests on a single
    visit set/date. Multi-date claims spanning >= 6 dates are not
    single-visit claims; the numeric predecessor estimate (1.2e-4 x
    predecessor flux, +0.19x again back-2, FAIL if >= 20% of the point
    deviation) is still recorded for the most deviant points if pixel
    work is triggered. Sample stars AB >= 17 by construction, so
    self-latents expected negligible; neighbour latents are the concern.
11. Catalogue/dedupe checks (sec. 7): Skydex match.py for every vet-pool
    star; rid checked against deepvar vet_diagnostics.csv (11 diagnostics)
    and miradeep vet_passers.csv (8 diagnostics) — overlap reported
    per object, never silently dropped. A known-variable match flags the
    object known, not new.

Tentative class wording: "Cepheid-template candidate (apparent template
fit only)" — period, rise fraction, amplitude and colour as measured;
no distance, luminosity, or period-luminosity statement. A periodic
asymmetric fit alone does not establish a classical Cepheid (RR Lyrae,
eclipsing systems with asymmetric out-of-eclipse shape, and aliased
systematics can mimic it); the entry must say so.

## 7. Catalogue checks (frozen)

Skydex via match.py (10" cone, and 60" context) for every screen passer
and every vet diagnostic. SIMBAD/VSX: on-disk bycatch tables first
(work/bulge/ext/vsx_*.tsv, work/lmcvar/ext/vsx.tsv, work/m13/ext/*) with
PFAC coverage (RA 260-268, Dec 71-75) checked before use; TAP cone queries
only after a must-return control succeeds (generic UA, read-only); any
failure recorded as "not checked". Nothing submitted anywhere.

## 8. Controls and injections (frozen)

(a) Constant ensemble: identical screen on all 2,649 real curves; pass
    rate reported by tier (Tier 1 / Tier 2 only / outside / all).
(b) Scrambles: Tier 1 stars x 3 within-filter time scrambles; non-Tier-1
    searchable stars x 1 (seed 20261213); identical full template search
    and screen; pass counts and maxima distributions real-vs-control.
(c) Injections: 100 seeded constant stars (constant-fit chi2/dof < 2 with
    dy_tot, seed 20261213, from the 2,649) x configurations, injected into
    their real times/errors/filters as A_ptp * s(u; r_true) with random
    phi0, on top of their real y: r_true in {0.15, 0.30} (matched) at
    P = 1.7, 3.5, 9, 25, 45 d x A_ptp = 0.20, 0.30, 0.50; plus mismatch
    r_true = 0.22 at the same P x A_ptp. Recovery = frozen screen pass
    (sec. 5, all cuts incl. sine ratio), per r/P/A; period-within-3% and
    correct-r reported separately. Sine injections are NOT part of the
    recovery claim (the template-vs-sine ratio is designed to reject
    them; deepvar already measured sine sensitivity).

## 9. Outputs, limits and draft rule (frozen)

Tables in work/muse_ceph/results/ (sample_tiers, search_all,
scrambles, injections, vet_passers, catalogue_checks.log, summary.txt,
freq_grid.npy); folded-curve figures for every screen passer AND for the
top Tier-1 diagnostics by dchi2_tmpl (viewed) in figs/; screen-plane and
injection-recovery figures. HANDOFF.md kept current.

Limits if 0 claim-ready: 95% upper limit on the fraction of Tier-1 stars
with a template signal of A_ptp >= 0.30 (and separately >= 0.50), computed
as 3.0/(N_Tier1 * eff_min) with eff_min the minimum injection screen
recovery at that amplitude over the tested periods, reported PER RISE
FRACTION with all per-period efficiencies. Headline limit uses the
r=0.15 (strongly skewed) family; the r=0.30 limit is reported alongside
with its own (lower, by construction of the sec. 5 sine-ratio cut)
efficiency. Scoped to searched stars only.

Draft in skydex/muse_ceph/ if >= 1 claim-ready candidate (candidate
entry, per-object folded figures); else a scoped limits entry.
Draft limits: <= 95 files, < 4 MB total, <= 500 KB/file, <= 150 KB/image,
short_description <= 120 chars; staging proven (grep-before-sed planted-
bad-file scratch dry-run, offline validator exit 0, staging script fails
if either limit exceeded). Credit lines (Muse wave rule): discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and
Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on
the public products". No distance/period-luminosity claim. No git/PRs.

## Amendments
- 2026-12-13 (implementation test on SYNTHETIC curves only, before any
  real-data template statistic): the pipeline recovers injected
  r=0.15/P=9 d/A_ptp=0.40 exactly and rejects constant and sine
  injections at the frozen screen. A synthetic r=0.30 injection gives
  template/sine dchi2 ratio 1.06, below the frozen 1.10 cut — i.e. the
  sine-ratio cut by construction rejects most mild-asymmetry (r=0.30)
  signals while passing strongly skewed (r=0.15) ones. No screen
  threshold changed; sec. 9 amended so limits are reported per rise
  fraction with the r=0.15 family as headline (above).
