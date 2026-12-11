---
id: tess-decam-dtn0002
name: DTN0002
short_description: "170-290 km scattered-disk object near perihelion, on a tilted, 350-year orbit"
subtitle: "TNO candidate · a = 49.6 AU · e = 0.42 · i = 33.9 deg · TESS 2019-2025 + DECam 2019-2025"
claim: "Candidate trans-Neptunian object (DTN0002) found by an AI-run shift-and-stack search of NASA TESS full-frame images (2019, 2021, 2023, 2025) and recovered in archival CTIO DECam (W84) images on 12 nights from 2019-01-24 to 2025-02-26. One two-body orbit fits all 18 DECam positions with residuals of 0.3\" or less (0.03\" rms in RA, 0.10\" in Dec): a = 49.6 AU, e = 0.42, i = 33.9 deg, perihelion 28.6 AU in 2027, H_V ~ 6.5 (about 170-290 km)."
claim_type: new discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-10"
viewer: solar-orbit
coords:
  ra_deg: 123.1377044
  dec_deg: -15.8290458
  epoch_mjd: 58507.20975
identifiers:
  - DTN0002
  - "MPC submission 2026-12-11T05:24:21.277_0000COd4"
  - doi:10.5281/zenodo.25084997
images:
  crosshair: false
  cutouts:
    - src: findings/assets/tess-decam-dtn0002/d01_20190124_z.webp
      label: "DECam z · 2019-01-24 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/n01_20190125_r.webp
      label: "DECam r · 2019-01-25 · same sky, empty"
    - src: findings/assets/tess-decam-dtn0002/d02_20190126_r.webp
      label: "DECam r · 2019-01-26 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/n02_20190124_z.webp
      label: "DECam z · 2019-01-24 · same sky, empty"
    - src: findings/assets/tess-decam-dtn0002/d03_20190127_r.webp
      label: "DECam r · 2019-01-27 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/n03_20190124_z.webp
      label: "DECam z · 2019-01-24 · same sky, empty"
    - src: findings/assets/tess-decam-dtn0002/d04_20200131_g.webp
      label: "DECam g · 2020-01-31 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/d05_20210228_i.webp
      label: "DECam i · 2021-02-28 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/d06_20240112_g.webp
      label: "DECam g · 2024-01-12 · object in the circle"
    - src: findings/assets/tess-decam-dtn0002/d07_20250226_N395.webp
      label: "DECam N395 · 2025-02-26 · object in the circle"
  cutout_label: "CTIO DECam (W84) archival images · 24\" stamps (N up, E left) · red circle marks the object"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a 49.6 AU · e 0.42 · i 33.9 deg"
    dim: "q 28.6 AU · Q 70.6 AU · P ~ 349 yr · perihelion 2027"
  - label: data
    value: "TESS 2019, 2021, 2023, 2025 · DECam 2019-2025"
    dim: "18 DECam (W84) positions on 12 nights · residuals <= 0.3\""
  - label: brightness
    value: "r ~ 21.1 (DECam) · H_V ~ 6.5"
    dim: "about 290 km at albedo 0.05, 170 km at 0.15"
  - label: known check
    value: "no known object at the DECam positions"
    dim: "JPL Small-Body Identification, 2026-12-11"
  - label: reported
    value: "MPC, 2026-12-11, accepted for processing"
    dim: "submission 2026-12-11T05:24:21.277_0000COd4 · Zenodo doi:10.5281/zenodo.25084997"
