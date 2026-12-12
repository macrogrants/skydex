# muse_carbonstars: foreground carbon-star candidates by very red point-source colours

## Rules frozen date and disclosure of what had been seen

Frozen 2026-12-12 20:14 UTC, BEFORE any carbon-star colour selection was run
on the Roman samples and before any candidate survivor, cutout, or
colour-colour position of an unknown source was examined in this search.

What had been looked at, exactly:
- AGENTS_COMMON.md (newest relevant amendments: 32-core ceiling gate
  start <27 / nothing >=32 in the task brief, which is stricter than the
  wave-6 progress amendment; this agent works at cap 1 computing worker).
- progress-muse.md wave-6 table (carbonstars row 10) and its ceiling
  amendment (project 32->40 cores for wave 6; not used here, task cap 1
  and gate <27 apply).
- Existing on-disk carbonstars state, audited in full:
  code/muse_carbonstars/00_locus.py and
  work/muse_carbonstars/{locus_by_mag.csv,locus_percentiles.csv,locus.log}.
  How the locus was computed (from 00_locus.py): read-only reuse of the
  muse_redcompact stacked samples sample_{1049,1062,1084}.parquet; bright
  point-like locus subset only = stacked F158 S/N>=30, median sharp_f158 in
  [0.30,1.30], median ext_f158<0.5, EE-corrected m_f158 in [18,23]; no colour
  cut of any kind. Colour percentiles were then tabulated for pairs
  (f062-f158, f087-f158, f106-f158, f129-f158, f158-f184, f129-f184,
  f106-f184, f062-f184, f087-f106) where the blue filter had S/N>=10
  (and >=10 in the second filter when it was not f158), and magnitude-binned
  medians for f062/f106/f129/f158 minus f158. Counts in locus.log:
  locus subset 31,390/589,695 (1049), 68,189/2,503,208 (1062),
  92,890/5,054,785 (1084).
  Unblinding statement: no individual candidate, coordinate, or survivor
  list was produced or looked at. Aggregate tail percentiles (p99-p99.99
  and max) of the bright parent sample WERE printed in locus.log; that is
  stellar-locus/parent-sample calibration, explicitly allowed pre-freeze,
  and the extreme tails are heavily contaminated by compact galaxies and
  noisy blue fluxes, so no cut below is set from a tail percentile of an
  individual source. One locus bug is recorded and the affected rows are
  not used: locus_by_mag.csv contains f158-f158 zero rows (the binned code
  always subtracts m_f158, so the f158-f184 bin row is identically zero);
  all f158-f158 rows are discarded.
- Prior muse_redcompact RULES/funnel/HANDOFF (read as the sample-building
  pattern and boundary definition; its red-compact counts are a different
  search, not carbon survivors).
- SIMBAD positive-control probe (code/muse_carbonstars/01_simbad_probe.py,
  2026-12-12): control cone on IRC+10216 returned the C* object
  (sp_type C9,5e); control by name 3C 273 returned. Cone/box queries for
  otype C*, Mi*, SR* and sp_type LIKE C% around each field found NO known
  carbon star inside any Roman footprint: 1049 0, 1062 0, 1084 0 in-field
  (the only C* in the large 1084 search circle, IRAS F17289+7010 at
  Dec +70.14, lies outside the 1084 footprint Dec +72.26..+73.86).
  Consequence: there is no in-field known-carbon-star recovery sample;
  the positive control for this search is synthetic (see below), stated
  plainly, not a catalogue recovery rate.
- Blackbody colours at Roman pivots (work/muse_carbonstars/blackbody_locus.csv,
  Planck f_nu, A_lambda = Av*(lambda/0.55)^-1.7*0.83), computed before any
  selection. A 2000-2800 K blackbody (the carbon-star temperature range,
  before C2/CN blue suppression and dust) has f087-f158 = 2.10..0.98,
  f106-f158 = 1.14..0.47, f129-f158 = 0.46..0.16, f158-f184 = 0.21..0.03
  (Av=0); reddening Av=3 raises f087-f158 by ~0.7 and f158-f184 by ~0.1.
  Normal stars are far bluer (4000 K: f087-f158 0.17; 6000 K: -0.40).

