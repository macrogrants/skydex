---
id: roman-commissioning-icl-search-limits
name: 'Roman commissioning fields: intracluster-light search around known clusters and its limits'
short_description: 'Masked ICL radial profiles for Abell 3128 + 18 known clusters: no clean excess; scoped limits stated'
claim: 'Masked radial surface-brightness profiles around Abell 3128 and 18 known clusters matched in the Roman commissioning fields (programs 1049, 1061, 1062, 1084) show no intracluster-light excess claimed under the frozen rule (a fraction is claimed only if at least two clusters pass, or the primary Abell 3128 passes: integrated excess >3 sigma against offset controls, at least two inner bins >2 sigma, positive in at least 3 of 4 quadrants, second-filter positive where measured). 1 of 19 clusters pass all four criteria. Exactly one cluster, 1049_[KLI2012]_490, passes all four frozen criteria (6.1 sigma integrated, 3 inner bins above 2 sigma, 3 of 4 quadrants positive, F062 excess positive in all bins), with a measured diffuse fraction of 0.53 within 290 arcsec. Per the frozen rule a fraction is claimed only for at least two passing clusters or the primary Abell 3128, so this single-cluster excess is reported as a candidate excess, not a claimed ICL fraction: its profile is flat (excess falling only from about 1000 to 300 nJy/arcsec2 over 0-290 arcsec), two quadrants carry most of the flux, and its F062-to-F158 excess colour is blue (about -0.7 mag), unlike old stellar light, so a residual background/flat or scattered-light systematic cannot be excluded. Abell 3128 itself gives 1.8 sigma with a 95% fraction limit of 0.045 within 30-450 arcsec. The largest integrated excesses are 1049_[KLI2012]_490 6.06 sigma; 1049_AK3_J095940.32+023112 4.31 sigma; Abell3128 1.84 sigma. Per-cluster 95% upper limits on the diffuse fraction within each validated radius are stated in the summary and tables. Errors are from offset-control scatter, not photon noise alone. Synthetic exponential diffuse components injected into control stamps give the recovery floor reported below.'
claim_type: null-result
status: candidate
kind: intracluster-light-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-icl-search-limits/profiles_excess.webp
    label: 'Masked F158 excess surface brightness vs radius for all 19 frozen clusters (red dotted line = validated radius Rvalid; errors from offset-control scatter)'
  - src: findings/assets/roman-commissioning-icl-search-limits/injection_recovery.webp
    label: 'Recovery of injected exponential diffuse components at offset-control centres, vs injected flux as a fraction of cluster catalogue flux'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 240 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.7347
  dec_deg: -52.4720
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACT-CL J0330.9-5228)
summary_rows:
- label: Clusters measured
  value: '19: Abell 3128 (1061) + 18 wave-1 matched known clusters (14x1049, 1x1062, 3x1084)'
  dim: centres/radii frozen in RULES.md before any profile was measured; matched set deduplicated by SIMBAD name
- label: Clean ICL excess (frozen criteria)
  value: '1 of 19 passing'
  dim: 'Abell 3128: no pass; pass needs >3 sigma integrated, >=2 inner bins >2 sigma, >=3/4 quadrants positive, second filter positive where measured'
- label: ICL fractions (passing clusters)
  value: '- 1049_[KLI2012]_490 (program 1049): Rvalid 290 arcsec, integrated excess 6.06 sigma, frac 0.532'
  dim: diffuse flux within Rvalid over catalogue light plus diffuse flux; catalogue light includes stars (conservative). A fraction is claimed only under the frozen >=2-passing-or-primary rule (see claim)
- label: 95% limits (non-passing clusters)
  value: '- Abell3128 (program 1061): Rvalid 450 arcsec, integrated excess 1.84 sigma, f95 0.0448
