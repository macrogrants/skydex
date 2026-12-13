# muse_galsizesz — galaxy apparent-size evolution with photo-z in PFAC (program 1084): FROZEN RULES

Written 2026-12-13 02:02 UTC, BEFORE any r50-versus-photo-z relation, median, slope, or
bin count for this search was computed. Seen at writing time: AGENTS_COMMON.md (max 1 computing
worker for this agent, load<35 launch gate per the wave-7 brief, keep 1 core free, nice -n 19
ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before numpy import, <=~20 GB/process);
progress.md sections 2, 3, 7; progress-muse.md wave-7 line for galsizesz and the published
photo-z / size-outlier entries; work/muse_photoz/HANDOFF.md and RULES.md (held-out test:
bias +0.033, NMAD 0.086, correlation 0.50, regression slope 0.24, D_out=0.923 from train only;
sample range z_phot 0.067-0.463); work/muse_sizeoutliers/HANDOFF.md and RULES.md (primary size
r50_f158, per-magnitude-bin locus medians/MAD, pixel growth/moments method in its section 8,
copied read-only into code/muse_galsizesz/ for this search); the SCHEMAS (column names) and row
counts of the photo-z tables named in section 2 only. No r50-vs-z value, trend, or candidate
was looked at before this file was frozen.
Own folders only: code/muse_galsizesz/, work/muse_galsizesz/, skydex/muse_galsizesz/.
No git/PRs/submissions; no outside queries (the DESI subset is already in the photo-z tables,
read-only).

## 1. Target, scope, boundaries (frozen)

Target: the APPARENT size (r50_f158, arcsec) of PFAC galaxies as a function of wave-3
photo-z and F158 magnitude, measured as per-bin medians with scatter and errors, inside the
VALIDATED redshift range only (z_phot in [0.05, 0.50], i.e. the DESI training range
z~0.06-0.49). This is a measurement entry about apparent-size relations in a
magnitude-limited, surface-brightness-selected sample. NO physical size, NO angular-diameter
conversion, and NO statement about true size evolution beyond the stated selection and
photo-z limits is claimed anywhere in the deliverables. Even inside the range, z_phot is a
weak prior (inherited slope 0.24, NMAD 0.086); section 6 quantifies how that propagates.

Boundaries:
- vs muse_sizeoutliers (wave 4, PR 925): that search took field size-magnitude LOCUS
  RESIDUAL extremes (both tails, no redshift). This search has no outlier/residual selection;
  it measures the central relation (median r50 per z x mag bin) and uses the sizeoutliers
  r50_f158 definition and per-magnitude-bin median/MAD locus method read-only.
- vs muse_photoz (wave 3, PR 756): that search fitted and validated the estimator. This
  search does NOT refit, retune, or revalidate it; it consumes its frozen outputs
  (z_phot, d1, is_outlier, ncol, single_visit) and inherits its limits verbatim.
- No z>0.5 extrapolation, no individual candidate claim, no new-object claim.

## 2. Inputs (read-only, already on disk)

- work/muse_photoz/sample_photoz.parquet (54,088 rows): PFAC master linked sources passing
  the photo-z sample cuts (m_f158 17-24, S/N_f158>=8, >=4 of 5 filters at S/N>=5,
  ext_f158>=0.5, ncol>=2), with z_phot, d1/d10, is_outlier, far_sparse, ncol, single_visit,
  ncov_f158, r50_f158, m_f158, ext_f158, sn_f158, cell, x, y, ra, dec.
- work/muse_photoz/validation_train_photoz.csv and validation_test_photoz.csv (61 rows each):
  DESI galaxies with z_spec, z_phot, r50_f158, m_f158 (split by alternating targetid; test
  never fitted -- inherited, not redone here).
- work/muse_photoz/fit_summary.json (D_out=0.9227792071881127, train scales) and metrics.csv.
- Size/pixel reference (read-only): work/muse_sizeoutliers/RULES.md sections 3-4 and 8;
  code/muse_sizeoutliers/l3io.py copied unchanged to code/muse_galsizesz/l3io.py.
- Same-cell star positions for pixel controls: work/highz/master/1084_{0..3}.parquet
  (ext_f158<0.10 stars), read-only, as in muse_sizeoutliers section 8.

