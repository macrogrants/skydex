# muse_faintcounts — frozen rules

Date frozen (v1): 2026-12-12 (UTC, kurn clock). Written BEFORE any galaxy
counts, magnitude histograms, or corrected densities were computed for this
entry. Bright-sample morphology calibration (02_bright_diag.py, magnitudes
where S/N is high) is used only to set the numeric star/galaxy thresholds in
Amendment A1 below; Amendment A1 is also dated and precedes all counts.

## Scope / fields (frozen)
- Primary fields: program 1049 COSMOS, program 1062 Euclid Deep Field South
  (EDFS), program 1084 PFAC deep field. These are the deep-field L3
  sky-cell L4 catalogues cached read-only in work/highz/cat/<prog>/.
- Primary (reference) band: F158 (present in all three fields). Counts are
  F158 counts. Other bands (F062/F087/F106/F129/F184) are used only for
  colours/templates and for a secondary F106 or F062 colour diagnostic where
  available; no multi-band count is claimed as primary.
- This is a measurement/limits entry. No novelty is claimed for individual
  objects.

## Catalogue construction (frozen)
- Pool all sky-cell parquet rows per program (all visits/filters in the
  cached L3-cell L4 catalogues). Per filter, cluster detections within
  0.5 arcsec grid cells (scheme of code/muse_clusters/01_build_catalog.py),
  median fluxes/errors/morphology per cluster. Match other filters to the
  F158 cluster list within 0.6 arcsec. Position = F158 median ra/dec.
- Morphology per source is the F158 median over its F158 detections:
  is_extended fraction (ext158), fwhm158, fluxfrac_radius_50 (r50158),
  sharpness158, kron/psf flux ratio, semimajor158.

## Magnitude definition (frozen)
- Primary magnitude m158 = AB from kron_flux: AB = 31.4 - 2.5*log10(flux_nJy).
  If kron_flux <= 0/non-finite, kron fallback is aper08_flux (same AB
  formula); the fallback is recorded by construction in 01_build.py
  (fl158/fl158_e). psf_flux and aper08 magnitudes are diagnostics only
  (psf flux underestimates extended galaxies; aper08 misses extended light).
- Sample quality cut (frozen): fl158 > 0, sn158 = fl158/fl158_e >= 5,
  17.0 <= m158 <= 27.5, median psf_flags (pf158) == 0 where available.
  image_flags (incl. OTHER_BAD_PIXEL) are NOT a rejection (project lesson);
  their effect is noted as a caveat, not cut on.
- Magnitude bins (frozen): 0.5 mag bins from 20.0 to 27.0 (edges 20.0, 20.5,
  ..., 27.0). Bins outside the reliable range (below) are reported as
  raw-only or dropped with reason, not corrected-claimed.

## Star/galaxy separation (frozen principle; numbers in A1)
- Galaxy sample = sources passing the quality cut AND a morphology cut on
  F158 extendedness indicators (r50158, fwhm158, kron/psf ratio, and/or
  ext158), calibrated on the bright sample (S/N>=20, m158<23.5) stellar
  locus (ext158<0.5) versus extended bright sources (ext158>=0.5) in
  Amendment A1, which is written after 02_bright_diag.py but before any
  counts. No colour cut is applied to the primary galaxy sample (colours
  are used only for injection templates), so the counts are not
  colour-selected.
- Star contamination: measured two ways and reported per bin — (a) fraction
  of the galaxy-selected sample with ext158<0.5, and (b) catalogue-level
  injection of bright-star templates dimmed to each bin magnitude (below):
  the fraction of dimmed stars passing the galaxy cut. Corrected counts
  subtract the estimated stellar contamination (b, scaled by the raw
  star-template population is NOT assumed; instead contamination fraction
  per bin = injected-star pass rate x (raw non-galaxy/projected stellar
  surface density) — see completeness model; if that scaling is unstable,
  counts are reported both with and without subtraction and the difference
  is carried as a systematic).
