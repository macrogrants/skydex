# muse_intrastars - frozen rules

Date frozen: 2026-12-13 03:23 UTC (kurn clock read at freeze). Written BEFORE
any intracluster-zone count, density, excess, or contributor list was computed.
Design checks done before freezing (none is a zone count): AGENTS_COMMON.md;
work/muse_icl HANDOFF+RULES (PR784 diffuse-light limits, PR801 490 = tile
pedestal systematic); work/muse_clusterLF HANDOFF+RULES (PR874 galaxy LFs,
Abell centre correction A3 to RA 52.46083 Dec -52.58000); muse_starcounts
RULES/HANDOFF (frozen F158 point-like cuts and reliable ranges, artefact
caveat); catalogue schemas for sources_dedup (1049/1062/1084), sample2
(1061/1049/1062/1084), and catraw/1061 F158 morphology columns; tile/field
inventories only.

## Novelty (checked first, 2026-12-13)
Skydex index b97fc423ef90 (769 findings, rebuilt this session): grep finds no
intracluster-star / point-source-between-members entry. match.py at the
corrected Abell 3128 centre (600 arcsec) returns the clusterLF entry at
0.00 arcsec and the shear entry at 0.00 arcsec, plus unrelated table rows.
Distinctness: PR784/PR801 (muse_icl) mask catalogue sources and measure
DIFFUSE surface brightness; PR874 (muse_clusterLF) counts sample2 galaxies
(RS and all-source, no morphology) in cluster apertures. This task counts
only MORPHOLOGICALLY POINT-LIKE sources (frozen r50/fwhm cuts below) located
BETWEEN member galaxies (outside member exclusion discs), against azimuthal
rotations of the member-disc mask and offset fields with identical cuts.
Observable, sample, and zone are all different. No duplicate: proceeds.

## Scope
Measurement only: intracluster point-like source surface-density excess per
cluster and pooled (or 95% limits), in verified known clusters in Roman
commissioning fields. No individual source is claimed as an intracluster
star: at cluster redshifts individual RGB stars are far below detection, so
a positive excess would be reported as point-like sources (brightest giants,
globular/UCD-like compact sources, foreground stars, or artefacts) pending
the frozen pixel/catalogue checks, and every source rests on pooled L3
catalogues (latent test not applicable to a density, stated in the draft).
Deliverable is densities, excesses with errors, or limits.

## Resources (binding)
Cap 1 computing worker (task overrides the general cap). Start a worker only
while 1-minute load < 27 (re-read /proc/loadavg immediately before each
launch). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in
os.environ before numpy/scipy import in every script. No process >20 GB.
Own folders only: code/muse_intrastars/, work/muse_intrastars/,
skydex/muse_intrastars/. Parent catalogues/centres read-only. No git/PRs/
publishing/submissions. Outside queries read-only, generic User-Agent.

## Frozen cluster list and centres (19, read-only audited centres)
Source: work/muse_clusterLF/results/clusters_final.csv, machine-copied by the
setup script (never retyped): Abell 3128 (1061) at the ACO-corrected centre
52.46083,-52.58000 (clusterLF A3; the parent ACT centre 52.7347,-52.4720 is
NOT used), plus the 18 wave-1 matched clusters (14x1049, 1x1062, 3x1084) at
parent frozen centres, with C1c red-sequence centres from the same file.
Redshifts as in that file (used only for scale statements). No clusters added
or removed after this freeze; a cluster failing the frozen coverage gate is
reported NOT_MEASURED with the reason.

## Member galaxies and intracluster zone (frozen)
- Members: sample2_<prog> (work/muse_clusters/cat/, read-only) rows with
  |C1 - C1c| <= 0.20 mag (C1c per cluster from clusters_final.csv) and
  m158 in the sample2 range. For each zone centre (real, rotated, offset)
  the member list is recomputed inside that zone disc with the same cut.
- Zone disc radius R_out: 180 arcsec for all clusters; 600 arcsec for Abell
  3128 only (z=0.060141, 600 arcsec = 0.72 Mpc; clusterLF far-secondary scale).
  180 arcsec matches the clusterLF primary aperture for the other clusters.
- Member exclusion discs (the "between members" part): radius by member
  m158: m<20: 10 arcsec; 20<=m<22: 6; 22<=m<24: 4; m>=24: 2.5 arcsec.
  The intracluster zone = zone disc MINUS member exclusion discs MINUS
  other-cluster discs (R_out of every other frozen cluster centred on that
  cluster; fixed in sky for real, rotation, and offset zones alike).
- Area: 5 x 5 arcsec grid points in the tangent plane about the zone centre.
  A grid point is in the zone if inside R_out, outside every exclusion disc
  above, and COVERED: nearest quality F158 source (below, before morphology
  and magnitude-range cuts) within 30 arcsec (clusterLF catalogue-footprint
  proxy, adapted to the morphology catalogue). Zone area A = n_points x 25
  arcsec2. Coverage fraction = covered points / all points in the disc after
  other-cluster exclusion (before member-disc exclusion, stated). A zone is
  valid iff coverage >= 0.80. Point sources are counted by position with the
  same exclusions (no grid approximation for counts).