## Scope and boundaries (frozen)

- Point sources only, stacked L3 sky-cell L4 samples for 1049/1062/1084
  built by muse_redcompact (read-only reuse; samples are NOT rebuilt here,
  copy-code pattern only). Foreground carbon-star candidates: very red in
  the optical-to-1.6um colours, but NOT rising into F184 like the
  redcompact little-red-dot/AGN selection.
- Distinct from muse_redcompact: that search required f158-f184>=0.80
  (plus f129-f158>=0.50 or f106-f158>=0.80) and actively selects sources
  whose flux rises to 1.84um. This search requires f158-f184<=0.65.
  Overlap with redcompact frozen passers is checked and reported; by
  construction the primary carbon cuts below exclude the redcompact
  redness condition.
- Distinct from highz dropouts: candidates must be DETECTED (stacked
  S/N>=5) in f087 and f106 (1062/1084) / f062 (1049), and colours are capped
  above (f106-f158<=2.0 etc.) to reject blue-band dropouts/mismatches.
- No carbon-star class is claimed from colours alone: late-M/L dwarfs have
  near-identical broad-band colours. Tentative class wording is
  "very red point source consistent with a carbon star or a late-M/L dwarf";
  a foreground claim requires a Gaia/SIMBAD counterpart check (below).

## Samples (inventory, frozen)

Stacked-source samples work/muse_redcompact/sample_<prog>.parquet
(aper02, EE-corrected with the release EE fractions in 00_locus.py):
- 1049 COSMOS: 589,695 sources, 396 cells, RA 149.634-150.856 Dec +1.665..+2.887;
  filters f062, f158 only (single-colour field, reported separately).
- 1062 EDFS: 2,503,208 sources, 347 cells, RA 58.029-59.756 Dec -49.883..-48.763;
  filters f062 f087 f106 f129 f158 f184.
- 1084 PFAC: 5,054,785 sources, 934 cells, RA 261.094-267.300 Dec +72.257..+73.863;
  filters f087 f106 f129 f158 f184 (no f062).
No F213 in any program. AB mag = 31.4-2.5log10(EE-corrected flux_nJy).

## Frozen selection (primary candidate threshold)

All magnitudes/colours from stacked aper02 EE-corrected fluxes; colour
errors propagated from catalogue errors.

C0 Detection: stacked S/N>=10 in f158; for 1062/1084 also S/N>=5 in f087,
   f106 and f184 (f184 needed to apply the upper bound); for 1049 S/N>=3
   in f062.
C1 Magnitude: 17.5 <= m_f158 <= 24.0 (bright end excludes saturated stars;
   faint end excludes the noise-dominated blue-flux tail).
C2 Point-like (median in f158, as redcompact R2): sharp_f158 in [0.30,1.30],
   ext_f158<0.5, r50_f158 and fwhm_f158 each within [0.5,1.6]x the
   per-(program,f158) median of bright (stacked S/N>=30, ext<0.5) sources
   (calibration computed from the parent sample before colour cuts, as in
   redcompact amendment 1), psff_f158 median in {0,1}. OTHER_BAD_PIXEL
   image flag is NOT a rejection.
C3 Artefacts: nn_arcsec>=1.2; brightdist_arcsec>5 (same definitions as the
   sample build). Recorded, not a hard repeat-visit cut: per-cell visit
   coverage differs by program (1062 cells are largely single-visit per
   filter), so multi-date status is recorded per candidate and the latent
   test (below) governs single-date claims instead of a blanket cut that
   would remove a whole field.
