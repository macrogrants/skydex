---
id: three-main-belt-identifications
name: Three proposed main-belt asteroid identifications
batch_count: 3
short_description: Six separate designations appear to trace three asteroids over 21 to 25 years.
claim: One orbit per pair fits 150 reported positions. Pan-STARRS-only fits predict 54 positions from other observatories with
  radial RMS below 0.61 arcsec per pair.
claim_type: link
kind: main-belt asteroid identifications
moving: true
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: '2026-12-13'
viewer: solar-orbit
images:
  fov_arcsec: 82
  scale_label: 82 arcsec field
  cutouts:
  - src: findings/assets/three-main-belt-identifications/epoch1.webp
    label: SDSS r, 2001-09-20 07:07:44 UTC
    crosshair:
    - 0.3633
    - 0.2496
  - src: findings/assets/three-main-belt-identifications/epoch2.webp
    label: SDSS r, 2001-09-20 08:20:08 UTC
    crosshair:
    - 0.6367
    - 0.7504
coords:
  ra_deg: 334.34640377
  dec_deg: 0.95159685
  epoch_mjd: 52172.297041
identifiers:
- 2016 GN44
- 2026 TR176
- 2018 FH25
- 2020 QA127
- 2005 GB183
- 2014 SE444
summary_rows:
- label: Positions
  value: '150'
- label: Other observatories
  value: 54 positions
- label: Combined radial RMS
  value: 0.245 to 0.380 arcsec
viewer_data:
  el:
    a: 2.549969687820633
    e: 0.1388096188503174
    i: 15.180849719841566
    node: 188.9274371141745
    peri: 176.16535318906375
    M0: 9.524421419416676
    n: 0.2420480270706378
    epoch: 2461200.5
  obs_jd:
  - 2452172.7979028523
  - 2452172.801374852
  - 2452172.8480528523
  - 2452172.851524852
  - 2457479.869549186
  - 2457479.8714791858
  - 2457479.8818491856
  - 2457479.8837691857
  - 2457479.8941591857
  - 2457479.906489186
  - 2457479.908439186
  - 2457480.8856491856
  - 2457480.8973391857
  - 2457480.9090191857
  - 2458487.8868507408
  - 2458487.899360741
  - 2458487.911850741
  - 2458961.7897307593
  - 2458961.802430759
  - 2458961.814950759
  - 2459902.8769767266
  - 2459902.883531727
  - 2459902.888704727
  - 2459902.893865727
  - 2459909.0161777283
  - 2459909.0266687283
  - 2459909.037232728
  - 2460386.9717317587
  - 2460386.985537759
  - 2460386.999334759
  - 2460387.013158759
  - 2461320.016278722
  - 2461320.0394427218
  - 2461320.051057722
  - 2461362.985883727
  - 2461362.998856727
  - 2461363.0118237273
  - 2461363.024821727
  - 2461374.90616573
  - 2461374.91964173
  - 2461374.93337973
  orbits_file: findings/code/three-main-belt-identifications/catalog.csv
reproduce:
  command: cd findings/code/three-main-belt-identifications && python fetch_inputs.py && python rerun.py
  files:
  - path: findings/code/three-main-belt-identifications/rerun.py
    label: Refit and cross-predict the three links and controls
  - path: findings/code/three-main-belt-identifications/orbit.py
    label: Barycentric propagator and observer model
  - path: findings/code/three-main-belt-identifications/seeds.json
    label: MPCORB starting elements at JD 2461200.5
  - path: findings/code/three-main-belt-identifications/catalog.csv
    label: Fitted elements and residuals
  - path: findings/code/three-main-belt-identifications/belt.py
    label: MPCORB screen and three shuffled controls
  - path: findings/code/three-main-belt-identifications/reproduction.txt
    label: Convergence and survey holdouts
  - path: findings/code/three-main-belt-identifications/wide.csv
    label: Image peak measurements with four arcsecond search radius
  - path: findings/code/three-main-belt-identifications/sloan.py
    label: Registered SDSS images
  - path: findings/code/three-main-belt-identifications/inputs.csv
    label: Source URLs, request bodies and hashes
  - path: findings/code/three-main-belt-identifications/rebuild_images.py
    label: Predict and measure six SDSS images
  - path: findings/code/three-main-belt-identifications/fetch_inputs.py
    label: Read public archived inputs by their recorded URLs
  - path: findings/code/three-main-belt-identifications/A_combined.csv
    label: Derived residuals A_combined
  - path: findings/code/three-main-belt-identifications/B_combined.csv
    label: Derived residuals B_combined
  - path: findings/code/three-main-belt-identifications/C_combined.csv
    label: Derived residuals C_combined
  - path: findings/code/three-main-belt-identifications/A_sites.csv
    label: Derived residuals A_sites
  - path: findings/code/three-main-belt-identifications/B_sites.csv
    label: Derived residuals B_sites
  - path: findings/code/three-main-belt-identifications/C_sites.csv
    label: Derived residuals C_sites
  data_inputs: MPC OBS80 and stations, JPL DE440s, SDSS DR17 calibrated frames. See inputs.csv. Mutable records may change.
