---
parent: gaia-dr4-3788606324138190848-eclipse-period
id: paradigma-candidates-check
title: 'Already published: eclipsing WD + M dwarf with the same 191.245 min period (Cavalier et al. 2026); photometry reproduces'
kind: correction
author: Ricardo Pinho (@rpinho)
date: '2026-12-12'
summary: 'This star is TIC 53206761, published as an eclipsing white dwarf + cool M dwarf with P = 191.24549 min by Cavalier et al. (2026, ApJL 1009 L39). Our ZTF + Gaia check reproduces the period, timing and 2.8 mag depth.'
repo: https://github.com/rpinho/paradigma-candidates-check
images:
  figure: findings/followups/gaia-dr4-3788606324138190848-eclipse-period/assets/paradigma-candidates-check/figure.jpg
  figure_caption: ZTF and Gaia DR4 epoch photometry folded at 191.2457 min (our reduction)
evidence:
  - label: Prior identification
    value: 'Cavalier et al. 2026, ApJL 1009, L39 (doi:10.3847/2041-8213/aea69c; arXiv:2606.03850, 2026-06-02): TIC 53206761, eclipsing WD + cool M dwarf, P = 0.13280937 d = 191.24549 min'
  - label: Data checked
    value: ZTF public light curves (i, r; 67 points, 2130 d) and Gaia DR4 epoch photometry (78 points)
  - label: Period
    value: 191.246 min (ZTF), 191.2457 min (ZTF + Gaia); Gaia alone cannot separate it from its half (95.62 min) in our box search
  - label: Timing and depth
    value: 'median O-C +0.83 / +0.75 min (two halves of the baseline), range -5.4 to +3.7 min; eclipse depth 2.81 mag in Gaia G'
  - label: Ephemeris note
    value: the published T0 carried forward 2552 cycles lands 6.07 min before the parent's T0 (no significance computed)
---

## Findings
- One row of an independent, pre-registered check of three Paradigma candidates (three blind referee rounds, final ACCEPT). Full report: https://github.com/rpinho/paradigma-candidates-check (DOI 10.5281/zenodo.25137354).
- The identification is already in the literature: Cavalier et al. (2026) list this star (TIC 53206761, the same Gaia source) as an eclipsing white dwarf + cool M dwarf with the same period. SIMBAD links the Gaia ID to that paper. Credit for the identification goes to them.
- The parent's Gaia/ZTF analysis and its comparison with Gaia DR4's 25-min timescale are its own, and the search it describes was limited; nothing suggests copying. Independent confirmation of the period and depth is still useful.
- Our photometry reproduces the claim under an amended analysis: ZTF i was used (almost no g/r data survive) and timing was read by medians. No significant 25-min residual is detected after the eclipses are masked. The component types were not tested.
