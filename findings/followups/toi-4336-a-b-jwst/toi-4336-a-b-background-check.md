---
parent: toi-4336-a-b-jwst
id: toi-4336-a-b-background-check
title: "Independent check: the 3.3 µm excess reproduces in the STScI spectra"
kind: audit
author: Sam Shapley (@samshapley)
date: 2026-12-11
summary: "The STScI x1dints give +108 ± 16 ppm, matching the finding. Our background-subtracted figures (+46 ppm and others) and the conclusion that the excess size depends on background subtraction are withdrawn (12 Dec 2026, see Corrections)."
evidence:
  - label: Reproduction (STScI x1dints)
    value: "Δ(3.20–3.50 µm minus 2.90–3.15 ∪ 3.55–3.70 µm) = +107.9 ± 15.6 ppm (6.9σ); finding: +98 ± 15 ppm. White light: a/R* 59.6 ± 0.8, b 0.36 ± 0.04, depth 3408 ± 15 ppm"
  - label: Own extraction from calints (pre-registered; withdrawn 12 Dec 2026, see Corrections)
    value: "Box half-width 4 px, per-integration column background from rows > 6 px off the trace: +46.1 ± 16.2 ppm (2.85σ). Same white-light geometry (a/R* 59.7, b 0.36, depth 3437 ppm)"
  - label: Pipeline setting
    value: "The x1dints header has S_BKDSUB = SKIPPED. Our box extraction without background subtraction gives +108.0 ± 16.1 ppm, reproducing the x1dints"
  - label: Other background-subtracted extractions (post-hoc; withdrawn 12 Dec 2026, see Corrections)
    value: "Box half-width 2 px: +65 ± 17. Half-width 3 px: +52 ± 16. Optimal extraction fitting star and background together: +82 ± 16 ppm"
  - label: Look-elsewhere
    value: "19 null windows on NRS2 (0.30 µm wide, same statistic): in the x1dints the 3.3 µm band ranks first; scaled by the null scatter it is z = 2.7. (Own-extraction value withdrawn 12 Dec 2026.)"
  - label: Controls (same code)
    value: "WASP-39 b CO2 4.3 µm: +1075 ± 66 ppm. K2-18 b CH4 3.3 µm: +64 ± 24 (GO 2722) and +107 ± 22 ppm (GO 2372 obs 006). A 98 ppm band injected into TOI-4336 A b is recovered at 93 ppm in the x1dints and in our extraction without background subtraction"
  - label: Scale height
    value: "With 3.33 M⊕ (Parc et al. 2026) and 2.14 R⊕ at 309 K, one H2-rich scale height (μ 2.3) is about 83 ppm. The x1dints excess (+108 ppm) is about 1.3 scale heights"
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
      label: "Result — own background-subtracted box extraction (reduction B; withdrawn)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-own-h4nob-quick.json
      label: "Result — own box extraction without background (post-hoc)"
    - path: findings/followups/toi-4336-a-b-jwst/code/toi-4336-a-b-background-check/results/toi4336-ownC.json
      label: "Result — optimal extraction with joint background (post-hoc; withdrawn)"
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

*(12 Dec 2026: our background-subtracted extractions, the "inconclusive" verdict and the comparison we asked for here are withdrawn and removed; see Corrections.)*

- **What the STScI spectra do.** The x1dints for this visit skip background subtraction (`S_BKDSUB = SKIPPED`).
  Our own box extraction without background subtraction gives +108 ppm, matching them.
- **Physically plausible.** With the measured mass, one hydrogen-rich scale height is about 83 ppm. The +108 ppm
  excess fits a CH₄ band in an H₂-rich atmosphere. Nothing here bears on biology.
- **The checks work.** The same code recovers CO₂ on WASP-39 b and CH₄ on K2-18 b in two visits. It also recovers a
  98 ppm band injected into this transit.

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

## Corrections
- **2026-12-12: our background-subtraction result is withdrawn.** The rows we used as background held part of the
  star's own light at the slit edges, plus a column drift. So the +46 ppm figure, the other background-subtracted
  figures built the same way, and our conclusion that the size of the excess depends on background subtraction are
  withdrawn, together with the "inconclusive" verdict that rested on them. We make no new estimate here. The excess
  reproduces in the STScI spectra, as the finding says. Our apologies to David Jimenez Alba for the doubt this cast.
