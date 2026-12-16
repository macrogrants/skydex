---
id: white-dwarf-escape-dynamics
name: A dynamical test of 476 proposed white dwarf escapes
batch_count: 476
short_description: "Two Milky Way models rule out a slow encounter for 63 pairs at their catalog values."
claim: "At nominal Gaia DR3 and Hunt & Reffert inputs, 63 of 476 pairs in Yan et al. (2026) cannot simultaneously come within 15 pc and 5 km/s in either of two static axisymmetric potentials for any present stellar radial velocity."
claim_type: catalog audit
kind: White dwarf kinematics
uat:
  - White dwarf stars
  - Open star clusters
moving: false
discoverer: "@mnida"
discovered_date: "2026-12-16"
viewer: figure
images:
  cutout: null
  fov_arcsec: 42
  survey: auto
  figure: findings/assets/white-dwarf-escape-dynamics/figure.png
  figure_caption: "The published straight-line selection fraction is plotted for all 476 pairs. For the circled white dwarf and Theia 3740, two necessary radial velocity ranges in MWPotential2014 are disjoint at the catalog values."
coords:
  ra_deg: 232.11595495848772
  dec_deg: -25.250916110757583
  epoch_mjd: 57388.0
identifiers:
  - "Gaia DR3 6238670310767125760"
  - "UCAC4 324-077146"
  - "APASS J152827.83-251503.0"
  - "TIC 185053274"
  - "Theia 3740"
  - "Yan et al. 2026 Table 2 row 365"
summary_rows:
  - label: "Excluded in both models"
    value: "63 of 476 pairs"
  - label: "Age-compatible subset"
    value: "16 of 109 pairs"
  - label: "Stable in ≥99% of draws"
    value: "45 of those 63"
  - label: "Illustrated pair"
    value: "Table 2, row 365"
viewer_data: {}
reproduce:
  command: "python3 findings/code/white-dwarf-escape-dynamics/replay.py --full --out wd-replay"
  files:
    - path: findings/code/white-dwarf-escape-dynamics/METHODS.md
      label: "Proof, assumptions, controls and public archive instructions"
    - path: findings/code/white-dwarf-escape-dynamics/catalog.csv
      label: "All 476 candidate pairs and dispositions"
    - path: findings/code/white-dwarf-escape-dynamics/conservation.py
      label: "Analytic test over every possible stellar radial velocity"
    - path: findings/code/white-dwarf-escape-dynamics/replay.py
      label: "Offline replay and catalog consistency tests"
    - path: findings/code/white-dwarf-escape-dynamics/requirements.txt
      label: "Python 3.12 environment"
    - path: findings/code/white-dwarf-escape-dynamics/inputs.csv
      label: "Published pairs, nominal astrometry, motions and errors"
    - path: findings/code/white-dwarf-escape-dynamics/alternate.csv
      label: "DR4 comparison data and alternative cluster distances"
    - path: findings/code/white-dwarf-escape-dynamics/members.csv
      label: "Selected cluster members and quality-filtered velocities"
    - path: findings/code/white-dwarf-escape-dynamics/witnesses.csv
      label: "154 model-specific examples of possible passages"
    - path: findings/code/white-dwarf-escape-dynamics/checks.py
      label: "Potential, force, velocity and input sensitivity checks"
    - path: findings/code/white-dwarf-escape-dynamics/orbit_audit.py
      label: "Linear reconstruction, error draws and orbit integration"
    - path: findings/code/white-dwarf-escape-dynamics/uncertainty.py
      label: "Correlated astrometric sensitivity"
    - path: findings/code/white-dwarf-escape-dynamics/clusters.py
      label: "Re-estimate cluster motion and bootstrap members"
    - path: findings/code/white-dwarf-escape-dynamics/injections.py
      label: "Synthetic launches and rotated controls"
    - path: findings/code/white-dwarf-escape-dynamics/bar.py
      label: "Optional rotating bar model for row 365"
    - path: findings/code/white-dwarf-escape-dynamics/figure.py
      label: "Recreate the figure and required velocity intervals"
    - path: findings/code/white-dwarf-escape-dynamics/limits.csv
      label: "Per-pair bounds in both potentials"
    - path: findings/code/white-dwarf-escape-dynamics/errors_1024.csv
      label: "Stability in 1024 draws per pair"
    - path: findings/code/white-dwarf-escape-dynamics/substitutions.csv
      label: "Distance, velocity scale and DR4 substitutions"
    - path: findings/code/white-dwarf-escape-dynamics/clusters.csv
      label: "Revised cluster results and member resampling"
    - path: findings/code/white-dwarf-escape-dynamics/simulation.csv
      label: "Injection and control results"
    - path: findings/code/white-dwarf-escape-dynamics/nominal.csv
      label: "Fixed-velocity integrations in both potentials"
    - path: findings/code/white-dwarf-escape-dynamics/m17.csv
      label: "Additional McMillan 2017 orbit calculation"
    - path: findings/code/white-dwarf-escape-dynamics/counts_128.csv
      label: "Joint orbital and exclusion controls by draw"
    - path: findings/code/white-dwarf-escape-dynamics/bar.csv
      label: "Optional rotating bar results"
    - path: findings/code/white-dwarf-escape-dynamics/extract.py
      label: "Rebuild nominal inputs from archive tables"
    - path: findings/code/white-dwarf-escape-dynamics/dr3.sql
      label: "Gaia DR3 ADQL query"
    - path: findings/code/white-dwarf-escape-dynamics/dr4.sql
      label: "Gaia DR4 ADQL query"
    - path: findings/code/white-dwarf-escape-dynamics/memberfetch.py
      label: "Optional network retrieval of DR4 cluster members"
    - path: findings/code/white-dwarf-escape-dynamics/raw.sha256
      label: "Original table download hashes"
    - path: findings/code/white-dwarf-escape-dynamics/protocol.md
      label: "Local protocol for orbit and simulation checks"
    - path: findings/code/white-dwarf-escape-dynamics/bound-plan.md
      label: "Local plan for combined invariant"
    - path: findings/code/white-dwarf-escape-dynamics/members-plan.md
      label: "Local plan for cluster re-estimation"
    - path: findings/code/white-dwarf-escape-dynamics/bar-plan.md
      label: "Local plan for illustrative rotating bar check"
    - path: findings/code/white-dwarf-escape-dynamics/plans.sha256
      label: "Hashes and local times for analysis plans"
  data_inputs: "Yan et al. 2026, ApJS 286, 5, Tables 1 and 2 (10.3847/1538-4365/ae8a45), VizieR J/A+A/686/A42 clusters and members, ESA Gaia DR3 and DR4 gaia_source. Offline inputs and public extraction details are attached."
