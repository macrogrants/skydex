---
id: nearby-cool-pairs-20261212
name: Two candidate cool stellar pairs
batch_count: 2
short_description: A search of nearby stars found two possible wide associations in
  southern skies
claim: The astrometry of two pairs of previously cataloged stars is consistent with
  possible wide companionship. Binding and priority remain unconfirmed.
claim_type: link
kind: candidate stellar associations
moving: false
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: '2026-12-12'
viewer: data-plot
coords:
  ra_deg: 266.8656564088982
  dec_deg: -55.22018138611539
identifiers:
- Gaia DR4 5920481579959245440
- Gaia DR4 5920481575654018304
- Gaia DR4 6651833077881311488
- Gaia DR4 6651833077876398720
viewer_data:
  plot:
    mode: scatter
    x_label: Gaia G magnitude
    y_label: Parallax (mas)
    series:
    - label: Pair 67
      points:
      - - 15.427784
        - 11.260188143768792
        - 0.022563003
      - - 19.62825
        - 11.174595253984709
        - 0.30392173
    - label: Pair 68
      points:
      - - 17.43212
        - 11.514265876987375
        - 0.061071113
      - - 18.540672
        - 11.752697509997962
        - 0.11702242
credit:
  observed_by: ESA Gaia and DPAC, 2MASS, Digitized Sky Survey
  measured_by: Gaia and 2MASS teams. Derived pair measurements by local Python analysis
    with OpenAI Codex.
  found_by: "No discovery credit claimed by Logan Jacobs. Tested possible associations between cataloged stars. The original survey teams retain object credit."
data:
  survey: Gaia Catalogue of Nearby Stars, Gaia DR4, 2MASS
  release: GCNS 2021, DR4 2017.5 reference epoch, 2MASS PSC
  usage_rules: Public archive data. Retain Gaia, DPAC, 2MASS and CDS acknowledgments
    and check redistribution terms before release.
known_check:
  date: '2026-12-12'
  sources:
  - El-Badry et al. 2018 and 2021
  - Way et al. 2026
  - Shariat et al. 2025 and 2026
  - GCNS
  - Gaia DR4 gbms_multiples
  - UCDC
  - Kervella et al.
  - WDS
  - MSC
  - SIMBAD
  - NED
  - SkyDex listing
  - Tian et al. 2020
  - SUPERWIDE tables 4 and 5
  - Reylé 2018
  result: Both pairs consist of known sources. No joint listing located within the
    checks described. Priority unresolved.
reported_to: not yet
reproduce:
  command: python3 findings/code/nearby-cool-pairs-20261212/recheck.py
  files:
  - path: findings/code/nearby-cool-pairs-20261212/recheck.py
    label: recheck.py
  - path: findings/code/nearby-cool-pairs-20261212/catalog.csv
    label: catalog.csv
  data_inputs: ESA gaiadr4.gaia_source via TAP by the four source IDs. VizieR II/246/out
    by 2MASS name.
---

## Evidence
The lead pair comprises 2MASS J17472776-5513125 and J17472890-5513271. Both are distinct in the 2MASS J image and both have quality AAA in the point-source catalog. Their positions on 1999 July 27 agree with Gaia positions propagated back to the infrared epoch within 0.035 arcsec. A brighter optical neighbor 6.17 arcsec from the primary has a very different parallax of 0.80 mas. The DSS red image is crowded and does not securely isolate the faint secondary.

The secondary lead comprises 2MASS J18035283-5653373 and J18035252-5653332. Infrared positions agree within 0.058 arcsec, but the J and H photometry of the fainter star carries confusion flags. Reylé (2018) already lists that star as an M7 candidate. NED also returns both stars in 67 under WISEA aliases and both stars in 68 under their 2MASS names. Each pairing is a hypothesis about known objects.

## Measured
Gaia DR4 ICRS positions refer to Julian epoch 2017.5. Labels A and B refer only to brightness order here. All uncertainties below are formal catalog errors, with independent errors combined in quadrature.

