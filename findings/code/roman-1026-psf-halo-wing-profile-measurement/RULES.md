# RULES - muse_1026halo: PSF halo / bright-star wing radial profile, program 1026 only
Frozen 2026-12-14T16:43Z, BEFORE any 1026 catalogue-row statistic, star
selection count, or L2 pixel profile was measured for this task.
Seen before freezing: AGENTS_COMMON.md; PLAN_BACKGROUND.md; progress-muse.md
tail (wave 41 launch line for 1026halo; 1026 single-exposure audit lines in
sibling muse_1026skyflat / muse_1026hotpixels / muse_1026persistence
handoffs - exposure count only); muse_psfhalo PR1061 method, RULES and
HANDOFF (read-only on kurn); muse_1061halo code and RULES as the current
per-program adaptation template (read-only; its 1061 results are another
program and are not used here); data/index/exposures_1026.csv header/row
count (one quality-OK F146 row, r0102601001001001001_0001 - inventory only,
no star counts, no pixel values, no profiles).
NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (PR1061, roman-commissioning-psf-halo-wing-profile-measurement):
  per-detector L2 wing profiles for programs 1049 (F062/F158) and 1062
  (six filters) only. Program 1026 is not in PR1061. This task applies the
  identical frozen method to the single 1026 exposure only; it does not
  re-measure 1049/1062/1061 and does not edit their numbers.
- Wave-40/41 siblings 1061halo/1007halo/1043halo/ecliptichalo/kephalo/
  lmchalo/m13halo/bulgehalo cover other programs, not 1026.
- muse_1026psfspatial (catalogue shape spatial maps, if present) measures
  no pixel radial wing profile vs radius. Sibling 1026 skyflat/hotpixels/
  persistence/readnoise/cosmic agents measure other quantities on the same
  single exposure; none measures a bright-star wing profile.
- Grep of skydex_repo/findings for a 1026 halo wing entry: none (only
  unrelated ids containing the digits 1026). Offline validator dedup is
  also run at staging.
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt, binding)
1 computing worker on kurn only (NO Mac compute; Mac used only to view
downloaded figure PNGs). Start a worker only while 1-min load <40; wait
while >=40; never start at >=48. nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy/scipy
import and in the shell. Own folders ONLY: code/muse_1026halo/,
work/muse_1026halo/, skydex/muse_1026halo/. No git/PRs/publishing.
Other agents files read-only inputs (PR1061/1061halo code copied into own
folder; never edit others).

## Exposure plan (deterministic; implemented 00_stepzero.py, frozen here)
From data/index/exposures_1026.csv, quality==OK, imaging filters only
(GRISM excluded if ever present: not an imaging filter), sorted by start:
EVERY such exposure (no subsampling, no dropping after pixel results).
Expected from the index inventory: exactly 1 exposure (F146,
r0102601001001001001_0001, 2026-10-23) x 18 detectors = 18 detector
images. Unreadable images are logged, not replaced.
SINGLE-EXPOSURE CONSEQUENCE (frozen statement): with one exposure there
is no second epoch, no odd/even exposure split, no cross-date or
cross-filter reproducibility, and no exposure-to-exposure scatter.
Those controls are NOT FEASIBLE for 1026 and are stated as such in the
entry; they are not replaced by pooling other programs. The feasible
design is a CROSS-SECTIONAL stack: many stars in one exposure, pooled
over 18 detectors, with per-detector stacks resting on at most 2 kept
bright stars each (see selection cap) and therefore reported with n.

## Catalogue rows (from own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf, and margin 1020 <= x,y <= 3068
(4088x4088 detector; full 1000-pix radius stamp fits).
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec.
  Per (exp,det): first by (x_psf,y_psf), max 1 (saturation irrelevant
  beyond the frozen core rule in 03_measure as in PR1061).
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite
  x/y (any mag in the slim fetch, which kept all rows), excluding the
  target row itself. Pixels within 8 pix of a neighbour centre are
  masked. The central target (within 25 pix of centre) is never masked
  as a neighbour.

