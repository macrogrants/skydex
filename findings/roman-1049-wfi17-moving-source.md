---
id: roman-1049-wfi17-moving-source
name: A moving source in eight Roman COSMOS exposures on 8 December 2026
short_description: A faint source moves 2.79 arcseconds southeast in just under 13 minutes across two Roman filters.
claim: Roman WFI17 recorded a candidate moving source at 12.93 arcseconds per hour with no close identification
  in the tested predictions.
claim_type: candidate detection
status: candidate
kind: moving-object-tracklet
moving: true
discoverer: Ruturaj Bhosale (@RUTURAJROCks)
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-1.webp
    label: 02:54:00 UTC · F062
    crosshair:
    - 0.7758
    - 0.3229
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-2.webp
    label: 02:55:42 UTC · F062
    crosshair:
    - 0.7011
    - 0.3688
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-3.webp
    label: 02:57:26 UTC · F062
    crosshair:
    - 0.6296
    - 0.4178
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-4.webp
    label: 02:59:11 UTC · F062
    crosshair:
    - 0.5528
    - 0.4669
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-5.webp
    label: 03:01:45 UTC · F158
    crosshair:
    - 0.4484
    - 0.5319
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-6.webp
    label: 03:03:27 UTC · F158
    crosshair:
    - 0.375
    - 0.5817
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-7.webp
    label: 03:05:12 UTC · F158
    crosshair:
    - 0.2951
    - 0.6332
  - src: findings/assets/roman-1049-wfi17-moving-source/frame-8.webp
    label: 03:06:56 UTC · F158
    crosshair:
    - 0.2222
    - 0.6767
  fov_arcsec: 4.25
  scale_label: 4.25″ field · north up, east left
coords:
  ra_deg: 150.613132027
  dec_deg: 2.102896667
  epoch_mjd: 61382.12083767905
identifiers:
- Roman 1049 WFI17 36-40-24 (internal track label)
- ICRS 150.613132 +2.102897 at MJD 61382.120838 UTC
summary_rows:
- label: Exposures
  value: 4 F062 + 4 F158
- label: Time span
  value: 12.94 minutes
- label: Apparent motion
  value: 12.93″/h
- label: Radial fit RMS
  value: 0.0124″
viewer_data:
  plot:
    mode: scatter
    title: Eastward displacement from the first detection
    x_label: Minutes since first detection
    y_label: East offset (arcsec)
    series:
    - label: F062
      style: points
      points:
      - - 0.0
        - 0.0
      - - 1.6942
        - 0.31755
      - - 3.4404
        - 0.62122
      - - 5.188
        - 0.94778
    - label: F158
      style: points
      points:
      - - 7.7577
        - 1.39178
      - - 9.4519
        - 1.70342
      - - 11.1968
        - 2.04331
      - - 12.943
        - 2.3532
reproduce:
  command: python3 findings/code/roman-1049-wfi17-moving-source/replay.py
  files:
  - path: findings/code/roman-1049-wfi17-moving-source/astrometry.csv
    label: Roman positions, times, catalog flags and aperture measurements
  - path: findings/code/roman-1049-wfi17-moving-source/replay.py
    label: Fit the track and tabulate selection and recovery
  - path: findings/code/roman-1049-wfi17-moving-source/selection.csv
    label: Track counts and quality decisions for real and swapped visits
  - path: findings/code/roman-1049-wfi17-moving-source/known.csv
    label: Known-object recovery and cut audit
  - path: findings/code/roman-1049-wfi17-moving-source/orbit-screen.csv
    label: Refined nominal orbit offsets and rate differences for lead and control
  data_inputs: Public Roman program 1049, L4 source catalogs and L2 calibrated images and WCS products. Exact exposure
    stems in astrometry.csv.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, WFI program 1049 (PI Jacob Jencson)
  measured_by: Ruturaj Bhosale with OpenAI Codex
  found_by: Ruturaj Bhosale
data:
  survey: Roman WFI COSMOS commissioning observations
  release: Public program 1049, RAPID CAR-198 Implementation
  usage_rules: Derived measurements and cutouts from public STScI Roman archive products.
known_check:
  date: '2026-12-12'
  sources:
  - Skydex findings and supporting tables at 010a105
  - JPL Small-Body Identification API, two-pass V ≤ 26 with Roman observer state
  - IMCCE SkyBoT with approximate Earth-to-Roman correction
  - MPCORB (11 December snapshot), MPC isolated tracklets and near-duplicate API (12 December)
  result: No close match in the tested predictions. The nearest refined nominal orbit was 712613 (2014 UG255), 236″
    away. All eight MPC near-duplicate queries returned empty. Catalogs share orbit data. An existing object with
    an uncertain orbit remains possible.
reported_to: not yet
---

## Evidence

A compact source crosses a fixed patch of sky in four F062 exposures and continues along the same path in four F158 exposures. Fitting only F062 predicts every F158 centroid within 0.034″. Both filters entered the selection, so this tests consistency within a single visit. The viewer shows the measured east offset because the distance is unknown.

The source falls at widely separated detector positions as Roman dithers. Inspection of the eight calibrated cutouts shows no persistent bad column, bright spike or saturated core along its path. Each four-pixel-radius aperture has positive flux after subtracting the median in an 8–13 pixel annulus. No aperture pixels carry either of the two low DQ bits. The first two catalog image flags are 4 (jump detection). PSF and warning flags are zero throughout. The last infrared detection is fainter and the masked corner is away from the source.

