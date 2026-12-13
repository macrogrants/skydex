---
id: roman-cluster-richness-wave1-matched
name: 'Roman commissioning fields: richness counts for 19 wave-1 matched galaxy clusters'
short_description: 'Background-subtracted richness (90/180 arcsec) for Abell 3128 + 18 SIMBAD-matched wave-1 clusters, Roman catalogues'
claim: 'Background-subtracted catalogue richness is measured for the 19 wave-1 matched clusters (Abell 3128 in program 1061 plus 18 unique SIMBAD galaxy clusters matched by the PR 700 search in programs 1049, 1062 and 1084), using the wave-1 de-duplicated Roman L3 catalogue samples, the wave-1 colour slice for each cluster (half-width 0.20 mag) and 17.0-26.5 mag F158 limits. Headline estimator: expected background from the slice fraction in a local 180-360 arcsec annulus (the wave-1 v3 annulus), errors combining annulus Poisson and the scatter of eight 1500-arcsec offset control centres. At R=180 arcsec the richnesses range from 23 to 301 members (Abell 3128: 301 ± 33; at z=0.060 with H0=70, Om0=0.3, 90/180/300 arcsec = 104/209/348 kpc). At R=90 arcsec they range from 24 to 146 and reproduce the wave-1 published excesses (median difference below 1 member). No new cluster is claimed and no centre is moved; this is a measurement follow-up to PR 700.'
claim_type: measurement
status: candidate
kind: cluster-richness-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-cluster-richness-wave1-matched/radial_profiles.webp
    label: 'Background-subtracted slice surface density vs radius for all 19 clusters (primary local-annulus estimator; bins overlapping the 180-360 arcsec annulus are biased toward zero by construction)'
  - src: findings/assets/roman-cluster-richness-wave1-matched/abell3128_rep.webp
    label: 'Centre-sensitivity stamp for Abell 3128 (program 1061, F158 coadd, +/-180 arcsec nominal): frozen representative centre; the sky-cell edge cuts the stamp (partial coverage shown); slice members in red'
  - src: findings/assets/roman-cluster-richness-wave1-matched/nsc173609_both.webp
    label: 'Centre-sensitivity stamp for NSC J173609+723758 (program 1084, F158 coadd, +/-260 arcsec): magenta crosses mark the two wave-1 duplicate-row centres'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: see figure labels
  figure: findings/assets/roman-cluster-richness-wave1-matched/radial_profiles.webp
  figure_caption: 'Background-subtracted slice surface density vs radius for all 19 clusters, primary local-annulus estimator'
coords:
  ra_deg: 52.731261
  dec_deg: -52.463051
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- roman-commissioning-galaxy-cluster-search-limits
summary_rows:
- label: Clusters measured
  value: '19: Abell 3128 (1061) + 18 unique SIMBAD names (1049: 14, 1062: 1, 1084: 3)'
  dim: 22 wave-1 matched rows (nearest SIMBAD cluster <=180 arcsec) grouped by nearest name; representative = maximum-S row per group
- label: Richness at 180 arcsec (headline, local annulus)
  value: 'Abell 3128 301 ± 33; others 23 to 208'
  dim: errors combine annulus Poisson with offset-centre scatter where >=3 valid offsets; see tables.txt for all radii and estimators
- label: Richness at 90 arcsec
  value: '24 to 146'
  dim: reproduces the wave-1 published R=90 arcsec excesses (median |difference| < 1 member; max 6.7 for NSC J173609+723758)
- label: Offset controls
  value: '8 centres at 1500 arcsec per cluster; valid offsets per cluster 2-7 of 8'
  dim: 3 clusters have fewer than 3 valid offsets (Poisson error only, flagged); offset richness scatter is included in total errors otherwise
- label: Flags
  value: 'coverage-limited at R=180: 3; centre-sensitive: 2'
  dim: coverage-limited = aperture or local-annulus sector coverage <0.75; centre-sensitive clusters were pixel-stamped (centres not moved)
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres, slices and SIMBAD nearest names: wave-1 muse_clusters matched set (PR 700 tables).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'bash code/muse_clusterrich/run_all.sh (see attached run_all.sh; 1 worker, load-gated)'
  data_inputs: 'Wave-1 muse_clusters de-duplicated sample2 catalogues and matched tables (read-only, rebuilt by the PR 700 bundle scripts); Roman L3 F158 coadds for the two centre-sensitivity stamps only (downloaded and deleted); Skydex index via code/skydex/match.py'
---

## What was measured