C4 Redness, 1062/1084 primary (all required):
   - m_f087-m_f158 >= 1.30 mag, >=3 sigma;
   - m_f106-m_f158 >= 0.70 mag, >=3 sigma;
   - m_f106-m_f158 <= 2.00 mag (dropout/mismatch cap);
   - -0.50 <= m_f158-m_f184 <= 0.65 mag (measured, S/N_f184>=5; this is the
     carbon/cool-star window and excludes the redcompact rise);
   - if f129 S/N>=5: m_f129-m_f158 >= 0.25 mag (recorded; a negative
     f129-f158 with f106-f158>=0.70 is a mismatch flag, reported, not a
     silent pass);
   - 1062 only, if f062 S/N>=3: m_f062-m_f158 >= 2.00 mag, >=3 sigma
     (a measured f062 colour bluer than this fails; unmeasured f062 does
     not promote or demote by itself).
   Justification fixed pre-counts: the pair (f087-f158>=1.30,
   f106-f158>=0.70) is reached by blackbodies T<=~2600 K unreddened or
   T<=~3000 K with Av>=3, and by essentially no normal star (4000 K gives
   0.17/0.0); the f158-f184 window matches a ~1-1.5um-peaked cool SED and
   rejects both LRD-like rises (>=0.80) and hot/blue SEDs (<-0.5).
C5 Redness, 1049 single-colour (reported separately, never pooled):
   m_f062-m_f158 >= 3.00 mag, >=3 sigma, m_f062-m_f158<=7.0, with C0-C3.

Near-miss counts at looser colours (f087-f158>=1.0 / f106-f158>=0.5) are
reported for sensitivity and do NOT create candidates.

## Positive control (frozen design; in-field catalogue sample = 0, see disclosure)

No SIMBAD C*/C-spectral object lies in any footprint, so recovery of known
in-field carbon stars is 0/0 = not measurable, stated in every output.
Feasible positive control, run before promotion of any candidate:
synthetic injections through the colour-cut stage only. Blackbody SEDs
(T=2000,2200,2500,2800,3000 K; Av=0,1,3) at m_f158=20 and 22, with
per-filter flux errors set to the median stacked errors of bright
point-like sources at that magnitude in each program, 200 noise
realisations each; fraction passing C4/C5 colour+significance cuts is the
recovery efficiency. Point-like/pixel stages are not injected (catalogue
level only) and completeness is not claimed beyond this stated test.
Expected pre-registered boundary: T<=2800 K (Av>=0) and T=3000 K (Av>=3)
recover; warm/unreddened 3000-3500 K carbon stars do not (by design).

## Controls (frozen; real vs control at every cut)

- K1 Colour shuffle x20: within each (program, cell, integer m_f158 bin),
  the block of non-f158 fluxes/errors is permuted among sources with
  S/N_f158>=8 and all required colours measured; C0-C5 re-applied.
  Seed 20261212. (Magnitude-matched shuffle.)
- K2 Blue mirror: sign-reversed f087-f158 and f106-f158 thresholds, other
  cuts identical (1049: sign-reversed f062-f158).
- K3 Shifted-position catalogue check: SIMBAD/Gaia cones repeated at
  +60 arcsec Dec offset for pixel passers; matches there bound chance
  counterpart rates. (Position-shift control for the catalogue stage.)
- K4 Blackbody locus (above) as the stellar-locus reference.

## Pixel verification (frozen; ALL passers, with stated contingency)

For every C0-C5 passer, L3 coadd cutouts from the public bucket (range-read
via code/highz/l3io.py, not retained) in all filters used by its colour
cuts (1062/1084: f087,f106,f158,f184; 1049: f062,f158), criteria P1-P5 as
in redcompact RULES (compact/centred within 0.15 arcsec and PSF-like growth
vs a bright star in the same coadd; present at same position in every used
filter; no diffraction-spike wedge toward a bright neighbour; no
contaminating neighbour within 1.2 arcsec brighter than candidate-2mag;
not on edge/gap). Fail any => not promoted, reason reported.
Contingency frozen in advance: if a field has >250 passers, pixel checks
run on the top 250 by summed required-colour significance among passers
with S/N_f158>=20, truncation stated; no unchecked source is promoted.

## Latent test

