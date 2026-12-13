# muse_starcounts — frozen rules (wave 7)

Date frozen (v1): 2026-12-13 (UTC, kurn clock). Written BEFORE any star
counts were computed for this entry. At freeze time the only star-related
numbers seen were (a) the bright-sample morphology calibration already
published in work/muse_faintcounts/RULES.md Amendment A1 (read-only reuse,
below), and (b) catalogue schemas / file inventories. No star magnitude
histogram, colour histogram, density, ratio or fit for any field had been
computed. Amendments A1 (numeric thresholds from bright-only calibration)
and A2 (pixel bins, after counts, before stamps) may follow, dated, with
reasons; no threshold, bin edge, area or reliability definition may be
changed after seeing the counts it governs.

## Scope / fields (frozen)
- Measurement entry only; no individual novelty expected or claimed.
- Fields and primary band:
  - 1049 COSMOS (Galactic latitude b approx +42 deg): F158, filters
    present in the pooled catalogue F062 and F158 only.
  - 1062 EDFS: F158, filters F062/F087/F106/F129/F158/F184 present.
  - 1084 PFAC: F158, filters F087/F106/F129/F158/F184 present (no F062).
  - 1087 Kepler mega-tile: F146 only (28 s per exposure, 988 exposures
    in the per-exposure L4 reduced catalogues cached read-only in
    work/pm/kepler1087/roman/). No L3 sky-cell pooled catalogue exists
    for 1087 in the tree, and none is built here (see catalogue
    construction). F146 is not F158; cross-field statements involving
    1087 carry that band caveat explicitly.
- "Cover all fields with usable catalogues": all four fields above are
  in scope. A field is dropped only if its catalogue fails the build
  step, and then the failure is reported, not replaced by another field.

## Catalogue construction (frozen)
- 1049/1062/1084: reuse (read-only) the pooled, de-duplicated catalogues
  work/muse_faintcounts/cat/sources_dedup_<prog>.parquet (median fluxes /
  morphology per 0.5 arcsec cluster per filter, F158-referenced matching
  within 0.6 arcsec, then 1.5 arcsec brightest-first dedup; construction
  documented in work/muse_faintcounts/RULES.md and its 01_build.py /
  01b_dedup.py). This agent does not rebuild or edit them. Sources are
  therefore multi-visit median measurements in F158 fields.
- 1087: no pooling/de-dup. Counts are per-exposure: for each of the 988
  exposure catalogues, apply the quality + star cuts (below) to that
  exposure's rows. The field density estimator is coverage-weighted,
  dens = (sum over exposures of N_star_obs) / (sum over exposures of
  footprint area), i.e. a source seen in k overlapping exposures counts
  k times in numerator and its sky counts k times in denominator. This
  estimates the coverage-weighted mean surface density; it is NOT the
  same measurement type as the median-pooled F158 fields (single-exposure
  depth, no median) and is labelled as such everywhere. Median depth
  context from the pm search (read-only): S/N=5 at F146 AB 25.19 formal
  (work/pm/kepler1087/depth.txt). The per-exposure reduced columns
  available are ra_psf/dec_psf, psf_flux(+err), kron_flux (no error),
  aper02/04/08_flux, fwhm (pixels), sharpness, is_extended, psf_flags,
  det (code/pm/41_fetch_roman.py).

## Magnitude, quality, bands (frozen)
- F158 fields: primary magnitude m158 exactly as in muse_faintcounts
  (kron_flux AB = 31.4 - 2.5 log10(flux_nJy), aper08 fallback if
  kron <= 0; fl158/fl158_e/sn158 as built). Quality: sn158 >= 5,
  17.0 <= m158 <= 27.5, pf158 == 0. image_flags (incl. OTHER_BAD_PIXEL)
  are NOT a rejection (project lesson); effect noted as caveat.
- 1087: primary magnitude m146 = AB from psf_flux (the only flux with a
  published error in the reduced columns; kron has no error there).
  Quality: psf_flux/psf_flux_err >= 5, 17.0 <= m146 <= 27.5,
  psf_flags == 0, finite ra/dec.