## Point-like source sample (frozen, identical everywhere)
- Parent pooled catalogue: work/muse_faintcounts/cat/sources_dedup_<prog>
  .parquet for 1049/1062/1084 (read-only). For 1061 there is no such file;
  build an F158-only pooled morphology catalogue in own work/ from read-only
  work/muse_clusters/catraw/1061/*.parquet: keep F158 rows within 2100 arcsec
  of the corrected Abell centre, pool by the faintcounts 0.5-arcsec grid key
  (median ra/dec/fluxes/morphology, median psf_flags), m158 from kron else
  aper08, sn158 = fl/fe. Colour columns are not built and not used for 1061.
- Quality (all programs): finite ra/dec, sn158 >= 5, pf158 == 0,
  17.0 <= m158 <= 27.5. image_flags not used (project lesson). nvis not cut.
- POINT-LIKE cut (muse_starcounts frozen thresholds, reused unchanged):
  r50158 < 0.15 arcsec AND fwhm158 < 0.22 arcsec. ext158 is diagnostic only.
- PRIMARY magnitude interval (headline, all programs): 20.0 <= m158 <= 24.5.
  Rationale frozen here: muse_starcounts reliable ranges are 1049
  17.5-24.5, 1062 17.5-26.5, 1084 18.0-26.5, so 20.0-24.5 is reliable in
  every primary program; 1061 reliability is unmeasured and carried as a
  stated caveat (same interval, no invented completeness). Secondary bins
  (tabulated, not headline): 20.0-22.0, 22.0-24.5, and 24.5-26.5 only for
  1062/1084 where starcounts deems them reliable. No magnitude cut is changed
  after seeing counts.

## Controls (frozen, identical cuts/areas/errors)
- Azimuthal rotations (primary control): the 7 rotations of the member-disc
  centres about the cluster centre by 45,90,...,315 degrees in the tangent
  plane. R_out disc, other-cluster discs, coverage rule, and point cuts are
  unchanged (member discs rotate; sky-fixed exclusions do not). This keeps
  the radial member distribution and destroys azimuthal alignment with the
  real inter-member gaps.
- Offset fields (secondary control): cardinal offsets at D = R_out+120
  arcsec (300 arcsec; Abell 1200 arcsec per clusterLF A1 far controls), then
  diagonals NE,NW,SE,SW at (+-D,+-D) in that order, until >=2 valid controls
  or the list is exhausted. An offset is tried only if its centre is
  > R_out+60 arcsec from every frozen cluster centre. Its zone uses the same
  R_out, the same RS member cut (C1c of the parent cluster) recomputed in
  the offset disc, the same exclusion radii, coverage, and point cuts.

## Estimator, errors, pass rule, limits (frozen)
Per cluster, primary interval: densities d = N/A (per arcmin2 reported) for
real zone and each valid control. Background density b = unweighted mean of
ALL valid control densities (rotations + offsets). Excess counts
E = N_real - b*A_real. Variance: Var(b) = max( sample variance of control
densities / n_ctrl , (1/n_ctrl^2) * sum(N_i / A_i^2) ) [second term = Poisson
variance of the unweighted mean]; sigma_E^2 = N_real + A_real^2 * Var(b)
(Poisson term N_real floored at 1 if N_real=0, stated: sigma uses max(N,1)).
Rotation-only and offset-only excesses use the identical formulas restricted
to that control set (not measured, with reason, if <1 valid rotation - never,
rotations are geometric - or <1 valid offset; pooled headline needs >=2
offsets per cluster to be measured, else the cluster is flagged
offset_poor=1 and excluded from the pooled offset-only test but retained in
the all-control headline with the flag). Pooled: density excess =
sum(E_i)/sum(A_i), sigma = sqrt(sum sigma_Ei^2)/sum(A_i) over measured
clusters (zones are disjoint by the other-cluster exclusion).
Pass (EXCESS_CANDIDATE wording) iff ALL hold: (1) pooled all-control excess
>= 3 sigma; (2) pooled rotation-only >= 2 sigma; (3) pooled offset-only
>= 2 sigma; (4) no single cluster contributes >50% of pooled E. Otherwise
the entry reports limits: per cluster and pooled 95% upper density limit
UL95 = max(E,0)/A + 1.64*sigma_E/A per arcmin2 (i.e. (E+1.64 sigma)/A floored
at the 1.64-sigma density). Secondary magnitude bins get the same estimator
with their own cuts; no pass test is applied to secondary bins (tabulated).

## Pixel verification and catalogue checks (frozen)
- Bright contributors: the 20 brightest (smallest m158) primary point-like
  sources in real zones, pooled over clusters. Table: cluster, ra/dec, m158,
  sep to centre, sep to nearest member galaxy, sep/mag of nearest sample2
  source. Catalogue check: SIMBAD TAP cone 2 arcsec for these 20 (generic
  UA, dated; failures recorded as not checked) and sample2 nearest-neighbour
  (shredding proxy: within 2 arcsec of a sample2 RS member = probable shred).
- Pixel sample: the 12 brightest of those 20 (sanity sample regardless of
  verdict; if EXCESS_CANDIDATE, extend to the 20 brightest in zones of
  clusters with E>0). F158 L3 coadd cutouts (11x11 arcsec) from the tile
  whose centre is nearest the source (muse_icl tiles_*.csv / highz cells,
  range-fetch pattern copied from muse_icl l3io): visual class star-like /
  galaxy-like / shred-or-artefact / no-data, recorded per source. Fractions
  reported; no pixel-based rescaling of counts (muse_starcounts A3 showed
  artefact rates are not subtracted post hoc). Latent test: pooled L3
  coadd catalogues, no single-exposure source claimed - not applicable,
  stated; if any highlighted source is claimed individually (it is not),
  the predecessor test would be required.

## Injections / planted tests (frozen)
- Catalogue-level planted recovery: seed 20261213 (numpy default_rng).
  For each measured cluster inject N_inj = max(10, round(0.5*b*A_real))
  synthetic point positions uniform in the real zone AREA (rejection-sampled
  on the frozen zone definition, magnitude drawn from the real zone primary
  sources of that program, else uniform 20-24.5), run the identical zone
  membership + estimator, and report recovered excess / injected (controls
  unchanged). This tests the counting/area/estimator code path only; it is
  NOT a detection-completeness measurement (stated). Detection completeness
  context is taken read-only from muse_starcounts injections (its HANDOFF:
  F158 galaxy->star leakage <=0.0055; star completeness per its tables),
  not recomputed.
- Staging planted-bad-file proof as in muse_icl/clusterLF (see Draft rule).

## Known-object / index / latent (frozen plan)
- Skydex: match.py at all 19 centres (120 arcsec) run in the summary script;
  index version recorded. Known cluster names are published repeats.
- Latent: not applicable to a pooled-catalogue density (above).
- No individual-object claims anywhere.

## Draft rule (frozen)
Draft limits/measurement entry in skydex/muse_intrastars/ (entry id
roman-commissioning-intracluster-point-source-limits unless the verdict is
EXCESS_CANDIDATE, in which case coordinator decides wording; draft generated
by own script either way). House credit per AGENTS_COMMON.md 2026-12-12
three-name lines as fixed for this wave by the coordinator in the task
brief ("Draft house credit"): discoverer "@pmcao, Anna Cao, Alex Cao",
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)",
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". Staging script with
leftover-path test as `if grep ...; then exit 1; fi`, proven by a planted bad
file in a scratch dry run; <=95 staged files, <4 MB total, <=500 KB/file,
<=150 KB/image, short_description <=120 chars; staging script must FAIL if
either limit is exceeded; offline validator exit recorded. No "null result"
in the title for a limits entry. No git/PRs by the agent.
HANDOFF.md in work/muse_intrastars/ kept current.

## Amendments
(none yet; append dated amendments with what had been seen)

### A1 - 2026-12-13 (implementation optimisation only; no rule change, before any result)
First 02_measure.py computed grid membership and KDTree coverage separately for
every magnitude bin (results identical by construction, since bins share zones).
Rewritten single-pass per zone (membership/coverage once, bins counted from the
same mask). Killed after >10 min on the first cluster with no cluster printed;
no counts were seen or retained from the killed run. Frozen cuts, zones,
controls, estimator and pass rule unchanged.

### A2 - 2026-12-13 (selection-validity diagnostic; AFTER first measure run, before headline pooling)
Seen in the first measure run: Abell 3128 real-zone primary count N=0 with
near-zero counts in all its controls (excess -1.0 counts), while its pooled
catalogue (built here from catraw) contains only 998 primary point-like
sources in the whole 2100-arcsec region (0.6% of primary quality sources,
vs 22%/31%/10% for 1049/1062/1084 dedup catalogues). Diagnostic (bright-star
locus, m158 19-21, ext158<0.5 where available): median fwhm158 is 0.157
(1049), 0.176 (1062), 0.491 (1084 dedup); for the 1061 built catalogue
(r50158<0.15 subset, ext not built) it is 0.541. The calibrated point-like
locus in muse_faintcounts A1 is median fwhm 0.145-0.153 arcsec. The 1084
dedup and 1061 built morphology values are therefore on a different scale
(per-program parent-catalogue scaling; 1084 is bimodal, p16 0.154/median
0.491), and the frozen numeric cuts (0.15/0.22) select a different effective
population there - for 1061 almost nothing near Abell.
Fix (uniform validity criterion, no conversion invented): a program is
headline-eligible iff its bright-star median fwhm158 <= 0.25 (robust: the
passing values are 0.157/0.176, the failing 0.491/0.541). Headline pooled
densities use headline-eligible measured clusters only (1049, 1062 here).
Per-cluster excesses for 1084 and Abell 3128 are still computed with the
literal frozen cuts, tabulated as secondary scale-flagged rows, and excluded
from headline pooling; Abell is additionally NOT_MEASURED_POINT for the
headline (its selection is effectively empty in the zone). No cut value,
zone, control, or estimator changes. First-run outputs are overwritten by
the rerun; the first-run pooled values (all-control -2.2 sigma) are recorded
here as seen and are not used in the draft headline.