Any candidate whose red-filter detections rest on a single date (all
ndates in used filters = 1 distinct MJD day) or a single visit set gets the
predecessor test adapted to these products: for each catalogued detection
exposure of the candidate in its cell (per-visit rows in the cell parquet,
meta times), the preceding 1-2 visits in the same cell (any filter) are
checked for a catalogue source within 6 cell px (0.33 arcsec) with
aper02 AB<=17.5 at the candidate pixel, plus the signature check (absent
in exposure 1, present in 2/3). The sky-cell products carry no detector id,
so a full same-detector-pixel test (code/transients2/21_latent_check.py)
is recorded as not fully applicable to L3 cell stacks, with this adapted
catalogue-level test and multi-date status stated per candidate; no
single-date candidate is promoted on catalogue evidence alone if the
adapted test flags a bright predecessor. Multi-date candidates: latent
test not applicable, dates listed.

## Known/foreground checks (frozen)

- Skydex index via code/skydex/match.py only (existing index, no rebuild),
  10 arcsec cones.
- SIMBAD Harvard TAP cones (10 arcsec), must-return control first
  (3C 273 by name / IRC+10216 C* cone as proven above); NED TAP likewise
  with its control. Sequential, generic UA, <=4/host. Failures =
  "not checked" + reason + date.
- Gaia DR3 ESA TAP cones (1 and 5 arcsec): match, parallax, proper motion.
  A Gaia match within 1 arcsec with parallax>=5 sigma or significant
  proper motion supports foreground; no Gaia match at m_f158>21 is
  inconclusive (Gaia limit), not evidence against.
- A <=2 arcsec SIMBAD match to a known carbon star, Mira, or late dwarf
  reclassifies the source as known (reported, not a new candidate);
  a match to a galaxy/AGN removes it from carbon candidacy.

## Drafting and limits (frozen)

Candidates only if >=1 source passes C0-C5 + pixel P1-P5 + latent (where
applicable) + is not a known galaxy/AGN/dwarf in SIMBAD/NED/Gaia/Skydex.
Otherwise stage a scoped limits entry. Staging: <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/cutout, short_description<=120 chars, planted-file
proof of the leftover-path test, offline validator, no publishing.
Credit: Muse Ember 1.1 (entry credit lines in the gaiaorphans pattern).

## Amendments
(none yet; any later change will be dated here with what had been seen)

### Amendment 1, 2026-12-12 (after synthetic injection run, before pixel/promotion; thresholds unchanged)
Injection recovery (03_inject.py, 200 realisations/cell) differs from the
pre-registered expectation in two stated ways: (i) 2500 K Av=0 blackbodies
fail in 1062/1084 solely at the f129-f158>=0.25 step (true colour 0.24);
(ii) 2800 K Av=0/1 fail the primary f087-f158>=1.30 step (true colours
0.98/1.22). Measured sensitivity is therefore: 1062/1084 recover
T<=2200 K at Av=0,1,3, 2500 K at Av>=1, 2800-3000 K only at Av=3, and
3500 K not at all; 1049 (f062 single colour) recovers most T<=3000 K at
m_f158=20 but cool/reddened sources at m_f158=22 by only 0-29% because the
f062 flux falls below S/N>=3. No threshold was changed in response; the
sensitivity boundary above replaces the pre-registered expectation.
Candidate counts had been seen (funnel) but no pixel/promotion decision
had been made when this amendment was written.

### Amendment 2, 2026-12-12 (execution notes after pixel run; no threshold change)
(i) Pixel panels use exactly the frozen colour filters per field (f087,f106,
f158,f184 in 1062/1084; f062,f158 in 1049); an earlier draft of the copied
pixel script added an extra f129 panel, removed before the production run
so the executed test matches the frozen P1-P5 wording. A 6-coadd cache was
added for speed (no criterion change). (ii) 07_gaia.py nearest-separation
had a units bug (chord*3600 instead of chord*206265, 57x too small) caught
because its ball-query counts disagreed; fixed and rerun before any Gaia
result was used. (iii) SIMBAD/NED control cones in 06_known.py are the
proven ULAS J1120+0641 z>6.3 form (returned 4 SIMBAD / 40 NED rows), not the
by-name form mentioned in an earlier draft script comment.
