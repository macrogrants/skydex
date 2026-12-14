# RULES - muse_m13halo: PSF halo wing profile, M13 (1055) stare

Frozen 2026-12-14 (kurn clock), BEFORE any L2 pixel profile was measured
for this task.
Seen before freezing: AGENTS_COMMON.md; PLAN_BACKGROUND.md (kurn);
progress-muse.md tail on kurn (wave-39 launch line for muse_m13halo;
completions of the sibling halo tasks kephalo/bulgehalo/lmchalo are
parallel wave-39 agents, disjoint fields); in full the muse_psfhalo
RULES/HANDOFF and entry (per-detector L2 wing to 110 arcsec for deep
programs 1049/1062; PR1061-class method transferred here, not repeated);
muse_m13psfspatial entry (catalogue FWHM/ellipticity maps in 1055,
core r<5 arcmin crowding caveat); muse_m13nonlin (1055 F146 stare
structure). Step-zero catalogue inventory only before freezing
(00_stepzero.py, work/muse_m13halo/stepzero_counts.json: counts of
Level-4 rows by mag/isolation/margin/cluster-radial stratum for the
exposure plan below; no pixel values, no profiles, no wing statistics).
NOVELTY GATE FIRST (checked 2026-12-14 before freezing):
- muse_psfhalo (deep fields 1049/1062): per-detector L2 wing profiles,
  no program 1055, no cluster crowding treatment. This task transfers
  its frozen stacking/gates/controls to the M13 stare and adds the
  mandatory cluster-radial splits; it does not re-measure 1049/1062.
- muse_m13psfspatial (1055): catalogue shape columns only, no pixel
  radial wing profile. muse_ghostcensus (PR909): pooled L3 coadds,
  1049/1062/1084 only. muse_halogiants: halo-star candidate search,
  different observable. Parallel wave-39 muse_kephalo / muse_bulgehalo
  / muse_lmchalo: Kepler/bulge/LMC fields, disjoint footprints.
- Skydex index / skydex_repo grep for a 1055 halo/wing profile: none.
STOP-if-duplicate condition is not met on the above evidence.

## Resource gate (brief, PLAN_BACKGROUND.md)
kurn only, NO Mac compute (scripts authored locally, scp'd, every
execution on kurn; only figure viewing on the Mac). 1 computing worker.
Wait while 1-min load >=40 before any compute step; never start >=48.
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in
os.environ before numpy import in every script and in the gated
launcher. Own folders ONLY: code/muse_m13halo/, work/muse_m13halo/,
skydex/muse_m13halo/. No git/PRs/publishing/submissions. Other agents'
files read-only inputs (muse_psfhalo code copied and adapted into the
own folder; never edit others).

## Exposure plan (deterministic; implemented 00_stepzero.py, frozen here)
Program 1055 only, from data/index/exposures_1055.csv, quality==OK,
sorted by start:
- PRIMARY F146 stare (dither NONE): every 180th exposure (indices
  0,180,360,...) separately in visit01 (2026-10-02) and visit02
  (2026-11-04/05). 9 exposures at freeze time (4 + 5); the arithmetic,
  not the count, is frozen.
- SECONDARY: first OK exposure on/after 2026-11-04 in each of
  F062, F087, F106, F129, F158, F184, F213 (all visit02 roll). 7 exposures.
Total 16 exposures x 18 detectors = 288 detector images. No exposure is
dropped after seeing pixel results; unreadable images are logged.

## Catalogue rows (own L4 slim files, fetched read-only from bucket)
mag = 31.4 - 2.5log10(psf_flux), S/N = psf_flux/psf_flux_err > 20,
is_extended == False, finite x_psf/y_psf/ra_psf/dec_psf, margin
1020 <= x,y <= 3068 (4088x4088 detector; full 1000-pix radius stamp fits).
- PRIMARY bright: 16.0 <= mag < 18.5, nn_distance > 3 arcsec.
  Per (exp,det): sort by (x_psf, y_psf); test in that order (max 5);
  keep the first 2 that pass the pixel saturation exclusion below.
