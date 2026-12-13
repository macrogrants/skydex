# muse_clustershear — frozen rules (dated, before any cluster-centred shear look)

Date frozen: 2026-12-12 (wave 11). Written AFTER the catalogue audit and PA-convention
calibration below, and BEFORE any tangential ellipticity was computed around a cluster
centre. The audit exposures were used only for field-wide magnitude-bin statistics and
the PA/WCS calibration; no cluster-centred stack, profile, or survivor was examined.
Any later change = dated amendment stating what had been seen.

## Novelty (checked FIRST)
- Skydex index work/skydex_index/VERSION.txt = bc40040b, 2026-12-12T20:31:28Z, 657 findings.
  grep -i "shear|weak.lens|tangential" findings.csv: no hits. No code/muse_clustershear,
  work/muse_clustershear, or skydex/muse_clustershear folder pre-existed.
- Boundaries (read-only): PR700 muse_clusters (red-sequence cluster search, no shapes);
  PR746 jellyfish (tail directions, no shear); PR765 muse_arcs (arc features in cores,
  tau orientation of 2 features, no source-shape stack); PR784 muse_icl (diffuse light
  profiles, no shear); PR874 muse_clusterLF (luminosity functions, centres/C1c/z reused
  here, no shear); PR922 muse_psfshape (stellar PSF ellipticity census per detector —
  used here only as the PSF-calibration precedent, not a cluster measurement).
  No duplicate tangential-shear measurement around these clusters exists. STOP rule not triggered.

## Catalogue ellipticity audit (2026-12-12, before freezing scope)
1. Parent sample2/merged catalogues (work/muse_clusters/cat/) carry NO shape columns
   (fluxes/colours/positions only) — shapes must be re-matched from raw catalogues.
2. L3 sky-cell coadd cats cached in work/highz/cat/ and work/muse_clusters/catraw/1061/
   have `ellipticity` but NO orientation column (fetch kept cols: semimajor/minor, fwhm,
   ellipticity, sharpness...). Magnitude-only ellipticity cannot give e1/e2 or a
   tangential component. Not usable for shear as cached.
3. Per-exposure L4 cats (public bucket <prog>/L4/<exp>_wfiNN_f158_cat.parquet) DO have
   ellipticity + orientation_sky + orientation_pix + semimajor/minor. One audit F158
   exposure per program (closest boresight to a cluster; 1049 r0104903003001002002_0004,
   1062 r0106202002001005001_0002, 1084 r0108410002001001004_0002, 1061 r0106101001001006001_0004;
   results/audit_stats.csv): ellipticity/orientation finite for 100% of rows in every bin.
   - Bright point-like (17.5-21.5, not extended): sigma_e (MAD of e1,e2) 0.02-0.07,
     per-detector median-vector amplitude 0.006-0.049 (typical ~0.02) = the PSF anisotropy
     to subtract. Consistent with PR922 (median |e_med| 0.022, sigma_e 0.034).
   - Extended sources: sigma_e 0.20-0.30 and median |e| 0.24-0.34 at kron mag 20-25
     (intrinsic galaxy shape dispersion dominates over the ~0.03 bright-star measurement
     scatter); median semimajor 0.37-0.86 arcsec at mag 20-23.5.
   - At mag 25-26.5 extended rows shrink to semimajor ~0.11-0.14 (PSF-sized, classification
     unreliable) and in 60 s 1049 are rare (322 rows/exposure). Faint end is PSF-dominated.
   SCOPE DECISION (frozen): bright-galaxy tangential shear stack only,
   kron m158 in [20.0, 24.0], extended-classified, with per-(exposure,detector) PSF-vector
   subtraction. No faint-galaxy (m>24) shear claim; stated as the sensitivity limit.
4. PA convention calibration (02_pa_test.py, field elongated sources, 1062 audit exposure,
   L2 _wcs.asdf GWCS): catalogue orientation_sky = astronomical PA from North through East
   (mod 180), median |catalogue - WCS-derived astro PA| = 0.25 deg over 540 sources
   (results/pa_test.csv). orientation_pix is the pixel-frame math angle. All shear
   algebra below converts PA_sky to the (E,N) math frame: phi_math = 90deg - PA_sky.

