# muse_clusteraz — frozen rules (written BEFORE any azimuthal/harmonic quantity was computed)

Date frozen: 2026-12-13 02:45 UTC. Any later change = dated amendment stating
what had already been seen. Design checks done before freezing (no harmonic,
sector-count or azimuthal quantity computed anywhere in this search): read
AGENTS_COMMON.md; progress-muse.md (filaments PR939, streams PR742, ICL PR784
boundaries); work/muse_clusters/HANDOFF+RULES (PR700); work/muse_filaments/
HANDOFF+RULES; work/muse_streams/HANDOFF; work/muse_icl/HANDOFF;
work/muse_clustershear/HANDOFF (tangential shear at the same centres — shape
orientation, not galaxy-density azimuth; distinct); work/muse_clusterLF/RULES
(centre list and the Abell 3128 centre correction). Skydex index fc25b1f
(2026-12-13T01:57:31Z, 743 findings, not rebuilt): grep azimuth/harmonic-cluster
= no hits; match.py at the 19 centres (120 arcsec) returns only other
searches table rows / the clusterLF primary entry at the corrected Abell
centre — no Roman cluster-azimuth entry. Novelty: PASS (not a duplicate).

## Novelty boundary
- PR700 muse_clusters: FINDING red-sequence clusters. Not this.
- PR742 muse_streams: linear STELLAR point-source lines on a free grid. Not this.
- PR784 muse_icl: masked diffuse LIGHT profiles around single clusters. Not this.
- PR939 muse_filaments: galaxy density in strips BETWEEN verified pairs vs
  rotated/shifted axes. Not this (no pair axis; azimuth around one centre).
- muse_clustershear: tangential SHAPE shear e_t around the same centres. Not
  this (source orientations, not source positions/counts).
- THIS search: azimuthal anisotropy (Fourier harmonics m=1,2) of the catalogue
  GALAXY/source distribution in annuli around verified cluster centres, vs
  azimuth-scrambled and shifted-centre controls through the identical pipeline.

## Centres (frozen, read-only)
19 verified centres machine-copied from
work/muse_clusterLF/results/clusters_final.csv columns ra_used/dec_used
(1049:14, 1061:1 Abell 3128, 1062:1, 1084:3), themselves the wave-1
muse_clusters matched list (PR700) as audited by muse_icl/muse_jellyfish.
Abell 3128 primary centre = corrected ACO 3128 SIMBAD resolver centre
52.46083,-52.58000 (clusterLF ra_used). The parent icl centre
52.7347,-52.4720 is the projected ACT-CL z=0.44 entry (clusterLF RULES) and
is carried ONLY as a labelled secondary row (cid Abell3128_parent_ACT_secondary),
never pooled. No centre is edited, re-centred on a BCG, or added.

## Sample (frozen)
Read-only work/muse_clusters/cat/sample2_<prog>.parquet per program
(1049,1061,1062,1084; muse_clusters v3 deduped sample: F158 S/N>=5, colour
partner S/N>=3, 17<=m158<=26.5, pf158==0; extended sources kept, image flags
not a rejection — stars kept, stated limitation, identical for real and
every control). Bright mask (primary, identical everywhere): exclude any
source within 20 arcsec of a distinct sample source with m158<17.5
(filaments convention). No colour slice in the primary test (all-source
density; projection caveat below). No per-galaxy redshift exists for most
sources: annuli are ANGULAR, and an azimuthal excess is a projected
statement only — it cannot by itself be a filament, a member structure, or
a redshift-confirmed feature.

## Measurement (frozen)
Tangent plane per centre: x=(RA-RA0)cos(Dec0), y=Dec-Dec0 in arcsec;
phi=atan2(y,x). Primary annuli (arcsec): 30-90, 90-180, 180-360 (r<30
excluded: centre/BCG offsets dominate). For sources (post-mask) in each
annulus, per harmonic m=1,2: a_m=(2/N)sum cos(m phi), b_m=(2/N)sum sin(m phi),
A_m=hypot(a_m,b_m), phase=atan2(b_m,a_m)/m mod (360/m) deg,
sigma_coeff=sqrt(2/N) (uniform-azimuth analytic), S=A_m/sigma_coeff.
Bootstrap (400 source resamples, seed 20261212) SDs of a_m,b_m reported.
8x45deg sector counts reported per annulus (diagnostic + catalogue checks).
Coverage per annulus: fraction of a 6x36 (radius x azimuth) test-point grid
with a sample2 source within 45 arcsec (filaments footprint proxy); annulus
VALID iff coverage>=0.80. Invalid annuli are measured but excluded from
verdicts/pooled primary (recorded, never silently dropped).
Pooled (primary centres, valid annuli, N>=30): incoherent chi2=sum((a/sig)^2+
(b/sig)^2) with dof=2*n_clusters; coherent N-weighted vector mean (a,b) with
sigma=sqrt(2/Ntot); mean/median A_m. Per-annulus and per-m pooled rows.

