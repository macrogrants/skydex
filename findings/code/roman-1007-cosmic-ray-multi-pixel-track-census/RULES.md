# RULES — muse_1007tracks: cosmic-ray multi-pixel track morphology census, program 1007

Frozen 2026-12-14 BEFORE any program-1007 L2 SCI pixel was counted for this
task (only metadata / procedural sample lists and sibling result summaries
were seen: muse_deepcosmictracks RULES/code, the multi-pixel sibling for
deep fields 1049/1062/1084; muse_ecliptictracks and muse_bulgetracks RULES/
code, the other wave-42/43 multi-pixel track siblings; and
muse_1007cosmic RULES/inventory/summary, the single-pixel census on this
same frozen 1007 subsample — its numbers are reference only). No 1007
multi-pixel cluster count, morphology statistic, or track rate had been
computed by this task when these rules froze. Amendments after this file
must be dated with reason and what had already been seen; pilot
(unplanted) detector-exposures are census members and their unplanted
counts enter once via the census chunks, planted copies never enter any
rate.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable
- PR923 (muse_cosmicrate, `roman-commissioning-cosmic-ray-sharp-pixel-rate`)
  and its single-pixel siblings, including muse_1007cosmic on this exact
  program-1007 frozen subsample (`roman-1007-cosmic-ray-sharp-pixel-rate`,
  PR1421), are SINGLE-PIXEL sharp-seed censuses (local max, sig>=12,
  neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40). Every kept cluster
  there is 1 px ("all kept clusters are 1-pixel" in the 1007cosmic
  summary) and planted equal-brightness pairs/triples recover 0/40 by
  construction. They measure no elongation, orientation, or multi-pixel
  morphology, and no 1007 track/cluster-morphology product exists in any
  sibling folder read for this task.
- muse_deepcosmictracks is the multi-pixel track/cluster morphology census
  on deep fields 1049/1062/1084 only (504 det-exp); muse_bulgetracks and
  muse_ecliptictracks apply the same frozen detector to 1054 and
  1020/1083. This task applies it to program 1007 only, on the
  muse_1007cosmic frozen subsample (pointings/filters/detectors/repeats
  below) BY DESIGN — same frames, different observable.
- Novelty checks run 2026-12-14 on kurn before freezing: no folder
  code/work/skydex/muse_1007tracks existed; Skydex index
  (`code/skydex/match.py --program 1007`, index commit 6811e07d 2026-12-14)
  lists no cosmic-ray track entry for program 1007; grep for "multi-pixel"
  over work/skydex_index/findings.csv returned 0 hits. If a 1007
  multi-pixel track product is found later, stop and report.
- No PR923, deepcosmictracks, bulgetracks, ecliptictracks, or 1007cosmic
  number is pooled into any headline here; sibling rates are quoted for
  reference only, labelled as measured elsewhere.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import and
in shell env. ALL compute on kurn only; no Mac compute (Mac only transports
text files and views figures). Own folders only: code/muse_1007tracks/,
work/muse_1007tracks/, skydex/muse_1007tracks/. No git/PRs. Other agents'
files read-only. L2 arrays fetched by ASDF range reads where possible
(full-file fallback parsed then deleted); no calibrated file retained.
Retained per detector-exposure: cluster/candidate/DQ tables only (npz).