The search covered 2,559,505 detections across 864 catalogs from 24 October, 12 November and 8 December. Before pairing the real visits, I cyclically swapped whole four-exposure infrared sequences across dates at the same pointing, preserving their internal cadence. The search returned **128 tracks versus 1.5 per scrambled run** (2 and 1). Unequal footprints and two permutations limit the control. This comparison measures chance alignments, not the probability that this source is new.

A blind search recovered 74 of 79 eligible known object-date combinations. Eligibility required a predicted rate of 5–90″/h and a detection within 0.5″ of the prediction in at least three exposures per filter at one pointing. Recovery required a nearest JPL prediction within 2″ and a rate-vector difference below 2″/h. This conditions on detectable sources with accurate predictions. The stricter, exploratory cuts retained only 16 of those 79.

## Measured

The first position is RA 150.613132°, Dec +2.102897° (ICRS) at approximately 02:54:00 UTC on 8 December. The last is 150.613786°, +2.102479° at 03:06:57 UTC. Median catalog Kron magnitudes are 23.89 AB in F062 and 23.65 AB in F158. The time convention is start plus half the 60.08694 s effective exposure. The midpoint between header start and end is about 1.58 s later, a nearly common shift. WFI17 header times agree with the WFI01 timing used in the scan.

The joint fit gives +10.88″/h east and −6.99″/h north. The two filters separately give speeds of 13.01 and 13.28″/h. The radial RMS of 0.0124″ describes internal scatter. Absolute astrometric and timing uncertainties have not been independently calibrated.

## Inferred

The motion is consistent with a Solar System object. The 12.94-minute arc does not establish a distance, orbit, physical class or new designation.

The [JPL search](https://ssd-api.jpl.nasa.gov/doc/sb_ident.html) used a Roman heliocentric state from the exposure metadata. The [SkyBoT](https://vo.imcce.fr/webservices/skybot/) comparison shifted geocentric predictions using the observer baseline and listed distances. Both recovered 10193 Nishimoto in a control field. The nearest prediction in each comparison was about 236″ away.

I screened 1,599,031 [MPCORB](https://data.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz) nominal orbits at 03:00 UTC using two-body propagation and light time. Integrating the 134 distinct objects within 0.5° of the lead or control with approximate perturbations from eight planets recovered control asteroid 839808 within 0.18″. The closest refined orbit to the lead differed by 236″ and 7.48″/h. In the attached table, 36-40-8 is the control, sep is in arcseconds and dv in arcseconds per hour.

The MPC duplicate service recovered its f9671 example and returned null for each of eight queries within 10″ and 60 s. The isolated-tracklet file recovered three P22qzt7 records. No entries lay within 2° and one day of the track, but that window contained no Roman station 289 observations. Skydex [CT1](https://skydex.org/roman-cosmos-distant-object-ct1) and [MOV-1049-A](https://skydex.org/roman-eight-distant-mover-candidates) were 28.6′ and 33.5′ away that night.

The Skydex checker flagged 11 entries inside its 2° moving-source radius, all on proximity alone. The closest, [JWST COSMOS-Web 75](https://skydex.org/jwst-cosmos-web-75-moving-object), is 12.12′ away and was observed in January 2024. No shared identifier or matching reported track was found. The automated SkyBoT row lists 2016 UK74, 2013 OV6 and 2014 UG255. The Roman-centered orbit estimates put them about 877″, 930″ and 236″ away, respectively. Cross-epoch linkage remains untested.

## Confidence

High confidence in apparent motion by visual and numerical judgment. Identification remains open. Shared catalog inputs, uncertain orbits, magnitude limits and the initial orbit screen can hide a counterpart. No covariance search or independent second night is available.

## Left out

All eight detections are included. The original linking required at least three points per band, optical seed speeds of 5–90″/h, positional tolerances of 0.14″ in F062 and 0.75″ in F158, and joint radial RMS at most 0.09″ with maximum residual at most 0.16″.

After inspecting the results I restricted the shortlist to eight points, RMS below 0.05″, zero warning flags, image flags 0 or 4, FWHM below 1.2″ and detection significance above 7 in each exposure. These cuts left 23 real tracks and zero in either swap. Among the 74 recovered known tracks the successive counts were 47, 41, 39, 17, 17 and 16. I chose 36-40-24 for its low residuals and large separation from catalog predictions. The other 127 tracks are outside this single-source report. The selection table includes every track and its final cut decision.

## Open questions

Can another epoch extend the arc, or can an updated orbit reproduce the position and the two components of motion from Roman?

## Reproduce

Run the attached replay with Python 3.10+, NumPy and pandas. It fits the eight positions in a local tangent plane and recounts the saved selections and recoveries. It does not rerun source extraction, orbit propagation or the archive search. The selection runs swap1 and swap2 are the two cyclic controls. In known.csv, epochs 0, 16 and 32 correspond to October, November and December.

For each exposure stem in astrometry.csv, append _cat.parquet under [L4](https://stpubdata.s3.amazonaws.com/roman/public/1049/L4/) or _cal.asdf and _wcs.asdf under [L2](https://stpubdata.s3.amazonaws.com/roman/public/1049/L2/). Cutouts use a local affine fit to 40 nearby catalog sources, north up and east left, with separate contrast scaling. Black pixels include masked or uncovered areas.

## Corrections

None at first posting.
