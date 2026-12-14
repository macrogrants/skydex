# RULES — muse_ecliptictracks: cosmic-ray multi-pixel track morphology census, ecliptic fields 1020/1083

Frozen 2026-12-14 BEFORE any program-1020/1083 L2 pixel was counted for
this task. Seen before freezing: AGENTS_COMMON.md on kurn, progress.md
and progress-muse.md tails on kurn, PLAN_BACKGROUND.md on kurn, the
muse_deepcosmictracks RULES.md/code (trackdetect.py, fetchlib.py,
gated_run.py, pilot/planted and census design; that census was still
running at freeze time and none of its counts were used here), and the
muse_eclipticcosmic RULES.md/HANDOFF.md/summary (single-pixel census on
the same six cells; its numbers are reference only). No 1020/1083
multi-pixel cluster count, morphology statistic, or track rate had been
computed by this task when these rules froze. Amendments after this
file must be dated with reason and what had already been seen; pilot
(unplanted) detector-exposures are census members and their unplanted
counts enter once, planted copies never enter any rate.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable, disjoint headline
- muse_eclipticcosmic (held local by coordinator; draft
  roman-ecliptic-1020-1083-cosmic-ray-sharp-pixel-rate) is the PR923-verbatim
  SINGLE-PIXEL sharp-seed census on these same six cells: all kept clusters
  1 px, planted pairs/triples 0/40 by construction. It measures no
  elongation, orientation, or multi-pixel morphology.
- muse_deepcosmictracks is the multi-pixel track/cluster morphology census
  on deep fields 1049/1062/1084 only (504 det-exp). This task applies that
  frozen multi-pixel detector to ecliptic programs 1020/1083 only.
- Grep of skydex_repo/findings and code/muse_* on 2026-12-14 found no
  ecliptic cosmic-ray track/morphology entry or folder. No folder
  code/work/skydex/muse_ecliptictracks existed before this task.
- Same six cells/detector-exposures as muse_eclipticcosmic BY DESIGN
  (different observable on the same frames); no single-pixel number is
  pooled into any headline here, and no deepcosmictracks number is pooled
  either. Eclipticcosmic rates may be quoted for reference, labelled
  measured elsewhere.

## Exposure-time classes and the never-pooled rule (brief, binding)
Three exposure-time classes, NEVER pooled with each other in any rate,
count, distribution, or figure aggregate:
- G120: program 1020, effective exposure 120.17 s
- G307: program 1020, effective exposure 306.76 s
- G294: program 1083, effective exposure 294.11 s
Headline grouping is PER CELL within its class (six cells below). No
pooled-across-cells headline is computed at all (stricter than the
muse_eclipticcosmic <3-sigma pooling rule, which failed for all three
of its configurations). Per-detector tables are per (cell,detector)
only. Figures show cells side by side, never summed across cells or
classes. The census asserts each cell's actual effective_exposure_time
equals its class value within 0.01 s; on failure counting stops for a
dated amendment before any further counting.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import and
in shell env. ALL compute on kurn only; no Mac compute (Mac only transports
text files and views figures). Own folders only:
code/muse_ecliptictracks/, work/muse_ecliptictracks/,
skydex/muse_ecliptictracks/. No git/PRs. Other agents' files read-only.
L2 arrays fetched by ASDF range reads where possible (full-file fallback
parsed then deleted); no calibrated file retained. Retained per
detector-exposure: cluster/seed/DQ tables only (npz chunks).

## Frozen multi-pixel detector (verbatim from muse_deepcosmictracks/trackdetect.py)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below).
Maps: bg128 = median of 128x128 block; excB = SCI - bg128;
sigB = excB/ERR. Candidate pixels (per sign): real sigB>=8; inverted
control -sigB>=8 from the SAME maps (sign-flipped control).
Clusters: 8-connected candidate pixels. Tallies recorded for npix=1
(SINGLE) and npix>6 (EXTENDED, excluded from headline classes) and for
2-6 px clusters with peak sigB<12 (low-peak tally, not headline).
HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific).
Morphology per headline cluster (weights w_i = sign-specific excB>0):
weighted centroid and covariance of pixel (x,y); eigenvalues l1>=l2;
elongation = sqrt(l1/l2) (99.0 if l2<=1e-12); perp_rms = sqrt(l2)
(weighted RMS perpendicular to major axis); position angle =
0.5*atan2(2Cxy, Cxx-Cyy) in degrees mapped to [0,180) (for PAIR: angle of
the separation vector, mod 180). Also recorded: npix, peak sigB, second
pixel sigB, sum sigB, peak (y,x), bbox, fill, DQ bits (sat any &2, jump
any &4, jump peak, DNU peak &1).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline-clean clusters with any pixel DQ&2
are excluded from clean rates and tallied separately.

