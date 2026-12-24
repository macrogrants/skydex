---
id: three-hidden-second-supernovae
name: SN 2023vof
batch_count: 3
short_description: Three supernova names each hide a second explosion about 1 arcsec away, years earlier or later
claim: 'Three official supernova names each cover a second explosion 0.8 to 1.1 arcsec away for which we found no name of its own: July 2019 beside SN 2023vof, December 2024 beside SN 2020cnu and May 2025 beside SN 2022xlx.'
claim_type: new discovery
kind: supernova-sibling
uat:
- Supernovae
- Type Ia supernovae
- Time domain astronomy
- Catalogs
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 40
  survey: auto
coords:
  ra_deg: 24.901451
  dec_deg: 29.602713
  epoch_mjd: null
identifiers:
- SN 2023vof
- SN 2020cnu
- SN 2022xlx
summary_rows:
- label: SN 2023vof
  value: earlier explosion, July 2019
  dim: 1.1 arcsec away, 14 nights in ZTF
- label: SN 2020cnu
  value: later explosion, December 2024
  dim: 0.78 arcsec away, r = 16.6
- label: SN 2022xlx
  value: later explosion, May 2025
  dim: 0.93 arcsec away, g = 19.2
- label: expected wrong cases
  value: 0.2 of 3
  dim: our own estimate
viewer_data:
  plot:
    mode: timeseries
    x_label: Days from the first ZTF alert of each explosion
    y_label: Magnitude
    invert_y: true
    series:
    - label: July 2019 event, ZTF g
      color: '#7BC4B4'
      points:
      - [-3.02, 20.778, 0.128]
      - [0.0, 20.641, 0.142]
      - [2.97, 20.229, 0.107]
      - [5.99, 20.016, 0.158]
      - [9.02, 19.979, 0.175]
      - [15.01, 19.686, 0.104]
      - [18.0, 19.976, 0.082]
      - [21.0, 19.908, 0.056]
      - [24.02, 19.992, 0.078]
      - [24.02, 20.306, 0.087]
      - [30.01, 20.155, 0.082]
      - [32.99, 20.337, 0.081]
      - [34.96, 20.857, 0.271]
      - [44.94, 20.604, 0.224]
      - [49.99, 21.543, 0.205]
      - [50.97, 20.865, 0.168]
      - [51.98, 21.347, 0.186]
      - [57.0, 21.297, 0.26]
      - [59.99, 21.182, 0.179]
      - [62.99, 21.314, 0.253]
    - label: July 2019 event, ZTF r
      color: '#E5A08C'
      points:
      - [-3.0, 20.596, 0.137]
      - [-0.02, 20.448, 0.135]
      - [2.99, 20.329, 0.105]
      - [8.96, 20.008, 0.16]
      - [11.97, 19.978, 0.127]
      - [33.03, 20.045, 0.087]
      - [36.93, 20.573, 0.259]
      - [38.95, 20.362, 0.204]
      - [44.03, 20.721, 0.27]
      - [44.04, 20.626, 0.248]
      - [44.99, 20.144, 0.114]
      - [45.94, 20.789, 0.173]
      - [50.95, 20.49, 0.132]
      - [52.92, 21.221, 0.23]
      - [54.01, 20.553, 0.151]
      - [56.95, 20.92, 0.18]
      - [59.93, 20.764, 0.146]
      - [62.96, 20.991, 0.185]
    - label: October 2023 event (type Ia), ZTF g
      color: '#1B7F6B'
      points:
      - [0.0, 19.87, 0.088]
      - [2.0, 19.169, 0.043]
      - [3.88, 18.641, 0.044]
      - [5.91, 18.399, 0.043]
      - [9.11, 18.121, 0.041]
      - [16.85, 18.111, 0.041]
      - [18.86, 18.209, 0.041]
      - [20.84, 18.298, 0.037]
      - [23.96, 18.557, 0.049]
      - [25.87, 18.679, 0.043]
      - [27.94, 18.82, 0.044]
      - [35.0, 19.516, 0.112]
      - [57.89, 20.786, 0.214]
    - label: October 2023 event (type Ia), ZTF r
      color: '#B4472E'
      points:
      - [-1.99, 21.133, 0.25]
      - [0.08, 19.858, 0.103]
      - [1.96, 19.057, 0.052]
      - [6.06, 18.599, 0.041]
      - [9.07, 18.333, 0.043]
      - [16.95, 18.243, 0.046]
      - [18.97, 18.204, 0.04]
      - [20.89, 18.262, 0.038]
      - [25.93, 18.645, 0.049]
      - [27.94, 18.689, 0.045]
      - [34.82, 18.78, 0.063]
      - [53.8, 19.869, 0.187]
      - [57.78, 19.9, 0.106]
