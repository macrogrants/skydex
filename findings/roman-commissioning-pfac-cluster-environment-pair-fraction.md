---
id: roman-commissioning-pfac-cluster-environment-pair-fraction
name: "Roman PFAC (program 1084): close galaxy-pair fraction versus cluster environment"
short_description: "PFAC pair fraction by clustercentric radius: raw core excess is density; no randomised-z excess in any environment"
claim: "Using the wave-3 PFAC photo-z table (program 1084) with the frozen PR 819 pair definition, the close-pair fraction is measured separately inside and outside the three verified PFAC clusters ([SPD2011] 11001, NSC J173609+723758, NSC J174442+734146; jellyfish-wave centres). In the validated bright deduplicated tier (2267 sources; frozen rules attached) the raw pair rate rises toward the cores - CORE: 31 pairs on 83 galaxies (0.373 +/- 0.067 pairs per galaxy; involved fraction 0.51) against within-environment randomised-z 31.0 +/- 0.00 (excess +0.0); NEAR (180-600 arcsec): 56 pairs on 320 galaxies (0.175 +/- 0.023 pairs per galaxy; involved fraction 0.26) against within-environment randomised-z 55.7 +/- 0.56 (excess +0.3); MID (600-1800 arcsec): 134 pairs on 1136 galaxies (0.118 +/- 0.010 pairs per galaxy; involved fraction 0.19) against within-environment randomised-z 135.3 +/- 0.86 (excess -1.3); FIELD (at least 1800 arcsec from every frozen centre): 129 pairs on 728 galaxies (0.177 +/- 0.016 pairs per galaxy; involved fraction 0.28) against within-environment randomised-z 128.5 +/- 0.74 (excess +0.5) - but the excess over randomised-z controls computed within each environment is zero in CORE and within about one sigma elsewhere, and the secondary m<=22 tier agrees. The raw core-field difference is a spatial-density effect: every spatial 1.5-20 arcsec pair in CORE, NEAR and FIELD already passes the photo-z cuts (31/31, 56/56, 129/129), because the photo-z values are concentrated near 0.29 (medians 0.290-0.294 per environment) against a dz tolerance of about 0.22. With this photo-z the test therefore cannot separate true cluster pairs from projected clustered neighbours: the measured fractions and excess upper bounds are the deliverable, and no environment-dependent physical-pair enhancement or suppression is claimed. Pixel checks of all 16 CORE systems find 16 PASS-DISTINCT, 0 FAIL-SPLIT, 0 FAIL-ARTEFACT and 0 AMBIGUOUS (attached verdicts); known-group SIMBAD flags are recorded per member and no system is claimed as a new object."
claim_type: null-result
status: candidate
kind: galaxy-pair-environment-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-commissioning-pfac-cluster-environment-pair-fraction/montage16.webp
    label: "L3 F158 (left) and F106 (right) stamps for all 16 CORE-environment primary systems (red crosses = catalogue positions, sid labels), ranked by minimum separation; wide systems are truncated in the panel and completed by own-cell member zooms in the work tables"
  - src: findings/assets/roman-commissioning-pfac-cluster-environment-pair-fraction/fig_env.webp
    label: "Pairs per galaxy by environment (P21): real (points) against within-environment randomised-z and displaced-position controls (left), and real against randomised-z counts (right); the raw rate rises to the cores while the randomised-z counts match the real counts"
  crosshair: false
  fov_arcsec: 30
  scale_label: "Montage panels are per-system F158/F106 stamps of varying half-width (see attached verdicts)"
  figure: findings/assets/roman-commissioning-pfac-cluster-environment-pair-fraction/fig_real_vs_C1.webp
  figure_caption: "Real in-bin primary pairs (blue) versus within-environment randomised-z means (orange) by environment, P21 tier: the randomised-z control matches the real counts in every environment, including CORE."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- DESI DR1 (via wave-3 photo-z training)