PR 700 (`roman-commissioning-galaxy-cluster-search-limits`) searched programs 1049, 1062 and 1084 for red-sequence cluster candidates and recovered Abell 3128 in program 1061 as a positive control, but published no per-cluster richness. This entry measures background-subtracted member counts for the matched set only: the 22 wave-1 candidate rows with a SIMBAD galaxy cluster within 180 arcsec, grouped by unique nearest SIMBAD name into 18 clusters (HIROCS J100103.2+024546, [SPD2011] 11001 and NSC J173609+723758 each had duplicate rows), plus Abell 3128 with the frozen centre RA 52.731261, Dec -52.463051 (the maximum-significance non-depth-step-suspect 1061 candidate) and slice centre 1.75. No centre is refined or corrected and no new cluster is claimed; the Skydex index check at all 19 centres (180 arcsec radius) returns 862 table-row matches in 39 findings (galaxy/link tables of other searches, plus prior cluster tables at the same positions), recorded in the work results.

Member selection is the wave-1 sample2 selection re-applied explicitly: F158 S/N at least 5, colour-partner S/N at least 3, 17.0 <= m158 <= 26.5, F158 psf_flags == 0, de-duplicated within 1.5 arcsec. Colour C1 is F062-F158 in programs 1049/1061/1062 and F106-F158 in 1084. Each cluster uses its representative wave-1 slice [cen-0.20, cen+0.20] mag. The m158 >= 17 bound means a brightest cluster galaxy brighter than 17 is not counted; richness here is a catalogue-level count inside these cuts, not a completeness-corrected membership, and the pooled fields have different depths (60 s in 1049, 307 s in 1062, 294-601 s in 1084), so cross-field values are comparable only under the stated cuts.

## Per-cluster richness

Headline radii are 90 and 180 arcsec (R500-proxy apertures in arcsec; physical radii are stated only for Abell 3128, the sole cluster with a redshift, z = 0.060, in the parent tables — 90/180/300 arcsec = 104/209/348 kpc for H0 = 70 km/s/Mpc, Om0 = 0.3). Cumulative counts at 30, 60, 90, 120, 180, 240 and 300 arcsec, the radial profile in nine bins to 500 arcsec, and both far-annulus secondary estimators are in the attached tables (`tables.txt`).

| cluster | richness R=90 arcsec | richness R=180 arcsec |
|---|---|---|
| AK3 J095940.32+023112 | 35 ± 10 | 42 ± 19 |
| HIROCS J100103.2+024546 | 37 ± 8 | 93 ± 16 |
| XMMXCS J100012.3+021246.7 | 51 ± 13 | 64 ± 27 |
| [FGH2007] 84 | 24 ± 10 | 25 ± 11 |
| [KLI2012] 112 | 41 ± 14 | 69 ± 32 |
| [KLI2012] 1216 | 40 ± 16 | 84 ± 33 |
| [KLI2012] 123 | 76 ± 24 | 135 ± 42 |
| [KLI2012] 1340 | 60 ± 20 | 56 ± 44 |
| [KLI2012] 176 | 41 ± 20 | 65 ± 45 |
| [KLI2012] 490 | 47 ± 21 | 121 ± 47 |
| [KLI2012] 631 | 107 ± 19 | 208 ± 33 |
| [KLI2012] 681 | 49 ± 17 | 89 ± 56 |
| [KLI2012] 9 | 56 ± 12 | 84 ± 21 |
| [KLI2012] 935 | 29 ± 7 | 23 ± 15 |
| Abell 3128 | 146 ± 18 | 301 ± 33 |
| NAME RRB2014 RM J035250.8-492809.2 | 55 ± 13 | 76 ± 18 |
| NSC J173609+723758 | 88 ± 76 | 97 ± 182 |
| NSC J174442+734146 | 34 ± 11 | 49 ± 38 |
| [SPD2011] 11001 | 29 ± 10 | 26 ± 35 |

Errors are total errors: annulus Poisson combined in quadrature with the standard deviation of the eight 1500-arcsec offset-control richnesses at the same radius (where at least 3 offsets are valid under the frozen coverage rules). Three clusters have only 2 valid offsets and carry Poisson errors only (flagged in the tables): HIROCS J100103.2+024546, [KLI2012] 631 and Abell 3128.

## Background estimators: why three are reported