## 3. Sample tiers (frozen; "photo-z tiers")

All tiers require finite r50_f158>0 and finite z_phot, and 19.0<=m_f158<=24.0 and
0.05<=z_phot<=0.50 (the validated range; objects outside are counted and excluded, never
extrapolated).
- TIER P (primary relations): sample_photoz rows with ncol>=3, is_outlier==False,
  far_sparse==False. (ext>=0.5, S/N>=8 and >=4-filter cuts are already imposed by the
  photo-z sample; they are re-asserted from the columns where present and the attrition
  counted.)
- TIER CLEAN (sensitivity): Tier P plus single_visit==False (multi-visit F158 sources,
  the sizeoutliers repeated-detection spirit).
- TIER ALL (sensitivity): every sample_photoz row in the z/mag/r50 ranges above, regardless
  of outlier flag, ncol, or single-visit status.
- TIER OUT (reported separately, never in Tier P medians): is_outlier==True rows in range.
- TIERS V-ZSPEC / V-ZPHOT: the 61+61 DESI validation rows, binned once by z_spec and once
  by z_phot (control split, section 6). Train and test handled separately throughout.

## 4. Size and magnitude definitions (frozen)

- PRIMARY size: r50_f158 (arcsec), exactly as in muse_sizeoutliers RULES section 3: the
  inverse-variance weighted mean of the per-detection L4 flux-fraction-50 radius over visit
  coadds. No other size column is used for the relations. Diagnostic only: q and
  second-filter r50 are NOT used here (recorded in the pixel stage from stamps instead).
- Magnitude: m_f158 (aper02 AB, from the photo-z table; uncorrected for aperture encircled
  energy, as in both parent searches).

## 5. Bins and statistic (frozen)

Bins (applied to Tier P for the headline tables; Tiers CLEAN/ALL/OUT reported in the same
bins as sensitivities):
- z_phot edges: [0.05, 0.15, 0.25, 0.35, 0.50] (4 bins; 0.25 is also the inherited
  validation split).
- m_f158 edges: [19, 20, 21, 22, 23, 24] (5 bins) -> 20 z x mag cells.
- Low-n rule (frozen algorithm, applied before looking at any cell median): a cell with
  n<100 is merged with the next fainter magnitude cell in the same z row (the faintest
  merges with the brighter neighbour); repeat until every reported cell has n>=100 or one
  cell remains in the row. Merged cells are labelled with their full mag range; counts are
  never hidden. Cells still n<100 after merging are flagged LOW-N and excluded from the
  slope fits of section 5b but still tabulated.

Statistic per cell (frozen): n; median r50; median log10(r50); scatter = 1.4826*MAD of
log10(r50) (dex); 16th/84th percentiles of r50; bootstrap standard error of the median r50
and of median log10(r50) from 1000 resamples (numpy RandomState seed 20261213, resampling
sources within the cell). The median is the headline statistic ( robust to the heavy size
tail documented by muse_sizeoutliers); means are not used.

5b. Relation summaries (frozen):
- Per magnitude row: weighted linear fit of cell median log10(r50) vs the cell's median
  z_phot, weights 1/(bootstrap SE of median log10 r50)^2; report slope (dex per unit z),
  formal error, and chi2/dof. Cells flagged LOW-N excluded.
- Mag-controlled per-source slope (secondary): linear fit log10(r50) = a_magbin + b*z_phot
  on Tier P sources (mag-bin fixed effects), ordinary least squares; report b and its
  standard error. Labelled secondary because the per-source distribution is heavy-tailed.
- Per-z-row analogue: median log10(r50) vs median m_f158 slope per z bin (same weighting).

## 6. Controls and photo-z error propagation (frozen)

- C1 (permuted z): permute z_phot among Tier P sources WITHIN each magnitude bin
  (RandomState 20261213, 200 permutations); recompute the mag-controlled slope and the
  per-mag-row slopes. Report the control mean/sd against the real values. Expected: ~0.
- C2 (permuted size): permute r50_f158 within each magnitude bin (same seed/protocol);
  recompute the same slopes. Expected: ~0. (Preserves the size-magnitude relation, breaks
  any size-z relation.)