- 1049_AK3_J095940.32+023112 (program 1049): Rvalid 290 arcsec, integrated excess 4.31 sigma, f95 0.741
- 1049_HIROCS_J100103.2+024546 (program 1049): Rvalid 290 arcsec, integrated excess 1.34 sigma, f95 0.856
- 1049_XMMXCS_J100012.3+021246.7 (program 1049): Rvalid 290 arcsec, integrated excess 1.07 sigma, f95 0.145
- 1049_[FGH2007]_84 (program 1049): Rvalid 290 arcsec, integrated excess 1.56 sigma, f95 0.127
- 1049_[KLI2012]_112 (program 1049): Rvalid 290 arcsec, integrated excess -0.12 sigma, f95 0.325
- 1049_[KLI2012]_1216 (program 1049): Rvalid 290 arcsec, integrated excess -1.90 sigma, f95 0.194
- 1049_[KLI2012]_123 (program 1049): Rvalid 290 arcsec, integrated excess -0.61 sigma, f95 0.163
- 1049_[KLI2012]_1340 (program 1049): Rvalid 290 arcsec, integrated excess 0.47 sigma, f95 0.577
- 1049_[KLI2012]_176 (program 1049): Rvalid 290 arcsec, integrated excess 1.62 sigma, f95 0.261
- 1049_[KLI2012]_631 (program 1049): Rvalid 140 arcsec, integrated excess 1.08 sigma, f95 0.865
- 1049_[KLI2012]_681 (program 1049): Rvalid 290 arcsec, integrated excess -2.94 sigma, f95 0.0744
- 1049_[KLI2012]_9 (program 1049): Rvalid 290 arcsec, integrated excess 1.05 sigma, f95 0.673
- 1049_[KLI2012]_935 (program 1049): Rvalid 290 arcsec, integrated excess 0.03 sigma, f95 0.472
- 1062_NAME_RRB2014_RM_J035250.8-492809.2 (program 1062): Rvalid 290 arcsec, integrated excess 0.54 sigma, f95 0.0928
- 1084_NSC_J173609+723758 (program 1084): Rvalid 15 arcsec, integrated excess 0.16 sigma, f95 0.901
- 1084_NSC_J174442+734146 (program 1084): Rvalid 290 arcsec, integrated excess 0.37 sigma, f95 0.127
- 1084_[SPD2011]_11001 (program 1084): Rvalid 15 arcsec, integrated excess -0.19 sigma, f95 0.893'
  dim: F95 = integrated excess + 1.64 sigma (at least 1.64 sigma), fraction vs catalogue light within Rvalid
