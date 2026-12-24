---
id: tde-2025alrm-did-not-repeat
name: TDE 2025alrm
short_description: The flare of 2020 in this galaxy came from another place, so its black hole has not been seen to repeat
claim: The flare of January 2020 in the galaxy of TDE 2025alrm came from 0.5 arcsec (about 1.6 kpc) beside the centre and 0.4 to 0.5 arcsec from the event of 2025. TDE 2025alrm has therefore not been seen to repeat; the earlier flare was most likely a supernova.
claim_type: correction
kind: tidal-disruption-event
uat:
- Tidal disruption
- Supernovae
- Time domain astronomy
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  fov_arcsec: 40
  survey: auto
  figure: findings/assets/tde-2025alrm-did-not-repeat/figure.webp
  figure_caption: 'Left: places of both events against the centre of the galaxy. Right: the flare of January 2020 turned red within weeks.'
coords:
  ra_deg: 123.2525
  dec_deg: 21.1528
  epoch_mjd: 60998.92
identifiers:
- TDE 2025alrm
- AT 2025alrm
- WFST J081300.60+210910.1
summary_rows:
- label: flare of 2020 to the centre
  value: 0.53 +/- 0.04 arcsec
  dim: 'second program: 0.51 +/- 0.02'
- label: flare of 2020 to the event of 2025
  value: 0.49 +/- 0.06 arcsec
  dim: 'second program: 0.41 +/- 0.06'
- label: colour g-r of the flare
  value: 0.13 to 0.95 in three weeks
  dim: as supernovae do
- label: our own estimate
  value: 97%
  dim: that the places differ
reproduce:
  command: python3 findings/code/tde-2025alrm-did-not-repeat/figure.py
  files:
  - path: findings/code/tde-2025alrm-did-not-repeat/tde2025alrm_places.csv
    label: Place of the light on every image, both events
  - path: findings/code/tde-2025alrm-did-not-repeat/tde2025alrm_light_2020.csv
    label: Light of the flare of 2020 per week
  - path: findings/code/tde-2025alrm-did-not-repeat/figure.py
    label: Draws the figure from the two tables
  repo: https://doi.org/10.5281/zenodo.25592126
  data_inputs: ZTF images (IRSA); Gaia DR4 position of the centre of the galaxy
credit:
  observed_by: 'Zwicky Transient Facility; ESA Gaia (DPAC); discovery of the event of 2025: Wide Field Survey Telescope'
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: ZTF; Gaia
  release: ZTF public images; Gaia DR4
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
  result: Stein et al. (arXiv:2602.10180) mention an earlier flare, without its date, and count the event as a repeating one. The discovery paper (arXiv:2611.23988) does not mention a flare. No earlier report of the place or nature of the flare was found. SIMBAD could not be opened, and most CBET circulars are behind a paywall.
reported_to: 'Zenodo doi:10.5281/zenodo.25592126; Transient Name Server: not yet'
---

## Plain-language summary
In 2025 a black hole tore a star apart in a galaxy that had already flared once, in January 2020. The earlier flare came from another place in that galaxy and was most likely an exploding star, so this black hole has not been seen to do it twice.

## Introduction
Black holes that tear at the same star again and again are rare and closely watched. Stein et al. (arXiv:2602.10180) count TDE 2025alrm among them, because of an earlier flare. They do not give its date. The flare of January 2020 is the only earlier one in the ZTF data since 2018, so we take it to be the same.

## Methods
ZTF images of both events were measured after subtracting quiet images of early 2021. The zero point is the Gaia position of the centre of the galaxy. Two programs were written separately. As a control, test stars planted on the galaxy were measured the same way; they came out shifted by 0.06 arcsec at most.

## Results
| | First program | Second program |
| --- | --- | --- |
| Flare of 2020 to the centre | 0.53 +/- 0.04 arcsec | 0.51 +/- 0.02 arcsec |
| Event of 2025 to the centre | within 0.15 arcsec | 0.11 +/- 0.06 arcsec |
| Between the two events | 0.49 +/- 0.06 arcsec | 0.41 +/- 0.06 arcsec |

At its peak the flare of 2020 had a colour g-r of 0.13 +/- 0.10, and three weeks later 0.95 +/- 0.25. In 114 official tidal disruption events this colour changed by 0.08 on average, with a scatter of 0.12. A type Ia supernova at the redshift of the galaxy (0.179) fits the light.

## Discussion
The event of 2025 itself is real and is not in doubt. No spectrum of the flare of 2020 exists, so its type is our reading of the light curve (about 80%). That the two events came from two places does not depend on it. Images of January 2020 from another survey with sharper pictures would test the place independently.
