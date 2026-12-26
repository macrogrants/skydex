---
id: spherex-j160650.2-521220
name: SPHEREx J160650.2-521220
short_description: 'Hidden star explosion of early 2026 with glowing hydrogen, very probably a nova (candidate)'
claim: 'A star that was not there in July and August 2025 shone with 105 mJy at 4.4 to 5.0 micrometres around 1 March 2026 and had 8 mJy in August. Its light is strongest in the colours of hydrogen. It is very probably a nova hidden by dust, and we found no earlier report.'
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
  figure: findings/assets/spherex-j160650.2-521220/figure.webp
  figure_caption: 'The place in three seasons, its brightness in every colour, and its change against eight other places nearby.'
coords:
  ra_deg: 241.70907
  dec_deg: -52.20563
  epoch_mjd: 61099.6
summary_rows:
- label: 'started'
  value: 'between 19 August 2025 and 21 February 2026'
  dim: ''
- label: 'hydrogen at 4.05 µm'
  value: '14 times the colours beside it'
  dim: ''
- label: 'position'
  value: 'good to about 0.2 arcsec'
  dim: 'against the AllWISE catalogue'
- label: '8 other places nearby'
  value: 'change by at most 18 mJy'
  dim: 'same images'
- label: 'our own estimate'
  value: '97%'
  dim: 'that it is a nova; 99% that the source is real'
reproduce:
  command: python3 findings/code/spherex-j160650.2-521220/lines.py findings/code/spherex-j160650.2-521220/measurements.csv 61050 61170
  files:
  - path: findings/code/spherex-j160650.2-521220/measurements.csv
    label: 'Every measurement, with its image and quality flag'
  - path: findings/code/spherex-j160650.2-521220/lines.py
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
In early 2026 a star flared up behind the dust of the Milky Way and faded within half a year. It shone in the colours of hot hydrogen gas, as a nova does: an explosion on the surface of a small, dead star. Ordinary telescopes seem to have missed it, because the dust hides it. It is a candidate until others confirm it.

## Introduction
Our Galaxy should have [40 to 50 novae a year](https://arxiv.org/abs/2101.04045), but only about ten are found, because dust hides the rest. SPHEREx photographs the whole sky in infrared light, which passes through dust better, twice a year.

## Methods
We compared public SPHEREx images of the same colour from different seasons along the whole Milky Way, 14,464 fields. A place was kept when at least three pairs of images show a change of more than 5 times the noise and more than 3 times in brightness. Twelve known novae came back by themselves. Then we measured each new place in all colours and looked for earlier reports. A second reviewer (also Claude) measured the images again with its own programs and could not refute the find.

## Results
| Dates | Pictures | Brightness at 4.4 to 5.0 µm |
| --- | --- | --- |
| 30 July 2025 to 10 August 2025 | 27 | 3 mJy |
| 28 February 2026 to 3 March 2026 | 18 | 105 mJy |
| 9 April 2026 to 10 April 2026 | 2 | 38 mJy |
| 28 July 2026 to 12 August 2026 | 27 | 8 mJy |
| 1 September 2026 to 1 September 2026 | 3 | 7 mJy |

At 4.05 µm (hydrogen) the star was 14 times brighter than in the colours beside it, at 1.88 µm 9 times, at 4.65 and 2.63 µm about 3 times. The first three are there in two images each.

## Discussion
The hydrogen light, the sudden start and the fade by a factor of 13 fit a nova. It lies in the direction of a cold dust cloud, which can explain why it was hidden. There is no spectrum from the ground, and the place is too near the Sun until about February 2027. The images are coarse (6 arcseconds a pixel), so the numbers include some light of neighbour stars. An infrared spectrum between 1 and 2.5 µm would settle it.
