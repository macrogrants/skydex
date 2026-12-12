---
parent: gaia-dr4-728670102601913728
id: photocentre-window-stress-test
kind: follow-up
title: Gaia finds little photocentre motion during the dips, with most leverage from ten transits
author: '@amritaballurkar'
date: '2026-12-12'
summary: A static blend fit to 77 Gaia transits gives a formal 0.115 mas envelope on separation times constant light fraction.
  Removing the ten small-window transits weakens it to 0.294 mas.
evidence:
- label: Parallax check
  value: 1.22972 mas from transit averages vs 1.23047 mas in the catalogue
- label: Static fit with floor and colour
  value: Δχ² = 0.39 for two additional coefficients
- label: Colour check
  value: BP−G reddens with fading across 28 visits, Spearman ρ = 0.845
plot:
  mode: scatter
  x_label: Transits retained
  y_label: Formal envelope (mas)
  series:
  - label: Both windows
    color: '#2563eb'
    style: points
    points:
    - - 77
      - 0.115
  - label: Large windows only
    color: '#059669'
    style: points
    points:
    - - 67
      - 0.294
  - label: Small windows only
    color: '#dc2626'
    style: points
    points:
    - - 10
      - 1.134
reproduce:
  command: python3 findings/followups/gaia-dr4-728670102601913728/code/photocentre-window-stress-test/photocentre.py "$(mktemp
    -d)" --fetch
  files:
  - path: findings/followups/gaia-dr4-728670102601913728/code/photocentre-window-stress-test/photocentre.py
    label: photocentre.py
  data_inputs: ESA Gaia DR4 epoch photometry and astrometry via DataLink, Gaia Collaboration / DPAC
---

## Findings

This extends David Jiménez Alba's discovery entry and earlier orbital and colour follow-ups. We joined epoch G photometry and along-scan Gaia DR4 positions by transit ID. If a constant unresolved star contributes fraction f of bright light at separation vector d, the photocentre changes by f d times (bright flux / current flux − 1). Fit its two components jointly with position, proper motion and parallax.

With a 0.1 mas noise floor per transit and a colour term, the fitted norm is 0.023 mas. Adding the longest radius of the formal joint 95% Gaussian ellipse gives 0.115 mas. That corresponds to about 2.3 mas at 5% constant light. Every fade beyond 1.185 mag uses a smaller Gaia window. Excluding those ten measurements yields 5.9 mas instead. Removing them also removes the deepest dips, so this is a leverage check. It cannot identify a window calibration error.

Sharing the entire error floor within visits leaves the refitted envelope nearly unchanged. If that correlation is real, the original independence ellipse has only 88.76% coverage under Gaussian errors. The enclosing scalar bound has no measured coverage. No static motion detection or physical companion exclusion follows. BP−G also reddens without using RP.

The script uses public ESA Gaia/DPAC [epoch astrometry](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html) and photometry. Python 3.12, NumPy 2.5.5, pandas 3.1.2, SciPy and requests. OpenAI Codex with GPT-6.3 Astra performed the analysis and assisted with drafting.
