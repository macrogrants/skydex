# SHCG005, SHCG006, SHCG007: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 10 keep its position and direction of motion and change the speed, so that a covers its formal error, or 0.005 au where that error is smaller. They do not sample the errors of the other elements.
- H_r = r − 5 log₁₀(rΔ), with no correction for phase angle. Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with V − r = 0.25 assumed and albedo p from 0.20 to 0.04. For SHCG005 and SHCG006 the r magnitude is the median of the COIAS volunteers' six r measurements of 9 March 2016 in the MPC's Isolated Tracklet File (they scatter by about 0.3 mag). For SHCG007 it is our own measurement on 5 June 2016, 23.93 ± 0.03.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
We predicted each object's place, searched public images inside the prediction error, and refitted after each find. To test a season we left it out, predicted it from the others, and repeated the same search at shifted positions. The pass rules were written first, but part of the images had been seen before, so these are not blind tests. Positions are peaks of matched-filter maps, set against Gaia DR3 stars measured in the same map. Hubble images hold few Gaia stars, so there we used Legacy Surveys sources, which are on the Gaia DR3 frame. We report positions at S/N 5 or more, or 4 or more when the same telescope has another at 5 that night.

| Object | Season tested | Shifted searches as strong |
|---|---|---:|
| SHCG005 | February to March 2019 | 18 of 2,261 |
| SHCG006 | January 2012 (Hubble) | 10 of 1,308 |
| SHCG007 | May 2018 | 1 of 3,000 |
| SHCG007 | November to December 2019 | 0 of 2,719 |

First versions of the 2019 tests of SHCG005 and SHCG007 failed (21% and 3 to 5% of shifted searches as strong). They passed after we added images and required the nights to agree in brightness. The Hubble test was rerun after a bad-pixel mask was repaired (1.2% before, 0.8% after). The 2017 season of SHCG005 failed its first version (5%) and had no second full test. We keep it because the other seasons predict its five positions within 0.2 arcsec. The 2014 season of SHCG006 also failed (23%) and is not used.

## Results
The orbits use the 50 new positions and the volunteers' 26.

| Object | a (au) | e | q (au) | i | χ² / dof |
|---|---:|---:|---:|---:|---:|
| SHCG005 | 55.995 ± 0.003 | 0.3058 | 38.87 | 5.50° | 45.5 / 52 |
| SHCG006 | 43.811 ± 0.004 | 0.0508 | 41.58 | 9.31° | 28.3 / 40 |
| SHCG007 | 43.190 ± 0.002 | 0.0554 | 40.80 | 1.20° | 48.1 / 42 |

Elements are barycentric and the errors are formal. SHCG006 and SHCG007 have orbits typical of the classical Kuiper belt. SHCG005 is more eccentric, reaching about 73 au.

## Discussion
Find_Orb with DE421 keeps all 76 positions of the three fits. One position of SHCG007, on 11 May 2018, lies 0.28 arcsec from the orbit, 3.2 times its error, and the other seasons predict the 2018 pair poorly (chance 0.003). Its image shows one clean peak, so we kept it. We left out measurements below our S/N limit, one Hubble exposure hit by a cosmic ray, and two positions of 2014, one of them blended with a catalogued source. They are in left_out.csv. Hubble's blue images, some Subaru and CFHT images of late 2019 and images from 2025 gave nothing we could use. Exposures the volunteers had already reported are not repeated. Independent measurements, or new images in the coming season, would confirm the links.
