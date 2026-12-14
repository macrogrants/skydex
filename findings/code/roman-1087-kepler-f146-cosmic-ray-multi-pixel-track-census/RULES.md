# RULES — muse_keptracks: cosmic-ray multi-pixel track morphology census, Kepler tile 1087

Frozen 2026-12-14 BEFORE any L2 SCI pixel was counted for this task (only
exposure metadata / procedural sample lists from sibling folders were seen:
the muse_kepcosmic PR1411 main sample + its published per-date rates).
Seen before freezing: AGENTS_COMMON.md, progress.md tail, PLAN_BACKGROUND.md
on kurn, the muse_deepcosmictracks method materialized on kurn (trackdetect.py,
02_pilot_planted.py, 03_census.py, 04_analyze.py, RULES.md therein) and the
muse_kepcosmic (PR1411) RULES/sample/HANDOFF. Amendments after this file must
be dated with reason; pilot planted/star analyses are on copies/diagnostics
and never change a census count.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable
- PR1411 (muse_kepcosmic, roman-1087-kepler-f146-cosmic-ray-sharp-pixel-rate)
  is a SINGLE-PIXEL sharp-seed census on this same 1087 F146 sample: local
  max, sigN/sigB>=12, neigh_max_ratio<=0.35, sum3<=1.90, sum5<=2.40. It states
  itself: every kept cluster is 1 px, planted equal-brightness pairs/triples
  recover 0/40 BY CONSTRUCTION.
- PR923 (muse_cosmicrate, deep fields 1049/1084) is the same single-pixel
  detector on other programs.
- muse_deepcosmictracks (deep fields 1049/1062/1084) freezes the complementary
  multi-pixel detector copied here verbatim (trackdetect.py): sigB>=8 candidate
  pixels, 8-connected clusters, headline pool 2-6 px peak>=12, second-moment
  elongation/perp-RMS/orientation, PAIR/TRACK/COMPACT classes. Its sample is
  disjoint from program 1087 (no 1087 frame in its 504 det-exp).
- THIS task applies that frozen multi-pixel detector to Kepler tile 1087 only.
  No 1087 multi-pixel track/cluster morphology product exists in any sibling
  folder or Skydex entry (grep of skydex_repo/findings 2026-12-14: no
  1087 multi-pixel/elongation entry; code/muse_* cosmic folders contain no
  elongation/orientation code except muse_deepcosmictracks, disjoint sample).
  If such a product is found later, stop and report instead of proceeding.
- Det-exp overlap with PR1411 is BY DESIGN (same frames, different observable);
  no PR1411 number is pooled into a headline here; PR1411 rates are quoted for
  reference only.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker at
load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import and
in shell env. ALL compute on kurn only; no Mac compute. Own folders only:
code/muse_keptracks/, work/muse_keptracks/, skydex/muse_keptracks/. No
git/PRs. Other agents' files read-only. L2 arrays fetched by ASDF range reads
where possible (full-file fallback parsed then deleted); no calibrated file
retained. Retained per detector-exposure: cluster/seed/DQ tables only (npz).