- FAINT control: 20.5 <= mag < 22.0, same base cuts. Per (exp,det):
  first by (x_psf,y_psf), max 1.
- NEIGHBOUR mask source list per (exp,det): every L4 row with finite
  x/y, excluding the target row itself. Pixels within 8 pix of a
  neighbour centre are masked. The central target is never masked.

## Cluster-radial splits (MANDATORY, frozen)
Star cluster-centric separation from the M13 centre
(250.4234, +36.4615; the visit-01/02 exposure target) using
ra_psf/dec_psf, tangent approximation cos(dec0) on RA.
Strata: core r<5 arcmin; mid 5-10 arcmin; outer >=10 arcmin.
Every F146 stack is reported per stratum (visits pooled) with
n_stars, and per (visit,stratum) in the radial stack table; offset
controls inherit the parent star's stratum. A stratum with 0-1 kept
stars is tabulated with its count and not interpreted. The step-zero
counts of isolated bright stars per stratum (and the nn>1.5/any
pre-cut counts) are reported in tables.txt as the crowding yield.

## Pixel measurement (frozen; identical to muse_psfhalo)
L2 _cal.asdf via HTTP range reads (own calio.py copy). Value =
data * njy_per_pix (nJy/pix); 1 pix = 0.11 arcsec. Bad pixels:
non-finite, or DQ bit0 (1) or bit1 (2, SATURATED) set. Per-image
background: median of good, neighbour-unmasked pixels sampled every
4th pixel, subtracted before profiling. Saturation exclusion: any
pixel within 18 pix of centre with DQ SATURATED => excluded.
Stamp 2001x2001 pix centred on round(x_psf), round(y_psf).
Radial bin edges (pix): [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000]
= arcsec [0,0.55,...,110]. Per bin/star: masked MEAN (primary),
masked MEDIAN (diagnostic), n_good; plus 4 quadrant means aligned and
rotated (per-star seeded angle, seed 20261214, drawn in star order).
mu_AB = 31.4 - 2.5log10(mu_nJy_per_arcsec2), 1 pix = 0.0121 arcsec2.
Fractional profile f(r) = SB(r)/F_star (1/arcsec2).

## Controls (frozen, identical pipeline)
1. FAINT scaled per star by F_ref/F_faint, F_ref = median primary
   psf_flux of the same (filt,visit,det) group (pooled filt+visit
   fallback). Compared per bin/group.
2. OFFSET centres (+350,-350) pix if inside margin and >=60 pix from
   every catalogue source with mag<20; same bins/masks/stratum.
   Expected excess ~0 after image background.
3. ROTATED quadrants (seeded per-star angle): anisotropy aligned vs
   rotated in annuli 2.2-6.6 arcsec (bins 4-6), where the wing is
   detected; radial profiles are rotation-invariant by construction.
4. SPLITS: odd/even exposure split within (filt,visit); detector
   scatter reported; F146 radial-stratum stacks as above.
5. PLANTED test (before trusting the pipeline): synthetic stamp with
   known power-law wing + core + constant 12-27 arcsec ring through
   the identical profile function; recovered bin means within 5% for
   bins with injected SB > 0. Validates arithmetic, not sensitivity.

## Stacks and reporting (frozen)
Per (filt,visit,det), pooled (filt,visit), and F146 radial strata:
median across stars of per-star bin MEAN excess (nJy/pix,
background-subtracted), n_stars, MAD scatter; also bright-minus-offset
excess per bin (pooled filter-visit and F146 radial). Converted to
mu_AB(r) and f(r). Headline numbers at r = 4.4-6.6, 13.2-17.6,
33-44 and 82.5-110 arcsec per filter-visit (pooled detectors), the
detector range at those radii for F146 both visits, and per F146
radial stratum. Wing-limit radii (mu = 26/27/28 crossing of the
excess-over-offset profile) searched only in bins <= 6.6 arcsec,
interpolated in log r. No source candidate is claimed; this is a
calibration measurement. Saturation counts per group reported.