credit:
  observed_by: SDSS, Pan-STARRS, Catalina and other teams listed by MPC observatory code in the residual tables.
  measured_by: Original survey teams. Orbit fits and image checks by Logan Jacobs with Codex Astra.
  found_by: "No discovery credit claimed by Logan Jacobs. Tested proposed links between existing asteroid designations with Codex Astra. Discovery credit remains with the original observers."
data:
  survey: MPCORB, MPC observation archive, SDSS
  release: 2026-12-13 snapshot, DR17 images, JPL DE440s
  usage_rules: Public archive research. Retain MPC and survey credit. Derived diagnostics and small cutouts only.
known_check:
  date: '2026-12-13'
  sources:
  - MPC query-identifier
  - MPCORB
  - JPL SBDB
  - Lowell astorb
  - SkyDex
  - MPEC 2026-W87 and 2026-XC2
  - SDSS moving-source catalog
  result: Six separate primary designations. No link among these pairs in the checked public records. Pending or unpublished identifications
    cannot be excluded.
reported_to: not yet
---

## Evidence

The three proposed links below concern already observed asteroids. Each pair had two separate primary designations in the [Minor Planet Center identifier service](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/query-identifier/) on 13 December 2026. The identifiers had no secondary designations listed. The same lookup correctly linked 2006 FR41 to (164489). MPC acceptance and priority are open.

| Link | Proposed identification | Observation span | Positions | Combined radial RMS | Other-site RMS |
|---|---|---|---:|---:|---:|
| A | 2016 GN44 = 2026 TR176 | 20 Sep 2001 to 30 Nov 2026 | 41 | 0.282″ | 0.607″ (8) |
| B | 2018 FH25 = 2020 QA127 | 1 Oct 2005 to 1 Dec 2026 | 62 | 0.380″ | 0.562″ (31) |
| C | 2005 GB183 = 2014 SE444 | 10 Apr 2005 to 7 Dec 2026 | 47 | 0.245″ | 0.258″ (15) |

The last column tests orbits fitted to F51 and F52 alone against every position at other observatories. For each link we retained every selected optical position. The largest individual residual in the three combined fits was 0.995″. Catalog orbits guided selection and initialization. These tests withhold data from the fit but do not constitute a blind discovery trial.

## Measured

**A.** The 17 positions filed under 2026 TR176 alone predict all 24 under 2016 GN44 with 0.657″ radial RMS. In the reverse direction, the RMS is 0.533″. The later designation's orbit projects onto two SDSS r images taken on 20 September 2001. The measured displacement over 72.39 minutes is 46.79″ against 46.87″ predicted. The two brightest smoothed pixels within 4″ are 1.52″ and 1.49″ from prediction. Their relative motion agrees more closely than their absolute positions.

The [SDSS moving-source table](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/A%2BA/652/A59) supplies run 2583, field 209 and run 2585, field 52, both camcol 6. The r-band detection rows 1235990 and 1235932 carry no designation in that table. These exposures underlie existing astrometry. They verify the moving image and add no new observing dates. The initial 1.5″ aperture included bright pixels but constrained the peak. The 4″ audit found a competing brighter peak in the second i image. We use the two r frames for displacement. The displayed crosshairs mark the measured positions.

