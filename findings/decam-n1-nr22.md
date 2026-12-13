---
id: decam-n1-nr22
name: N1 and NR22
batch_count: 2
short_description: Two candidates beyond Neptune, one linked to earlier observations in China
claim: N1 is a new trans-Neptunian candidate on a 12-year DECam arc, and NR22 is a candidate eight-year linkage
  of DECam positions to the previously reported WFST tracklet W01802.
claim_type: link of existing observations
status: candidate
kind: trans-Neptunian candidates
moving: true
discoverer: Jinshuo Zhang (@DanielZhangUW), Jinbo Zhang (@powerofjinbo)
discovered_date: '2026-12-12'
viewer: solar-orbit
coords:
  ra_deg: 121.8555483728029
  dec_deg: 15.554023261034057
  epoch_mjd: 56362.13647622685
identifiers:
- DECam N1 (Jinshuo Zhang and Jinbo Zhang)
- DECam NR22 (Jinshuo Zhang and Jinbo Zhang)
- W01802 (O18, 2023-11-10, NR22 only)
images:
  cutout: findings/assets/decam-n1-nr22/n1-2013-03-11-r.webp
  cutout_label: N1 · DECam r · 2013-03-11 UTC
  cutouts:
  - src: findings/assets/decam-n1-nr22/n1-2013-03-11-r.webp
    label: N1 · DECam r · 2013-03-11 UTC
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/decam-n1-nr22/n1-2025-03-29-r.webp
    label: N1 · DECam r · 2025-03-29 UTC
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/decam-n1-nr22/nr22-2018-10-13-r.webp
    label: NR22 · DECam r · 2018-10-13 UTC
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/decam-n1-nr22/nr22-2023-10-23-z.webp
    label: NR22 · DECam z · 2023-10-23 UTC
    crosshair:
    - 0.5
    - 0.5
  crosshair:
  - 0.5
  - 0.5
  fov_arcsec: 18
  scale_label: 18″ field · north up · east left
summary_rows:
- label: N1
  value: 24 positions on 16 dates
  dim: DECam · 2013 to 2025 · RMS 0.106″
- label: NR22
  value: 18 positions on 14 dates
  dim: DECam and WFST · 2016 to 2024 · RMS 0.126″
- label: Heliocentric distance
  value: 35.19 and 51.96 au
  dim: N1 and NR22 on 2026-12-13 UT
- label: WFST test
  value: 0.217″ predicted RMS
  dim: Three published W01802 positions omitted from the fit
viewer_data:
  el:
    a: 39.702105506463774
    e: 0.11541074452991675
    i: 7.1381670967232065
    node: 160.56432625769045
    peri: 334.8332453654916
    M0: 7.4141358764861955
    n: 0.003939886992602841
    epoch: 2461000.5
    label: N1
  obs_jd:
  - 2456362.636476227
  - 2456362.638544178
  - 2457402.727271528
  - 2457448.6078700465
  - 2457448.6090485416
  - 2457751.7414156827
  - 2457781.7171206484
  - 2457781.7181365276
  - 2457781.731527801
  - 2457781.7325508795
  - 2458141.7272963426
  - 2458142.7350790743
  - 2458144.749871678
  - 2458145.7570668748
  - 2458145.797096516
  - 2458169.722311632
  - 2458461.7378597683
  - 2458465.80972419
  - 2458466.7341481945
  - 2458875.8671912616
  - 2460763.574978854
  - 2460790.514998947
  - 2460790.5265898034
  - 2460790.538222465
  orbits:
  - a: 47.76357052744874
    e: 0.08964282300050866
    i: 5.141115000058143
    node: 8.81489812440881
    peri: 232.23915167023682
    M0: 166.26150651118994
    n: 0.002985787509336964
    epoch: 2461000.5
    label: NR22
