# RULES - muse_1007halo: PSF halo wing profile measurement, program 1007 only

Frozen 2026-12-14, BEFORE any program-1007 L2 pixel profile was measured
for this task, and before any catalogue star count for the plan exposures
below (00_stepzero.py runs after this freeze; it reports counts only).
Seen before freezing: AGENTS_COMMON.md; PLAN_BACKGROUND.md; progress-muse.md
tail (wave-40 launch line for muse_1007halo and the disjoint wave-40 halo
siblings); muse_psfhalo RULES/HANDOFF/entry (PR1061 method, programs
1049/1062); muse_1061halo RULES (wave-40 sibling template, program 1061,
read-only); muse_1007skyflat RULES (frozen 1007 subsample precedent:
visit indices 0/5/11/16, repeats 2 and 3) and the metadata-only inventory
it used (work/muse_1007persistence/exposures_1007_full.csv: 544 exposures,
8 filters x 17 visits x 4 repeats, single night 2026-11-14/15, all quality
OK); exposure-inventory counts only for 1007. No 1007 pixel value, profile
or star-wing statistic was examined before freezing.
NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (PR1061, roman-commissioning-psf-halo-wing-profile-measurement):
  per-detector L2 wing profiles for programs 1049 (F062/F158) and 1062
  (F062/F087/F106/F129/F158/F184) only. Program 1007 is not in PR1061.
  This task applies the identical frozen method to 1007 only; it does not
  re-measure 1049/1062 and does not edit their numbers.
- muse_1007psfspatial: L4 catalogue PSF shape (FWHM/ellipticity) maps for
  1007. No pixel radial wing profile vs radius, no surface-brightness wing.
  Distinct.
- Skydex program-1007 match (code/skydex/match.py --program 1007, index
  commit 6811e07d) returns only a Trapezium search and a Kepler-transit
  entry; no 1007 PSF-halo/wing radial profile entry. Wave-40 siblings
  1061halo/1043halo/ecliptichalo cover other programs, not 1007.
- No code/muse_1007halo, work/muse_1007halo or skydex/muse_1007halo folder
  existed at launch (verified 2026-12-14).
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt, binding)
1 computing worker on kurn only (no Mac compute; figures may be copied to
the operator machine for viewing only). Start a worker only while
1-min load <40; wait while >=40; never start at >=48. nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy/scipy
import and in the shell (gated_run.py). Own folders ONLY:
code/muse_1007halo/, work/muse_1007halo/, skydex/muse_1007halo/. No
git/PRs/publishing/submissions. Other agents' files are read-only inputs
(copy PR1061 code logic into own folder; never edit others).

## Exposure plan / frozen subsample (deterministic; 00_stepzero.py, frozen here)
Program 1007 only, from the metadata-only inventory
work/muse_1007persistence/exposures_1007_full.csv (read-only input; if it
is absent on a rerun machine the step-zero fails loudly and is not silently
rebuilt from pixels), quality == OK. Imaging filters (8):
F062, F087, F106, F129, F146, F158, F184, F213. Per filter, visits in
chronological order (17 visits); selected visit indices [0, 5, 11, 16]
(= unique(round(linspace(0,16,4))), the same visit selection frozen by
muse_1007skyflat); repeat 2 only (the second exposure of the visit).
Total 32 exposures x 18 detectors = 576 detector images. This is a subset
of the muse_1007skyflat frozen sample (which also used repeat 3).
No exposure is dropped after seeing pixel results; unreadable images are
logged. The plan is a within-night subsample of a single-night program
(2026-11-14/15) and makes no cross-epoch claim.

## Catalogue rows (from own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf, and margin 1020 <= x,y <= 3068
(4088x4088 detector; full 1000-pix radius stamp fits). Slim columns:
x_psf, y_psf, psf_flux, psf_flux_err, nn_distance, is_extended, sharpness.
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec.
  Per (exp,det): first by (x_psf,y_psf), max 1 (saturation irrelevant).
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite
  x/y in the slim fetch, excluding the target row itself. Pixels within
  8 pix of a neighbour centre are masked (central target never masked).

