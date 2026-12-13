# muse_halogiants RULES — frozen 2026-12-13 14:06 UTC (BEFORE any apparent-box survivor count)

Search: halo giant-star CANDIDATES in Roman deep fields 1049 (COSMOS),
1062 (EDFS), 1084 (PFAC): bright red POINT-LIKE sources in the red-giant
colour locus, with Gaia DR3 subset confirmation where parallax allows.
Claim wording is candidates only: no halo membership, no distance and no
luminosity class is proven for Tier-P (photometric-only) sources, and even
Tier-G sources are luminosity-consistent giants, not proven halo members
(kinematics/orbit not measured here).

Distinctness (read-only, progress-muse.md + HANDOFFs):
- muse_metalpoorstars (PR-pending draft, work/muse_metalpoorstars): BLUE
  halo turnoff/BHB box (e.g. 1049 F062-F158 in [-1.45,-0.30]); its claimed
  46 are blue. THIS box is the red side (sec.3), disjoint by the red edge.
  Overlaps with its final_claims.csv are flagged, never re-claimed (sec.8).
- muse_wdseq (PR 856): WD CMD box, blue (1049 F062-F158 in [-2.0,-0.35],
  bright tiers) — disjoint red edge here. Passer overlaps flagged (sec.8).
- muse_starcounts: a counts MEASUREMENT (star densities vs magnitude, no
  individual candidates). This search claims individual candidates only.
- muse_bluecompact: blue compact/galaxy tiers; point_tier/candidates lists
  deduped read-only here (sec.8) though colour disjointness is expected.
- muse_carbonstars: very-red foreground carbon-star locus (narrow
  molecular-band colours) — not used; overlaps not claimed as giants if
  already in its candidate list where cheaply readable (sec.8).

Machine/task caps (prompt, newest AGENTS_COMMON): max 1 computing worker,
launch only while 1-min load <35 (checked per launch; nothing at >=40),
keep 1 core free, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1
in shell AND at script tops before numpy, <20 GB/process. Folders ONLY
code/muse_halogiants/, work/muse_halogiants/, skydex/muse_halogiants/.
Cached catalogues read-only. No git/PRs/submissions. Gaia TAP sequential,
generic User-Agent, must-return canary per batch, failures="not checked".
Skydex via code/skydex/match.py only (no index rebuild).

## 1. Locus stage (DISCLOSED, completed before this freeze; only data looked at)

Scripts 01_locus.py + 01b_gaia_locus.py (extended bright run logged in
locus_gaia_bright.log) on read-only cached samples
work/muse_bluecompact/sample_<prog>.parquet (aper02 stacked fluxes,
EE F062 .80 F087 .79 F106 .78 F129 .71 F158 .62 F184 .52;
AB=31.4-2.5log10(flux*EE)), calib.json stellar r50/fwhm per program.

Theory blackbody AB colours (mag_a-mag_F158; F158-F184 in last col):
T=3000K: F062+2.11 F087+0.79 F106+0.36 F184+0.00, F158-F184 -0.00
T=3500K: +1.41 +0.44 +0.15 +0.06, -0.06
T=4000K: +0.89 +0.17 -0.01 +0.10, -0.10
T=4500K: +0.50 -0.03 -0.12 +0.13, -0.13
T=5000K: +0.20 -0.18 -0.21 +0.15, -0.15
T=5500K: -0.05 -0.30 -0.29 +0.17, -0.17
(T=8000K: -0.78 -0.66 -0.49 +0.23, -0.23 — the metalpoorstars blue side.)
Red giants are ~3800-5200 K (RGB/RC/AGB), so the giant locus is the RED
tail above; the same colours are shared by red dwarfs (2500-3800 K) —
colour alone cannot separate luminosity class (sec.5 exists for that).

Bright point locus (mF158 18-22, ext<0.5, S/N>=20 all filters, r50 ratio
[0.5,1.6]) quantiles q05/q50/q95:
- 1062 (n=1018): F062-F158 -0.80/+0.28/+2.21 (anomalously broad aper02
  locus, same caveat as metalpoorstars sec.1; box set from theory+1049/1084).
- 1084 (n=6752): F087-F158 -0.53/+0.19/+0.57; F106-F158 -0.53/-0.14/+0.04;
  F184-F158 +0.28/+0.44/+0.57 (empirical F184 offset ~+0.3 vs blackbody).