## Figures (frozen list) - must be viewed before reporting
fig_profile_filter.png, fig_radial.png (mandatory radial splits),
fig_profile_detector.png, fig_stamps.png, fig_controls.png.
Images <=150 KB each.

## Entry, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry under skydex/muse_m13halo/<id>/ with claim:/reproduce: complete
(reproduce.files naming every staged code file), images.figure
(profile figure). Stage <=95 files, <4 MB total, <=500 KB per file,
<=150 KB per image; staging script must FAIL if either limit is
exceeded and must run the leftover-path test as an if-grep-then-exit
(not under set -e with !), proved by a planted bad file in a scratch
dry run. Offline validator (scripts/check_finding.py --offline on the
scratch stage) exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Any later change = dated amendment appended here
stating what had been seen when it was made. (The excess-over-offset
reporting is frozen here, unlike muse_psfhalo where it was a dated
post-summary reporting amendment; no estimator changes after seeing
profiles without a dated amendment.)

## Amendment A1 - 2026-12-14 (pre-pixel; step-zero catalogue counts only)
Seen when made: stepzero_counts.json + 00b_diag.py diag_counts.txt
(catalogue counts for the frozen plan exposures; no L2 pixel profile
had been measured). Findings:
(a) Core stratum (r<5 arcmin): ZERO bright candidates pass nn>3 arcsec
under ANY is_extended rule in every filter-visit (11574 bright rows
with nn unrestricted in F146 visit01 core, 0 with nn>3).
(b) F146 visit02: the not-extended cut removes ALL mid/outer bright
candidates (0 of 115 mid + 483 outer nn>3 candidates survive;
is_extended==True for 80/80 bright-mag rows in the wfi01 diagnostic
exposure, vs 1/140 in visit01 - the known visit02 catalogue
pathology also reported by muse_m13psfspatial). Secondary filters
F087/F106/F129 visit02 likewise have 0-1 primary bright candidates.
(c) nn>2 arcsec populates the core (F146: 44 anyext visit01,
154 visit02 bright candidates at margin 1020).
Amendment (reporting tiers only; primary gates/stacks unchanged and
never pooled with the tiers):
- Tier B (kind brightB/faintB): identical to primary except the
  candidate rows are the is_extended==True complement (so no star is
  in both tiers). Same test/keep caps (bright: test <=5, keep <=2;
  faint: <=1), saturation exclusion, masks, offset controls.
  Tier-B stacks are reported for F146 visit02 and for the secondary
  filters whose primary kept yield is <10 stars (named in the entry),
  as a labelled sensitivity tier, never pooled into primary stacks.
- Tier C (kind brightC): bright rows with 2 < nn_distance <= 3 arcsec,
  is_extended any, star in the core stratum only (r<5 arcmin); same
  caps/masks/saturation/offset. Reported as the core diagnostic tier
  only; its inner annuli (r<~3 arcsec) carry the stated neighbour
  caveat and it is never pooled into primary or Tier-B stacks.
No pixel measurement had been made when this amendment was written;
the tier definitions above are frozen before 01_select/03_measure run.

## Amendment A2 - 2026-12-14 (reporting interpretation, after 04/04b seen; no new pixels)
Seen when made: summary stacks and figures. (a) The flux-scaled faint
control diverges brightward of the bright stack at large radius in
this crowded field (scaled-faint mu ~23-24 mag/arcsec2 at ~10 arcsec
vs bright ~27-30), unlike the deep fields: faint-star annuli sit on
neighbours' wings and the cluster background gradient, amplified by
the ~100x flux scaling. The faint control is therefore reported as
a failed-at-large-radius control here and the wing estimate rests on
the bright-minus-offset excess, not on faint scaling. (b) The F146
mid-stratum (5-10 arcmin) outer annuli are contamination-dominated:
bright-minus-offset excess +3.84 nJy/pix at 33-44 arcsec and
+1.76 at 82.5-110 arcsec (n=24), vs +0.23/-0.25 for the outer stratum
(n=74). Those mid-stratum outer values are stated as crowding
contamination, not PSF wing. No selection, estimator or stack is
changed by this amendment; only the interpretation/reporting text.