## Clusters (frozen centres, read-only reuse)
19 centres machine-copied from work/muse_clusterLF/results/clusters_final.csv
(ra_used/dec_used, C1c_slice, z): Abell 3128 CORRECTED SIMBAD centre
(52.46083,-52.58, C1c=1.5) + 18 wave-1 SIMBAD-matched centres
(14x1049, 1x1062, 3x1084). NOTE: muse_icl/muse_arcs/muse_jellyfish used the parent
Abell centre (52.7347,-52.472) which clusterLF showed is the projected background
SPT-CL J0330.9-5228 (z~0.44) entry; that centre is used here ONLY as a labelled
secondary sensitivity profile for Abell, never pooled as Abell 3128.

## Exposures (frozen selection, geometric only)
F158, quality OK (data/index/exposures_<prog>.csv). Per cluster: up to 6 exposures whose
boresight (ra_ref,dec_ref) is closest to the cluster centre. Union per program fetched.
This is a stated subsample (1084 has 229 F158 exposures; all-data stacking is out of scope).
Fetch: per-exposure-detector L4 cat from public bucket, keep slim rows =
(point-like, psf mag<=21.5: PSF stars) OR (within 1100 arcsec of any frozen centre in
that program: potential sources). Raw files deleted after slimming. Load gate <27,
nothing launched at >=32 (task), 1 worker, nice/ionice, threads=1.

## Source construction (frozen)
Parent positions/colours: work/muse_clusters/cat/sample2_<prog>.parquet (read-only;
already sn158>=5, colour S/N>=3, 17<=m158<=26.5, pf158==0, deduped).
Match slim F158 detections to sample2 sources within 0.6 arcsec (per program KDTree).
Per (exp,det) PSF vector: median (e1,e2) of bright point detections
(not extended, psf mag 17.5-21.5, psf S/N>30, nn_distance>1 arcsec, x_psf/y_psf in
[20,4060] px). e in (E,N) math frame: e = |e| * exp(2i*phi_math), phi_math=90deg-PA_sky.
Corrected detection e_corr = e - e_psf(exp,det). Per source: componentwise median
e_corr over its detections; also median semimajor, median nn_distance,
fraction extended, n_det.
PRIMARY source cuts (all frozen):
- sample2 m158 in [20.0,24.0], C1 finite
- cluster-member colour exclusion: |C1 - C1c| > 0.45 mag for the cluster in question
  (per-cluster lists; pooled uses the nearest cluster in the same program)
- fraction of detections is_extended >= 0.5
- median semimajor >= 0.20 arcsec; median nn_distance >= 1.0 arcsec
- |median e_corr| < 0.9; n_det >= 1 (n_det>=2 and >=3 subsets reported as sensitivity)
Foreground bright galaxies (m<20) excluded by the mag cut; member exclusion is by
colour at all radii (conservative; removes some background galaxies of similar colour —
stated limit). No photo-z background selection (none exists for these fields).

## Estimator (frozen)
For source at offset (dE,dN) from centre, phi = atan2(dN,dE) (math frame, E=x,N=y),
r = hypot. e_t = -Re[e * exp(-2i phi)] (positive = tangential stretch),
e_x = -Im[e * exp(-2i phi)] (45-degree-rotated component; null for a pure tangential signal).
Radial bins (arcsec): [30,60) [60,120) [120,240) [240,480) [480,900).
Per bin: mean e_t, bootstrap error (1000 resamples of sources in bin, seed 20261212,
std of bootstrap means), analytic sigma/sqrt(N), N. Same for e_x.
Per-cluster profiles (sources in each cluster pair list) + pooled profile
(nearest-cluster assignment, no double counting). Also: uncorrected-e (no PSF
subtraction) pooled diagnostic, and bright point-source (frac_ext<0.5, same mag/colour
cuts) tangential diagnostic — both labelled diagnostics, not the headline.

## Controls (frozen, reported with real)
(a) 45deg rotation null = e_x profile above (identical sources/bins).
(b) Random centres: per cluster 20 centres drawn (seed 20261212) from primary-eligible
    source positions in the same program, rejected if <1200 arcsec from any frozen
    centre in that program or <100 eligible sources within 900 arcsec; same bins/cuts
    (colour exclusion vs the parent cluster C1c). Report mean-over-centres profile and
    centre-to-centre scatter.
