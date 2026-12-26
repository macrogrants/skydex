# SHCG002: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 40 are drawn from the full covariance of the six fitted parameters.
- The fitted orbit itself librates in all 20 windows. The share for each test orbit is in dynamics.csv and runs from 20% to 100%.
- Find_Orb rejects one position, Subaru visit 186148 of 4 October 2019.
- H_r = r − 5 log₁₀(rΔ), with no correction for phase angle. Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with V − r = 0.25 assumed and albedo p from 0.20 to 0.04. The r magnitude is the median of 5 Subaru exposures.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. We then tested the orbit on DECam images of 21 and 22 September 2019 UTC, on DECam narrow-band images of September and October 2021 and, after refitting, on CFHT images of 10 and 11 September 2015. The rules for 2021 and 2015 were fixed before those images were downloaded. One fault in the CFHT star matching was corrected after a run on empty sky and before the object's place was examined.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam and CFHT to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
Each score below is compared with 2,000 searches at displaced places, and none of them did as well.

| Images | Score | Best displaced |
|---|---|---|
| DECam, 21 and 22 September 2019, weaker night | 4.07 | below 4.07 |
| DECam N708, 14 September 2021, without the best exposure | 13.2 | 3.4 |
| DECam N673, 12 to 15 October 2021, without the best exposure | 4.7 | 2.7 |
| CFHT r and gri, 10 and 11 September 2015, weaker night | 14.5 | 5.1 |

On 14 September 2021 it moved 3.2″ per hour, as predicted, while nearby stars stayed still. The two CFHT nights are 91″ apart along the orbit. In the Subaru lists of other nights, 19 of 24 exposures have a source at the predicted place, where about one is expected by chance. COIAS's own positions are not used in the fit. Find_Orb with DE421 keeps 43 of the 44 positions and gives a = 42.190 au for the same date and centre.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 42.190 au (42.187 to 42.194) |
| Eccentricity | 0.1064 (0.1064 to 0.1065) |
| Perihelion | 37.701 au (37.697 to 37.704) |
| Aphelion | 46.680 au (46.676 to 46.684) |
| Inclination | 12.2468° (12.2466 to 12.2470) |

The elements are barycentric for 16 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
Confirmation by others is pending. The October 2021 images are shallow: that search finds 57 to 69% of artificial copies, and SHCG002 is clear only in their sum. In 2015 it is 0.3 mag (r) and about 0.7 mag (gri) brighter than expected from 2019, which is unexplained. A source of about r = 25 may lie under it on 11 September. Only one CFHT image of that night covers its place of 10 September, and it is empty there.

A Subaru recovery test failed. It required matches on most nights but could only count nights with at least three exposures. The 2017 DECam and 2020 VST searches missed SHCG002. Those searches recover 73% and 29% of artificial copies, so they do not rule it out.
