# muse_grism_lmc frozen rules — written 2026-12-12, BEFORE candidate-sample extraction/search

What had been seen before this file: this brief; AGENTS_COMMON.md; progress.md §§2,3,7;
progress-muse.md wave-1 grism section; work/muse_grism/HANDOFF.md+RULES.md;
work/highz/HANDOFF.md (grism grid caveat: widen TG to -620..-260, KG 0.95-1.15 —
already in the copied 44_geom.py); own inventory grep of data/index/keys.tsv for
program 1028 (below); one F146 L4 catalogue file header/count inspected to build
sources (r0102805006001001001_0001_wfi01_f146_cat.parquet, 14,682 rows).
NO candidate spectrum has been extracted or searched. Geometry validation on 1028
detectors (allowed to precede these rules, as in wave 1) had NOT yet been run when
this file was written; it is run next, then positive controls, then — only if the
frozen geometry criteria pass on some detector and bright controls are recovered
(or the failure is understood and stated) — the frozen search below. Any later
change is a dated amendment stating what had been seen.

## Inventory (own grep of data/index/keys.tsv, 2026-12-12)
Program 1028 grism L2: exactly 36 detector-exposures = 2 exposures x 18 detectors:
r0102805006001003001_0001_..._grism (2026-10-04T04:30:22 UTC, 97.682 s) and
..._0002_... (04:32:26, 97.682 s), both pointing 80.3893,-69.4311 roll 95.09
(per-d coverage polygons in work/transients2/spec/dispersed_index.csv, read-only).
Imaging at the same pointing: F146 r0102805006001001001_0001/_0002 (60.09 s) and
prism r0102805006001002001_0001/_0002 — the predecessor exposures for the latent test.
This is a calibration/alignment field in the LMC (CAR-086, per catalogue metadata).
Max frames per source = 2 (identical pointing, no dither). Wave-1 PFAC had 137
cached det-exp and stacks of >=8 frames; that frame count cannot be copied here
(see dated adaptation A1 below, fixed pre-unblinding from the inventory alone).

## Sources
S0: sources.parquet built (own script 01_sources.py) from the 18 F146 L4 catalogues
of r0102805006001001001_0001 (same pointing), columns ra/dec (ra_psf/dec_psf),
m_f146 (psf_flux), m_f158 := m_f146 as the magnitude proxy for the copied pipeline
(1028 has no F158/F106/F184 at this pointing; F129 tiles exist elsewhere in 1028 but
are not at this pointing and are not used for the SED), m_f129/m_f106/m_f184 = NaN,
r50_f158 := fluxfrac_radius_50, is_extended, star := not extended & 16.5<m_f146<20.5
& psf_flags==0. speclib PIV gains m_f146=1468 nm (approx. band pivot; SED point only).
Contamination magnitudes use min(m_f129,m_f146,m_f158) as in the copied extractor.

## Detector usability (copied from wave-1 PFAC hierarchical model, 46b)
Geometry: 44_geom.py (widened grid TG -620..-260 KG 0.95-1.15) on both grism exposures
x 18 detectors, stars from S0. Hierarchical model: global robust surface in (u,v)
(per-quantity kind chosen by LOO) + per-exposure median-residual offset for a and
t_ref (>=4 tightened clean stars/exposure required for an offset). Tightened clean:
clean flag & m_f158<20 & wrms<0.20 & scat<0.5.
USABLE iff: n_tightened >= 40, LOO MAD a <= 8 px, LOO MAD t_ref <= 8 px,
sig_centre <= 3.2 px, 0.9 <= k_centre <= 1.2 (wave-1 values verbatim).
Only usable detectors with a measured per-exposure offset are searched.
If NO detector passes, stop: document the exact failure point per detector
(counts, MADs) and deliver a scoped geometry-failure report — no forced search.

## Positive-control plan (before the search)
SIMBAD (Harvard TAP, https://simbad.harvard.edu/simbad/sim-tap/sync, generic UA,
must-return control NGC 6543 queried first in the same session): cone at the grism
centre (80.389,-69.431) radius 1.3 deg for otypes PN, HII, WR, Be*, Em* (wave-1 query
form), then keep only objects inside the exact grism footprint (WCS inversion into a
usable detector, 0<x<4088, 0<y<4088) and matched to an S0 source within 2 arcsec.
Controls are those matched objects with m_f146 < 21 (bright enough that a PN/HII
line could plausibly exceed the continuum-based noise; LMC PN/HII expected lines in
1020-1900 nm at z~0: HeI 1083, Pa_gamma 1094, [FeII] 1257, Pa_beta 1282 nm).
Extract controls first (independent cid kind='ctrl'). A control is RECOVERED if an
expected line lies within +-10 nm of a stack peak with S/N >= 5 (stack of the <=2 frames).
Proceed to the frozen search only if at least one bright (m_f146<20) control is
recovered, OR injections (below) recover and the control non-recovery has a stated
physical/instrumental cause (e.g. control extended beyond the slit, below sensitivity
estimated from its continuum sigma). Otherwise stop and report the failure point.