- 1049 (n=8712): F062-F158 -0.42/+1.26/+2.39 (mostly cool field stars).

Gaia calibration (READ-ONLY Gaia boxes from work/muse_metalpoorstars/
gaia_box_<prog>.csv; PM-propagated to median Roman epoch, <2 arcsec;
M_G=G+5log10(plx_mas/1000)+5): parallax S/N>=3 subsets at mF158 14-24:
- 1084: GIANT M_G[-2.5,2.5] n=12, median mF158 15.82, BP-RP 1.07;
  F087-F158 q05/50/95 -0.47/-0.05/+0.35; F106-F158 -0.57/-0.32/+0.29;
  F184-F158 +0.22/+0.46/+0.56. SUBGIANT M_G(2.5,6) n=726 BP-RP 0.89.
  DWARF M_G[6,13] n=1417 BP-RP 1.96, F087-F158 med +0.18, F106 med -0.15.
- 1049: GIANT n=8, median mF158 15.76, BP-RP 1.00; F062-F158
  q05/50/95 -0.36/+0.23/+2.91. SUBG n=506 BP-RP 0.87 (F062 med -0.19);
  DWARF n=1378 BP-RP 2.03 (F062 med +1.21).
- 1062: only 30 matched bright point sources in the read-only box
  (2 with plx S/N>=3, both dwarfs) — the 1062 Gaia box/match failure seen
  also by metalpoorstars (0 matched box passers). RE-QUERIED live in sec.5
  with canary; if it again returns ~0 matches it is recorded as a Gaia
  match failure for 1062, not as support.
- At mF158 18-24 there are ZERO plx-S/N>=3 giants in 1084/1049: confirmed
  giants are bright (m~16) foreground-disk objects; distant/perfect halo
  giants have insignificant parallax (Tier P by construction). This is
  stated wherever Tier-G counts are reported.

## 2. Frozen sample (cached catalogues read-only)
Parent: work/muse_bluecompact/sample_<prog>.parquet (2,503,208 /
5,054,785 / 589,695 rows for 1062/1084/1049). Colours EE-corrected aper02
as in sec.1. Filters: 1062 six, 1084 five (no F062), 1049 F062+F158 only.
Clean point-like sample (all required; funnel at each step):
- S0 finite flux>0 and S/N>=5 in EVERY filter of the program, S/N>=8 F158.
- S1 magnitude: 17.0 <= mF158 <= 24.0 (17.0 bright cut limits saturation;
  pixel check vets survivors. Tier A 17.0-22.5 Gaia-checkable,
  Tier B 22.5-24.0 photometric-mostly. Fainter than 24.0 not searched:
  red-dwarf/galaxy flood with no Gaia leverage.)
- S2 point-like F158: ext_f158<0.5 AND r50_f158 in [0.5,1.6]x stellar
  median AND fwhm_f158 <=1.8x stellar median (calib.json per program).
- S3 repeat: ndates_f158>=2 OR ncov_f158>=2 (metalpoorstars A1 lesson:
  dates-only kept 0.7% of 1062 by coverage geometry).
- S4 nn_arcsec>=1.2 AND brightdist_arcsec>5.0. image_flags NOT cut
  (sample carries no flag column; stated limit).

## 3. Frozen APPARENT red box (no distances used) + locus cut
Per field, each required colour also >=2.5 sigma from its BLUE edge
(sigma from stacked flux errors; EE cancels in ratios):
- 1062: F062-F158 in [0.00,+2.50]; F106-F158 in [-0.65,+0.65];
  F158-F184 in [-0.85,+0.20].
- 1084: F087-F158 in [0.00,+0.85]; F106-F158 in [-0.65,+0.40];
  F158-F184 in [-0.80,-0.10] (empirical F184 offset, sec.1).
- 1049: F062-F158 in [0.00,+2.50] (single colour; stricter than the
  theory giant range to stay red of the subgiant median -0.19).
Colour-colour locus (1062/1084 only): Euclidean distance in
(primary, F106-F158) space to nearest blackbody point T=3500..5200K
(pivot theory, sec.1 grid) <= 0.50 mag (wider than metalpoorstars'
0.30: cool-star molecular bands deviate from blackbody). The F184 term
is box-only (empirical offset above), not in the locus distance.
1049: no locus-distance cut (single colour; stated limit).

