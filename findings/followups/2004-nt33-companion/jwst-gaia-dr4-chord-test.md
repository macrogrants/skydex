---
parent: 2004-nt33-companion
id: jwst-gaia-dr4-chord-test
title: "2004 NT33: Webb refits, Gaia DR4 and a test with the 2017 occultation"
kind: follow-up
author: "Linxi (@wenyaolinxi)"
date: 2026-12-25
summary: "All eight Webb exposures reproduce the change of side. Gaia DR4 gives competing periods. A 2017 chord favors different solutions at different mass ratios, so no unique orbit follows."
evidence:
  - label: Webb combined fits
    value: "241 mas at 186 deg in 2022, 214 mas at 20 deg in 2024"
  - label: Gaia DR4
    value: "534 rows over 1880.31 days, 28 visit groups"
  - label: Occultation
    value: "2017 Nov 16, Asiago, 277.2 km chord, MPC 275"
reproduce:
  command: python3 findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/audit.py
  files:
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/audit.py
      label: Gaia cadence, density bounds and six-model chord test
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/visits.csv
      label: Gaia DR4 visit windows and counts
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/models.csv
      label: Trial orbits and projected satellite offsets
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/periods.csv
      label: Exploratory Gaia visit peaks and individual-row scores
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/check_nt33.py
      label: Refit JWST S3D files and generate the eight-panel comparison
    - path: findings/followups/2004-nt33-companion/code/jwst-gaia-dr4-chord-test/measurements.csv
      label: S3D filenames, individual exposures, combined fits and controls
  data_inputs: "Gaia DR4 sso_observation, JWST S3D products in measurements.csv, MPC 275 and Rommel et al. 2020"
plot:
  mode: scatter
  x_label: "Trial satellite / primary mass ratio"
  y_label: "Distance to occultation strip (mas, smaller is closer)"
  series:
    - label: "20.264 days"
      color: "#d97706"
      style: points
      points: [[0.025,2.66],[0.05,6.18],[0.075,10.18],[0.12,17.01],[0.15,21.27]]
    - label: "30.095 days"
      color: "#0284c7"
      style: points
      points: [[0.025,5.00],[0.05,6.00],[0.075,6.96],[0.12,8.60],[0.15,9.63]]
    - label: "35.901 days"
      color: "#a855f7"
      style: points
      points: [[0.025,9.92],[0.05,15.60],[0.075,21.01],[0.12,30.14],[0.15,35.83]]
---

## What changed