## Frozen search (adaptations A1-A3 are pre-unblinding, inventory-driven)
Extraction/stack: copied 47b_extract.py / 49_stack.py (trace from hiermodel; sum within
h=ceil(2 sigma); sideband 12-60 px; 16 blank offsets +-14..56 px; cmag per row;
line-sum +-h minus running median +-40 rows outside +-(h+3); inverse-variance mean,
4-sigma clip if >=6 exposures (never triggered here); sigma(lambda)=1.4826*MAD of
stacked blanks within +-25 nm; blank rows dropped under traces brighter than 21.0).
Sample S2': S0 sources with 18.0 <= m_f146 <= 22.5, finite m_f146, >=2 covering grism
frames on usable detectors (40_coverage over the 2 exposures; identical pointing).
  A1 (frame count): wave-1 ">=8 frames" and stack minimum 3 are impossible (max 2
     exist). Frozen here instead: stack requires >=2 frames (49_stack edited '<3'->'<2'),
     search sample requires exactly the 2 covering frames, halves h1/h2 are the two
     single exposures. Dated 2026-12-12, before any extraction; reason: inventory above.
  A2 (magnitude column): m_f158 in wave-1 cuts is m_f146 here (S0); finite-colour
     requirement dropped (no F106/F184 at this pointing).
  A3 (SED): PIV adds m_f146=1468 nm; fnu_ratio compares extracted continuum to the
     single-band flat extrapolation of m_f146. Wider scatter expected; the frozen
     ratio window is unchanged.
Statistic S3 (unchanged): max_sn = max flux(lambda)/sigma(lambda), 1020-1900 nm, 1 nm grid.
Candidate pass S4 (all required, thresholds verbatim from wave 1 except A1 frame count):
  max_sn >= 6.0; cmag at peak > 21.0; 0.6 <= fnu_ratio_med <= 1.7;
  h1 and h2 S/N within +-2 nm of peak both >= 2.5; n_frames == 2;
  max_sn > blank_max_max (largest blank-offset peak in the same stack);
  peak in 1020-1900 nm.
Controls S5 (same cuts): (a) anti-lines min_sn <= -6 count in sample; (b) blank-offset
  maxima distribution and count of blanks exceeding the real max in (passer) stacks;
  (c) continuation/contamination check: control stars (kind='star', bright stars) passing
  S4 counted as false positives; (d) pixel injections (copied extractor, kinds cand/ctrl:
  2,4,8,16e-17 erg/s/cm2 at offsets +26,-26,+44,-44 px, six wavelengths) — recovery at
  S/N>=6 vs injected flux on cand stacks, plus recovered/injected flux medians.
Vetting S6 (before any claim): 2-D rectified cutouts per passer (line on trace, not a
  neighbour trace/zeroth order), morphology (is_extended, fluxfrac_radius_50),
  dates/detectors span (= the two 2026-10-04 exposures; single date => latent test
  mandatory for EVERY passer, S7), SIMBAD cone 10 arcsec (Harvard TAP, NGC 6543 control),
  Skydex index via code/skydex/match.py only (10 arcsec).
Classification S7: lines via copied 12_classify.py list, tolerance +-10 nm. PN/HII/other:
  a class is stated only with >=2 lines of one redshift solution at S/N>=3, or one
  unambiguous line (e.g. Pa_beta+Pa_gamma at z~0) with morphology; catalogue PN/HII
  match within 2 arcsec => "known, not new" regardless. Extended (r50 large /
  is_extended) + HII-type ratios favours HII; compact + PN catalogue/high-excitation
  pattern favours PN; otherwise "emission-line candidate, class undetermined".
  No redshift/class beyond the evidence.
Latent test S8 ( EVERY claimed candidate, wave-1 completion lesson): for each of the
  2 grism exposures and the candidate's knot pixel (trace column at peak row, peak row)
  AND undispersed pixel (x0,y0): the 2 preceding exposures on the same detector
  (time order from work/transients2/spec/dispersed_index.csv only for predecessors —
  if a predecessor program/exposure is not in that index or data/index/exposures_*.csv,
  record not examined with the idle gap), checking (i) saturated DQ pixels 7x7 at that
  pixel (range read) and (ii) L4 catalogue brightest source AB<18 within 6 px
  (transients2/21_latent_check.py method; wave-1 10_latent.py implementation copied).
  FAIL if saturated pixel or AB<18 source within 6 px in either predecessor at the
  knot pixel. Predecessor #1 for _0001 is the prism _0002 exposure and for _0002 the
  grism _0001 itself (same pointing/pixels) — a same-source star there is expected and
  is distinguished from a latent by the test's own criterion applying to the KNOT pixel
  in a dispersed predecessor: state per-pair results explicitly, do not hide them.