- "[SPD2011] 11001"
- NSC J173609+723758
- NSC J174442+734146
summary_rows:
- label: Environments (frozen, angular)
  value: "CORE r<180 arcsec; NEAR 180-600; MID 600-1800; FIELD >=1800 (nearest of 3 verified PFAC cluster centres)"
  dim: "No cluster redshift is verified in the frozen centre list, so no physical radius or cluster-z window is used; r_proj uses the pair photo-z mean as in PR 819"
- label: P21 deduplicated sample by environment
  value: "CORE 83, NEAR 320, MID 1136, FIELD 728 galaxies (2267 total)"
  dim: "PR 819 P21 tier (2431 raw) with <0.5 arcsec duplicate detections collapsed; raw primary count 395, deduplicated 353"
- label: Raw pairs per galaxy (P21)
  value: "0.373 CORE vs 0.177 FIELD"
  dim: "Poisson errors only on the ratio; this raw difference is expected from the higher galaxy density in core apertures and is not a physical-pair enhancement"
- label: Excess over within-environment randomised-z
  value: "CORE +0.0 pairs; NEAR +0.3; MID -1.3; FIELD +0.5"
  dim: "200 permutations of photo-z within each environment; 95% excess upper bounds in attached env_fractions.csv (CORE about 9 pairs)"
- label: Pixel-checked CORE systems
  value: "16 systems: 16 PASS-DISTINCT, 0 FAIL-SPLIT, 0 FAIL-ARTEFACT, 0 AMBIGUOUS"
  dim: "PASS means distinct galaxies at catalogue positions, not a common redshift; known-group flags per member in attached tables"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed by the Roman Science Operations Center at STScI (MAST). Spectroscopic redshifts for the wave-3 training: DESI DR1 (NOIRLab Data Lab). Cluster centres: wave-1 cluster peaks with SIMBAD nearest ClG names (jellyfish frozen list)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084 (wave-3 photo-z table reused read-only)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Cluster-environment pair fractions measured in PFAC: raw core rate higher, randomised-z excess zero in every environment (test has no discriminating power with this photo-z)"
  plot:
    mode: scatter
    x_label: Environment (0=CORE,1=NEAR,2=MID,3=FIELD)
    y_label: In-bin primary pairs (P21 deduplicated)
    series: [{"label":"real","points":[[0, 31],[1, 56],[2, 134],[3, 129]]},{"label":"within-env randomised-z mean","points":[[0, 31.0],[1, 55.7],[2, 135.3],[3, 128.5]]}]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; step 01 verifies the wave-3 photo-z table read-only and the remaining steps rebuild every table in the bundle."
  files:
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/01_verify.py
    label: attached file 01_verify.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/02_envpairs.py
    label: attached file 02_envpairs.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/02b_diag1061.py
    label: attached file 02b_diag1061.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/03_pixel.py
    label: attached file 03_pixel.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/03b_zoom.py
    label: attached file 03b_zoom.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/03c_verdicts.py
    label: attached file 03c_verdicts.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/04_summary.py
    label: attached file 04_summary.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/05_checks.py
    label: attached file 05_checks.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/06_draft.py
    label: attached file 06_draft.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/07_figs.py
    label: attached file 07_figs.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/30_stage.py
    label: attached file 30_stage.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/diag_perenv.csv
    label: attached file diag_perenv.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/env_fractions.csv
    label: attached file env_fractions.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/minor_tables.txt
    label: attached file minor_tables.txt
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/offset_apertures.csv
    label: attached file offset_apertures.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/photlib.py
    label: attached file photlib.py
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/pixel_verdicts_checked.csv
    label: attached file pixel_verdicts_checked.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/planted.json
    label: attached file planted.json
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/secondary1061.json
    label: attached file secondary1061.json
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/simbad_log.txt
    label: attached file simbad_log.txt
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/stratified.csv
    label: attached file stratified.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/summary.txt
    label: attached file summary.txt
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/system_verdicts.csv
    label: attached file system_verdicts.csv
  - path: findings/code/roman-commissioning-pfac-cluster-environment-pair-fraction/verify.csv
    label: attached file verify.csv
---


## What was measured and why it is distinct

