# RULES - muse_bulgehalo: PSF halo wing profile, bulge program 1054
Frozen 2026-12-14, BEFORE any L2 pixel profile was measured for this task.
Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md on kurn;
progress-muse.md tail / progress.md tail; muse_psfhalo RULES/HANDOFF and
code (PR1061 method: programs 1049/1062 sparse-field per-detector L2 wing
profiles); step-zero catalogue inventory only for this task
(00_stepzero.py: exposure plan, L4 row/mag/nn counts and catalogue
isolation statistics per filter/detector; no L2 pixel values, no profiles).
All compute on kurn only. Own folders ONLY: code/muse_bulgehalo/,
work/muse_bulgehalo/, skydex/muse_bulgehalo/. No git/PRs/publishing.

NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (PR1061): sparse fields 1049/1062, nn>3 arcsec only. This
  task is the crowded bulge counterpart with mandatory stricter isolation
  and a pixel masked-fraction gate; no 1054 exposure is in PR1061.
- muse_bulgepsfspatial: catalogue PSF shape moments (ellipticity/FWHM)
  vs detector position. No radial surface-brightness wing to 110 arcsec.
- Skydex program-1054 index query (code/skydex/match.py --program 1054,
  index commit 6811e07d): variables, movers, microlensing, flares, EBs,
  systematics compendium etc.; no 1054 PSF-halo/wing radial profile entry.
- No code/muse_bulgehalo folder existed at launch (verified 2026-12-14).
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt; stricter than AGENTS_COMMON ceiling)
1 computing worker, on kurn only (no Mac compute). Start a worker only
while 1-min load <40; NEVER start at >=48 (wait while >=40).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy/scipy import and in the shell. Check own process CPU after
starting (none >~100%).

## Exposure plan (deterministic; implemented in 00_stepzero.py, frozen here)
From data/index/exposures_1054.csv, quality==OK and start >= 2026-09-20
(excludes the trailed 2026-09-15/16 first-visit exposures noted in
AGENTS_COMMON.md), sorted by start per filter:
- F062, F146, F158, F213: 4 exposures each at indices
  round(i*(n-1)/3), i=0..3 (16 exposures x 18 detectors = 288 images).
No exposure is dropped after seeing pixel results; unreadable images logged.

## Catalogue rows and ISOLATION (mandatory, crowded field)
From own L4 slim files (fetched read-only from the public bucket; slim
columns x_psf,y_psf,ra,dec,psf_flux,psf_flux_err,nn_distance,is_extended,
sharpness). mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err
> 20, is_extended == False, finite x_psf/y_psf, margin 1020 <= x,y <= 3068.
Step-zero evidence (counts/distances/fluxes only, no pixels; 00_stepzero.py
+ 00b_isolation.py on the 288 plan detector-exposures): nn_distance is in
arcsec (verified against a KDTree on x/y, ratio 0.109). Bright
(AB16.0-18.5, S/N>20, not extended, margin) pools by filter over 72
detector-exposures each: nn>3 arcsec: F062 246, F146 1988, F158 144,
F213 588; nn>6 arcsec: 3 stars total; nn>10 arcsec: 0. Neighbour-flux
sum within 30 arcsec / target flux for the 2966 nn>3 rows: medians
F062 17.8, F146 681, F158 1016, F213 2106; fr30<2 pool = 0. Distance to
nearest AB<20 neighbour >10 arcsec: 75 rows, 74 of them F062. Therefore
any stricter catalogue isolation cut defines an empty or single-filter
sample, and the mandatory isolation frozen here is the achievable tail
plus a pixel-level gate:
- PRIMARY bright: 16.0 <= mag < 18.5, S/N>20, not extended, 1020-pix margin,
  AND nn_distance > 3 arcsec (PR1061 rule, enforced strictly). Per-star
  crowding metrics (neighbour-flux sum within 30 arcsec / target flux,
  AB<20 neighbours within 30 arcsec, distance to nearest AB<20 neighbour)
  are computed at selection and recorded in the tables; they are reported
  diagnostics of the crowding level, not gates. Per (exp,det): sort by
  (x_psf,y_psf); test in that order (max 5); keep first 2 passing
  saturation exclusion.
- PIXEL masked-fraction gate: a kept star enters the stacks only if
  masked_frac <= 0.50 in every annulus with outer edge <= 300 pix
  (33 arcsec) and <= 0.75 in all annuli (03_measure.py). Failures recorded.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec (PR1061 rule;
  controls are not the measurement sample). Per (exp,det): first by
  (x_psf,y_psf), max 1.
- NEIGHBOUR mask: pixels within 8 pix of any other catalogue source
  (identical to PR1061). Neighbour wings beyond the mask are bounded by
  the isolation flux cut and measured by the offset controls, not removed.

