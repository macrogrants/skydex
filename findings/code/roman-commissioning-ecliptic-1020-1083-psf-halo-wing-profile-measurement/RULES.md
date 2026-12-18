# RULES - muse_ecliptichalo: PSF halo wing profile, ecliptic programs 1020/1083
Frozen 2026-12-14, BEFORE any L2 pixel profile was measured for this task.
Seen before freezing: AGENTS_COMMON.md, PLAN_BACKGROUND.md and progress-muse.md
tail on kurn; muse_psfhalo RULES/HANDOFF and code (PR1061 method: programs
1049/1062 sparse-field per-detector L2 wing profiles); muse_bulgehalo draft
rules/code (crowded-field adaptation template); muse_eclipticskyflat HANDOFF
and sample.csv manifest; muse_eclipticgain HANDOFF (exposure-time classes
never pooled); step-zero catalogue inventory only for this task
(00_stepzero.py: the 64-exposure plan below, L4 row/mag/nn counts and
catalogue isolation statistics per (texp_class,filt); no L2 pixel values,
no profiles). All compute on kurn only. Own folders ONLY:
code/muse_ecliptichalo/, work/muse_ecliptichalo/, skydex/muse_ecliptichalo/.
No git/PRs/publishing.

NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (PR1061): sparse fields 1049/1062, nn>3 arcsec only. This
  task is the ecliptic counterpart (1020/1083) with mandatory stricter
  isolation and a pixel masked-fraction gate; no 1020/1083 exposure is in
  PR1061.
- muse_bulgehalo (1054) and muse_m13halo (1055): same observable in disjoint
  fields; their results are quoted, never recounted.
- muse_eclipticpsfspatial: catalogue PSF shape moments vs detector position.
  No radial surface-brightness wing to 110 arcsec.
- Skydex program-1020 and program-1083 index queries (code/skydex/match.py
  --program, 2026-12-14): no halo/wing/psf-profile entry for either program.
- No code/muse_ecliptichalo folder existed at launch (verified on kurn).
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt; stricter than AGENTS_COMMON ceiling)
1 computing worker, on kurn only (no Mac compute). Start a worker only
while 1-min load <40; NEVER start at >=48 (wait while >=40).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy/scipy import and in the shell. Check own process CPU after
starting (none >~100%).

## Exposure plan (deterministic; implemented in 00_stepzero.py, frozen here)
The 64-exposure muse_eclipticskyflat sample manifest for these same fields
and classes (work/muse_eclipticskyflat/sample.csv, read-only input):
- P1020_T307 (306.75962 s): 28 exposures = 7 filters x 4 epochs
  (2026-09-15 to 2026-11-01).
- P1020_T120 (120.17387 s): 21 exposures = 7x3 strip units, 2026-11-29.
- P1083_T294 (294.10974 s): 15 exposures = 5 filters (F062,F106,F146,F158,
  F213) x 3 strip units, 2026-10-08.
The 1083 stare segments (segments with more than 3 exposures at one repeated
pointing) are not in that manifest and are excluded here by the same rule, as
in muse_eclipticskyflat/muse_eclipticgain. 64 exposures x 18 detectors =
1152 detector images in the plan; the measurement script visits only
detector-exposures with a selected bright or faint target (see below).
Exposure-time classes are NEVER pooled in any stack. No exposure is dropped
after seeing pixel results; unreadable images are logged.

## Catalogue rows and ISOLATION (mandatory, crowded fields)
From own L4 slim files (fetched read-only from the public bucket; slim
columns x_psf,y_psf,ra,dec,psf_flux,psf_flux_err,nn_distance,is_extended,
sharpness). mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err
> 20, is_extended == False, finite x_psf/y_psf, margin 1020 <= x,y <= 3068.
- PRIMARY bright: 16.0 <= mag < 18.5 AND isolation (ALL must hold):
  nn_distance > 6 arcsec; sum of catalogue psf_flux of all other sources
  within 60 arcsec (545 pix) < 2.0 x target psf_flux; at most 1 neighbour
  with mag < 20.0 within 30 arcsec. Per (exp,det): sort by (x_psf,y_psf);
  test in that order (max 5); keep first 2 passing saturation exclusion.
  Counts basis (step-zero, catalogue only, seen at freeze): the stricter
  bulge-draft combo nn>10 arcsec with the same flux/neighbour cuts passes
  only 3 (T307) / 1 (T120) / 9 (T294) bright rows in the whole plan, i.e.
  near-zero; the frozen nn>6 combo passes 54 / 41 / 34 (bright rows before
  the per-detector cap and saturation exclusion). nn>6 with flux<2x and at
  most 1 bright neighbour within 30 arcsec is still far stricter than the
  PR1061 sparse-field nn>3 rule, and the pixel masked-fraction gate below
  adds a second, pixel-level isolation layer. The stricter-combo counts
  are recorded in stepzero_counts.json and stated as a limit.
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
   primary psf_flux of same (prog,texp_class,filt,det); pooled
   (prog,texp_class,filt) if empty).