## Frozen multi-pixel detector (verbatim from muse_deepcosmictracks/trackdetect.py)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below).
Maps: bg128 = median of 128x128 block; excB = SCI - bg128; sigB = excB/ERR.
Candidate pixels (per sign): real sigB>=8; inverted control -sigB>=8 from
the SAME maps (sign-flipped control).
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
pixel sigB, sum sigB, peak (y,x), DQ bits (sat any &2, jump any &4, jump
peak, DNU peak &1, persistence peak &32, outlier &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline clusters with any pixel DQ&2
(SATURATION) are excluded from clean rates and tallied separately; this
removes saturated-star bleed cores by construction, not by tuning.

## Exposure selection (frozen; the muse_1007cosmic subsample verbatim)
Procedural rule as in muse_1007cosmic RULES (17 pointings clustered from
visit centres, sorted by centroid; frozen subsample = sorted pointings 0
and 16 x filters F062/F146 x odd detectors 1,3,...,17 x repeats
_0001.._0004). Pointing centroids (quoted from the 1007cosmic inventory,
measured elsewhere): p00 RA 294.060924 Dec 46.415026; p16 RA 294.776746
Dec 46.404462. Four cells, exposure-time class asserted per file in the
census (stop for a dated amendment on mismatch >=0.01 s; cells/filters
never pooled in any headline rate, distribution or figure):
- Cell A: p00 F062 (66.41188 s) r0100701001001003001_0001.._0004
- Cell B: p00 F146 (60.08694 s) r0100701001001013001_0001.._0004
- Cell C: p16 F062 (66.41188 s) r0100701001001004002_0001.._0004
- Cell D: p16 F146 (60.08694 s) r0100701001001014002_0001.._0004
each x detectors wfi01,03,05,07,09,11,13,15,17.
Total 4 cells x 4 repeats x 9 detectors = 144 detector-exposures; 36
(pointing,filter,detector) units. Exposure ids verified against
data/index/keys.tsv in 01_inventory.py before counting.
Pilot frames (census members; unplanted counts enter once via census
chunks; planted copies never enter rates): P1 = cell A _0001 wfi01 F062
r0100701001001003001_0001; P2 = cell D _0001 wfi01 F146
r0100701001001014002_0001. One pilot per filter/exposure-time class.

## Static-seed / searched-area exclusion (frozen; per cell-detector, 4 repeats)
Per (pointing,filter,detector) cell-unit, over its 4 subpixel repeat
detector-exposures:
(a) HOT/WARM: DQ bits 2048|4096 in ANY of the 4 (shared both signs);
(b) static-DNU: DQ&1 in >=3 of 4 (shared both signs);
(c) candidate-pixel persistence, sign-specific (real candidates for real
    clusters, inverted candidates for inverted clusters), sigB>=8:
    candidate pixel in >=3 of the 4 repeats of that cell-unit.
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c) AND it passes the saturation veto. Searched area per
detector-exposure/sign = valid_count - |union for that cell-unit/sign|;
rates use each sign's own pixel-seconds.
Limit stated: subpixel dithers shift sky position by ~1 px between repeats
while detector coordinates stay fixed, so detector-fixed seeds repeating
in >=3/4 are excluded; sky-fixed star cores that move in detector
coordinates between repeats (or between pointings/filters) are not caught
by (a)-(c). They are bounded by the COMPACT class, the inverted control
(which cannot subtract positive-only star light), the saturation veto, the
planted PSF arm and the pilot catalogue-star control.