## Pixel measurement (frozen; identical estimator to PR1061)
L2 _cal.asdf via HTTP range reads (calio logic copied from muse_psfhalo).
Value = data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec. Bad pixels:
non-finite, DQ bit0 (1) or bit1 (2, SATURATED). Per-image background:
median of good, neighbour-unmasked pixels sampled every 4th pixel
(good-pixel fraction logged per image), subtracted before profiling.
Saturation exclusion: any pixel within 18 pix of centre with DQ
SATURATED => excluded from stacks (counted). Stamp 2001x2001 pix.
Annulus edges (pix): [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,
750,1000] = arcsec to 110. Per bin/star: masked MEAN (primary), masked
MEDIAN (diagnostic), n_good, masked_frac, 4 quadrant means + rotated.
mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix = 0.0121 arcsec2.
Fractional profile f(r) = SB(r)/F_star (1/arcsec2).

## Controls (frozen, identical pipeline)
1. FAINT scaled per star by F_ref/F_faint (group reference = median
   primary psf_flux of same filt,det; pooled filt if empty).
2. OFFSET centres (+350,-350) pix if margin holds and >=60 pix from every
   mag<20 catalogue source; same bins/masks. Offset stacks = control
   annuli level; bright-minus-offset excess reported per bin.
3. ROTATED quadrants (per-star seeded angle, seed 20261214).
4. ODD/EVEN exposure split per filter.
5. PLANTED test: synthetic wing+ring stamp through identical profile
   function; recovered means within 5% (02_planted.py) before trusting.

## Stacks and reporting (frozen)
Per (filt,det) and pooled per filt: median across stack-eligible stars of
per-star bin MEAN (nJy/pix, background-subtracted), n_stars, MAD scatter;
also median-profile and offset/faint-scaled stacks. Headline mu/f at
4.4-6.6, 13.2-17.6, 33-44, 82.5-110 arcsec per filter + detector ranges.
Wing-limit radii searched in excess-over-offset profile, bins <=6.6
arcsec only (as PR1061 amendment), crossings at mu 26/27/28.
Outer annuli: bright, offset and excess all tabulated; where excess is
small vs levels, outer mean is stated common-mode crowding, NOT a wing
detection. No source candidate claimed. Saturation/isolation/masked
costs counted per filter. Stated limits: isolation tail only, small
per-detector n where present, 8-pix neighbour masks, image-median
background with few source-free pixels (good fraction logged).

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png, fig_profile_detector.png, fig_stamps.png,
fig_controls.png. Images <=150 KB each. Viewed on the operator machine
from copies; compute stays on kurn.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry ID roman-commissioning-bulge-1054-psf-halo-wing-profile-measurement
under skydex/muse_bulgehalo/<id>/ with claim:/reproduce: complete,
images.figure set. Stage <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image; staging script fails if limits exceeded; leftover-path
test as if-grep-then-exit, proved with a planted bad file in scratch.
Offline validator exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment A1 - 2026-12-14 (before any L2 pixel profile; catalogue-density basis)
Seen at amendment time: step-zero catalogue row counts only (30k-190k rows
per detector in 1054 vs 2.6k-8.7k in the sparse PR1061 fields). An 8-pixel
mask around every catalogue source would mask of order 90 percent of
pixels in the densest 1054 detectors, leaving no measurable annuli.
Therefore, for this crowded-field measurement only: neighbour mask radius
is 3 pixels for neighbours with mag >= target mag and 8 pixels for
neighbours brighter than the target; per-image background is sampled
every 8th pixel (same median-of-good-pixels estimator). The radial bins,
masked-mean estimator, saturation rule, masked-fraction gate, controls
and stacking are unchanged. The mask is implemented by binary dilation
of source-centre pixels (identical disc geometry), replacing a per-source
pixel loop for speed at bulge source densities.

## Amendment R1 - 2026-12-14 (reporting only, after 04_summary/04b output seen; no new pixels)
Seen at amendment time: pooled mean profiles for F146/F158/F213 sit on a
500-600 nJy/pix crowding floor at radii >=5 arcsec (mu~20) while their
median profiles are near zero or negative at 1-3 arcsec; offset controls
are absent in F158/F213 (n_offset=0) and single in F146 (n_offset=1)
because no centre >=60 pix from an AB<20 source exists there; F062
behaves like the sparse fields (outer mean 2-4 nJy/pix, n_offset=10).
Reporting therefore: headline mu values are shown with the median-stack
diagnostic; bright-minus-offset excesses are quoted only where
n_offset>=5 (F062); F146/F158/F213 outer annuli are stated as crowding
floors/limits, not wing detections, and their excess wing radii are
reported as not measured. No selection, estimator or threshold changes.
