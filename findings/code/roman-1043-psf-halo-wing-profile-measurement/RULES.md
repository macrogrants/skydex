# RULES - muse_1043halo: PSF halo wing profile measurement, program 1043 only, per epoch/filter

Frozen 2026-12-14 (kurn clock), BEFORE any 1043 L2 pixel profile, star-wing
statistic, stack or candidate selection for this task was measured.
Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md (kurn copies);
progress-muse.md tail on kurn (including the wave-40 launch line naming
1061halo/1007halo/1043halo/ecliptichalo as disjoint-program siblings);
in full the muse_psfhalo RULES/HANDOFF/figures/entry and code on kurn
(PR1061: 1049 F062/F158 + 1062 F062/F087/F106/F129/F158/F184, 14 exposures
x 18 detectors = 252 L2 detector images, bins to 1000 pix = 110 arcsec,
bright AB16-18.5 unsaturated, faint-scaled and offset controls, planted
synthetic-wing recovery; its reporting amendment - bright-minus-offset
excess, inner-annulus quadrant RMS, inner-only wing crossings - is
adopted here BEFORE any 1043 profile is seen, not after);
muse_1043psfspatial exposures_1043.json inventory only (96 exposures:
3 epochs x 8 filters x 4 undithered repeats, bucket keys present);
sibling halo RULES (kephalo/m13halo/lmchalo/1061halo) for scope form;
1043 exptime census from sibling brightflux rules (66.41 s, F146 60.09 s).
No 1043 wing pixel value, profile or stack was examined.

## Novelty gate / dedup (checked 2026-12-14 before freezing)
- muse_psfhalo PR1061 (roman-commissioning-psf-halo-wing-profile-measurement):
  per-detector L2 wing profiles for 1049/1062 only. Program 1043 is not
  measured there. This task applies the identical frozen method to 1043
  only, per epoch and filter; it does not re-measure 1049/1062.
- muse_1043psfspatial: L4 catalogue FWHM/ellipticity spatial maps for the
  same 3 epochs/filters. No pixel radial surface-brightness wing vs radius.
  Distinct observable.
- Parallel wave-40 siblings muse_1061halo / muse_1007halo / muse_ecliptichalo
  and wave-39 kephalo (1087) / m13halo (1055) / lmchalo (1018/1006) /
  bulgehalo (1054): disjoint programs.
- Skydex index (work/skydex_index/findings.csv) grep for a 1043 halo/wing
  profile: none. No code/muse_1043halo folder existed at launch.
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (task prompt, binding)
kurn only, NO Mac compute (scripts authored locally, scp'd, every execution
on kurn; only figure viewing on the Mac). 1 computing worker. Wait while
1-min load >=40 before any compute step; never start at >=48 (gated_run.py
polls and waits at >=40). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads=1 in os.environ before numpy/scipy import in every script and in
the shell. Own folders ONLY: code/muse_1043halo/, work/muse_1043halo/,
skydex/muse_1043halo/. No git/PRs/publishing/submissions (gate batches
measurements). Other agents' files read-only inputs (calio/profilelib
copied from muse_psfhalo into own folder; exposures_1043.json read-only).

## Exposure plan (deterministic; implemented 00_stepzero.py, frozen here)
Source inventory (read-only): work/muse_1043psfspatial/exposures_1043.json.
Epochs: E0 2026-09-20 (roll 277.03 deg), E1 2026-10-23 (roll 251.06),
E2 2026-11-15 (roll 228.08). Filters: F062 F087 F106 F129 F146 F158 F184 F213.
Per (epoch, filter): the rep==2 exposure (second undithered repeat; rep 1
is avoided a priori because first exposures of some visits are trailed -
AGENTS_COMMON.md lesson). Total 24 exposures x 18 detectors = 432 detector
images. The other repeats and the other 1043 dates/pointings in the release
are excluded by this frozen rule. No exposure is dropped after seeing pixel
results; unreadable images are logged.

## Catalogue rows (from own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf, margin 1020 <= x,y <= 3068
(4088x4088 detector; full 1000-pix radius stamp fits).
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, nn_distance > 3 arcsec, same base cuts.
  Per (exp,det): first by (x_psf,y_psf), max 1.
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite x/y
  (any mag in the slim fetch, which kept all rows), excluding the target
  row itself. Pixels within 8 pix of a neighbour centre are masked.

## Pixel measurement (frozen; identical to PR1061 except epoch grouping and gate)
L2 _cal.asdf via HTTP range reads (calio.py). Value = data * njy_per_pix
(nJy/pix); 1 pix = 0.11 arcsec. Bad pixels: non-finite, or DQ bit0 (1,
DO_NOT_USE) or bit1 (2, SATURATED). Per-image background: median of good,
>8 pix from any catalogue source, sampled every 4th pixel, subtracted
before profiling (recorded per image). Outer annulus NOT subtracted.
Saturation exclusion: any DQ SATURATED pixel within 18 pix of centre =>
excluded (counted). Stamp 2001x2001 pix on round(x_psf), round(y_psf).
Bin edges (pix): [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,1.1,1.65,2.2,3.3,4.4,6.6,8.8,13.2,17.6,24.2,33,44,60.5,82.5,110].
Per bin/star: masked MEAN (primary), masked MEDIAN (diagnostic), n_good,
per-bin x 4 detector-frame quadrants, plus quadrants after a per-star
seeded rotation (seed 20261214, drawn in job order).
mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix = 0.0121 arcsec2.
Fractional profile f(r) = SB(r)/F_star (per arcsec2), F_star = psf_flux.

