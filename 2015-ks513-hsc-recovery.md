---
id: 2015-ks513-hsc-recovery
name: "2015 KS513 · Candidate Subaru recovery"
short_description: "Six Subaru positions may extend this asteroid’s three-day record to 2019."
claim: "Six positions in 2019 Subaru images are consistent with a joint orbit for 2015 KS513 and its 14 published positions from 2015."
claim_type: recovery
kind: main-belt asteroid
moving: true
discoverer: "Raayo930 (@raayo930)"
discovered_date: "2026-12-14"
viewer: solar-orbit
coords:
  ra_deg: 174.545243602
  dec_deg: 2.983903436
  epoch_mjd: 58518.58245728
identifiers:
  - "2015 KS513"
  - "K15Kp3S"
images:
  cutout: findings/assets/2015-ks513-hsc-recovery/Orbit.webp
  cutout_label: "2015 KS513 · provisional orbit · ecliptic view"
  cutouts:
    - src: findings/assets/2015-ks513-hsc-recovery/Orbit.webp
      label: "Candidate orbit · May 2015 to February 2019"
    - src: findings/assets/2015-ks513-hsc-recovery/G.webp
      label: "HSC g · visit 164226 · 2019-02-04 13:58:44 UTC"
    - src: findings/assets/2015-ks513-hsc-recovery/I.webp
      label: "HSC i · visit 164468 · 2019-02-05 12:05:08 UTC"
  crosshair: false
  scale_label: "Orbit in au · HSC stamps ≈8.5″ across"
summary_rows:
  - label: Published
    value: "14 DECam positions · May 2015"
    dim: "MPC record checked 2026-12-14 JST"
  - label: Candidate recovery
    value: "6 HSC positions · February 2019"
    dim: "2 nights · S/N 20.9–35.1"
  - label: Joint fit
    value: "0.044″ RMS per coordinate"
    dim: "20 positions · 1,357 days · provisional"
viewer_data:
  el:
    a: 2.8586477125
    e: 0.0736289104
    i: 1.5387186963
    node: 358.0097599763
    peri: 341.1575284560
    M0: 267.5840471719
    n: 0.2039215468
    epoch: 2457164.7500000000
  obs_jd: [2457162.736970000, 2457162.740240000, 2457162.743480000, 2457162.746710000, 2457162.749950000, 2457164.754710000, 2457164.757950000, 2457164.764430000, 2457164.767600000, 2457165.667530000, 2457165.670800000, 2457165.674030000, 2457165.677280000, 2457165.680490000, 2458519.082457280, 2458519.126851672, 2458519.156216898, 2458519.965906071, 2458520.003560995, 2458520.006237077]
reproduce:
  repo: "https://github.com/raayo930/asteroid-recoveries"
  command: null
  files:
    - path: findings/code/2015-ks513-hsc-recovery/frames.csv
      label: HSC warps including masked frames
    - path: findings/code/2015-ks513-hsc-recovery/residuals.csv
      label: Joint fit and omitted-night residuals
    - path: findings/code/2015-ks513-hsc-recovery/orbit.json
      label: Provisional osculating elements and state
  data_inputs: "MPC OBS80 for 2015 KS513 and HSC-SSP PDR3 Wide, tract 9829"
credit:
  observed_by: "Cerro Tololo DECam (W84) and Subaru HSC-SSP (T09)"
  measured_by: "MPC archive (2015) and supplied coias_hsc_toolkit measurements (2019)"
  found_by: "Raayo930 · proposed recovery, AI-assisted orbital analysis"
data:
  survey: "HSC-SSP"
  release: "PDR3"
  usage_rules: "Public HSC data with acknowledgment below."
known_check:
  date: "2026-12-14"
  sources: ["MPC OBS80", "JPL SBDB", "Horizons", "supplied MPChecker and ITF logs"]
  result: "Known asteroid. The MPC snapshot has 14 W84 observations from May 2015."
reported_to: "MPC submission pending preparation"
---

## Evidence