## Frozen multi-pixel detector (verbatim muse_deepcosmictracks trackdetect.py)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded at candidate stage. No
DQ-bit exclusion at candidate stage (DQ read afterwards; saturation below).
Maps: bg128 = median of 128x128 block; excB = SCI - bg128; sigB = excB/ERR.
Candidate pixels (per sign): real sigB>=8; inverted control -sigB>=8 from the
SAME maps (sign-flipped control). Clusters: 8-connected candidate pixels.
Tallies recorded for npix=1 (SINGLE) and npix>6 (EXTENDED, excluded from
headline) and for 2-6 px clusters with peak sigB<12 (low-peak tally).
HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific).
Morphology per headline cluster (weights w_i = sign-specific excB>0):
weighted centroid/covariance of pixel (x,y); eigenvalues l1>=l2;
elongation = sqrt(l1/l2) (99.0 if l2<=1e-12); perp_rms = sqrt(l2);
position angle = 0.5*atan2(2Cxy, Cxx-Cyy) in degrees mapped to [0,180)
(for PAIR: angle of the separation vector, mod 180). Also recorded: npix,
peak sigB, second-pixel sigB, sum sigB, peak (y,x), DQ bits (sat any &2,
jump any &4, jump peak, DNU peak &1, persist peak &32, outlier peak &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline clusters with any pixel DQ&2 are excluded
from clean rates and tallied separately.

## Exposure selection (frozen; identical frames to PR1411 main sample)
Program 1087 F146, 28.46223 s, all 18 detectors, 4 exposures = 72 det-exp,
every detector exactly 4 times (2 per date):
- 2026-10-09: r0108701001001001001_0001, r0108701001001001001_0002
  (target 283.88,43.28)
- 2026-11-03: r0108702029001001012_0001, r0108702029001001012_0002
  (target 282.74,46.04; closest other-date tile, ~3 deg; no same-tile
  revisit exists — PR1411 Amendment A0)
Pilot frame (planted/star diagnostics on copies; the unplanted det-exp
r0108701001001001001_0001 wfi01 remains in the census because the planted
test runs on an in-memory copy and touches no census pixel):
r0108701001001001001_0001 wfi01 F146.

## Static-seed / searched-area exclusion (frozen, sibling-adapted)
Per detector, over its 4 det-exp in the sample (PR1411/windows, sign-specific
seeds at the multi-pixel threshold sigB>=8):
(a) HOT/WARM: DQ bits 2048|4096 in ANY det-exp (shared both signs);
(b) static-DNU: DQ&1 in >=3 of the 4 det-exp (shared both signs);
(c) candidate-pixel persistence, sign-specific: seed (sigB>=8 for real,
    -sigB>=8 for inverted) in >=3 of the 4 det-exp of that detector.
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c) AND it passes the saturation veto. Clusters removed by the union
(static-vetoed) and by saturation are tallied separately per sign/class.
Searched area per det-exp/sign = valid_count summed minus |union| for that
det-exp (sign-specific union; valid_count per trackdetect.py).
Limit stated: sky-fixed star cores that move in detector coords between the
two non-co-pointed dates are not caught by (c); they are bounded by the
COMPACT class, the inverted control, the saturation veto, the planted PSF
arm and the pilot catalogue-star control.

## Rates, pooling rule, distributions (frozen)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * exptime) summed
over the group. Net = real - inverted; Poisson error from both counts and
areas. Headline groups: per (date) for PAIR/TRACK/COMPACT if the two dates'
net rates differ by |z|>=3 for that class (frozen pooling rule, applied per
class; else pooled). Also reported (reference): per (date,detector) cells,
per detector pooled over dates by morphology class, raw (non-net) rates,
SINGLE/EXTENDED/low-peak tallies, static-vetoed and saturation-vetoed counts.
Contamination rule: any headline cell with net<=0 is reported as an UPPER
BOUND on that class, no post-hoc cut. Distributions (real, inverted, net):
npix 2..6 tallies; for npix3-6: elongation bins [<1.5,1.5-1.8,1.8-2.5,>=2.5]
x npix; TRACK orientation in 30-deg bins over [0,180); PAIR orientation
likewise. cm^2/s only if labelled nominal 10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot frame copy only)
Shapes (offsets in px): single; pair_h; pair_diag; line3_h; line3_diag;
line4_h; line4_diag; line6_h; line6_vert; L3; plus a Moffat PSF arm
(FWHM 1.7 px, peak sig 20/40). Amplitudes: equal per-pixel sig 12/20/40 x ERR
for the shapes (PSF arm 20/40 only). 40 positions per (shape,sig) cell, quiet
(finite, sigB<4, not HOT/WARM, 7x7 finite, centres >18 px apart, seed
20261214). Recovery = a headline-pool (2-6 px, peak>=12, sat-clean) cluster
with a pixel within 1 px of the planted peak pixel; class recorded
(PAIR/TRACK/COMPACT/EXTENDED-tally/MISS). Expected: straight lines -> TRACK,
pairs -> PAIR, PSF -> NOT TRACK. Report per cell; NOT folded into rates.
The L3 class is reported as measured; no threshold may change after seeing
census data.

## Pilot catalogue-star control (frozen; pilot frame only)
On the unplanted pilot frame: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster if any cluster pixel
lies within 2 px (Chebyshev) of the row centre. Report the class mix of
matched clusters (TRACK fraction among 3-6 px matches) and the fraction of
bright rows with any headline-pool match. Bounds star-core -> TRACK leakage
in this field; does not remove census clusters.

## DQ recovery (frozen)
On clean real headline clusters: any-pixel JUMP (DQ&4) fraction, peak-pixel
JUMP, peak-pixel DNU (&1), PERSISTENCE (32) and OUTLIER (128) fractions;
same for inverted. Saturation (2) is the veto above (reported as vetoed
counts). Latent-image test: not applicable (detector census, no sky source
claimed; static exclusion applied at pixel level).

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching is
not applicable. Novelty = Skydex index/offline-validator dedup at staging
plus the grep audit above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
