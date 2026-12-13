# RULES - muse_psfhalo: PSF halo / bright-star wing radial profile
Frozen 2026-12-13, BEFORE any L2 pixel profile was measured for this task.
Seen before freezing: AGENTS_COMMON.md; progress-muse.md (waves 1-14);
step-zero catalogue inventory only (00_stepzero.py, work/muse_psfhalo/
stepzero_counts.json: counts of catalogue rows by mag/margin per
prog/filter/detector for the exposure plan below; no pixel values, no
profiles, no star-wing statistics were examined).
NOVELTY GATE FIRST (checked 2026-12-13 before freezing):
- muse_psfshape (skydex/muse_psfshape, PR922): catalogue-column
  ellipticity census (17.5-21.0 mag, L4 shape columns). No pixel radial
  profile, no surface-brightness wing vs radius. Distinct.
- muse_ghostcensus (PR909): smooth halo in L3 sky-cell COADDS
  (1049/1062/1084, 21 stars AB<17, radii 3-60 arcsec, pooled per
  program+filter, explicitly no detector separation possible).
  This task is NOT a repeat: it measures single-exposure L2 detector
  images, per filter AND per detector (WFI01-18), normalised per star,
  radii 0-110 arcsec, with faint-star-scaled and offset/rotated
  controls. Pooled L3 numbers are compared only read-only for sanity.
- No other code/muse_psfhalo folder existed at launch; grep of skydex
  entries for a per-detector L2 wing profile found none.
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt, stricter than AGENTS_COMMON ceiling)
1 computing worker. Start a worker only while 1-min load <27; never
start at >=32. nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1
set in os.environ before numpy/scipy import and in the shell. Own
folders ONLY: code/muse_psfhalo/, work/muse_psfhalo/, skydex/muse_psfhalo/.
No git/PRs/publishing/submissions. Other agents files read-only inputs
(copy calio.py logic into own folder; never edit others).

## Exposure plan (deterministic; implemented 00_stepzero.py, frozen here)
From data/index/exposures_<prog>.csv, quality==OK, sorted by start:
- 1049 F062 and F158: every 6th exposure (indices 0,6,12,18), 4 per filter.
- 1062 matched first tile (target within 0.1 deg of earliest exposure
  target, as in muse_psfshape tile rule): first exposure per filter for
  F062,F087,F106,F129,F158,F184, 1 per filter.
Total 14 exposures x 18 detectors = 252 detector images. No exposure is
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

## Pixel measurement (frozen; L2 _cal.asdf via HTTP range reads)
Copy the range-read calio logic into this folder (read data+dq only).
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec.
Bad pixels: non-finite, or DQ bit0 (1, DO_NOT_USE) or bit1 (2,
SATURATED) set. Per-image background: median of good, neighbour-unmasked
pixels sampled every 4th pixel, subtracted from every pixel of that
detector image before profiling (recorded per image). The outer
annulus is NOT subtracted (it is a reported diagnostic).
Saturation exclusion (per target, before its profile enters any stack):
any pixel within 18 pix (2 arcsec) of centre with DQ SATURATED bit set
=> excluded (counted and listed). No replacement beyond the max-5 rule.
Stamp: 2001x2001 pix centred on round(x_psf), round(y_psf); pixel radius
r from stamp centre. Radial bin edges (pix):
[0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin and star: masked MEAN (primary; the azimuthal average), masked
MEDIAN (diagnostic), n_good, n_masked_frac. Also per bin x 4 detector-
frame quadrants (sign dx, sign dy): masked mean + counts.
Conversion: mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), with
1 pix = 0.0121 arcsec2, so nJy/arcsec2 = (nJy/pix)/0.0121. Report also
the fractional profile f(r) = SB(r) / F_star where F_star is the star
psf_flux (nJy) and SB in nJy/arcsec2 (units 1/arcsec2).

## Controls (frozen, identical pipeline)
1. FAINT scaled: faint-star profiles scaled per star by
   F_ref/F_faint, F_ref = median primary psf_flux of the same
   (prog,filt,det) group (pooled prog+filt if a det group is empty).
   Compare scaled faint stack vs bright stack per bin/group.
2. OFFSET centres: for each primary star, centre shifted (+350,-350) pix
   if inside the detector with 1020 margin and >=60 pix from every
   catalogue source with mag<20; same bins/masks (no neighbour mask
   centre exemption). Expected excess ~0 after image background.
