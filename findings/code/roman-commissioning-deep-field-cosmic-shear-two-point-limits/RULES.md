# muse_shear2pt - frozen rules (dated, before any xi measurement)

Date frozen: 2026-12-13 (wave 13). Written AFTER the step-zero audit in section 1
(which reuses the muse_clustershear L4 audit read-only) and BEFORE any pair
product, xi value, or field-level shear statistic was computed for this task.
Exposures were listed from the local index only (counts, filters, quality);
no shear, ellipticity correlation, or pair statistic in 1062/1084 was looked at.
Any later change = dated amendment stating what had been seen.

## 0. Novelty FIRST (stop-if-duplicate gate, checked before freezing)
- Skydex index work/skydex_index/VERSION.txt at freeze time: commit b5f722a1,
  2026-12-13T02:49:17Z, 750 findings. grep -i shear in findings.csv: 0 hits.
  grep -i weak: only unrelated hits (Gaia flare weakening, a WD paper title,
  a 1020 lens null). grep -i tangential/two-point/cosmic-shear/xi: no
  field cosmic-shear entry. No pre-existing code/work/skydex muse_shear2pt.
- Boundary with muse_clustershear (brief: PR988; local draft
  skydex/muse_clustershear/roman-commissioning-known-cluster-tangential-shear-measurement):
  that work is a CLUSTER-CENTRED tangential stack (mean e_t vs cluster-centric
  radius around 19 known clusters, colour member exclusion, nearest-cluster
  pooling). This task is a FIELD two-point correlation xi+/xi- vs pair
  separation theta, with no cluster centre anywhere in the estimator.
  Distinct statistic, distinct sample (no cluster colour cut), distinct
  systematics (pair-scale PSF correlation). STOP rule not triggered.
- Other boundaries read-only: PR700 clusters (no shapes), PR774/874 clusterLF
  (no shear), PR922 psfshape (stellar PSF census, precedent only, no
  galaxy-galaxy two-point).

## 1. Step-zero audit (shape usability by magnitude; provenance)
All numbers below are READ-ONLY reuse of muse_clustershear outputs produced
from the same public per-exposure L4 F158 catalogues and the same audit code
family (work/muse_clustershear/results/audit_stats.csv, pa_test.csv,
psf_vectors.csv; its RULES.md sections 1-2 and HANDOFF.md). Provenance allows
reuse because: (a) same product type (L4 _cat.parquet, F158), (b) same
columns (ellipticity, orientation_sky/pix, semimajor/minor, is_extended,
nn_distance, psf_flux/signals), (c) the two programs used here, 1062 and
1084, are exactly two of the four audited there, with one audit exposure each.
No number is reused for 1049/1061 (not in this task scope).

1a. Catalogue PA only in L4. Parent sample2 catalogues (muse_clusters) carry
no shape columns. Cached L3 sky-cell cats carry ellipticity but NO
orientation, so e1/e2 and any pair-rotation are impossible from L3 as cached.
Per-exposure L4 cats carry ellipticity + orientation_sky + orientation_pix.
PA convention calibrated by clustershear (02_pa_test.py, 1062 audit exposure
r0106202002001005001_0002, L2 _wcs.asdf GWCS; see Amendment A1 on the source count):
orientation_sky = astronomical PA from North through East (mod 180), median
|catalogue - WCS-derived| = 0.25 deg. Frozen conversion (same as clustershear):
phi_math (E,N frame) = 90deg - PA_sky; complex e = |e| exp(2i phi_math).

1b. Completeness of shapes by mag, 1062 audit exp r0106202002001005001_0002
(135493 rows, all bins frac_ok = 1.0 finite e/PA):
  extended 20-22.0: n=8967,  sigma_e(MAD e1,e2)=0.255, semi_med=0.539 arcsec
  extended 22-23.5: n=19416, sigma_e=0.247, semi_med=0.374
  extended 23.5-25: n=37983, sigma_e=0.216, semi_med=0.230
  extended 25-26.5: n=28186, sigma_e=0.160, semi_med=0.140 (PSF-sized)
  point 17-20: sigma_e=0.053; point 20-22: sigma_e=0.037 (PSF stars tight)