reproduce:
  command: null
  files:
  - path: findings/code/three-hidden-second-supernovae/second_explosions.csv
    label: The three names with positions and evidence
  - path: findings/code/three-hidden-second-supernovae/sn2023vof_ztf_images.csv
    label: 'SN 2023vof: brightness at both places on ZTF images'
  - path: findings/code/three-hidden-second-supernovae/sn2020cnu_ztf_alerts.csv
    label: 'SN 2020cnu: ZTF alerts of both events with places'
  - path: findings/code/three-hidden-second-supernovae/sn2022xlx_ztf_alerts.csv
    label: 'SN 2022xlx: ZTF alerts of both events with places'
  repo: https://doi.org/10.5281/zenodo.25592126
  data_inputs: ZTF public alerts (ALeRCE; ZTF19abgafkt, ZTF20aambtea, ZTF22abmwonm) and images (IRSA); Gaia DR4 epoch photometry
credit:
  observed_by: Zwicky Transient Facility; ESA Gaia (DPAC)
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: ZTF; Gaia
  release: ZTF public alerts and DR24 images; Gaia DR4
  usage_rules: Public data
known_check:
  date: '2026-12-24'
  sources:
  - 'Transient Name Server: the official page of every object, with its remarks'
  - OpenAlex full text of papers, by name of every object
  - about 400 arXiv papers on supernova samples and on objects with two events
  - VizieR, VSX and Milliquas by position
  - D. Bishop's lists of removed objects
  - Zenodo, Skydex and web search by name
  result: No earlier report of these three second explosions was found. The official record of SN 2023vof holds the ZTF detection of 12 July 2019 without saying that it was another event. Terwel et al. 2025 (arXiv:2503.19558) described the effect; these three are not in their list. SIMBAD could not be opened, and most CBET circulars are behind a paywall.
reported_to: 'Zenodo doi:10.5281/zenodo.25592126; Transient Name Server: not yet'
---

## Plain-language summary
When two stars explode within a few years at almost the same place in the sky, the official list gives both the name of the first one it has. Three such second explosions were found that seem to have no name of their own.

## Introduction
The official list usually merges reports that lie within about three arcseconds. Terwel et al. (2025) described this effect. It hides supernovae from counts, and it can mix two light curves into one.

## Methods
The ZTF alerts of typed supernovae were split into separate bright phases, and the place of each phase was measured. Each candidate was then measured again with separate code, on images from which quiet images of the same place had been subtracted. For SN 2020cnu and SN 2022xlx two different quiet images were used, which rules out a false signal from one of them. As a control, two quiet images of SN 2020cnu were subtracted from each other, and nothing was left at the place.

## Results
| Name | Official event | Second explosion | Distance | Sure |
| --- | --- | --- | --- | --- |
| SN 2023vof | type Ia, October 2023 | July 2019, 14 nights, turns red like a supernova, seen by Gaia on 13 August 2019 | 1.1 arcsec | 93% |
| SN 2020cnu | type II, February 2020 | from 29 December 2024, 23 alerts on 19 nights, r 16.6 | 0.78 arcsec | 95% |
| SN 2022xlx | type Ia, October 2022 | May to June 2025, 11 alerts on 6 nights, g 19.2 | 0.93 arcsec | 90% |

The graph shows both explosions of SN 2023vof, each measured at its own place.

## Discussion
None of the three second explosions has a spectrum that we know of, so their types are open. SN 2022xlx is the weakest case, because it lies on a bright galaxy. By our own estimates 0.2 of the 3 should be wrong. Seventeen more names mix two events, six of them only likely. All had been known before, fully or in part, and they are in the Zenodo record. Brightness records of other surveys from the dates above would test each case.
