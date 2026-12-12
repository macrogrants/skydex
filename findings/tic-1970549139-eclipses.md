---
id: tic-1970549139-eclipses
name: TIC 1970549139
short_description: A star west of TOI-1276 loses a fifth of its red light. The smaller eclipse comes about 27 minutes early.
claim: Resolved ZTF dimming identifies TIC 1970549139 as the likely source of the known nearby binary signal at TOI-1276.01. The TESS secondary minimum precedes half a cycle by about 27 minutes.
claim_type: refinement
kind: Eclipsing binary source and timing
moving: false
discoverer: Eric Zhong (@zhongeric)
discovered_date: '2026-12-12'
viewer: data-plot
coords:
  ra_deg: 302.667683
  dec_deg: 40.66813
identifiers:
- TIC 1970549139
- Gaia DR3 2074506110655970304
- Gaia DR4 2074506110655970304
- Gaia DR2 2074506110631740416
- ZTF DR24 729211300123665
images:
  survey: ps1
  fov_arcsec: 65
summary_rows:
- label: Cycle
  value: 6.26110 d
  dim: TESS
- label: Red light lost
  value: 19.5%
  dim: 11 eclipse nights
- label: Secondary
  value: 26.9 min early
  dim: 7 TESS sectors
viewer_data:
  plot:
    mode: scatter
    x_label: "Hours from predicted primary"
    y_label: "ZTF red dimming (mag)"
    series:
      - {"label": "Western star", "color": "#a14828", "points": [[2.4247671, 0.0339165], [-0.5112299, 0.1763191], [3.0085537, 0.0288715], [-3.5274063, 0.0128593], [1.2075091, 0.2037201], [3.2427253, 0.1838417], [0.5070981, 0.2759132], [-3.7388331, 0.0394516], [-3.1585667, -0.0619812], [3.3653666, 0.0641785], [2.1941432, 0.0673485], [-0.5274818, 0.2178802], [0.8686177, 0.2246742], [1.0747256, 0.1579437], [-0.6313063, 0.1657791], [-3.9620288, 0.0279579], [2.1727176, -0.0015945], [2.1952183, 0.0008125], [-0.725049, 0.1892662], [2.6458056, -0.0239563], [3.7086905, -0.0358887], [-0.3312883, 0.2051697], [-2.8806282, -0.015274], [0.6885394, 0.2356091], [2.3042397, 0.023613], [-3.9239421, -0.027813], [-0.136891, 0.3009033], [-0.1130025, 0.3083229], [-1.7791754, -0.0032463], [2.789858, -0.0182228], [-3.4085374, -0.0252266], [-1.8668303, -0.0557556], [-0.0637303, 0.2730103], [-3.6085128, -0.024065], [-1.1565233, 0.1093044], [3.4755009, 0.0358963], [1.1488913, -0.0107536], [-1.447825, 0.04426], [1.972088, -0.0519676], [1.570023, -0.0235767], [-1.5045161, 0.0627022], [-0.4843871, 0.2791862], [-2.8993213, -0.0392342], [-2.9883264, 0.0072365], [-2.0526574, -0.0111427], [-0.2370256, 0.2618179]]}
      - {"label": "Bright target", "color": "#157a70", "points": [[2.4247641, 0.0006289], [-0.51123, -0.01158], [3.0085547, 0.0134711], [-3.527405, -0.0174375], [1.2075113, 0.0257163], [3.2427286, -0.0141845], [3.3991092, 0.0011735], [3.4466052, 0.0062785], [0.5071005, -0.0089879], [-3.7388367, -0.0038905], [-3.1585695, 0.0203824], [3.3653646, -0.0061002], [2.1941427, -0.0298696], [-0.5274808, 0.0357804], [0.8686187, 0.0146413], [1.0747265, -0.019136], [-0.63131, 0.0066218], [-3.9620325, -0.0094237], [2.1727155, -0.037889], [2.1952162, -0.0195298], [-0.7250497, -0.0197444], [2.6458061, 0.0025668], [3.7086935, 0.0076451], [-0.3312851, -0.0114932], [-2.8806245, 0.0205302], [0.6885432, -0.0628944], [2.3042359, 0.003634], [-3.923946, 0.0060964], [-0.1368949, -0.024571], [-0.1130064, 0.0007319], [-1.7791777, -0.007297], [2.789862, -0.0061498], [-3.4085335, -0.012239], [-1.8668315, 0.0396075], [-0.0637316, 0.000278], [-3.6085097, 0.0057216]]}
reproduce:
  command: python3 findings/code/tic-1970549139-eclipses/audit.py
  files:
  - path: findings/code/tic-1970549139-eclipses/audit.py
    label: Recompute ZTF source contrasts, shifted windows, TESS timing and sector intervals
  - path: findings/code/tic-1970549139-eclipses/red.csv
    label: ZTF DR24 red photometry after quality cuts, approximate BJD TDB minus 2457000 and night index
  - path: findings/code/tic-1970549139-eclipses/controls.csv
    label: Free-width fits for corrected and aperture flux, with and without symmetric test dips
  - path: findings/code/tic-1970549139-eclipses/centroids.csv
    label: Primary difference image offsets in arcsec, positive east and north. Sector zero pools a data product.
  - path: findings/code/tic-1970549139-eclipses/source.csv
    label: TESS and ZTF input identities and checksums
  - path: findings/code/tic-1970549139-eclipses/sector15.csv
    label: TESS sector 15 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector41.csv
    label: TESS sector 41 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector54.csv
    label: TESS sector 54 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector55.csv
    label: TESS sector 55 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector75.csv
    label: TESS sector 75 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector81.csv
    label: TESS sector 81 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  - path: findings/code/tic-1970549139-eclipses/sector82.csv
    label: TESS sector 82 event windows, time from nominal center in minutes and median-normalized PDCSAP deviation in parts per thousand
  data_inputs: IRSA ZTF DR24 light curves 729211300123665 and 729211300051518. MAST SPOC two-minute light curves and target pixels for TIC 43064903 in sectors 15, 41, 54, 55, 75, 81 and 82.
