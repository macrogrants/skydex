# muse_gglens - frozen rules (dated, before any galaxy-galaxy tangential stack)

Date frozen: 2026-12-13. Written AFTER the step-zero counts in section 1
(positions/magnitudes/shape-class counts only; no tangential ellipticity
around any galaxy lens was computed) and BEFORE any lens-source pair,
e_t profile, or luminosity-bin stack for this task. Any later change =
dated amendment stating what had been seen.

## 0. Novelty FIRST (stop-if-duplicate gate, checked before freezing)
- Skydex index work/skydex_index/VERSION.txt at freeze time: commit
  70f1cc9f, 2026-12-13T03:23:57Z, 769 findings. grep -i
  "galaxy-galaxy|gglens|tangential" findings.csv: only hit is
  roman-commissioning-known-cluster-tangential-shear-measurement
  (muse_clustershear, PR988 lineage). No weak galaxy-galaxy lensing
  (stacked tangential shear around field galaxies) entry in the index.
- gh (macrogrants/skydex PR search, 2026-12-13): "tangential shear" and
  "weak lensing" return only PR988 (cluster stack, merged). "galaxy-galaxy"
  returns PR916 (open, strong-lens search) plus unrelated hits. No
  pre-existing code/work/skydex muse_gglens folder.
- Boundary with PR916 (roman-galaxy-galaxy-lens-search-limits, OPEN):
  that work is an individual strong-lens feature search (pixel doubles /
  arc+counterimage systems at 2-10 arcsec around elliptical deflectors,
  Tier finder + pixel adjudication, 0 PASS). This task is a WEAK stacked
  mean tangential ellipticity of background-candidate sources at
  30-900 arcsec around isolated foreground galaxies, binned by lens
  luminosity. Different statistic (mean e_t vs pixel features), different
  scales (30-900 arcsec vs 2-10 arcsec), different sample (all isolated
  field galaxies m158 18-22 vs ellipticals). No pixel arc finder is used.
  STOP rule for a duplicate WEAK GGL stack is not triggered; the PR916
  boundary is stated in the draft so the coordinator can overrule.
- Other boundaries (read-only): muse_clustershear PR988 (19 known CLUSTER
  centres, colour member exclusion, pooled cluster profile; reused here
  only for the per-exposure-detector PSF practice and PA convention);
  muse_shear2pt PR1034 (field galaxy-galaxy two-point xi+/xi- vs pair
  separation, no lens centre anywhere, no luminosity bins); muse_paalign
  PR1052 (galaxy major-axis orientation coherence, no lens-source stack);
  muse_psfshape PR922 (stellar PSF census precedent only). None is a
  foreground-galaxy-centred tangential stack.

## 1. Step-zero audit (counts only, before freezing)
1a. Shapes exist only per-exposure in L4 (ellipticity + orientation_sky);
parent sample2 carries no shapes (clustershear audit, reused read-only).
PA convention: orientation_sky = astro PA N-through-E (mod 180), median
WCS agreement 0.25 deg (n=200 saved rows, shear2pt Amendment A1);
phi_math = 90deg - PA_sky, e = |e| exp(2i phi_math) in (E,N) frame.
1b. Extended-source shape usability (clustershear/shear2pt audits, same
L4 F158): sigma_e 0.25-0.26 at m20-23.5 (intrinsic), semimajor median
0.54 arcsec (20-22) / 0.37 (22-23.5) / 0.23 (23.5-25) / 0.14 = PSF-sized
(25-26.5). Frozen source scope therefore m158 [20,24] only, as before.
1c. Lens-candidate counts by mag (shape-extended cuts of section 3,
1062/1084 from muse_shear2pt saved sources, read-only):
  1062: m18-19 1317, 19-20 3293, 20-21 7263, 21-22 14656 (ext cuts applied)
  1084: m18-19 721, 19-20 1643, 20-21 3568, 21-22 7281
1d. Isolation feasibility (positions/mags only, 01_stepzero*.py):
strict "no neighbour <= lens+1 mag within 60 arcsec" leaves 5/1 lenses
(field 1062/1084, all bins) - infeasible in deep fields. "No m<=20
neighbour within 60 arcsec" leaves 50/0. Frozen primary isolation
(section 3) is the m<=20-within-30-arcsec rule (leaves 1062:
399/754/1741 and 1084: 90/223/453 in lens bins 18-20/20-21/21-22),
with the stricter variants tabulated as the stated sensitivity limit.
No e_t was looked at while choosing this.

