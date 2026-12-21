---
id: keystone-decam-four
name: Four asteroid candidates in public telescope archives
batch_count: 4
short_description: We traced four possible asteroid orbits and predicted where to look in 2027.
claim: >-
  We propose four candidate asteroid linkages across multiple years of public survey images.
  All four passed the 2025 motion test, but their orbits differed in how well they predicted observations from other years.
claim_type: link
kind: Asteroid candidates
uat:
- Asteroids
moving: true
discoverer: Joshua Aurich, Keystone Intelligence LLC (@keystoneintelligence)
discovered_date: '2026-12-15'
viewer: solar-orbit
images:
  cutouts:
  - src: findings/assets/keystone-decam-four/1374171.webp
    label: ELQUI13 · DECam g · 2025-03-26 02:11:09 UTC
    crosshair:
    - 0.3236
    - 0.67194
  - src: findings/assets/keystone-decam-four/1374172.webp
    label: ELQUI13 · DECam g · 2025-03-26 02:12:59 UTC
    crosshair:
    - 0.40682
    - 0.60042
  - src: findings/assets/keystone-decam-four/1374173.webp
    label: ELQUI13 · DECam r · 2025-03-26 02:14:45 UTC
    crosshair:
    - 0.46976
    - 0.5357
  - src: findings/assets/keystone-decam-four/1374174.webp
    label: ELQUI13 · DECam r · 2025-03-26 02:16:25 UTC
    crosshair:
    - 0.55002
    - 0.47956
  - src: findings/assets/keystone-decam-four/1374175.webp
    label: ELQUI13 · DECam i · 2025-03-26 02:18:16 UTC
    crosshair:
    - 0.604
    - 0.41396
  - src: findings/assets/keystone-decam-four/1374176.webp
    label: ELQUI13 · DECam i · 2025-03-26 02:20:18 UTC
    crosshair:
    - 0.6764
    - 0.32806
  fov_arcsec: 5
  scale_label: 5″ field · smoothed DECam signal · north up, east left
coords:
  ra_deg: 151.10434926844712
  dec_deg: 1.0114787927780304
  epoch_mjd: 60760.0910764363
identifiers:
- ELQUI13
- LIMARI15
- CHOAPA16
- NANC1226
summary_rows:
- label: 2025 sample
  value: 70 positions in 56 exposures
- label: 2027 follow-up
  value: Two proposed nights per candidate at Cerro Tololo
viewer_data:
  orbits_file: findings/code/keystone-decam-four/catalog.csv
reproduce:
  command: python3 findings/code/keystone-decam-four/check.py
  files:
  - path: findings/code/keystone-decam-four/catalog.csv
    label: Full orbital elements, epoch, fit errors and reference SPICE IDs
  - path: findings/code/keystone-decam-four/positions.csv
    label: 70 DECam positions, uncertainties and prediction errors
  - path: findings/code/keystone-decam-four/sequences.csv
    label: 22 nightly motion comparisons and ordering tests
  - path: findings/code/keystone-decam-four/two_nights.csv
    label: ELQUI13 two-night holdout predictions and measurements
  - path: findings/code/keystone-decam-four/years.csv
    label: 18 tests with a year left out
  - path: findings/code/keystone-decam-four/visits.csv
    label: Eight proposed visits from Cerro Tololo in 2027
  - path: findings/code/keystone-decam-four/ephemeris.csv
    label: 385 observing windows in 2027 with predictions for all nine solutions
  - path: findings/code/keystone-decam-four/kernels.csv
    label: SPICE downloads, trajectory IDs, coverage and checksums
  - path: findings/code/keystone-decam-four/skybot.csv
    label: Eight dated SkyBoT queries and closest separations
  - path: findings/code/keystone-decam-four/check.py
    label: Recalculate the reported comparisons offline
  - path: findings/code/keystone-decam-four/README.md
    label: Data contributors, observation credits, column definitions and checks
  data_inputs: DECam program 2024A-755342 at W84, March–April 2025. Source exposure URLs are in positions.csv.
    Historical observations, alternate fits and kernels at https://www.keystoneintelligence.ai/research/asteroid-linkages
