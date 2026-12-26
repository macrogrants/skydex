# 2026 EB130: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 10 keep its position and direction of motion and change the speed, so that a covers its formal error, or 0.005 au where that error is smaller. They do not sample the errors of the other elements.
- H_i = i − 5 log₁₀(rΔ) = 7.28, with the median i = 23.37 of the 28 published Rubin positions, r = 41.1 au and Δ = 40.2 au from the new orbit, and no correction for phase angle. JPL's H = 7.29 (solution E2026O11, 13-day arc) is the same number, so it appears to be the i-band value without a colour correction.
- Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with albedo p from 0.20 to 0.04 and H_V = H_i + (V − i), with V − i between 0.4 and 0.9 assumed.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
Four of 500 displaced searches matched or exceeded the initial score in 2023–25 images. We fixed predictions and test rules before opening older images. The 2021 result informed the 2013 and 2016 predictions. We tested those two years separately.

We registered the images against Gaia DR3, subtracted and masked catalogued sources in 2013 and 2016, and combined matched-filter maps along the predicted motion. We searched for a common shift inside the three-sigma prediction region. The control counts below compare the same search at displaced positions.

## Results
The source moved 33″ between 7 and 9 May 2013. Each position was empty on the other night, despite a galaxy near the first position. We measured all three exposures separately. For each later year we report one stack at the mean UTC midpoint.

| Year | Combined S/N | Controls as high |
|---|---:|---:|
| 2013 | 14.3 | 1 of 1,899 |
| 2016 | 6.9 | 4 of 1,979 |
| 2021 | 5.65 | 1 of 2,000 |

The 2021 pair moved 1.52″ against 1.46″ predicted. Fixed-sky stacking gave S/N 2.69. In 2016 the fixed-sky score was 6.1, so that stack alone gives little evidence of motion.

## Discussion
Fitting the five DECam and 28 Rubin positions gives barycentric a = 46.724 ± 0.013 au. We used a Sun and four giant planet model, a broad velocity prior and a shared 0.03″ nightly error. The uncertainty is formal. Omitting each stack in turn predicts its position within 0.31″. The 2023–25 measurements are excluded.

To check the linkage, combine the attached ADES with the 28 published MPC 80-column positions in Find_Orb using DE421. It retained all 33 with mean residual 0.08″. The heliocentric semimajor axis was 46.82 au with both stacks and 46.88 au without them at 25 March 2026. Independent confirmation is pending.