## 2. Exposures and source construction (frozen, same PSF practice)
- 1049: ALL 24 F158 quality-OK exposures in data/index/exposures_1049.csv.
- 1062: all 16 F158 quality-OK exposures (same set as muse_shear2pt).
- 1084: first 12 F158 quality-OK exposures by exp id (same stated
  subsample of its 229 F158 exposures as muse_shear2pt; all-data stack
  is out of scope and stated as a limit).
- 1062/1084 per-source shapes: READ-ONLY reuse of
  work/muse_shear2pt/results/sources_<prog>.parquet (built from per-
  exposure L4 slim rows with the clustershear code family). 1049 shapes
  are built here with the identical code (02_fetch_1049.py slim fetch
  from the public bucket, memory-held raw parquet, slim rows only;
  03_build_1049.py median per-exp-det PSF subtraction). Provenance:
  same product (L4 _cat.parquet F158), same columns, same match
  (0.6 arcsec to sample2), same per-(exposure,detector) PSF vector =
  median (e1,e2) of bright point detections (not extended, psf mag
  17.5-21.5, psf S/N>30, nn_distance>1 arcsec, x/y_psf in [20,4060] px),
  subtracted componentwise; per-source median corrected e (e1c,e2c),
  median semimajor/nn, fraction extended, n_det.
- KNOWN LIMIT frozen in advance: median-vector subtraction removes only
  detector-median PSF anisotropy (~0.018 amplitude); within-detector PSF
  variation leaves residual e ~0.005-0.02 spatially correlated, the same
  order as the galaxy-galaxy signal expected at these scales. Catalogue
  e is PSF-diluted by an unmeasured factor. No halo mass, M200, or
  Einstein-radius claim is made anywhere in this task.

## 3. Samples (frozen cuts)
LENSES (per field, from the matched source table of section 2):
- m158 in lens bin: L1 [18,20), L2 [20,21), L3 [21,22) (luminosity proxy;
  no redshift, so bins are apparent-magnitude bins, stated as such)
- frac_ext >= 0.5, semi_med >= 0.20 arcsec, nn_med >= 1.0 arcsec,
  |median e_corr| < 0.9, n_det >= 1 (galaxy classification cuts identical
  to clustershear/shear2pt; lens shape itself is not used in e_t)
- ISOLATION (primary): no other sample2 galaxy with m158 <= 20.0 within
  30 arcsec (excluding the lens itself within 1 arcsec). Rationale and
  feasibility in 1d; stricter variants are a stated limit, not run.
- Foreground proxy: lenses are the bright end (m<22) and every source
  pair must satisfy source m158 >= lens m158 + 0.5 (section 4). No
  photo-z exists for these fields; "foreground/background" is therefore
  a magnitude-separation proxy, stated plainly as a limit. Same-redshift
  and background-lens dilution remain possible and biases e_t low.
- Deterministic cap: eligible lenses per (field,lens-bin) sorted by
  (ra,dec), shuffled with numpy default_rng(20261213), first 400 taken
  (or all if fewer). Uses positions/mags only, never e_t.
SOURCES (per field):
- m158 [20.0,24.0], frac_ext >= 0.5, semi_med >= 0.20 arcsec,
  nn_med >= 1.0 arcsec, |median e_corr| < 0.9, n_det >= 1, finite m158.
  NO colour cut (no cluster membership to exclude; frozen as in shear2pt).
STARS (null sample only): frac_ext < 0.5, m158 [17.5,21.5],
|median e_corr| < 0.9, n_det >= 1 (shear2pt star definition).

## 4. Estimator (frozen)
For lens at (ra_l,dec_l) and source at offset (dE,dN) arcsec,
dE=(ra_s-ra_l)cos(dec_l)*3600, dN=(dec_s-dec_l)*3600, phi=atan2(dN,dE),
r=hypot. e_t = -Re[e_corr * exp(-2i phi)] (positive = tangential stretch),
e_x = -Im[e_corr * exp(-2i phi)] (45-degree component, B-mode null).
Pairs: source != lens entry, source m158 >= lens m158+0.5, 30<=r<900.
Radial bins (arcsec): [30,60) [60,120) [120,240) [240,480) [480,900).
Per (field,lens-bin,radial-bin): mean e_t, mean e_x, Npairs, and per-lens
sums (for bootstrap). Pooled profiles: pair-weighted across fields
within each lens bin, and across all lenses. Errors: bootstrap over
LENSES (1000 resamples, seed 20261213, resampling lenses within each
field x lens-bin stratum, recomputing pair-weighted means; std reported).
Primary combined range: 60-480 arcsec (inverse-variance weighted mean
of the three bins 60-120/120-240/240-480 diagonal bootstrap errors).
Per-bin 95% upper limits (bounded-null case): estimate + 1.96 sigma_boot.

