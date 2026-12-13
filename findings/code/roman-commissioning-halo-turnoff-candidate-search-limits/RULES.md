# muse_metalpoorstars RULES — frozen 2026-12-13 02:04 UTC (BEFORE any halo-box survivor count)

Search: metal-poor halo star CANDIDATES in Roman deep fields 1049 (COSMOS),
1062 (EDFS), 1084 (PFAC): very blue POINT-LIKE sources on/near the halo
turnoff / blue-horizontal-branch (BHB) locus, with Gaia DR3 subset support
where available. No metallicity is measured (no spectroscopy, no [Fe/H]
photometric calibration is applied); the claim, if any, is "candidate
point-like blue halo star consistent with halo turnoff/BHB colours",
never a measured metal-poor star.

Distinctness (read-only lessons, work/muse_bluecompact + work/muse_wdseq):
- muse_bluecompact claimed at most one tentative suspect among EXTENDED
  very-blue sources (is_extended>=0.5, r50>=1.3x stellar; PR 845 limits).
  Its point-like tier (2/99/74 by 1062/1084/1049) was counted, locus-checked,
  never promoted. THIS search is that point-like population, re-cut on the
  halo turnoff/BHB locus (not bluecompact's beta<=-2.4 starburst colours),
  with Gaia subset tiers and pixel point-vs-galaxy checks bluecompact did
  not do for the point tier. Overlap with bluecompact point_tier.csv is
  flagged per object (2 arcsec) and never silently re-claimed (sec.8).
- muse_wdseq (PR 856 limits) selected the WD CMD box (e.g. 1062
  F062-F158 in [-2.0,+0.30], recovery of Gaia WDs, no tier excess). THIS
  box is redder-bounded and blue-bounded differently: blue edge at
  ~12000 K theory (below), red edge at the blue edge of the turnoff
  (~5500-6000 K), plus a colour-colour blackbody-locus distance cut and a
  F158-F184 term where available. Sources in the wdseq box but bluer
  than our blue edge are WD/hot-star locus, not claimed here; overlap is
  reported where cheap, not used as selection.
- runaway/pm lists are NOT used as selection (read-only comparison only,
  if at all). Selection is Roman catalogue colours+shape only.

Machine/task caps (prompt, newest AGENTS_COMMON): max 1 computing worker,
launch only while 1-min load <35 (checked per launch; nothing at >=40),
keep 1 core free, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1
set in shell AND at script tops before numpy, <20 GB/process. Folders ONLY
code/muse_metalpoorstars/, work/muse_metalpoorstars/, skydex/muse_metalpoorstars/.
Cached catalogues read-only. No git/PRs/submissions/reports. Gaia TAP:
sequential, generic User-Agent, must-return control first per batch,
failures = "not checked". Skydex via code/skydex/match.py only (no rebuild).

## 1. Locus stage (DISCLOSED, completed before this freeze; the only data looked at)

Script code/muse_metalpoorstars/01_locus.py on the read-only cached merged
samples work/muse_bluecompact/sample_<prog>.parquet (aper02 stacked fluxes,
EE-corrected with work/highz fractions F062 .80 F087 .79 F106 .78 F129 .71
F158 .62 F184 .52; AB=31.4-2.5log10(flux*EE)). Bright point locus ONLY:
mF158 18-22, ext_f158<0.5, S/N>=20 every filter, r50_f158 in
[0.5,1.6]x stellar median (calib.json: 1062 r50=.0450"/fwhm=.1432",
1084 .1277"/.2159", 1049 .1203"/.2545"). No faint-box count was taken.

Bright-locus colour quantiles q01/q05/q10/q25/q50/q75/q95 (mag):
- 1062 (n=1018): F062-F158 -1.30/-0.80/-0.46/-0.08/+0.28/+0.85/+2.21;
  F106-F158 -2.06/-1.29/-0.80/-0.32/-0.04/+0.50/+1.79;
  F158-F184 (as f184-f158 negated) median -0.29. CAVEAT: 1062 bright locus
  is anomalously broad in F087/F106/F184 (q05 beyond any blackbody), unlike
  wdseq's psf_flux locus (F062-F158 median 1.76, q05 0.0). Aper02 bright
  colours in 1062 are therefore suspect (mismatches/saturation); the box
  below is set from THEORY + the cleaner 1084/1049 loci and applied
  uniformly, and 1062 results carry this caveat.
- 1084 (n=6752): F087-F158 -0.82/-0.53/-0.38/+0.01/+0.19/+0.32/+0.57;
  F106-F158 -0.78/-0.53/-0.43/-0.22/-0.14/-0.07/+0.04;
  F129-F158 q50 -0.14; F184-F158 q50 +0.44.
- 1049 (n=8712): F062-F158 -0.61/-0.42/-0.24/+0.29/+1.26/+1.78/+2.39
  (bright stars mostly red dwarfs; q05=-0.42 is the blue/turnoff edge).

Theory (blackbody AB colours at pivots, computed in 01_locus.py):
T=5000K: F062-F158 +0.20, F087-F158 -0.18, F106-F158 -0.21, F158-F184 -0.15
T=6000K: -0.25, -0.40, -0.34, -0.19
T=7000K: -0.56, -0.55, -0.43, -0.21
T=8000K: -0.78, -0.66, -0.49, -0.23
T=10000K: -1.07, -0.81, -0.58, -0.25
T=12000K: -1.26, -0.90, -0.63, -0.27
Halo turnoff (old, metal-poor, ~6000-7000 K) and BHB (7500-11000 K) sit in
the blue tail of the bright locus (1084 q05-q25, 1049 q05-q10), blueward of
the disk main-sequence median. Metal-poor subdwarfs at fixed temperature
are slightly bluer in the optical (F062); no [Fe/H] is inferred from this.

## 2. Frozen sample (cached catalogues read-only)

Parent: work/muse_bluecompact/sample_<prog>.parquet (built by bluecompact
01_build.py from work/highz/cat/<prog>/ L3 catalogues, read-only here;
2,503,208 / 5,054,785 / 589,695 rows for 1062/1084/1049). Colours from
EE-corrected aper02 stacked fluxes as in sec.1. Filters: 1062 six,
1084 five (no F062), 1049 F062+F158 only (reported separately, never pooled).

Clean point-like sample (all required; funnel reported at each step):
- S0 finite flux>0 and stacked S/N>=5 in EVERY filter of the program, and
  S/N>=8 in F158 (and F184 where present is NOT required beyond >=5;
  F158 is the reference band).
- S1 magnitude: 19.0 <= mF158 <= 26.0 (19.0 bright cut excludes saturated /
  bright-star artefacts; claimed tiers below end at 25.0).
- S2 point-like in F158: ext_f158 < 0.5 AND r50_f158 in
  [0.5,1.6]x stellar median r50_f158 (calib.json per program) AND
  fwhm_f158 <= 1.8x stellar median fwhm_f158. (Extended bluecompact-primary
  shapes fail here by construction.)
- S3 repeat: ndates_f158 >= 2 distinct catalogue dates (persistent source;
  single-date sources are counted in the funnel but cannot be claimed, so
  the latent-image test is not applicable to any claim — stated per claim;
  the AGENTS_COMMON latent caution is recorded).
- S4 nn_arcsec >= 1.2 AND brightdist_arcsec > 5.0 (blend / bright-star
  spike zones, as bluecompact B4). image_flags NOT cut (OTHER_BAD_PIXEL
  lesson); the sample carries no image_flags column, stated as a limit.

## 3. Frozen blue box (halo turnoff/BHB locus) + colour-colour locus cut

Per field (1062/1084 three colours; 1049 single colour), each required
colour also >=2.5 sigma from its red edge (sigma from stacked flux errors,
sigma_mag=1.0857*e/f, EE cancels in the ratio):
- 1062: F062-F158 in [-1.45,-0.05]; F106-F158 in [-0.80,-0.10];
  F158-F184 in [-0.45,-0.05].
- 1084: F087-F158 in [-1.05,-0.20]; F106-F158 in [-0.80,-0.10];
  F158-F184 in [-0.45,-0.05].
- 1049: F062-F158 in [-1.45,-0.30] (single colour, stricter red edge).
Magnitude tiers: A 19.0-22.5 (Gaia-checkable), B 22.5-25.0 (Gaia mostly
inconclusive), C 25.0-26.0 (counts only, never claimed).

Colour-colour locus (1062/1084 only): Euclidean distance in
(primary, F106-F158, F158-F184) space to the nearest blackbody point for
T in 5500..12000 K (pivots, sec.1 theory grid interpolated) must be
<= 0.30 mag. This is the "on/near the halo turnoff locus" requirement;
off-locus blue sources (galaxy power-laws, mismatches) fail here.
1049 has too few colours: no locus-distance cut (stated limit).

## 4. Controls (frozen; real vs control at the final colour step, per field x tier)

- Red mirror: each colour interval mirrored about 0 ([lo,hi]->[-hi,-lo]),
  locus-distance cut mirrored likewise (distance to theory points with
  colours sign-flipped is NOT used; the mirror applies the box only, same
  S0-S4 and tiers). NOTE (bluecompact precedent): the field population is
  red, so mirror counts are expected >> real; it is an asymmetry diagnostic,
  not an expectation value.
- Colour-shuffled: within each (program, cell), the vector of non-F158
  stacked fluxes (+errors) is permuted as a block among S0-S4 sample rows
  with all required colours measured; box+locus cuts re-applied.
  20 realisations, seed 20261212. (Applied on the S0-S4 sample: controls
  the final colour step; earlier funnel steps are unchanged by shuffling
  colours, stated.)
- No injection/completeness claim: catalogue-level selection on already
  catalogued sources; sensitivity stated via tier counts + Gaia recovery.

## 5. Gaia DR3 subset (frozen tier definitions)

One sequential ESA Gaia DR3 TAP batch per field over the field footprint
(ADQL box), preceded by a must-return canary cone (a known Gaia DR3 source
in the field, e.g. a bright Roman point source with a Gaia match found in
wdseq/gaiaorphans boxes, must return its source_id; failure => whole batch
"not checked"). Generic User-Agent, no personal details. Matching: Gaia
positions propagated 2016.0 -> Roman epoch (per-source t0_f158 MJD) with
Gaia pmra/pmdec, then <2 arcsec to the Roman position. Derived:
M_G = G + 5*log10(plx_mas/1000) + 5 (only if plx>0), plx_sn=plx/plx_err,
pm_tot = hypot(pmra,pmdec) mas/yr.

Tiers (per box passer):
- SUPPORTED: matched, BP-RP < 1.2 (or missing), AND halo-consistent:
  (plx_sn>=3 and -2 <= M_G <= 7.5) OR (plx_sn<3 and (plx_mas < 2.0 or
  plx_sn<3) and pm_tot < 50 mas/yr). I.e. parallax/pm consistency with a
  distant blue star, or an insignificant parallax consistent with a halo
  distance. (Turnoff M_G~4-6, BHB M_G~0-1.5, blue stragglers/subdwarfs
  to ~7.5; -2 allows bright BHB/BS scatter.)
- REFUTED: matched and (plx_sn>=3 and (M_G > 7.5 or M_G < -2)) or
  (BP-RP > 1.2 and plx_sn>=3) or BP-RP > 1.5 (red disk dwarf / WD locus:
  M_G>7.5 at our blue Roman colours = WD/subdwarf, not halo turnoff).
- FLAGGED-BRIGHT: no Gaia match and mF158 < 22.3 (Gaia should have seen a
  stellar counterpart; non-detection flags galaxy/high-PM/artefact).
  Flagged-bright sources are NEVER claimed.
- INCONCLUSIVE: no match and mF158 >= 22.3 (expected Gaia incompleteness),
  or Gaia batch failed / coverage gap = "not checked" (never support).

## 6. Pixel verification (frozen; needed stamps only, deleted after use)

Pixel-check set (cap stated now): (a) ALL SUPPORTED Tier-A passers if
<=60 total across fields, else brightest 60 by S/N_F158 (truncation
reported; unvetted supported passers are census rows, not claimed);
(b) INCONCLUSIVE passers without Gaia support: brightest 15 per field by
colour significance (sum |colour-red_edge|/sigma_colour over required
colours, Tier A/B, mF158<25). Only these get L3 stamps (bluecompact
04_pixel.py pattern via code/highz/l3io.py range-reads, no coadd retained;
stamp PNGs kept only in work/ for vetted objects, deleted after the entry
figures are made if not used).

Pass (point-like star, inverse of bluecompact P1) requires ALL, in F158
and the bluest filter (F062 for 1062/1049, F087 for 1084):
- centred peak within 0.30 arcsec of catalogue position;
- growth f(0.4")/f(0.2") <= 1.30x the growth of a bright star in the same
  coadd AND >= 0.60x that stellar growth (point-like, not extended;
  a compact galaxy broader than a star fails the upper bound);
- present at the same position in every checked filter;
- no >3x wedge asymmetry toward a bright neighbour (spike test as
  bluecompact P3), no contaminating neighbour <1.2 arcsec brighter than
  candidate-2mag, not on a cell/detector edge.
Visual classification of rendered passers (asinh stretch) against this
wording is part of the pixel step (bluecompact Amendment-1 precedent);
visual failures are reported as such.

## 7. Claim rule (frozen)

A source is a CLAIMED muse_metalpoorstars candidate only if ALL hold:
1. S0-S4 clean point sample, in the sec.3 box (+locus cut where defined),
   Tier A or B.
2. Gaia tier SUPPORTED, or INCONCLUSIVE with pixel pass (sec.6b).
   REFUTED and FLAGGED-BRIGHT are never claimed.
3. Pixel pass (sec.6) in all checked filters.
4. Skydex match.py cone (10 arcsec) shows no existing entry within
   2 arcsec; SIMBAD check only via Gaia SUPPORTED identity if available,
   else recorded "not checked" (no separate SIMBAD TAP batch in this
   search; stated limit — Gaia DR3 is the stellar catalogue check).
5. Not within 2 arcsec of a bluecompact primary-tier passer
   (work/muse_bluecompact/candidates.csv) and flagged (not claimed) if
   within 2 arcsec of bluecompact point_tier.csv (sec.8).
Otherwise: census/limits outcome. Claim wording: candidates only,
no metallicity, no distance unless Gaia parallax supports it per source.

## 8. Dedupe vs bluecompact (read-only, frozen)

Cross-match (2 arcsec, sky positions) vs work/muse_bluecompact/
point_tier.csv and candidates.csv (primary tier): overlaps flagged in
every table. Primary-tier overlaps are excluded from claims (galaxy-tier
sources, never re-claimed); point-tier overlaps are flagged
"already in bluecompact point tier" and excluded from this search's
claims (counted as overlap, not new).

## 9. Draft rule

If >=1 source passes sec.7: draft a candidates entry in
skydex/muse_metalpoorstars/ claiming candidates only (no metallicity).
Else: scoped limits entry (box vs controls per field x tier, Gaia tier
census, pixel-vetted subsample, sensitivity/blindness statement).
Staging: grep-test written `if grep ...; then exit 1; fi` (grep BEFORE
any sed), proven with a planted bad file in a scratch dry run; offline
validator scripts/check_finding.py --offline in a scratch skydex_repo
copy; <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars; staging script must fail on limit breach.
Credit: Muse Ember 1.1 ONLY in all credit lines (wave coordinator rule
in progress-muse.md, overriding the older three-name default for this
wave). Coordinator publishes; this agent does not.

Amendments: (none at freeze; any later change dated with what had been seen)

## Amendment A1 — 2026-12-13 (after a crashed first selection run; box UNCHANGED)
What had been seen when this was written: the S0-S4 funnel counts and the
raw box totals for 1062 (3 passers) and 1084 (177) from the crashed run;
no Gaia, pixel, or Skydex result existed. Two fixes:
1. S3 repeatability corrected from `ndates_f158>=2` to the bluecompact-B3
   precedent: detections in >=2 distinct VISITS (`ncov_f158>=2`) OR >=2
   distinct dates. Reason: in 1062 each sky cell is covered in F158 on a
   single date (the field has 2 dates), so the dates-only cut kept
   1,057/146,169 (0.7%) of the point sample — a coverage-geometry accident,
   not artefact rejection. The latent-image applicability changes
   accordingly: claims rest on multi-visit catalogue stacks, and any
   single-date pixel-checked exposure is recorded with its visit count;
   the predecessor latent test is NOT run in this search (no L2 det-table
   parent for these L3 stacks) and is recorded as not checked wherever a
   claim rests on one date's pixels. Box colours, tiers, Gaia tiers and
   claim rule are unchanged.
2. Code bug (1084 shuffle referenced f_f062, absent in 1084) fixed; no
   rule change.

## Amendment A2 — 2026-12-13 (after Gaia tiers and automated pixel verdicts; before visual classification and final claims)
What had been seen: Gaia tier counts (SUPPORTED 337 all in 1049 Tier A) and
automated pixel pass/fail (72/78). Two corrections, no box change:
1. Matched-but-neither Gaia sources (a Gaia counterpart within 2 arcsec
   exists but is neither SUPPORTED nor REFUTED under sec.5 — e.g. missing
   parallax/PM, or a WD-locus absolute magnitude at plx S/N<3) are NOT
   claim-eligible. Sec.5's INCONCLUSIVE was defined for no-match sources;
   extending it to matched sources would claim e.g. an M_G~12.8 WD-locus
   object as a halo candidate. Claim-eligible Gaia states are therefore
   exactly: SUPPORTED, or INCONCLUSIVE with NO Gaia counterpart
   (gaia_G absent) at mF158>=22.3.
2. Skydex match.py prints 0-based query numbers; the adjudication parser
   now uses them as printed (code fix, no rule change).

## Amendment A3 — 2026-12-13 (after visual inspection of pixel sheets; code fix, no threshold change)
What had been seen: contact sheets of all 26 automated inconclusive
passers. The 11 in 1084 show a compact source at the cross in every
filter (visual PASS); all 15 in 1062 show NO source at the cross and
star-control growth ~1.00 in every panel — the signature of a transposed
array: orientation was determined once per program on the first 1062
candidate, which sits on a coverage edge (white diagonal in its stamp).
1049/1084 orientations are evidently correct (sources at the cross).
Fix: orientation is now determined per (cell, visit, filter) from the
brightest catalogue source away from cell edges, cached per key; the
pixel stage is rerun for 1062 only (its 15 inconclusive stamps). No
threshold, box, or tier changes. The first-run 1062 stamps/verdicts are
superseded and reported as a code fault in the draft/HANDOFF.

## Amendment A5 — 2026-12-13 (after the A3 rerun; diagnosis corrected, verdict stands)
The Amendment-A3 rerun completed: every per-(cell,visit,filter) orientation
was False, identical to the first run, and the new stamps are unchanged —
no source is visible at the cross for any of the 15 objects, and aperture
growth is ~1.00 (empty apertures) while same-coadd star growth varies
0.99-1.37 by visit. The A3 orientation-fault diagnosis was therefore
wrong; the visual FAIL for the 1062 inconclusive pixel set stands on both
runs (automated growth pass is spurious at zero flux). The cause (stamp
stretch, coadd visit choice, or catalogue-position mismatch in this field)
was not resolved within this search; no 1062 faint candidate is claimed.

## Amendment A4 — 2026-12-13 (credit wording only, no data)
Sec.9 credit wording aligned to the current coordinator format used in the
latest Muse-wave drafts (blueforced/wdseq): discoverer "@pmcao, Anna Cao,
Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1
(AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