The [MPC record](https://minorplanetcenter.net/db_search/show_object?object_id=2015+KS513) covers three nights in May 2015. The proposed association concerns two later nights. The first image projects the provisional joint orbit onto the ecliptic as seen from the north. The cyan and orange dots mark modeled positions on 22 May 2015 and 4 February 2019. The solid cyan arc connects the two dates. The dashed line continues the model through the rest of the revolution. Earth and Mars provide a scale reference.

The next two images are Subaru HSC cutouts, each centered on the moving source. The green circle marks the measured centroid and the cyan cross marks the search center. These are crops of the supplied annotated panels, with the original patch orientation.

## Measured

HSC-SSP PDR3 Wide g visits 164226, 164268 and 164296 on 2019-02-04 and i visits 164440, 164468 and 164470 on 2019-02-05 give six positions with S/N 20.9–35.1. The reported formal positional errors are 0.025–0.037 arcsec. The first position supplies the page coordinates. The [observing log](https://github.com/raayo930/asteroid-recoveries/tree/main/objects/2015-ks513) shows all six selected Subaru cutouts.

## Inferred

The short-arc JPL nominal orbit predicted positions 2.01–2.02 degrees away, outside the original 30 arcmin search. After the identity was suggested, an equal-weight joint fit to 20 positions spanning 1,357.27 days gave 0.0443 arcsec RMS per coordinate (W84 0.0513, T09 0.0195). We integrated a test particle under solar and eight planetary system forces with DE440s initial states, topocentric geometry and light time. The viewer shows the candidate fit at JD 2457164.75 TDB, J2000 ecliptic.

## Confidence

A strong candidate on positional consistency. Refitting from the joint solution with one night omitted at a time gave maximum radial offsets of 0.045 and 0.065 arcsec for the two Subaru nights. Each refit retained the other Subaru night. This local check does not measure the chance of a false association. The MPC has not confirmed this identification in the snapshot used.

## Left out

Masked HSC visits 164236, 164428 and 164478 supplied no usable position. All 14 W84 observations were included.

## Open questions

Independent remeasurement of the six original FITS warps, checking for parallel submissions and review by the MPC remain outstanding. At the first Subaru epoch the Skydex checker flagged nearby SkyBoT objects, with the nearest displayed, (147100) 2002 TV29, 176.4 arcsec away. The first-pass MPChecker and ITF logs concern the initial candidate search. The original provisional designation and discovery credit belong to the 2015 observations.

## Reproduce

The attached residuals.csv gives all 20 positions, their UTC times, station codes, computed-minus-observed offsets and omitted-night results. To check the reported RMS, square the two joint-fit offset columns, sum over the 20 positions, divide by 40 and take the square root. For each held-out date, take the largest excluded_night_offset_arcsec on that date. The orbit.json file gives the fitted barycentric state in au and au/day at JD 2457164.75 TDB. The fit used REBOUND IAS15, two light-time iterations and equal coordinate weights, with the Earth–Moon barycenter as a perturber. Each omitted-night fit started from the full solution. [JPL SBDB](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20KS513) · [HSC-SSP PDR3](https://doi.org/10.1093/pasj/psab122).

## Acknowledgments

The Hyper Suprime-Cam (HSC) collaboration includes the astronomical communities of Japan and Taiwan, and Princeton University. The HSC instrumentation and software were developed by the National Astronomical Observatory of Japan (NAOJ), the Kavli Institute for the Physics and Mathematics of the Universe (Kavli IPMU), the University of Tokyo, the High Energy Accelerator Research Organization (KEK), the Academia Sinica Institute for Astronomy and Astrophysics in Taiwan (ASIAA), and Princeton University. Funding was contributed by the FIRST program from the Japanese Cabinet Office, the Ministry of Education, Culture, Sports, Science and Technology (MEXT), the Japan Society for the Promotion of Science (JSPS), Japan Science and Technology Agency (JST), the Toray Science Foundation, NAOJ, Kavli IPMU, KEK, ASIAA, and Princeton University.

This paper makes use of software developed for Vera C. Rubin Observatory. We thank the Rubin Observatory for making their code available as free software at http://pipelines.lsst.io/.

This paper is based on data collected at the Subaru Telescope and retrieved from the HSC data archive system, which is operated by the Subaru Telescope and Astronomy Data Center (ADC) at NAOJ. Data analysis was in part carried out with the cooperation of Center for Computational Astrophysics (CfCA), NAOJ. We are honored and grateful for the opportunity of observing the Universe from Maunakea, which has the cultural, historical and natural significance in Hawaii.

## Corrections

2026-12-14 JST — Initial candidate analysis.
