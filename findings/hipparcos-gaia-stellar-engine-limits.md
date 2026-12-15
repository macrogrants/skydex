---
id: hipparcos-gaia-stellar-engine-limits
name: Hipparcos-Gaia limits on stellar engines (Shkadov and Caplan thrusters)
batch_count: null
short_description: No unexplained stellar accelerations in 115k Hipparcos-Gaia stars; Caplan-class engines excluded only for 7 supergiants
claim: 'Of 115,346 stars in the Hipparcos-Gaia Catalogue of Accelerations, none shows a proper-motion anomaly that
  needs a stellar engine: every 5-sigma anomaly is explained by a possible companion, a catalogued double, or an
  astrometric artefact (one, HIP 30365, awaits follow-up). The 3-sigma limits on sideways acceleration fall below
  the ceiling of a Caplan (2019) jet thruster for only 7 luminous supergiants; for Sun-like stars the limits are
  10-100 times above that ceiling, and no star comes near the much weaker Shkadov mirror ceiling. Gaia DR3
  acceleration solutions (338k) and hypervelocity stars (688k preselected) add no surviving candidate.'
claim_type: null-result
kind: technosignature-null-result
moving: false

discoverer: "Troy (@troymessinger), technosignature-search project"
github: [troymessinger]
discovered_date: "2026-12-15"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null

identifiers: []

summary_rows:
  - label: HGCA stars / 5-sigma anomalies
    value: "115,346 / 28,537"
  - label: anomalies no ordinary companion explains, after cuts
    value: "8 (6 WDS doubles, 1 named B component, 1 follow-up)"
  - label: stars with limits below the Caplan ceiling
    value: "7 (OB and yellow supergiants, 0.4-3 kpc)"
    dim: "594 within 10x, 52,861 within 100x"
  - label: Caplan ceiling for the Sun / Shkadov ceiling
    value: "9.5e-10 / 3.2e-13 m/s^2"
    dim: "both scale as L/M"
  - label: Gaia DR3 smallest acceleration
    value: "3e-7 m/s^2"
    dim: "300x the Sun's Caplan ceiling: blind to engines"
  - label: hypervelocity stars, strict sample, unbound
    value: "8, all halo giants within ~1 sigma of escape speed"

viewer_data:
  export_pill: "No stellar-engine acceleration in Hipparcos-Gaia"
  plot:
    mode: scatter
    title: "Stars whose acceleration limit is within a factor of the Caplan thruster ceiling"
    x_label: "Limit / Caplan ceiling (upper bound of bin)"
    y_label: "Number of stars"
    y_log: true
    series:
      - label: "HGCA stars, parallax/error > 10, G >= 4"
        points: [[1.0, 7], [10.0, 594], [100.0, 52861]]

reproduce:
  command: "Dispatch the stellar-engines workflow (python -m pipeline.track_s.run)"
  files:
    - path: findings/code/hipparcos-gaia-stellar-engine-limits/summary.json
      label: Pipeline summary (counts, classes, best limits, candidates)
  repo: "https://github.com/troymessinger/technosignature-search/tree/614e482544f4c5ff16c31a888a6d5eea0866b2a0"
  data_inputs: "VizieR J/ApJS/254/42 (HGCA EDR3) and J/A+A/657/A7 (Kervella et al. 2022 masses); ESA Gaia Archive gaiadr3.nss_acceleration_astro; IRSA gaia_dr3_source (radial velocities) and allwise_p3as_psd; VizieR WDS and SB9. Method: docs/track_s.md; results: results/track_s/."

credit:
  observed_by: "Hipparcos and Gaia (ESA), WISE (NASA/JPL/IPAC), 2MASS"
  measured_by: "technosignature-search pipeline (pipeline/track_s/), run in GitHub Actions by AI agents (Claude) for @troymessinger"
  found_by: "Troy (@troymessinger), technosignature-search Track S"

data:
  survey: "Hipparcos, Gaia EDR3/DR3, AllWISE"
  release: "HGCA EDR3 (Brandt 2021); Gaia DR3; AllWISE"
  usage_rules: "Public archive data."