- Magnitude bins (both): 0.5 mag edges 17.5 to 27.0. Bins outside the
  reliable range (below) are tabulated raw, not headline-corrected.
- Colour (secondary, F158 fields only): colour filter per field —
  1049 and 1062: F062 (c = m062 - m158 from kron mags, requiring
  finite kron062 > 0 and kron062/kron062_e >= 3); 1084: F106
  (c = m106 - m158, same requirements; F062 absent in 1084).
  1087: no second filter exists in the usable catalogue; colour bins
  are not applicable (single "no colour" row), stated not hidden.
  Colour bins: c < 0, 0-0.5, 0.5-1.0, 1.0-1.5, c >= 1.5, plus a separate
  "no colour measurement" row that is in the magnitude totals but in
  no colour bin.

## Star sample definition (frozen principle; 1087 number in A1)
- F158 fields, STAR sample: quality rows passing BOTH continuous
  point-like indicators r50158 < 0.15 arcsec AND fwhm158 < 0.22 arcsec
  (the complements of the first two frozen muse_faintcounts galaxy-cut
  thresholds, calibrated there on the bright stellar locus: in the
  22-23.5 bin point-like sources have median fwhm 0.145-0.153 and
  r50 p90 0.105-0.140, while extended sources have fwhm p10 0.285-0.417
  and r50 p10 0.214-0.252). kron/psf is deliberately NOT in the star
  cut: its bright-star median is 1.0-1.7, so a kp ceiling would reject
  about half of even bright stars for a noisy reason; it remains in the
  galaxy cut below. ext158 < 0.5 fraction is reported as a diagnostic
  of the star sample per bin, not used as a cut (its behaviour for
  dimmed synthetics is unmodelled; see injections).
- GALAXY sample (only for the contamination system): quality rows with
  r50158 >= 0.15 AND fwhm158 >= 0.22 AND kron_psf_ratio >= 1.25 (the
  frozen muse_faintcounts A1 galaxy cut, recomputed). STAR and GALAXY
  are disjoint by construction (r50/fwhm). A third "neither" class
  (large size but kp < 1.25, etc.) exists and is tabulated as a residual
  diagnostic (n_quality - n_star - n_gal) and enters no equation.
- 1087, STAR sample: quality rows with fwhm (pixels) < THR_1087, where
  THR_1087 is a single number frozen in Amendment A1 from a BRIGHT-only
  diagnostic (S/N >= 20, before any counts): the midpoint between the
  bright is_extended=False and is_extended=True fwhm distributions as
  defined in A1. GALAXY sample for the contamination system: quality
  rows with fwhm >= THR_1087 (exact complement; the two classes
  partition the quality sample in 1087). is_extended is diagnostic
  only in 1087 (same reason as ext158 above), and its agreement with
  the fwhm cut is reported.

## Areas (frozen; reuse documented, uncertainties stated)
- 1049 F158 0.7938 deg2 (recomputed coverage-proxy, 24x24 grid per
  family-L tile, overlap-weighted; work/muse_faintcounts/results/
  area_1049.csv, method of code/highz/14_area.py). F062 0.7941 deg2
  (08b recomputed). Unweighted tile total and other definitions in the
  faintcounts entry A3 note are carried as a systematic context:
  area definitions differ by up to ~20% (0.7938 coverage-proxy vs
  0.990 cell-union vs tile totals); headline densities use the
  coverage-proxy area and the alternative-area scale uncertainty is
  stated, not folded into Poisson errors.
- 1062 F158 0.7301 deg2 and per-filter areas F062 0.7303, F087 0.7305,
  F106 0.7301, F129 0.7300, F184 0.7306 deg2 (highz area table
  work/highz/sel/area_1062.csv, same method).
- 1084 F158 2.0688 deg2; F087 0.4038, F106 1.4897, F129 1.4718,
  F184 1.5014 deg2 (highz table work/highz/sel/area_1084.csv).
