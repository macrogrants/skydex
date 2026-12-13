# muse_clusterrich — frozen rules (richness of wave-1 matched clusters)

Date frozen: 2026-12-13 02:03 UTC, written BEFORE any richness counting for this
follow-up. Any later change = dated amendment stating what had already been seen.
Measurement follow-up to PR 700 (`roman-commissioning-galaxy-cluster-search-limits`):
wave-1 muse_clusters found candidates but published no per-cluster richness.
No new cluster is claimed here; this entry measures background-subtracted
catalogue counts around already-matched known clusters.

## Machine / folder constraints (task brief, wave-7)
Max 1 computing worker; start a worker only while 1-min load < 35 (re-checked
before launch); keep 1 core free; `nice -n 19 ionice -c3`;
OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in os.environ before numpy import.
Writable folders ONLY: `code/muse_clusterrich/`, `work/muse_clusterrich/`,
`skydex/muse_clusterrich/`. Parent data in `work/muse_clusters/` read-only.
No git, no PRs, no submissions. Skydex `match.py` only — and only as a check;
no centre correction is claimed (none expected), so no centre is moved.

## Cluster list, centres, slices — provenance (frozen, from wave-1 tables)
Source tables (read-only): `work/muse_clusters/results/real_all_matched.csv`
(which itself joins `candidates3_<prog>.csv` to `nearest_clg_all.csv`), and
`work/muse_clusters/results/candidates3_1061.csv` for Abell 3128.

1. SIMBAD-known set: rows of `real_all_matched.csv` with
   `nearest <= 180 arcsec` (the wave-1 "matched" definition). Group those rows
   by `nearest_name` (exact string). Each unique `nearest_name` is ONE cluster.
   Representative row per group = the row with maximum wave-1 `S`
   (ties: smallest `nearest` distance, then first row order). The cluster
   centre = representative row's (`ra`, `dec`) — a wave-1 30-arcsec grid
   centre, NOT refined here. The colour slice centre = representative row's
   `cen`; slice = [cen-0.20, cen+0.20] mag (wave-1 half-width).
   Expected count from the parent tables, stated now: 22 matched rows group
   into 18 unique `nearest_name` clusters (15 rows/14 names in 1049 — HIROCS
   J100103.2+024546 appears twice; 1 row in 1062; 6 rows/3 names in 1084 —
   [SPD2011] 11001 three times, NSC J173609+723758 twice). If the script's
   grouping does not reproduce 18, that is a failure to report, not a licence
   to re-group by hand.
2. Abell 3128 (program 1061 positive control, z = 0.060 stated in wave-1
   RULES): centre = maximum-`S` row of `candidates3_1061.csv` among `real`
   rows with `depth_step_suspect = 0` (the wave-1 rule that suspect rows are
   not claimed). Slice centre = that row's `cen`. No SIMBAD nearest-name
   grouping is applied to 1061 (wave-1 did not produce one for 1061).
   Total frozen list: 18 + 1 = 19 clusters. All 19 are reported; no cluster
   is dropped for a low/negative richness.
3. Alternate centres recorded for the centre-sensitivity diagnostic ONLY
   (never substituted): the non-representative matched rows in each duplicate
   group; for Abell 3128, the maximum-`S` row regardless of suspect flag.

## Member selection (frozen; per-field filters from wave-1 sample2 builds)
Catalogue: wave-1 de-duplicated `sample2_<prog>.parquet` (read-only), which
already applies: F158 median flux > 0 with S/N >= 5, colour-partner flux > 0
with S/N >= 3, 17.0 <= m158 <= 26.5, median F158 `psf_flags` == 0, sources
de-duplicated within 1.5 arcsec (brightest kept). Filters per program
(colour C1): 1049 F062-F158; 1061 F062-F158; 1062 F062-F158; 1084 F106-F158.
For each cluster, a sample2 source is a candidate member iff ALL hold:
- colour in the cluster slice [cen-0.20, cen+0.20] (per-cluster cen above);
- 17.0 <= m158 <= 26.5 (re-applied explicitly; no additional mag cut);
- finite C1 and m158.
No sharpness/extent cut (wave-1 kept extended sources; galaxies are extended).
No OTHER_BAD_PIXEL rejection (project lesson). Bright-end caveat, stated in
every output: the m158 >= 17.0 bound excludes any galaxy brighter than 17,
so a BCG brighter than 17 is not counted; richness is a catalogue-level
count inside the stated cuts, NOT completeness-corrected.

