# muse_depthmaps RULES — frozen v1 2026-12-12 (kurn UTC), BEFORE any depth map
No astrophysical claims. Measurement of catalogue noise/depth only.
Amendments must be dated below. A calibration diagnostic (01, pooled
error-vs-flux curves only, no per-cell maps) may intervene between v1 and A1;
no per-cell depth table or map is computed before A1 is written.

## Novelty check (done first, 2026-12-12, targeted reads)
- muse_faintcounts (PR862): field-AVERAGED F158 galaxy counts vs magnitude
  with catalogue-level completeness per field (reliable to F158 25.0/26.5/
  27.0 for 1049/1062/1084). No spatial axis inside a field.
- muse_coverage (PR893): release-wide FILE counts per program/filter/cell
  from the key listing. File presence is not depth.
- muse_crowding (PR898): LMC 1018 completeness vs local source density
  (density quintiles), not deep-field sky position.
- This task: SPATIAL per-sky-cell depth maps per field/filter, uniformity
  statistics, worst cells. Not a duplicate of any of the three.
Verdict: proceed. If a true per-cell depth-map duplicate is found, stop.

## Exact scope (from the PR893 coverage inventory, work/muse_coverage)
Cached L4 sky-cell catalogues: work/highz/cat/<prog>/<cell>.parquet
(read-only reuse; 398 + 351 + 940 cell files). Distinct (cell,filter)
in the release inventory and the scope of the depth table:
- 1049 COSMOS: F062 398, F158 398  (796 cell-filters, 398 cells)
- 1062 EDFS:   F062/F087/F106/F129/F158/F184, 351 each (2106, 351 cells)
- 1084 PFAC:   F087 222, F106 463, F129 486, F158 918, F184 522
  (2611, 940 cells; PRISM has 0 L3 cell-filters, excluded)
Total 5513 cell-filters. Inventory reconciliation (01 script): every
scope row must be matched against catalogue presence; missing or extra
cell-filters are reported, never silently dropped or invented.
Filters are lower-case in the catalogues, upper-case in the table.

## Primary depth estimator (frozen choice, v1)
PRIMARY, point-source: per (program, cell, filter) from psf_flux errors.
Rationale in advance: psf_flux_err is the catalogue noise estimate for a
point source in that cell coadd; using it needs no pixel downloads for
5513 cell-filters, uses the same products faintcounts used, and its
spatial variation is exactly the coadd overlap/background variation a
depth map must show. L3 pixel background is the CROSS-CHECK only (sampled
cells, below), never the primary table.
Per (cell, filter, visit) group (visit = catalogue `visit` column):
rows with finite psf_flux>0 and finite psf_flux_err>0.
  sigma0_visit = median(psf_flux_err) over rows with 5 <= SNRpsf < 10,
                 SNRpsf = psf_flux/psf_flux_err.
  mag5_visit   = 31.4 - 2.5*log10(5*sigma0_visit)   [AB, nJy]
Visit group valid only if >=30 such rows; otherwise mag5_visit is NaN
(flagged, group still counted).
Per (cell, filter) PRIMARY depth = median over valid visits of
mag5_visit, with nvisit_valid, nvisit_total, visit IQR recorded.
Also recorded per cell-filter (diagnostics, not headline): pooled-rows
mag5 (same SNR 5-10 recipe over all visits pooled), faintest-quartile
sigma0 visit-median mag5 (alternative recipe), median ra/dec of rows,
row counts. Kron depth (same recipe on kron_flux/kron_flux_err,
SNRk 5-10) is a secondary column set only.
Calibration diagnostic (01) before A1: pooled per program-filter binned
median psf_flux_err vs psf magnitude, and the fitted err^2 = s0^2+(aF)^2
floor s0, to check the SNR 5-10 recipe sits on the faint plateau. If the
plateau check fails for a field/filter, A1 (dated, before maps) states
the consequence; the recipe is not silently changed after maps exist.
No image_flags cut (OTHER_BAD_PIXEL lesson). psf_flags not cut either:
depth is a noise statement, flags recorded only via row counts if used.

## Uniformity statistics (frozen definitions)
Per field/filter over cell-filters with valid primary depth:
n_valid/n_scope, median mag5, IQR (p75-p25), p10, p90, min, max,
fraction within 0.25 and within 0.5 mag of the median, shallowest 5 and
deepest 5 cells (named), and median mag5 split by nvisit_valid
(1, 2-3, >=4 visits; other splits only if a class is empty, dated in A1+).
Worst cell = shallowest valid mag5. All statistics are recomputed by an
independent second pass (04) and must match exactly or both are shown.

## Cross-check vs faintcounts (frozen plan, F158 only)
From work/muse_faintcounts/results/counts.csv (read-only): C_gal per
0.5-mag bin per field. Interpolate (linear in mag) the magnitudes where
C_gal = 0.5 and 0.3. Compare with the median and p10/p90 of per-cell
point-source mag5 (F158). Also table, at each faintcounts bin centre,
the fraction of cells with mag5 >= bin centre beside C_gal.
Expected non-equality, stated in advance: faintcounts C_gal is for
extended-galaxy morphology cuts on kron magnitudes, this mag5 is a
point-source (psf) 5-sigma noise depth. Agreement is judged on ordering
and approximate scale (within ~0.5 mag), not identity; any larger gap is
reported as measured, with the definitional difference as the stated
candidate cause, not tuned away.