## Exposure selection (frozen, procedural; identical cells to muse_eclipticcosmic)
Six cells, each exactly 4 stepped exposures, detectors odd
wfi01,03,05,07,09,11,13,15,17 (9 per exposure):
  A G307 1020 F062 306.76s: r0102001002001001001_0001.._0004
  B G307 1020 F213 306.76s: r0102001002001007001_0001.._0004
  C G120 1020 F062 120.17s: r0102005048001001001_0001,_0002 +
                             r0102005049001001001_0001,_0002
  D G120 1020 F213 120.17s: r0102005038001001001_0001,_0002 +
                             r0102005039001001001_0001,_0002
  E G294 1083 F062 294.11s: r0108303005001002001_0001.._0003 +
                             r0108303005001002002_0001
  F G294 1083 F158 294.11s: r0108303005001004001_0001.._0003 +
                             r0108303005001004002_0001
Total 6 cells x 4 exp x 9 det = 216 detector-exposures, 54
(cell,detector) units. The 1083 zero-step stare segments are excluded
(same stated rationale as muse_eclipticcosmic: sky-fixed cores repeat
at the same detector pixel; stepped cells are the cleaner detector
test). Pilot frames (planted copies excluded from rates; unplanted
counts enter the census once): one per exposure-time class —
A r0102001002001001001_0001 wfi01 F062 (G307),
C r0102005048001001001_0001 wfi01 F062 (G120),
E r0108303005001002001_0001 wfi01 F062 (G294).
No census decision depends on pilot outcomes except dated mechanics
amendments recorded here before the census starts.

## Static-seed / searched-area exclusion (frozen, ecliptic-adapted)
Per (cell,detector), over that cell's 4 exposures (stepped repeats:
sky moves, detector coordinates fixed):
(a) HOT/WARM: DQ bits 2048|4096 in ANY of the 4 (shared both signs);
(b) static-DNU: DQ&1 in >=3 of the 4 (shared both signs);
(c) candidate-pixel persistence, sign-specific, threshold sigB>=8:
    candidate pixel in >=3 of the 4 cell-detector exposures
    (real candidates for real clusters, inverted for inverted).
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c) AND it passes the saturation veto. Searched area per
detector-exposure/sign = valid_count - |union_sign|; rates use each
sign's own pixel-seconds. Limit stated: sky-fixed star cores that move
in detector coords between stepped exposures are not caught by (c);
they are bounded by the COMPACT class, the inverted control, the
saturation veto, the planted PSF arm, the pilot star control and the
catalogue-row test below.

## Rates and distributions (frozen; never pooled, see above)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * exptime)
summed over the cell's 36 detector-exposures. Net = real - inverted;
Poisson error from both counts and areas. Headline: per (cell,class)
for PAIR/TRACK/COMPACT (6 cells x 3 classes = 18 rows). Also reported:
per (cell,detector,class) (162 rows, no pooling across detectors or
cells), per-exposure cell counts, raw (non-net) rates, saturation-veto
tallies, SINGLE/EXTENDED/low-peak tallies per cell. Contamination rule:
any headline cell/class with net<=0 is reported as an UPPER BOUND on
that class, no post-hoc cut.
Distributions (real, inverted, net), all PER CELL, never pooled:
npix 2..6 by class; for npix3-6: elongation bins
[<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix; TRACK orientation in 30-deg bins
over [0,180); PAIR orientation likewise. cm^2/s only if labelled
nominal 10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot frames only, planted copies excluded from rates)
On each of the three pilot frame copies: shapes single; pair_h;
pair_diag; line3_h; line3_diag; line4_h; line4_diag; line6_h;
line6_vert; L3; plus a Moffat PSF arm (FWHM 1.7 px, peak sig 20/40).
Amplitudes: equal per-pixel sig 12/20/40 x ERR for the shapes (PSF arm
20/40 only). 40 positions per (shape,sig) cell, quiet (finite, sigB<4,
not HOT/WARM, 7x7 finite with max|sigB|<6, centres >18 px apart,
seed 20261215). Recovery = a headline-pool (2-6 px, peak>=12, sat-clean,
not HOT/WARM) cluster with a pixel within 1 px of the planted peak
pixel; class recorded (PAIR/TRACK/COMPACT/EXTENDED/missed).
Expected: straight lines -> TRACK, pairs -> PAIR, PSF -> NOT TRACK.
Report per cell and per pilot (exposure-time class); NOT folded into
rates. The L3 class is reported as measured; no threshold may change
after census data are seen.