PR 819 (muse_galaxypairs) measured the field-wide PFAC close-pair fraction and found no excess over randomised-z controls (395 raw pairs). This entry splits the same frozen measurement by clustercentric environment around the three verified PFAC clusters, asking whether the close-pair fraction is enhanced or suppressed in cluster cores at fixed magnitude and photo-z agreement. It is distinct from the wave-2 jellyfish search (member morphology in 19 clusters, PR 746) and from muse_mergers (morphology ranking, no photo-z or environment split, PR 741). The headline answer, stated plainly: the raw pair rate per galaxy is higher in the core apertures, but at exactly the rate expected from the higher spatial density and the concentrated photo-z distribution; there is no measurable photo-z-consistent excess in any environment, and with the wave-3 photo-z this test cannot in principle separate physical cluster pairs from projected clustered neighbours (see Limits).

## Sample, environments and pair definition (frozen before counting)

Frozen rules (attached RULES.md, 2026-12-12 20:33 UTC, before any environment pair was counted) reuse the PR 819 tiers and pair definition exactly: P21 primary (z_phot 0.06-0.49, F158<=21, at least 3 colours, not a colour outlier; 2431 raw sources) and P22 secondary (m<=22; 7722 raw), pairs at 1.5-20 arcsec with r_proj<=100 kpc at the pair mean photo-z and |dz|<=2x0.086x(1+z_mean). Two stated deviations: environments are assigned per galaxy by angular separation to the nearest of the three frozen PFAC cluster centres (jellyfish-wave list, machine-copied; CORE <180, NEAR 180-600, MID 600-1800, FIELD >=1800 arcsec; pairs counted in-bin only, cross-bin pairs reported separately: 3 in P21), and <0.5 arcsec duplicate detections are collapsed before counting (P21 2431 to 2267 sources, primary pairs 395 to 353; raw counts are in the attached tables so the difference is visible). No cluster redshift is verified for these three clusters (SIMBAD Harvard TAP probes on 2026-12-12, control NGC 6543 returned, gave the ClG entries with no usable redshift column), so environments are angular, there is no cluster-z membership window, and physical core radii may differ between clusters. COSMOS (1049) clusters are excluded from the primary measurement because no validated photo-z table exists for that field; the field control is the PFAC far-field bin plus offset core-size apertures (attached offset_apertures.csv; several offsets fall off the PFAC footprint and are recorded with zero galaxies, and one retained aperture lies about 610 arcsec from a true centre and is identifiable in the table by its coordinates).

## Real against controls, per environment

Raw P21 deduplicated pairs per galaxy rise toward the centres (CORE 0.373 +/- 0.067, FIELD 0.177 +/- 0.016; involved-galaxy fractions 0.51 vs 0.28), and the full-S galaxy density confirms the core apertures are dense (980 of 54088 S sources in the three r<180 arcsec discs). Against the headline control - 200 permutations of photo-z within each environment, preserving positions, clustering and each bin marginal distribution - the excess is CORE +0.0 pairs (control 31.0), NEAR +0.3, MID -1.3, FIELD +0.5; the 95% excess upper bound in CORE is about 9 pairs on 83 galaxies. The global-permutation diagnostic and the displaced-position control (which destroys clustering; CORE mean 2.7) are in attached env_fractions.csv, as are the env by z-mean and env by theta stratified tables (no cell approaches the frozen 3.5-sigma single-cell threshold; the largest deviations are in P22 at 2.4 sigma and below and are reported, not claimed) and the per-cluster CORE breakdown (9-12 primary pairs in each of the three cores, on 26-30 galaxies each). A planted-pair code test recovers 200/200 synthetic 10-arcsec same-z pairs through the counter. The secondary m<=22 tier shows the same pattern (CORE excess -0.5 pairs against within-environment randomised-z).


## Why the randomised-z test is empty here (the central caveat)