## Pixel measurement (frozen; identical to PR1061; L2 _cal.asdf via HTTP range reads)
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec.
Bad pixels: non-finite, or DQ bit0 (1, DO_NOT_USE) or bit1 (2, SATURATED) set.
Per-image background: median of good, neighbour-unmasked pixels sampled
every 4th pixel (>8 pix from any catalogue source), subtracted from every
pixel of that detector image before profiling (recorded per image). The
outer annulus is NOT subtracted.
Saturation exclusion (per target, before its profile enters any stack):
any pixel within 18 pix (2 arcsec) of centre with DQ SATURATED bit set
=> excluded (counted and listed). No replacement beyond the max-5 rule.
Stamp: 2001x2001 pix centred on round(x_psf), round(y_psf); pixel radius
r from stamp centre. Radial bin edges (pix):
[0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin and star: masked MEAN (primary), masked MEDIAN (diagnostic),
n_good, and per bin x 4 detector-frame quadrants masked mean (+ rotated
quadrants, see controls). Conversion: mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2),
1 pix = 0.0121 arcsec2. Report also f(r) = SB(r)/F_star (1/arcsec2).
Seed for per-star rotation angles: 20261214, drawn in star order as in
03_measure (template seed, stated here so no post-hoc choice is made).

## Controls (frozen, identical pipeline; control annuli are part of the frozen design)
1. FAINT scaled: faint-star profiles scaled per star by F_ref/F_faint,
   F_ref = median primary psf_flux of same (filt,det) group (pooled filt
   if empty; here the single F146 group). At most 1 faint per detector.
2. OFFSET centres: (+350,-350) pix if inside detector margin and >=60 pix
   from every catalogue source with mag<20; same bins/masks. Expected ~0
   after image background. Bright-minus-offset excess per annulus is a
   headline frozen reporting product (learned in PR1061, frozen here
   before any 1026 pixel result): outer-annulus mean level is common-mode
   unless the excess over offset is positive. Control annuli reported at
   13.2-17.6, 33-44 and 82.5-110 arcsec and all others in tables.
3. ROTATED stacks: quadrant profiles with per-star seeded rotation; radial
   profiles are rotation-invariant and not used as a control. Quadrant RMS
   headline restricted to annuli bins 4-6 (2.2-6.6 arcsec, frozen here).
4. SPLIT HALVES - CROSS-SECTIONAL, NOT EPOCH: odd/even EXPOSURE split is
   NOT FEASIBLE (one exposure) and is reported as not feasible, never as
   a pass. Frozen substitute, labelled star-split everywhere: kept bright
   stars of the pooled F146 group in profile order are assigned parity by
   their order index (even/odd) within that group; median profiles of the
   two halves are compared per annulus (tabulated split_half.csv, required
   >=3 stars per half). This tests whether the cross-sectional stack is
   driven by a subset of stars; it does NOT test epoch-to-epoch
   reproducibility, detector temporal stability, or latent/persistence
   behaviour. Per-detector scatter (18 detectors, n<=2 each) is reported
   with n_stars, not hidden.
5. PLANTED test (before trusting the pipeline): synthetic stamp with known
   radial wing (power-law SB plus constant 12-27 arcsec ring, masked corner)
   through the identical profile function; recovered bin means must match
   injected within 5% for bins with injected SB > 0.