- 1087: denominator is the sum of per-exposure footprint areas computed
  in-script from work/pm/kepler1087/footprint_det.csv detector polygons
  (shoelace, cos(dec) scaling; provenance: pm plan from _wcs headers).
  Cross-check: union area at least once 145.5 deg2 and at least twice
  98.7 deg2 on a 1-arcmin grid (work/pm/kepler1087/plan.txt); the
  coverage-weighted denominator will be larger than the union by the
  mean multiplicity, and both numbers are reported. Adopted area
  uncertainty for 1087: 3% (polygon edges on a curved sky, grid
  cross-check), carried as a stated systematic, not in Poisson errors.
- No area is recomputed with a new method and none is changed after
  seeing counts.

## Completeness (frozen): catalogue-level injections ONLY
- Pixel-level injections with re-detection are NOT done (no detection
  pipeline run here); completeness measures recovery through the
  catalogue-level quality + morphology cuts given measured catalogue
  noise/scatter, exactly as in muse_faintcounts. Stated limitation.
- F158 fields: templates per field from the quality sample,
  20 <= S/N < 120 (S/N cap avoids saturated bright stars), 20 <= m158
  <= 23.5: STAR templates = ext158 < 0.5; GALAXY templates =
  ext158 >= 0.5 AND passing the galaxy cut. For each trial a template
  is dimmed/brightened to a true magnitude at a bin centre
  (17.75..26.75 step 0.5), fluxes scaled, errors resampled from real
  sources within +-1 mag in the same field, observed flux = true +
  Normal(0, sampled err); psf flux from the template kron/psf ratio
  plus resampled psf error (hence kp scatter); fwhm and log(r50)
  perturbed with sigma = k/SN_obs, k_fwhm = 1.5, k_logr50 = 4.0
  (frozen muse_faintcounts A1 scatter model, reused unchanged).
  ext158 of synthetics: not used in either cut, so its unmodelled
  dimming behaviour does not enter (diagnostic only).
  N = 2000 trials per kind per bin per field (binomial errors reported).
  Bright-bin trials (true mag < 20) scale templates up; stated.
- Per (field, bin) injections give four pass fractions:
  Css = P(STAR cut | star template), Lsg = P(GALAXY cut | star),
  Lgs = P(STAR cut | galaxy template), Cgg = P(GALAXY cut | galaxy),
  each including the quality cuts (S/N >= 5, mag in range), attributed
  to the TRUE-magnitude bin (magnitude migration between bins is not
  modelled; caveat, largest at the faintest bins).
- 1087: analogous catalogue-level injections on the per-exposure
  measurement type. Templates: bright (S/N >= 20, S/N < 120,
  20 <= m146 <= 23.5) rows pooled from a stated subsample of exposures
  (every exposure if the build step it feeds is cheap enough; else the
  first 100 exposures alphabetically, stated in A1) split by the fwhm
  cut relative to THR_1087. Dimming with donor psf errors resampled
  within +-1 mag; fwhm_px perturbed with sigma = k1087/SN_obs with
  k1087 frozen in Amendment A1 from bright-star fwhm scatter vs S/N.
  Same four pass fractions (GALAXY = fwhm >= THR_1087), N = 2000 per
  kind per bin (bins to 25.75; fainter true bins are not injected and
  not corrected, because the single-exposure S/N=5 depth is ~25.2).

## Contamination and corrected counts (frozen)
- Galaxy leakage into the STAR sample is estimated from the extended-
  source locus overlap via injections: Lgs (galaxy templates passing
  the star cut) per field/bin, i.e. small/compact galaxies whose
  observed r50/fwhm scatter below the thresholds. It is not estimated
  from ext158 fractions.
