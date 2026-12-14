# RULES - muse_kephalo: Kepler tile 1087 PSF halo wing profile to large radius
Frozen 2026-12-14 (kurn), BEFORE any 1087 L2 pixel profile, star-wing
statistic or stack for this task was measured.
Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md on kurn;
progress-muse.md tail; muse_psfhalo RULES/HANDOFF/entry/method on kurn
(PR1061 per brief: deep fields 1049 F062/F158 + 1062 six filters, 14
exposures x 18 detectors = 252 L2 detector images, radial bins to
1000 pix = 110 arcsec, bright AB16-18.5 unsaturated stars, faint-scaled
and offset controls, planted synthetic-wing test); muse_halogiants
entry on kurn (catalogue colour-box search for halo giant candidates
in 1049/1062/1084 - a source-selection observable, not a PSF profile);
the 1087 inventory only (work/muse_kepskyflat/inventory1087.csv:
988 exposures, all F146, exptime 28.46223 s, epoch A 354 exposures
2026-10-09/10 (r0108701), epoch B 634 exposures 2026-11-03
(r0108702); no pixel values, no profiles, no star-wing statistics).

NOVELTY GATE / STOP CONDITION (checked 2026-12-14 before freezing):
- Stop-and-report if a Kepler halo product exists: it does not.
  code/muse_kephalo was absent before this task; no code/muse_*halo*
  folder measures a 1087 radial wing (muse_psfhalo = 1049/1062;
  muse_bulgehalo = bulge field of its own scope, no skydex entry
  folder content found; muse_halogiants = giant-star candidates,
  1049/1062/1084 catalogue colours, not PSF wings).
- muse_keplerpsfspatial (1087 F146) measures core FWHM/ellipticity
  spatial variation from L4 shape columns - no surface-brightness
  wing vs radius, no annuli to large radius. Distinct.
- Skydex-index/tree grep for halo-wing products returns muse_psfhalo
  (deep fields only) and entries quoting it; no 1087 halo-wing
  profile. STOP condition not met; proceed.

DEDUP (frozen statement of scope):
- psfhalo PR1061: deep fields 1049/1062, 252 L2 images to 110 arcsec.
- halogiants: giants subset (catalogue candidates in deep fields).
- THIS: Kepler tile program 1087, F146 only (the only filter in the
  tile), bright isolated stars, frozen subsample (below) chosen
  before any statistic, per-detector (and per-epoch) splits, control
  annuli from offset centres, planted PSF-wing recovery. No pooled
  headline with PR1061 is claimed; PR1061 numbers may be quoted
  read-only for comparison, labelled as measured elsewhere.

## Resource gate (task prompt)
1 computing worker. Start a worker only while 1-min load <40; never
start at >=48 (wait while >=40). nice -n 19 ionice -c3; OMP/OPENBLAS/
MKL/NUMEXPR threads=1 in os.environ before numpy/scipy import and in
the shell. Own folders ONLY: code/muse_kephalo/, work/muse_kephalo/,
skydex/muse_kephalo/. No git/PRs/publishing/submissions. Other
agents' files read-only inputs (copy calio/profilelib/gated-launcher
logic into own folder; never edit others). No Mac compute: all
measurement runs on kurn.

## Exposure subsample (frozen before statistics)
Source inventory (read-only): work/muse_kepskyflat/inventory1087.csv
(988 rows; built from wcs headers by that agent; reused, not rebuilt).
Sort by start within epoch. Epoch A = exp prefix r0108701 (354),
epoch B = r0108702 (634). Take 7 exposures per epoch at sorted
indices floor(i*n/7), i=0..6 (evenly spaced, first exposure of each
epoch included). Total 14 exposures x 18 detectors = 252 detector
images (mirrors the PR1061 image count). Exposure IDs are written by
00_stepzero.py from this rule before any L4/L2 pixel use beyond
catalogue counts in step-zero. No exposure is dropped after seeing
pixel results; unreadable images are logged and counted.

## Catalogue rows (own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf, margin 1020 <= x,y <= 3068
(4088x4088 detector; full 1000-pix radius stamp fits).
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec.
  Per (exp,det): first by (x_psf,y_psf), max 1 (saturation check
  still applied in measurement, as in PR1061).
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite
  x/y in the slim fetch (all rows kept), excluding the target row.
  Pixels within 8 pix of a neighbour centre are masked. The central
  target (within 25 pix of centre) is never masked as a neighbour.