The frozen first-pass estimator (absolute slice density in a 500-800 arcsec annulus) is the statistic wave-1 amendments A1/A2 showed failing at mosaic depth steps, and in this data it also returned NaN for the two northern-edge COSMOS clusters because their far annuli lie mostly outside the footprint. A slice-fraction version of the far annulus then failed differently: several matched COSMOS clusters lie 79-267 arcsec apart, so a 500-800 arcsec annulus contains neighbouring clusters and inflates the background fraction (negative R=180 richnesses for XMMXCS J100012.3+021246.7, [KLI2012] 1340 and [KLI2012] 176). The headline therefore uses the wave-1 v3 local annulus (180-360 arcsec, slice fraction), with sectors covered judged against the aperture total density. At R=90 arcsec this reproduces the wave-1 published excesses to a median |difference| below 1 member (largest 6.7, for the centre-sensitive NSC J173609+723758), which is the cross-check that the counting reproduces the detection statistic. The two far-annulus estimators are retained as secondary columns for every radius; their spread against the headline is the dominant systematic for the crowded/edge cases — largest at R=180 for 1049_[KLI2012] 631 (spread 283 members across the three estimators). The R=300 cumulative values and profile bins inside 180-360 arcsec use the local fraction by extrapolation and are biased toward zero where they overlap the annulus; they are reported for the profile shape, with the far-annulus profile in the tables.

## Controls and centre sensitivity

Offset controls (eight per cluster at 1500 arcsec, same selection, annuli and coverage rules) are tabulated per offset in `tables.txt`; valid offsets number 2-7 per cluster. [KLI2012] 631 is coverage-limited (local-annulus sector coverage 0.42 at the north field edge) and its three estimators span roughly 106-245 members at R=90 arcsec, so its richness should be read as an edge-affected catalogue count, not a clean membership. NSC J173609+723758 has the largest offset scatter (standard deviation about 180 members at R=180 arcsec, driven by strongly negative offsets in the structured PFAC field), so its headline 97 ± 182 at R=180 arcsec is effectively unconstrained; its R=90 value is 88 ± 76.

Centre sensitivity was tested by recomputing R=180 richness at each duplicate-row alternate centre (and, for Abell 3128, at the maximum-S centre regardless of the depth-step flag, 580 arcsec away). Two clusters exceed the frozen 1-Poisson-sigma flag: Abell 3128 and NSC J173609+723758. Pixel stamps were rendered for those two only (attached; downloads deleted after rendering) and the centres were not moved: the Abell 3128 representative-centre stamp (attached) is cut by a sky-cell edge, and within the covered part the red slice members are concentrated around the frozen centre; the alternate-centre stamp (580 arcsec away, rendered in the work results) is likewise cell-edge cut and shows slice members spread across the covered stamp without a comparable central concentration, consistent with the alternate aperture missing the cluster core — the frozen centre is retained and the alternate-centre richness (45 at R=180 arcsec) is reported as a centre-sensitivity bound, not a correction. For NSC J173609+723758 (attached stamp, both duplicate-row centres crossed in magenta, +/-260 arcsec), neither centre sits on a clear central concentration: the rep-slice (cen 0.75) members are broadly distributed over the covered part of the stamp, and a bright spiked source lies between the two crosses inside the 90-arcsec circle but offset from both; the frozen representative centre is retained, the alternate-centre R=180 richness (52 vs 97) is reported as a sensitivity bound, and the large offset scatter already flags this cluster's richness as effectively unconstrained at R=180 arcsec.

## What was not checked / failures

- Redshifts: the parent wave-1 tables give a redshift only for Abell 3128 (z = 0.060). The other 18 clusters therefore have arcsec radii only; no kpc radius, R500 estimate or mass/richness calibration is stated for them. A SIMBAD redshift query was not run in this follow-up (the brief restricted redshifts to what the parent tables give).
- Completeness: no detection completeness, luminosity-function extrapolation or pixel-level injection was measured; counts are limited to the sample2 cuts (notably m158 >= 17.0, which can exclude a bright BCG, and S/N cuts in non-uniform-depth pooled catalogues).
- [KLI2012] 631 (coverage-limited, 2 valid offsets) and NSC J173609+723758 (offset scatter larger than its richness at R=180) are reported with flags rather than dropped, per the frozen rules.
- NED/redMaPPer/SPT cluster-list cross-checks beyond the wave-1 SIMBAD matching were not run; cluster identities are inherited from PR 700.
- Latent-image test: not applicable — no single-date or single-visit source is claimed; counts pool the multi-visit L3 catalogues.

## Reproduce

`run_all.sh` lists, in order: the richness counter (cluster grouping, three background estimators, offsets, centre sensitivity, radial profiles and figure), the centre-sensitivity pixel stamps for the two flagged clusters only (L3 F158 coadds downloaded from the public bucket and deleted after rendering), the Skydex match check, and this entry generator. Rules, including dated amendments A1/A2 recording what the superseded estimators showed, are in the attached code bundle (`RULES.md`).
