---
parent: roman-carina-orion-trapezium-quadruple-search-null
id: all-public-roman-fields
title: 'All 73 public Roman fields searched: no Trapezium-type quadruple established; two new survivors fail their own controls, one is weak'
kind: follow-up
author: '@pmcao, Ayan Mitra'
date: '2026-12-12'
summary: 'All 73 public Roman fields (209 sq deg, 1.91 million Gaia stars): 2 standard-mode survivors vs 1.13-1.80 expected from scrambles. AF4-1 (bulge) and AF14-1 (Carina) fail their own field''s controls; AF60-1 in NGC 6866 is a weak survivor, not a candidate.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, all 44 programs with public imaging exposures on
    2026-12-12; data processed and served by the Roman Science Operations Center at STScI (MAST). Astrometry: ESA Gaia DR3
    (Gaia Data Processing and Analysis Consortium). Cluster members: Hunt and Reffert (2023), through VizieR.'
  measured_by: '@pmcao and Ayan Mitra, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao and Ayan Mitra, with Claude (AI agents)'
evidence:
- label: Searched
  value: 73 fields (all 509 tiles), 209 sq deg, 14,045,055 Gaia DR3 sources, 1,910,611 eligible
- label: Standard mode, 15 arcsec
  value: 2 survivors against 1.13 (C2) and 1.80 (C3) expected; at least one control survivor in 70 and 86 percent of whole-survey
    realisations
- label: Wide mode, 30,000 AU
  value: 8 survivors against 4.57 (C2) and 2.55 (C3W) expected; 6 in Orion, where controls give a survivor in 100 and 86 percent;
    one is theta1 Ori A, B, C, E
- label: AF4-1, bulge
  value: 'own-field controls give a survivor in 50 (C2) and 50 (C3) percent of 200 realisations: not a candidate'
- label: AF14-1, Carina
  value: 'own-field controls 48 (C2) and 24 (C3W) percent of 200: not a candidate; A and B are the known double DUN 94 AB,
    three stars are vdBH 99 members'
- label: Open clusters
  value: 55 clusters; member-only rotations give 0.71 survivors per realisation over the class, at least one in 52 percent
- label: Injected quartets recovered
  value: standard 0.97 / 0.89 / 0.65 at 400 / 1,000 / 2,500 pc; wide 0.91 / 0.90 at 400 / 1,000 pc
images:
  figure: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/assets/all-public-roman-fields/real_vs_controls.webp
  figure_caption: 'Co-moving quartets (all cuts up to the common-motion test) in the real Gaia catalogue against the two scrambled
    controls, field by field, standard and wide mode. Bars: one standard deviation over control realisations.'
reproduce:
  command: 'sh findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/run_all.sh   #
    needs network access to the Roman public bucket, the Gaia archive and VizieR'
  files:
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/fields.csv
    label: 'The 73 fields: position, programs, area, Gaia counts, what the search can reach in each, real counts per mode'
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/cutflow_controls.csv
    label: Cut flow of the real catalogue against the scrambled controls, per field and mode
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/survivors.csv
    label: Quartets that pass every cut, one row per star, except the one held back
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/cluster_controls.csv
    label: Member-only scrambles of every Hunt and Reffert (2023) cluster inside the footprints
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/trials_by_field.csv
    label: Control survivor rates per field, mode and control, also at each listed survivor's chance probability
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/injections.csv
    label: 'Injected quartets: injected and recovered per field, mode and distance'
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/totals.json
    label: Totals and expected false survivors per mode and control; cluster-class sums
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/run_all.sh
    label: Commands in the order they were run
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/31_allfields_index.py
    label: Index of public Roman imaging exposures and their grouping into fields
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/32_allfields_footprints.py
    label: Detector outlines, 1 degree tiles, footprint masks
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/33_allfields_gaia.py
    label: Gaia DR3 download per tile (archive TAP, two jobs at a time)
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/34_allfields_search.py
    label: The search, the scrambled controls and the injections, tile by tile
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/35_allfields_summary.py
    label: Tables of the extended search
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/37_allfields_driver.py
    label: Runs each field when its Gaia tiles are on disk, under the machine's load limit
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/41_allfields_trials.py
    label: Control survivor rates over everything searched
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/42_cluster_controls.py
    label: Scrambles that move only a cluster's own members
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/45_gated_queue.py
    label: Starts hand-queued steps under the load limit
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/47_launch.py
    label: Starts one detached job under nice and single-threaded libraries
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/48_skydex_followup_final.py
    label: Assembles this follow-up from the tables
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/allfields.py
    label: 'Library of the extension: tiles, masks, catalogue, pair rules, cut flow'
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/quartets.py
    label: The cuts (unchanged from the parent entry)
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/tlib.py
    label: Tangent-plane and image helpers
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/vz.py
    label: VizieR access
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/qlog.py
    label: Logged public queries
  - path: findings/followups/roman-carina-orion-trapezium-quadruple-search-null/code/all-public-roman-fields/10_audit.py
    label: Catalogue audit of a list of targets
  data_inputs: 'Public only: Roman WFI calibrated exposures and their index (the Roman public bucket at MAST), Gaia DR3 (ESA
    archive TAP), Hunt and Reffert 2023 and other catalogues through VizieR. No account or key.'
