---
id: fashi-alfalfa-position-dependence
name: Shared radio positions in FASHI DR2 and ALFALFA
short_description: Two radio catalogs share 9,127 positions to five decimal places
claim: 9,127 FASHI DR2 positions coincide with ALFALFA H I centers at the full published precision. Among 28,438 reciprocal velocity-matched pairs, 9,079 coincide, including 78 without an ALFALFA optical position.
claim_type: catalog audit
kind: catalog audit
uat:
- H I line emission
- Radio source catalogs
- Radio astrometry
moving: false
hunt: hi-dark-galaxies
discoverer: Wentao Li (@VictorLiwentao)
github:
- VictorLiwentao
discovered_date: '2026-12-21'
viewer: figure
images:
  cutout: null
  figure: findings/assets/fashi-alfalfa-position-dependence/figure.png
  figure_caption: The exact-coordinate fraction in reciprocal matches and the optical offsets of tied DR2 sources.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
viewer_data: {}
reproduce:
  command: python3 findings/code/fashi-alfalfa-position-dependence/reproduce.py
  files:
  - path: findings/code/fashi-alfalfa-position-dependence/analyze.py
    label: analyze.py
  - path: findings/code/fashi-alfalfa-position-dependence/audit.py
    label: audit.py
  - path: findings/code/fashi-alfalfa-position-dependence/download.py
    label: download.py
  - path: findings/code/fashi-alfalfa-position-dependence/exact.csv
    label: exact.csv
  - path: findings/code/fashi-alfalfa-position-dependence/inputs.json
    label: inputs.json
  - path: findings/code/fashi-alfalfa-position-dependence/protocol.md
    label: protocol.md
  - path: findings/code/fashi-alfalfa-position-dependence/reproduce.py
    label: reproduce.py
  - path: findings/code/fashi-alfalfa-position-dependence/results/annuli.csv
    label: annuli.csv
  - path: findings/code/fashi-alfalfa-position-dependence/results/beam_sample.csv
    label: beam_sample.csv
  - path: findings/code/fashi-alfalfa-position-dependence/results/paper_examples.csv
    label: paper_examples.csv
  - path: findings/code/fashi-alfalfa-position-dependence/results/selection.csv
    label: selection.csv
  - path: findings/code/fashi-alfalfa-position-dependence/results/tie_controls.csv
    label: tie_controls.csv
  - path: findings/code/fashi-alfalfa-position-dependence/results/ties.json
    label: ties.json
  - path: findings/code/fashi-alfalfa-position-dependence/secondary_protocol.md
    label: secondary_protocol.md
  - path: findings/code/fashi-alfalfa-position-dependence/selection.py
    label: selection.py
  repo: null
  data_inputs: FAST FASHI DR2 Tables 2 and 3, FASHI DR1 Table 2 and Arecibo ALFALFA alpha.100 code 1+2 Table 2. Public sources in download.py.
credit:
  observed_by: FAST Collaboration and the Arecibo ALFALFA team
  measured_by: FASHI and ALFALFA survey teams. Cross-catalog tests by Wentao Li with AI assistance.
  found_by: Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
data:
  survey: FASHI and ALFALFA
  release: FAST FASHI DR2 Tables 2 and 3, FASHI DR1 Table 2 and Arecibo ALFALFA alpha.100 code 1+2 Table 2. Public sources in download.py.
  usage_rules: Public archival releases. The attached tables are derived measurements.
known_check:
  date: '2026-12-22'
  sources:
  - Zhang et al. 2606.31539v3 Table 3 and 2312.06097
  - FASHI DR2 release page and Readme_Tables2-3
  - Haynes et al. 2018 ALFALFA alpha.100
  - Skydex dark galaxy reports and index
  - Barbere, An Inconclusive Two-Beam FASHI–ALFALFA Test for H I Beam Blending, public manuscript and code
  - FASHI DR2 full Table 3 matched by identifiers
  - arXiv and OpenAlex FASHI searches
  - GitHub code, issues and pull requests including macrogrants/skydex
  result: Catalog associations and the surveys are published. No prior report of the 9,127 exact positions was found in the records reviewed. Full DR2 Table 3 independently defines a sample of 28,352 associations, with 9,062 exact positions in the source tables. Some live indexes remained unavailable. Priority and mechanism remain unverified.
reported_to: not yet
---

## Plain-language summary

Two large radio catalogs give exactly the same published positions for 9,127 sources. For a gas cloud with no obvious starlight, matching those coordinates alone cannot establish that two telescopes independently located the cloud.

## Introduction

The [FASHI second release](https://arxiv.org/abs/2606.31539) and [ALFALFA](https://egg.astro.cornell.edu/alfalfa/data/) measure neutral hydrogen. While looking for possible hydroxyl interlopers in the dark-galaxy hunt, two matching separations led us to test whether identical positions are widespread.

## Methods

We fixed a separate follow-up protocol, compared the catalogs by a direct decimal join and repeated the test using spherical separations. Among pairs within 180 arcseconds and 100 km/s we kept reciprocal angular nearest neighbors and repeated the procedure for FASHI DR1. We tested displaced sky positions, eight neighboring coordinate cells and a separate northern region.

## Results

Both methods returned 9,127 identical pairs in DR2 at five decimal places in degrees, of which 9,125 remain after removing the three fields inspected when designing the test. Of the 28,438 reciprocal velocity-matched pairs, 9,079 have identical positions (31.93%), including 1,933 of 8,837 at declinations of at least 25 degrees.

| Reciprocal sample | Matched pairs | Exact positions |
|---|---:|---:|
| FASHI DR1 and ALFALFA | 3,619 | 5 |
| FASHI DR2 and ALFALFA | 28,438 | 9,079 |

DR1 records four decimal places and DR2 records five. The sky coverage also differs. At a common tolerance of 0.3 arcseconds the counts are 184 in DR1 and 9,080 in DR2. No neighboring cell reproduced an exact DR2 coincidence, and only two of the 9,127 unfiltered pairs have equal tabulated velocities.

All ten pairs printed in Zhang et al. Table 3 pass our cuts. Five are exact in the full source catalogs. Separate 3 arcminute cuts on each coordinate still give 9,079 exact pairs among 28,445 reciprocal matches. We also matched all [28,352 Table 3 associations](https://zcp521.github.io/fashi) by both IDs. Comparing the original five-decimal coordinates gives 9,062 exact pairs (31.96%), including 78 without an optical position. Our selection shares 28,233 pairs with Table 3.

Applying [Joseph Barbere’s beam-blending cuts](https://github.com/joebarbere/jansky-research/tree/bfb1b79771bfc318735bdc1cdff0607c5f2fc9ba/papers/hiblend) to the Cornell coordinates also reproduces his 22,889-pair sample size. With a 90 arcsecond limit, ALFALFA code 1 and the additional FAST quality cuts, 8,105 pairs (35.41%) have identical coordinates.

## Discussion

Of the 9,079 exact reciprocal matches, 78 lack an ALFALFA optical position and 562 are over 45 arcseconds from their listed optical counterparts. The catalog data establish positional dependence, while the mechanism and the nature of the sources remain open. Check survey metadata, independently measured radio centroids and the depth of optical images before classifying any such field as starless. We found no earlier report of the full-precision count in the sources checked. Priority remains uncertain.

## Corrections

2026-12-22 — Updated the AI assistance credit. The analysis and results are unchanged.
