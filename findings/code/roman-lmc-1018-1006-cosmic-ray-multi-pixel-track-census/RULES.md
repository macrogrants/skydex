# RULES — muse_lmctracks: cosmic-ray multi-pixel track morphology census, LMC programs 1018/1006

Frozen 2026-12-14 BEFORE any L2 SCI pixel was counted for this task (only
exposure metadata / procedural sample lists from sibling folders were seen:
the muse_lmccosmic frozen sample ids for 1018/1006 and the muse_deepcosmictracks
detector/method files). Seen before freezing: AGENTS_COMMON.md on kurn,
progress.md tail and progress-muse.md tail, PLAN_BACKGROUND.md on kurn,
the muse_deepcosmictracks RULES.md/trackdetect.py (method materialized, census
not yet run there), and the muse_lmccosmic HANDOFF.md (sharp single-pixel
census on these same frames, contamination-dominated result). Amendments
after this file must be dated with reason; pilot frames are excluded from
all rates.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable, crowded field
- PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`, 1049/1084 F158)
  is a SINGLE-PIXEL sharp-seed census: every kept cluster is 1 px and planted
  pairs/triples recover 0/40 BY CONSTRUCTION. muse_deepcosmictracks is the
  multi-pixel (2-6 px) morphology complement in the sparse deep fields
  1049/1062/1084 (no census counts existed there at freeze time).
- muse_lmccosmic (LMC 1018/1006, same 216 frames) repeats the PR923
  single-pixel detector here and found a contamination-dominated net
  (faint-star cores; exact-pixel repeat exclusion barely removes sky because
  star cores drift >1 px between repeats). Its kept clusters are all 1 px.
- THIS task is track/cluster MORPHOLOGY on the LMC frames and nothing else:
  2-6 px connected clusters above sigB>=8 with peak>=12, classified PAIR /
  TRACK (elongated, straight) / COMPACT by second moments, with per-stratum
  rates by class. No LMC track-morphology product exists in any sibling
  folder or Skydex entry (grep 2026-12-14: LMC cosmic folder is the
  single-pixel census; Skydex index cosmic entries are single-pixel rates).
  If such a product is found later, stop and report instead of proceeding.
- CROWDED-FIELD WARNING (mandatory control statement): in the LMC, star and
  galaxy cores are a positive-source population present ONLY in the real
  arm. The inverted control therefore does NOT bound star-core leakage, and
  a real-minus-inverted TRACK "excess" can be wholly stars. Star-core
  contamination is bounded here only by the frozen controls below
  (saturation veto, exact and dilated repeat-persistence exclusions, the
  COMPACT class reported alongside every TRACK cell, the planted PSF arm,
  and the pilot catalogue-star control). No TRACK cell is called a clean
  cosmic-ray rate unless its net is positive under BOTH the exact and the
  dilated persistence exclusion (contamination rule below).

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import and
in shell env. ALL compute on kurn only; no Mac compute (Mac only transports
text files and views figures). Own folders only: code/muse_lmctracks/,
work/muse_lmctracks/, skydex/muse_lmctracks/. No git/PRs. Other agents'
files read-only. L2 arrays fetched by ASDF range reads where possible
(full-file fallback parsed then deleted); no calibrated file retained.
Retained per detector-exposure: cluster/seed/DQ tables only (npz).

## Frozen multi-pixel detector (verbatim from muse_deepcosmictracks TRACKDETECT)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below).
Maps: bg128 = median of 128x128 block; excB = SCI - bg128; sigB = excB/ERR.
Candidate pixels (per sign): real sigB>=8; inverted control -sigB>=8 from
the SAME maps. Clusters: 8-connected candidate pixels. Tallies recorded for
npix=1 (SINGLE) and npix>6 (EXTENDED, excluded from headline classes) and
for 2-6 px clusters with peak sigB<12 (low-peak tally, not headline).
HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific).
Morphology per headline cluster (weights w_i = sign-specific excB>0):
weighted centroid/covariance; eigenvalues l1>=l2; elongation = sqrt(l1/l2)
(99.0 if l2<=1e-12); perp_rms = sqrt(l2); position angle in degrees mapped
to [0,180) (PAIR: separation-vector angle, mod 180). Also recorded: npix,
peak/second sigB, sum sigB, peak (y,x), DQ bits (sat any &2, jump any &4,
jump peak, DNU peak &1, persist &32, outlier &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline clusters with any pixel DQ&2 are excluded
from clean rates and tallied separately (saturated-star bleed cores).

## Exposure selection (frozen; identical frames to muse_lmccosmic, different observable)
216 detector-exposures, three strata, each stratum x detector has 4 repeats:
- A: 1018 epoch 2026-11-17, F146: r0101801003001001002_0001,
  r0101801003001001003_0001, r0101801003001001004_0001,
  r0101801003001001005_0001 x wfi01-18 = 72 det-exp.
- B: 1018 epoch 2026-11-29, F146: r0101802001001001001_0001 .. 
  r0101802001001001004_0001 x wfi01-18 = 72 det-exp.
- C: 1006 mosaic step 1, 2026-11-09, one exposure per filter x wfi01-18:
  F062 r0100601001001002001_0001, F106 r0100601001001003001_0001,
  F146 r0100601001001007001_0001, F213 r0100601001001001001_0001 = 72 det-exp.
  The four filters are the repeats (same pointing to <0.3 px per the
  muse_lmccosmic header check); a star core repeats across filters.
Run order A, C, B (as muse_lmccosmic). Pilot frames (excluded from rates):
1018A r0101801003001001002_0001 wfi01 F146; 1006 r0100601001001007001_0001
wfi01 F146 (both also in the census sample; pilot planting is on copies).

## Static-seed / searched-area exclusions and star-core controls (frozen)
Per stratum and detector, over that stratum's 4 repeat det-exposures
(a, b shared both signs; c sign-specific, candidate pixels sigB>=8):
(a) HOT/WARM: DQ bits 2048|4096 in ANY of the 4 repeats;
(b) static-DNU: DQ&1 in >=3 of 4 repeats;
(c) candidate-pixel persistence in >=3 of 4 repeats (sign-specific).
Two frozen variants:
- EXACT (primary): union = a|b|c, exact pixel coordinates.
- DILATED (co-required sensitivity): union = a|b|dilate2(c), where dilate2
  is Chebyshev dilation by 2 px (5x5 structuring element), covering the
  few-pixel pointing drift between repeats that muse_lmccosmic measured.
A cluster is clean iff NO cluster pixel is in its sign-specific union AND
it passes the saturation veto. Searched area per det-exp/sign/variant =
valid_count - |union|. Rates use each sign's own pixel-seconds.
CONTAMINATION RULE (frozen): a headline cell is reported as a positive
TRACK/PAIR/COMPACT net rate ONLY if net>0 under BOTH variants; otherwise
it is an UPPER BOUND (exact) / contamination-dominated cell and is stated
so, with both variant counts printed. No post-hoc cut may rescue a cell.
Further mandatory crowded-field controls, all reported in the entry:
COMPACT class beside every TRACK cell (star-core control population);
the inverted control (bounds noise/DQ symmetric populations, explicitly
NOT stars); the pilot catalogue-star control (next section, pilot frames
only); the planted PSF arm (PSF cores must not classify TRACK).

## Rates, pooling rule, distributions (frozen)
Rate per 10^6 pixel-seconds per sign = N/(searched_pix*exptime) summed over
the group; net = real - inverted; Poisson error from both counts and areas.
Headline groups (never pooled across strata/filters/epochs): A (1018 epA
F146, 2026-11-17), B (1018 epB F146, 2026-11-29), C-F062, C-F106, C-F146,
C-F213 (1006, 2026-11-09) — 6 groups x {PAIR,TRACK,COMPACT} x {EXACT,DILATED}.
Also reported (reference, EXACT): per-detector cells, raw (non-net) rates,
SINGLE/EXTENDED/low-peak tallies, saturation-vetoed counts, DQ fractions
on clean real clusters (JUMP any/peak, DNU peak, PERSIST, OUTLIER).
Distributions (EXACT clean, real/inverted/net): npix 2..6 tallies per group;
elongation bins [<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix per group; TRACK and
PAIR orientation in 30-deg bins over [0,180) per group. cm^2/s only if
labelled nominal 10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot frames only, excluded from rates)
On each pilot frame copy: shapes single; pair_h; pair_diag; line3_h;
line3_diag; line4_h; line4_diag; line6_h; line6_vert; L3; plus a Moffat PSF
arm (FWHM 1.7 px, peak sig 20/40). Amplitudes: equal per-pixel sig 12/20/40
x ERR (PSF arm 20/40 only). 40 positions per (shape,sig) cell sought, quiet
(finite, sigB<4 at centre, not HOT/WARM, 7x7 finite, |sigB|<6 in 7x7,
centres >18 px apart, seed 20261214). MECHANICS (frozen before counting):
the LMC is crowded, so if the quiet-position pool is exhausted before
1,600 positions, cells are planted in the fixed shape/sigma order with the
positions available and per-cell denominators are the planted counts
(reported); no position is planted on a non-quiet pixel to reach 40.
Recovery = a headline-pool (2-6 px, peak>=12, sat-clean, not HOT/WARM)
cluster with a pixel within 1 px of the planted peak pixel; class recorded.
Expected: straight lines -> TRACK, pairs -> PAIR, PSF -> NOT TRACK.
Report per cell and per pilot frame; NOT folded into rates.

## Pilot catalogue-star control (frozen; pilot frames only)
On the unplanted pilot frames: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster if any cluster pixel
lies within 2 px (Chebyshev) of the row centre. Report per pilot frame:
bright rows, fraction with any headline-pool match, matched class mix
(counts and TRACK fraction among matched 3-6 px clusters). This is the
direct star-core -> TRACK leakage bound in this crowded field; it does
not remove census clusters.

## DQ recovery / latent test
On clean real headline clusters: any-pixel JUMP (DQ&4) fraction, peak JUMP,
peak DNU (&1), PERSISTENCE (32), OUTLIER (128); same inverted. Saturation
(2) is the veto above (vetoed counts reported). Latent-image test: not
applicable to a detector census (no sky source claimed; stated in entry).

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching
is not applicable. Novelty = Skydex index/offline-validator dedup at staging
plus the audit above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## Amendment A1 (2026-12-14, before any pixel counting; mechanics only)
The first inventory run failed with 108 missing L2 keys: the repeat ids in
the frozen list above were mis-transcribed (the repeat index is the digit
before _0001, e.g. r0101801003001001003_0001, not a _0003 suffix). No L2
pixel had been counted (inventory reads keys.tsv only). The ids above are
corrected to the exact muse_lmccosmic chunk ids verified against
data/index/keys.tsv. Sample, strata and all thresholds unchanged.