## Controls (frozen, identical pipeline; all reported beside real)
1. FAINT scaled: per star by F_ref/F_faint, F_ref = median primary psf_flux
   of same (epoch,filt,det), fallback (epoch,filt), fallback (filt).
2. OFFSET centres: (+350,-350) pix if 1020<=x,y<=3068 and >=60 pix from
   every catalogue source with mag<20. Expected ~0 after background.
3. ROTATED quadrants: per-star seeded angle; radial profiles invariant.
4. EPOCH split (primary replication for 1043): E0 vs E1 vs E2 per filter
   (different rolls 277/251/228 deg) - profile tables per epoch/filter are
   the headline; epoch-to-epoch absdiff per filter/bin reported.
   Detector-to-detector scatter per filter (pooled epochs) also reported.
5. PLANTED test (before trusting pipeline): synthetic stamp, power-law wing
   + core + constant 12-27 arcsec ring + masked corner, through identical
   profile function; recovered bin means within 5% for injected SB>0.

## Stacks and reporting (frozen; PR1061 outer-annulus lesson built in)
Per (epoch,filt,det), per (epoch,filt) pooled detectors, and per filt
pooled epochs+detectors: median across stars of per-star bin MEAN excess
(nJy/pix, background-subtracted), n_stars, MAD scatter; converted to mu
and f(r). Also median-estimator stack (diagnostic), offset stack, and
bright-minus-offset EXCESS per (epoch,filt) and per filt.
Headline numbers: mu and f at bins 6 (4.4-6.6), 9 (13.2-17.6), 12 (33-44),
15 (82.5-110 arcsec) per epoch/filter and per filter pooled; detector
range (min/median/max over 18) per filter at those bins.
Outer-annulus rule (frozen from PR1061 learning, stated before seeing
1043 profiles): raw outer mean levels are NOT wing detections; they are
reported alongside the offset stack and the bright-minus-offset excess,
and a smooth wing is claimed only where mean, median and excess agree.
Wing-crossing radii (mu = 26/27/28 crossing, log-r interpolation between
bin centres) are searched ONLY in bins <=6 (r<=6.6 arcsec), for both the
bright-mean and excess profiles, per epoch/filter and per filter pooled.
Saturation costs: tested/excluded/kept per epoch/filter.
Quadrant RMS reported for inner bins 4-6 (2.2-6.6 arcsec) aligned vs rotated.
No source candidate is claimed; this is a calibration measurement.

## Figures (frozen list) - must be viewed before reporting
fig_profile_epoch_filter.png (mu per filter panels, 3 epoch lines),
fig_profile_detector.png (per-detector scatter/range per filter at key
annuli + one filter per-detector lines), fig_stamps.png (example stamps,
one per epoch/filter where available, annuli marked), fig_controls.png
(offset stack per filter, excess, quadrant aligned vs rotated).
Images <=150 KB each.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry id: roman-1043-psf-halo-wing-profile-measurement, claim_type
measurement, viewer figure, images.figure = fig_profile_epoch_filter.png.
claim:/reproduce: complete (reproduce lists every staged file).
Stage <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image; staging
script fails if limits exceeded; leftover-path test as if-grep-then-exit,
proved by a planted bad file in a scratch dry run. Offline validator
(scripts/check_finding.py --offline on scratch stage) exit 0 recorded.

## Amendments
None at freeze. Any later change = dated amendment appended here stating
what had been seen when it was made.

## Amendment 2026-12-14 (reporting/bundling, after 04/04b output and first figures seen; no new pixels, no selection or estimator change)
First figure bundle exceeded staging limits (stamps 4.1 MB, other figures
above 150 KB, concatenated tables.txt 1.3 MB). Fixes, mirroring PR1061:
05b_figfix.py reprints stamps with 20x20 block averaging at dpi 80 (resized if needed) and
quantizes all figures to <=150 KB; tables.txt is trimmed to the profile,
excess, offset, faint-scaled, detector-scatter, split, planted and summary
tables (the bulky per-detector stack CSVs are dropped from the bundle and
rebuilt by the scripts; detector_scatter.csv is retained). No pixel
measurement, selection, binning or estimator is changed.
05c_figfix2.py additionally masks non-positive stacks in the detector and
controls mu panels (removing mu~102 clipping artefacts seen on viewing)
and restricts the excess panel to bins>=3 with a +-few nJy/pix range.
