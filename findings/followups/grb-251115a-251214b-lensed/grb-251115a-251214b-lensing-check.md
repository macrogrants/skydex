---
parent: grb-251115a-251214b-lensed
id: grb-251115a-251214b-lensing-check
title: 'Independent pre-registered gamma-ray check: supports lensing, weakly (~3.6σ; X-ray, UV and VLT evidence not tested)'
kind: follow-up
author: Ricardo Pinho (@rpinho)
date: '2026-12-13'
summary: 'Position, GBM light curve (also per band), spectrum and delay pass bars frozen before data. Counting positional trials, an unrelated pair this good is expected 1.8e-4 times (~3.6σ; 2.5-3.6σ across variants). Gamma-ray and position only.'
repo: https://github.com/rpinho/grb-251115a-251214b-lensing-check
images:
  figure: findings/followups/grb-251115a-251214b-lensed/assets/grb-251115a-251214b-lensing-check/figure.jpg
  figure_caption: GBM CTIME light curves of 251115A (n6+n7+n8) and 251214B (n3+n4), with the best scaled and shifted copy (our reduction)
evidence:
  - label: Data checked
    value: Fermi GBM CTIME (NaI, 12-300 keV), the GBM burst catalogue and its spectral fit files, Fermi-LAT and GCN positions; 398 control bursts
  - label: Position (T1)
    value: 251214B's LAT position is 0.035° from 251115A's (r90 = 0.36°); GBM-GBM 14.8° against a combined 90% radius of 16.2°
  - label: Light curve (T2)
    value: 'scaled copy, χ² p = 0.55 (256 ms) and 0.76 (64 ms), r = 0.84, shift +0.70 s; a free stretch prefers s = 1.04, about 2σ from 1 (nominal)'
  - label: Per-band light curve (T2b, added 12-13, frozen first)
    value: 'passes in each CTIME band, 11-27 / 27-50 / 50-102 / 102-296 keV (p = 0.99 / 0.93 / 0.69 / 0.88), but 44 of the 48 chance pairs that match as well on the summed curve also pass, so it adds almost nothing'
  - label: Spectrum (T3)
    value: 'passes, weakly: Ep 75.5 vs 282 (-124/+361) keV, 1.9σ apart; 9.1% of random catalogue pairs are as close'
  - label: Chance rate (T5)
    value: '0 of 1,194 bursts dimmed to 251214B''s SNR match as well; 8 of 16,131 random pairs match light curve and spectrum together; N_exp = 1.8e-4 (~3.6σ) under the frozen rule, 1.8e-4 to 5.8e-3 (3.6σ to 2.5σ) across post-outcome variants'
  - label: Verdict
    value: SUPPORTS, weakly, under the frozen rule (gamma-ray and position only)
---

## Findings
- An independent, pre-registered check of this claim from public gamma-ray data. Tests and pass bars were frozen before any data were downloaded, and every later change is logged with its timing. Four blind referee rounds reproduced the numbers with their own code (the last three ACCEPT_WITH_EDITS, edits applied). Full report, code and referee reports: https://github.com/rpinho/grb-251115a-251214b-lensing-check (DOI 10.5281/zenodo.25153704).
- Within GBM, 251214B looks like a fainter, slightly shifted copy of 251115A, and unrelated pairs that match this well are rare. Under our frozen rule that gives about 3.6σ, and 2.5σ to 3.6σ across reasonable variants. This supports the lensing reading. It does not confirm it.
- It is lower than the 5.5-6.9σ on this entry because it tests only gamma-ray and position data. The Swift-XRT Source 4 association, the UVOT image and the VLT lens galaxy were not tested here. It is also lower than the GBM-only nulls in other follow-ups mainly because it multiplies by the number of position-coincident pairs in the GBM catalogue (0.84 for delays of 1-1000 d) and uses a random-pair light-curve rate, not only the dimmed-control rate.
- Parts of this reproduce earlier follow-ups: the light-curve fit agrees with Josh Bloom's GBM-vs-GBM reanalysis, and the dimmed-burst null agrees with Joshua Wolk's. What is new is the catalogue spectral null, the joint light-curve and spectrum rate, and the count of positional trials.
- Weak points: the spectra agree only because 251214B's Ep is poorly constrained, the delay test cannot discriminate much, and the free stretch fit prefers s = 1.04 where a lens needs s = 1.
- Credit to Cameron Buccellato for the claim and this entry, and to Josh Bloom and Joshua Wolk, whose follow-ups shaped the tests. AI agents did the analysis under my direction. Not peer-reviewed.