1c. Same, 1084 audit exp r0108410002001001004_0002 (133344 rows, frac_ok=1.0):
  extended 20-22.0: n=9634,  sigma_e=0.260, semi_med=0.545
  extended 22-23.5: n=18537, sigma_e=0.251, semi_med=0.375
  extended 23.5-25: n=35057, sigma_e=0.217, semi_med=0.227
  extended 25-26.5: n=26328, sigma_e=0.149, semi_med=0.140 (PSF-sized)
  point 17-20: sigma_e=0.052; point 20-22: sigma_e=0.038

1d. Interpretation frozen: extended sigma_e 0.25 at m20-23.5 is intrinsic
galaxy shape dispersion (measurement scatter on bright points is 0.03-0.07),
so bright extended shapes carry real orientation information. At m25-26.5
median semimajor falls to 0.14 arcsec = PSF size and extended classification
is unreliable; at 23.5-25 semimajor is already PSF-adjacent (0.23). Frozen
primary scope (same as clustershear, for provenance comparability):
extended galaxies, sample2 kron m158 in [20.0, 24.0] ONLY. No m>24 shear
claim; a m24-25 sensitivity subset may be tabulated as a diagnostic labelled
as such, never as the headline.

1e. PSF residual = MAIN RISK (frozen systematics statement). Clustershear:
per-(exposure,detector) median PSF vector amplitude median 0.0183 over 918
exp-det (all four programs); per-detector audit amplitudes roughly
0.006-0.049, typical ~0.02 (consistent with PR922 median |e_med| 0.022).
Frozen subtraction here: same estimator, per-(exp,det) median (e1,e2) of
bright point detections (not extended, psf mag 17.5-21.5, psf S/N>30,
nn_distance>1 arcsec, x_psf/y_psf in [20,4060] px as clustershear code),
subtracted from every detection in that exp-det. KNOWN LIMIT frozen in
advance: this removes only the detector-median PSF anisotropy. PSF shape
varies WITHIN a detector, so residuals of order 0.01 in e remain spatially
correlated at pair separations below a detector scale. A residual
correlation floor of roughly (0.005-0.02)^2 = 2.5e-5 .. 4e-4 in xi is
therefore EXPECTED and is the same order as, or larger than, the expected
cosmic signal (~1e-4..1e-3 at small separations falling with theta; less for
bright low-redshift-biased sources). Consequence frozen now: the deliverable
is expected to be a bounded null with a systematics budget (star-star and
star-galaxy xi, uncorrected-vs-corrected difference), and NO detection is
claimed unless every gate in section 5 passes. Detection is not the
default outcome.

## 2. Exposures (frozen, selection by index only, before any fetch)
- 1062: ALL 16 F158 quality-OK exposures in data/index/exposures_1062.csv
  at freeze time (complete F158 set for the program in the index).
- 1084: first 12 F158 quality-OK exposures sorted by exp id (deterministic
  stated subsample of its 229 F158 exposures; the first logged IDs in the
  index are a BOXGAP mosaic sequence). All-data stacking is out of scope and
  stated as a limit.
- Fetch (1 worker, nice -n 19 ionice -c3, thread env =1 set before numpy,
  load gate <27 checked per launch, nothing launched at >=32): per
  exposure-detector L4 cat from the public bucket, columns as clustershear
  03_fetch COLS, keep slim rows with finite e/PA and psf mag in [17.0, 26.0].
  Raw parquet bytes are held in memory only; only slim files are written.
  No frames/_cal images are downloaded at all in this task.
- Parent positions/colours: work/muse_clusters/cat/sample2_<prog>.parquet
  read-only (sn158>=5 etc. as built by muse_clusters). Match slim detections
  to sample2 within 0.6 arcsec (same tolerance as clustershear).
  Per source: componentwise median PSF-corrected e (e1c,e2c), median
  uncorrected e (e1u,e2u), median semimajor, median nn_distance, fraction
  extended over detections, n_det, median psf mag.