viewer_data:
  export_pill: "a = 49.6 AU · e = 0.42 · i = 33.9 deg · H_V ~ 6.5"
  el:
    a: 49.5987
    e: 0.4227
    i: 33.9456
    node: 227.1659
    peri: 287.214
    M0: 353.2573
    n: 0.0028216224
    epoch: 2459234.83116
  obs_jd:
    - 2458507.709755
    - 2458508.570972
    - 2458508.723361
    - 2458509.57293
    - 2458509.636564
    - 2458510.660961
    - 2458522.780794
    - 2458879.70549
    - 2458879.79732
    - 2458885.743917
    - 2459236.580408
    - 2459273.665581
    - 2460312.751715
    - 2460312.794182
    - 2460321.723408
    - 2460321.725144
    - 2460732.661794
    - 2460732.670488
  nights:
    - [2458507.709755, 0, W84]
    - [2458508.570972, 0, W84]
    - [2458508.723361, 0, W84]
    - [2458509.57293, 0, W84]
    - [2458509.636564, 0, W84]
    - [2458510.660961, 0, W84]
    - [2458522.780794, 0, W84]
    - [2458879.70549, 0, W84]
    - [2458879.79732, 0, W84]
    - [2458885.743917, 0, W84]
    - [2459236.580408, 0, W84]
    - [2459273.665581, 0, W84]
    - [2460312.751715, 0, W84]
    - [2460312.794182, 0, W84]
    - [2460321.723408, 0, W84]
    - [2460321.725144, 0, W84]
    - [2460732.661794, 0, W84]
    - [2460732.670488, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/tess-decam-dtn0002/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (18 DECam positions)"
  repo: null
  data_inputs: "NASA TESS full-frame images, sectors 7, 34, 61 and 89 (MAST); DECam InstCal images from the NOIRLab Astro Data Archive, programs 2018A-0386, 2019A-0305, 2019B-0323, 2021A-0149, 2014B-0404 and 2025A-568024"
credit:
  observed_by: "NASA TESS; CTIO 4-m Blanco DECam: programs 2018A-0386, 2019B-0323 and 2021A-0149 (PI A. Zenteno), 2019A-0305 (DELVE, PI A. Drlica-Wagner), 2014B-0404 (DECaLS, PI D. Schlegel) and 2025A-568024 (PIs Chiti and Do)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "NASA TESS full-frame images; CTIO 4-m Blanco DECam (W84)"
  release: "TESS FFIs via MAST; DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-11"
  sources:
    - "JPL Small-Body Identification (station W84) at the DECam positions of 2019-01-25, 2021-02-28 and 2025-02-26, and at the 2021, 2023 and 2025 TESS epochs"
    - "Skydex trans-Neptunian entries as of 2026-12-11, including the 407-object DECam archive list"
    - "Gaia DR4 TNO search (J. Gao, 2026): 40 objects, 39 known and one new, which is DTN0001"
  result: "No known body within 3' of the DECam positions, and none within 0.15 deg at the TESS epochs; on 2019-01-25 the nearest known objects are five main-belt asteroids 8' to 38' away. No Skydex entry matches the orbit or any position. At V ~ 21 the object is at or below the faint limit of Gaia's on-board detections."
reported_to: "IAU Minor Planet Center, 2026-12-11, submission 2026-12-11T05:24:21.277_0000COd4 (accepted for processing); SARC (T. Linder) informed 2026-12-11; evidence archived on Zenodo, doi:10.5281/zenodo.25084997 (2026-12-11)"
---

## Evidence
- A shift-and-stack search of NASA TESS full-frame images, run by Claude, found a faint source moving along one path in sector 34 (January-February 2021). Each visit was split into two halves, and the source shows up in both (S/N 7.5 and 11.4).
- The same search then found it at the places its orbit predicted in sector 7 (January 2019; S/N 6.7 and 4.9) and sector 61 (January 2023; S/N 9.4 in the first half only). In sector 89 (February-March 2025), a blind search of the whole field found it as the strongest moving source (S/N 13.7 and 12.2), 30-41" from the predicted place.
- The TESS orbit predicted where the object should be in archival DECam images. It is there on 12 nights between 2019-01-24 and 2025-02-26. The orbit fitted to TESS alone had already predicted the first DECam position to within 1".
- In January 2019 the same patches of sky are empty on other nights. The cutouts pair three detections with their empty sky.
- It moves with the orbit: every detection sits within 0.3" of it, while a fixed source would drift about 4" per hour against it. On 2024-01-03, two exposures taken an hour apart both fall within 0.07" of the orbit.
- It is a point source with the same width as the stars in each image.
- Caveats: in sector 61 the second half of the visit shows nothing at the predicted place. On four more DECam nights the object could not be measured: it sat within 2.5" of a bright star (2020-02-07, 2023-10-05), fell off the CCD images retrieved (2020-11-25), or the seeing was 2" with thin cloud (2021-01-23, S/N ~5 at the predicted place).

## Measured
DECam (W84) positions from Gaussian PSF fits on the InstCal images with each image's own WCS: Gaia DR3 for the newer processings, Gaia DR2 for the older ones. Errors 0.05" to 0.21": the centroid error combined with 0.05" for the WCS. Magnitudes from the pipeline zero points (Pan-STARRS1); the two N395 narrow-band exposures have no magnitude.

| UTC (mid-exposure) | RA (deg) | Dec (deg) | mag | band |
|---|---|---|---|---|
| 2019-01-24 05:02:02.8 | 123.1377044 | -15.8290458 | 20.96 | z |
| 2019-01-25 01:42:11.9 | 123.1134977 | -15.8250324 | 21.21 | r |
| 2019-01-25 05:21:38.4 | 123.1091462 | -15.8242968 | 21.14 | z |
| 2019-01-26 01:45:01.2 | 123.0853225 | -15.8200320 | 21.08 | r |
| 2019-01-26 03:16:39.1 | 123.0835044 | -15.8197195 | 21.15 | r |
| 2019-01-27 03:51:47.0 | 123.0547406 | -15.8142192 | 21.08 | r |
| 2019-02-08 06:44:20.6 | 122.7225348 | -15.7221720 | 21.74 | g |
| 2020-01-31 04:55:54.3 | 125.6619791 | -16.7035155 | 21.42 | g |
| 2020-01-31 07:08:08.5 | 125.6593847 | -16.7029157 | 21.44 | g |
| 2020-02-06 05:51:14.4 | 125.4944680 | -16.6577828 | 20.78 | i |
| 2021-01-22 01:55:47.3 | 128.6648855 | -17.6278270 | 20.69 | i |
| 2021-02-28 03:58:26.2 | 127.6812717 | -17.2804114 | 20.85 | i |
| 2024-01-03 06:02:28.1 | 137.7521289 | -20.0155434 | 21.04 | z |
| 2024-01-03 07:03:37.3 | 137.7511783 | -20.0158239 | 21.13 | z |
| 2024-01-12 05:21:42.5 | 137.5390163 | -20.0582253 | 21.56 | g |
| 2024-01-12 05:24:12.4 | 137.5389792 | -20.0581698 | 21.66 | g |
| 2025-02-26 03:52:59.0 | 139.2429167 | -20.5421932 | - | N395 |
| 2025-02-26 04:05:30.2 | 139.2427005 | -20.5421034 | - | N395 |

## Inferred
- Heliocentric two-body orbit (ecliptic J2000, epoch 2021 Jan 20.33 TDB) from the 18 DECam and seven TESS positions, with light-time and the observatory position: a = 49.60 AU (barycentric 50.04 AU), e = 0.4227, i = 33.946 deg, node 227.166 deg, argument of perihelion 287.214 deg, perihelion 28.63 AU, aphelion 70.56 AU, period about 349 years. The formal errors are tiny; an N-body fit by the MPC will be more reliable.
- Perihelion is due around August 2027. On 2026-12-11 the object is 28.6 AU from the Sun, inside Neptune's orbit.
- With q below Neptune's distance and a ~ 50 AU, it belongs to the scattered disk.
- H_g = 6.81, H_r = 6.36, H_i = 6.02 and H_z = 6.30, with an assumed phase slope of 0.14 mag/deg. g - r = 0.45 is close to solar. H_V ~ 6.5 gives a diameter of about 290 km at a geometric albedo of 0.05, 230 km at 0.08 and 170 km at 0.15.

## Confidence
Claude's estimate is about 99.9% that the object is real. This is a judgment, not a computed probability. It rests on 18 DECam positions on 12 nights over six years and four TESS visits, all on one orbit.

## Left out
- The TESS positions were not reported to the MPC, because TESS pixels are 21" wide.
- The TESS stacks and the search code are not public yet, because the search is still running. They will follow after review.

## Open questions
- MPC and SARC review of the archival DECam astrometry.
- The object is observable now: about V 21.1 in Hydra (RA 9h48m, Dec -21.7 deg), at opposition in February 2027. New positions would extend the arc to 2026-2027.
- An N-body orbit, to check for a mean-motion resonance with Neptune, and colours and a thermal measurement, to pin down the size and the albedo.

## Reproduce
DECam: InstCal images from the NOIRLab Astro Data Archive (programs 2018A-0386, 2019A-0305, 2019B-0323, 2021A-0149, 2014B-0404 and 2025A-568024), PSF fits on their own WCS. The astrometry is attached as ADES PSV. The evidence report, the ADES astrometry and the figures are archived on Zenodo: https://doi.org/10.5281/zenodo.25084997. TESS: full-frame images of sectors 7, 34, 61 and 89 from MAST; the search code will follow.

## Corrections
- 2026-12-11: first posting.
- 2026-12-11: added the Zenodo DOI, doi:10.5281/zenodo.25084997.
