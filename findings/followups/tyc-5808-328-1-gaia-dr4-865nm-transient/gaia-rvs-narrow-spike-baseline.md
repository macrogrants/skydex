---
parent: tyc-5808-328-1-gaia-dr4-865nm-transient
id: gaia-rvs-narrow-spike-baseline
title: "How often Gaia's spectra show narrow spikes: a matched background rate for the 865.59 nm pair"
name: "How often Gaia's spectra show narrow spikes: a matched background rate for the 865.59 nm pair"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-13'
summary: "In 546 comparable stars, one Gaia DR4 RVS epoch spectrum in 152 has an unflagged 5-sigma narrow spike. Off-core spikes in single stars run at 3.8 per 1,000, so TYC 5808-328-1 has a 0.69% chance of two; a matched pair is expected once per 60,000 such stars."
evidence:
- label: Paper
  value: "Mathur 2026, How Often Gaia's Spectra Show Narrow Spikes, https://doi.org/10.5281/zenodo.25166084"
- label: Background rate
  value: "94 unflagged narrow spikes of at least 5 sigma (published errors) in 13,869 epoch spectra of 546 stars with G = 10.5-11.5 in one DR4 sky region: one spectrum in 152 (95% interval 123-195)."
- label: Two populations
  value: "Stars with DR4 binary velocity solutions (15%) show spikes 4.6 times more often, mostly at the Ca II cores; a velocity-aligned median template removes most of them and nearly every repeat. Off-core spikes in single-star solutions (3.8 per 1,000, 2.8-5.0) survive alignment, exceed independent Gaussian noise at least 117-fold and outnumber dips 45 to 25; their origin is unknown."
- label: TYC 5808-328-1
  value: "With that rate, two or more spikes in its 32 spectra have a 0.69% chance (Poisson model); a pair as close as the measurement allows is expected once per 60,000 such stars (35,000-180,000 across the sample halves; 370,000 counting only spikes above 5.5 sigma)."
- label: Other tests
  value: "In injections the pair favours the barycentric over the spacecraft frame (conditional tail fraction 0.022). A spectroscopic binary in the sample has a 5.4-sigma spike within half a bin of 865.59 nm. 78 spectra of stars on the same detector row in the same scans show no spike."
images:
  figure: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/assets/gaia-rvs-narrow-spike-baseline/figure.webp
  figure_caption: 'Left: single-visit Gaia DR4 spectra minus each star''s median spectrum, in the barycentric frame: the two TYC 5808-328-1 spikes reported by Buccellato and a 5.4-sigma spike in a spectroscopic binary of the comparison sample. Right: rest wavelengths of the 94 unflagged narrow spikes of the comparison sample, by the origin of each star''s DR4 velocity.'
---

## Findings
- **Credit.** The spike pair was reported by Cameron Buccellato; the randomisation is Craig Vander Galien's and the same-scan controls and DR3 uncertainty note are Joshua Wolk's (Skydex follow-ups); the Venus stray-light explanation is Siam Siraji's.
- **Scope.** One sky region and one magnitude bin; the pair expectation depends on the threshold and on the size of the search that found it. Public data cannot say what the two spikes are.
- Paper: https://doi.org/10.5281/zenodo.25166084
- AI disclosure: the analysis and this text were prepared with AI assistants (Claude) under the author's direction; AI agreement is not independent confirmation.
