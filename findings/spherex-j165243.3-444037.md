---
id: spherex-j165243.3-444037
name: SPHEREx J165243.3-444037
short_description: 'Hidden star that brightened in 2026 from 22 to 1,083 mJy, a nova or merging stars (candidate)'
claim: 'A hidden source brightened at 4.4 to 5.0 micrometres from 22 mJy (a neighbour star) in August 2025 to 270 to 500 mJy in March and 1,083 mJy in August 2026. It is probably a nova; two merging stars or a very hidden young star would also fit. We found no earlier report.'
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
  figure: findings/assets/spherex-j165243.3-444037/figure.webp
  figure_caption: 'The place in three seasons, its brightness in every colour, and its change against eight other places nearby.'
coords:
  ra_deg: 253.18032
  dec_deg: -44.67694
  epoch_mjd: 61107.2
summary_rows:
- label: 'started'
  value: 'between 15 September 2025 and 26 February 2026'
  dim: ''
- label: 'hydrogen at 1.88 and 4.05 µm'
  value: 'about 2 times the colours beside it'
  dim: 'weak, March 2026'
- label: 'position'
  value: 'good to about 0.2 arcsec'
  dim: 'against the AllWISE catalogue'
- label: '8 other places nearby'
  value: 'change by at most 4 mJy'
  dim: 'same images'
- label: 'our own estimate'
  value: '85%'
  dim: 'that it is a nova; 99% that the source is real'
reproduce:
  command: python3 findings/code/spherex-j165243.3-444037/lines.py findings/code/spherex-j165243.3-444037/measurements.csv 61050 61170
  files:
  - path: findings/code/spherex-j165243.3-444037/measurements.csv
    label: 'Every measurement, with its image and quality flag'
  - path: findings/code/spherex-j165243.3-444037/lines.py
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
In 2026 a hidden star in the Milky Way became about fifty times brighter than anything seen at its place the year before. Probably a small, dead star exploded (a nova) and wrapped itself in dust. It could also be two stars that merged. It is a candidate until others confirm it.

## Introduction
Our Galaxy should have [40 to 50 novae a year](https://arxiv.org/abs/2101.04045), but only about ten are found, because dust hides the rest. SPHEREx photographs the whole sky in infrared light, which passes through dust better, twice a year.

## Methods
We compared public SPHEREx images of the same colour from different seasons along the whole Milky Way, 14,464 fields. A place was kept when at least three pairs of images show a change of more than 5 times the noise and more than 3 times in brightness. Twelve known novae came back by themselves. Then we measured each new place in all colours and looked for earlier reports. A second reviewer (also Claude) measured the images again with its own programs and could not refute the find.

## Results
| Dates | Pictures | Brightness at 4.4 to 5.0 µm |
| --- | --- | --- |
| 2 August 2025 to 21 August 2025 | 16 | 22 mJy |
| 8 March 2026 to 16 March 2026 | 19 | 442 mJy |
| 8 August 2026 to 18 August 2026 | 18 | 1,083 mJy |

In March 2026 there is weak extra light at the hydrogen colours 1.88 and 4.05 µm, about twice the colours beside it. In August only the light of warm dust is seen.

## Discussion
It still brightened after 150 days, which is slow for a nova. In August the light dips by about a quarter near 4.26 µm, where ice of carbon dioxide absorbs; the ice may lie in a cloud in front or around a very young star. A merger of two stars or an eruption of a very hidden young star would also fit. There is no spectrum from the ground, and the place is too near the Sun until about February 2027. The images are coarse (6 arcseconds a pixel), so the numbers include some light of neighbour stars. An infrared spectrum between 1 and 2.5 µm would settle it.