## 3. Samples (frozen)
PRIMARY galaxy sample (per field): sample2 m158 in [20.0,24.0] finite,
frac_ext >= 0.5, semi_med >= 0.20 arcsec, nn_med >= 1.0 arcsec,
|median e_corr| < 0.9, n_det >= 1. NO colour cut (field statistic; the
clustershear |C1-C1c|>0.45 member cut is cluster-specific and is NOT applied;
bright-source foreground dilution is stated as a limit instead).
Sensitivity subset: n_det >= 2 (same estimator, labelled).
Pair tractability subsample (frozen BEFORE any pair is formed): per field,
eligible primary sources sorted by (ra,dec) are shuffled with
numpy default_rng(20261213) and the first 10000 taken (or all if fewer).
Selection uses RNG + positions only, never e. Full eligible N and subsample
N are both reported; shape-noise sensitivity scales as sigma_e^2/sqrt(Npairs)
and this cost is stated.
STAR sample (PSF diagnostics only): matched sources with frac_ext < 0.5,
m158 in [17.5,21.5], |median e_corr| < 0.9, n_det>=1. Same seeded subsample
rule capped at 10000 per field if needed.

## 4. Estimators (frozen)
Pair angle phi = atan2(dN,dE) in (E,N) math frame, dE=(ra_j-ra_i)cos(dec0)*3600,
dN=(dec_j-dec_i)*3600 (dec0 = field median dec). For each galaxy
u = e * exp(-2i phi), et = -Re(u), ex = -Im(u) (same sign convention as
clustershear; tangential-positive).
Theta bins (arcsec): [30,60) [60,120) [120,240) [240,480). Max 480 frozen
(pair-count tractability; xi beyond 8 arcmin is far below the PSF floor).
Per bin, galaxy-galaxy:
  xi_plus  = mean(et_i*et_j + ex_i*ex_j)   = mean Re(u_i conj(u_j))
  xi_minus = mean(et_i*et_j - ex_i*ex_j)   = mean Re(u_i u_j)
Parity/B-mode cross components (nulls, must be consistent with zero):
  xi_plus_imag  = mean Im(u_i conj(u_j))
  xi_minus_imag = mean Im(u_i u_j)
NOTE frozen: rotating every e by a fixed 45deg PA multiplies u by i, which
leaves xi_plus unchanged and flips xi_minus sign, so a global 45deg rotation
is NOT a B-mode null for xi_plus and is not used as one. The B-mode/systematics
nulls used are: (a) the two parity cross components above, (b) star-star
xi_plus (corrected shapes of point sources), (c) star-galaxy cross xi_plus,
(d) random-rotation ensemble. A formal E/B power decomposition by Hankel
transform is explicitly NOT attempted and is stated as not checked.
Random rotations: 50 trials, seed 20261213; each galaxy e multiplied by
exp(2i*delta), delta ~ U[0,pi) per galaxy per trial (PA rotation, |e| kept);
xi_plus/xi_minus recomputed from the SAME stored pairs. Report trial mean
and std per bin/field.
Primary combined statistic (frozen): pooled pairs across 1062+1084
(pair-weighted mean per bin). Per-field xi reported alongside.
Covariance: delete-one jackknife over subfields. Per field, sources divided
by a 4x4 grid in (ra,dec) bounding box (if fewer than 8 cells contain >=10
subsample sources, use 3x3 instead; rule stated here in advance). Each
jackknife trial deletes one cell (all pairs touching it removed) and
recomputes that field xi and the pooled xi. Jackknife covariance from the
standard delete-one formula var = ((M-1)/M) * sum (theta_i - mean)^2 summed
over cells M (per-bin diagonal used for gates; full covariance tabulated).
Planted recovery (frozen, catalogue level): synthetic E-mode shear from a
potential psi = A cos(kx*x + ky*y) with wavelength 600 arcsec, wavevector at
30deg in (E,N), rms planted |gamma| approx 0.03 (A set from the frozen
formula in code), evaluated at each subsample galaxy position in each field.
gamma1 = (kx^2-ky^2)/k^2 * psi_scaled, gamma2 = 2 kx ky/k^2 * psi_scaled
with psi_scaled normalised to the stated rms, gamma added to e_corr.
Recovery test: (xi_planted_meas - xi_original) vs xi computed directly from
the planted gamma values on the same pairs/bins. Pass = agreement within
3 jackknife sigma in every bin for xi_plus (both fields pooled). This tests
sign/scale/binning/pair machinery only, not the PSF or any response.