Catalogue checks S9: SIMBAD cones per candidate (above), Skydex index cones via
  match.py; DESI/other lists only if read-only available, else "not checked".
Draft S10: skydex/muse_grism_lmc/ for new passers or scoped limits/geometry entry;
  staging proven with planted-file `if grep...;then exit 1;fi`, scratch dry-run,
  offline validator, limits <=95 files / <4MB / <=500KB per file / <=150KB cutout /
  short_description <=120 chars, default three-name credit. No git/PRs.

## Amendments
- 2026-12-12 GEOMETRY AMENDMENT (before any candidate extraction; geometry pilot only):
  Pilot on WFI01 _0001 (84 stars) under the copied wave-1 definitions gave 0 clean stars:
  catalogue-isolated 0/84 (LMC density ~15k sources/detector makes "no source within
  2 mag in 12x1500 px" impossible) and t_ref/k piled on grid edges (single-band F146
  flat-fnu SED is a poor shape; wrms median 0.32). Frozen changes, geometry code only:
  (1) wavefit gains a per-star SED power-law slope alpha (fnu ~ lam^alpha about 1468 nm,
  coarse+fine grid, rows subsampled x3) — the wave-1 multi-band SED does not exist at
  this pointing (no F129/F106/F184/F158 imaging covers it; checked in the CT1 visit
  index: nearest F129 visit centre 20 deg away);
  (2) clean drops the catalogue-isolation requirement (isolated kept as a column;
  scat<0.7, in_strip, not wedge, wrms<0.25 unchanged) — the robust hierarchical surface
  fit's per-quantity clipping is the outlier defence, as in wave 1;
  (3) star pool drops the psf_flags==0 requirement (2107 vs 1849 stars; scat/wrms reject
  blends). Detector-usability thresholds (n>=40 tightened, LOO MADs, sig, k) are NOT
  changed by this amendment. What had been seen: the one WFI01 pilot geometry table only.

Resource rules (from brief): max 2 computing workers, launch only while 1-min load <26
(re-checked per launch), nice -n 19 ionice -c3, thread vars=1 before numpy import,
<=~20 GB/process, retained <30 GB (delete _cal frames after extraction; cats deleted
after sources built). Outside queries read-only, generic UA, <=4/host.
- 2026-12-12 GEOMETRY AMENDMENT 2 (before any candidate extraction; geometry only):
  WFI01 pilot with amendment-1 code: 1/99 clean (in_strip 38/99, wedge 87/99, alpha at
  grid edge for many bright stars), BUT bright-star a and t_ref agree with the wave-1
  PFAC WFI01 hierarchical surface to a few px (e.g. m16.62 star: a -9.6 measured vs
  -10.1 PFAC-surface, t_ref -554 vs -551) — the surface transfers, per-star fits are
  noisy/multimodal in the crowd. Frozen change: the hiermodel FIT POOL is
  scat<0.7 & wrms<0.25 & m_f158<20 with no clean-flag/wedge/in_strip requirement
  (robust surface clipping is the outlier defence); usability thresholds (n>=40 in
  pool, LOO MAD a<=8, t_ref<=8, sig_centre<=3.2, k_centre 0.9-1.2) unchanged and
  still gate which detectors are searched. What had been seen: WFI01 _0001 geometry
  table + strip plot only; no candidate/control spectrum extracted.
- 2026-12-12 AMENDMENT 3 (pre-extraction): (a) positive-control pool = ALL SIMBAD
  PN/HII/WR/Em*/Be* matched <2 arcsec to F146 sources (37 objects; brightest matched
  PN m_f146=22.6, so the m<21 control cut would have left only Em* sources — recovery
  is judged per control vs its magnitude/detector instead); (b) extractor neighbour
  loop restricted to mb<21.5 (cannot change any frozen cmag>21 or blank<21 outcome;
  dense-field speed). What had been seen: SIMBAD cone + source-match table only.
- 2026-12-12 AMENDMENT 4 (geometry diagnostics only, pre-search; thresholds unchanged):
  Two rescue attempts were tried on WFI01 _0001 and both failed the same frozen
  LOO thresholds, so neither was adopted: (a) per-star refit with k fixed to the
  wave-1 PFAC WFI01-03 surface value at each star (per-detector dk scan, alpha free):
  median profile wrms 0.26 over 45 pool stars at every dk, only 3 stars with
  wrms<0.20 & scat<0.5; (b) median-stacked aligned profiles: stack level 0.4-0.7 of
  plateau everywhere (no zero regions — crowded sidebands), split-half dt estimates
  disagree by ~100 px. Conclusion recorded: the wave-1 per-star wavefit/sideband
  method does not validate on this crowded LMC field; centroid a residuals vs the
  PFAC surface have MAD 15-22 px on WFI01-03 (also >8 px). No detector is declared
  usable on rescued geometry. What had been seen: WFI01 geometry/profile diagnostics
  only; still no candidate or control spectrum extracted.