- C3 (train/test split, the estimator-driven-trend control): on the 61 test and 61 train
  DESI rows separately, tabulate median r50 in 2x2 bins (z<0.25 / z>=0.25) x (m_f158<=21 /
  >21) using (a) z_spec bins and (b) z_phot bins. Also recompute on the test set the
  photo-z regression slope beta = slope(z_phot ~ z_spec), the calibration slope
  A = slope(z_spec ~ z_phot), NMAD and bias (definitions as in muse_photoz RULES), and the
  4x4 bin-migration matrix z_spec-bin vs z_phot-bin (section 5 z edges). Small-n cells are
  flagged, never hidden.
- C4 (tier splits): headline slopes recomputed for Tier CLEAN, Tier ALL, Tier OUT, and for
  Tier P split by single_visit and by ncol (3 vs 4). Differences are reported, not tuned away.
- C5 (bin-edge sensitivity): recompute Tier P headline slopes excluding sources within
  +/-0.02 in z_phot of any interior z edge (0.15, 0.25, 0.35) and, separately, within
  +/-0.05 mag of any interior mag edge. Report both.
- Regression-to-mean propagation (frozen method, reported as a LIMIT, not a correction):
  with A from C3, the illustrative de-attenuated slope is b_deatt = b_obs / A with error
  sigma_b/|A| (plus the A uncertainty stated), computed for the mag-controlled slope only.
  Because A comes from 61 bright DESI galaxies and the field sample is fainter and broader,
  b_deatt is labelled illustrative everywhere and is NOT the headline claim. The 4x4
  migration matrix from C3 is the primary quantitative statement of bin mixing: a cell
  median by z_phot is a mixture of true-z cells in the proportions of its row.

## 7. Completeness / selection caveats (frozen text, to be carried into the entry)

- Magnitude-limited: aper02 m_f158 in [19,24] (photo-z sample [17,24] trimmed as above);
  the 19.0 bright cut follows muse_sizeoutliers (saturated/very-bright-star size corruption).
- Surface-brightness selection (stated plainly): the parent sample requires ext_f158>=0.5,
  S/N_f158>=8 and >=4 filters at S/N>=5 (F087 is shallow: S/N>=5 for only 62/151 inventoried
  DESI matches). Diffuse low-surface-brightness galaxies are therefore under-represented,
  increasingly so at faint magnitudes and (for a fixed physical size) at higher z; a falling
  median apparent size with z in this sample can be produced by selection alone. No
  completeness correction is applied or possible from these tables; cell n and the faint-end
  n fall-off are reported so the selection is visible.
- PSF floor: point sources sit at r50~0.13 arcsec (muse_sizeoutliers star locus); cells whose
  median approaches the floor are measurement-limited, not galaxy-limited.
- Photo-z range is bounded by training neighbours (full-sample z_phot 0.067-0.463); nothing
  is claimed at z>0.5 or below 0.05.
- Apparent sizes only: no distance, no physical radius, no evolution interpretation beyond
  "median apparent r50 in this selected sample, in these z_phot bins".

## 8. Pixel spot-check plan (frozen; bin-edge artefacts and r50 verification)

Subset (selected by script from Tier P BEFORE any stamp is fetched):
- For each of the 20 (pre-merge) z x mag cells with n>=20: (a) the source closest to the
  cell centre (median z_phot, median m_f158 of the cell); (b) the source closest to an
  interior z edge of its cell (min |z_phot - edge| over edges 0.15/0.25/0.35 that bound the
  cell, tie-break brighter m_f158). At most 40 targets, deduplicated by sid; fewer if cells
  are empty/small (recorded).