3. ROTATED stacks: quadrant profiles recomputed with pixel angles
   rotated by a per-star fixed seeded angle (seed 20261213, drawn in
   star order): sector anisotropy in the aligned detector frame vs the
   rotated frame. Radial (azimuthally averaged) profiles are
   rotation-invariant by construction and are not used as a control.
4. PER-DETECTOR splits: odd/even exposure split within each
   (prog,filt,det) group; detector-to-detector scatter reported, not
   hidden. Half-sample difference in the outer bins is the reproducibility number.
5. PLANTED test (before trusting the pipeline): a synthetic stamp with a
   known radial wing (power-law SB plus a constant 12-27 arcsec ring)
   is pushed through the identical profile function; recovered bin
   means must match the injected bin means within 5% for bins with
   injected SB > 0 (reported per bin). This validates binning, masks,
   background and unit conversion arithmetic; it is not a sensitivity claim.

## Stacks and reporting (frozen)
Per (prog,filt,det): median across stars of per-star bin MEAN excess
(nJy/pix, background-subtracted), n_stars, MAD scatter; also pooled per
(prog,filt) and per filter. Converted to mu_AB(r) and f(r) as above.
Headline numbers: mu_AB and f(r) at r = 4.4-6.6, 13.2-17.6, 33-44 and
82.5-110 arcsec per filter (pooled detectors) and the detector range
(min/median/max over detectors) at those radii for 1049 F062/F158 and
1062 F158 (groups with most exposures). Wing-limit statement: for a
faint source of flux F_faint at radius r from a bright star of flux
F_star, the wing surface brightness in an aperture of radius a is
quoted as an equivalent magnitude mu_wing(r) and the radius at which
mu_wing(r) equals mu = 26, 27, 28 mag/arcsec2 (linear interpolation in
log r-g r between bins, stated where extrapolated). No source candidate
is claimed; this is a calibration measurement.
Saturation/flag costs: counts tested, excluded-saturated, kept, per group.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png (mu and f vs r per prog/filt, bright vs scaled faint),
fig_profile_detector.png (per-detector mu at selected radii / detector panels),
fig_stamps.png (example bright-star stamps, log stretch, annuli marked,
one per prog+filt where available), fig_controls.png (offset stack ~0,
quadrant anisotropy aligned vs rotated). Images <=150 KB each.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry under skydex/muse_psfhalo/<id>/ with claim:/reproduce: complete,
images.figure (profile figures). Stage <=95 files, <4 MB total,
<=150 KB per image; staging script must FAIL if either limit is exceeded
and must run the leftover-path test as an if-grep-then-exit (not under
set -e with !), proved by a planted bad file in a scratch dry run.
Offline validator (scripts/check_finding.py --offline on the scratch
stage) exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment 2026-12-13 (pre-measurement bugfix, before any real pixel profile)
profilelib.grids() argsort was over the 2-D bin array (per-row), making the
median column NaN in the planted test while means were exact. Fixed to a
flattened argsort before any L2 profile was measured; planted test rerun
passes (mean recovery max frac err 1.1e-08, medians finite). No rule change.

## Amendment 2026-12-13 (reporting, after 04_summary output was seen; no new pixels)
04_summary showed: (a) 1062 F062 kept 0 bright stars (all 25 tested saturated);
1062 groups keep only 3-22 stars (307 s exposures) vs 83/133 in 1049 (60 s);
(b) the bright MEAN profile at 33-110 arcsec (about +0.2 to +0.6 nJy/pix) is
matched by the offset-centre control, and the bright MEDIAN profile is at or
below zero beyond about 7 arcsec, so the outer mean level is a common-mode
residual (uncatalogued-source mean), not a smooth wing detection;
(c) quadrant RMS over all bins>=4 is noise-dominated at large radius.
Reporting therefore adds (script 04b_excess.py, identical inputs):
bright-minus-offset excess per bin, quadrant RMS restricted to bins 4-6
(2.2-6.6 arcsec, where the wing is detected), and wing-crossing radii
searched only in bins<=6. No pixel measurement, selection or estimator
for the primary profile is changed.

# Amendment 2026-12-13 (code fix in 04_summary, before figures/entry)
Two bugs in the summary text/loop (itertuples unpack; unquoted dict keys in
the text lines) were fixed and the summary rerun; stacks were recomputed
identically. Seen at that point: counts only, no profile values beyond (b).