---

## Findings

**Result.** The parent entry searched two Roman fields. Here the same cuts are run on all 73 public Roman imaging fields. In the standard mode (15 arcsec) 2 quartets pass every cut, against 1.13 (C2) and 1.80 (C3) expected from scrambled catalogues. In the wide mode (30,000 AU) 8 pass, against 4.57 (C2) and 2.55 (C3W), 6 of them in Orion. Two of the survivors, AF4-1 in the bulge field and AF14-1 in the Carina field, are in fields whose own controls give a survivor in far more than 5 percent of realisations. By the rule fixed before the search they are not candidates. No Trapezium-type quadruple is established in any public Roman field.

**What was searched.**
- Every imaging exposure in the public Roman archive index on 2026-12-12: 44 programs, grouped into 73 fields, 209 square degrees inside detector outlines (509 sky tiles of 1 degree, all searched).
- 14,045,055 Gaia DR3 sources lie inside the outlines; 1,910,611 are eligible: five- or six-parameter solution and parallax over error of at least 5.
- Cuts as in the parent entry: four eligible stars with all six separations from 0.7 to 15 arcsec, largest over smallest at most 3 (or 4 with no close pair), size at most 30,000 AU, one parallax and proper motion within the errors (chi-squared for 9 degrees of freedom, 2 km/s allowed), no other co-moving star within 2.5 group radii, chance probability below 1e-3.
- Wide mode: the 15 arcsec limit replaced by 30,000 AU at the quartet's own distance (cap 80 arcsec), in 72 fields, all but the bulge.
- Controls per field: C2 shuffles the astrometry among stars of similar magnitude within 5 arcmin cells; C3 moves every star by 20 to 60 arcsec (C3W: 100 to 250 arcsec, wide mode). At least 50 realisations in every field and mode; 200 in each field with a survivor (fields 4, 14, 15 and 60).

**Counts against the controls.**
- Standard mode: 318 co-moving quartets, 7 isolated, 2 survivors. Over the 50 realisations common to all fields, the whole survey gives at least one control survivor in 70 (C2) and 86 (C3) percent, and at least two in 26 and 62 percent.
- Wide mode: 669,414 co-moving quartets (most in Orion), 18 isolated, 8 survivors. In Orion the controls give 3.75 (C2) and 1.90 (C3W) survivors per realisation and at least one in 100 and 86 percent of 200, so the 6 Orion quartets are not candidates. One of them is theta1 Ori A, B, C, E, the known system, found without being looked for.
- Injected quartets (10,649 in fields 1, 4, 8, 9, 15, 22, 25, 29) are recovered at 0.97, 0.89 and 0.65 at 400, 1,000 and 2,500 pc in the standard mode, and at 0.91 and 0.90 at 400 and 1,000 pc in the wide mode.

**AF4-1, bulge field (program 1054), standard mode. Not a candidate.**
- Centroid RA 266.94468, Dec -30.56106. A Gaia DR3 4056012843464619648 G 14.18; B Gaia DR3 4056012877824356352 G 15.77; C Gaia DR3 4056012839122196608 G 15.78; D Gaia DR3 4056012843443956736 G 16.75. Parallaxes 0.35 to 0.40 mas (placed at 2,350 pc, as the cuts do for mean parallaxes of 0.35 to 0.50 mas). Separations 3.3 to 9.2 arcsec, chi-squared 14.4 for 9, chance probability 5.4e-07.
- The bulge field's own controls (200 realisations each): a survivor in 50 (C2) and 50 (C3) percent, 0.64 and 0.65 per realisation. The field has 291,980 eligible stars, mostly foreground disc stars in a crowded line of sight.
- Not in the Washington Double Star catalogue, the Multiple Star Catalog, Abt and Corbally (2000) or Salukvadze and Javakhishvili; no Hunt and Reffert (2023) cluster member within 30 arcsec; no SIMBAD identifier for any of the four stars.

