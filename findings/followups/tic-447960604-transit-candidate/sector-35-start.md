---
parent: tic-447960604-transit-candidate
id: sector-35-start
title: Sector 35 may hold the start of a fourth dip, which would make the period 77.9 days
kind: follow-up
author: Haden Wasserbaech (@spartanhaden)
date: '2026-12-26'
summary: The star fades by about 10 parts per thousand in the last 2.7 hours before a data stop in TESS sector 35. If this is the start of a transit of the possible second object, only a 77.9-day period fits, not 51.9, 155.7 or 311.5 days. It is a candidate only.
reproduce:
  command: cd findings/followups/tic-447960604-transit-candidate/code/sector-35-start/ && uv run --with numpy python measure.py
  files:
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/README.md
    label: What each file is, and what is weak
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/measure.py
    label: Our measured numbers, from the tables
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/common.py
    label: Functions shared by the scripts
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/sector35_end.csv
    label: 56 stars in the last 18 hours before the data stop
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/sector35_pixels.csv
    label: The pixels around the star in the same images
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/stops.csv
    label: The same test at 14 data stops
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/dips.csv
    label: Every star around the six complete dips
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/hourly.csv
    label: The star and a nearby variable star, hourly
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/stars.csv
    label: Gaia DR3 stars used
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/fetch.sh
    label: Download of the public TESS pixels
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/photometry.py
    label: From the pixels to the tables
  - path: findings/followups/tic-447960604-transit-candidate/code/sector-35-start/make_figure.py
    label: The figure
  data_inputs: TESScut cut-outs from MAST (fetched by fetch.sh, not needed for measure.py)
images:
  figure: findings/followups/tic-447960604-transit-candidate/assets/sector-35-start/figure.webp
  figure_caption: 'Half-hour means (the last point on the left and in the middle is one image). Left: the last 18 hours before the data stop in sector 35. Middle: the same after removing changes shared with similar stars, fitted before the fade only. Right: the sector 35 fade over the three complete dips, with its middle placed at BTJD 2267.175.'
evidence:
- label: Fade
  value: starts near BTJD 2267.03 (2021-02-21); data stop at 2267.146
- label: Depth
  value: 9.9 parts per thousand (ppt) on average after 2267.06 (8.1 to 10.2 in 48 versions of the test); the three complete dips are 9.1 to 9.7 ± 0.5
- label: Other stars
  value: none of 55 fades as far at that moment in 35 of the 48 versions, one or two do in the other 13
- label: Period, if it belongs to the set
  value: 77.87 d; the other periods left have no dip due within 25 days
- label: Next date to test
  value: 2027-02-11 near 00:45 UT, allow several hours
---

## Plain-language summary
Besides the 109-day candidate, something else may cross this star every 51.9, 77.9, 155.7 or 311.5 days. We find what looks like the start of one more dip, cut off by a break in the data. If it belongs to the same object, the period is 77.9 days.

## Introduction
Andrew Butz found three extra dips, and his public code already groups them as a second set. James Guillochon showed that they look like transits, probably of one object, and which periods remain. His test lists the 77.9-day date in sector 35 as a data gap. The gap starts slightly later, and the fade before it is what we add.

## Methods
Claude AI agents measured the star and its neighbours in public TESS images. In the 18 hours before the data stop the measured brightness of all stars drifts. We fitted the changes shared by similar stars to the images before the fade only, then removed them. We did not open sectors 111 or 112, for which Butz has sealed predictions; his sealed files may already cover the second set.

## Results
After that correction the star's half-hour means scatter by 1 part per thousand for 15 hours (the images used for the fit), then fall by about 10 in the last 2.7 hours. Shaped like the complete dips, this one would centre on BTJD 2267.175 (BTJD is the TESS day count, BJD minus 2457000), 1.3 hours later than an even 77.87-day spacing. The sector 89 dip is also late, by 59 minutes (Guillochon: 62 ± 14).

| Other explanation | Test |
|---|---|
| Shared drift, stray light | At most 2 of 55 other stars fade as far at that moment, none in most versions |
| A common fault at data stops | Same test at 14 stops: 3 of 765 cases fall as far, two of them one variable star |
| That variable star, 1.1 arcmin away | It faded too, by 7 parts per thousand, but only 4 percent of its changes reach our star |

## Limits
- We see 16 images of a start and no end. A sudden detector fault would fit the shape as well. The fade deepened to about 12 parts per thousand in the last half hour, a little more than in the complete dips. On earlier two-hour blocks the same recipe misses by up to 4, so the depth may be off by as much.
- The light is lost within about 10 arcsec of the star. Sector 35 alone does not exclude a faint star 15 arcsec away.
- Public light curves of these images disagree on the size: TARS, corrected for instrument effects, shows 7.5 parts per thousand; TGLC shows 17 to 24 and QLP 3 (single images scatter by 5.5), neither corrected for the shared drift.
- The period rests on this one fade. It would also need light objects: in Guillochon's simulation, two of about half a Jupiter mass would then shift each other's transits by many hours. Neither has a measured mass.

## Test
A 77.87-day object is next due on 2027-02-11 near 00:45 UT, as Guillochon also gives. The sector 89 dip came about an hour late, as the sector 35 one would have, so allow several hours. It would not cross on 2027-01-16, his date for 51.9 days.

Searched on 2026-12-26 by star number: Skydex, GitHub, Zenodo, ADS, arXiv, ExoFOP and the Planet Hunters forum. No earlier report of this fade. David Jütte ([Zenodo, 2026-12-25](https://doi.org/10.5281/zenodo.25631878)) found the sector 36 transit of the 109-day candidate independently, but lists none of the second set. SIMBAD was offline.

Data: NASA TESS from MAST (TESScut, Brasseur et al. 2019); ESA Gaia DR3 (DPAC); light curves from TGLC (Han & Brandt 2023), TARS (Boyle et al., doi:10.17909/2sff-fn29) and QLP (Huang et al. 2020).