- Two-class linear system per field/bin (observed counts by OBSERVED
  magnitude bin, pass fractions by TRUE bin; migration caveat above):
    N_star_obs = Css * N_star_true + Lgs * N_gal_true
    N_gal_obs  = Lsg * N_star_true + Cgg * N_gal_true
  Solved exactly (2x2). Corrected star density =
  N_star_true / (Area * 0.5) per deg2 per mag (1087: Area replaced by
  the summed per-exposure footprint area, densities per deg2 per mag
  of sky covered, coverage-weighted as defined). Outputs per bin:
  n_quality, n_star_raw, n_gal_raw, n_neither, Css, Lgs, Lsg, Cgg
  (+ binomial errors), N_star_true solved, density raw and corrected,
  with and without galaxy-leakage subtraction (the latter = solving
  with Lgs forced to 0 in the star equation only is NOT used; instead
  "no-subtraction" density = N_star_obs/(Css*Area*0.5), difference
  carried as the contamination systematic, as in muse_faintcounts).
  If the determinant is <= 0.05 or a solved true count is negative,
  the bin is flagged unreliable and the solved value is tabulated
  but excluded from headline statements.
- Errors: Poisson sqrt(N_star_obs) propagated through the solution
  (plus the galaxy-count Poisson term via the same linear system,
  approximated by propagating both diagonal variances through the
  inverse matrix), completeness binomial propagated by the same
  linear propagation on Css/Cgg (L terms held at central values,
  stated), combined in quadrature = err_tot. Contamination systematic
  (|with - without| subtraction) quoted separately. Area systematic
  (above) quoted separately, not in err_tot.
- Reliability (frozen): a bin is reliable for corrected star counts
  only if Css >= 0.30 AND Lgs <= 0.20 AND N_star_obs >= 20 AND
  determinant > 0.05 AND solved N_star_true > 0. The faintest reliable
  bin per field is an outcome.

## Colour counts (frozen)
- Per field (F158 fields), per magnitude bin x colour bin: raw star
  counts, raw density, and an "indicative corrected" density applying
  the magnitude-bin Css and the solved galaxy-leakage fraction of that
  magnitude bin proportionally (i.e. corrected_colour =
  raw_colour * (N_star_true_solved / N_star_obs) for the mag bin).
  Labelled indicative: no colour-dependent completeness is modelled
  (injections are marginal over template colour), and the colour cut
  (other-filter S/N >= 3) has its own unmodelled loss. The "neither"
  and no-colour rows are shown so colour-bin sums can be checked
  against magnitude totals.

## Multi-filter counts (frozen, raw only)
- Like muse_faintcounts Amendment A3 but for the STAR cut: per filter
  present, per-filter kron AB mag, S/N >= 5, pf158 == 0 proxy, star cut
  r50_f < 0.15 AND fwhm_f < 0.22 using that filter's matched columns,
  same 0.5 mag bins, raw density per that filter's area. NO
  completeness correction outside the primary band. Absent filters
  are reported absent, not zero. 1087: no multi-filter (F146 only).

## Comparison that is (and is not) made (frozen decision)
- DECISION: field-to-field ratios + per-field descriptive slopes
  only. A joint halo density-law fit (e.g. one density normalisation /
  scale height for all fields) is ill-posed here and is NOT attempted:
  the four fields differ in band (F158 vs F146 for 1087), in Galactic
  latitude, in pooling (multi-visit median vs single exposure), in
  depth, and extinction is not corrected field-by-field. Fitting one
  physical halo law through those would manufacture precision.
- What IS fitted, descriptively, per field: a weighted linear fit of
  log10(corrected star density) vs magnitude over reliable bins only
  (slope, intercept, errors; a Euclidean uniform-density population
  has slope 0.6 in log10 N per mag, quoted as the reference reading,
  not as a halo inference). Ratios of corrected densities between
  fields at common reliable magnitude bins (per-bin table + median
  ratio over the overlap), errors Poisson+completeness in quadrature,
  area systematics excluded and stated. No cosmic-variance model
  (single pointings; tens-of-percent field differences are not
  interpreted physically), no stellar-population model, no
  extinction correction (stated as a caveat on ratios, largest for
  the low-latitude Kepler field).

