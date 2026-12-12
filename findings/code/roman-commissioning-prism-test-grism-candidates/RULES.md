# muse_prism frozen rules — written 2026-12-12, before extracting any candidate prism spectrum

What had been seen before this file: AGENTS_COMMON.md; progress.md sections 2,3,7;
progress-muse.md (wave-1 grism complete, PR 726); work/muse_grism/HANDOFF.md, RULES.md and
final_passers_table.csv (copied read-only to work/muse_prism/final_passers_table.csv, md5
0ac3e1de21ba4990f531166a1fc72d69, provenance: the published wave-1 table); the PR 726 entry
text in skydex/muse_grism/; the wave-1 hiermodel_summary.csv (read-only), which records
PRISM program 1084 detectors 1, 2, 4 as usable and all program 1088 prism detectors as
not usable at the then-cached exposure count; the prism dispersion table
(Spectroscopy_Dispersion_WFI_prism_dispersion.ecsv: 2.5 nm/px at 800 nm rising to
10.7 nm/px at 1800 nm); an inventory grep of data/index/keys.tsv (program 1084 prism:
288 L2 cal detector-exposures = 16 exposures x 18 detectors; program 1088 prism:
216 = 12 x 18; both point at the PFAC field, verified by WCS inversion of the PFAC
sources table against cached 1084 and 1088 prism frames: thousands of catalogue sources
on-detector in each). No prism spectrum of any of the 18 candidates, and no prism
candidate-sample spectrum, has been extracted or looked at. Geometry validation on
bright field stars (step 1 below) precedes candidate extraction and is part of these
rules, not an exception to them.

The 18 candidates (verdict=pass rows of final_passers_table.csv; the 2 pixel rejects,
the SIMBAD AGN row and the 2 control-sample rows are excluded): pfac_004661 (1213 nm),
pfac_018176 (1445), pfac_007237 (1586), pfac_026233 (1381), pfac_010943 (1239),
pfac_030258 (1040), pfac_019373 (1353), pfac_001786 (1322), pfac_032769 (1673),
pfac_001507 (1666), pfac_012527 (1077), pfac_035670 (1822), pfac_026848 (1268),
pfac_005605 (1250), pfac_037719 (1424), pfac_000014 (1900), pfac_001139 (1222),
pfac_021166 (1615). Grism line fluxes (1e-17 erg/s/cm2) are taken from that table.
Note pfac_000014's grism peak at 1900 nm lies at/above the prism red limit
(prism extraction range 745-1830 nm in the wave-1 code): it is expected a priori to be
INDETERMINATE-by-coverage unless a line is found at the red edge; it is included and
reported like the others, not dropped.

## P1 Geometry validation (before any candidate extraction)
Copied/adapted from code/muse_grism (44_geom.py, 46b_hiermodel.py, speclib.py) into
code/muse_prism with paths repointed to work/muse_prism/spec/ and sources.parquet copied
read-only from muse_grism. Kiss: per-exposure trace/wavelength measurement on clean stars
exactly as wave-1 44_geom (PRISM strip rows -330..380, chunks of 16 rows, widened grids
TG 40..160 step 0.5, KG 0.90..1.06 step 0.005), then the hierarchical model of 46b
(global robust surface in detector x0,y0 per quantity + per-exposure median-residual
offset for a and t_ref; leave-one-out MADs computed per exposure group as in 46b).
Scope frozen here: PRISM detectors 1, 2 and 4 only, in program 1084 (all 16 exposures
per detector from keys.tsv) and, as a secondary validation sample, program 1088
(all 12 exposures per detector). A (program,detector) is USABLE only if all wave-1
hiermodel criteria hold on its own re-measured stars: n >= 40 tightened clean stars
(m_f158<20, wrms<0.20, scat<0.5), LOO MAD a <= 8 px, LOO MAD t_ref <= 8 px,
sig_centre <= 3.2 px, 0.9 <= k_centre <= 1.2. Usable (program,detector)s are used for
extraction; all others are excluded and reported with their LOO MADs. If both programs
pass for a detector, both are used and every extraction is tagged by program.
The measured LOO MADs (a and t_ref, px) per usable (program,detector) are reported in
the final numbers and feed the wavelength tolerance in P3.

