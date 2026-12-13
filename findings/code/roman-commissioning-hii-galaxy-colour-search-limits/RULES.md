# muse_hiigal frozen rules — HII-galaxy colour candidates in Roman deep fields 1062/1084

Written 2026-12-13 (03:23 UTC remote clock at writing) BEFORE any real-source
colour count, candidate list, or cutout in 1062/1084 was examined for this
search. Seen before this file: AGENTS_COMMON.md; progress-muse.md grism
boundary (PR726 roman-commissioning-grism-emission-line-candidates: 18
SPECTROSCOPIC emission-line candidates from PFAC 1088 grism stacks, lines at
1040-1900 nm, H-alpha/[OIII] tentative, mostly z~0.6-2.5 single-line);
code/muse_bluecompact RULES/HANDOFF/code (very blue compact CONTINUUM slope
search, PR845 limits) and its stacked-sample schema; the theoretical model
below (code/muse_hiigal/00_theory.py, no real data). No HII-box count had
been run when this was written.

## Novelty / boundary (checked before freezing)
- PR726 grism (and prism/linesynth follow-ups) = spectroscopic line detection
  in dispersed light. This search = CATALOGUE COLOUR selection only in the
  1062 (EDFS, 6 filters) and 1084 (PFAC imaging, 5 filters, no F062) L3/L4
  stacked samples. It claims no spectroscopic line, redshift, or class.
- muse_bluecompact (PR845) = monotonic extreme blue continuum
  (beta<=-2.4: F062-F158<=-0.30, F106-F158<=-0.20, F158-F184<=-0.08, each
  3 sigma) + compact-extended. This box is different in kind: a single-band
  line-boost KINK (one band bright vs interpolation between neighbours, or a
  blue-edge reversal) on a merely blue-ish continuum. Overlap with PR845
  passers, if any, is reported, not hidden: a source can in principle pass
  both, and is then flagged as already-seen by bluecompact.
- Degeneracy stated plainly, in advance: broadband colours alone CANNOT
  separate an HII galaxy (young starburst + strong nebular lines) from
  (a) a continuum starburst with no exceptional lines, (b) an AGN/QSO with
  line-boosted bands and blue continuum, (c) a planetary nebula or compact
  HII region (point-like, [OIII]-strong), (d) a hot star, (e) a normal
  galaxy whose 4000-A/Balmer break falls between filters and mimics a kink.
  "HII-galaxy candidate" below means only "passes this frozen colour+size
  box"; class is undetermined for every passer.

## Theoretical justification (00_theory.py; top-hat filters, f_lambda~lambda^beta,
## lines [OII]30 Hbeta100 [OIII]120+360 HeI25 [OI]25 [NII]40+120 Halpha420
## [SII]35+35 [SIII]80+240 HeI10830 60 Pa-beta35 Pa-alpha120 Angstrom rest EW)
- A strong-line source gets a 0.3-adjacent-band boost of 0.33-0.53 mag in
  whichever Roman band catches H-alpha or [OIII]+Hbeta at its redshift
  (z~0-0.3: F062/F087; 0.45-0.8: F087/F106; 1.0-1.2: F106/F129/F158;
  1.4-2.0: F129/F158/F184), for beta=-1.5,-2.0,-2.5 alike.
- Neighbour-interpolated excess is diluted when adjacent bands are also
  boosted and by continuum curvature: model excesses are typically
  0.12-0.39 mag at the line-catching redshift windows (e.g. beta=-2:
  z=1.2 excess F106 +0.39, F158 +0.31; z=1.6-1.8 excess F129 +0.28/+0.34;
  z=0.3 excess F087 +0.18; z=0.6 excess F106 +0.19), and ~0 outside them.
  A 0.20 mag threshold is therefore the frozen compromise: it catches the
  strong windows and misses weaker-line or unlucky-redshift HII galaxies
  (stated incompleteness, not a completeness claim).
- Continuum of a young starburst is flat-to-blue in f_nu (beta<=-1.5 gives
  m106-m184 <= ~+0.1 in the model before breaks); an old/red population is
  >>+0.6. The guard m106-m184<=0.60 (and m087-m184<=0.80) thus rejects the
  red-break population wholesale while admitting beta>=-3 continua and
  moderate reddening/breaks at z<~1.4.
- Blue-edge kink (1062 F062, 1084 F087): model z=0-0.3 line boost makes
  m062-m087<=-0.25 while the NEXT colour stays >=-0.10, unlike a hot star /
  steep continuum (beta=-3: m062-m087 -0.37 AND m087-m106 -0.33, fails the
  reversal clause). This is the Green-Pea-like single-band signature.

## Data (read-only reuse, precedent muse_runaway/bluecompact)
Stacked multi-filter samples built by muse_bluecompact (01_build.py:
FoF linking at 3 px per sky cell, aper02 S/N>=5 seeds, >=100 px from cell
edge, inverse-variance stacked aper02 fluxes EE-corrected per filter
F062 .80 F087 .79 F106 .78 F129 .71 F158 .62 F184 .52; AB=31.4-2.5log10(f/EE))
in work/muse_bluecompact/sample_1062.parquet (2,503,208 rows) and
sample_1084.parquet (5,054,785 rows), read directly, never written.
Catalogue positions x,y (cell px), per-filter stacked flux/err, detection
counts and dates, median r50/fwhm/is_extended per filter, nn_arcsec,
brightdist_arcsec. Stellar calibration per (prog,filter): median r50/fwhm
of stacked sources with aper02 S/N>=30 and ext<0.5 (computed before colour
cuts, as in bluecompact).