## Stacks and reporting (frozen)
Per (filt,det): median across stars of per-star bin MEAN (background-subtracted),
n_stars, MAD; also pooled per filt (here: pooled F146 over 18 detectors is
the headline cross-sectional stack). Converted to mu_AB(r) and f(r).
Headline: mu_AB and f(r) at 4.4-6.6, 13.2-17.6, 33-44, 82.5-110 arcsec for
the pooled F146 group and detector range (min/median/max) at those radii;
F146 is the only filter and therefore the frozen showcase for the
per-detector figure (chosen now, before data). Wing-limit radii:
excess-over-offset mu crossings of 26/27/28 searched only in bins <=6.6 arcsec
(log-radius interpolation), as in PR1061. No source candidate is claimed;
calibration measurement only. Saturation/flag costs: counts tested,
excluded-saturated, kept, per group.
Epoch statement (mandatory in entry): temporal reproducibility is
unmeasured and unmeasurable from one exposure; the smallest
epoch-to-epoch variation that would have been detectable is unbounded
by this dataset. Cross-sectional (star-to-star, detector-to-detector)
scatter is the only scatter available.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png (mu/f vs r, F146 pooled, bright vs scaled faint,
mean/median/offset overlays), fig_profile_detector.png (per-detector mu
F146 + detector scatter), fig_stamps.png (example stamps, annuli marked),
fig_controls.png (offset stack, quadrant anisotropy aligned vs rotated).
Images <=150 KB each.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
Entry id: roman-1026-psf-halo-wing-profile-measurement, claim_type measurement,
viewer figure, images.figure = fig_profile_filter.png, claim:/reproduce:
complete naming every staged file. Stage <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image; staging script must FAIL if either limit is
exceeded and must run leftover-path test as if-grep-then-exit (not ! under
set -e), proved by a planted bad file in a scratch dry run. Offline validator
(scripts/check_finding.py --offline on scratch stage) exit 0 recorded.
No git/PR by this agent. No latent-image source claim is made (no source
claimed); predecessor-exposure pairing inside 1026 is impossible (one
exposure) and latents from other programs on these detectors are a stated
limit, never a pass. Short description <=120 chars.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment 2026-12-14 (code mechanics fix, after 03_measure counts seen, before any profile stack)
03_measure v1 appended stars_measured.csv per image. Bright rows for kept
stars carried an extra offset_ok column that unkept rows lacked; because
the first detector processed (wfi01) kept zero bright stars, the file
header was written without that column and later kept rows had 15 fields
against a 14-field header, so 04_summary failed with a ParserError before
any stack was computed. Fix: initialise offset_ok=False in every bright
srow dict (one-line mechanics change, no selection/estimator/threshold
change). The v1 measurement outputs (profiles_long.csv,
stars_measured.csv, measure_done.txt, example stamps) were deleted and
03_measure is rerun from scratch under the gated launcher; step-zero,
selection and planted outputs are unchanged. Seen at amendment time:
per-detector kept counts in the 03 log only (saturation-heavy sample);
no profile values, stacks or annulus results had been computed.

## Amendment 2026-12-14 (figure and entry-wording fixes after viewing figures; no numbers changed)
Figures were viewed individually. fig_profile_filter and fig_controls were
accepted as-is. Two mechanics fixes: 05d now plots per-detector points as
markers only (no lines joining sparse single-star detector stacks across
detectors with no stack) and without wide x-jitter; 05c uses a single-panel
layout for the one saved example stamp instead of a 1-of-4 grid. Entry
wording fixes in 06_make_entry (per-filter -> 1026 F146 pooled captions,
star-split labelling in the reproduce list, kept-star/detector counts in
the Evidence paragraph, detectors-with-no-stack statement, removal of a
"where the wing is detected" clause for annuli whose pooled mean is
non-positive). No measurement, selection, stack or threshold changed;
05c/05d/06 were rerun gated and the regenerated figures re-viewed.

## Amendment 2026-12-14 (entry-generator YAML mechanics fix, at offline validation)
The first offline validator run failed on invalid YAML frontmatter: the
viewer_data points list written by 06_make_entry carried a trailing comma
after each flow-sequence point, which block YAML rejects. Fix: join points
without commas (06_make_entry one-line change). No numbers, selection or
thresholds changed; entry regenerated gated, restaged clean, validator rerun.