## Pixel spot-checks (frozen principle; bins in Amendment A2)
- After counts, Amendment A2 (dated, before any stamp is fetched)
  freezes the faintest-bin sample: the last two reliable bins per
  F158 field (or the faintest reliable + next bin if only one is
  reliable), 8 sources per bin drawn with RandomState(20261212) from
  the STAR sample in that bin. Stamps: L3 F158 coadd for the family-L
  cell containing the source (cellwcs sky2pix in [100,4900)), deepest-
  exposure visit for that cell/filter from cached meta, 61x61 px,
  raw arrays deleted after each stamp set (needed stamps only).
  Quantitative pass (frozen, as muse_faintcounts A3): peak within
  central 7x7 px (offset <= 3 px) and r=5 px aperture S/N >= 5.
  Artefact fraction per bin = FAIL-ARTEFACT (quantitative) among
  stamps with data, plus the visual-artefact count from viewing the
  montage; both reported. Render failures / no-data counted
  separately, not replaced.
- 1087 pixel check: 3 STAR-sample sources from the faintest reliable
  F146 bin that lie on a single detector of a single exposure (chosen
  in A2 by a stated search over the counted sample), one L2 _cal.asdf
  fetch for that exposure-detector (~207 MB, deleted after use),
  61x61 px stamps, same quantitative pass. If no exposure-detector
  holds >= 3 such sources, the check degrades to the largest available
  group (>=1) and that is reported; if none exists, 1087 pixel check
  is reported NOT DONE with the reason. Latent-image note: these are
  catalogue sources present in the exposure itself (faint stars are
  not single-date claims of a new object), so the latent test for a
  claimed transient does not apply; a stamp that is a single-pixel
  event with no PSF would be classified artefact visually.
- A latent check is not required for any headline number: no entry
  claim rests on a single-date source.

## Skydex / novelty (frozen)
- Check the Skydex index (work/skydex_index/findings.csv, read-only)
  for prior star-count / halo-count entries before drafting. This is
  a measurement entry (the complement sample of muse_faintcounts);
  no candidate, no novelty claim for any object.

## Outside queries (frozen)
- Gaia subset sanity is OPTIONAL (brief): check, only if cheap from
  caches already in the tree (e.g. pm Gaia matches), what fraction of
  bright STAR-sample sources have a Gaia DR3 counterpart within 1
  arcsec, per field, with a shifted-position control. If no usable
  cache exists without a new TAP query, record "Gaia sanity: not
  checked" (no query made) rather than spending the worker on it.
  No outside query carries personal details; generic UA only.

## Draft limits (frozen)
- Entry in skydex/muse_starcounts/, staging script with grep-backed
  leftover-path test written `if grep ...; then exit 1; fi` BEFORE any
  sed (grep-before-sed), proven by a planted bad file in a scratch
  dry-run (stage fails; restored copy passes). Limits: at most 95
  staged files and < 4 MB total, <= 500 KB per file, <= 150 KB per
  figure; at most 100 files / 5 MB is the repository hard policy.
  Stage script must fail if either limit is exceeded. Offline
  validator: code/skydex_repo/scripts/check_finding.py --offline on
  the staged entry in a scratch copy; record exit code and advisories.
  Minor tables concatenated into one tables.txt with ### headers.
- Credit: Muse Ember 1.1 is the sole AI agent; human credit follows
  the established muse format (discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by / measured_by naming those three with Muse Ember 1.1 (AI
  agent)), as in the published muse_faintcounts entry. No git, no PR,
  no submission by this agent.

## Machine discipline (frozen, from the brief)
- Max 1 computing worker; launch only while 1-minute load < 35
  (re-checked before each worker; keep 1 core free on kurn);
  nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in
  every script before numpy/scipy import. Read-only reuse of other
  agents' folders; writes only in code/muse_starcounts,
  work/muse_starcounts, skydex/muse_starcounts.

## Amendments
- A1 (after bright-only calibration, before any counts): numeric
  THR_1087 and k1087, template subsample statement for 1087, Skydex
  index check result.
- A2 (after counts, before pixel stamps): faintest-bin pixel sample
  definition per field and the 1087 exposure-detector choice rule
  outcome.

