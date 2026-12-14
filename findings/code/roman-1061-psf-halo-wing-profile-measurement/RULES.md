# RULES - muse_1061halo: PSF halo / bright-star wing radial profile, program 1061 only
Frozen 2026-12-14, BEFORE any 1061 catalogue-row statistic or L2 pixel profile
was measured for this task.
Seen before freezing: AGENTS_COMMON.md; PLAN_BACKGROUND.md; progress-muse.md
tail (wave 40 launch line for 1061halo); muse_psfhalo PR1061 method, RULES,
HANDOFF and entry (read-only on kurn); muse_1061psfspatial HANDOFF (FWHM/
ellipticity spatial maps, 1061 imaging inventory counts only); exposure-index
inventory for 1061 (filter/exptime counts and the deterministic plan list
below; no star counts, no pixel values, no profiles).
NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (PR1061, roman-commissioning-psf-halo-wing-profile-measurement):
  per-detector L2 wing profiles for programs 1049 (F062/F158) and 1062
  (F062/F087/F106/F129/F158/F184) only. Program 1061 is not in PR1061.
  This task applies the identical frozen method to 1061 only; it does not
  re-measure 1049/1062 and does not edit their numbers.
- muse_1061psfspatial (roman-1061-psf-spatial-variation-measurement):
  L4 catalogue shape (FWHM/ellipticity) spatial maps for 1061. No pixel
  radial wing profile vs radius, no surface-brightness wing. Distinct.
- No code/muse_1061halo, work/muse_1061halo or skydex/muse_1061halo folder
  existed at launch (verified 2026-12-14); wave-40 siblings 1007halo/
  1043halo/ecliptichalo cover other programs, not 1061.
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt, binding)
1 computing worker on kurn only (no Mac compute). Start a worker only while
1-min load <40; wait while >=40; never start at >=48. nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy/scipy import
and in the shell. Own folders ONLY: code/muse_1061halo/, work/muse_1061halo/,
skydex/muse_1061halo/. No git/PRs/publishing/submissions. Other agents files
read-only inputs (copy PR1061 code logic into own folder; never edit others).

## Exposure plan (deterministic; implemented 00_stepzero.py, frozen here)
From data/index/exposures_1061.csv, quality==OK, imaging filters only
(GRISM excluded: not an imaging filter, no L4 imaging catalogue), sorted by
start, every 6th exposure (indices 0,6,12,18), first 4 per filter:
F062 (36 imaging exposures) -> 4; F106/F146/F158/F213 (18 each) -> 3 each.
Total 16 exposures x 18 detectors = 288 detector images. No exposure is
dropped after seeing pixel results; unreadable images are logged.

## Catalogue rows (from own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf, and margin 1020 <= x,y <= 3068
(4088x4088 detector; full 1000-pix radius stamp fits).
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec.
  Per (exp,det): first by (x_psf,y_psf), max 1 (saturation irrelevant).
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite
  x/y (any mag in the slim fetch, which kept all rows), excluding the
  target row itself. Pixels within 8 pix of a neighbour centre are
  masked. The central target (within 25 pix of centre) is never masked
  as a neighbour.