credit:
  observed_by: "ESA Gaia mission, Gaia Collaboration and DPAC."
  measured_by: "Gaia Collaboration and DPAC for astrometry and velocities. Hunt & Reffert (2024) for cluster data. Yan, Miller, Zhao, Guo & Li (2026) for the original candidates and selection."
  found_by: "@mnida directed the investigation. OpenAI Codex identified the discrepancy and carried out the calculations."
data:
  survey: "Gaia"
  release: "DR3 for the primary analysis, DR4 for sensitivity checks"
  usage_rules: "Public archive measurements and derived tables. Yan et al. tables adapted under CC BY 4.0. Gaia and CDS acknowledgements and source links in METHODS.md."
known_check:
  date: "2026-12-16"
  sources:
    - "Skydex index and GitHub search, arXiv, Zenodo"
    - "OpenAlex DOI record, Semantic Scholar, OpenCitations"
    - "SIMBAD and VizieR, Sahu et al. Table A1 (arXiv:2410.10358)"
    - "Yan et al. (2026), doi:10.3847/1538-4365/ae8a45"
  result: "The objects and proposed associations are published. We found no earlier report of this specific comparison across Table 2. Priority remains uncertain. Skydex flagged nearby ZTF alerts including ZTF19abklbkn at 1 arcsec. They do not test the proposed cluster link. Some automated catalog queries and OpenAlex text searches were unavailable."
reported_to: "not yet"
---

## Evidence

We reproduced the straight-line encounter distances and speeds in all 476 rows of [Yan et al. (2026), Table 2](https://doi.org/10.3847/1538-4365/ae8a45) to within 0.00051 pc and 0.00051 km/s. At the same inputs, conservation of energy and angular momentum rules out a slow approach for 65 pairs in MWPotential2014 and 70 in a flattened logarithmic potential. The 63 common exclusions include 16 of 109 age-compatible pairs.

## Measured

The highlighted white dwarf, Gaia DR3 6238670310767125760, has parallax 19.309 ± 0.042 mas. Table 2 reports a 1.000 selection fraction for its proposed link to Theia 3740, with 0.374 pc separation and 4.501 km/s relative speed 231.740 Myr ago. Those encounter values came from a fit with a missing radial velocity.

## Inferred

In MWPotential2014, angular momentum requires a present stellar radial velocity of −105.3 to −61.8 km/s, while a conserved combination of energy and angular momentum requires −40.2 to +28.8 km/s. No velocity fits both. The exclusion persisted in 2,000 resamples of 46 Gaia DR4 cluster members, including 16 with usable velocities.

## Confidence

Of the 63 nominal exclusions, 45 recur in at least 99% of 1,024 measurement-error draws. The MW test rejected zero of 6,824 simulated escapes, and neither model rejected any corresponding verified numerical encounter in 154 tests.

## Left out

All 476 rows were retained, including repeated stars. The proof assumes smooth, static, axisymmetric gravity and test particles, so it cannot settle actual birthplaces or revise the authors’ estimated contamination rate. The other 413 rows remain unresolved by the common test.

## Open questions

Can repeated photospheric spectra corrected for gravitational redshift confirm the linear prediction of −24.26 km/s for row 365? The similar values in [Sahu et al., Table A1](https://arxiv.org/html/2410.10358v1#A1.T5) describe foreground gas.

## Reproduce

Install the attached requirements and run the command above. The attached METHODS.md gives the proof, public queries, checks and limitations of this exploratory audit. @mnida directed the investigation. OpenAI Codex identified the discrepancy and carried out the calculations.

## Corrections

None.