## 5. Controls (frozen, all reported with real)
(a) B-mode: e_x profile identical sources/bins (45-degree null).
(b) Random points: 3 seeded sets (seed 20261213) of random centres per
    field, same N per lens-bin as real lenses, positions drawn from
    primary-source positions in that field (positions only); same pair
    filter (source mag >= bin median lens mag +0.5 proxy uses the
    corresponding real lens mag list shuffled, so mag filter is kept),
    same bins; report per-set pooled e_t and the set mean/scatter.
(c) Rotated sources: 20 trials, seed 20261213; each source e rotated by
    delta ~ U[0,pi) in PA (|e| kept), per trial; e_t recomputed on the
    SAME lens list (per-lens pairs recomputed with rotated e). Report
    trial mean/std of pooled e_t per bin.
(d) Star-source null: same lenses, star sample as sources, same bins.
(e) Planted recovery (catalogue level): add delta_e = -g(r) exp(+2i phi)
    with g(r)=0.03*(r/100arcsec)^-1 clipped to <=0.10 (clustershear
    corrected sign), recompute pooled e_t; planted-minus-original must
    match planted bin means within bootstrap errors. Tests sign/scale/
    binning machinery only, not PSF or response.
(f) Uncorrected-e diagnostic: same stack with e_u (no PSF subtraction),
    labelled diagnostic only.

## 6. A-priori gates (frozen before measuring)
A detection claim requires ALL of:
 D1 pooled-all-lenses e_t weighted mean (60-480) > +5 sigma (bootstrap)
    and >0 in each of the 60-120/120-240/240-480 bins.
 D2 luminosity ordering not inverted: L1 (bright) 60-480 e_t > 0 at
    >2 sigma, and L3 (faint) point estimate <= L1 point estimate.
 D3 B-mode clean: pooled e_x 60-480 weighted mean <2 sigma from zero
    and no radial bin >3 sigma.
 D4 random points: mean-over-sets e_t 60-480 within 2 sigma (set scatter)
    of zero, and real pooled e_t exceeds that in absolute value.
 D5 star null: pooled star e_t 60-480 <2.5 sigma from zero.
 D6 rotations: trial-mean pooled e_t within 2 trial-std of zero per bin.
 D7 planted recovery passes (section 5e).
If ANY gate fails: BOUNDED NULL - per-(lens-bin,radial-bin) e_t with
bootstrap errors, 95% upper limits on each 60-480 weighted mean, and a
systematics budget (e_x, random points, rotations, stars,
uncorrected-minus-corrected, PSF vector amplitudes). No detection
language anywhere in that case. Expected signal (gamma_t ~0.001-0.01 at
60-480 arcsec for typical foreground galaxies, PSF-diluted) is at or
below the section-2 PSF residual floor, so a bounded null is a valid,
anticipated deliverable.

## 7. Other frozen discipline
- Latent-image test: N/A (statistic pooled over many exposures; no
  single-date/single-visit source claimed); stated in entry.
- Pixel shape remeasurement: NOT done (catalogue L4 shapes only,
  clustershear PA calibration reused). No lens/source dropped on pixel
  grounds - there is no pixel stage.
- No photo-z, no shear response/dilution calibration, no halo-mass or
  cosmology fit. Apparent-magnitude lens bins only.
- Draft entry: measurement/limits framing, house credit EXACTLY
  discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
  and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
  Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
  1.1 (AI agent) on the public products". claim:/reproduce: naming ALL
  staged files; figure complete. Staging <=95 files, <4 MB total,
  <=500 KB/file, <=150 KB/image; planted-bad-file proof in a scratch
  dry run; offline validator exit 0. Figures viewed by the agent.
- No git/PR/publishing by this agent. Own folders only:
  code/muse_gglens/ work/muse_gglens/ skydex/muse_gglens/.
- Every worker launch gated: 1-minute load <27 to start, nothing at
  >=32; 1 worker; nice -n 19 ionice -c3; thread env =1 before numpy;
  1 core kept free (56-core machine).

## Amendments
(none at freeze time)
