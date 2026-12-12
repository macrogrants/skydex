---
id: roman-commissioning-gravitational-arc-search-limits
name: 'Roman commissioning fields: gravitational (giant) arc search around known clusters and its limits'
short_description: 'Curved tangential arcs searched in 19 known Roman-field clusters: no cluster-scale arc candidate survives'
claim: 'All 19 known clusters in Roman programs 1061, 1049, 1062 and 1084 (Abell 3128 primary, plus the distinct SIMBAD-known clusters from the wave-1 cluster search) were inspected by eye in L3 F158 coadds: full-disc mosaics (10-600 arcsec for Abell 3128, 10-180 arcsec for the others; 794 arcmin^2 coverage-weighted) plus inner-90-arcsec core panels, at a fixed arcsinh stretch. Eight field-control discs away from the clusters were inspected identically. Only two detached curved/elongated features at least 5 arcsec long were recorded in the cluster discs, and neither is a cluster-scale arc candidate: a galaxy group with diffuse tidal light south of the 1062 cluster centre, and two thin strands wrapping a catalogued background-cluster BCG projected near the Abell 3128 centre. No giant-arc candidate is claimed; the single-galaxy lens roman-j173416p731800-lens-candidate (PR 580) is excluded within 30 arcsec and is not re-claimed. Faint arcs below the stated stretch/scale, and arcs in the uncovered wedges of the chosen per-cell visits (about 3% of the nominal annulus area overall, up to 34% for one edge cluster), are not excluded.'
claim_type: null-result
status: candidate
kind: gravitational-arc-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-gravitational-arc-search-limits/fa3128_bcglow.webp
    label: 'Rejected feature FA3128-1 (Abell 3128 field, F158 left / F062 right, native resolution, 40 arcsec panel): two thin concentric curved strands wrap the SW side of the bright galaxy at lower left (catalogued BCG of the background cluster SPT-CL J0330-5228, z~0.44, projected near the Abell 3128 centre). Galaxy-centred, not a cluster arc of Abell 3128; red arrow points from the strand midpoint toward the frozen Abell centre, cyan line is the tangential direction there'
  - src: findings/assets/roman-commissioning-gravitational-arc-search-limits/f1062_group.webp
    label: 'Rejected feature F1062-1 (1062 cluster field, F158 left / F062 right): a group of bright red galaxies with diffuse connecting light ~72 arcsec south of the cluster centre; the faint curved wisp south of the group is intra-group/tidal light. The F062 panel has no coverage at the group in the chosen cell visit (white), so its colour is unmeasured. Cyan line is the tangential direction'
  crosshair: false
  fov_arcsec: 40
  survey: auto
  blink_surveys: []
  scale_label: 40 arcsec across (first panel 50 arcsec)
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Clusters inspected
  value: 19 known clusters (Abell 3128 in 1061; 14 in COSMOS 1049, 1 in 1062, 3 in 1084)
  dim: annulus 10-600 arcsec (Abell 3128) and 10-180 arcsec (others); 794 arcmin^2 coverage-weighted of 821 arcmin^2 nominal
- label: Features found by class
  value: '2 recorded in cluster discs (1 tidal/group, 1 galaxy-centred arc-like rejected); 0 candidates; controls 0 recorded'
  dim: plus 2 flagged features rejected at native zoom (no feature at position; ordinary centred galaxy)
- label: Orientation test
  value: '2 recorded features, both tangential (tau 15 and 20 deg); binomial vs uniform-random p=1/3 gives p=0.111'
  dim: n=2, so no significant tangential excess can be claimed or excluded; 0 recorded features in 8 control discs
- label: PR 580 exclusion
  value: '30 arcsec exclusion around roman-j173416p731800-lens-candidate (263.570746, +73.300260) applied; no frozen annulus intersects it'
  dim: Skydex match at that position returns only the PR 580 entry itself (query-path control)
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres and known-object checks: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No cluster-scale arc candidate; the two recorded features are tidal/group light and a BCG-centred strand system
  plot:
    mode: line
    x_label: Feature class index (0 candidate, 1 arc-like rejected, 2 tidal/group, 3 artefact/none at zoom)
    y_label: Recorded features
    y_ref: 0.5
    series:
    - label: "Cluster discs (19)"
      color: "#257de0"
      points:
      - [0, 0, 0]
      - [1, 1, 0]
      - [2, 1, 0]
      - [3, 1, 0]
    - label: "Control discs (8)"
      color: "#f47230"
      points:
      - [0, 0, 0]
      - [1, 0, 0]
      - [2, 0, 0]
      - [3, 1, 0]
