---
parent: gaia-dr4-ns-candidates-10
id: mathur-2026-audit
title: 'Independent re-derivation: independent check'
kind: audit
author: Varun Mathur (@twobitapps)
date: '2026-12-12'
summary: 'Independent re-derivation from public Gaia DR4 data: supported for the lead object (M2 1.71 [1.65, 1.78] M☉, luminous companion excluded); member 5805568321200905728 see below; other members not checked.'
repo: https://doi.org/10.5281/zenodo.25103965
evidence:
- label: Data checked
  value: 'Gaia DR3/DR4 NSS orbits, raw epoch astrometry and RVS epochs (ESA archive); the entry''s own tables; Gaia DR4 raw epoch astrometry and RVS epochs (ESA archive); scan-law alias models'
- label: Result
  value: 'supported for the lead object (M2 1.71 [1.65, 1.78] M☉, luminous companion excluded); member 5805568321200905728 see below; other members not checked.'
- label: Paper
  value: '#07 Rechecking Gaia Compact-Object Claims: No New Black Hole Among 63 Community Candidates, doi:10.5281/zenodo.25103965; #38 Raw Gaia Epochs Back the Rejection of DR4''s Ten Quarter-Year Black-Hole Candidates, doi:10.5281/zenodo.25104114'
- label: Full write-up on Skydex
  value: 'https://skydex.org/gaia-dr4-compact-object-claims-audit · https://skydex.org/gaia-dr4-quarter-year-black-hole-candidates'
---

## Findings
- **Rechecking Gaia Compact-Object Claims: No New Black Hole Among 63 Community Candidates** (paper #07): supported for the lead object (M2 1.71 [1.65, 1.78] M☉, luminous companion excluded); member 5805568321200905728 see below; other members not checked.
- **Raw Gaia Epochs Back the Rejection of DR4's Ten Quarter-Year Black-Hole Candidates** (paper #38): members 6687541573416724608 (ΔBIC 31; RVS consistent) and 2820326936759269760 (ΔBIC 15) are not scan-law aliases.
- Method: an independent refit of the public data, as described in the paper(s) above. "Supported" means our re-derivation reproduces the entry's key numbers; "partly supported" means the core holds but a stated conclusion does not follow at the 3σ level; it is not a judgement on the quality of the entry, which made this check possible.
- Thanks to the entry's author for posting the claim with enough detail to test it.
