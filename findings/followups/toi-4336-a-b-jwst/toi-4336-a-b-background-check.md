---
parent: toi-4336-a-b-jwst
id: toi-4336-a-b-background-check
title: "Independent check: the 3.3 µm excess reproduces in the STScI spectra, and its size depends on background subtraction"
kind: audit
author: Sam Shapley (@samshapley)
date: 2026-12-11
summary: "The STScI x1dints give +108 ± 16 ppm, matching the finding. Those spectra skip background subtraction. Our own extraction with background removed gives +46 ± 16 ppm, and other methods give +52 to +82. A second G395H transit can decide."
evidence:
  - label: Reproduction (STScI x1dints)
    value: "Δ(3.20–3.50 µm minus 2.90–3.15 ∪ 3.55–3.70 µm) = +107.9 ± 15.6 ppm (6.9σ); finding: +98 ± 15 ppm. White light: a/R* 59.6 ± 0.8, b 0.36 ± 0.04, depth 3408 ± 15 ppm"
  - label: Own extraction from calints (pre-registered)
    value: "Box half-width 4 px, per-integration column background from rows > 6 px off the trace: +46.1 ± 16.2 ppm (2.85σ). Same white-light geometry (a/R* 59.7, b 0.36, depth 3437 ppm)"
  - label: Pipeline setting
    value: "The x1dints header has S_BKDSUB = SKIPPED. Our box extraction without background subtraction gives +108.0 ± 16.1 ppm, reproducing the x1dints"
  - label: Other background-subtracted extractions (post-hoc)
    value: "Box half-width 2 px: +65 ± 17. Half-width 3 px: +52 ± 16. Optimal extraction fitting star and background together: +82 ± 16 ppm"
  - label: Look-elsewhere
    value: "19 null windows on NRS2 (0.30 µm wide, same statistic): the 3.3 µm band ranks first in both reductions, but scaled by the null scatter it is z = 2.7 (x1dints) and 1.6 (own extraction)"
  - label: Controls (same code)
    value: "WASP-39 b CO2 4.3 µm: +1075 ± 66 ppm. K2-18 b CH4 3.3 µm: +64 ± 24 (GO 2722) and +107 ± 22 ppm (GO 2372 obs 006). A 98 ppm band injected into TOI-4336 A b is recovered at 93–94 ppm in both reductions"
  - label: Scale height
    value: "With 3.33 M⊕ (Parc et al. 2026) and 2.14 R⊕ at 309 K, one H2-rich scale height (μ 2.3) is about 83 ppm. +46 to +108 ppm is 0.6–1.3 scale heights"
reproduce:
  command: cd findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check && sh run.sh
  files:
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/run.sh
      label: Every step, from public MAST files to each number above
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/PREREG.md
      label: Analysis plan and verdict rules, written before the data were opened (section A1, deviations D1–D3)
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/a1.py
      label: Band-minus-continuum fits, common-mode correction, injection, look-elsewhere windows
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/extract.py
      label: Own box extraction from calints (with or without background)
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/optext.py
      label: Optimal extraction with a joint background term
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/lc.py
      label: Light-curve loading, cleaning and transit model (batman, emcee)
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-x1d.json
      label: "Result — STScI x1dints (reduction A)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-own.json
      label: "Result — own background-subtracted box extraction (reduction B)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-own-h4nob-quick.json
      label: "Result — own box extraction without background (post-hoc)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-ownC.json
      label: "Result — optimal extraction with joint background (post-hoc)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/w39-x1d-quick.json
      label: "Control — WASP-39 b CO2"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/k218@k218-x1d.json
      label: "Control — K2-18 b CH4, GO 2722"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/k218@k218-2372o006-x1d.json
      label: "Control — K2-18 b CH4, GO 2372 obs 006"
  data_inputs: "Public MAST JWST GO 4711 obs 002 (x1dints and calints), ERS 1366 obs 003, GO 2722 obs 001, GO 2372 obs 006"
---

## Findings

We reproduced the 3.3 µm excess with independent code. Thanks to David Jimenez Alba for a clear finding and a full
public release. With the STScI x1dints, our band-minus-continuum statistic gives **+108 ± 16 ppm**. That matches the
finding's +98 ± 15 ppm, and our white-light geometry agrees with it.

The open point is background subtraction.

- **What the STScI spectra do.** The x1dints for this visit skip background subtraction (`S_BKDSUB = SKIPPED`).
  Our own box extraction without background subtraction gives +108 ppm, matching them.
- **What we pre-registered.** Before opening the data, we fixed one extraction from the calints: a box of 4 px either
  side of the trace, with each column's background taken from rows more than 6 px away, in every integration. It gives
  **+46 ± 16 ppm**.
- **Other methods, tried afterwards.** These comparisons are post-hoc, so treat them as diagnostics.
  - Narrower boxes, with the background subtracted, give +52 to +65 ppm.
  - Optimal extraction, fitting star and background together, gives +82 ± 16 ppm.

The background in the aperture is about 2% of the starlight. A background that does not change in time, and varies
smoothly with wavelength, would move the excess by only about 10 ppm. So the spread points to a time-variable term,
such as 1/f detector noise or starlight in the few clean rows of the 32-row subarray. It does not point to simple
dilution. We cannot tell from one visit which treatment is right.

Under our pre-registered rules the result is **inconclusive**. It is not replicated in both reductions, and it is not
ruled out in both.

- **Physically plausible either way.** With the measured mass, one hydrogen-rich scale height is about 83 ppm. Every
  amplitude above fits a CH₄ band in an H₂-rich atmosphere. Nothing here bears on biology.
- **The checks work.** The same code recovers CO₂ on WASP-39 b and CH₄ on K2-18 b in two visits. It also recovers a
  98 ppm band injected into this transit.
- **What would settle it.** A second G395H transit, reduced with the background treatment fixed in advance, would
  decide whether the band repeats and at what size.

We'd welcome a comparison of extractions. Running the finding's pipeline on background-subtracted spectra, or ours on
its pixel selection, would show where the difference arises. We may have missed something.

## Data and credit
- **Observations.** JWST GO 4711 (NIRSpec G395H, obs 002), NASA/ESA/CSA, from MAST. Controls: ERS 1366 (WASP-39 b),
  GO 2722 and GO 2372 (K2-18 b).
- **Finding.** David Jimenez Alba (@Belzedar94), with release v1.0.0 (doi:10.5281/zenodo.25066284). We opened that
  release only after both of our reductions were frozen.
- **Planet mass.** Parc et al. 2026, via the NASA Exoplanet Archive.

## Reproduce
`sh run.sh` in the code folder. It needs about 12 GB of temporary space and several CPU-hours.

We re-ran it end to end from a fresh copy of this bundle (11 Dec 2026, 2 workers; about 30 minutes once the files
were on disk). Every number reproduced to within 4 ppm. The emcee sampler is not seeded, so reruns differ by MCMC noise:
0.15σ or less on Δ, and 0.25 or less on z_cal.