reproduce:
  command: 'See attached code bundle and run_all.sh; outputs are rebuilt from the public bucket catalogues and L3 coadds (per-cell data fetched by range requests and discarded after rendering).'
  data_inputs: 'Public Roman bucket L3 F158 coadds (jellyfish per-cell visit keys) and cached L4 sample2 catalogues; SIMBAD Harvard TAP; Skydex index commit aa978173'
---

## What was searched

Nineteen known clusters inside Roman footprints: Abell 3128 (program 1061; frozen centre ACT-CL J0330.9-5228 at RA 52.7347, Dec -52.4720) and the 18 distinct SIMBAD-known clusters matched by the earlier wave-1 red-sequence cluster search (14 in COSMOS program 1049, 1 in program 1062, 3 in program 1084; centres are the wave-1 peaks). The frozen candidate annulus is 10-600 arcsec for Abell 3128 (about 12-708 kpc at the adopted member-redshift median z=0.0612, 1.18 kpc/arcsec) and 10-180 arcsec for the other clusters (kpc equivalents where SIMBAD gives a cluster redshift are tabulated in the bundle; the arcsec annulus is the frozen quantity). Eight field-control discs (radius 180 arcsec, two per program, centres more than R+300 arcsec from every frozen centre) were inspected identically. This search looks for cluster-scale lensing arcs around given clusters; it is distinct from the cluster-finding search, from the member-tail (jellyfish) search in the same clusters, from field-merger searches, and from the published single-galaxy lens roman-j173416p731800-lens-candidate (PR 580), which is excluded within 30 arcsec of (263.570746, +73.300260) and not re-claimed. No frozen annulus in fact intersects that exclusion circle (the nearest 1084 frozen centre is about 2000 arcsec away).

## Frozen rules and inspection (written before looking)

The rules file (attached) was dated and frozen before any cluster-core pixel of this search was rendered or viewed. Criteria for a candidate, all required at native-resolution zoom in two filters: length at least 5 arcsec and length/width at least 3; visibly curved concave toward the cluster centre; tangential (major axis within 30 degrees of the tangent at the feature); distance 10 arcsec to the annulus edge from the frozen centre; blue-ish colour (catalogue or pixel colour at least 0.30 mag bluer than the median bright-source colour in the same annulus); no connected companion galaxy and not centred on a galaxy (tidal/merger rejection); not a spike, saturation feature or coverage edge. Every one of the 19 cluster discs and 8 control discs was rendered in F158 (full-disc mosaic at 0.22 arcsec/pixel and inner-90-arcsec core panel at 0.11 arcsec/pixel, fixed arcsinh stretch) and inspected by eye; every flagged feature got a native-resolution two-filter zoom. One dated amendment clarifies the recording set (ordinary centred edge-on disks are not recorded as features); two further dated amendments replace the two 1049 control discs whose chosen visits covered essentially none of the disc (failed controls, reported as such). Coverage-weighted inspected cluster annulus area is 794 arcmin^2 of 821 arcmin^2 nominal.

## Features found

Two detached curved/elongated features at least 5 arcsec long were recorded in the cluster discs (full per-feature evidence in the attached tables):

- FA3128-1 (Abell 3128 field, strand midpoint RA 52.7352, Dec -52.4706, about 5 arcsec from the frozen centre at the adopted visual midpoint, tau about 15 degrees): two thin concentric curved strands in both F158 and F062 wrapping the south-west side of a bright galaxy. SIMBAD identifies that galaxy as NAME CMB2024 SPT-CL J0330-5228 BCG (rvz 0.43969), the central galaxy of a background cluster at z~0.44 projected almost exactly on the Abell 3128 centre (the ACT-CL entry for the same sky position lists rvz 0.44, while Abell 3128 foreground members are at z~0.061). The strands are centred on that galaxy, fail the frozen companion/galaxy-centred criterion (and sit at the inner edge of the annulus), and are therefore rejected as Abell 3128 cluster arcs. They may be a BCG-scale lens system in the background cluster; that is outside this search scope and is not claimed here. Attached panel 1.
- F1062-1 (1062 cluster, RA 58.2023, Dec -49.4695, r=72 arcsec, tau about 20 degrees): a group of bright red galaxies (F158 18.7-20.0, colour F062-F158 about 1.9-2.3) with diffuse connecting light and a faint curved wisp south of the group. Classed tidal/merger (group light): bright companions within 2-4 arcsec, and the F062 zoom panel has no coverage at the group in the chosen cell visit, so the colour criterion is unmeasured. Attached panel 2.

Two further flagged features did not survive native zoom: FA3128-2 (no feature at the flagged position in either filter; the Stage-B smudge was a pair of ordinary centred galaxies about 12 arcsec away) and one control-disc streak (an ordinary centred edge-on galaxy). Eight control discs yielded zero recorded features at the same recording threshold; one control (CTRL1061_1) is partial (49% coverage). No feature passes all frozen candidate criteria.