In P21, every spatial pair at 1.5-20 arcsec passes the dz and r_proj cuts in CORE (31/31), NEAR (56/56) and FIELD (129/129), and 134/136 in MID. The photo-z medians per environment are 0.290-0.294 with IQR about 0.25-0.32, against a tolerance |dz|<=about 0.22: permuting photo-z almost never changes a pass into a fail (control sd 0.0-0.9 pairs). This is the PR 819 photo-z limitation (held-out NMAD 0.086, regression slope 0.24, permuted-z NMAD 0.094) expressed per environment: z agreement within 2U is nearly guaranteed for any two P21 galaxies, clustered or not, in cores or in the field. Consequently (a) the raw core-field pair-rate difference measures galaxy density and clustering, not physical pairing; (b) a genuine physical-pair enhancement in cores, if present at the few-pair level, is below the stated excess upper bounds and could not be isolated with this photo-z; (c) projection is uncontrolled - core apertures contain foreground and background galaxies whose photo-z agree by construction of the tolerance. Spectroscopic redshifts or a validated cluster membership window around a verified cluster redshift would be required for a sharper test; neither exists for these fields in the products searched.

## Pixel verification of the ranked CORE subset

All 16 deduplicated CORE primary systems (31 in-bin pairs; systems of 2-4 galaxies across the three clusters) were checked in L3 F158/F106 stamps, ranked by minimum separation as frozen (attached montage; own-cell member zooms for panel-truncated members are in the work tables). Verdicts: 16 PASS-DISTINCT, 0 FAIL-SPLIT, 0 FAIL-ARTEFACT, 0 AMBIGUOUS (per-system notes attached). PASS means distinct galaxies at the catalogue crosses, not a common redshift, and given the control result most of these are chance clustered projections; one CORE system (sids 2378651/2378678) is the same projected pair already listed in PR 819 and is not re-claimed. Members are multi-visit linked catalogue sources; the latent-image test is NOT_APPLICABLE for ncov_F158>=2 members and NOT_CHECKED for single-visit members (per row attached; in this CORE subset only 2 of 42 members are NOT_APPLICABLE). SIMBAD cones (Harvard TAP, 10 arcsec, control first, 2026-12-12) and Skydex index cones are attached with a KNOWN-GROUP flag on any member matched to a ClG entry; mergers-catalogue dedupe at 10 arcsec is in the attached checked table. No system is claimed here as a new object or a known-group discovery.

## Abell 3128 (1061): scope statement with numbers

A dz-consistent pair fraction for Abell 3128 is not feasible with validated products: program 1061 has no wave-3-style 5-filter photo-z table (its sample2 catalogue carries F158, one short filter and F184 only), and the PFAC-trained estimator cannot be applied to it as a validated measurement. As a clearly labelled projection-only diagnostic (attached secondary1061.json), the angular close-neighbour rate (1.5-20 arcsec, m_F158 19-23, no dz cut) is 11.88 pairs per galaxy inside r<600 arcsec of the ACT-CL J0330.9-5228 centre vs 6.29 pairs per galaxy at r>780 arcsec within the same footprint - again a density statement, with no dz, membership or physical-separation meaning. The frozen +/-3600 arcsec offset apertures contain zero galaxies (the 1061 catalogue footprint spans only about 4460x3640 arcsec), so no offset control exists for 1061; this is recorded as a failed feasibility check, not silently dropped.

## What was not checked / limits

- No cluster redshifts, distances or membership windows (see above); environment comparisons mix clusters of possibly different physical core sizes and include projected interlopers.
- FIELD here means at least 1800 arcsec from these three centres only; PFAC contains other structures, so FIELD is a far-field sample, not a certified empty field (its spatial pair rate is indeed higher than MID).
- Photo-z discriminating power is essentially nil at the frozen tolerance (above); excess upper bounds (about 9-19 pairs per environment in P21) are the quantitative deliverable, not a detection of enhancement or suppression.
- Pixel verification covers CORE systems only (16/16, by the frozen rule); NEAR, MID and FIELD systems were counted but not imaged.
- NED and VizieR were not queried (SIMBAD plus Skydex plus mergers dedupe only); SIMBAD non-matches at these magnitudes are not evidence of novelty.
- Only a minority of the 12 offset apertures land on the PFAC footprint with galaxies in P21, so the offset-aperture control is weak; the within-environment randomised-z control is the headline null.
