---
id: minute-flares-rate-by-galactic-latitude-rubin-dp2
name: How often stars flare across the sky, from 296 flares in Rubin DP2
batch_count: 296
short_description: "296 star flares lasting minutes, about 30 times more frequent along the Milky Way than far from it"
claim: "A search of 398 million Rubin DP2 difference-image detections finds 296 flares lasting minutes, and the rate with peak g-equivalent brighter than 21.5 is at least 0.81 per square degree per hour within 5 degrees of the Galactic plane and 0.024 beyond 30 degrees."
claim_type: new measurement
kind: stellar flares
uat:
  - Stellar flares
  - M dwarf stars
  - Time domain astronomy
  - Transient detection
moving: false
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad, Mithil Salunkhe"
discovered_date: "2026-12-23"
viewer: figure
images:
  cutout: null
  figure: findings/assets/minute-flares-rate-by-galactic-latitude-rubin-dp2/figure.png
  figure_caption: "Left: flare rate against angle from the Milky Way's plane, with 68% intervals. Right: one flash, seen 29 times in 23 minutes on 9 July 2025, probably a flare on a red dwarf."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
summary_rows:
  - label: flares
    value: "296 on 126 nights searched"
  - label: "rate, 0 to 5 deg from the plane"
    value: "0.81 per deg² per hour"
    dim: "0.70 to 0.92, 188 flares"
  - label: "rate, 5 to 15 deg"
    value: "0.28"
    dim: "0.20 to 0.39, 12 flares"
  - label: "rate, 15 to 30 deg"
    value: "0.20"
    dim: "0.16 to 0.24, 74 flares"
  - label: "rate, 30 to 90 deg"
    value: "0.024"
    dim: "0.018 to 0.031, 22 flares"
  - label: median time to fade by half
    value: "4.5 minutes"
viewer_data: {}
reproduce:
  command: "python3 findings/code/minute-flares-rate-by-galactic-latitude-rubin-dp2/fit_rates.py"
  files:
    - path: findings/code/minute-flares-rate-by-galactic-latitude-rubin-dp2/fit_rates.py
      label: Rates from the binned counts (runs without Rubin access)
    - path: findings/code/minute-flares-rate-by-galactic-latitude-rubin-dp2/binned.json
      label: Flare counts and simulated effective exposure
    - path: findings/code/minute-flares-rate-by-galactic-latitude-rubin-dp2/dia_object_ids.csv
      label: Rubin object IDs of the 296 flares
    - path: findings/code/minute-flares-rate-by-galactic-latitude-rubin-dp2/pipeline/README.md
      label: Search and simulation scripts (need Rubin data rights to rerun)
  repo: null
  data_inputs: "Rubin DP2 DiaSource table, 398,436,146 rows"
credit:
  observed_by: "NSF-DOE Vera C. Rubin Observatory"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Rubin Observatory LSSTCam"
  release: "Data Preview 2 (DP2), DiaSource"
  usage_rules: "DP2 is proprietary to Rubin data rights holders. This entry gives only derived results: rates, plots and object IDs. Catalogue positions and fluxes are left out. The authors hold Rubin data rights."
known_check:
  date: "2026-12-23"
  sources:
    - "arXiv and web search for minute-scale flares or flare rates in Rubin DP1 and DP2"
    - "Skydex index of 2026-12-23"
    - "Kowalski et al. 2009 (arXiv:0906.2030)"
    - "Webb et al. 2021 (arXiv:2106.13026)"
    - "arXiv:2610.09394 (flashes under 30 seconds in Rubin data)"
    - "Fermi GBM trigger catalogue"
  result: "No earlier flare rate from DP2 was found. That flares become rarer away from the plane was already known from SDSS (Kowalski et al. 2009, 23 to 64 degrees). The individual flares were not checked against SIMBAD or VSX."
reported_to: "not yet"
---

## Plain-language summary
Small red stars can brighten many times over for a few minutes. We counted 296 such flares in early Rubin Observatory data and measured how often they happen, from the crowded band of the Milky Way to the emptier sky far from it.

## Introduction
Star flares are the main false alarm for anyone hunting rare fast explosions, such as the afterglow of a gamma-ray burst whose burst was missed. An SDSS study found that flares thin out between 23 and 64 degrees from the Galactic plane, and a DECam study measured 12 fields between 19 and 53 degrees. Here one telescope covers the plane itself through to high latitude.

## Methods
We kept spots with two or more good detections on one night, no motion, and nothing there on any other night, then required at least three detections in one filter and a clear fade to less than half the peak brightness within an hour. The first sample had 329. Looking at every light curve showed that some did not fade, so a stricter fading test was added afterwards. It removed 33, including 10 of the 11 found between 5 and 10 degrees from the plane. Three of the remaining 296 still look doubtful by eye. To turn counts into rates we put artificial flares (Davenport et al. 2014 shape, 10,000 K) into the real times and depths of the visits and applied the same light-curve cuts.

## Results
| Angle from the plane | Flares | Rate per deg² per hour (68% range) |
|---|---|---|
| 0 to 5° | 188 | 0.81 (0.70 to 0.92) |
| 5 to 15° | 12 | 0.28 (0.20 to 0.39) |
| 15 to 30° | 74 | 0.20 (0.16 to 0.24) |
| 30 to 90° | 22 | 0.024 (0.018 to 0.031) |

The rates are for flares whose peak would be brighter than g = 21.5. The typical flare fades by half in 4.5 minutes. A catalogued red star lies at the position of 186 of the 296, with median colours (r−i = 1.53, i−z = 0.73) typical of mid-type red dwarfs. In the figure's example, a flash on 9 July 2025 faded from 114 to 9 microjansky in 23 minutes, with no Fermi GBM trigger that matches it. Public images from before the flash (Legacy Surveys DR11) show a very faint, very red source there, so it is probably a red-dwarf flare. A distant red galaxy is not ruled out.

## Discussion
These rates are lower limits. Stars seen active on more than one night were dropped, and so were flares seen fewer than three times in one filter. The DECam study found about 0.42 per deg² per hour at 19 to 53 degrees, roughly ten times our 0.04 for similar latitudes, and we have not worked out how much of that comes from different selection. Most flares also come from a few heavily observed fields: five hold 171 of the 188 nearest the plane, and three hold 68 of the 74 at 15 to 30 degrees. So these are averages over the fields observed, and other directions at the same latitude could differ. Dust, which dims flares near the plane, is not corrected for. Forced photometry on the images, for all known red dwarfs in the same fields, would test the rates directly.

## Acknowledgement
This entry is based in part on proprietary Rubin Observatory Legacy Survey of Space and Time (LSST) data and was prepared in accordance with the Rubin data rights and access policies. Rubin Observatory is funded by the U.S. National Science Foundation and the U.S. Department of Energy. Data release: https://rtn-115.lsst.io