| Pair | Gaia DR4 A and B | Parallaxes (mas) | Gaia separation | 2MASS separation |
|---|---|---|---|---|
| 67 | 5920481579959245440 and 5920481575654018304 | 11.260 ± 0.023 and 11.175 ± 0.304 | 17.501″ | 17.481″ |
| 68 | 6651833077881311488 and 6651833077876398720 | 11.514 ± 0.061 and 11.753 ± 0.117 | 4.920″ | 4.844″ |

Only 67A has a Gaia DR4 radial velocity, +47.1 ± 4.1 km/s. The fainter member of 67 has G = 19.63 and J = 15.47. Its blue photometry has signal-to-noise 2.37. Treat its 2607 K catalog estimate as provisional. These data alone do not establish its spectral type or mass.

A separate follow-up in SDSS DR20 mwm_boss_allvisit found one visit for 68A (SDSS 111876073, MJD 60141, XCSAO −10.70 ± 5.55 km/s formal, signal-to-noise 8.3). No visit there for 68B or either member of 67. The GALAH DR3 stars and RAVE DR6 cones found no counterparts. AllWISE and CatWISE2020 recover the two 67 sources but give a separation larger than Gaia by 0.13 to 0.17 arcsec. They use overlapping observations. Crowding near A limits the use of WISE positions for orbital work.

## Inferred
At the inverse mean parallax, the projected separations are 1560 AU at 89.1 pc and 423 AU at 86.0 pc. Projecting the two velocities into one tangent plane gives 0.317 and 0.521 km/s relative transverse motion. The perspective correction uses the same assumed radial velocity for both stars, the value of A for 67 and zero for 68. Separate parallax distances give 0.341 and 0.515 km/s. Actual line-of-sight separation and relative radial velocity remain unconstrained.

A supplementary calculation for 67 uses a shared inverse-variance weighted parallax and samples the parallax and proper motion covariances. This gives about 1,554 AU and 0.319 km/s. With the single-star K-band mass relation of Mann et al. (2019, Table 6) the projected escape speed is about 0.66 km/s. An absolute relative radial speed below roughly 0.57 km/s would be necessary at those central values. Binding still depends on the unknown true separation. These supplementary calculations use the local physics.py and the original catalogs beyond the scope of the compact recheck.

## Confidence
Pair 67 has the stronger distance agreement at 0.28 combined standard deviations. Its faint member has a lower DR4 GBMS astrometric quality index of 0.304. Pair 68 differs by 1.81 standard deviations. Both have RUWE near unity. The 2MASS measurements support the identifications but cannot measure the small relative motion precisely. Gaia releases overlap. No independent confirmation of association or binding exists here. Additional checks of Tian and SUPERWIDE found no matching entries in two 120-arcsec cones. Low proper motion limits the relevance of high-motion catalogs. A repeated lookup of both identifier columns in Gaia DR4 gbms_multiples returned no rows for these stars and recovered a known positive control in group 3770831.

A post-selection check used 6131 nearby catalog stars with proper motion below 15 mas/yr and parallax between 9 and 16 mas. Requiring separation from 2 to 20 arcsec, parallax agreement within three combined errors and projected speed below 1.25 km/s yielded 308 directed matches, or 154 unique pairs. Two hundred trials moving each search position 90 to 360 arcsec in a random direction yielded 62 directed matches in total. This estimates background in a broader sample. It cannot assign a false-positive probability to these two selected pairs.

## Left out
The search began with 260308 high-quality GCNS records. Previously published links were removed in stages. The two targets were chosen after examining the data. The tests are incomplete for changed identifiers, unpublished results and other survey selection functions. No implication of a complete sample or a new individual star is intended.

## Open questions
Spatially resolved spectra and repeated precise velocities for each member could reject an association or support further orbital work. More precise parallaxes and a separate literature and catalog review are needed. A common velocity alone does not establish a bound orbit.

## Reproduce
Run the command above with Python 3.10 or later to recalculate the separations, approximate distances, relative sky speeds and parallax comparisons from the attached table. This reproduces the final measurements only. The full search, source receipts and control runs remain in the local analysis archive.

## Corrections
Initial analysis dated 2026-12-12. Follow-up measurements remain provisional.

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