## Amendment A1 (2026-12-13, after bright-only calibration 01_bright_diag.py, BEFORE any star counts)
- F158 fields (bright S/N 20-120, m158 17-23.5, pf158==0; output
  results/bright_diag_f158.csv): the frozen star cut (r50<0.15,
  fwhm<0.22) passes 0.782 (1049) / 0.881 (1062) / 0.686 (1084) of the
  ext158<0.5 bright sample and 0.00057 / 0.00038 / 0.00012 of the
  ext158>=0.5 bright sample. Bright stellar-locus medians (ext<0.5):
  fwhm 0.146/0.145/0.149, r50 p90 0.126/0.092/0.144. No threshold is
  changed; the imperfect bright pass fraction is carried by the
  injection completeness Css (templates preserve their measured
  fwhm/r50, scatter added).
- 1087 (subsample every 10th exposure, 99 exposures; bright quality
  S/N 20-120, m146 20-23.5; results/bright_diag_1087.csv): median
  fwhm is 0.344 (ext=False, n=677,367) vs 0.413 (ext=True,
  n=2,694,087) in the catalogue fwhm units of the reduced per-exposure
  columns (arcsec scale as served). Frozen THR_1087 = 0.3785
  (midpoint of the two medians, as pre-registered in v1). The two
  bright distributions overlap substantially (minimum bright
  agreement 0.77); this is a single-exposure measurement and the
  overlap is exactly what the Lgs/Css injections and the reliability
  rule (Lgs <= 0.20) are there to quantify. No other threshold value
  is substituted after seeing this.
- 1087 fwhm scatter (ext=False, MAD by S/N bin): 0.026 (S/N10-20),
  0.020 (20-40), 0.020 (40-80), 0.034 (80-200), 0.071 (>200, saturation
  regime, excluded from templates by the S/N<120 cap). The scatter is
  therefore fitted as sigma_fwhm = sqrt(0.025^2 + (0.60/SN_obs)^2)
  (floor 0.025 = the SN10-80 MAD level; 0.60 from the SN20-40 bin,
  MAD x SN_geo = 0.58), adopted in A1 as the bright-calibration scatter
  model for 1087 injections in place of the pure k/SN form named in
  v1. This form is frozen here, before any 1087 count.
- 1087 templates: pooled bright rows from the same every-10th-exposure
  subsample (99 exposures), S/N 20-120, m146 20-23.5, split by the
  fwhm cut at THR_1087 (STAR templates fwhm<THR, GALAXY templates
  fwhm>=THR), drawn uniformly per trial. Donor psf errors resampled
  within +-1 mag of the true bin from the subsample quality pool.
- Skydex index (2026-12-13, work/skydex_index/findings.csv, 744 rows,
  read-only): grep for star-count/halo-count/number-counts returns
  only roman-commissioning-faint-galaxy-counts (the complement galaxy
  measurement, PR 862 in progress-muse.md). No prior star-count entry;
  this remains a measurement entry, no novelty claimed.
- Gaia sanity (v1 optional clause): no Gaia-matched catalogue for the
  F158 dedup pools exists in the tree without a new query, and the
  1087 per-exposure counts are not position-matched to the pm Gaia
  products in this measurement. Recorded: Gaia subset sanity NOT
  CHECKED (no outside query made). This does not affect any count
  (the star/galaxy separation is internal to the Roman catalogues).

## Amendment A2 (2026-12-13, AFTER counts, BEFORE any pixel stamp is fetched)
Reliable ranges as computed (counts_f158.csv / counts_1087.csv):
1049 17.5-24.5, 1062 17.5-26.5, 1084 18.0-26.5, 1087 21.0-24.5
(mag edges). A2 freezes the pixel spot-check bins as the last two
reliable bins per field, exactly as pre-registered in v1:
- 1049 (F158): 23.5-24.0 and 24.0-24.5, 8 sources each.
- 1062 (F158): 25.5-26.0 and 26.0-26.5, 8 sources each.
- 1084 (F158): 25.5-26.0 and 26.0-26.5, 8 sources each.
- 1087 (F146): faintest reliable bin 24.0-24.5; first exposure-
  detector in sorted file order holding >= 3 STAR-sample sources in
  that bin (largest group if none); up to 8 stamps from that group
  (expected 3-8), one L2 fetch.
