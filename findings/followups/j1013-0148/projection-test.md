---
parent: j1013-0148
id: projection-test
title: "Could a close pair and a more distant quasar mimic J1013−0148?"
kind: follow-up
author: "Alhwyn Geonzon (@Alhwyn) with Codex"
date: "2026-12-20"
summary: "Two simulated triangles passed the same projected distance and redshift cuts. One spanned 0.83 Mpc in 3D. The other contained a close pair and a third quasar over 3 Mpc away. J1013−0148 remains a candidate."
images:
  figure: findings/followups/j1013-0148/assets/projection-test/projection.png
  figure_caption: "Left, the observed triangle. Center and right, two DESI AbacusSummit examples at the same projected scale. Only the simulations supply 3D separations."
evidence:
  - label: "J1013−0148"
    value: "219.6 kpc maximum projected separation, 938 km/s maximum catalog difference"
  - label: "Simulated 3D spans"
    value: "0.83 and 3.39 proper Mpc"
  - label: "A and B held fixed"
    value: "42 of 3,886 comparison redshifts pass at C, or 42 of 465 within the same broad redshift bin"
reproduce:
  command: "python3 findings/followups/j1013-0148/code/projection-test/audit.py"
  data_inputs: "DESI DR1 QSO iron cumulative v0 and DESI AbacusSummit dark v4.2 complete QSO mocks 0 and 1, both Galactic caps. The included extracts support an offline calculation."
  files:
    - path: findings/followups/j1013-0148/code/projection-test/audit.py
      label: "Check the measurements and 100,000 draws per model offline with NumPy and Astropy"
    - path: findings/followups/j1013-0148/code/projection-test/README.txt
      label: "Reproduction steps and assumptions"
    - path: findings/followups/j1013-0148/code/projection-test/diagram.py
      label: "Rebuild the figure from the tables"
    - path: findings/followups/j1013-0148/code/projection-test/redshifts.csv
      label: "Three DESI sources and alternative estimates from the parent analysis"
    - path: findings/followups/j1013-0148/code/projection-test/mock_members.csv
      label: "Simulated positions, catalog redshifts and true cosmological redshifts"
    - path: findings/followups/j1013-0148/code/projection-test/mock_geometry.csv
      label: "Two simulated triangles passing the comparison cuts"
    - path: findings/followups/j1013-0148/code/projection-test/comparison.csv
      label: "Comparison DESI target IDs and redshifts at each position"
    - path: findings/followups/j1013-0148/code/projection-test/anchored.csv
      label: "All six fixed-pair tests including exact counts"
    - path: findings/followups/j1013-0148/code/projection-test/trials.csv
      label: "Survey-wide sensitivity tests across three windows"
    - path: findings/followups/j1013-0148/code/projection-test/lightcones.csv
      label: "Survey counts and mock selection comparison"
    - path: findings/followups/j1013-0148/code/projection-test/survey.py
      label: "Build the angular triangles from the source catalogs"
    - path: findings/followups/j1013-0148/code/projection-test/chance.py
      label: "Run field and fixed-pair trials"
    - path: findings/followups/j1013-0148/code/projection-test/download.py
      label: "Fetch the four public mock clustering files"
    - path: findings/followups/j1013-0148/code/projection-test/mock.log
      label: "Catalog file sizes and SHA-256 checksums"
    - path: findings/followups/j1013-0148/code/projection-test/truth.py
      label: "Extract the QSO block of the simulated input tables"
    - path: findings/followups/j1013-0148/code/projection-test/mock3d.py
      label: "Match simulated IDs and calculate three-dimensional distances"
---

## What the simulations show

A close match in redshift can hide a large separation along our line of sight. We tested this using 2,975,826 simulated quasar entries in two [DESI AbacusSummit surveys](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/AbacusSummit/dark/v4.2/). After seeing J1013−0148, we rounded its maximum projected separation and velocity difference up to 220 proper kpc and 940 km/s. We kept the original minimum separation of 5 arcseconds.

Two triangles passed across the simulated redshift range of 0.8–2.1. We used each mock's [cosmological redshifts](https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/survey/catalogs/RELEASE/mocks/AbacusSummit/OBSCON/VERSION/forfa-x.html) to recover its three-dimensional separations.

| Example | Largest projected side | Largest velocity difference | Three proper separations in 3D |
|---|---:|---:|---|
| Mock 0 at z ≈ 1.07 | 159 kpc | 832 km/s | 0.13, 0.75, 0.83 Mpc |
| Mock 1 at z ≈ 1.94 | 188 kpc | 441 km/s | 0.16, 3.27, 3.39 Mpc |

The example with the closer redshift match had the larger physical span. The two examples illustrate possible geometries. Their small number and differences in survey targeting prevent a reliable contamination estimate.

## Could another quasar fit at C?

We held A and B fixed and replaced C's redshift using DESI quasars within 5 degrees, in the same observing program and within half a magnitude of C in the r band. Of 3,886 comparison values, 42 passed the velocity cut. Restricting the pool to 1.4 ≤ z < 1.6 left the same 42 among 465 values. In 100,000 draws per model, the corresponding match counts were 1,078 and 9,054.

This test assumes a source is already visible at C's position. It cannot tell us whether C belongs to the group. The attached tables also test A and B as the possible third source. We retain the candidate designation. Independent narrow emission lines from the three host galaxies would help refine their redshifts.