2. OFFSET centres (+350,-350) pix if margin holds and >=60 pix from every
   mag<20 catalogue source; same bins/masks. Offset stacks = control
   annuli level; bright-minus-offset excess reported per bin per group.
3. ROTATED quadrants (per-star seeded angle, seed 20261214).
4. ODD/EVEN exposure split per (prog,texp_class,filt).
5. PLANTED test: synthetic wing+ring stamp through identical profile
   function; recovered means within 5% (02_planted.py) before trusting.

## Stacks and reporting (frozen)
Per (prog,texp_class,filt,det) and pooled per (prog,texp_class,filt):
median across stack-eligible stars of per-star bin MEAN (nJy/pix,
background-subtracted), n_stars, MAD scatter; also median-profile and
offset/faint-scaled stacks. Classes never pooled. Headline mu/f at
4.4-6.6, 13.2-17.6, 33-44, 82.5-110 arcsec per group + detector ranges.
Wing-limit radii searched in excess-over-offset profile, bins <=6.6
arcsec only (as PR1061 amendment), crossings at mu 26/27/28.
Outer annuli: bright, offset and excess all tabulated; where excess is
small vs levels, outer mean is stated common-mode crowding, NOT a wing
detection. No source candidate claimed. Saturation/isolation/masked
costs counted per group. Stated limits: isolation tail only, small
per-detector n where present, 8-pix neighbour masks, image-median
background with few source-free pixels (good fraction logged), T120 and
T294 are single-date strip groups.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png (three texp-class columns x filt lines),
fig_profile_detector.png, fig_stamps.png, fig_controls.png.
Images <=150 KB each. Viewed on the operator machine from copies;
compute stays on kurn.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry ID roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement
under skydex/muse_ecliptichalo/<id>/ with claim:/reproduce: complete,
images.figure set. Stage <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image; staging script fails if limits exceeded; leftover-path
test as if-grep-then-exit, proved with a planted bad file in scratch.
Offline validator exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment 2026-12-14 (pre-measurement, before any L2 pixel profile)
Faint controls are measured only in detector-exposures with at least one
isolation-passing bright candidate (01_select.py skips the faint target
otherwise). Reason, from step-zero catalogue counts only: a faint
20.5-22.0 mag candidate exists in nearly every one of the 1152 planned
detector-exposures, so measuring faint controls everywhere would multiply
the L2 range-read cost roughly fourfold for no control benefit; the
flux-scaled faint stack is needed exactly in the detector-exposures where
a bright profile is measured. No pixel value had been read for this task
when this amendment was made. The FAINT bullet above otherwise stands.

## Amendment 2026-12-14 (post-measurement mechanics, no threshold/profile change)
Seen at that point: full measurement results. (1) The entry viewer series and
fig_profile_detector left panel originally hardcoded group 1020 T307 F158,
which has zero stack-eligible stars; both now use the best-populated group
(largest n_stars in the first annulus, tie-break sorted group keys =
1020 P1020_T120 F213, n=4), deterministically, in 05_figures.py/06_make_entry.py.
(2) All figures are quantized above 145 KB (fig_profile_filter was 187986 B).
(3) Viewer points list format fixed (no trailing commas) after the offline
validator's YAML hard failure; entry regenerated, no number changed.
(4) Entry text adds the per-class saturation counts and an explicit statement
that the two single-star 1083 T294 groups sit in bright extended emission
(visible in fig_stamps) and carry no wing conclusion. No selection constant,
estimator, bin, mask or gate was changed after measurement.