## Rates, pooling rule, distributions, upper-bound rule (frozen)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * exptime) summed
over the group. Net = real_rate - inverted_rate; Poisson error from both
counts and per-sign areas. Headline groups ONLY: per cell (A/B/C/D) x class
(PAIR/TRACK/COMPACT), 12 cells. No rate, distribution or figure aggregate
pools across cells, filters or exposure times; per-detector and
per-exposure tables are reference rows within a cell only.
Reference groups: per (cell,detector) rates, per-exposure clean counts,
raw (non-net) rates, SINGLE/EXTENDED/low-peak tallies, saturation-vetoed
counts, per-detector-exposure areas.
UPPER-BOUND RULE (frozen now, before any track count): program 1007 is a
crowded Galactic strip field (the single-pixel census on this subsample
found catalogue rows within 2 px of a kept cluster at 0.49-1.25% against
0.003-0.009% shifted controls — quoted from muse_1007cosmic, measured
elsewhere). Residual positive star-core contamination is >=0 and the
inverted control cannot subtract it, so EVERY TRACK and PAIR headline rate
is quoted as an apparent net rate AND as an upper bound on the cosmic-ray
track/pair rate. Cells with net<=0 are upper bounds a fortiori. No
post-hoc cut may promote an apparent rate to a detection; COMPACT is the
contamination control and its rate is reported beside TRACK in every
headline table.
Distributions (real, inverted, net), per cell: npix 2..6 clean tallies by
class; elongation bins [<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix for npix3-6;
TRACK and PAIR orientation in 30-deg bins over [0,180). Raw SINGLE (>6 px
EXTENDED and low-peak tallies per cell. cm^2/s only if labelled nominal
10 um pitch; pixel-seconds primary (not used in headline).

## Planted recovery (frozen; pilot frames only, planted copies excluded from rates)
Shapes (offsets px): single; pair_h; pair_diag; line3_h; line3_diag;
line4_h; line4_diag; line6_h; line6_vert; L3; plus Moffat PSF arm
(FWHM 1.7 px, beta 2.5, peak sig 20/40). Amplitudes: equal per-pixel sig
12/20/40 x ERR for shapes (PSF arm 20/40 only). 40 positions per
(shape,sig) cell sought, centres >18 px apart, seed 20261214.
Two arms, both frozen now (bulgetracks Amendment A2 mechanics, adopted
before any pilot run here):
Arm1 SCI-add: sci2 = sci + sig*ERR at shape pixels (PSF: sig*ERR*profile
on 9x9 patch), at quiet positions (finite centre sigB<4, 7x7 finite,
max|sigB| in 7x7 <6, not HOT/WARM). Found positions are assigned
round-robin across (shape,sig) cells; the found count per cell is the
denominator (reported plainly, not padded).
Arm2 bg-adjusted: shape pixels set absolutely to bg128 + sig*ERR (PSF
patch set to bg128_patch + sig*ERR_patch*profile), at plain positions
(finite SCI/ERR, not HOT/WARM, no sigB quiet cut), same seed/assignment.
This measures detector logic alone, labelled as such, never folded into
rates. Fresh copy each arm; same positions within an arm.
Recovery = a headline-pool (2-6 px, peak>=12, sat-clean, not HOT/WARM)
cluster with a pixel within 1 px (Chebyshev) of the planted peak pixel;
class recorded (PAIR/TRACK/COMPACT/missed). Expected: straight lines ->
TRACK, pairs -> PAIR, PSF -> NOT TRACK, singles -> not headline, L3
reported as measured (no threshold may be changed after seeing data).

## Pilot catalogue-star control (frozen; pilot frames only)
On the unplanted pilot frames: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster (real sign, before
static exclusion, as in the deep/bulge siblings) if any cluster pixel lies
within 2 px (Chebyshev) of the row centre. Report, per pilot frame, bright
rows, rows with any match, matched cluster class mix, and TRACK fraction
among matched 3-6 px clusters. This bounds star-core -> TRACK leakage; it
does not remove census clusters and no census cluster is vetoed by
catalogue proximity. A census-wide catalogue-row association fraction is
NOT measured (stated as not checked).

## DQ recovery (frozen, PR923 definitions)
On clean real (and inverted) headline clusters, per cell and class:
any-pixel JUMP (DQ&4) fraction, peak-pixel JUMP, peak-pixel DNU (&1),
PERSISTENCE (32) and OUTLIER (128) fractions. Saturation (2) is the veto
above (vetoed counts reported). Latent-image test: not applicable (no sky
source claimed; events are detector clusters, static exclusion applied at
pixel level).

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching
is not applicable. Novelty = Skydex index/offline-validator dedup at
staging plus the checks above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## Amendment A1 — 2026-12-14 (mechanics only, after census completion)
The detached run_all chain exited after CENSUS_COMPLETE 144 with no
traceback in run_all.log (cause not checked; log ends at the census line,
no analyze output existed). Steps 04_analyze.py, 05_figures.py and
06_make_entry.py were rerun separately through the gated launcher on kurn
from the intact 144 census chunks; the scripts are unchanged. Figures
were then copied by hand into the entry directory before staging (the
entry generator does not copy figures; same manual step as the siblings).
No sample, detector threshold, exclusion, pooling or rate rule changed,
and no rate number influenced any choice.