## 5. A-priori detection gates (all must pass; frozen before measuring)
A detection claim requires ALL of:
 G1 combined xi_plus inverse-variance weighted mean over 60-480 arcsec bins
    (diagonal jackknife errors) > +5 sigma, and >0 in each of the 3 bins.
 G2 each field separately: weighted-mean xi_plus 60-480 > +2 sigma (same sign).
 G3 B-mode/parity clean: combined xi_plus_imag and xi_minus_imag weighted
    means each <2 sigma from zero, and no single bin >3 sigma.
 G4 PSF-leakage clean: star-star and star-galaxy combined xi_plus weighted
    means (60-480) each <2.5 sigma from zero in absolute value, AND the
    galaxy xi_plus weighted mean exceeds 3x the star-star 95% upper bound
    on |xi_plus_ss| (systematics floor test).
 G5 random rotations: trial-mean xi_plus within 2 sigma of zero in every bin
    (sigma = trial-to-trial std), i.e. estimator noise is understood.
 G6 jackknife robust: per-field G2 holds and jackknife error <= 2x the
    shape-noise-only expectation sigma_e^2/sqrt(Npairs) (no hidden pair
    overcounting); planted recovery passes (section 4).
If ANY gate fails: report BOUNDED NULL - per-bin xi_plus/xi_minus with
jackknife errors, 95% upper limits on the 60-480 weighted mean
(estimate + 1.96 sigma_jk, stated), and a systematics budget table
(star-star, star-galaxy, uncorrected-minus-corrected, parity imag,
random-rotation scatter, PSF-vector amplitudes, subsample shape noise).
No detection language anywhere in that case.
Expected signal ~1e-4..1e-3 is comparable to the section 1e PSF floor, so
the bounded-null outcome is anticipated and is a valid deliverable.

## 6. Other frozen discipline
- Latent-image test: N/A (statistic pooled over many exposures; no
  single-date/single-visit source claimed); stated in entry.
- Pixel-level shape remeasurement: NOT done (catalogue L4 shapes only;
  clustershear PA calibration reused, section 1a). No source dropped on
  pixel grounds - there is no pixel stage.
- No photo-z, no response/shear calibration, no mass or cosmology parameter
  fit. Catalogue e is PSF-diluted by an unmeasured factor (stated limit,
  inherited from clustershear).
- Draft entry: measurement/limits framing, house three-name credit with
  Muse Ember 1.1 in measured_by/found_by (per AGENTS_COMMON muse-wave rule),
  staging <=95 files and <4 MB total, <500 KB/file, <150 KB/image, with
  planted-bad-file proof in a scratch dry run and offline validator.
  Limits entry id and wording follow the outcome in section 5.
- No git/PR/publishing by this agent. Own folders only:
  code/muse_shear2pt work/muse_shear2pt skydex/muse_shear2pt.

## Amendments
### A1 - 2026-12-13 (before any fetch for this task; audit-file correction only)
The clustershear text (its RULES/HANDOFF/entry) says the PA calibration used
540 sources. Its saved results/pa_test.csv contains 200 rows (script head(200))
with median |pa_sky-astro_plus| = 0.254 deg, recomputed here in 01_audit.py.
This task therefore uses n=200, median 0.25 deg. The PA-convention conclusion
is unchanged; the 540 figure is not repeated. No xi had been computed when
this correction was made (only the read-only audit tables were printed).

### A2 - 2026-12-13 (after first 04_measure run crashed in pooled-planted assembly)
First run completed fetch/build and all per-field pair measurements (printed in run_all.log) then crashed at the pooled planted-summary line: an unused pooled-original sum indexed a scalar bin mean with a boolean mask. Fix changes only that assembly line (sum of the xp pair array over the bin mask); pairs, subsample, estimator, bins and gates are unchanged, and the rerun is deterministic from the cached slim/source files. Per-field values printed by the crashed run are retained in the log for comparison with the rerun.
