---
id: technosignature-claims-scorecard-2026
name: 'Technosignature claims, checked: 24 infrared-excess claims of December 2026 through one frozen battery'
short_description: 'December 2026 infrared-excess technosignature claims: 5 no excess, 1 secure, 9 flagged, 9 unexplained'
claim: 'One battery frozen before any claim was looked at, run on the 24 infrared-excess technosignature-framed claims found in public feeds 1-13 December 2026, gives 5 NO EXCESS, 1 natural explanation SECURE, 9 LIKELY (a soft flag only) and 9 UNEXPLAINED by contamination, the verdict 5 of 6 known debris disks also get.'
claim_type: audit
kind: technosignature-claims-audit
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-13'
viewer: data-plot
identifiers:
- doi:10.5281/zenodo.25147066
summary_rows:
- label: technosignature-framed claims (tier T)
  value: '24'
  dim: Skydex (including the literature Hephaistos A-J list), pharaouk's ELG discoveries, and five objects relayed from posts on X whose framing is not verified
- label: frozen verdicts
  value: 5 no excess · 1 secure · 9 likely · 9 unexplained
  dim: LIKELY means a soft flag fired, not that a contaminant was shown
- label: controls run first
  value: 6/6 debris disks reproduced, 5 UNEXPLAINED
  dim: 0/20 plain stars gave a false excess (W3 only, not a clean hold-out); the hot dust-obscured galaxy was flagged
- label: natural-dust claims (tier N, calibration)
  value: 1 no excess · 2 likely · 5 unexplained
- label: failed prediction
  value: Lehmann blend flag
  dim: the galaxy is missing from the Legacy catalogue and shows only in the residual image
viewer_data:
  export_pill: 11 tier-T claims with a usable deblend · AllWISE excess vs the star's own deblended excess (W3)
  plot:
    mode: scatter
    x_label: AllWISE excess chi, W3 (everything in the 6.5" beam)
    y_label: On-star excess chi, W3 (Legacy DR10 Tractor forced photometry)
    legend_pos: top-left
    series:
    - label: 'UNEXPLAINED by contamination (6)'
      color: '#e8823a'
      style: points
      points:
      - [8.5, -2.16]
      - [9.3, 11.5]
      - [11.4, 18.39]
      - [20.0, 38.17]
      - [23.3, 35.91]
      - [34.9, 82.77]
    - label: 'natural explanation LIKELY (4)'
      color: '#4a90d9'
      style: points
      points:
      - [9.9, 10.28]
      - [12.7, 15.2]
      - [17.4, 26.53]
      - [23.3, 43.51]
    - label: 'natural explanation SECURE (1)'
      color: '#7a7a7a'
      style: points
      points:
      - [5.7, 2.48]
reproduce:
  command: 'see the repository README (python scripts 01-09, pinned requirements)'
  files: []
  repo: https://github.com/rpinho/technosignature-claims-scorecard-2026
  data_inputs: 'AllWISE, Legacy Surveys DR10 (Tractor forced WISE photometry, residual images), Gaia DR3/DR4, NEOWISE, NVSS, FIRST, VLASS, LoTSS-DR2, RACS, SIMBAD; queries in the repository'
credit:
  observed_by: 'WISE/NEOWISE, Legacy Surveys, Gaia, and the radio surveys listed'
  measured_by: 'Ricardo Pinho (@rpinho), with AI agents (Claude)'
  found_by: 'Claims by Farouk Elghamry (@pharaouk), Paul Barbaste (@Paulhb7), Suazo et al. 2024 (MNRAS 531, 695), Tim Lehmann (@TiLe08), Sahin Torlakcik (@torlakciksahin) / Dyson Atlas, chiefofautism (framing not verified); tier N claims by David Jimenez Alba (@Belzedar94), Rhys Sullivan (@RhysSullivan), Hendrik (@Ginandstocks), Adam Betka (@adambetka2), Marce Coll (@MarceColl), parker-spec'
data:
  survey: AllWISE, Legacy Surveys DR10, Gaia, NEOWISE, radio surveys
  release: public archives
  usage_rules: public data
known_check:
  date: '2026-12-13'
  sources: [Skydex, pharaouk/elg-discoveries]
  result: 'Each claim is credited to its finder; per-object follow-ups are filed on the existing Skydex entries.'
reported_to: 'Zenodo, DOI 10.5281/zenodo.25147066'
---

## Evidence
- One battery (AllWISE photosphere excess, Legacy Surveys DR10 deblend, AGN and hot-DOG colours, Gaia astrometry, NEOWISE variability, radio, catalogues) was frozen before any claim was looked at. Every change after the freeze is in `AMENDMENTS.md`.
- Controls ran first: 6/6 known extreme debris disks reproduced, and 5 of 6 get UNEXPLAINED. 0/20 plain stars gave a false excess (W3 only; not a clean hold-out). The hot dust-obscured galaxy was flagged.

## Measured
| frozen verdict | n | claims |
|---|---|---|
| NO EXCESS (below the frozen 5-sigma threshold) | 5 | Hephaistos F, G, H, I, J |
| natural explanation SECURE | 1 | chief-4 |
| natural explanation LIKELY (a soft flag fired; this does not mean a contaminant was shown) | 9 | CoRoT-102631100, ELG-2, ELG-3, ELG-5, Hephaistos-A, -B, -D, Hestia-1, WISE J1258+2725 |
| UNEXPLAINED by contamination | 9 | ELG-1, ELG-4, Hephaistos-C, -E, Hestia-2, Lehmann (Gaia DR3 1376763865657488512), chief-1, -2, -3 |

Tier N (eight infrared-excess claims framed as natural dust, scored as calibration): 1 NO EXCESS, 2 LIKELY, 5 UNEXPLAINED.

## Inferred
- Post hoc, sorted by what the deblended data show: for ELG-1, ELG-4 and Hestia-2 nothing in the battery found a contaminant (ELG-4 and Hestia-2 are saturated in Legacy optical, so the residual check is uninformative for them). Warm dust is the default explanation for an excess on the star.
- The plot shows the 11 tier-T claims with a usable deblend. Not plotted: group D, where the deblend is impossible or unreliable (ELG-5, Hephaistos-C, chief-1, chief-2, CoRoT-102631100), and claims with no AllWISE excess or no star (Hephaistos F-J, ELG-2, ELG-3, WISE J1258+2725).

## Confidence
- UNEXPLAINED by contamination means the excess is real and on the star as far as these data can tell. Unexplained is not debunked, and neither is artificial. Broadband photometry cannot tell warm dust from waste heat.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) wrote the code and ran the analysis; a separate blind AI referee re-derived the numbers in two rounds.
- Conflict of interest: Ricardo Pinho wrote the Skydex vetting note #113 for the Hephaistos list.

## Left out
- The five objects relayed from posts on X (chief-1-4, WISE J1258+2725): the posts were not read, so their technosignature framing is not verified.
- The freeze covered criteria and claims, not code. D7 (the radio epoch fix that moved Hephaistos-A from SECURE to LIKELY) was made after seeing that verdict.

## Open questions
- Spectra or resolved mid-infrared imaging of the UNEXPLAINED stars would test the warm-dust reading.
- A v2 battery should include the residual-image check that missed the Lehmann galaxy.

## Reproduce
Repository https://github.com/rpinho/technosignature-claims-scorecard-2026 (scripts 01-09, `out/scorecard.csv`, `out/posthoc.csv`), Zenodo DOI 10.5281/zenodo.25147066.

## Corrections
None yet.