## P2 Extraction and line statistic (prism resolution)
Extraction: wave-1 47b_extract.py adapted (trace from the P1 hiermodel; per-row sum
within h = ceil(2 sigma) of the trace; per-row sideband median 12-60 px subtracted;
16 blank offsets +-14..56 px step 6; cmag per row from sources.parquet traces;
kind=cand saves the 41-column rectified cutout; prism injections enabled, see P4b).
Stack: wave-1 49_stack.py linesum machinery applied to PRISM rows: line flux at each
row = sum over +-w rows (w = h) of [spectrum - running median over +-40 rows outside
+-(w+3)], converted to erg/s/cm2 through the detector's star calibration
(conv = HC/(lambda)/(K*aeff) x 1e3, the exact inverse of 47b line_dn), regridded to a
1 nm grid 700-1930 nm, exposures combined by inverse-variance weighted mean with
4-sigma clip if >=6 exposures (variance per exposure from its blank offsets);
sigma(lambda) = 1.4826 x MAD of the 16 stacked blank offsets within +-25 nm, dropping
blank rows under traces of sources brighter than 21.0 (wave-1 F1). Minimum stacks:
n_frames >= 2 (prism pair exposures); n_frames is reported per object and no object
with n_frames < 2 is classified CONFIRMED/REFUTED. Halves h1/h2 by time as in wave 1.
Physical scale (frozen for interpretation): prism FWHM_nm(lambda) ~ 3.0 px x D(lambda),
D = tabulated dispersion (2.5 at 800 nm to 10.7 at 1800 nm), i.e. ~20 nm at 1200 nm,
~27 nm at 1600 nm, ~32 nm at 1800 nm. A prism "line" is therefore a box of +-w rows,
not a 1-2 nm spike; the 1 nm grid values are correlated and sigma(lambda) from blanks
is the operative noise.

## P3 Confirmation test for the 18 (frozen)
For each candidate, expected wavelength lam_g and grism line flux F_g from
final_passers_table.csv. Wavelength tolerance (frozen formula, using the P1-measured
LOO MADs of the (program,detector)s actually covering the candidate, worst case):
tol_nm = D(lam_g) x sqrt( MAD_t^2 + (2 x sig_med)^2 ), where sig_med is the median
trace sigma (px) of the candidate's extractions. The peak searched is the maximum
stacked line S/N (flux/sigma) at grid wavelengths within lam_g +- tol_nm; the flux at
that peak is F_p and its S/N is SN_p. The flux at the nearest grid point to lam_g is
F_at. Sensitivity at the expected wavelength: sigma_exp = sigma(lam_g) (blank MAD,
interpolated over gaps), expected_sn = F_g / sigma_exp.
Verdicts, applied in this order:
- CONTAMINATED: cmag at the peak wavelength <= 21.0 (brightest catalogue neighbour
  trace within h+3 px, wave-1 definition), or the 2-D cutout knot centre is offset
  from the trace by > 6 px, or fnu_ratio_med (stacked continuum / catalogue SED,
  1050-1850 nm) outside [0.6, 1.7]. Contamination is judged at the expected wavelength
  rows, not only at the global maximum.
- CONFIRMED: no coverage/contamination failure, SN_p >= 5.0, and 0.25 <= F_p/F_g <= 4
  (a ratio outside this range with SN_p >= 5 is reported as CONFIRMED with a discrepant
  flux ratio, counted separately in the text).
- REFUTED: no coverage/contamination failure, expected_sn >= 6.0 (the grism line would
  have been a >=6 sigma prism detection), SN_p < 3.0, and F_at + 3 sigma_exp < 0.5 F_g.
- INDETERMINATE: everything else, including no covering usable prism frame,
  expected_sn < 6 with SN_p < 5, marginal 3 <= SN_p < 5, or lam_g outside the prism
  extraction range. The quantitative reason (n_frames, sigma_exp, expected_sn) is
  reported per candidate.
Latent-image test (per candidate, frozen): the prism epochs are a different date/mode
from the grism epoch (2026-10-17, already latent-passed for all 18 in wave 1, 582 pairs,
0 hits). For each prism exposure contributing to a candidate's stack, the detector pixel
at the trace row of lam_g (at the peak row if a line is found) is checked in the
preceding two exposures on the same detector (any program/filter): the sky position of
that pixel under the predecessor exposure's WCS is matched (<=1.5 px equivalent,
approx. 2 arcsec cone via WCS invert of catalogue sources) against sources.parquet;
a predecessor source brighter than AB 17 within that pixel is a latent-suspect hit.
Method follows code/transients2/21_latent_check.py in intent (same-pixel predecessor
check) implemented at catalogue+WCS level without downloading predecessor frames;
the implementation and its limits are stated in the report. Expected latent flux
(~1.2e-4 of the predecessor star) is compared with F_p where a hit is found.
A candidate claimed CONFIRMED from prism must pass this test (no hit, or hit with
expected latent < 0.2 F_p); otherwise it is downgraded to INDETERMINATE(latent-suspect)
and reported as such.

