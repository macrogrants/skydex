# TYC 0306-00079-1 (Gaia DR4 3719202126535830912): files

All times are in days from J2017.5 (JD 2457936.875), on Gaia's own time scale (TCB), corrected to the centre of the solar system. Angles run from north through east. mas = thousandths of an arcsecond.

| File | What it is |
|---|---|
| `orbit.py` | Refits everything about the star from the tables below: velocity orbit, wobble and its phase, control stars, period search, tilt, mass, light of the companion, acceleration (one or two minutes; numpy only) |
| `numbers.json` | What `orbit.py` found |
| `positions.csv` | Gaia DR4 positions of the star along the scan, 48 visits, 421 CCD readings (only readings that Gaia's own solution used) |
| `velocities.csv` | The 18 Gaia DR4 velocities |
| `control_visits.csv` | 51 single stars of similar brightness, one mean per visit. Two sets, both chosen before their visits were looked at: 20 drawn at random from quiet stars (RUWE below 1.15), and 31 from the first 4,000 rows the archive returned (RUWE below 1.4, no DR4 binary solution) |
| `control_sizes.csv`, `orbit_measured.csv`, `period_search.csv` | Tables behind the figure, written by `orbit.py` |
| `colours.py`, `comparison_stars.csv` | Colours of the star against 352 single K dwarfs within 50 parsecs (Gaia DR3 and 2MASS), and what two M dwarfs would add |
| `eclipse.py` | Search for eclipses, with planted dips |
| `tess.csv` | TESS light curves: sector 23 (SPOC, 2 minutes) and sector 50 (5x5 pixel sum from the 10-minute full-frame images) |
| `accelerations.py` | The test on 60 random close pairs (and 20 with strong accelerations). Needs the Gaia DR4 epoch astrometry of these stars, which is not attached |
| `pairs.csv` | The 80 pairs, with their DR4 orbits; last column: the period in OpenOrbit (El-Badry et al. 2026, arXiv:2612.30798), empty if the pair is not listed there |
| `accelerations.csv` | What `accelerations.py` found |
| `make_figure.py` | Draws the figure |

## How far the analyses agree

The star was analysed five times with separately written code: the first analysis, a critical check, a re-measurement that was not told the earlier results, the `orbit.py` in this folder (written with the earlier results known), and a last check on 26 December 2026, from the raw Gaia files and with a grid instead of a random walk. All use the same Gaia data. **The page quotes `orbit.py`.**

| | first | check | re-measurement | `orbit.py` | last check |
|---|---|---|---|---|---|
| Wobble, free fit (mas) | 0.252 | 0.246 | 0.246 | 0.249 | 0.249 |
| Tilt (deg, 68%) | 79.3 (76.1 to 82.7) | 78.6 (75.1 to 82.3) | 80.5 (77.2 to 83.9) | 79.1 (75.9 to 82.3) | 79.3 (76.4 to 82.5) |
| Size against that for a dark companion | 1.00 ± 0.055 | 0.99 ± 0.055 | 0.99 ± 0.05 | 1.00 ± 0.055 | 1.00 ± 0.05 |
| Companion (solar masses) | 0.90 | 0.90 | 0.90 | 0.90 | 0.90 |
| Acceleration without the orbit (sigma) | 5.4 | - | 5.3 to 5.6 | 5.4 | 5.3 |
| Acceleration with the orbit (sigma) | 1.5 | - | 0.5 to 0.6 | 1.5 | 1.5 |

Over all five, the 95% ranges reach from 72 to 87 degrees for the tilt and from 0.84 to 0.97 solar masses for the companion. If every visit had a hidden extra error of 0.02 mas, the last check would give 72 to 86 degrees and 0.84 to 0.97 solar masses.

The two acceleration rows count the nine CCD readings of one visit as independent, as the DR4 result suggests. With one error per visit `orbit.py` gives 2.4 sigma without the orbit and 1.6 with it. DR4 lists 5.8, for the change of the acceleration; 5.4 and 1.5 are for the same quantity.

The masses are for a K dwarf of 0.76 ± 0.04 solar masses. The value (0.763) is Gaia DR4's own; the wider error is ours. The infrared relation of Mann et al. (2019) gives 0.73, at the edge of its range; Wilson Ching Wai Fung's Skydex entry uses 0.80. The companion is then 0.88 and 0.92. The smallest possible mass (orbit seen edge-on) also depends on it: 0.90 for 0.80, as in the entry, and 0.87 for 0.76.

## Other work on this star on Skydex

The parent entry (Wilson Ching Wai Fung, 19 December 2026) found the system. The follow-up `starspots-change-the-wave` (Avi Agola, 25 December 2026) refits the velocities, shows that starspots change the half-orbit light wave, from 7.0 to 13.6 parts per thousand between the two TESS sectors, and finds no eclipse. `century-test-ellipsoidal-companions-harvard-plates` (SputnikKaputtnik, 25 December 2026) has the star in its list of 51 tested on old plates and does not discuss it. Its method, run for this star alone (1,985 plates, 1899 to 1989), finds no wave: false-alarm probability 0.16, half amplitude 0.009 ± 0.003 mag at half the orbital period. That entry expects to miss waves below about 0.03 mag; TESS shows 0.007 to 0.014.

## Eclipse

A K dwarf of 0.72 to 0.80 solar radii covers a white dwarf only if the orbit is tilted by more than about 78 to 79 degrees, so at the measured tilt an eclipse may or may not happen. What 500 ppm means: with the Montreal cooling models (Bédard et al. 2020; tables not attached) a white dwarf of 0.90 solar masses at 38.7 parsecs that is fully covered would dim the star by 456 ppm in TESS at 6,500 K and by 549 ppm at 7,000 K. `eclipse.py` finds planted dips of 500 ppm in 73 to 100% of trials, depending on the smoothing.

## Starspots

A K dwarf of 0.74 solar radii (the parent entry's value) has a radius of 0.089 mas at 38.7 parsecs. Spots move the centre of its light by much less than that, so they cannot make a wobble of 0.25 mas.

## The listed double star

The Tycho Double Star Catalogue (Fabricius et al. 2002) splits this star into two equal stars, V 10.3 each and 0.39 arcseconds apart in 1991; the Washington Double Star Catalog lists it as 13208+0701, TDS 8798. Gaia separates equal stars at that distance, but its multiple-peak flag is unset on all 62 visits in DR4. Two equal K dwarfs would also be 0.75 mag brighter than one; the star is 0.08 mag fainter than single stars of its colour in G and equal to them in Ks (`colours.py`, scatter 0.14 and 0.13 mag). The listed pair is most likely an error.

## The 60 pairs

Drawn at random from 1,534 DR4 stars with a one-star velocity orbit (period under 30 days, at least 15 velocities, velocity goodness of fit below 6), a predicted wobble above 0.1 mas and a listed acceleration below 12 sigma. The drawn periods run from 4.1 to 29.6 days. Significance is the larger of the two that DR4 defines (acceleration, and its change).

| Pairs above 5 sigma, of 60 | first | check | `accelerations.py` | last check |
|---|---|---|---|---|
| without the orbit | 56 | 53 | 50 | 52 |
| with the orbit | 13 | 9 | 9 | 9 |
| with an orbit of a wrong period | 52 | 50 | 46 | 47 |

The first analysis combined acceleration and jerk in one number, the others used DR4's definition. After the orbit is in the model, 20 or 21 of the 60 still have more than 3 sigma. The 20 pairs with accelerations above 30 sigma keep more than 5 sigma in every case. With one error per visit only 5 of the 60 exceed 5 sigma without the orbit, and 7 with it.

OpenOrbit fits orbits to the positions alone. It lists 31 of the 60 pairs, with periods within 0.3% of the velocity periods. All 31 fall below 5 sigma here once the orbit is in the fit; none of the 9 that stay above, and none of the 20 strong ones, is listed.
