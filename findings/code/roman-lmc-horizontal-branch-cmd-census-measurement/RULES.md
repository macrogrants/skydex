# muse_lmchb frozen rules - frozen 2026-12-12, BEFORE any HB CMD box was counted

## Novelty (checked first, 2026-12-12; stop-if-duplicate rule applied)
No duplicate Roman LMC horizontal-branch CMD census was found: grep of
skydex/muse entries and progress-muse.md for horizontal-branch/HB census
finds only a blue-HB-like colour slice for stellar-stream searches in deep
fields 1049/1062/1084 (muse_streams, not the LMC field, no HB counts).
Closest distinct work, with boundaries:
- muse_lmcrgb (PR 940, merged): LMC RGB/AGB CMD census with a RED box
  (F106-F158 0.15-0.70, F129-F158 0.08-0.45). Disjoint in colour from the
  HB box below (upper edge F106-F158 +0.15 touches only at the boundary,
  and the HB box also requires F129-F158 at most +0.10 vs lmcrgb at least
  +0.08, so a narrow overlap strip exists in colour space only; the mag
  windows and science target differ). Its saturation/PR940 lessons and
  matched flow are reused READ-ONLY, stated in provenance. No HB counts
  were made by lmcrgb.
- muse_lmcbe: hot-star (blue F062-F158 at most 0) IR-excess/Be-proxy
  candidate box in the same 1006x1018 field, with per-source significance
  and pixel checks. No HB CMD census, no per-mag/colour HB counts, no
  radial HB profile. Boundaries stated; HB counts here are a census, not
  Be candidates, and no source here is claimed as a Be star.
- muse_lmcmira (PR 933 queue): cross-epoch long-trend search for bright-red
  stars in 1018 using 1006 colours; unsaturated bright-red parent collapses
  to 55 stars (F146 below 18 saturated). No CMD census. Its saturation
  lesson is adopted as a measured audit below, not assumed.
- muse_lmcrrlyr (separate, running wave-10/11): RR Lyrae PERIOD search in
  program 1018 inside an HB-like mag/colour pool (F146 19.0-20.6,
  F062-F158 -0.90..+0.30). This census does NOT claim RR Lyrae periods,
  classifications or variability. It only counts sources in the frozen HB
  CMD box, defines a descriptive RR-strip subset, and reports the OGLE
  RR Lyrae overlap fraction as a control. Any period/variable claim
  belongs to lmcrrlyr / lmcvar, not here.
- muse_lmcclusters (PR 899) / muse_oldclusters (PR 881): single-band 1018
  point-source DENSITY cluster searches; no colour, no HB CMD census.
- muse_crowding (PR 898): completeness vs crowding in 1018 (catalogue+pixel
  injections). Used READ-ONLY as a completeness caveat scale, not redone
  and not applied as a correction (different sample: 1006 colours here).
If a duplicate Roman LMC HB CMD census is found later, stop and hand off.

## Step-zero audit (00_stepzero.py; aggregates only, seen before freezing)
Provenance of the matched flow: READ-ONLY reuse of
work/muse_lmcrgb/matched_all.parquet, which muse_lmcrgb built from
work/muse_lmcmira/epochs_all.parquet (1018 per-date epoch means joined
positionally per detector; sid is the date-B row index, lmcmira Amendment
A1, never joined across dates by sid) joined to work/lmcvar/colors.parquet
(program-1006 eight-filter magnitudes and S/N on (det, sid=date-B)). No
lmcrgb file is edited; matched_all is read, never written, by this agent.
- Program 1018: 865 exposures, ALL F146 (data/index/exposures_1018.csv:
  2026-11-17 217, 2026-11-29 19, 2026-11-30 629; median target
  (80.3472,-69.5552)). 1018 L4 _cat by filter (lmcrgb stepzero audit,
  read-only): f146=101345, nothing else. 1018 alone gives NO colour.
- Program 1006: 8 filters in every pointing (17082-17083 L4 cats/filter).
  Colours must come from 1006. Pointing as lmcbe/lmcrgb: visit 01001001
  idx 047, centroid (80.4038,-69.5607); exposure starts 2026-11-09T13:27
  to 2026-11-10T00:29. Colours precede 1018 by about 8-20 d and are not
  simultaneous within 1006 (hours span); stated limitation. RR Lyrae
  colours from sparse 1006 epochs are therefore phase-smeared (broad).
- Matched sample (lmcrgb matched_all, read-only): 1861129 date-B rows;
  815526 common (finite epoch means both 1018 dates); 745251 common-valid
  (n1 at least 150 valid date-A and n2 at least 450 valid date-B epochs);
  Tier P parent (below, F158 18-23) 639434. Flow reproduced in stepzero.