known_check:
  date: "2026-12-15"
  sources:
    - "Skydex findings (1,096 checked offline 2026-12-15): none mentions stellar engines, Shkadov or Caplan thrusters; related hypervelocity entries use Gaia DR4 (seven-hypervelocity-stars-not-from-sgr-a-star, gaia-dr4-three-halo-hypervelocity-candidates), which supersede our DR3 hypervelocity check"
    - "Literature known to us: Forgan 2013 (Shkadov thruster transit signatures); Caplan 2019 (Caplan thruster); Brandt 2021 and Kervella et al. 2022 (companion searches with the same data, not engines)"
  result: "We know of no published search that turns Hipparcos-Gaia accelerations into limits on stellar engines. This was a quick check, not a full review."

reported_to: "not yet"
---

## Evidence
- **Acceleration:** for a constant push, Gaia's proper motion minus the Hipparcos-to-Gaia mean proper motion is a x 12.4 yr. We use HGCA EDR3 proper motions and chi-squared, Gaia distances, and Kervella et al. (2022) masses.
- **Engine ceilings:** Shkadov (mirror) L/(2cM), 3.2e-13 m/s^2 for the Sun; Caplan (jets) 9.5e-10 m/s^2 for the Sun (50 light-years in 1 Myr). Both scaled by L/M with a rough mass-luminosity law.
- **Companion test:** smallest companion that gives the 3-sigma lower acceleration on an orbit of at least 25 years. Classes: possible (< half the star's mass), massive (twin or white dwarf), dark (> max(1.4 Msun, star's mass)).
- **Cuts for "unexplained":** RUWE < 1.4, no resolved companion (Kervella), no composite or white-dwarf type, G >= 4, parallax/error > 5; then WDS (10") and SB9 (5") cones.
- **Infrared:** AllWISE Ks-W3 > 0.3 or Ks-W4 > 0.5 at S/N >= 5 for mirror waste heat.
- **Hypervelocity:** Monte Carlo Galactocentric speeds against a bulge-disc-NFW potential (escape 538 km/s at the Sun), strict quality cut against spurious faint-star radial velocities, and 1 Gyr traceback to the Galactic centre, the disc and the LMC.

## Measured
- HGCA: 86,809 no anomaly; 28,497 companion possible; 12 massive companion needed; 20 dark mass needed; 8 in thruster range only because of large errors (7 have RUWE 3-20).
- Unexplained after cuts: 8. WDS doubles: HIP 110595, 57004, 39653, 10332, 16582, 13178. BD+37 1310B (a B component): rejected. HIP 30365 (Gaia DR3 3325820883581121664; 15.7 +/- 1.3 mas/yr at 2.0 kpc): needs follow-up, probably an artefact.
- Caplan-sensitive: HD 4841, HD 18391, AG Per, HD 183143, HD 186745, HD 194279, HD 195592; four show W3/W4 excess, as supergiant winds and dust usually do.
- Gaia DR3: 338,215 acceleration solutions, none in engine range; one needing > 1.4 Msun dark mass (4041697094653956736), rejected as spurious (bulge field, significance at threshold).
- Hypervelocity: 688,185 preselected; 762 unbound with p > 0.5, 74 % with |RV| > 400 km/s (spurious RVs); 8 pass the strict cut, all distant halo giants.

## Inferred
- No Caplan-class engine is pushing any of the 7 supergiants sideways; for most nearby Sun-like stars the data are 10-100 times too coarse.
- Shkadov thrusters are beyond reach of any current astrometry by more than three orders of magnitude.

## Confidence
Counts are computed. The ceilings use a rough mass-luminosity law, which matters most for the supergiants (Kervella's 43 Msun for AG Per, a B-type binary, is likely wrong). Only the sideways component is constrained.

## Left out
- Radial accelerations (needs decades of precise radial velocities).
- Stars brighter than G = 4 (Gaia systematics) and stars without Hipparcos astrometry.

## Open questions
- Gaia DR4 epoch astrometry (66 months) for a several-fold better limit.
- Follow-up of HIP 30365: Gaia neighbours within 2", SIMBAD type, Hipparcos solution type.

## Reproduce
Code: github.com/troymessinger/technosignature-search (pipeline/track_s/, workflow `stellar-engines.yml`). Results: results/track_s/summary.json and CSVs. Archive queries run in GitHub Actions.

## Corrections
None yet.