- Reliability limit (frozen rule): a bin is "reliable for galaxy counts"
  only if (i) galaxy completeness from injections >= 0.30, AND (ii) the
  injected-star pass rate <= 0.20 of the galaxy pass rate at that magnitude
  in the same field (i.e. separation still discriminates), AND (iii) raw
  galaxy-sample N >= 20 in that field/bin. Bins failing any condition are
  shown raw-only/greyed and excluded from headline corrected counts. The
  faintest reliable bin per field is reported as the cut.

## Completeness model (frozen): catalogue-level only
- Method chosen: catalogue-level injections ONLY. Pixel-level injections
  into L3 coadds with re-detection are NOT done (no detection pipeline run
  here; stated as a limitation). Completeness therefore measures recovery
  through the catalogue-level cuts (S/N, magnitude, morphology) given
  measured catalogue noise/scatter, not pixel detection/deblending.
- Templates: bright galaxies per field (quality sample, S/N>=20,
  20<=m158<=23.5, ext158>=0.5 and passing the A1 galaxy cut) and bright
  stars (ext158<0.5, S/N>=20, same mag range) separate. For each trial:
  random template (its colours to other filters, its psf/kron ratio, its
  r50/fwhm), assigned true m158 on a grid (bin centres 20.25..26.75 step
  0.5, plus the same bins used for counts). Fluxes scaled to the true mag;
  errors sampled from real sources in the same field/filter with observed
  mag within +-1.0 mag of the true mag (widened if <50 donors); observed
  flux = true + Normal(0, sampled err). Morphology scatter: fwhm and
  log(r50) perturbed with Gaussian scatter sigma = k/SN_obs, with k fitted
  from the bright stellar locus in 02_bright_diag.py and frozen in A1
  (k_fwhm, k_logr50 per pooled fields). kron/psf ratio perturbed likewise
  from its template ratio with scatter estimated in A1. ext158 for
  synthetics: drawn as Bernoulli with probability = template ext158
  degraded by the fitted scatter is NOT modelled; ext158 is diagnostic
  only for synthetics (primary cut uses continuous morphology), and this
  limitation is stated.
- Recovery: synthetic galaxy is recovered if observed sn158>=5, observed
  mag in range, and observed morphology passes the A1 galaxy cut.
  Completeness C(field, mag) = recovered/injected (galaxy templates).
  Star pass rate S(field, mag) likewise with star templates.
  N per (field, mag bin): >=2000 galaxy trials and >=2000 star trials
  (binomial error sqrt(C(1-C)/N) reported).
- Also report recovery vs template size (r50 terciles of bright templates)
  per field at representative magnitudes, as a diagnostic table.

## Counts, errors, areas (frozen)
- Area per field: F158 area (deg2) from the coverage-proxy method of
  code/highz/14_area.py (family-L sky cells, 24x24 grid per tile,
  overlap-weighted). Existing read-only tables work/highz/sel/area_1062.csv
  and area_1084.csv (f158 rows) are reused for 1062/1084; the same method
  (08_area.py, F158 only) is run for 1049 and recomputed for 1062/1084 as a
  cross-check if time/load permits. Area uncertainty is not in the
  Poisson budget; method stated.
- Corrected surface density per bin: N_corr = (N_gal_raw - N_star_est) /
  (C * Area), per deg2 per 0.5-mag bin. Errors: Poisson sqrt(N_raw)/
  (C*Area), completeness binomial propagated, contamination systematic =
  |with - without subtraction|. Total error = quadrature of Poisson +
  completeness; contamination systematic quoted separately.
- Field-to-field comparison and cosmic-variance caveat: fields are single
  pointings (0.4-2 deg2); no cosmic-variance correction is applied and
  field differences at the tens-of-percent level are NOT interpreted as
  evolution. Literature comparison: published galaxy counts (per deg2 per
  mag) in comparable near-IR bands (e.g. HST/UKIDSS/Video-era F125W/F160W,
  F158 is close to but not identical to F160W) are compared qualitatively
  in OVERLAY ONLY with stated filter/aperture caveats; no fit/rescaling
  claim is made from the literature curves digitised from memory/paper
  values. If no exact literature table is in hand locally, the comparison
  is restricted to order-of-magnitude published values cited by name with
  passband caveat, and flagged "not a precision comparison".

