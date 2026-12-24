---
id: rs-ophiuchi-1914
name: RS Ophiuchi
short_description: 'RS Ophiuchi seems to have exploded in 1914 too, which would be its tenth known explosion (candidate)'
claim: 'RS Ophiuchi, a star that explodes every few decades, very probably also exploded at the end of February 1914. On Harvard plates it was 19 times brighter than usual on 12 March 1914 and then faded like its recorded explosions.'
claim_type: new discovery
kind: nova
uat:
- Recurrent novae
- Symbiotic binary stars
- Time domain astronomy
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/rs-ophiuchi-1914/before.webp
    label: '1914-02-13, not there'
  - src: findings/assets/rs-ophiuchi-1914/bright.webp
    label: '1914-03-21, B 9.5'
  - src: findings/assets/rs-ophiuchi-1914/after.webp
    label: '1914-06-17, faded'
  fov_arcsec: 547
  survey: auto
  figure: findings/assets/rs-ophiuchi-1914/figure.webp
  figure_caption: 'Pictures by one camera before, during and after; the light of 1914 against four recorded explosions; a century of readings.'
coords:
  ra_deg: 267.5548
  dec_deg: -6.7079
  epoch_mjd: 20203.4
identifiers:
- RS Oph
- HD 162214
summary_rows:
- label: 'brightest reading'
  value: 'B 8.83'
  dim: 'between 8.54 and 9.13, on 12 March 1914'
- label: 'usual brightness'
  value: 'B 12.05'
  dim: '19 times fainter'
- label: 'maximum'
  value: '17 February to 4 March 1914'
  dim: 'from the recorded fades'
- label: 'middle value of the neighbour stars'
  value: 'within 0.08 mag of normal'
  dim: '71 readings of 19 stars on five plates'
- label: 'brightest reading outside explosions'
  value: 'B 10.78'
  dim: '1,611 archive readings, 1890 to 1989'
- label: 'our own estimate'
  value: '97%'
  dim: 'that it was a nova explosion; 99% that the star flared'
reproduce:
  command: python3 findings/code/rs-ophiuchi-1914/lightcurve.py findings/code/rs-ophiuchi-1914/measured.csv findings/code/rs-ophiuchi-1914/not_seen.csv lightcurve.png
  files:
  - path: findings/code/rs-ophiuchi-1914/measured.csv
    label: 'Our brightness on 21 plates'
  - path: findings/code/rs-ophiuchi-1914/not_seen.csv
    label: 'Seven plates without the star'
  - path: findings/code/rs-ophiuchi-1914/neighbours.csv
    label: 'The same reading for 19 neighbour stars on five plates'
  - path: findings/code/rs-ophiuchi-1914/plates_nobody_has_measured.csv
    label: 'Plates that nobody has measured, with the brightness we expect'
  - path: findings/code/rs-ophiuchi-1914/lightcurve.py
    label: Draws the light curve from the tables
  repo: https://doi.org/10.5281/zenodo.25602585
  data_inputs: DASCH data release 7 (Harvard plates); Gaia and APASS for the comparison stars; AAVSO International Database
credit:
  observed_by: Harvard College Observatory (plates); DASCH (scans)
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: DASCH
  release: Data Release 7
  usage_rules: Public data, with the acknowledgement that DASCH asks for
known_check:
  date: '2026-12-24'
  sources:
  - AAVSO Variable Star Index and General Catalogue of Variable Stars, by name
  - arXiv, by name
  - GitHub, Zenodo and Skydex, by name
  - Schaefer 2010 (ApJS 187, 275), the standard work on recurrent novae
  - Harvard Annals 79 (Campbell 1918) and 81; Campbell and Jacchia, The Story of Variable Stars (1946)
  - AAVSO International Database, Wide-Field Plate Database, Heidelberg plates, APPLAUSE, for the months around the find
  result: 'No record of an explosion in 1914 was found. Schaefer 2010 says that none has been missed since 1890. The Foundation-0 project (Zenodo 10.5281/zenodo.24146117, October 2026) flagged the plates of 20, 21 and 25 March 1914 first and left them undecided. Harvard Annals 69 and 76 were not read.'
reported_to: 'Zenodo doi:10.5281/zenodo.25602585; AAVSO Variable Star Index: not yet'
---

## Plain-language summary
RS Ophiuchi is a famous star that explodes every few decades. Old photographs at Harvard show that it very probably also exploded in 1914, and no history of the star that we read mentions it. It is a candidate until others confirm it.

## Introduction
Nine explosions were on record, from 1898 to 2021; those of 1907 and 1945 are inferred. How often such a star explodes tells how much gas it collects, so a missed one matters.

## Methods
We measured the star on digitised Harvard plates (DASCH, data release 7) against nearby stars of known brightness. As a control, the archive's own readings of 19 neighbour stars were checked on five of the same plates. The recorded fades of 1933, 1958, 1985 and 2006 were moved only in time and turned from visual into blue light (1.05 magnitudes).

## Results
| Date (1914) | Blue magnitude |
| --- | --- |
| 13 February | not there, fainter than 9.95 |
| 12 March | 8.83 |
| 21 March | 9.54 |
| 25 March | 9.67 |
| April, five plates | 10.7 to 10.8 |
| May, three plates | 11.5 |
| 15 September | not there, fainter than 13.7 |

The points of 1914 follow the four recorded fades with a scatter of 0.34 to 0.45 magnitudes. RS Ophiuchi is 1.56 to 2.21 magnitudes brighter than usual on five plates where its neighbours look normal. In 1,611 archive readings more than a year from any explosion it is never brighter than 10.78. Two public Heidelberg plates of 9 June 1914 (12.6 and 12.0) agree with ours, but cover only the end of the fade.

## Discussion
We know of no spectrum, the maximum was not photographed, and the plates of March come from one small camera near the edge of its field. The pause after 1907 would be only about seven years. The plates of 20, 21 and 25 March were flagged first by the Foundation-0 project, which left them undecided. The Harvard plate ac15015 of 23 March 1914, from another camera, was never scanned: if we are right, it shows the star at about 9.6.