## Frozen selection (all clauses per source; funnel reported in order)
- H0 Detection: stacked S/N>=5 in EVERY filter of the program
  (1062: f062 f087 f106 f129 f158 f184; 1084: f087 f106 f129 f158 f184)
  AND S/N>=8 in f158 and f184.
- H1 Magnitude: 19.0 <= m_f158 <= 25.5.
- H2 Shape PRIMARY (compact-extended, F158 medians): is_extended>=0.5,
  r50_f158 >=1.3x stellar median AND <=0.80 arcsec, fwhm_f158 >=1.1x stellar
  median AND <=1.0 arcsec. Point-like tier H2b (ext<0.5, r50 within
  [0.5,1.6]x stellar) passing H0/H1/H3/H4/H5 is counted separately per
  magnitude bin as the stellar-locus contamination estimate, never promoted.
- H3 Repeatability/artefacts: catalogue detections >=2 visits in F158 or
  >=2 in F184 (ndet); nn_arcsec>=1.2; brightdist_arcsec>5. image_flags NOT
  used as a rejection (AGENTS_COMMON lesson).
- H4 Continuum guard: m_f106-m_f184 <= 0.60 AND m_f087-m_f184 <= 0.80.
- H5 Kink (any one), each also >=3 sigma (its own propagated error):
  (a) INTERNAL: exists internal filter X (neighbours present in program)
      with excess_X = interp_mag_X(loglambda between neighbours) - m_X
      >= 0.20 mag. X ranges over f087,f106,f129,f158 for 1062 and
      f106,f129,f158 for 1084 (f087 is the blue edge there).
  (b) BLUE-EDGE: 1062: m_f062-m_f087 <= -0.25 AND m_f087-m_f106 >= -0.10.
      1084: m_f087-m_f106 <= -0.25 AND m_f106-m_f129 >= -0.10.
- Pixel cap (frozen): at most 40 primary passers pixel-verified, at most 20
  per program, ranked by kink significance (max excess/sigma over H5a, or
  blue-edge colour sigma for H5b) descending. If primary passers exceed the
  cap, the excess over cap is reported as a scoped limit, not inspected.
- Pixel verification (adapted bluecompact P1-P5, L3 cutouts in memory):
  present in catalogue+pixels in checked filters (1062: f062,f106,f158,f184;
  1084: f087,f106,f158,f184), centroid within 0.3 arcsec, growth
  f0.4/f0.2 >=1.15x same-visit stellar control and <=3.0, no spike wedge
  toward a >50x bright neighbour, no brighter neighbour within 1.2 arcsec
  (flux>cand/6.3 within 22 px beyond 4.5 px), >=100 px from cell edge.
  Automated only; no visual-classification claim is made (no human viewing
  through this channel) — stated in all outputs.
- Latent test: passers are stacked multi-visit catalogue sources; per-candidate
  distinct-date counts are reported. Any candidate resting on a single date
  gets the AGENTS_COMMON latent (persistence) check or is flagged unchecked.

## Controls (frozen, reported at final cut and in funnel)
- C1 Shifted guard: H4 relaxed by +0.50 mag (m106-m184<=1.10, m087-m184<=1.30),
  all else identical. Diagnostic for red-population leakage into the kink.
- C2 Absorption mirror: excess_X <= -0.20 (>=3 sigma) replacing H5a, blue-edge
  dropped, H4 identical. Measures continuum-curvature/photometric kink noise.
- C3 Colour-block shuffle x10 (seed 20261213): within cell, non-F158 flux
  vectors permuted among sources with F158 S/N>=8 and all colours measured;
  H0-H5 re-applied. Mean+-sd at final cut.
- C4 Stellar locus per magnitude: H2b point-tier H5-passers counted in
  m_f158 bins [19,21) [21,22) [22,23) [23,24) [24,25.5], vs primary counts.
- Near-miss: H5 threshold relaxed to 0.15 mag, reported as sensitivity only.

## Positive control (frozen; evaluated AFTER the box above is applied)
PR726 final passers (work/muse_grism/final_passers_table.csv, verdict=pass,
18 rows, read-only positions) matched within 1.5 arcsec to the 1084 sample.
Report (i) fraction found in sample with all filters measured, (ii) fraction
of those passing H4+H5 (colour only, any shape), (iii) fraction passing all
H0-H5. Also: bluecompact pixel-passed/known EmG positions are NOT in
1062/1084 scope except any 1062/1084 rows in its tables — cross-matched and
reported if present. SIMBAD HII/EmG cone control attempted in 03_known.py;
failure recorded as not checked, never as absence.

## Known-object / disposition checks (for pixel passers, and stated for all)
SIMBAD Harvard TAP + NED TAP cones 10 arcsec (must-return controls first,
proven forms from muse_bluecompact 03_known.py), Skydex index match.py
(existing index, no rebuild), grism cross-match to PR726 final table (5 arcsec)
and prism-test candidate list if present in skydex/muse_prism (read-only).
Query date recorded. Failures = "not checked" with reason.

## Deliverable framing
If primary passers do not exceed C2/C3 controls or are pixel/known rejects:
scoped limits entry (no new population). Candidates are named only if they
pass H0-H5, pixel P1-P5, are multi-date, and have no known counterpart;
even then class stays "HII-galaxy colour candidate, class undetermined".
House credit in draft: Muse Ember 1.1 (progress-muse.md credit instruction).

## Amendments
(none at freezing, 2026-12-13)