(c) Planted-signal recovery (catalogue level): add delta_e = g(r) * (-exp(-2i phi))
    with g(r)=0.03*(r/100arcsec)^-1 clipped to <=0.10, to the
    pooled nearest-cluster source set; rerun estimator; recovered bin means must match
    planted means within bootstrap errors (tests sign/scale/binning machinery).
(d) PA-convention calibration = audit item 4 above (already done, field sources only).

## Pixel sanity (frozen plan)
12 primary sources (3 per program where available: brightest + most elongated +
a median-|e| source, chosen by catalogue values only): L3 F158 tile stamps via the
muse_icl tile keys/range reader (copied l3io), 61x61 px moments -> pixel PA ->
sky PA via tile WCS; compare with catalogue median PA_sky. Report per-source
diffs and a montage figure; visual morphology (extended vs star/artefact) recorded
from stamp moments/peak. No source is dropped on pixel grounds after seeing its
tangential contribution (pixels check morphology/convention only).

## Claims discipline (frozen)
- Headline = gamma_t (mean e_t) profiles + limits, per cluster and pooled.
- Optional descriptive amplitude A in gamma_t = A*(r/100")^-1 (weighted fit to pooled
  bins) labelled MODEL-DESCRIPTIVE ONLY. No mass, M200, or Einstein-radius claim
  (source redshifts unknown; member/background separation is colour-only).
- A "detection" requires pooled e_t > 0 at >3 sigma (bootstrap) in the combined
  60-480 arcsec range AND e_x and random-centre controls consistent with zero;
  otherwise the result is reported as limits (per-bin 95% upper limits on A).
- Latent-image test: not applicable (catalogue shapes pooled over many exposures/
  visits; no single-date source claimed) — stated in entry.
- Draft Skydex entry: measurement/limits framing, Muse Ember 1.1 credit in house three-name format (discoverer three names; measured_by/found_by three names + Muse Ember 1.1)
  (house rule for Muse wave PRs), staging <=95 files / <4MB with planted-bad-file
  proof and offline validator, per AGENTS_COMMON. No git/PR/publishing by this agent.

## Amendments
(none yet at freeze time)

## Amendments (dated, after first measure run; no headline taken from buggy run)
### A1 — 2026-12-12 random-centre control infeasible as frozen; azimuth-scramble replacement
Seen: random_profiles.csv empty. Cause: fetch slimming retained shapes only within
1100 arcsec of frozen centres, so centres >1200 arcsec from every centre have zero
eligible sources (verified on 1062: 0 of 15749 eligible sources beyond 1200 arcsec).
Replacement (same seed): per cluster, 20 trials keeping each source radius and
ellipticity, randomising its position angle phi; e_t/e_x recomputed. Labelled
kind=random (azimuth-scramble) in tables; entry text must say azimuth-scrambled
position-angle controls, not displaced sky centres.
### A2 — 2026-12-12 planted-signal formula sign error (control caught it)
First run planted recovery was flat (~0.002) vs truth (0.033/0.017/0.0085): delta_e
used exp(-2i phi) instead of exp(+2i phi). Correct delta_e = -g*exp(+2i phi) gives
et contribution +g. First-run planted rows discarded; measure rerun.
### A3 — 2026-12-12 pooled-per-programme selection bug
Pooled_1061 profile was dropped because selection used cid prefix "1061" while the
Abell cid is "Abell3128". Fixed to select on the prog column. Pooled-all numbers
were unaffected (they do not use the prefix).
### A4 — 2026-12-12 pooled-source count wording
Pooled nearest-cluster assignment covers all eligible field sources; only those at
r<=900 arcsec enter radial bins (30214 at 60-480 arcsec of 97851 assigned in run 1).
Entry claim wording corrected accordingly. No cut changed.
### A5 — 2026-12-12 pixel tile-selection fix
First pixel run: 5/12 stamps OK, 7 BAD_STAMP (stamp clipped at tile edge / nearest-centre
tile not containing the source). Fix (selection by catalogue values only, picks unchanged):
try tiles in centre-distance order, use first tile containing the source with margin.
No source is dropped or added based on its tangential contribution.
### A6 — 2026-12-12 pixel picks restricted to r<=400 arcsec
ICL tiles cover cluster cores, not the full 1100 arcsec shape footprint; 7/12 first
picks had no containing tile. Picks now chosen (brightest / most elongated / median-|e|,
catalogue values only) among pooled sources with r_c<=400 arcsec. Science sample unchanged.
