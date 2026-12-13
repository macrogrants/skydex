---
id: seven-fields-diffuse-search-20261212
name: Diffuse galaxy search in seven sky regions
short_description: A search for faint galaxies recovered known dwarfs in archival
  images
claim: No new galaxy established in 200 field interiors under the tested cuts.
claim_type: null-result
kind: diffuse galaxies
moving: false
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: '2026-12-12'
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: Central g brightness (AB mag per square arcsecond)
    y_label: Injected profiles recovered out of 200
    series:
    - label: Combined screens
      points:
      - - 24
        - 163
      - - 25
        - 165
      - - 26
        - 133
      - - 27
        - 41
credit:
  observed_by: DESI Legacy Imaging Surveys and Pan-STARRS1 collaborations
  measured_by: Local Python analysis with OpenAI Codex
  found_by: "No discovery credit claimed by Logan Jacobs. Recovered known galaxies in a bounded search. No new galaxy is claimed."
data:
  survey: Legacy Surveys and Pan-STARRS1
  release: DR10 and PS1 stack images
  usage_rules: Derived measurements only. See archive acknowledgments and terms before
    redistribution.
known_check:
  date: '2026-12-12'
  sources:
  - SIMBAD
  - NED
  - PGC
  - SMUDGes V
  - Paudel et al. 2023
  result: Known dwarfs recovered. Nearby entries are not necessarily identical to
    the peaks.
reported_to: not yet
reproduce:
  files:
  - path: findings/code/seven-fields-diffuse-search-20261212/counts.txt
    label: counts
  - path: findings/code/seven-fields-diffuse-search-20261212/injection.csv
    label: injection
  - path: findings/code/seven-fields-diffuse-search-20261212/ps.csv
    label: ps
  - path: findings/code/seven-fields-diffuse-search-20261212/reviewed.csv
    label: reviewed
  command: python findings/code/seven-fields-diffuse-search-20261212/count.py
  data_inputs: Legacy Surveys DR10 g,r,z coadds, PS1 g,r,i coadds
---

## Evidence
Two hundred field interiors returned 21 strict peaks and 53 additional faint peaks. Rotating r gave zero strict and one faint peak. Local sky subtraction used the 25 to 45 pixel annulus. Bright-star spikes survive the real screen. Nineteen positions were checked in PS1. W08 and W34 agree with Paudel et al. 2023 J135558+053633 and J022101-205913 respectively.

## Measured
The nominal area before masks and overlap was 3.28 square degrees. Grids sampled 1 or 1.048 arcseconds per pixel. Peak positions have no formal astrometric uncertainty. Each of four central brightness levels had 200 elliptical profile trials. Recovery required a peak within ten pixels, excluding pre-existing matches from the numerator.

## Inferred
Detection falls substantially at the faintest level. No distance or physical association is inferred.

## Confidence
Limited to selected coadds, simulated profiles and local visual triage. The rotation test misses shared optical artifacts. Counts do not imply a false discovery rate.

## Left out
Missing or patchy bands excluded 22 planned bricks. Single-exposure masks and full temporal splits were not tested. Pan-STARRS was checked selectively.

## Open questions
Deeper independent images could resolve the ambiguous diffuse structures and blends.

## Reproduce
Run the command above with Python 3 to reproduce the recovery curve and peak counts from the attached tables. The tables support a summary of selected fields only. The full image processing and visual triage are outside this compact reproduction.

## Corrections
Initial bounded search, December 2026.

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