## 4. Controls (frozen; real vs control per field x tier at final step)
- Shifted boxes: PRIMARY colour interval shifted +0.7 and -0.7 mag
  (same width, other colour boxes unchanged; locus-distance cut NOT
  applied to shifted/mirror controls — box-only primary controls, the
  metalpoorstars mirror precedent. Clarified 2026-12-13 14:06 UTC,
  before any box count.)
- Red mirror: primary interval mirrored about 0 ([lo,hi]->[-hi,-lo] on
  the primary only; other colours box-only as in metalpoorstars mirror
  precedent). Expected >> or << real depending on field population;
  asymmetry diagnostic, not an expectation value.
- Colour-shuffled: within (program, cell), non-F158 flux vector permuted
  as a block among S0-S4 rows; box+locus re-applied. 20 realisations,
  seed 20261213. (Controls the final colour step only.)
- No injection/completeness claim (catalogue-level selection).

## 5. Gaia DR3 tiers (frozen; sequential TAP, canary first)
One sequential ESA Gaia DR3 TAP batch per field over the footprint
(boxes as metalpoorstars sec.5), preceded by Sirius-field must-return
canary (TOP 5 cone 0.1deg at 101.287,-16.716 must return >0 rows or the
batch is "not checked"). Generic UA "muse-halogiants/1.0". Matching:
Gaia propagated 2016.0 -> per-source Roman t0_f158 with pmra/pmdec,
<2 arcsec. M_G only if plx>0. Giant range: -2.5 <= M_G <= +2.5
(RGB tip ~-2.5, red clump ~+0.5, early-RGB to ~+2; subgiants begin
~+2.5-3 and overlap — stated).
- Tier G (Gaia-confirmed giant locus): matched, plx_sn>=3, M_G in
  [-2.5,+2.5]. (BP-RP reported, not cut.)
- REFUTED (never claimed): matched, plx_sn>=3, M_G outside [-2.5,+2.5]
  (dwarf/subgiant luminosity at significant parallax).
- Tier P (photometric only): apparent-box passer NOT Tier G and NOT
  refuted, in a claim-eligible Gaia state:
  (i) matched with plx_sn<3 (distance unproven; could be distant giant
      or faint dwarf — labelled P, never G), or
  (ii) no Gaia match AND mF158>=20.5 (red star at mF158>=20.5 has
      G~22+; Gaia non-detection expected).
- FLAGGED-BRIGHT (never claimed): no match AND mF158<20.5 (a bright red
  stellar counterpart should exist in Gaia; galaxy/high-PM/artefact).
- Matched-but-neither (e.g. plx missing with match): Tier P only under
  (i) if plx_sn non-finite/<3 — recorded explicitly; if plx_sn>=3 it is
  G or REFUTED by M_G. No other state is claim-eligible.
- Gaia batch failure / 1062 match failure (sec.1): "not checked" for
  that field; Tier G/P claims then require pixel pass AND are labelled
  "Gaia not checked" (photometric tier only, census-grade in draft if
  the failure is total).

## 6. Pixel verification (frozen; needed stamps only, deleted after)
Pixel set (cap stated now): (a) ALL Tier-G passers if <=40 total, else
brightest 40 by S/N_F158 (truncation reported; unvetted Tier-G are census
rows, not claimed); (b) Tier-P claim-eligible passers: brightest 15 per
field by S/N_F158 (Tier A/B). Only these get L3 stamps (metalpoorstars
05_pixel pattern via code/highz/l3io.py range-reads; stamp PNGs in work/
only, deleted after verdicts/figures are recorded).
Pass (point-like star) requires ALL, in F158 and the bluest filter
(F062 1062/1049, F087 1084): centred peak/centroid within 0.30 arcsec;
growth f(0.4")/f(0.2") within [0.60,1.30]x same-coadd bright-star growth;
present at same position in every checked filter; no >3x wedge spike
toward a bright neighbour; no contaminating neighbour <1.2 arcsec
brighter than candidate-2mag; not on cell/detector edge. Visual
classification of rendered stamps against this wording is part of the
pixel step; visual failures reported as such (metalpoorstars A5 lesson
applied: automated growth pass at zero flux is NOT a pass without a
visible centred source).
Latent-image test: claims rest on multi-visit catalogue stacks (S3);
single-exposure stamps are checks only. The AGENTS_COMMON predecessor
test is recorded NOT RUN (no L2 det-table parent for these L3 stacks),
stated per claim — as metalpoorstars.