reproduce:
  command: null
  files:
  - path: findings/code/decam-n1-nr22/catalog.csv
    label: Two candidates, barycentric elements, colors and conditional sizes
  - path: findings/code/decam-n1-nr22/astrometry.csv
    label: 42 measured positions with observer, time, source errors and fit weights
  - path: findings/code/decam-n1-nr22/exposures.csv
    label: All 58 DECam frames, program credits, archive links and selection decisions
  - path: findings/code/decam-n1-nr22/states.json
    label: Barycentric states, covariances and heliocentric elements for the viewer
  - path: findings/code/decam-n1-nr22/element_intervals.csv
    label: Conditional orbital element intervals at MJD 61000 TDB
  - path: findings/code/decam-n1-nr22/tests.csv
    label: Fit and withheld-position statistics for 15 selections
  - path: findings/code/decam-n1-nr22/predictions.csv
    label: 86 held-out residuals indexed by test and position
  - path: findings/code/decam-n1-nr22/photometry.csv
    label: 45 signed, calibrated DECam flux measurements and uncertainties
  repo: null
  data_inputs: NSC DR2 nsc_dr2.meas by measid, public DECam InstCal frames by image_md5 and HDU, MPC ITF by W01802
    and O18. See the attached exposure table and refit procedure.
credit:
  observed_by: CTIO Blanco 4 m / DECam (W84) program teams listed by program and PI in exposures.csv, and the Wide
    Field Survey Telescope team at Lenghu (O18, W01802).
  measured_by: NSC DR2 team (29 positions), original WFST observers (3 positions), Jinshuo Zhang (10 additional
    DECam centroids and forced photometry).
  found_by: Jinshuo Zhang (@DanielZhangUW) and Jinbo Zhang (@powerofjinbo). The original WFST team reported W01802.
data:
  survey: DECam, NOIRLab Source Catalog DR2 and WFST. Pan-STARRS1 and ZTF for image checks.
  release: Public NSF NOIRLab Astro Data Archive InstCal products, NSC DR2 and public MPC ITF. All 58 DECam file
    identities and release dates checked.
  usage_rules: Public archive inputs. New tables and derived cutouts only. Original archives and observing teams
    retain their credits.
known_check:
  date: '2026-12-13'
  sources:
  - MPCORB, Distant and CometEls
  - MPC numbered, unnumbered and comet observations
  - MPC ITF and WAMO
  - JPL SBDB TNO and Centaur query
  - SkyDex public data and selected published TNO searches
  result: No assigned identity found for the two full arcs in the checked data. Three NR22 observations already
    appear as WFST W01802 at O18. Catalog completeness and linkage priority remain uncertain.
reported_to: not yet
---

## Evidence

**Authors** — Jinshuo Zhang and Jinbo Zhang

**N1** is a candidate trans-Neptunian object found by linking archival observations. **NR22** is a proposed link between a DECam arc and **W01802**, three previously reported observations by the Wide Field Survey Telescope (WFST) at Lenghu. Both names are working labels. The priority of either linkage remains open.