**AF14-1, Carina field (program 1059), wide mode. Not a candidate.**
- Centroid RA 159.68966, Dec -59.17651. A Gaia DR3 5350588691660896128 G 4.06; B Gaia DR3 5350588691654545792 G 8.02; C Gaia DR3 5350588726014294272 G 11.02; D Gaia DR3 5350588691654551296 G 14.33. Parallaxes 2.22 to 2.30 mas (446 pc). Separations 14.6 to 43.2 arcsec (to 19,300 AU), chi-squared 5.8 for 9, chance probability 8.5e-05. RUWE of A 1.97.
- The Carina field's own wide-mode controls (200 realisations each): a survivor in 48 (C2) and 24 (C3W) percent.
- A and B are the known visual double DUN 94 AB (WDS 10387-5911; A is t2 Car, B is HD 92398; 14.6 arcsec in 2025), which the parent entry already lists among the catalogued doubles of the Carina image. C and D are added here. A, B and D are listed members of the open cluster vdBH 99 (Hunt and Reffert 2023 probabilities A 0.55, B 0.75, D 1.00); C is not listed.

**Open clusters as a class.** 55 Hunt and Reffert (2023) objects have at least 20 listed members inside the searched footprints. Moving only each cluster's members, at least 200 realisations per cluster and control: rotating members about the cluster centre gives 0.71 standard-mode survivors with at least two members per realisation over the class, at least one in 52 percent; with kinematically selected non-listed stars added, 0.82 and 57 percent; permuting member positions, 0.71 and 67 percent. Clusters are where chance co-moving quartets concentrate.

**AF60-1, open cluster NGC 6866 (field 60), standard mode. Weak survivor, not a candidate.** It is the second standard-mode survivor (and also one of the 8 wide-mode survivors) and it passes its own field's controls (a survivor in 1 (C2) and 2 (C3) percent of 200 realisations). It is not claimed: three of its stars are listed members of a 0.4-0.8 Gyr open cluster, and the fourth (B) is not listed and its proper motion differs from A's by 0.80 mas/yr (5.4 km/s), 3.75 sigma after the error inflation measured on known pairs at similar separation and magnitude; three brighter members lie just outside the isolation radius; the trials factor puts a control as good in 3.5 to 12.5 percent of survey realisations; and the cluster class already gives 0.71 chance survivors per realisation (above). Its rows are in the field and cluster control tables.

**Checks not done.**
- Roman pixel plates of AF4-1 and AF14-1 were not made. The search is in Gaia; no source rests on a single Roman date, so the latent-image test does not apply.
- El-Badry et al. (2021) wide-binary cones for AF4-1 and AF14-1: not checked (the mirror used returned "database not reachable" for its own control query on 2026-12-12).
- Wide-mode trials per survivor: Orion's control realisations run before the chance probability was recorded cannot be used for that count; the field rates above do not depend on it.
- Field names other than NGC 6866 and the bulge, Carina and Orion fields are by position.

**What the search cannot reach.** LMC and SMC members (parallax 0.02 mas); M13 below its brightest giants; the bulge beyond its foreground disc stars and in the wide mode; stars fainter than about G 17.5 at 1 to 2 kpc, pairs closer than 0.7 arcsec, stars without a five-parameter Gaia solution, and anything unresolved in Gaia. Grism and prism exposures are not used.

**Changes from the parent entry.** Eligible stars are stricter (no relaxed-parallax stars). Gaia values of all fields but Orion were rounded in the download query (positions to 1e-8 degrees, astrometry to 1e-5 mas). The C2 rate depends on where its 5 arcmin grid falls (Orion standard mode 0.40 here against 0.045 in the parent entry, same stars); rates are quoted as measured. Two faults were found and fixed while finishing: a progress print in the search and a line of the trials count read the boolean wide-mode flag of the one standard-only field (the bulge) as a mode and stopped with an error; no computation or cut changed, and the bulge tiles were searched again.

Nothing here shows that any group is bound.