- Saturation MEASURED for the HB window (verify-from-lmcrgb instruction):
  (a) lmcrgb saturation_by_mag.csv (READ-ONLY), common_valid by mean1018
  F146: both-epoch sat at most 0.2 fraction 0.991 at 18.5-19.0, 0.993 at
  19.0-19.5, 0.993 at 19.5-20.0, 0.992 at 20.0-20.5 (vs 0.000 below 17.5
  and 0.005 at 17.5-18.0: the lmcmira/lmcrgb bright-star lesson).
  (b) lmcrgb colour_completeness_by_mag.csv (READ-ONLY) by m_f158:
  bothsat_le02 = 0.995 at 18.5-19.0, 0.996 at 19.0-19.5, 0.994 at
  19.5-20.0, 0.993 at 20.0-20.5; sn10 finite F106/F129/F158 =
  0.998-0.999 there. (c) Recomputed in this stepzero from matched_all
  (saturation_hbwindow_by_mag.csv): same numbers (0.993-0.996 in
  18.5-20.5). CONCLUSION: the HB window at F158 about 19-20 IS
  unsaturated (>=99% both-epoch unsaturated in the valid sample),
  unlike the bright RGB/AGB regime. Per-star sat1/sat2 at most 0.2 is
  still required in Tier P. Saturation in 1006 exposures is NOT directly
  measured (colors.parquet has no saturation flag); per-star 1018 sat
  fractions plus the F158 window are the stated proxy.
- OGLE RR Lyrae calibration (lmcrgb ogle_control_quantiles.csv,
  READ-ONLY; 1as offset-corrected match to common rows): ext 1894,
  matched 397, both-unsaturated fraction 0.962, m_f158 q05/med/q95 =
  19.15/19.58/20.01, i.e. M_F158 at LMC DM 18.48 = 0.67/1.10/1.53.
  F106-F158 med -0.296 (q05 -0.498, q95 +0.043); F129-F158 med -0.150
  (q05 -0.237, q95 +0.045); F062-F158 med -0.196 (q05 -0.674, q95 +0.447,
  broad: sparse epochs of a variable).
- Planck model colours (lmcrgb model_colours.csv, READ-ONLY):
  4500K Av0-1: F106-F158 -0.12..+0.01, F129-F158 -0.11..-0.05,
  F062-F158 +0.50..+1.04; 5000K: -0.21..-0.08 / -0.15..-0.09 / +0.20..+0.73;
  6000K: -0.34..-0.21 / -0.20..-0.15 / -0.25..+0.29; 8000K: -0.49..-0.36 /
  -0.27..-0.21 / -0.78..-0.24; 10000K: -0.58..-0.45 / -0.31..-0.25 / -1.07..-0.53.
  HB photospheres (about 4500-10000K for the old HB incl. the instability
  strip) therefore span roughly F106-F158 -0.58..+0.01 (Av at most 1) and
  F129-F158 -0.31..-0.05 before photometric scatter.
- Coarse audit CMD histogram in Tier P parent (stepzero
  audit_cmd_coarse.csv; aggregate seen before freezing, NOT the frozen
  HB box): at m_f158 18.5-19.5 the parent is dominated by
  F106-F158 0..0.15 sources (14295+6674) with medians F129-F158 +0.03/+0.02,
  F062-F158 +0.51/+0.48; at 19.5-20.5 a large blue tail appears
  (F106-F158 below -0.35: 6396 at 19.5-20.0, 13145 at 20.0-20.5) and
  medians shift blue (20.0-20.5: F106-F158 -0.225, F129-F158 -0.107,
  F062-F158 -0.107). In near-IR colours the HB, red-clump/lower-RGB and
  turnoff/subgiant loci overlap heavily: no colour box here is pure.
  This overlap is stated, not hidden, and shifted/mirror controls are
  frozen below to quantify it. No HB box was counted before this freeze.
- Field radius: Tier P parent max radius 0.422 deg about
  (80.3472,-69.5552), 98.7% within 0.4 deg (lmcrgb A1 geometry, verified
  in stepzero). Frozen outer annuli will be near-empty by geometry;
  finer descriptive bins are frozen below as the radial deviation test.

## Frozen HB box (derived from DM + calibration above, before counting)
LMC distance modulus DM = 18.48 (adopted; as lmcrgb/lmcvar).
HB absolute F158 range: empirical OGLE RR Lyrae (the HB instability-strip
subset) M_F158 q05-q95 = +0.67..+1.53. The full old HB (blue HB brighter
in F158 than the strip, red HB/red-clump edge redder and up to ~0.5 mag
brighter/fainter) is widened by about +-0.5 mag beyond the strip:
  M_F158 in [0.0, +2.0]  <=>  m_f158 in [18.48, 20.48], rounded to the
  frozen primary window m_f158 18.5-20.5.
Colour bounds widen the RR empirical quantiles and the Planck HB span:
  F106-F158 in [-0.65, +0.15]  (RR q05-q95 -0.498..+0.043 widened;
    Planck 4500K Av1 +0.01 to 10000K Av0 -0.58)
  F129-F158 in [-0.38, +0.10]  (RR q05-q95 -0.237..+0.045 widened;
    Planck -0.31..-0.05 widened)