## 7. Claim rule (frozen)
CLAIMED muse_halogiants candidate only if ALL:
1. S0-S4, sec.3 apparent box (+locus where defined), Tier A or B.
2. Gaia Tier G, or Tier-P claim-eligible (sec.5) with pixel pass.
   REFUTED / FLAGGED-BRIGHT never claimed.
3. Pixel pass (sec.6, automated + visual) in all checked filters.
4. Skydex match.py cone (10 arcsec) no existing entry within 2 arcsec.
5. Not within 2 arcsec of metalpoorstars final_claims, wdseq passers,
   bluecompact point_tier/candidates (sec.8; flagged never re-claimed).
Census/limits for everything else. Wording: "candidate" only; Tier-G =
"Gaia parallax places M_G in the giant range" (luminosity-class evidence,
not halo membership); Tier-P = "photometric red point-like candidate,
dwarf contamination expected at the control-measured rate".

## 8. Dedupe (read-only, frozen; 2 arcsec, sky positions)
Vs work/muse_metalpoorstars/final_claims.csv, work/muse_wdseq/results/
passers_<prog>.parquet (ra/dec), work/muse_bluecompact/point_tier.csv and
candidates.csv, and work/muse_carbonstars candidate list if a readable
per-object table exists (else recorded not checked). Overlaps flagged in
every table and excluded from claims (counted as overlap, not new).

## 9. Draft rule
If >=1 source passes sec.7: draft candidates entry claiming candidates
only (Tier G/P labelled per object; no halo proof). Else scoped limits
entry (box vs shifted/mirror/shuffle controls per field x tier, Gaia
tier census, pixel-vetted subsample, sensitivity statement).
Staging: grep-test `if grep ...; then exit 1; fi` BEFORE any sed,
proven by planted bad file in scratch dry-run; offline validator
scripts/check_finding.py --offline in scratch skydex_repo copy;
<=95 files, <4MB, <=500KB/file, <=150KB/image, short_desc<=120 chars;
staging must fail on limit breach. Credit (wave coordinator rule,
progress-muse.md): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Coordinator publishes; this agent does not. No git/PRs/submissions.

Amendments: (none at freeze; later changes dated with what had been seen)

## Amendment A1 — 2026-12-13 (code fix only, after crashed first selection run)
First selection run crashed on a duplicate `full` kwarg when computing the
shifted/mirror controls, after printing the 1062 S0-S4 funnel and raw box
total (6,686; A393/B6293). Fix removes the duplicated keyword; no box,
tier, locus or control definition changes.

## Amendment A2 — 2026-12-13 (after Gaia tiers + dedupe counts; before pixel verdicts/claims)
1. Pixel set (sec.6) excludes passers within 2 arcsec of any sec.8 dedupe
   list: they are claim-ineligible under sec.7.5, so "brightest 15 Tier-P
   claim-eligible per field" is taken over the non-overlapping eligible
   set. Seen at writing: dedupe overlaps metalpoor 1, bluecompact 0/0,
   carbonstars 101, wdseq 468 (of 17,735 passers); Tier G = 0.
2. Gaia raw-separation diagnostic (gaia_diag.log): 1062/1084 passers are
   almost all mF158>=20.5 (brightest 200 at m~20.2-22.4), so zero/few
   Gaia matches there is expected for red stars (G~22-24) and is not a
   matching failure; 1049 matches 894 raw<2as as expected. No tier
   definition changes.

## Amendment A3 — 2026-12-13 (after pixel stamps viewed; verdict recording only)
Visual inspection of all 31 automated-claimed stamps (07_sheets output):
1049 8/8 and 1084 10/10 show a compact point source at the cross in every
checked filter (PASS); 1062 13/13 show no source at the cross (growth
~1.00, empty apertures — the metalpoorstars 1062 stamp failure, its
Amendments A3/A5; automated growth pass at zero flux is spurious).
Final claims = automated claimed AND visual PASS (18 Tier-P: 8 in 1049,
10 in 1084, 0 in 1062, 0 Tier G). No threshold or box change.