We independently recovered the asymmetry reported by [Krishiv Thakuria](https://skydex.org/2004-nt33-companion) using the same two Webb visits. The independent data here are Gaia astrometry and an archival stellar occultation. Neither establishes gravitational binding. The period remains open.

## Webb image check

We fitted the median 3.4-4.1 micron image of each NIRSpec S3D cube with one and two elliptical Gaussians. The two components share a shape. We tried eight initial directions with offsets bounded to +/-4.5 pixels on each axis and no minimum separation. Position angles run east of north.

| Visit and program | Combined separation, PA | Four individual separations (mas) | Individual PA range |
|---|---|---|---|
| 2022 Dec 6, 2418 | 241 mas, 185.8 deg | 222, 236, 219, 240 | 181.5-188.8 deg |
| 2024 Nov 7, 4627 | 214 mas, 20.1 deg | 208, 199, 206, 210 | 11.5-26.8 deg |

The fitted secondary lies south in 2022 and north in 2024. The PA difference of about 166 deg is not a count of orbital turns over the 701.72 days. Single-source to double-source residual RMS ratios were 1.39-1.92 in the eight exposures. Three comparison cubes (2005 RN43, 2002 XV93 and 2013 LU28) gave 1.13-1.18. Extra parameters can also absorb PSF structure. The combined 2.91-3.05 micron fits give secondary/primary flux ratios of 0.30 and 0.32 versus 0.15 and 0.18 in the continuum. Wavelength-dependent PSF and blending limit any inference about water ice.

## Independent Gaia DR4 check

[Gaia DR4 SSO observations](https://gaia.aip.de/metadata/gaiadr4/sso_observation/) for source_id = -4280526996 (444030) contain 534 rows, spanning 1880.31 days. Grouping sorted epochs across gaps greater than 0.5 day gives 28 visits. The along-scan analysis used 533 rows. The summary does not specify why one row was omitted. We treat the following team fit summaries as exploratory.

The initial search of 56 nominal singles highlighted 20.2035 days. Fitting individual measurements instead favored 15.4083 days. With visit grouping, peaks at 5.0513, 8.3973, 167.0789 and 20.2162 days gave improvements in chi-square of 116.4, 110.8, 103.1 and 99.9 respectively. The visit bootstrap false-alarm fraction reported for the 20.2035-day test was 0.337. The nearby 5.05-day peak is close to a fourth harmonic. Counting all the rows as independent would overstate the timing information.

### Which short periods can we rule out?

For a circular orbit, assume a projected separation of at least 6000 km (0.214 arcsec at 39.5 au is about 6130 km) and a volume-equivalent diameter at most 510 km. This trial ceiling comes from the upper end of the [423 +87/-80 km thermal estimate](https://pure.rug.nl/ws/portalfiles/portal/74648250/aa22416_13.pdf#page=13), assuming spherical bodies. With radius R, semimajor axis a and period P, the density is 3 pi (a/R)^3 / (G P^2). The 5.051 and 8.397 day peaks require at least 9.66 and 3.49 g/cm³ respectively. Both fail a trial 3 g/cm³ ceiling under those assumptions. Eccentric orbits, a different size or smaller separation can change this test.

## Does the 2017 chord select an orbit?

A separate empirical-PSF reduction used for our joint search gave Webb east/north offsets of (-37.37, -252.62) and (+75.42, +217.72) mas. These are alternate reductions of the same data. We compare six circular solutions below. The pre-occultation scores use those offsets and Gaia, while the final columns test the occultation separately.

[Rommel et al. (2020)](https://www.aanda.org/articles/aa/pdf/2020/12/aa39054-20.pdf) report a 277.2 +/- 3.5 km chord at Asiago on 2017 Nov 16. We used the 1.8 m timing and checked the [MPC observation](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) for 444030 (275, 2017 Nov 16.764606 UTC, S/s pair). The second telescope at the same site does not supply an independent cross-track baseline. For a trial circular primary of diameter 399.2 km at 28.233 km/mas the chord implies a center offset of about 5.09 mas on either side. We allow the full intervening strip as a deliberately generous sensitivity test.

| Period (d) | Pre-test chi-square | Nominal density (g/cm³) | Satellite E, N (mas) | Miss at q=0.025 | Miss at q=0.075 |
|---|---:|---:|---|---:|---:|
| 30.09518 | 724.38 | 1.33 | +0.56, +44.84 | 5.00 | 6.96 |
| 20.26395 | 731.77 | 2.40 | +37.25, -185.09 | 2.66 | 10.18 |
| 35.90112 | 732.67 | 0.68 | +78.05, +231.50 | 9.92 | 21.01 |
| 40.15490 | 750.77 | 2.01 | -2.41, -311.75 | 4.24 | 16.92 |
| 18.73933 | 752.67 | 2.51 | +28.15, +256.52 | 10.15 | 21.83 |
| 20.19294 | 712.48 | 5.76 | +52.69, +342.74 | 12.34 | 28.05 |

The lowest score among these six belongs to 20.19294 d. Its high density assumes component diameters of 399.2 and 140 km. A density prior can disfavor it. The 20.26395 d solution comes closest to the chord strip at q=0.025, while 30.09518 d wins at q=0.075. None intersects the nominal strip on the plotted grid. Miss distances are in mas, not sigma. Body shape, ephemeris error, timing, mass ratio and photocenter bias preclude a hard exclusion. The 275 position may already contribute to the reference ephemeris. A further resolved visit would discriminate among predictions.

## Rechecking the comparison

Here q is satellite mass divided by primary mass. The test holds the tabulated relative orbit fixed while varying q. It does not refit Gaia. The adopted sky-plane O-C is (+6.18,+5.86) mas and the motion PA is 154.1 deg. The following reproduces the table's last two columns and plot from the rounded offsets. It does not regenerate the period search.

```python
from math import sin, cos, radians, hypot
a = radians(154.1)
def miss(e, n, q):
    x = 6.18 + e*q/(1+q)
    y = 5.86 + n*q/(1+q)
    along = x*sin(a) + y*cos(a)
    cross = x*cos(a) - y*sin(a)
    return hypot(along, max(0, abs(cross)-5.09))

for e, n in [(0.56,44.84),(37.25,-185.09),(78.05,231.50),
             (-2.41,-311.75),(28.15,256.52),(52.69,342.74)]:
    print([round(miss(e,n,q),2) for q in (0.025,0.05,0.075,0.12,0.15)])
```

Run audit.py for the derived checks. Its docstring gives the Gaia query for verifying visit membership. The supplied period and orbit tables are team summaries, not a full astrometric re-reduction. To reproduce the image fits, obtain the public S3D products listed in measurements.csv from MAST and run `python check_nt33.py DIRECTORY` in the code folder with NumPy, SciPy, Astropy and Matplotlib installed.

Credit: Linxi and Neon, with Astra for independent checks. Data from ESA Gaia/DPAC, NASA/ESA/CSA JWST and STScI (teams of N. Pinilla-Alonso and M. E. Brown), the Asiago observers and MPC. [Webb data provenance and original candidate analysis](https://github.com/Krishiv-Thakuria/2004-NT33/tree/764471a006fbd9a38546cbc2867cccc9ee0664f5).