credit:
  observed_by: ZTF, Caltech and IPAC/IRSA, NASA TESS and MAST, Gaia and DPAC, TFOP, KeplerCam and A. Bieryla.
  measured_by: Eric Zhong used Sophon, Droplet and OpenAI Codex to analyze public survey measurements.
  found_by: TFOP retired TOI-1276.01 as a nearby eclipsing binary. The 2019 KeplerCam data already included this star. This analysis measures its dimming and the blended secondary timing.
data:
  survey: ZTF, TESS, Gaia, TIC and ExoFOP
  release: ZTF DR24, SPOC, Gaia DR3 and DR4, TIC 8.2
  usage_rules: Public archives. Survey teams retain credit for the observations and original data products.
known_check:
  date: '2026-12-12'
  sources:
  - ExoFOP
  - NASA Exoplanet Archive
  - TESS Eclipsing Binary Catalog
  - Gaia
  - VSX
  - SIMBAD
  - ALeRCE
  - Chen et al. 2020
  - Skydex
  result: Known nearby binary disposition. No earlier report combining the specific source and secondary offset found in the searches performed. Priority remains open.
reported_to: not yet
---

## Evidence

The TESS Follow-up Observing Program had already [retired TOI-1276.01 as a nearby eclipsing binary](https://exofop.ipac.caltech.edu/tess/target.php?id=43064903). The 2019 October 31 KeplerCam sequence from A. Bieryla put aperture T2 on the western star and left T2 and T3 uncleared. The brighter target G 209-18 (TIC 43064903) and [TIC 1970549139](https://exofop.ipac.caltech.edu/tess/target.php?id=1970549139) were about 5.4–6.8 arcseconds apart over 2019–24. TESS samples about 21 arcseconds per pixel. ZTF measured them separately.

## Measured

Using the published clock, the western star dims by a median 0.236 mag in ZTF red on 11 nights. That is **19.5% of its red light** (95% night resampling interval 16.0–22.4%). The bright target changes by −0.011 mag (−0.020 to +0.007). On 745 shared exposures the west-minus-target contrast is 0.217 mag across nine eclipse nights (0.188–0.299). None of 840 sufficiently sampled, displaced windows reached that contrast. These trials overlap. The paired green result has only five nights and its interval includes zero.

The primary difference images across 28 TESS events put the loss 6.64″ west and 1.27″ south of the brighter star. Shifted windows suggest scatter of 0.93″ and 1.07″, excluding image registration and response-model uncertainties. The TIC magnitudes predict a 2.42% contribution from the western source. Multiplying by its red loss gives about 4,720 ppm, close to the fixed-window TESS loss of 5,078 ppm. This assumes a similar passband, full collection and no other light.

| Quantity | Estimate | 95% sector interval |
|---|---:|---:|
| Primary reference, BJD TDB | 2459770.67804 | 2459770.67679–2459770.67932 |
| Cycle, days | 6.261103 | 6.261081–6.261118 |
| Secondary phase | 0.49702 | 0.49639–0.49755 |
| Minutes before half cycle | 26.9 | 22.1–32.5 |

## Inferred

The deep resolved dimming and the displacement of the missing TESS light favor the western star as the source. The secondary minimum falls early in all seven sectors. This provides a constraint for fitting binary geometry. The secondary image alone is less conclusive at 7.76″ west and 5.76″ south. Its association relies partly on the shared clock.

## Confidence

The timing measurement is exploratory. Freeing both eclipse widths gives 27.3 minutes early (19.1–37.3). The corresponding aperture-flux fit gives 31.3 minutes early (16.8–47.4). Equal-spacing test eclipses inserted away from the actual minima return offsets of −0.75 and −0.27 minutes. Blending, surface brightness structure and shape assumptions could shift the fitted centers. The timing alone cannot determine eccentricity. Earlier observers may already have identified this specific neighbor.

## Open questions

How much of the timing shift can a joint model of both eclipse profiles explain? How does the changing separation from G 209-18 affect the measured dilution?

## Reproduce

Run the attached audit with Python 3, NumPy and pandas. The viewer shows individual red measurements within four hours of the predicted primary, relative to each source median. Use [ZTF DR24](https://irsa.ipac.caltech.edu/Missions/ztf.html) zero-flag detections with errors in (0, 0.15) mag. Convert HJD UTC to approximate BJD TDB, group by floor(MJD − 0.5), and use epoch 2459770.682182, period 6.26116895033486 days and full width 2.03691881749237 hours. Resample nights 20,000 times. Shift in 0.001-cycle steps and retain trials over two widths away with at least half the original nights.

The TESS files contain quality-zero event windows centered on the same schedule. A local linear baseline is fitted to each event outside 1.3 widths. Fit a symmetric trapezoid to each sector at both phases, fit a line to the primary centers, and compare the secondary with that line half a cycle later. Resample sectors together 10,000 times, excluding draws spanning ten cycles or less. The audit rebuilds the red comparison and fixed-width timing from the supplied data. The image offsets and free-width controls are separate diagnostic tables.