## Pixel measurement (frozen; identical to PR1061; L2 _cal.asdf via HTTP range reads)
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec.
Bad pixels: non-finite, or DQ bit0 (1, DO_NOT_USE) or bit1 (2, SATURATED) set.
Per-image background: median of good, neighbour-unmasked pixels sampled
every 4th pixel, subtracted from every pixel of that detector image before
profiling (recorded per image). The outer annulus is NOT subtracted.
Saturation exclusion (per target, before its profile enters any stack):
any pixel within 18 pix (2 arcsec) of centre with DQ SATURATED bit set
=> excluded (counted and listed). No replacement beyond the max-5 rule.
Stamp: 2001x2001 pix centred on round(x_psf), round(y_psf); pixel radius
r from stamp centre. Radial bin edges (pix):
[0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin and star: masked MEAN (primary), masked MEDIAN (diagnostic),
n_good, and per bin x 4 detector-frame quadrants masked mean.
Conversion: mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix = 0.0121 arcsec2.
Report also f(r) = SB(r)/F_star (1/arcsec2).
Seed for per-star rotation angles: 20261214, drawn in star order.

## Controls (frozen, identical pipeline; control annuli are part of the frozen design)
1. FAINT scaled: faint-star profiles scaled per star by F_ref/F_faint,
   F_ref = median primary psf_flux of same (filt,det) group (pooled filt if empty).
2. OFFSET centres: (+350,-350) pix if inside detector margin and >=60 pix
   from every catalogue source with mag<20; same bins/masks. Expected ~0
   after image background. Bright-minus-offset excess per annulus is a
   headline frozen reporting product (learned in PR1061, frozen here before
   any 1061 pixel result): outer-annulus mean level is common-mode unless
   the excess over offset is positive.
3. ROTATED stacks: quadrant profiles with per-star seeded rotation; radial
   profiles are rotation-invariant and not used as a control. Quadrant RMS
   headline restricted to annuli bins 4-6 (2.2-6.6 arcsec, frozen here).
4. PER-DETECTOR / split halves: odd/even exposure split per (filt,det)
   group via pooled parity; detector-to-detector scatter reported, not hidden.
5. PLANTED test (before trusting the pipeline): synthetic stamp with known
   radial wing (power-law SB plus constant 12-27 arcsec ring, masked corner)
   through the identical profile function; recovered bin means must match
   injected within 5% for bins with injected SB > 0.

## Stacks and reporting (frozen)
Per (filt,det): median across stars of per-star bin MEAN (background-subtracted),
n_stars, MAD; also pooled per filt. Converted to mu_AB(r) and f(r).
Headline: mu_AB and f(r) at 4.4-6.6, 13.2-17.6, 33-44, 82.5-110 arcsec per
filter (pooled detectors) and detector range (min/median/max) at those radii;
F158 is the frozen showcase filter for the per-detector figure (chosen now,
before data). Wing-limit radii: excess-over-offset mu crossings of 26/27/28
searched only in bins <=6.6 arcsec (log-radius interpolation), as in PR1061.
No source candidate is claimed; calibration measurement only.
Saturation/flag costs: counts tested, excluded-saturated, kept, per group.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png (mu/f vs r per filt, bright vs scaled faint),
fig_profile_detector.png (per-detector mu, F158 showcase + detector scatter),
fig_stamps.png (example stamps, annuli marked, one per filt), fig_controls.png
(offset stack, quadrant anisotropy aligned vs rotated). Images <=150 KB.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
Entry id: roman-1061-psf-halo-wing-profile-measurement, claim_type measurement,
viewer figure, images.figure = fig_profile_filter.png, claim:/reproduce:
complete naming every staged file. Stage <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image; staging script must FAIL if either limit is
exceeded and must run leftover-path test as if-grep-then-exit (not ! under
set -e), proved by a planted bad file in a scratch dry run. Offline validator
(scripts/check_finding.py --offline on scratch stage) exit 0 recorded.
No git/PR by this agent (gate batches measurements).

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment 2026-12-14 (reporting, after 04_summary/04b output and figure viewing; no new pixels)
04b showed saturation dominates the blue groups (F062 kept 7/129 tested, F146 kept 1/202;
F106 48, F158 52, F213 95 kept) and the offset stack at 13-110 arcsec is itself non-zero
at the nJy/pix level in this crowded field. Reporting therefore: (a) drops "expect zero"
from the controls figure label, (b) states the offset-stack range at the control annuli
and the F062/F146 single-sample caveat in the Measured paragraph, (c) removes a dangling
reference to linearity checks. No exposure, selection, estimator, annulus or gate is
changed; 06_make_entry.py was patched and rerun only.

## Amendment 2026-12-14 (validator mechanics, after first offline validation; no numbers changed)
The offline validator run with SKYDEX_REPO_ROOT pointed at the scratch stage (so the
finding is recognised as a finding) hard-failed on invalid YAML: trailing commas after
viewer_data flow points. 06_make_entry.py points join fixed (commas removed) and the
entry regenerated/restaged. No measurement, table value or figure changed.