## P4 Controls (frozen)
(a) Continuum stars: from sources.parquet, star=True, 18.0 <= m_f158 <= 22.5, finite
m_f106/129/184, covered by >=2 usable prism frames, and wave-1 grism max_sn < 4 in the
wave-1 cand stack tables (read-only). Same prism statistic; report the distribution of
max_sn in 800-1800 nm and of S/N at the 18 candidates' wavelengths (each control measured
at all 18 lam_g values). These gauge the false-positive rate of P3/P5.
(b) Injections: 2-D Gaussian lines injected into prism strips before extraction
(adapted 47b, kind=cand/target) at fluxes 2, 4, 8, 16, 32, 64, 128 x1e-17 erg/s/cm2
at offsets +-26, +-44 px and wavelengths 1000, 1200, 1400, 1600, 1800 nm, on continuum
control stacks; recovery = injected line measured at SN >= 5 within +-tol_nm of the
injected wavelength (P3 tolerance formula with the host detector's MADs). Report
recovery fraction vs flux and the flux at 50% recovery, per wavelength band.
Also: injection-at-candidate-flux test — for each of the 18, the injection recovery
expected at F_g is read from (b) and the blank sigma_exp; this is the quantified
sensitivity behind REFUTED/INDETERMINATE.
(c) Blank offsets: per-object blank-max distribution from the stack (as wave 1), and
the anti-line control: number of sample objects with min_sn <= -6 in 800-1800 nm.

## P5 Frozen prism-only search for NEW candidates (beyond the 18)
Sample: sources.parquet with 18.0 <= m_f158 <= 22.5, finite m_f106/129/184,
>=3 covering usable prism frames (P1-usable (program,detector)s, trace in-strip,
per-exposure hiermodel offset present), excluding the 18 candidates and excluding
control-sample objects identified in wave 1 as already-known/sample objects only by
name (they remain in the sample count but are flagged, not claimed; see P6).
Statistic: max_sn = maximum of prism stacked flux/sigma over 800-1800 nm (P2).
Pass (all required, same style as wave-1 S4): max_sn >= 6.0; cmag at peak > 21.0;
0.6 <= fnu_ratio_med <= 1.7; h1 and h2 S/N within +-tol_nm of the peak (P3 formula at
the peak wavelength) both >= 2.5 (for n_frames = 3, halves are exposure 1 vs 2+3 by
time, as in 49_stack); n_frames >= 3; max_sn > blank_max of the same stack.
Controls at the same cuts: anti-line count (min_sn <= -6), continuum-star pass count
(P4a measured at all wavelengths, not only candidate wavelengths), blank-offset maxima.
Vetting of passers (before any claim): 2-D prism cutout knot centred on the trace
(|offset| <= 6 px) and not a neighbour trace; cmag > 21 rechecked at the knot rows;
latent test per P3 on the detection exposures; catalogue checks per P6.
New prism candidates = passers surviving vetting that are not among the 18, not known
catalogue objects (P6), not control-sample objects. If none survive, that is reported
with the control counts.

## P6 Catalogue checks (frozen)
For the 18 (confirmation context) and for any new P5 candidate: (i) SIMBAD Harvard TAP
cone search (control query must return a known object first, e.g. NGC 6543, before any
empty answer is trusted), radius 10 arcsec, query date recorded; (ii) DESI field list
match (wave-1 DESI control list, read-only, work/muse_grism/spec/objects_desi.csv);
(iii) Skydex index via code/skydex/match.py on the EXISTING index in work/skydex_index/
(no rebuild, no concurrent rebuild; the PR 726 entry is an expected match for the 18).
Known objects are flagged as known, never claimed as new. Failures are recorded as
"not checked" with the reason.

## P7 Draft entry (frozen intent)
A draft is written in skydex/muse_prism/ ONLY for outcomes that pass: (a) a
follow-up-style confirmation entry referencing PR 726 with honest counts
(confirmed/refuted/indeterminate/contaminated) if at least one candidate is CONFIRMED
(re-futations alone are also a publishable scoped limits/confirmation outcome — the
coordinator decides), and/or (b) new prism candidates from P5. Staging script with the
`if grep ...; then exit 1; fi` leftover-path test proven by a planted bad file in a
scratch dry run; offline validator; limits <=95 files, <4 MB total, <=500 KB per file,
<=150 KB per cutout, short_description <= 120 chars; default three-name credit:
discoverer "@pmcao, Anna Cao, Alex Cao", found_by "@pmcao, Anna Cao and Alex Cao, with
Claude (AI agents)", measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Claude (AI agents) on the public products". If all 18 are
refuted/indeterminate/contaminated with quantified sensitivity and P5 finds no new
candidate, a scoped limits/confirmation draft may still be prepared for the coordinator
to accept or decline.

## Machine and access rules (from the brief, newest sections win)
Max 2 computing workers for this search; start a worker only while 1-minute load < 26
(re-checked per launch); nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR thread vars = 1
set before numpy import in every script; no process above ~20 GB. Folders only:
code/muse_prism/, work/muse_prism/, skydex/muse_prism/. No git/PRs/submissions/accounts;
outside queries read-only, generic User-Agent, <=4 concurrent per host (Roman bucket
<=10). HANDOFF.md kept current. Amendments to these rules are dated, with what had
already been seen stated.

## Amendments
- 2026-12-12 (scope extension for geometry validation, BEFORE any candidate or search
  prism spectrum was extracted): after P1 validation on dets 1/2/4 (all six
  (program,detector)s passed: LOO MAD a 0.05-4.46 px, t_ref 2.42-4.56 px) and coverage
  computed by WCS inversion only, 11 of the 18 candidates have >=2 covering frames on
  dets 1/2/4 and 7 have none (pfac_000014, 001786, 007237, 021166, 026233, 030258,
  032769). WCS-only coverage over all detectors shows those 7 lie on prism dets 3, 7, 8
  (1084/1088) and 10, 12. Amendment: P1 geometry validation is extended to dets
  3, 7, 8, 10, 12 in both programs 1084 and 1088 (all exposures, 140 frames), with the
  SAME usable criteria; only (program,detector)s passing those criteria are used for
  extraction, for both the 18-candidate test (P3) and the P5 search sample. What had
  been seen at amendment time: P1 geometry results for dets 1/2/4, pointing coverage
  counts (WCS/catalogue only), and the wave-1 grism table. No prism pixel data of any
  candidate or search object had been extracted or inspected. All other rules unchanged.
- 2026-12-12 (implementation fix in copied stack code, no rule change): the first stack
  run returned no stacks because prism wavelength descends with detector row and
  np.interp requires ascending xp. Fixed by sorting by wavelength in regrid and cmag
  interpolation in code/muse_prism/49_stack_prism.py. At fix time no stacked spectrum
  existed and none had been inspected; the frozen statistic (P2) is unchanged.
- 2026-12-12 (stack continuum-window amendment, after control evaluation): the P2
  running-median window (+-40 rows, copied from the grism code) fails on prism
  controls: the 36 continuum-star control stacks have median max_sn 34 (range 7-151)
  over 800-1800 nm, and bright-object stacked spectra show +-100s of 1e-17 continuum-
  curvature artefacts far above the blank sigma. Cause: the prism trace is only
  ~190 rows, so +-40 rows spans 100-400 nm and does not track continuum curvature.
  Amendment: the linesum running-median window is +-12 rows outside +-(w+3) for all
  prism stacks (confirmation and search). The original +-40-row confirmation verdicts
  are preserved in work/muse_prism/confirmation18_win40.csv and reported alongside;
  the amended statistic is the primary one for the P5 search. What had been seen:
  control-stack statistics and the 18 stacked spectra under the original window.
  The P3 verdict thresholds, tolerances, cmag and fnu cuts are unchanged.
- 2026-12-12 (geometry-extension results, recorded before candidate unblinding):
  dets 3,7,8,10,12 validated in both programs. Usable additionally: 1084 dets 7,8,10
  and 1088 dets 7,10. Failing (excluded): det3 both programs, det12 both, 1088 det8.
  Full LOO table in spec/hiermodel_summary.csv. No candidate spectrum had been stacked
  or inspected at that point (extraction of cand+ctrl had completed; first stack attempt
  produced no stacks, see fix above).
- 2026-12-12 (implementation optimisations, equivalence-verified, no rule change):
  47b_extract neighbour/contamination loop and row sums vectorised (identical outputs
  verified array-by-array on 23 re-extracted files); 49_stack linesum/noise medians
  replaced by exact sorted-gather medians (verified identical on random and real arrays,
  including per-object stack equivalence after restacking). Statistics unchanged.
- 2026-12-12 (P5 vetting localisation test, added after frozen-cut passers were counted
  and before any new candidate was claimed): the frozen P5 statistic passes 1,358/8,194
  search objects (controls 15/36) with peaks clustered at 1640-1710 nm - continuum
  features, not lines. Vetting per P5 ("knot on trace" in 2-D cuts) was therefore
  implemented as: knot cross-dispersion offset <=6 px AND wavelength localisation
  loc = (centre - max(sidebands))/centre >= 0.5 in the median 2-D cut (centre rows
  within tol/2 of the peak, sidebands tol/2 to 2.5*tol), where tol is the P3 tolerance.
  Result: 9 passers meet both (controls: 0/15 passers with loc>=0.5). One (prism_052727)
  is rejected on its cut (bright neighbouring trace ending at the peak rows); one
  (prism_021570) is a known SIMBAD X-ray source and is flagged, not claimed. The
  remaining 7 are the new prism candidates. The frozen-cut counts (1,358 passers,
  anti-line 7,094) are reported unchanged alongside.