## Orientation test

For each recorded feature, tau is the angle between its major axis and the tangential direction at its position relative to the (fake, for controls) centre, folded to 0-90 degrees; random orientations give tau uniform, so one third should have tau at most 30 degrees. The two cluster-disc features have tau about 15 and 20 degrees (both tangential-ish); the binomial probability of 2 of 2 at or below 30 degrees under p=1/3 is 0.111, i.e. not significant, and with n=2 no distributional test is meaningful. Controls recorded no features, so no control tangential fraction exists. The honest statement is that detached arc-like features are rare in both samples at this stretch (2 in 19 cluster discs, 0 in 8 control discs) and the too-small sample cannot test the tangential-alignment prediction.

## Known-object and index checks

SIMBAD Harvard TAP (POST doQuery; the Abell 3128 600-arcsec control cone must-return 348 rows) 60-arcsec cones per flagged feature: FA3128-1 nearest cluster ACT-CL J0330.9-5228 at 4.5 arcsec and the BCG identification above; F1062-1 nearest galaxy-like object is the cluster NAME RRB2014 RM J035250.8-492809.2 (ClG) at 24 arcsec; FA3128-2 nearest galaxy SMH J033100.7-522850.8 at 16 arcsec; the control feature cone returned empty (recorded as not checked). Skydex index commit aa978173: FA3128-1 has one table-row match (a low-surface-brightness-galaxy candidate table row 10.9 arcsec away, no primary finding); F1062-1 and the control feature have no matches within 30 arcsec; the PR 580 control query returns only that entry, confirming the query path and the exclusion. NED and external lens catalogues (COWLS/lenscat) were not queried; no candidate rests on them.

## Latent (persistence) statement

All measurements rest on L3 sky-cell coadds stacking multiple exposures in each filter, not on a single exposure or visit, so the single-date predecessor-exposure latent test does not directly apply and is not claimed. Bright-star proximity was instead part of the artefact classification (saturated-star spikes are visible as such in the panels and several frozen discs lose core-zone sensitivity to them). If a future candidate were to rest on effectively one visit, that would need to be stated and tested; no candidate is claimed here.

## Sensitivity and limits

This is a visual search at the stated stretch and scales (0.22 and 0.11 arcsec/pixel overviews, native 0.055 arcsec/pixel zooms of flagged features). It finds no giant/cluster arc candidate in 794 arcmin^2 of coverage-weighted frozen annuli (19 clusters). It does not exclude: arcs fainter than the overview stretch at those scales; arcs in uncovered wedges of the chosen per-cell visits (3% of nominal area overall; per-cluster coverage is tabulated, worst case [KLI2012] 631 at 66% Stage-A coverage, and the 1062 cluster at 85%); arcs whose centres are offset by more than the frozen-centre ambiguity (wave-1 peaks can be tens of arcsec from the SIMBAD cluster centre; Abell 3128 has a second catalogued centre about 365 arcsec away, checked for the one Abell feature: its classification is unchanged under that centre because it is galaxy-centred either way); or galaxy-scale lenses, which are out of scope here apart from the recorded BCG-strand system. Membership/redshift information for the COSMOS clusters is incomplete in SIMBAD (seven 180-arcsec cones hit the 500-row cap before any ClG row), so kpc scales there are not adopted; the frozen arcsec annulus is unaffected.

## What was not checked

- NED, COWLS/lenscat and other external lens catalogues: not queried (no candidate passed SIMBAD+Skydex to trigger them).
- Predecessor-exposure latent test: not applicable to multi-exposure L3 coadds as stated; no single-visit claim is made.
- Pixel aperture colours: colour was assessed from catalogue rows for matched sources; a full pixel-aperture colour measurement was frozen for candidates, and none arose (F1062-1 has no F062 coverage at the group in the chosen visit; FA3128-1 strands are uncatalogued and already rejected on geometry).
- Clusters beyond the frozen list of 19, programs beyond 1049/1061/1062/1084, and the inscribed-disc area inside 10 arcsec of each frozen centre (recorded as central, never candidates).

## Reproduce

The attached bundle contains the SIMBAD cluster script, the mosaic renderer (with the control-fix picker), the catalogue-medians, zoom, checks and feature/statistics scripts, the shared range-fetch reader, this generator's table bundler, the rules file with dated amendments and the handover note. `run_all.sh` lists the commands in order. L3 coadds are not bundled; the renderer fetches only the header and data block of each needed sky cell by range requests and discards them after rendering.