## Pilot catalogue-star control (frozen; pilot frames only)
On the unplanted pilot frames: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster if any cluster
pixel lies within 2 px (Chebyshev) of the row centre. Report, per pilot
frame, the class mix of matched clusters (TRACK fraction among 3-6 px
matches) and the fraction of bright rows with any headline-pool match.

## Catalogue-row test (frozen census-wide control)
L4 cats for the first exposure of each cell x 9 detectors (54 det-exp;
x_psf/y_psf/psf_flux only): fraction of rows with a clean headline-pool
cluster (after cell-detector unions + saturation veto) having any pixel
within 2 px (and 5 px in the tables) of (x_psf,y_psf); shifted
(+50,+50) px control. Per cell and per exposure-time class listing
(cells listed, never summed across classes in the headline; a per-cell
table only).

## DQ recovery (frozen)
On clean headline clusters: any-pixel JUMP (DQ&4) fraction, peak-pixel
JUMP, peak-pixel DNU (&1), PERSISTENCE (32) and OUTLIER (128) fractions;
per cell x class, real and inverted separately. Saturation (2) is the
veto above (reported as vetoed counts). Latent-image test: not
applicable (no sky source claimed; events are detector clusters,
static exclusion applied at pixel level).

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching
is not applicable. Novelty = Skydex index/offline-validator dedup at
staging plus the grep audit above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## Deliverables (measurement entry)
work/muse_ecliptictracks/: RULES.md, inventory.txt, load_log.txt,
sample.csv, pilot_timing.txt, planted.csv, planted_summary.txt,
per_detexp.csv, static_unions.csv, rates_headline.csv,
rates_perdetector.csv, size_distribution.csv, elongation_distribution.csv,
orientation_distribution.csv, dq_summary.csv, tallies.csv, catrows.csv,
summary_numbers.txt, summary.json, fig_rates.png, fig_morph.png,
fig_orientation.png (<=150 KB each, VIEWED), HANDOFF.md. npz chunks in
work/muse_ecliptictracks/chunks/ rebuilt by run_all.sh, not staged
(stated in entry).
Skydex draft skydex/muse_ecliptictracks/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/,
claim_type measurement, viewer figure, images.figure set,
reproduce.files naming EVERY staged file, batch_count 216,
short_description <=120 chars. Staging enforces <=95 files, <4 MB,
<=500 KB/file, <=150 KB/image; the leftover-path test is written
if grep ...; then exit 1; fi and proven by a planted bad file in a
scratch dry run; offline validator exit 0. No git/PR.

## Limits / not checked (stated in entry)
Not incident cosmic-ray flux (jump step removes most charge; this counts
surviving 2-6 px clusters at sig>=8/peak>=12 in searched configurations).
Only six first stepped cells (2 filters per exposure-time class), 9 of 18
detectors, 1083 stare segments excluded; no full-program/release rates.
Ecliptic 1020 pointings include Galactic-plane crossings: faint star
cores can seed compact clusters and occasionally elongated ones; stepped
repeats move sky cores in detector coords, so the static exclusion +
inverted control + COMPACT class + saturation veto + PSF arm + star/
catalogue controls mitigate/quantify but do not eliminate them. The
1083 class is dominated in the single-pixel census by its fourth
exposure (next segment _0001); this task makes no post-hoc exclusion
and reports per-exposure counts beside the cell rates. Latent-image sky
test n/a. Live validator at publish time is a coordinator step.

## Amendments
- 2026-12-14 mechanics (after census+analysis, before any catrows result was used):
  05_catrows.py crashed on NaN x_psf/y_psf rows (ValueError in frac_within, first
  cell-A detector-exp; partial counts discarded). Fix: drop non-finite catalogue
  coordinates before matching. No threshold, sample, or rate changed. The first
  run_all chain also stopped silently after CENSUS_COMPLETE (no traceback in log);
  04_analyze.py was rerun alone gated with identical inputs (analyze2.log) and
  completed. No frozen definition was altered by either rerun.