## Pixel measurement (frozen; identical estimator to PR1061; L2 _cal.asdf via HTTP range reads)
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec.
Bad pixels: non-finite, or DQ bit0 (1, DO_NOT_USE) or bit1 (2, SATURATED) set.
Per-image background: median of good, neighbour-unmasked pixels sampled
every 4th pixel, subtracted from every pixel of that detector image before
profiling (recorded per image). The outer annulus is NOT subtracted.
Saturation exclusion (per target, before its profile enters any stack):
any pixel within 18 pix (2 arcsec) of centre with DQ SATURATED bit set
=> excluded (counted and listed). No replacement beyond the max-5 rule.
Stamp: 2001x2001 pix centred on round(x_psf), round(y_psf). Radial bin
edges (pix): [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin and star: masked MEAN (primary), masked MEDIAN (diagnostic),
n_good, and per bin x 4 detector-frame quadrants masked mean.
Conversion: mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix = 0.0121
arcsec2. Fractional profile f(r) = SB(r)/F_star (1/arcsec2) is also reported.
Per-star rotation seed: 20261214, drawn in star order.

## Controls (frozen, identical pipeline; frozen here before any 1007 pixel result)
1. FAINT scaled: faint-star profiles scaled per star by F_ref/F_faint,
   F_ref = median primary psf_flux of the same (filt,det) group (pooled
   filt if a det group is empty). Compared per bin/group.
2. OFFSET centres: (+350,-350) pix if inside the 1020 margin and >=60 pix
   from every catalogue source with mag<20; same bins/masks. Expected ~0
   after image background. Bright-minus-offset excess per annulus is a
   headline frozen reporting product (learned in PR1061, frozen here
   before any 1007 pixel result): an outer-annulus mean level is
   common-mode unless the excess over offset is positive.
3. ROTATED quadrants: quadrant profiles with per-star seeded rotation;
   radial (azimuthally averaged) profiles are rotation-invariant and are
   not used as a control. Quadrant RMS headline restricted to annuli
   bins 4-6 (2.2-6.6 arcsec), frozen here.
4. SPLITS: odd/even exposure split within each (filt,det) group via pooled
   (filt) parity; detector-to-detector scatter reported, not hidden.
5. PLANTED test (before trusting the pipeline): synthetic stamp with a
   known radial wing (power-law SB plus a constant 12-27 arcsec ring,
   masked corner) through the identical profile function; recovered bin
   means must match injected within 5% for bins with injected SB > 0,
   reported per bin in planted_proof.csv. Validates arithmetic, not
   sensitivity.

## Stacks and reporting (frozen)
Per (filt,det): median across stars of per-star bin MEAN (nJy/pix,
background-subtracted), n_stars, MAD scatter; also pooled per filt,
pooled median-profile stack, offset and scaled-faint stacks (pooled and
per det). Converted to mu_AB(r) and f(r). Headline: mu_AB and f(r) at
4.4-6.6, 13.2-17.6, 33-44 and 82.5-110 arcsec per filter (pooled
detectors) and detector range (min/median/max) at those radii for every
filter; F158 is the frozen showcase filter for the per-detector figure
(chosen now, before data, as the PR1061 comparison filter). Wing-limit
radii: excess-over-offset mu crossings of 26/27/28 searched only in bins
<=6.6 arcsec (log-radius interpolation), as in PR1061. No source candidate
is claimed; this is a calibration measurement. Saturation/flag costs:
counts tested, excluded-saturated, kept, per group and per filter.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png (mu/f vs r per filter, bright mean/median vs offset
and scaled faint), fig_profile_detector.png (per-detector mu, F158
showcase + detector scatter), fig_stamps.png (example stamps, annuli
marked, one per filter), fig_controls.png (offset stacks, quadrant
anisotropy aligned vs rotated). Images <=150 KB each. Viewed from copies;
all compute stays on kurn.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry id: roman-1007-psf-halo-wing-profile-measurement, claim_type
measurement, viewer figure, images.figure = fig_profile_filter.png,
claim:/reproduce: complete (reproduce.files naming every staged file,
path+label). Stage <=95 files, <4 MB total, <=500 KB per file,
<=150 KB per image; staging script must FAIL if either limit is exceeded
and must run the leftover-path test as if-grep-then-exit (not under
set -e with !), proved by a planted bad file in a scratch dry run.
Offline validator (scripts/check_finding.py --offline on the scratch
stage) exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment A1 - 2026-12-14 (mechanics only, after the chain ran; no estimator, selection or threshold change)
Seen when made: the viewed fig_stamps.png was 169,666 B (over the 150 KB
image limit) and the offline validator hard-failed on the entry YAML
(points list items comma-separated). Fixes, both in figure/entry
generation only, no pixel data or tables recomputed for profiles:
(1) 05c_figstamps.py regenerated at dpi 68 with 64-colour quantization
(98,475 B, viewed again, legible); (2) 06_make_entry.py points join
changed from comma-newline to newline only, entry regenerated, tables
byte-identical from the same pipeline outputs. Restaged and revalidated
after the fix (offline validator exit 0, all CLEAR).