## Radii, radial profile, background (frozen)
Flat-sky tangent-plane offsets per cluster: dx = (ra-ra0)*cos(dec0)*3600,
dy = (dec-dec0)*3600 (arcsec; valid at these radii).
- Cumulative richness radii (arcsec): 30, 60, 90, 120, 180, 240, 300.
  Headline richness = R = 180 arcsec (2x the wave-1 90-arcsec detection
  aperture); R = 90 and 300 arcsec are reported alongside. These are
  R500-proxy apertures in arcsec only. Physical (kpc) radii are stated ONLY
  for Abell 3128, the one cluster whose redshift (z = 0.060) appears in the
  parent tables, using flat LambdaCDM H0 = 70 km/s/Mpc, Om0 = 0.3
  (astropy default Planck18 is NOT used; the chosen cosmology is stated
  wherever kpc appear). For the other 18, parent tables give no redshift
  (nearest_clg files carry name+distance only), so arcsec only — this is
  recorded as "centre without z" in failures/not-checked, per cluster.
- Radial profile bins (arcsec, differential): 0-30, 30-60, 60-90, 90-120,
  120-180, 180-240, 240-300, 300-400, 400-500. Each bin: background-subtracted
  count and surface density.
- Background annulus (primary, frozen): 500-800 arcsec around each centre,
  same member selection. Background surface density = slice annulus count /
  effective annulus area (sector coverage below). Richness(R) =
  N_slice(<R) - density_bg * pi*R^2.
- Coverage sectors (frozen): divide aperture disk and annulus into 12 equal
  azimuthal sectors. A sector is "covered" if its TOTAL sample2 source
  density (all colours, same mag/SN cuts as sample2) is >= 25% of the median
  sector density of that same disk/annulus. Effective annulus area =
  (covered sectors/12) * geometric annulus area; the slice count in
  uncovered sectors is excluded proportionally (density = covered-sector
  slice count / effective area). Sector coverage fractions for aperture
  (R=180) and annulus are reported per cluster; coverage < 0.75 is flagged
  `coverage_limited` and the richness is still reported (not dropped), with
  the flag carried into the entry table. Aperture counts are NOT area-
  corrected (members are concentrated; area correction would assume the
  missing sector has the same cluster density) — only the background density
  uses effective area.

## Errors and offset controls (frozen)
- Poisson error per radius: sqrt( N_slice(<R) + (pi R^2 / A_ann_eff)^2 *
  N_slice_annulus_covered ).
- Offset controls: 8 fixed offset centres per cluster at 1500 arcsec from the
  cluster centre at position angles 0,45,...,315 deg (flat-sky offsets above).
  Same selection, radii, annulus and sector rules at each offset. An offset
  is valid iff aperture (R=180) sector coverage >= 0.75 AND annulus sector
  coverage >= 0.5. Report per cluster: n_valid_offsets, mean and std of
  offset richness at R = 90/180/300. If n_valid >= 3, systematic sigma =
  std of offset R=180 richnesses (for the headline); total error =
  sqrt(Poisson^2 + offset_std_at_same_R^2) at each reported radius.
  If n_valid < 3, total = Poisson only and the cluster is flagged
  `few_offsets`. Offset richnesses are controls, not additional clusters.
- Centre sensitivity (diagnostic): recompute headline R=180 richness at each
  alternate centre (section "Cluster list", item 3) with the SAME slice.
  Flag `centre_sensitive` if |richness_alt - richness_rep| > Poisson error
  at the representative centre. Pixel stamps are rendered ONLY for flagged
  clusters (needed stamps only, downloads deleted after rendering); a stamp
  never moves the centre — it only documents the ambiguity. If no cluster is
  flagged, no stamp is fetched and that conditional is recorded as satisfied
  without stamps.

## Depth / completeness caveat (catalogue-level, stated everywhere)
Fields have different depth/exposure (1049: 60 s; 1062: 307 s; 1084: 294-601 s;
1061 per wave-1 build) and sample2 is a pooled multi-visit catalogue with
non-uniform depth across each footprint. Richnesses are therefore counts of
catalogue sources passing the frozen cuts within the aperture, comparable
within this measurement set only under those cuts; no completeness correction,
no luminosity-function extrapolation, and no mass/richness calibration
(e.g. no lambda_RM) is applied or claimed. Cross-field comparisons must carry
this caveat.

## Skydex check (frozen)
Before drafting: run `code/skydex/match.py` at all 19 centres (120 arcsec
default radius as in wave-1) and record hits. Expected: the parent PR 700
entry and other searches' table rows only; no new cluster claim is made, so
this is a novelty/overlap record, not a centre correction.

## Outputs (frozen list)
- `work/muse_clusterrich/results/cluster_list.csv`: 19 rows — name, prog,
  centre RA/Dec, centre/slice provenance (rep row values), nearest SIMBAD
  name + distance (1061: blank with reason), n matched rows in group.
- `results/richness.csv`: per cluster per radius (30..300): N_slice,
  background expected, richness, Poisson err, offset std, total err,
  coverage fractions, flags.
- `results/radial_profile.csv`: per cluster per bin: counts, subtracted
  counts, surface densities.
- `results/offsets.csv`: per cluster per offset centre: valid?, coverage,
  richness at 90/180/300.