Method (copied read-only from muse_sizeoutliers RULES section 8 / 02_pixels.py, including
Amendment A2's +-30 px moments box): range-read the F158 L3 visit coadd of each target's
cell via code/muse_galsizesz/l3io.py (no whole files retained; arrays held only during the
measurement and deleted after); aperture fluxes at r=0.2/0.4/1.0/2.0 arcsec with 4-6 arcsec
annulus sky; growth g=f(0.4)/f(0.2); second moments in a +-1.65 arcsec (+-30 px) box;
same measurements for >=5 same-cell stars (ext_f158<0.10, S/N>=20, 19<=m<=24, from the
read-only 1084 master) giving per-cell star medians. Pixel r50: radius at which the
cumulative aperture growth curve (radii 0.055..2.0 arcsec in 1-px steps on the sky-subtracted
stamp) reaches half of f(2.0 arcsec), by linear interpolation.
Verdict (frozen labels): PASS-VERIFY iff centroid offset <=10 px, f(0.2)>0 finite, pixel
r50 finite, and 0.5 <= pixel_r50/catalogue_r50_f158 <= 2.0, and growth exceeds the same-cell
star median growth (resolved, not a star reselected). Otherwise FAIL with the named reason
(offset / no flux / r50-ratio / unresolved-or-star). A contact-sheet montage of all stamps
is inspected visually by the agent; a visual artefact (spike/edge/blend centred on target)
overrides a quantitative pass and is recorded. Individual stamp PNGs are deleted after the
montage is built; only the montage (and its entry copy) is retained. Raw arrays are never
retained. Latent-image test: Tier P sources are multi-visit linked catalogue sources and
the pixel subset is not claimed from a single exposure, so the predecessor-exposure test is
not applicable to any claim here; per-target single_visit/ncov are recorded (stated in the
entry, as in both parent searches).

## 9. Skydex draft rule (frozen)

Draft in skydex/muse_galsizesz/ (measurement/limits entry), staged by a script in that
folder that: uses the grep-before-any-sed leftover-path test written as
`if grep ...; then exit 1; fi` (no sed before the first grep), proves it with a planted bad
file in a scratch dry-run (must exit 1), dry-runs into a scratch copy of the findings tree,
runs the offline validator (skydex_repo/scripts/check_finding.py --offline) on the staged
entry, and FAILS if staged files exceed 95 files or 4 MB total, any file exceeds 500 KB,
any image exceeds 150 KB, or short_description exceeds 120 characters. Credit wording:
discoverer '@pmcao, Anna Cao, Alex Cao'; found_by '@pmcao, Anna Cao and Alex Cao, with
Muse Ember 1.1 (AI agent)'; measured_by '@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products'. The claim is scoped to
apparent-size relations inside the validated z range with the section 7 caveats; no physical
evolution claim, no z>0.5 statement. Novelty: Skydex index match for program 1084 checked
before drafting (recorded in HANDOFF); this entry is distinct from PR 756 (estimator) and
PR 925 (size outliers) as stated in section 1.

## 10. Execution discipline (frozen)

1 computing worker maximum. Every launch gated: read 1-min load, launch only if <35
(wave-7 brief; also never at >=35); nice -n 19 ionice -c3; thread env vars =1 at the top of
every script before numpy/scipy import. Scripts: code/muse_galsizesz/01_relations.py
(tiers, bins, medians, bootstraps, slopes, controls C1-C5, migration matrix), 02_pixels.py
(section 8), 03_figs_draft.py (figures, entry text numbers), 04_stage.py or shell staging in
skydex/muse_galsizesz/. run_all.sh lists commands in order. Outputs in work/muse_galsizesz/.
HANDOFF.md kept current (dated entries). Amendments: any change after freezing is a dated
amendment below stating what had been seen when it was made.

## Amendments
### A1 — 2026-12-13 (after first pixel run; coverage-key correction, no cut/verdict change)
Seen: with the first-listed keys.tsv F158 coadd per cell (the muse_sizeoutliers key
method), 28/34 targets PASS-VERIFY (pixel/catalogue r50 ratio mean 1.00, sd 0.09) but
5 targets have all-NaN stamps (f02 exactly 0.0, blank montage panels) and 1 fails on
offset/ratio. The blank stamps are a coadd-coverage mismatch (that visit's coadd does
not cover the source position), not evidence about the source: 3 of the 5 blank targets
are multi-visit sources (ncov_f158 = 6, 23, 32). Fix, using the muse_photoz pixel
method (03_pixel.py l3key): for the 6 quantitative failures only, retry with the F158
L3 coadd of the source's cell whose meta mean time is nearest the source's t0_f158
(work/highz/cat/1084/meta_*.csv, read-only), applying the identical frozen measurements
and verdict criteria. First-run verdicts are preserved in pixel_results.csv;
retry verdicts go to pixel_retry.csv and supersede only where the retry stamp has
coverage. No pass criterion is changed.
