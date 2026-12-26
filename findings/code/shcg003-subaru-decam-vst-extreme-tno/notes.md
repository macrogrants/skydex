# SHCG003: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 10 keep its position and direction of motion and change the speed, so that a covers its formal error, or 0.005 au where that error is smaller. They do not sample the errors of the other elements.
- Two Subaru positions of 23 November 2019 lie 0.29″ north of the orbit. They are in the fit.
- H_r = r − 5 log₁₀(rΔ), with no correction for phase angle. Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with V − r = 0.25 assumed and albedo p from 0.20 to 0.04. The r magnitude is the median of 6 Subaru exposures.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. We tested the orbit on DECam images from 2017–19 and VST images from 2020. We fixed the DECam rules before examining the predicted positions.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
Seven usable DECam images from July 2017 to September 2018 scored 13.8 together. The best of 2,000 displaced searches scored 4.6. On 21 and 22 September 2019 UTC the scores were 8.22 and 7.02. None of 2,000 displaced searches matched the weaker-night score on a common orbit. A separate VST test also had zero matches in 2,000 trials. Find_Orb with DE421 independently supports this orbit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 168.4 au (168.3 to 168.4) |
| Eccentricity | 0.7887 (0.7886 to 0.7888) |
| Perihelion | 35.567 au (35.565 to 35.569) |
| Aphelion | 301.1 au (301.0 to 301.3) |
| Inclination | 21.695° (21.695 to 21.696) |

The elements are barycentric for 20 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
Independent confirmation is pending. An earlier trial had revealed the VST source. The independent 2017–18 DECam test supports the orbit. The object is not seen in a single short DECam exposure of November 2023, which was probably too shallow. Its nearest point is only about 5.5 au beyond Neptune's orbit, so Neptune has probably shaped its orbit.