- `results/centre_sensitivity.csv`: per alternate centre: delta richness.
- `results/summary.json`: counts, per-field medians, flag tallies, load gate.
- `figs/radial_profiles.png`: 19-panel differential surface-density profiles.
- Skydex draft in `skydex/muse_clusterrich/roman-cluster-richness-wave1-matched/`
  (measurement entry, follow-up to PR 700; no new cluster claims), staging
  script with grep-before-sed leftover test proven by a planted bad file in a
  scratch dry run, offline validator, credit lines with Muse Ember 1.1
  wording (discoverer: three names; found_by/measured_by as in the published
  Muse-Ember-credit entries).

## Amendments
### A1 — 2026-12-13 (AFTER first counting pass; first-pass tables preserved as `*_firstpass_absdensity.csv`)
Seen in the frozen first pass (absolute slice-density background, 500-800 arcsec annulus):
(1) two clusters (HIROCS J100103.2+024546, [KLI2012] 631, both near the north edge of the
1049 footprint) returned NaN richness because the median annulus-sector total density is 0
there, so no sector was covered; (2) NSC J173609+723758 returned -111 at R=180 arcsec and
[KLI2012] 1216 returned -17, i.e. the absolute-density background is contaminated by the
depth/coverage steps that wave-1 amendment A2 already documented (their v1/v2 absolute
density statistics failed their controls for exactly this reason); (3) the figure code
crashed on a log-scaled axis with NaN panels (no table values affected).
Fixes for the amended primary measurement (the first-pass absolute-density tables are kept
verbatim in `*_firstpass_absdensity.csv` and summarised in the entry as a superseded check):
- Primary background = slice-fraction method (wave-1 v3): expected background in an aperture
  = (total sample2 sources in aperture) x (slice sources / total sources in the covered
  part of the 500-800 arcsec annulus). Richness = N_slice - expected. Poisson variance =
  N_slice + N_total_aperture^2 * f(1-f)/N_total_annulus_covered. Radial bins use the same
  fraction per bin total. The absolute-density value is still computed and reported as a
  secondary column (`richness_abs`), with the sector rule below.
- Annulus sector coverage reference (both methods): a 30-degree annulus sector is covered iff
  its total-source density is >= 25% of the mean total-source density inside R=180 arcsec at
  the same centre (the aperture is fully covered in all 19 cases in pass 1), instead of
  25% of the annulus median (which is 0 at field edges). Aperture sector coverage keeps the
  original median rule as a diagnostic only.
- Figure: linear radius axis, NaN-safe.
Centres, slices, radii, annulus radii, offset centres, error combination and the centre-
sensitivity rule are unchanged. The amended pass is the headline; pass-1 values are reported
alongside for the clusters where they differ materially, and the two pass-1 NaNs are stated.

### A2 — 2026-12-13 (AFTER amended pass A1; A1 tables overwritten by A2 tables, A0 preserved)
Seen in pass A1 (far-annulus 500-800 arcsec slice fraction): headline R=180 richnesses went
negative for several COSMOS clusters that wave-1 detected at R=90 (XMMXCS -51, [KLI2012] 1340
-42, [KLI2012] 176 -36), while [KLI2012] 631 (annulus coverage 0.25) jumped to +334. Cause,
checkable from the frozen cluster list: the 1049 matched clusters are crowded — several
pairs lie 79-267 arcsec apart (XMMXCS/[FGH2007] 84: 79 arcsec; HIROCS/[KLI2012] 631: 242;
[KLI2012] 490/AK3: 247) — so a 500-800 arcsec annulus contains neighbouring clusters and
depth regions unlike the aperture, inflating the far slice fraction; at field edges the
covered fraction is too small to be representative. The A0 absolute-density far annulus did
not have the neighbour-fraction failure but retains the depth-step failure (A1 item 2).
Fix (A2, headline estimator): LOCAL annulus 180-360 arcsec slice fraction — exactly the
wave-1 v3 background annulus — with the A1 sector-coverage rule (sector total density
>= 25% of the R=180 aperture mean total density). Headline radii become R=90 and R=180
arcsec (both inside the local annulus inner edge). R=300 cumulative and the radial bins are
still reported with the local fraction (flagged: the 180-360 shell is annulus-contaminated
by construction and bins overlapping it are biased toward zero; stated in the entry).
Both far-annulus estimators (A0 absolute density, A1 slice fraction) are computed and
reported as secondary columns for every radius/bin, so the per-cluster estimator spread is
visible and carried as a systematic in the entry. Cross-check frozen now: at R=90 the A2
headline should approximate the wave-1 published excess for the representative row
(differences only from the sector-coverage restriction); large discrepancies will be
reported, not tuned away. Centres, slices, offsets, error combination unchanged.

(none before A1 — frozen 2026-12-13 02:03 UTC before counting)