**N1.** Five detections on four dates in early 2018 led to a search of other epochs in the [NOIRLab Source Catalog DR2](https://datalab.noirlab.edu/data/nsc). One point in a wider six-detection association, on 29 December 2016, missed the extended trajectory by about 154″ and was excluded. The final fit uses 19 catalog positions and five additional centroids measured on DECam images. The 19 catalog positions alone predict all five additional positions to within 0.333″.

**NR22.** Seven catalog detections led to three more DECam detections, the W01802 association and five further DECam image measurements. A fit to the ten early catalog positions extrapolates poorly, missing one later position by 19.69″. The longer arc provides the stronger test. A fit to the 15 DECam positions alone predicts the three WFST positions with a radial RMS of 0.217″. All three come from the same 41.5-minute interval on 10 November 2023.

| Test | Positions fitted | Positions withheld | Withheld radial RMS | Largest miss |
|---|---:|---:|---:|---:|
| N1 through 2020, predict 2025 | 20 | 4 | 0.249″ | 0.337″ |
| NR22, omit WFST | 15 | 3 | 0.217″ | 0.360″ |
| NR22, omit all of 2023 | 13 | 5 | 0.266″ | 0.4435″ |

These are retrospective checks. Preliminary trajectories informed image selection. In particular, knowledge of W01802 influenced the search for additional DECam epochs. The tests assess the stability of the accepted association.

**Independent images.** On Pan-STARRS1 single-epoch warps, forced measurements were positive on 23 of 28 dates for N1 and 25 of 26 for NR22. In the respective stacks, 0 of 442 and 0 of 340 translated paths matched or exceeded the target statistic. In a separate ZTF direct-image test, the first and second chronological halves both showed excess flux along each path. The two full stacks ranked above all 216 comparison paths per target. These controls share images and sky structure. None of these survey measurements entered the astrometric fits.

## Measured

| Archival evidence | N1 | NR22 |
|---|---:|---:|
| First and last UTC dates | 2013-03-11 to 2025-04-25 | 2016-07-24 to 2024-12-09 |
| Positions / distinct UTC dates | 24 / 16 | 18 / 14 |
| DECam (W84) / WFST (O18) | 24 / 0 | 15 / 3 |
| Full-fit radial RMS | 0.106″ | 0.126″ |
| DECam exposures used for colors, g / r / i / z | 6 / 9 / 9 / 3 | 3 / 5 / 2 / 8 |

The astrometry table gives reception times, ICRF directions, station codes, measurement identifiers and residuals. Published NSC error columns and adopted per-coordinate fit uncertainties are separate. The three original WFST records retain their MPC observation IDs and 80-column strings. They belong to the WFST observers.

The four illustrative, single-exposure cutouts are individually centered on the measured positions. Each covers 18″, north up and east left. The displays use the image WCS, an astrometric offset, bilinear resampling and the same inverse hyperbolic sine stretch from −1.8 to +6 local sky noise units. The images span different sky fields. The sequence recenters between exposures. A fixed-field blink comparison would require a separate display.

## Inferred

| Quantity | N1 | NR22 |
|---|---:|---:|
| Barycentric semimajor axis (au) | 39.5012 ± 0.0044 | 47.5042 ± 0.0037 |
| Eccentricity | 0.11071 ± 0.00008 | 0.09575 ± 0.00008 |
| Inclination (degrees) | 7.14098 ± 0.00009 | 5.14120 ± 0.00023 |
| Heliocentric distance on 2026-12-13 at 00 UT (au) | 35.19 | 51.96 |
| DECam Hᵣ (mag) | 7.155 ± 0.048 | 5.381 ± 0.117 |
| g − r (mag) | 0.824 ± 0.092 | 1.171 ± 0.209 |
| r − i (mag) | 0.432 ± 0.069 | 0.370 ± 0.209 |
| Diameter for pᵣ = 0.04 / 0.08 / 0.16 (km) | 225 / 159 / 112 | 509 / 360 / 255 |

The table and catalog use barycentric J2000 ecliptic elements at MJD 61000.0 TDB. The interactive solar orbit display uses heliocentric osculating elements at the same epoch. The difference in origin matters for distant objects. The quoted one-sigma orbital uncertainties describe the fitted model conditional on its weights and accepted observations. The element intervals use 25,000 covariance draws per object. Systematic catalog and timing errors could be larger.

Diameters are illustrative. For geometric albedo pᵣ, the area-equivalent diameter in km is 2 × 149597870.7 × 10^[(−26.96 − Hᵣ)/5] / √pᵣ, using the [solar r magnitude](https://mips.as.arizona.edu/~cnaw/sun.html) in the same band. Neither albedo, mass, spin nor equilibrium shape has been measured. We make no dwarf-planet claim.

## Confidence

The multi-year detections strongly support two moving sources. This is a qualitative judgment. Novelty is less certain. In a wider rerun of the linkage search, the multi-night selection produced 284 associations in the real data and 239 when the observer position vectors were reversed. These counts precede detailed image review and can include overlapping associations. Chance associations are common at that stage. The full sequence of image recovery and review has no calibrated false-link rate. The shifted-image rankings cannot supply one.

**Identity checks on 13 December 2026 UTC.** The numbered-file control recovered all 80 reference positions of (488644). A [WAMO](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/) query returned all three W01802 observations as isolated, with no IAU designation. Two public control queries returned (29149) and 2023 RQ37. The updated ITF scan found no N1 observation within 2″ and only those three for NR22.

The search included 1,599,111 MPCORB entries, 983 comet element sets, 9,557 MPC Distant entries and 9,627 usable elliptic orbits from 9,628 JPL TNO/Centaur rows. The [MPC](https://minorplanetcenter.net/iau/MPCORB.html) and [JPL](https://ssd.jpl.nasa.gov/tools/sbdb_query.html) nominal-orbit screens are approximate. We also compared numbered, unnumbered and comet observations. The numbered file was last modified on 3 June 2026. Some records have invalid coordinates or incomplete site data. Poorly constrained orbits, unpublished submissions and recent changes can escape these tests.

The published fields of the 19 [Han et al. TESS targets](https://arxiv.org/abs/2611.18452) exclude both fitted tracks. Checks also covered the available [OpenRSI positions](https://huggingface.co/datasets/huangzs/decam-tno-candidates), [OrbitSift elements](https://arxiv.org/abs/2611.14330) and a subset of dated SkyDex positions. In the SkyDex snapshot at [95ffa38](https://github.com/macrogrants/skydex/tree/95ffa38ac32942ea43568d571e9b96e9eda7321d), a geocentric comparison found no match within 5′ among 36,703 parseable dated rows. Repeated rows are included. Undated or incompletely specified measurements cannot be excluded.

## Left out

Only one position per exposure enters each orbit. Four of 13 N1 images inspected in 2025 passed the initial astrometric selection. Other reductions and forced fluxes can reuse the same photons. NR22 images from 4 September and 15 October 2018 have compromised central pixels. The exposure table records the decisions for all 58 inspected DECam frames, including VR observations excluded from the color model. The cuts required both quality planes, at least four calibrators, stellar scatter ≤0.14 mag and zero-point uncertainty ≤0.12 mag. A 3.5″ neighbor cut was adopted after inspecting contamination. NR22 has only two g-band dates.

## Open questions

Can a new observing night recover each object at its predicted position and angular rate? Can an independent orbit solution reproduce the WFST night from W84 alone? An earlier matching linkage or designation would change the attribution. Please preserve the original WFST credit in any future identification.

## Reproduce

1. Start from `astrometry.csv`. Split by target, use each exposure midpoint once and apply the station parallax. Fit six barycentric state components by weighted least squares using `model_sigma_arcsec`. The calculation uses [JPL DE440s](https://ssd.jpl.nasa.gov/planets/eph_export.html), Newtonian forces from the Sun, planets, Moon and Pluto system, and iterated light time. The state vectors and conditional covariances in `states.json` permit direct propagation. The viewer is for orientation.
2. Remove the rows listed for a test in `predictions.csv`, refit and predict the omitted observations. Compare east (ΔRA cos Dec) and north residuals to the per-row values and `tests.csv`. The alternate splits use even or odd indices of chronologically sorted distinct UTC dates.
3. Join `exposures.csv` to `photometry.csv` by frame ID. DECam image positions use Gaia reference stars. Fluxes use Pan-STARRS1 stars transformed with [Legacy Surveys DR10 relations](https://www.legacysurvey.org/dr10/description/). Signed fluxes in nanomaggies have zero point 22.5. Reduced fluxes use zero point 30, both distances scaled to 30 au and a linear phase slope of 0.10 mag/degree. The fit groups observations within 45 minutes, marginalizes a shared brightness variation and includes a 0.025 mag per-band calibration term. Subtract the fitted absolute magnitudes for colors.

## Acknowledgments

We thank **Colin O. Chandler and Dmitrii E. Vavilov** for their help. The observations are credited to the original survey teams. This analysis used NSF NOIRLab's Astro Data Archive and Astro Data Lab, the public Minor Planet Center archives, and University of Washington Hyak computing resources. The archive search, analysis and preparation of this record used AI assistance.

## Corrections

2026-12-13 — Added Jinbo Zhang as the second author and removed his name from the acknowledgments. The measurements, analysis and candidate status are unchanged.
