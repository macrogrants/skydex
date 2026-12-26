# SHCG004: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 10 keep its position and direction of motion and change the speed, so that a covers its formal error, or 0.005 au where that error is smaller. They do not sample the errors of the other elements.
- H_r = r − 5 log₁₀(rΔ), with no correction for phase angle. Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with V − r = 0.25 assumed and albedo p from 0.20 to 0.04. The r magnitude is the median of 13 Subaru exposures.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. The orbit was then followed back one season at a time through DECam and Subaru data of 2018, 2017 and 2016, refitting after each, with rules fixed in advance.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
In DECam images of September 2018 the object scores 7.6 even without its best exposure, against 3.9 for the best of 2,000 searches at displaced places. It is also there in DECam images of 2016 and 2017, and in Subaru data of July 2016 and June 2017 at S/N 7 to 28. Our fit uses all 55 positions. Find_Orb with DE421 retained 54, excluding Subaru visit 187590, and obtained a consistent orbit. The original MPC submission omitted that visit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 48.44 au (48.44 to 48.45) |
| Eccentricity | 0.2158 (0.2157 to 0.2159) |
| Perihelion | 37.990 au (37.988 to 37.991) |
| Aphelion | 58.90 au (58.89 to 58.90) |
| Inclination | 4.7226° (4.7226 to 4.7227) |

The elements are barycentric for 24 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.05″.

## Discussion
Independent confirmation is pending. In November 2017 it was about 0.4 mag fainter than expected. It was not found in DECam images of 2019, 2023 or 2025, but those searches recover only 33%, 16% and 25% of artificial copies, so they do not count against it.
