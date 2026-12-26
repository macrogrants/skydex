# EAST0001: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 10 keep its position and direction of motion and change the speed, so that a covers its formal error, or 0.005 au where that error is smaller. They do not sample the errors of the other elements.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
The search gave one unknown link, of five nights in 2015 and 2017. That alone proves little: the same search on scrambled data gave 0.85 five-night links on average. So we wrote down the predicted places for eight other nights and the pass rule, then fetched those images. Positions were measured again against the NOIRLab Source Catalog DR2, which is tied to Gaia DR2 (without proper motions of single stars), and fitted with the Sun and four giant planets.

## Results
A source of the right brightness was there on six of the eight nights. None of 2,000 shifted searches matched more than five. The other two nights are explained: cloud on 14 April 2017, and a saturated star 5.4″ away on 6 June 2015. With the star's glow removed, the object stands out there at 9 and 11 times the scatter, and the place is empty three nights later.

| Season | Nights | Positions | Largest miss when left out of the fit |
|---|---:|---:|---:|
| 2015 | 2 | 4 | 0.27″ |
| 2017 | 5 | 7 | 0.29″ |
| 2020 | 1 | 3 | 0.09″ |
| 2021 | 2 | 2 | 0.07″ |
| 2022 | 3 | 3 | 0.19″ |

Median magnitudes are g 22.45, i 21.40 and z 21.56. For g − r between 0.5 and 1.0, H_V is 5.5 to 5.8. That is about 210 to 530 km across for assumed albedos of 0.20 to 0.04. The size itself is not measured.

## Discussion
Eight of the 13 nights have a single exposure, including every night of 2021 and 2022. The glow test was added after our first repeat of the 2015 check missed the object, and the star may pull those two positions north by 0.1″ to 0.2″. Their r magnitudes are unreliable, so we did not use them for the size. On both 2015 nights the second exposure shares the calibration of the first. Two i exposures of 17 July 2017 differ by 0.38 mag, which we cannot explain. We left out the two cloudy exposures. New images near opposition in August 2027, at RA 341.10°, Dec −33.17°, would give independent confirmation.