## Skydex / novelty (frozen)
- Check work/skydex_index/findings.csv (existing index, read-only) for
  prior faint-counts / number-counts entries before staging. Measurement
  entry only; no candidate claim.

## Draft limits (frozen)
- Credit: Muse Ember 1.1 ONLY (per task brief for this wave; this overrides
  the older three-person credit line in AGENTS_COMMON for this entry).
  Wait — see Amendment A1 note: final credit wording follows the task
  brief ("Credit Muse Ember 1.1 ONLY") and the staged entry states that.
- Stage at most 95 files, <4 MB total, <=500 KB per file, <=150 KB per
  cutout (figures are plots/webp<150KB), planted-bad-file proof for the
  leftover-path test, offline validator code/skydex_repo/scripts/
  check_finding.py run on the staged entry. No publishing/PR.

## Amendments
- A1 (to be added after 02_bright_diag.py, before any counts are computed):
  numeric galaxy-cut thresholds, scatter constants k, reliability outcome
  per field if the frozen rules force a cut.

## Amendment A0 (2026-12-12, before any counts/diag)
Catalogue construction amended: after 01_build.py, apply greedy dedup
within 1.5 arcsec, brightest (smallest m158) first (01b_dedup.py, same
scheme as code/muse_clusters/01b_dedup.py). Reason (observed from build
logs only, no counts): the 0.5 arcsec grid clustering can split one source
across a grid boundary into two fragments with similar median flux, which
would double-count. Genuine pairs closer than 1.5 arcsec are merged by
this dedup; stated as a caveat. All downstream steps read
cat/sources_dedup_PROG.parquet.
Credit clarification: Muse Ember 1.1 ONLY in the task brief means the
sole AI agent; the entry credit block follows AGENTS_COMMON / prior muse
format (human discoverers plus Muse Ember 1.1 as the AI agent).

## Amendment A1 (2026-12-12, after bright calibration, BEFORE any counts)
Bright diagnostic (02_bright_diag.py; calibration only, no galaxy counts
computed): in the 22-23.5 mag bin, ext158<0.5 (point-like) sources have
median fwhm 0.145-0.153 arcsec and r50 p90 0.105-0.140 arcsec, while
ext158>=0.5 sources have fwhm p10 0.285-0.417 and r50 p10 0.214-0.252;
kron/psf medians are 1.0-1.7 (point-like) vs 3.7-7.6 (extended) in that
bin. Very bright (S/N>200) point-like sources show inflated fwhm
(~0.5 arcsec, saturation), so injection templates are restricted to
20 <= S/N < 120.
Frozen galaxy cut (thresholds.json): r50158 >= 0.15, fwhm158 >= 0.22,
kron_psf_ratio >= 1.25 (all three required). Frozen scatter model for
injections: sigma_fwhm = 1.5/SN_obs arcsec, sigma_log(r50) = 4.0/SN_obs;
kron/psf scatter is driven by resampled psf/kron flux errors (k_kp=3.0
recorded, not used as a separate Gaussian). Seed 20261212.
Skydex index check (2026-12-12, read-only work/skydex_index, commit
1c822697b48f, 639 findings): grep for faint-counts/number-counts/galaxy
counts returns no prior entry; this remains a measurement entry.
Reliability rule from v1 stands (C>=0.30, star pass <=0.20, N_gal>=20);
the faintest reliable bin per field is an outcome, not chosen in advance.

## Amendment A2 (2026-12-12, AFTER counts - reporting note only, no rule change)
Counts computed with A1 frozen. Outcomes: reliable ranges COSMOS
20.0-25.0 (last bin C=0.3025, marginal; corrected density falls there,
so the entry flags it marginal/lower-bound), EDFS 20.0-26.5, PFAC
20.0-27.0. Unreliable bins with non-positive corrected densities
(COSMOS >25.0, EDFS 26.5-27.0) are tabulated but excluded from the
log-scale figure and from all headline statements. No thresholds,
bins, or reliability criteria were changed after seeing counts.
