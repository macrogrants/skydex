---
parent: gaia-dr4-hr-6266
id: mathur-2026-audit
title: 'Independent re-derivation: not supported as a dark companion'
kind: audit
author: Varun Mathur (@twobitapps)
date: '2026-12-12'
summary: 'Independent re-derivation from public Gaia DR4 data: not supported as a dark companion: a luminous companion is most likely (M2 2.91 M☉ if dark; astrometry-only 3σ floor 1.84).'
repo: https://doi.org/10.5281/zenodo.25103965
evidence:
- label: Data checked
  value: 'Gaia DR3/DR4 NSS orbits, raw epoch astrometry and RVS epochs (ESA archive); the entry''s own tables; Gaia DR4 raw epoch astrometry and RVS epochs (ESA archive); scan-law alias models'
- label: Result
  value: 'not supported as a dark companion: a luminous companion is most likely (M2 2.91 M☉ if dark; astrometry-only 3σ floor 1.84).'
- label: Paper
  value: '#07 Rechecking Gaia Compact-Object Claims: No New Black Hole Among 63 Community Candidates, doi:10.5281/zenodo.25103965; #38 Raw Gaia Epochs Back the Rejection of DR4''s Ten Quarter-Year Black-Hole Candidates, doi:10.5281/zenodo.25104114'
- label: Full write-up on Skydex
  value: 'https://skydex.org/gaia-dr4-compact-object-claims-audit · https://skydex.org/gaia-dr4-quarter-year-black-hole-candidates'
---

## Findings
- **Rechecking Gaia Compact-Object Claims: No New Black Hole Among 63 Community Candidates** (paper #07): not supported as a dark companion: a luminous companion is most likely (M2 2.91 M☉ if dark; astrometry-only 3σ floor 1.84).
- **Raw Gaia Epochs Back the Rejection of DR4's Ten Quarter-Year Black-Hole Candidates** (paper #38): not tested to a verdict: the raw-epoch orbit model is inadequate (error scale 3.3); no conclusion on the claim from this note.
- Method: an independent refit of the public data, as described in the paper(s) above. "Supported" means our re-derivation reproduces the entry's key numbers; "partly supported" means the core holds but a stated conclusion does not follow at the 3σ level; it is not a judgement on the quality of the entry, which made this check possible.
- Thanks to the entry's author for posting the claim with enough detail to test it.
