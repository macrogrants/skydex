---
id: v1405-centauri-1939
name: V1405 Centauri
short_description: 'The star of the nova of 2017 seems to have exploded in November 1939 too (candidate)'
claim: 'V1405 Centauri, the nova of May 2017, very probably also exploded in November 1939: a star stands at its exact place on 11 Harvard plates of three cameras from 9 November 1939 to 23 January 1940. Together with a brightening of 1908 published by kazumah1 this would make it a recurrent nova.'
claim_type: new discovery
kind: nova
uat:
- Recurrent novae
- Novae
- Time domain astronomy
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/v1405-centauri-1939/before.webp
    label: '1939-09-11, not there'
  - src: findings/assets/v1405-centauri-1939/bright.webp
    label: '1939-11-19, B 11.9'
  - src: findings/assets/v1405-centauri-1939/after.webp
    label: '1940-03-15, not there'
  fov_arcsec: 262
  survey: auto
  figure: findings/assets/v1405-centauri-1939/figure.webp
  figure_caption: 'Pictures by one camera before, during and after; the light of 1939 to 1940 with that of 2017 laid over it; 750 plates since 1889.'
coords:
  ra_deg: 200.23064
  dec_deg: -63.70531
  epoch_mjd: 29586.08
identifiers:
- V1405 Cen
- ASASSN-17gk
summary_rows:
- label: 'brightest reading'
  value: 'B 11.85'
  dim: 'on 19 November 1939'
- label: 'plates that show it'
  value: '11, of three cameras'
  dim: '9 November 1939 to 23 January 1940'
- label: 'best position'
  value: '0.4 +/- 0.9 arcsec west, 0.5 +/- 0.9 north'
  dim: 'plate rb9359'
- label: 'plates of other years'
  value: '497 deep enough, none shows it'
  dim: 'for a star of B 13.45'
- label: 'brightest blue reading 1908, 1939, 2017'
  value: '11.74, 11.85, 11.78'
  dim: '2017 from the AAVSO database'
- label: 'our own estimate'
  value: '98%'
  dim: 'that the same star exploded; 99% that a star flared there'
reproduce:
  command: python3 findings/code/v1405-centauri-1939/lightcurve.py findings/code/v1405-centauri-1939/measured.csv findings/code/v1405-centauri-1939/not_seen.csv lightcurve.png 1939-08-01 1940-05-31
  files:
  - path: findings/code/v1405-centauri-1939/measured.csv
    label: 'Our brightness and position on 12 plates of 1939 to 1940'
  - path: findings/code/v1405-centauri-1939/not_seen.csv
    label: 'All plates without the star, 1889 to 1989'
  - path: findings/code/v1405-centauri-1939/measured_1908.csv
    label: 'Our measurement of 1908 on 24 plates'
  - path: findings/code/v1405-centauri-1939/blue_light_2017.csv
    label: 'The explosion of 2017 in blue light, nightly middle values from the AAVSO database'
  - path: findings/code/v1405-centauri-1939/lightcurve.py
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
  - The Astronomer's Telegram 10387, 10399 and 10404 on the nova of 2017
  - AAVSO International Database, Wide-Field Plate Database, APPLAUSE, for the months around the find
  result: 'The brightening of April and May 1908 was published on 15 December 2026 by kazumah1 (github.com/kazumah1/historical-findings), as a candidate; that page does not mention 1939. No earlier report of 1939 was found.'
reported_to: 'Zenodo doi:10.5281/zenodo.25602585; AAVSO Variable Star Index: not yet'
---

## Plain-language summary
In 2017 a nova flared up in Centaurus. Photographs from 1939 very probably show the same star exploding 77 years earlier, so it may be one of the few stars that do this again and again. It is a candidate until others confirm it.

## Introduction
Eleven recurrent novae were confirmed in our Galaxy when this was written (arXiv:2612.13832). In December 2026 kazumah1 published a brightening of 1908 at the place of V1405 Centauri. The light of 1939 came out of our own search at the places of 641 novae.

## Methods
The field is crowded. On each digitised Harvard plate (DASCH, data release 7) all neighbour stars of the Gaia catalogue were drawn and subtracted, and what was left at the star's place was measured. A second program, written separately, repeated the test on 96 plates.

## Results
| Date | Blue magnitude |
| --- | --- |
| 22 September 1939 | not there, fainter than 14.3 |
| 9 November | 12.75 |
| 19 November | 11.85 |
| 21 December | 11.94 |
| 9 January 1940 | 13.4 |
| 23 January | 12.87 |
| 7 February | not there, fainter than 14.0 |
| 9 May | 15.75, faint trace |

On 536 plates from other years the limit is known; 497 of them would show a star of B 13.45 and none does. The second program finds the star on the four best plates at 8.1 to 10.6 times the noise, and nothing above 1.6 on 28 plates of 1937, 1938, 1941 and 1942. In 1908 we find the star on 24 plates from 21 February to 8 July, at best at B 11.74.

The light of 1939 is uneven, and in 1908 it stayed between 11.7 and 13.4 for 82 days. The explosion of 2017, a nova by its spectrum, did the same (AAVSO): all three times the star was bright and restless for 75 to 97 days and then dropped by a magnitude or more within 26 days.

## Discussion
We know of no spectrum of 1908 or 1939; that it is the same star rests on positions good to 1 to 2 arcseconds. A red variable star nearby would come back every year or two and show on other plates; a flare of the gas disc would be far fainter. It would be an unusual repeater, though: in 2017 it needed 115 days to fade by three magnitudes, and the recurrent novae in Schaefer 2010 needed 3 to 80. No plates could show it between 1954 and 1970, so more explosions may be missing. Plates of another southern observatory, November 1939 to January 1940, would settle it.