## Pixel measurement (frozen; identical estimator to PR1061)
Copy range-read calio logic into this folder (data+dq only).
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec.
Bad pixels: non-finite, or DQ bit0 (1, DO_NOT_USE) or bit1 (2,
SATURATED) set. Per-image background: median of good, neighbour-
unmasked pixels sampled every 4th pixel (>8 pix from any catalogue
source), subtracted from every pixel of that detector image before
profiling (recorded per image).
Saturation exclusion (per target, before its profile enters any
stack): any pixel within 18 pix (2 arcsec) of centre with DQ
SATURATED bit set => excluded (counted and listed). No replacement
beyond the max-5 rule.
Stamp: 2001x2001 pix centred on round(x_psf), round(y_psf); pixel
radius r from stamp centre. Radial bin edges (pix):
[0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin and star: masked MEAN (primary; the azimuthal average),
masked MEDIAN (diagnostic), n_good, n_masked_frac implicitly via
n_good, and per bin x 4 detector-frame quadrants (sign dx, sign dy):
masked mean + counts, plus rotated-quadrant means (per-star seeded
angle, seed 20261214, drawn in star order as measured).
Conversion: mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix =
0.0121 arcsec2, so nJy/arcsec2 = (nJy/pix)/0.0121. Fractional
profile f(r) = SB(r)/F_star (per arcsec2, F_star = star psf_flux nJy).

## Controls (frozen, identical pipeline)
1. FAINT scaled: faint-star profiles scaled per star by
   F_ref/F_faint, F_ref = median primary psf_flux of the same
   (filt,det) group (pooled-filt = F146 if a det group is empty;
   here filt is always F146, so pooled = all-detector median).
   Compare scaled faint stack vs bright stack per bin/group.
2. OFFSET centres / control annuli: for each kept primary star,
   centre shifted (+350,-350) pix if inside the detector with 1020
   margin and >=60 pix from every catalogue source with mag<20;
   same bins/masks (no neighbour centre exemption). The offset
   profiles are the control annuli at identical radii; the
   bright-minus-offset excess per bin is a frozen headline table
   (pre-frozen here, not a post-hoc amendment as in PR1061).
3. ROTATED quadrants: as above; radial profiles are rotation-
   invariant by construction and are not used as a control.
4. SPLITS: (a) per-detector splits (18 detectors, F146) - headline;
   (b) epoch split A (first 7 sampled exposures) vs B (last 7) -
   detector-frame reproducibility across the 25-day gap, reported
   per detector and pooled; (c) odd/even exposure split within the
   pooled stack (PR1061 split_half analogue). Detector-to-detector
   and split scatter reported, not hidden.
5. PLANTED tests (before trusting the pipeline):
   (a) Synthetic stamp (PR1061 recipe): known power-law wing + core
   + constant 12-27 arcsec ring, constant background, masked corner
   patch, through the identical profile function; recovered bin
   means must match injected bin means within 5% for bins with
   injected SB > 0 (reported per bin).
   (b) Planted PSF-wing recovery on a real frame: on the first
   sampled exposure, wfi01, take one kept bright star's own offset
   control centre (+350,-350) (or the frozen fallback: first offset
   centre passing the controls rule in that image), add in-memory a
   synthetic wing SB_inj(r) = F_star * f_model(r) per pixel (same
   functional form and amplitude scale as (a), scaled so the
   injected wing at 4.4-6.6 arcsec equals 1% of F_star per arcsec2
   integrated consistently - exact formula in 02_planted.py, frozen
   with this file), re-run the identical profile function with the
   identical masks/background on injected-minus-original pixels,
   and require recovered bin means within 10% of injected bin means
   for bins 4..15 (2.2-110 arcsec) where injected SB > 0. This
   validates recovery through real masks/DQ/background; it is not
   a sensitivity claim. If the fallback centre is needed, that fact
   and its coordinates are recorded in the planted output.
   Both tests must pass before 03_measure results are trusted; a
   failure is reported as-run and measurement does not proceed
   until the arithmetic (not the thresholds) is fixed and rerun,
   with a dated amendment for any code fix.

## Stacks and reporting (frozen)
Per (filt=F146, det): median across stars of per-star bin MEAN
excess (nJy/pix, background-subtracted), n_stars, MAD scatter; also
pooled per filter (all detectors/epochs) and per epoch (A/B) pooled
and per detector. Converted to mu_AB(r) and f(r) as above.
Headline numbers: mu_AB and f(r) at r = 4.4-6.6, 13.2-17.6, 33-44
and 82.5-110 arcsec for the pooled F146 stack, and the detector
range (min/median/max over detectors with n>=1, n stated) at those
radii; identical numbers for the bright-minus-offset excess.
Wing-limit statement: for a faint source of flux F_faint at radius
r from a bright star of flux F_star, wing surface brightness in an
aperture of radius a is quoted as mu_wing(r) and the radius at
which mu_wing(r) equals 26, 27, 28 mag/arcsec2 (linear interpolation
in log r - mu between bins; searched in bins up to 6.6 arcsec for
the bright and excess profiles, as in PR1061, stated where the
crossing is not reached). Outer-annulus (13-110 arcsec) mean levels
are reported together with the offset control and the median
profile; if the offset stack matches the bright outer mean, the
outer level is stated as common-mode, not a smooth-wing detection
(wording rule frozen here, numbers decide). No source candidate
is claimed; this is a calibration measurement.
Saturation/flag costs: counts tested, excluded-saturated, kept,
per group and overall.

## Figures (frozen list) - must be viewed before reporting
fig_profile_pooled.png (mu and f vs r, bright mean/median, offset,
excess, scaled faint), fig_profile_detector.png (per-detector mu
at selected radii / detector range vs r), fig_stamps.png (example
bright-star stamps, log stretch, annuli marked, F146 wfi01 first
kept star plus epoch-B example if available), fig_controls.png
(offset stack ~0, excess, quadrant anisotropy aligned vs rotated,
epoch A/B split). Images <=150 KB each. The agent views each PNG
(read tool on a transferred copy) and records viewing in HANDOFF;
if viewing fails, that is stated plainly.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry under skydex/muse_kephalo/<id>/ with claim:/reproduce: complete
(reproduce files list naming every staged file), images.figure
(profile figure; viewer figure). Stage <=95 files, <4 MB total,
<=500 KB per file, <=150 KB per image; staging script must FAIL if
either limit is exceeded and must run the leftover-path test as an
if-grep-then-exit (not under set -e with !), proved by a planted bad
file in a scratch dry run. Offline validator
(scripts/check_finding.py --offline on the scratch stage) exit 0
recorded. No git/PR by this agent. Entry coordinates null (a
measurement over the tile, no single source); identifiers name
program 1087 / F146.

## Amendments
None at freeze. Any later change = dated amendment appended here
stating what had been seen when it was made. No threshold may be
widened after seeing outliers.

## Amendment 2026-12-14 (pre-measurement catalogue diagnostic; no rule change)
After 01_select (catalogue rows only, before any L2 pixel profile for the
measurement sample; the planted real-frame test had already passed), epoch B
was found to yield 73 bright test candidates against 543 in epoch A, on 9 of
18 detectors. Diagnostic on the slim L4 catalogues: in epoch B the frozen
is_extended cut is binding detector-dependently (bright-row counts with
is_extended False over the 7 sampled B exposures: wfi01 0/1934, wfi13 0/1859,
wfi10 1/1982, wfi16 1/1931, wfi07 3/2077, wfi04 7/2001, against wfi11 454/2067
and wfi14 418/2003; epoch A wfi01 112/118 False). No selection rule is changed:
the frozen subsample, cuts and estimators stand as-run, the epoch split is
reported only where B candidates exist, and the pooled stack is stated to be
epoch-A dominated in the entry and HANDOFF.

## Amendment 2026-12-14 (reporting, after 04_summary output was seen; no new pixels)
04_summary showed the frozen pooled bright MEDIAN stack is non-positive at
bins 6 (4.4-6.6 arcsec, -0.224 nJy/pix) and 9 (13.2-17.6 arcsec, -0.310),
while the bright-minus-offset excess at bin 6 is +0.827 nJy/pix and the
per-star annulus scatter is about 2 nJy/pix (dense Kepler field). Reporting
therefore adds (same 04_summary run, identical inputs): the paired per-star
bright-minus-offset median/mean excess per bin (paired_excess.csv; same star,
same image), with the paired values quoted in the entry outer-annuli
paragraph. No selection, estimator, stack definition or threshold for the
frozen headline profile is changed. Figure fix same date: matplotlib grid
keyword error in 05_figures (which="both",major="minor") removed, and mu
axes limited to 20-34 mag/arcsec2 so the noise-dominated scaled-faint stack
does not stretch the scale; no data changed.
