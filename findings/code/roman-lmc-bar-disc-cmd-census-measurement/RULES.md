# muse_lmcbar frozen rules — frozen 2026-12-12, BEFORE any regional CMD box was counted

## Novelty gate (checked first, 2026-12-12; stop-if-duplicate rule applied)
No LMC bar / bar-vs-disc / density-asymmetry entry was found, so this census proceeds.
Searches (2026-12-12): grep of skydex/muse_lmc* and muse_bar* entry/code text and
work RULES/HANDOFF files for lmcbar / LMC bar / bar-vs-disc / density-asymmetry
(targeted text files; a first over-broad binary grep was killed and replaced by this
targeted scan); grep of progress-muse.md (only hit is the Wave-15 launch line naming
this task); grep of work/skydex_index/findings.csv for LMC entries.
Closest distinct work, with boundaries:
- muse_lmcrgb (PR 940, merged): WHOLE-FIELD LMC RGB/AGB CMD census (red box G below),
  no bar/disc regions, no rotated control, no regional fractions. Reused READ-ONLY.
- muse_lmchb: WHOLE-FIELD LMC horizontal-branch CMD census (box H below, incl. the
  frozen red-edge partition), no bar/disc regions. Reused READ-ONLY.
- muse_lmcclusters (PR 899) / muse_oldclusters (PR 881): single-band 1018 point-source
  DENSITY cluster searches; they mention a bar density gradient only as a caveat in
  their controls (work/muse_lmcclusters/RULES.md Amendment A1) and make no CMD
  bar-vs-disc census. Not duplicates.
- muse_barredgalaxies / muse_barfrac (PR 905): barred-galaxy census in OTHER deep
  fields (galaxy morphology), not the LMC stellar bar. Not duplicates.
- muse_lmcbe, muse_lmcmira, muse_lmcrrlyr, muse_crowding (PR 898),
  muse_lmcclusters, muse_oldclusters: hot-star candidates, bright-red trends,
  RR Lyrae periods, completeness injections, single-band cluster density —
  none makes a regional bar-vs-disc density/population-fraction measurement.
If a duplicate LMC bar/density-asymmetry entry is found later, stop and hand off.

## Step-zero audit (00_stepzero.py; density/geometry aggregates only, seen before freezing)
Provenance of matched flow: READ-ONLY reuse of work/muse_lmcrgb/matched_all.parquet
(lmcmira positional 1018 epoch join + lmcvar 1006 eight-filter colours on date-B sid;
never joined across dates), exactly as muse_lmchb. No lmcrgb/lmchb file is edited.
- 1018: 865 exposures, ALL F146 (2026-11-17 217; 2026-11-29/30 648). No colour alone.
- 1006: 8 filters; visit 01001001 idx 047 pointing (lmcbe/lmcrgb/lmchb choice),
  colours 2026-11-09/10, about 8-20 d before 1018; not simultaneous (stated limit).
- Matched: 1861129 date-B rows; 815526 common; 745251 common-valid (n1>=150, n2>=450);
  Tier P parent (below) 639434; Tier S parent 684535. Reproduced in stepzero.
- Footprint (Tier P positions): RA 79.5186-80.9851, Dec -69.9698..-69.1568;
  about C_lit (below) r median 0.397 deg, q95 0.589, max 0.664 deg.
  About field centre (80.3472,-69.5552) max r 0.422 deg (as prior censuses).
- Second moments of Tier P positions give PA_mom 7-18 deg, q_mom 0.39-0.58 depending
  on centre/radius cut. This is FOOTPRINT-dominated (the field is elongated roughly
  N-S on the sky) and is explicitly NOT adopted as the bar PA. Bar PA/q below come
  from literature aggregates only (provenance stated), as the brief requires.
- Coarse density grid (0.05 deg, parent P only): densest cell north of field centre;
  grid-hull areas in RA/Dec coordinates overstate sky area by 1/cos(dec) and prior
  censuses labelled them approximate — this census therefore computes hull areas in
  PROJECTED sky coordinates (dx = dRA*cos(dec0), dy = dDec), still labelled approx.
- Candidate operational ellipses (parent-P counts ONLY, all colours; no CMD box):
  C_lit, PA 121.26, q 0.54: a=0.25 bar 72767 vs rotated(+90) 33439;
  a=0.35 bar 151932 vs rotated 72789; a=0.50 bar 345380 vs rotated 178400;
  literature a=2.46 deg contains the whole field (639434 both orientations).
  These parent counts (density step-zero only) motivate a_op=0.35 deg below.
  No RGB/HB/RC count by region was made before this freeze.