credit:
  observed_by: >-
    DECam survey teams on the Víctor M. Blanco 4 m at CTIO (NSF NOIRLab/AURA), with the camera built by the Dark Energy Survey collaboration.
    CFHT/MegaCam and CFHTLS (07AL02) via CADC, Pan-STARRS1 and ZTF at Palomar via NASA/IPAC IRSA.
    Additional checks used Spacewatch and Catalina Sky Survey via NASA PDS, ESA NEOCC archives and
    NASA/ESA/CSA James Webb Space Telescope program 6480 (Schouws et al.) via STScI/MAST.
  measured_by: >-
    Joshua Aurich, Keystone Intelligence LLC, measured image positions using ESA/Gaia DR3 astrometry processed by DPAC.
    Earlier measurements came from the NOIRLab Source Catalog via Astro Data Lab and the Pan-STARRS1 observers via the IAU Minor Planet Center.
  found_by: >-
    Joshua Aurich, Keystone Intelligence LLC, proposed and tested the linkages.
    Astra 6.3 with Codex assisted with archive searches, analysis software, figures and writing.
data:
  survey: DECam, CFHT, Pan-STARRS and ZTF
  release: Public archive data and Keystone Intelligence study dated December 19, 2026
  usage_rules: Derived measurements and signal maps. Original survey terms and credits apply. https://www.keystoneintelligence.ai/research/asteroid-linkages/sources.html
known_check:
  date: '2026-12-20'
  sources:
  - MPCORB and prior reports screened through 2026-12-16
  - SkyDex main 14dd0a98f55a229b0192f03fd45ead89363309d2
  - IMCCE SkyBoT, W84, first and last retained 2025 exposure per candidate
  result: No convincing match to a complete orbit in the records screened. Pan-STARRS reported P115Yf1 and P11puLf,
    associated here with ELQUI13. The NOIRLab Source Catalog includes earlier detections. Of 67,055 dated SkyDex
    position rows compared, the closest was 823″ away. The nearest SkyBoT result across eight spot checks was
    43.84″ away. Catalog coverage and pending reports are incomplete. The names are working labels and discovery
    credit is open.
reported_to: not yet
---

## Plain-language summary

How many asteroids have we already photographed without realizing we’ve seen them before? We found four candidates in public telescope archives and traced a possible orbit for each one to predict where to look in 2027.

## Introduction

We started with two fields the Dark Energy Camera photographed repeatedly in March and April 2025. Could a large language model help us find the same objects in images taken years apart?

## Methods

Astra 6.3 with Codex helped us search the archives and write software to measure positions and fit orbits. We checked each candidate against known objects, fixed sources and image defects.

We left out one night at a time and used the remaining 2025 observations to predict the missing positions. We then repeated the test across the full archive record, leaving out one year at a time.

## Results

We measured 70 positions in 56 exposures. In all 22 nightly sequences, the predicted motion matched the images better than a stationary source or motion in any of the three other directions we tested.

Each candidate’s root mean square (RMS) position error across the withheld nights was below one arcsecond. The predictions varied more when we left out whole years. The last column shows the range of RMS errors for those years.

| Candidate | 2025 positions | Nights tested | Night test RMS | Years tested | Year test RMS range |
| --- | ---: | ---: | ---: | ---: | ---: |
| ELQUI13 | 17 | 6 | 0.526″ | 8 | 0.086″–0.344″ |
| LIMARI15 | 17 | 7 | 0.184″ | 4 | 1.263″–56.820″ |
| CHOAPA16 | 17 | 4 | 0.232″ | 3 | 3.462″–10.282″ |
| NANC1226 | 19 | 5 | 0.126″ | 3 | 0.084″–2.352″ |

**Our best-fit orbits**

We used these orbits for our forecasts. The heliocentric osculating elements refer to MJD 60790 TDB in the J2000 ecliptic frame. Each name links to a SPICE kernel.