- label: Injection recovery
  value: 'input fraction 0.05: median recovery 1.50 (mean 1.54, n=268); input fraction 0.15: median recovery 1.50 (mean 1.54, n=268); input fraction 0.4: median recovery 1.50 (mean 1.54, n=268)'
  dim: exponential diffuse components (scale 60 arcsec, Abell 150) injected at offset controls in the same mosaics/masks
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD (Harvard mirror TAP, via the wave-1 muse_clusters search).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No clean ICL excess passes the frozen criteria; scoped limits within validated radii
  plot:
    mode: line
    x_label: Injected diffuse flux as fraction of cluster catalogue flux
    y_label: Median recovered fraction
    y_ref: 1.0
    series:
    - label: "All control injections"
      color: "#257de0"
      points:
      - [0.05, 1.497, 0.0]
      - [0.15, 1.497, 0.0]
      - [0.4, 1.497, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the public bucket products.'
  data_inputs: 'Public Roman bucket L3 coadd sky cells (range-fetched, not retained) and wave-1 merged L4 catalogues; SIMBAD positions via wave-1 search'
---

## What was measured

Masked radial surface-brightness profiles of diffuse light around 19 known
clusters: Abell 3128 (program 1061, centre RA 52.7347, Dec -52.4720) as the
primary, plus the wave-1 matched set (every distinct SIMBAD galaxy-cluster
name within 180 arcsec of a wave-1 muse_clusters v3 candidate, deduplicated:
14 in program 1049 COSMOS, 1 in 1062, 3 in 1084). The rules, bins, masks,
backgrounds, controls and pass criterion were written to a dated file before
any profile was measured (amendments A1-A2 in the attached rules; A1 replaced
a single-cell design with a stitched mosaic after geometry checks showed
centre-to-edge distances of only 6-114 arcsec, before any surface brightness
was measured).

Images are public L3 F158 sky-cell coadds (MJy/sr, 0.055 arcsec/pix),
assembled per program into a mosaic by assigning each 0.55-arcsec superpixel
to its nearest tile centre (no double counting across overlapping tiles).
Catalogue sources from the wave-1 merged L4 catalogue are masked with
magnitude-grown radii (30 arcsec for m<17 down to 3 arcsec for m>=24);
masked and coverage fractions are reported per radial bin. Background is the
weighted median in a local annulus (320-450 arcsec for the matched clusters,
550-700 arcsec for Abell 3128) in the same mosaic. Errors per bin are the
scatter of eight offset control centres (45-degree ring inside the mosaic)
given their own annulus backgrounds — i.e. they include flat-field/coadd
systematics empirically, not photon noise alone. Quadrant (rotated-annulus)
profiles test azimuthal consistency. A second filter (F062, or F106 in
program 1084) was measured for Abell 3128 and for clusters with positive F158
integrated excess. Each profile rests on one-visit L3 coadds per tile/filter
(visit ids and exposure times are in the tables bundle); because no faint
point source is claimed from a single exposure, the predecessor-exposure
latent-image test does not apply, and saturated-star halos are handled by the
bright-source masks and quadrant check (diffraction spikes are not modelled —
stated limitation).

## Result per cluster

Frozen pass criterion: integrated excess within the validated radius
Rvalid (contiguous bins with coverage at least 0.6, masked fraction at most
0.5 and at least two valid controls) exceeding 3 sigma; at least two inner
bins above 2 sigma; positive integrated excess in at least 3 of 4 quadrants;
and a positive second-filter integrated excess where a second-filter profile
was measured. 1 of 19 clusters pass.

Passing clusters and measured diffuse fractions within Rvalid (claimed only under the frozen >=2-or-primary rule; see claim for the single-pass cautions — flat profile, quadrant dominance and blue excess colour for the one passer):
- 1049_[KLI2012]_490 (program 1049): Rvalid 290 arcsec, integrated excess 6.06 sigma, frac 0.532

Non-passing clusters and 95% diffuse-fraction limits within Rvalid:
- Abell3128 (program 1061): Rvalid 450 arcsec, integrated excess 1.84 sigma, f95 0.0448
- 1049_AK3_J095940.32+023112 (program 1049): Rvalid 290 arcsec, integrated excess 4.31 sigma, f95 0.741
- 1049_HIROCS_J100103.2+024546 (program 1049): Rvalid 290 arcsec, integrated excess 1.34 sigma, f95 0.856
- 1049_XMMXCS_J100012.3+021246.7 (program 1049): Rvalid 290 arcsec, integrated excess 1.07 sigma, f95 0.145
- 1049_[FGH2007]_84 (program 1049): Rvalid 290 arcsec, integrated excess 1.56 sigma, f95 0.127
- 1049_[KLI2012]_112 (program 1049): Rvalid 290 arcsec, integrated excess -0.12 sigma, f95 0.325
- 1049_[KLI2012]_1216 (program 1049): Rvalid 290 arcsec, integrated excess -1.90 sigma, f95 0.194
- 1049_[KLI2012]_123 (program 1049): Rvalid 290 arcsec, integrated excess -0.61 sigma, f95 0.163
- 1049_[KLI2012]_1340 (program 1049): Rvalid 290 arcsec, integrated excess 0.47 sigma, f95 0.577
- 1049_[KLI2012]_176 (program 1049): Rvalid 290 arcsec, integrated excess 1.62 sigma, f95 0.261
- 1049_[KLI2012]_631 (program 1049): Rvalid 140 arcsec, integrated excess 1.08 sigma, f95 0.865
- 1049_[KLI2012]_681 (program 1049): Rvalid 290 arcsec, integrated excess -2.94 sigma, f95 0.0744
- 1049_[KLI2012]_9 (program 1049): Rvalid 290 arcsec, integrated excess 1.05 sigma, f95 0.673
- 1049_[KLI2012]_935 (program 1049): Rvalid 290 arcsec, integrated excess 0.03 sigma, f95 0.472
- 1062_NAME_RRB2014_RM_J035250.8-492809.2 (program 1062): Rvalid 290 arcsec, integrated excess 0.54 sigma, f95 0.0928
- 1084_NSC_J173609+723758 (program 1084): Rvalid 15 arcsec, integrated excess 0.16 sigma, f95 0.901
- 1084_NSC_J174442+734146 (program 1084): Rvalid 290 arcsec, integrated excess 0.37 sigma, f95 0.127
- 1084_[SPD2011]_11001 (program 1084): Rvalid 15 arcsec, integrated excess -0.19 sigma, f95 0.893

The first attached figure shows every masked excess profile against radius
with control-scatter errors and Rvalid marked; the tables bundle gives the
per-bin surface brightness, coverage and masked fractions, backgrounds,
quadrant fluxes, nearest m<17 star distances and valid-control counts.

## Injections and sensitivity floor

Synthetic exponential diffuse components (scale length 60 arcsec, 150 arcsec
for Abell 3128) with total flux 5%, 15% and 40% of each cluster's catalogue
light within Rvalid were added to superpixel stamps at the offset-control
centres and recovered with the identical masking (masks unchanged),
background and profile machinery: input fraction 0.05: median recovery 1.50 (mean 1.54, n=268); input fraction 0.15: median recovery 1.50 (mean 1.54, n=268); input fraction 0.4: median recovery 1.50 (mean 1.54, n=268). Recovery is therefore measured
including masked-area losses and annulus-background contamination by the
injected component itself. The control scatter (dominated by coadd/flat
systematics across tiles, not photon noise) is the effective sensitivity
floor; limits above are scoped to Rvalid, which is set by coverage/masking,
not by the cluster's full extent. For Abell 3128 (z=0.060) Rvalid of a few
hundred arcsec corresponds to a few hundred kpc; fractions are within that
radius only and are not total-cluster ICL fractions.

## Known-object, index and latent checks

Cluster identities and centres are the published wave-1 SIMBAD matches
(repeats, not new objects). The Skydex index (commit aa978173, 2026-12-12)
was queried at the Abell 3128 centre within 120 arcsec: matches are the
wave-1 galaxy-cluster search-limits entry (text) and table rows of the
low-surface-brightness dwarf candidate; no prior intracluster-light entry
exists at this centre. No source is claimed from a single date or visit
(measurements are L3 coadds; visit counts per tile are tabulated), so the
latent-image predecessor test is not applicable; bright-star proximity per
cluster is tabulated instead.

## What was not checked

- Diffraction-spike masking (spikes not modelled; quadrant check used).
- Native-pixel-level injection (injections are at superpixel level with
  masks unchanged, so native masking losses for the injected component are
  represented only through the frozen masked-area correction).
- Multi-tile photometric seams are handled by nearest-tile assignment and
  captured empirically in control scatter; no separate flat-field error
  model was fit.
- Redshift-dependent physical radii: profiles are angular; physical scales
  quoted only for Abell 3128 (z=0.060). No redshift is measured here for the
  matched clusters.
- NED/redMaPPer/SPT/ACT cluster catalogues beyond the wave-1 SIMBAD match:
  not re-queried (centres are given known clusters by construction).

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order: tile
selection from the public bucket headers, mosaic accumulation (range-fetched
L3 data blocks, released per tile; superpixel caches deleted after
injections), profile/limit computation, injections, second-filter profiles
for Abell and F158-positive clusters, and this entry's tables/figures.