**B.** The separate fits predict the other designation with 1.56″ and 2.18″ RMS. On 30 September 2010 the two codes alternate in eight distinct Mount Lemmon exposures within 27 minutes. The close timing warrants checking the original source extraction for blends. No raw B frames were inspected.

**C.** The earlier designation predicts the later one to 0.44″ RMS. The reverse extrapolation gives 4.27″ RMS, the weakest directional result. Removing every non-Pan-STARRS observatory from the fit predicts the 15 omitted positions with 0.258″ RMS, including older observations and the December 2026 WFST detections. [MPEC 2026-W87](https://minorplanetcenter.net/mpec/K26/K26W87.html) printed the two orbits separately. Their proximity was already apparent in public data. No raw C frames were inspected.

## Inferred

We searched 1,298,761 MPCORB entries with epoch 2026 June 9, at least three oppositions, orbital uncertainty code 0 through 3, and semimajor axis between 1.8 and 3.5 au. The screen compared log semimajor axis, eccentricity, sine inclination, ascending node and longitude of perihelion. It produced 1,335 pairs below the 10 m/s similarity threshold, versus 1, 6 and 2 in three angular shuffles within 0.01 au bins. This metric is a ranking statistic, not an encounter speed. Shuffling destroys real families and cannot estimate a calibrated false-identification rate.

After inspecting ranks we tested the six closest pairs plus the additional pair with mean-anomaly difference under 0.05°. Joint fits rejected 2013 TZ177 with 2025 MK398 (10.82″), (469759) with 2016 QZ123 and (90265) with 2015 WQ25 (both over 400″). The [known distinct pair 2010 UM26 and 2010 RN221](https://arxiv.org/abs/2208.06207) ranked third and failed the one-body fit at 13.90″. Shifting one designation by ±10 arcseconds of RA coordinate before refitting gave 1.75″ to 3.86″ across six trials. These are sensitivity checks, not a population false-positive rate.

## Confidence

High confidence in A as an orbital association. B and C are strong candidates with the caveats above. This work proposes three catalog identifications. It does not establish who first proposed them, whether anyone else has already submitted them, or that three new bodies were found. The MPC labels 2016 GN44 a [forced orbit](https://docs.minorplanetcenter.net/mpc-ops-docs/orbits/object-types/). The fitted measurements matter more than the legacy orbit label. JPL's snapshots had shorter arcs in some cases, including only ten 2016 positions for GN44. Lowell includes MPC-derived records. Agreement between lists alone is insufficient.

## Left out

No additional cuts on residuals. The dynamical model uses a point-mass Sun and eight planetary systems from DE440s, an Earth-Moon barycenter for perturbations, a geocentric Earth plus rotating observatory for the observer, and iterated light time. It omits massive asteroids, general relativity, nongravitational effects and survey-specific debiasing. We used equal weights. Residuals are sky-plane distances including the declination factor. Sky coordinates above refer to the first Sloan r observation of A. Orbital elements in the viewer are heliocentric J2000 ecliptic at JD 2461200.5 TDB. Per-link numerical precision is for reproducibility.

## Open questions

An independent MPC orbit fit and current identification queue check are decisive. A close physical pair, systematic astrometry or an earlier private submission could change the disposition. No observation or identification was sent. The relevant formal channel is [MPC DES-to-DES](https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/).

## Reproduce

Use Python 3.11, NumPy, SciPy, Astropy, jplephem, requests, Pillow and matplotlib. From the attached code directory run python fetch_inputs.py and python rerun.py. Exact public requests and digests are in inputs.csv. The fetcher stops on a changed response. For the image check, place the six image rows from inputs.csv at their recorded filenames and run python rebuild_images.py followed by python sloan.py. To repeat the initial search use the pinned MPCORB.DAT.gz snapshot named mpc2.gz with python belt.py. Starting elements for the individual fits are preserved separately. The original MPCORB snapshot and full local archive include records that may change at their remote locations.

SDSS imaging credit to the Sloan Digital Sky Survey and its participating institutions. The moving-source extraction is by Sergeyev and Carry (2021). Observation designations, sites and astrometry are as archived by MPC. Planetary ephemeris credit to NASA/JPL.

## Corrections

Initial analysis, 13 December 2026.

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