Frozen primary HB box H = Tier P parent AND m_f158 18.5-20.5 AND the two
colour bounds above. No F062 cut in H (reddened red-HB edge reaches
F062-F158 +1.04 at 4500K Av1; F062 is reported descriptively per bin).
Descriptive frozen subsets of H (partitions, not retuned):
- H_core (RR-strip-like subset): m_f158 19.0-20.2, F106-F158 -0.55..+0.08,
  F129-F158 -0.28..+0.07, AND finite F062-F158 in [-0.80, +0.50].
  Called "RR-strip subset" only; membership does NOT claim RR Lyrae
  status, period or variability (lmcrrlyr separate).
- Blue part: in H with F106-F158 < -0.35. Red-edge part: in H with
  F106-F158 >= 0.0. (Partition by the primary colour.)

## Frozen tiers (same matched flow as lmcrgb, stated provenance)
- Tier P (primary, unsaturated): common-valid (finite epoch means both
  1018 dates, n1>=150, n2>=450) + finite F106/F129/F158 with sn>=10 each
  + sharpness 0.35-1.10 + sat1<=0.2 AND sat2<=0.2 per star +
  18.0<=m_f158<=23.0. H is counted inside Tier P.
- Tier S (saturated-inclusive diagnostic): same parent WITHOUT the per-star
  sat cut and WITHOUT the m_f158 18-23 boundary (all mags), sharpness and
  sn cuts retained. Reported per mag bin with its saturated fraction;
  in the HB window Tier S should nearly equal Tier P (measured above) -
  that near-equality is itself a check, reported not assumed.
No completeness correction applied. PR898 context (read-only): 1018 F146
catalogue-level recovery 0.906-0.960 at true mag 20.25-23.75; NOT for the
1006 colour sample here, caveat scale only.

## Frozen measurements (01_census.py / 01b_ogle.py)
- Counts per 0.5-mag m_f158 bin (17.5-23.0 in Tier P; Tier S wider) and
  per colour bin (F106-F158: below -0.65, -0.65..-0.35, -0.35..-0.15,
  -0.15..0, 0..0.15, 0.15..0.70, above 0.70; plus F129-F158 and
  F062-F158 bin counts per mag bin in tables) for the full parent.
- H, H_core, blue/red-edge parts: totals and per-mag-bin counts, fractions
  of Tier P parent per bin, median colours and median neighbour distance.
- Controls (same parent):
  * Colour-shifted boxes: both F106 bounds shifted by +0.30 and by -0.30
    (F129/mag unchanged), Tier P total + per mag bin.
  * Mag-shifted box: H colours with m_f158 20.5-22.5 (shift +2.0, disjoint),
    Tier P. (A -2.0 mag shift would sit in the saturated regime; the
    Tier S table covers 16.5-18.5 descriptively with sat fractions.)
  * Red mirror: F106-F158 0.15..0.95 AND F129-F158 0.10..0.50, mag 18.5-20.5.
  * Tier S in H colours: total in 18.5-20.5 with saturated fraction.
- OGLE overlap (01b, 1as offset-corrected matches as lmcrgb; denominators:
  matched-to-common sample AND matched-to-TierP parent, both reported):
  OGLE4 RR Lyrae: ext_n, matched, colour-finite, fraction in H, fraction
  in H_core, fraction in Tier P, median mag/colours. No periods used or
  claimed. OGLE3 OSARG RGB/AGB: same, as red-giant negative controls at
  HB mags/colours (expected near-zero in H_core; bright saturated parent
  population mostly outside Tier P).
- Radial profile vs annuli about (80.3472,-69.5552): frozen annuli
  r<0.4, 0.4-0.8, 0.8-1.2, >1.2 deg (geometry note above) AND frozen
  finer descriptive bins r<0.15, 0.15-0.25, 0.25-0.35, >0.35 deg:
  n_parentP, n_H, H fraction with Poisson (sqrt(n_H)) error, chi-square
  deviation of per-annulus H fractions from the field-wide constant
  fraction (expected from total fraction x n_parent per annulus; dof =
  bins-1 used; labelled a deviation test on fractions, not a density
  model). Approximate surface densities from 0.01-deg grid points inside
  the convex hull of Tier P parent positions (detector gaps inflate area;
  labelled approximate, as lmcrgb). Per-detector H table too.
- No pixel verification (catalogue-level census, no individual claims).
  Latent test not applicable (multi-epoch medians over >=150+450 exposures;
  no single-date faint-source claim).

## Draft/staging (frozen)
Measurement entry, no new-object claims. House credit Muse Ember 1.1
format (as lmcrgb PR940): discoverer "@pmcao, Anna Cao, Alex Cao";
credit found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1
(AI agent)" and measured_by "@pmcao, Anna Cao and Alex Cao, with the
analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Staging at most 95 files, under 4 MB total, at most 500 KB per file,
at most 150 KB per image, short_description at most 120 chars; staging
script fails on either limit and on leftover local paths, with
planted-bad-file proof in a scratch dry run; offline validator recorded.
No git/PRs/publishing by this agent.

## Amendments
None at freeze (2026-12-12). Any later change appended dated, with what
had been seen before the change.