Sample drawn with RandomState(20261212) (F158); stamps and pass
criteria exactly as frozen in v1. No count, area or threshold is
changed by anything the stamps show; artefact fractions are reported
as a diagnostic of the faintest reliable bins.
Post-counts outcome noted here at freeze time of A2 (not a rule
change): 1087 bright bins (<21.0) solve to negative true star counts
because injected galaxy leakage (Lgs ~ 0.10 of a galaxy population
~100x the star population there) exceeds the observed star counts;
they are flagged unreliable by the frozen rule and excluded from all
headline statements. 1087 templates are drawn at m146 20-23.5, so
brightening them to 17.75-20.75 keeps small-galaxy sizes at bright
magnitudes where real galaxies are larger; the negative solutions
quantify that the single-exposure fwhm separation does not support
bright-end 1087 star counts, and no bright-end 1087 claim is made.

## Amendment A3 (2026-12-13, AFTER pixel stamps; diagnostics disclosure, no rule change)
The A2 pixel spot-checks were run (09_pixel.py, 48 stamps). The frozen
quantitative recipe passes only 10/48, so a bright-star positive
control and diagnostics were run before interpreting any artefact
fraction (09b_pixel_control.py, 09c_pixel_diag.py,
09d_coord_test.py, 09e_cell_test.py, 09f_visit_test.py; all dated
here, after the stamps, before the entry):
- Bright control (STAR sample, m158 20.5-21.0, 4/field, identical
  stamp recipe): frozen quant PASS 0/12; masked-pixel recomputation
  (09c, excluding non-finite and < -100 pixels) PASS 1/12.
- No sentinel pixels exist (stamp_min >= -2.3, fraction < -100 is
  0.0 in every stamp), so the v1 recipe's large-negative aperture
  values are not a sentinel artefact; v1 and v2 verdicts differ for
  only a few stamps (v2 faint PASS 11/48).
- Coordinate transforms tested (transpose, flips, all candidate
  cells, detection-visit coadds): no consistent offset; the unique
  candidate cell's top-3 deepest coadds and the sources' own
  detection-visit coadds show background at the catalogue position
  for the bright controls.
- Recipe validation: a PASS source from the muse_faintcounts pixel
  work (1049 m24.51, same locate/fetch/stats path) centres correctly
  (centre value = stamp peak). The recipe therefore does centre
  real persistent sources when they are in the coadd.
- Visual classification of the 48 faint-bin stamps (viewed montage,
  pixel_visual.csv): star-like 10/48, artefact (no centred source)
  26/48, ambiguous 8/48, no-data (blank coadd) 4/48. Per bin:
  1049 23.5-24.0 artefact 6/8; 1049 24.0-24.5 4/8; 1062 25.5-26.0
  5/8 (+2 no-data); 1062 26.0-26.5 4/8 (+1 no-data); 1084 25.5-26.0
  4/8 (+1 no-data); 1084 26.0-26.5 3/8.
Interpretation frozen here for reporting (not a new correction): the
pooled star sample at the checked bins contains a large fraction of
sources that are not present as persistent sky sources in the deepest
coadds (consistent with single-visit catalogue artefacts, e.g.
cosmic rays rejected in coadd stacking; all checked sources have
nvis158=1 in the pooled catalogue). The artefact fraction is
reported per bin alongside the counts. NO rescaling of the frozen
counts by an artefact fraction is applied (8 stamps/bin cannot
support a mag-dependent correction, and the bright control shows the
effect is not confined to the faintest bins). Headline densities are
therefore catalogue-level star-candidate counts including this
artefact component at the measured rates, and the entry states this
prominently. The 1087 L2 pixel check (single exposure) cannot
distinguish a cosmic ray in that exposure from a star and is
reported with that limitation.