- Saturation (measured in prior censuses, read-only tables reprinted in stepzero):
  both-epoch sat<=0.2 fraction is 0.000 at mean F146 <17.5, 0.005 at 17.5-18.0,
  0.804 at 18.0-18.5 (lmcrgb by F146); by F158 (lmchb): 0.035 at 17.5-18.0,
  0.929 at 18.0-18.5, 0.993-0.996 at 18.5-20.5. The brief's tier rule is adopted:
  1018 saturates brightward of F158 about 17.5-18; ONLY unsaturated Tier P is
  used for any claim. Tier S is a diagnostic with saturated fractions attached.

## Frozen geometry (provenance stated; no regional CMD tuning)
- Centre C_lit = (80.8958, -69.7561) = 5h23m35s, -69deg45m22s, the standard LMC
  centre aggregate (consistent with the in-repo SIMBAD cone centre (80.9,-69.75)
  in code/lmc/08_crossmatch.py). Literature centres vary by ~0.1-0.3 deg; a
  field-centre sensitivity (80.3472,-69.5552, as in lmcrgb/lmchb annuli) is frozen
  below as descriptive, not primary.
- Bar ellipse PA/q from literature aggregate: Jimenez-Arranz et al. 2024
  (Gaia DR3 completeness-corrected red-clump map, via the published abstract/table):
  PA_bar = 121.26 +/- 0.21 deg (east of north), axis ratio q = 0.54 +/- 0.03,
  semimajor axis 2.13 kpc. At DM 18.48 (49.7 kpc) 2.13 kpc = 2.46 deg, which
  contains this whole field (stepzero), so the FULL literature ellipse cannot
  discriminate bar from disc inside 1018/1006. The literature bar is also offset
  0.76 kpc from the outer-disc centre (same source); this census does NOT model
  that offset (stated limitation, no offset direction adopted).
- Operational central-bar ellipse (frozen, labelled operational not full-bar):
  centre C_lit, PA = 121.26 deg, q = 0.54, semimajor a_op = 0.35 deg, semiminor
  b_op = 0.189 deg. Coordinates: with x = (RA-RA0)*cos(dec0), y = Dec-Dec0 (deg),
  u = x*sin(PA) + y*cos(PA) (along bar major axis), v = x*cos(PA) - y*sin(PA);
  rho = sqrt((u/a_op)^2 + (v/b_op)^2). Bar region R_bar: rho <= 1.
  Sensitivity scales a_op = 0.25 and 0.50 deg (same PA/q/centre) are descriptive.
- Rotated control (primary): same ellipse with PA+90 = 211.26 deg about C_lit
  (R_rot90). Descriptive: PA+45 and PA+135.
- Disc annuli (primary): circular about C_lit, r in [0,0.15), [0.15,0.30),
  [0.30,0.45), [0.45,0.60), [0.60,inf) deg.
- Elliptical annuli (bar PA, a_op scale): rho in [0,1], (1,1.5], (1.5,2.5], >2.5.
- Azimuth sectors (density-asymmetry diagnostic): C_lit, r in [0.15,0.60) deg,
  8 sectors of PA (east of north) 0-45, ..., 315-360 deg.
- Field-centre annuli (descriptive, prior-census centre): (80.3472,-69.5552),
  r <0.15, 0.15-0.25, 0.25-0.35, >0.35 deg.
- Areas: projected convex-hull grid (0.01 deg cells in x/y about C_lit, hull of
  Tier P positions) intersected with each region; labelled approximate (detector
  gaps inflate hull area). Geometric region area and hull-coverage fraction are
  also tabulated so truncation by the footprint is visible. Densities are
  counts / hull-intersected area, labelled approximate.

## Frozen tiers and CMD boxes (read-only reuse of prior LMC censuses)
- Tier P (primary, unsaturated; ONLY tier used for claims): common-valid +
  finite F106/F129/F158 sn>=10 + sharpness 0.35-1.10 + sat1<=0.2 AND sat2<=0.2 +
  18.0<=m_F158<=23.0. (639434 in stepzero.)
- Tier S (diagnostic only): same parent WITHOUT sat cut and WITHOUT the
  m_F158 18-23 boundary; reported per region with saturated fraction; no Tier S
  star/region is claimed as a measured population.
