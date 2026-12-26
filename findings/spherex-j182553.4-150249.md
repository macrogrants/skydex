---
id: spherex-j182553.4-150249
name: SPHEREx J182553.4-150249
short_description: 'Star that became about a thousand times brighter between April and August 2026, apparently unnoticed (nova candidate)'
claim: 'A place that was steady until 6 April 2026 (15 mJy, neighbour stars) had 300 mJy at 4.7 micrometres on 9 May and about 14,750 mJy (overexposed, so uncertain) at 4.5 to 5.0 micrometres on 30 August 2026. The source was hot at first and later wrapped in warm dust. It is a nova candidate, and we found no earlier report.'
claim_type: new candidate
kind: nova
uat:
- Novae
- Infrared transient sources
- Milky Way Galaxy
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-26'
viewer: figure
images:
  cutout: null
  fov_arcsec: 180
  survey: auto
  figure: findings/assets/spherex-j182553.4-150249/figure.webp
  figure_caption: 'The place in three seasons, its brightness in every colour, and its change against eight other places nearby.'
coords:
  ra_deg: 276.47257
  dec_deg: -15.04687
  epoch_mjd: 61169.2
summary_rows:
- label: 'started'
  value: 'between 6 April and 9 May 2026'
  dim: ''
- label: '9 May 2026, at 2 µm'
  value: 'about 600 mJy'
  dim: 'hot'
- label: 'position'
  value: 'good to about 0.2 arcsec'
  dim: 'against the AllWISE catalogue'
- label: '8 other places nearby'
  value: 'change by at most 12 mJy'
  dim: 'same images'
- label: 'our own estimate'
  value: '85%'
  dim: 'that it is a nova; 99% that the source is real'
reproduce:
  command: python3 findings/code/spherex-j182553.4-150249/lines.py findings/code/spherex-j182553.4-150249/measurements.csv 61200 61330
  files:
  - path: findings/code/spherex-j182553.4-150249/measurements.csv
    label: 'Every measurement, with its image and quality flag'
  - path: findings/code/spherex-j182553.4-150249/lines.py
    label: Compares the hydrogen and helium colours with the colours beside them
  repo: https://doi.org/10.5281/zenodo.25637634
  data_inputs: SPHEREx level-2 images, releases DR1 and QR3 (NASA/IPAC Infrared Science Archive)
credit:
  observed_by: SPHEREx (NASA, JPL, Caltech)
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: SPHEREx
  release: DR1 and QR3
  usage_rules: Public data, with the acknowledgement that SPHEREx asks for
known_check:
  date: '2026-12-26'
  sources:
  - International Variable Star Index (AAVSO), by place
  - Transient Name Server, by circles of 5 degrees
  - All tables of the VizieR service, by place
  - NEOWISE lists of variable stars (VarWISE) and novae, and its single measurements 2014 to 2024
  - List of recent Galactic novae by Koji Mukai (14 December 2026)
  - The Astronomer''s Telegram and arXiv, by general searches
  - Skydex, the public reports of Star Hunter, about 1,700 public GitHub projects and 23,585 files of 8,318 public works on Zenodo, by place on our own computer
  - Variable stars, novae and microlensing events of OGLE, by place on our own computer
  result: 'No earlier report was found. Not read: NASA ADS, about 1,900 files on Zenodo that are too large or not handed out, and the star list OpenOrbit. Lists that other teams have not published cannot be checked.'
reported_to: 'Zenodo doi:10.5281/zenodo.25637634; Transient Name Server: not yet'
---

## Plain-language summary
Between April and August 2026 a place in the Milky Way became about a thousand times brighter in infrared light. First it was hot, then it wrapped itself in warm dust. It is probably a nova, an explosion on a small, dead star. It is a candidate until others confirm it.

## Introduction
Our Galaxy should have [40 to 50 novae a year](https://arxiv.org/abs/2101.04045), but only about ten are found, because dust hides the rest. SPHEREx photographs the whole sky in infrared light, which passes through dust better, twice a year.

## Methods
We compared public SPHEREx images of the same colour from different seasons along the whole Milky Way, 14,464 fields. A place was kept when at least three pairs of images show a change of more than 5 times the noise and more than 3 times in brightness. Twelve known novae came back by themselves. Then we measured each new place in all colours and looked for earlier reports. A second reviewer (also Claude) measured the images again with its own programs and could not refute the find.

## Results
| Dates | Pictures | Brightness at 4.4 to 5.0 µm |
| --- | --- | --- |
| 28 August 2025 to 8 September 2025 | 18 | 14 mJy |
| 31 March 2026 to 6 April 2026 | 18 | 15 mJy |
| 9 May 2026 to 9 May 2026 | 5 | 298 mJy |
| 30 August 2026 to 31 August 2026 | 3 | 14,749 mJy |

On 9 May the source is brighter at 2 µm (about 600 mJy) than at 4.7 µm (300 mJy), so it is hot. On 30 August it is brightest beyond 4 µm, like warm dust. At this brightness the middle of the star’s image is overexposed, so the value is uncertain and probably too low.

## Discussion
No hydrogen line is certain, so two merging stars would also fit. Nobody seems to have noticed the event. Whether dust hid it at the start we do not know: in August it can be seen down to about 1.1 µm. There is no spectrum from the ground, and the place is too near the Sun until about February 2027. The images are coarse (6 arcseconds a pixel), so the numbers include some light of neighbour stars. An infrared spectrum between 1 and 2.5 µm would settle it.