## L3 sampled cross-check (frozen selection rule, cross-check only)
After the primary table exists, per field (F158 only): shallowest cell,
cell closest to the median mag5, deepest cell. For each, the first
sorted visit present for that cell-filter in the catalogue; the L3
coadd key is verified present in data/index/keys.tsv before download.
ONE worker, gated (below), download, measure robust pixel noise
(MAD-based sigma of the science array and median sqrt(variance) if a
variance array exists), delete the frame, record both. Compare with
that visit catalogue sigma0 by ratio/rank only; no AB magnitude is
derived from pixels unless units/exposure metadata validate, and then
only in a dated amendment. Failure to download/parse is reported as
not checked for that cell, never replaced by another cell ad hoc.

## Figures (frozen plan)
One multi-panel figure: one panel per field, one sub-panel per filter
present, scatter of cell median ra/dec coloured by mag5 (shared colour
scale per field stated in caption), plus a uniformity panel (mag5
histograms or median+IQR strips per field/filter). Non-empty check:
assert plotted point counts equal table counts and print data ranges;
a blank/empty figure is a failure to fix, not to stage.

## Machine / staging (frozen)
1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR=1 set in os.environ
before numpy/pandas import in every script. Load gate: check 1-min load
before every launch/download-parse; start only while <27, nothing at >=32.
Downloads (L3 cross-check only) count under the gate; frames deleted after
use. Own folders only: code/muse_depthmaps, work/muse_depthmaps,
skydex/muse_depthmaps. No git/PR/publishing/external requests.
Draft entry: house credit (discoverer "@pmcao, Anna Cao, Alex Cao";
found_by/measured_by with Muse Ember 1.1 (AI agent) on the public
products, coverage-entry wording). Staging: <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/figure; leftover-path test written as
`if grep ...; then exit 1; fi` (grep-before-sed) proven by a planted-bad
dry run; offline validator (check_finding.py --offline) on a scratch
staging, exit recorded. HANDOFF.md kept current in work/muse_depthmaps.

## Amendments
(none at v1 freeze)

## Amendment A1 (2026-12-12, after calibration diagnostic 01, BEFORE any per-cell map)
Calibration (01_calibration.py; pooled curves only, no cell depths):
median psf_flux_err falls monotonically from bright to faint and reaches
a plateau in the faintest well-populated bins in every field/filter
(work/muse_depthmaps/calib_bins.csv, calib_summary.txt). Pooled
SNR 5-10 mag5 vs faintest >=10000-row bin mag5: 1062 diffs -0.01..-0.13 mag;
1049 diffs -0.43/-0.46; 1084 diffs -0.37..-1.43. The 1084 pooled gap is
expected from mixing many visits of different depth in the pool (the
faintest bins are dominated by the deepest visits); it is precisely why
the v1 primary is computed PER VISIT and then medianed over visits,
not pooled. Within a visit the SNR 5-10 median error sits on that
visit faint plateau by construction; any residual source-Poisson lift
of err at SNR 5-10 is common to all cells under the same recipe and is
stated as an operational-definition caveat (expected <=~0.3 mag shallow).
Pooled err^2 = s0^2+(aF)^2 and err^2 = s0^2+bF fits on binned medians
give unstable/near-zero intercepts when visits are mixed (calib_fit.csv
for the first form); neither pooled fit is used for any cell depth.
Decision: v1 primary recipe stands unchanged (per-visit SNR 5-10 median
psf err -> mag5, median over visits). Secondary recipes as in v1
(pooled-rows, per-visit faintest-quartile, kron) are reported columns.
No per-cell depth, map, or uniformity statistic had been computed when
this amendment was written.

## Amendment A2 (2026-12-12, after uniformity stats, BEFORE figures/entry; no recipe change)
Post-stats robustness diagnostic (not a tuning step): primary minus
faintest-quartile mag5 differs by >0.5 mag in only 20 of 5241 scope cells
with both recipes (per field/filter <=6; >1 mag in 2 cells), median
difference -0.02..-0.19 mag (faintest-quartile deeper). One extreme
recipe failure: 1084 F158 cell 270p72x60y34, primary 22.91 vs
faintest-quartile 26.15 (nv=1, 93 SNR 5-10 rows, which are a high-error
bright subset in that visit catalogue; its error-vs-flux bins show the
faint plateau near 21-46 nJy, not 497 nJy). Decision: primary recipe is
NOT changed after seeing this; the cell stays in all statistics, is
flagged as a recipe-failure outlier wherever worst cells are listed,
and median/IQR (robust to it at n=900) are the headline. The L3 sampled
cross-check selection rule (shallowest per field) will therefore pick
this cell for 1084; that is retained as a useful falsification check of
the recipe, not replaced ad hoc. Also noted: 1084 F106 is strongly
non-uniform (IQR 1.11 mag; nv>=4 median 25.90 vs nv1 27.07) — reported
as measured visit-composition structure, no cause asserted.

## Amendment A3 (2026-12-12, reporting corrections only; no recipe/data change)
Corrections to numbers stated in A2/entry draft, verified by recount:
cells with both primary and faintest-quartile recipes = 5,209 (not 5,241);
20 differ by >0.5 mag, 2 by >1 mag (unchanged). In the faintcounts
cross-check sentence, 1062 fractions are quoted at its faintest RELIABLE
bin 26.25 (C_gal 0.49, fraction of cells with mag5>=centre = 1.00), not
the unreliable 26.75 bin. A formatting colon in the L3 good-pixel column
of the draft entry is also fixed in the generator. No depth, statistic,
figure data, or selection changed.