- Box G (RGB/lower-giant, muse_lmcrgb frozen): F106-F158 0.15..0.70 AND
  F129-F158 0.08..0.45 (inside Tier P mag range). Fraction denominator: Tier P
  parent in region.
- Box H (HB, muse_lmchb frozen): m_F158 18.5-20.5 AND F106-F158 -0.65..+0.15 AND
  F129-F158 -0.38..+0.10. Fraction denominator: Tier P in HB mag window in region.
- RC-like slices (NOT pure red clump; near-IR loci overlap, stated):
  (i) H_rededge = in H AND F106-F158 >= 0.0 — the exact lmchb frozen red-edge
      partition (its red-clump/lower-RGB locus part); denominator as H.
  (ii) RC_core_slice (operational, frozen here before counting): Tier P AND
      m_F158 18.0-19.0 AND F106-F158 0.05..0.35 AND F129-F158 0.00..0.25;
      denominator: Tier P with m_F158 18.0-19.0 in region. Called a slice only.
- No other box is introduced after seeing regional counts. Purity is not claimed
  for G/H/RC-like slices (lmcrgb/lmchb locus-overlap lessons carried over).

## Frozen measurements (01_census.py) and controls
Per region (all frozen regions above): n_parentP, hull area, approx parent
density, n_G/frac_G, n_H/frac_H_inwindow, n_Hrededge, n_RCcore/frac, median
m_F158 and median colours of the Tier P parent in region, Tier S equivalents
with saturated fraction, and shifted-box counts (below) in the same region.
Primary comparison (frozen): R_bar vs R_rot90 — fraction differences for
G/H/H_rededge/RC_core with binomial SE and z, and parent density ratio with
Poisson log-ratio error. Secondary: annulus/sector fractions vs field-wide
constant fraction, chi-square deviation test (dof = bins_used-1) labelled a
deviation diagnostic, as in lmchb (magnitude-mix/footprint differ per bin).
Controls, same parent/tiers:
- G shifted +-0.30 in F106 bounds (F129 unchanged); H shifted +-0.30 likewise.
- H mag-shift +2.0 (20.5-22.5, disjoint); red mirror for H (F106 0.15..0.95,
  F129 0.10..0.50, mag 18.5-20.5); blue mirror for G (-0.70..-0.15, -0.45..-0.08).
- Per-detector tables: for each detector, n_parentP and in-region counts/
  fractions for R_bar and R_rot90 (detectors are spatial tiles; this table
  exposes footprint confounding rather than removing it).
- No completeness correction (PR898 read-only caveat scale only, as prior).
- No pixel verification / latent test: catalogue census, no individual claims,
  multi-epoch medians over >=150+450 exposures.

## Draft/staging (frozen)
Measurement entry, no new-object claims. House credit EXACTLY as briefed:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
Staging at most 95 files, under 4 MB total, at most 500 KB per file, at most
150 KB per image, short_description at most 120 chars; staging script fails on
either limit and on leftover local paths (if-grep-then-exit form), with
planted-bad-file proof in a scratch dry run; offline validator recorded.
No git/PRs/publishing by this agent. Own folders ONLY:
code/muse_lmcbar/, work/muse_lmcbar/, skydex/muse_lmcbar/.

## Amendments
None at freeze (2026-12-12). Any later change appended dated, with what had
been seen before the change.

## Amendment A1, 2026-12-12 (after primary census 01_census.py; descriptive only)
Seen before this amendment: primary bar-vs-rot90 results — parent density ratio
(hull approx) 1.45 bar/rot90 but rot45 density higher than bar; H fraction
bar 0.8372 vs rot90 0.8338 (z=0.76); G fraction bar 0.0147 vs rot90 0.0211 and
RC/Hred fractions lower in bar at formal |z|>8; disc-annulus G fraction falls
from 0.0252 (r<0.15 about C_lit) to 0.0052 (0.30-0.45) and RC fraction from
0.618 to ~0.34-0.41; azimuth sectors 045-180 deg about C_lit are empty in the
footprint. Frozen boxes/regions/tiers are unchanged. Added descriptive
diagnostic only (01b_matched.py): bar vs rot90 fractions WITHIN the same
circular annuli about C_lit, to test whether the primary fraction differences
are radial-distribution effects. No new primary claim or box is introduced;
results are labelled sensitivity/diagnostic in the entry and tables.