## Controls (frozen, identical pipeline)
(a) Azimuth scramble: per cluster-annulus, 20 trials keeping each source
radius and the bright mask, phi redrawn uniform (seed 20261212); harmonics
recomputed. p_scramble=(1+#(A_scr>=A_real))/(1+20). (A rigid rotation would
leave A_m invariant and is NOT used as an amplitude control.)
(b) Shifted centres: 8 centres at 800 arcsec from the real centre (45deg
steps), same sample/mask/annuli/harmonics/coverage; a shifted annulus is
valid iff coverage>=0.80 AND shifted centre >600 arcsec from every verified
centre. p_shifted (per program/annulus/m, valid shifted pooled) =
(1+#(A_shift>=A_real))/(1+n_valid_shifted).
Both controls are reported in full; neither alone can create a claim.

## Frozen tiers (no filament claim from a single harmonic)
STRONG (trigger for catalogue checks only): valid annulus, primary centre,
A_m>=0.15 AND S>=5 AND p_scramble<=0.05.
CANDIDATE tier (reported to coordinator, still not a claimed filament):
STRONG in >=2 annuli for the same cluster and m, phases consistent
(read from summary), AND p_shifted<=0.05 in at least one STRONG annulus.
No tier is called a filament: confirmation would need redshift-separated
members, which do not exist here. If no CANDIDATE tier, the deliverable is
a measurement/limits draft (no "null result" in the title).

## Catalogue checks for STRONG rows (frozen plan, 04_checks.py)
For each STRONG cluster-annulus: (i) 8-sector counts, max-sector direction
and centroid position (annulus mid-radius at max-sector centre angle);
(ii) nearest other verified centre: distance and position angle from the
cluster centre — is the excess sector pointing at a known neighbouring
cluster (within annulus outer+360 arcsec)?; (iii) SIMBAD Harvard TAP cone
(POST doQuery, control cone must return rows) at the sector centroid,
radius 120 arcsec, nearest ClG/bright object recorded; failures recorded
as not checked. Skydex match.py at centroids recorded in the entry generator.

## Injections (frozen design, catalogue level, 02_inject.py)
Clusters valid (cov>=0.80) in the 90-180 annulus: inject Ninj in
{20,50,100,200} sources, radii area-uniform in 90-180 arcsec, azimuths in a
60deg wedge at random phi0, 10 trials per (cluster,Ninj), seed 20261212.
Recompute A_1,A_2 on base+injected in that annulus. Recovery = S>=5 for the
injected wedge harmonic m (primary readout m=1; m=2 tabulated). Report
pooled recovery vs Ninj and median A. Catalogue-level only, NOT pixel
completeness. (A wedge is the sector-excess analogue; a pure cos-modulation
injection would test the same estimator less transparently.)

## Verification / other checks (frozen)
- Mask survival is inherent (primary is masked; no unmasked claim).
- Latent test: pooled multi-visit catalogue, no single-date source claimed;
  not applicable, stated.
- Pixel: no pixel claim is made from harmonics; no frames downloaded.
- Positive control: injections only (the annulus pipeline must recover a
  planted wedge; Abell 3128 is a known cluster but no known azimuthal
  signal is assumed).

## Resources / deliverables (frozen)
Cap 1 computing worker: sequential steps, nice -n 19 ionice -c3,
OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in os.environ before numpy import,
load gate <27 (1-min load) checked before EACH worker launch, no process
>20 GB. Own folders only: code/muse_clusteraz/, work/muse_clusteraz/,
skydex/muse_clusteraz/. No git/PRs/publishing. Draft Skydex entry (house
three-name credit, Muse Ember 1.1 measured_by/found_by per current wave
instruction) + staging script enforcing <=95 files/<4MB/150KB images with a
planted-bad-file proof (if-grep-then-exit-1 form), offline validator run,
HANDOFF current in work/muse_clusteraz/HANDOFF.md.

## Amendments
(none at freezing; the geometry audit 00_audit.py runs after freezing and
computes no azimuthal quantity — if it shows a frozen annulus/coverage rule
is geometrically degenerate, an amendment dated before 01_search.py will
state the geometry seen and the change.)

### A1 — 2026-12-13 (after 01_search ran; before 02_inject/03_summary/04/05 produced any result)
02_inject.py crashed on its first line: pandas DataFrame.cov is a method, so
real.cov>=0.80 raised TypeError (no result file was written). Fix: column
access real["cov"] / shi["cov"] in 02_inject.py and 03_summary.py only.
No annulus, threshold, tier, control or centre changed. The 01_search
amplitudes printed in its log were seen before this fix; tiers/p-values are
computed only in 03_summary.py, which had not run.

### A2 — 2026-12-13 (after 03_summary first run; tier arithmetic correction, no criterion changed)
Seen: 45 STRONG rows and 13 cluster-harmonics strong in >=2 annuli. Two
corrections, both wording/arithmetic only (no threshold changed, no
re-measurement): (i) 03_summary first version counted those 13 as the
CANDIDATE tier without applying the frozen shifted-control p<=0.05 part;
fixed by adding a frozen_candidate column (shifted_p_min<=0.05) — all 13
have shifted_p_min>=0.053 (the minimum achievable p given the valid
shifted pools per program/annulus/m), so the full frozen tier is empty.
candidates_tier.csv now carries both counts (n_multiannulus_strong=13,
n_candidate_tier=0). (ii) Injection recovery is baseline-driven: at m=1 in
90-180 arcsec a large fraction of uninjected valid rows already has S>=5,
so recovery vs Ninj is not a clean sensitivity; the entry states this
instead of a detection threshold in injected counts.