| Candidate (.bsp) | a (au) | e | i (°) | Ω (°) | ω (°) | M (°) | Fit RMS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ELQUI13](https://www.keystoneintelligence.ai/research/asteroid-linkages/ELQUI13.bsp) | 5.270511 | 0.104592 | 14.1226 | 194.9161 | 243.3504 | 70.5830 | 0.130″ |
| [LIMARI15](https://www.keystoneintelligence.ai/research/asteroid-linkages/LIMARI15.bsp) | 4.694421 | 0.080564 | 8.6875 | 221.5539 | 11.5135 | 296.9447 | 0.269″ |
| [CHOAPA16](https://www.keystoneintelligence.ai/research/asteroid-linkages/CHOAPA16.bsp) | 2.685019 | 0.058480 | 21.6629 | 328.6944 | 109.1903 | 86.2670 | 0.101″ |
| [NANC1226](https://www.keystoneintelligence.ai/research/asteroid-linkages/NANC1226.bsp) | 2.540028 | 0.122206 | 6.4403 | 247.0439 | 225.7774 | 50.0431 | 0.116″ |

The columns give semimajor axis, eccentricity, inclination, longitude of the ascending node, argument of perihelion and mean anomaly. Fit RMS measures agreement with the observations used to fit each orbit.

## Discussion

All four sources appear to be moving. The harder question is whether we’ve connected the right sightings across years. Some sightings were already on record, but we found no convincing match to a complete orbit in the Minor Planet Center and SkyDex records we checked.

**Where to look in 2027**

Our initial predictions helped us choose which archival detections to keep. A stronger test is to see whether each candidate turns up where we expect, moving at the predicted rate, on two new nights.

We propose two one-hour visits per candidate from Cerro Tololo, Chile (W84). Times and ICRS coordinates are for mid-visit. Recalculate for your site and time.

| Candidate | UTC (MM-DD hh:mm) | RA (°) | Dec (°) | r mag | Motion (″/h) | Search radius |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| ELQUI13 | 05-04 04:20 | 215.30020 | -7.19119 | 22.59 | 19.3 | 30″ |
| ELQUI13 | 05-07 04:10 | 214.96246 | -7.02474 | 22.63 | 19.0 | 30″ |
| LIMARI15 | 05-31 04:30 | 244.00110 | -16.49426 | 22.15 | 22.6 | 41″ |
| LIMARI15 | 06-02 04:20 | 243.71103 | -16.40685 | 22.18 | 22.4 | 41″ |
| CHOAPA16 | 09-28 03:10 | 343.16162 | +9.48367 | 22.55 | 36.9 | 321″ |
| CHOAPA16 | 10-01 03:00 | 342.46093 | +9.44812 | 22.61 | 34.8 | 318″ |
| NANC1226 | 09-28 04:20 | 1.24218 | +10.61118 | 22.65 | 37.1 | 73″ |
| NANC1226 | 10-01 04:10 | 0.59861 | +10.26776 | 22.65 | 37.2 | 73″ |

We’d welcome follow-up measurements for any of the four candidates. Please compare both nights with the published predictions before updating the orbit.

**Data, contributors and acknowledgments**

We thank the observing teams behind DES/DECam at CTIO (NSF NOIRLab/AURA), CFHTLS (07AL02) via CADC, Pan-STARRS via the Minor Planet Center and ZTF via NASA/IPAC IRSA. We used ESA/Gaia/DPAC for calibration and the NOIRLab Source Catalog for earlier measurements. We also thank Spacewatch, the Catalina Sky Survey and the NASA/ESA/CSA Webb team (program 6480) for observations we used to test the proposed links.

[Full observing team, archive and funding credits](https://www.keystoneintelligence.ai/research/asteroid-linkages/sources.html)

[Paper](https://www.keystoneintelligence.ai/research/asteroid-linkages) · [Image viewer](https://www.keystoneintelligence.ai/space/asteroids) · [Observing windows and alternate fits](https://www.keystoneintelligence.ai/research/asteroid-linkages/windows.csv) · [Nightly predictions](https://www.keystoneintelligence.ai/research/asteroid-linkages/nightly.csv) · [Data and code](https://www.keystoneintelligence.ai/research/asteroid-linkages/supplement.zip)
