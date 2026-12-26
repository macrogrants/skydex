# J183210-173432: what each file is

| file | content |
|---|---|
| `series.csv` | brightness, in magnitudes fainter than normal light (positive = fainter). `jd`: Julian date (the surveys use slightly different definitions, at most 9 minutes apart, which does not matter here). `comparison`: the same quantity for stars that should not change, on the same image. `n`: number of images behind the value |
| `velocities.csv` | the six Gaia DR4 velocities of the star |
| `neighbour.csv` | catalogue brightness of the star and of its bright neighbour on the same SkyMapper images (g and r) |
| `prediction.csv` | written by `fit_period.py`: expected fading in green at 0h UT of each night, 1 December 2026 to 1 March 2027. `fade_green`: quoted fit, star alone. `low`, `high`: widest 95% range of the six fits. `fade_blended`: star and neighbour measured together |
| `fit_period.py` | the fits, the prediction, the other periods and the velocities, a few minutes; `python fit_period.py quick` leaves out the errors and `prediction.csv` and takes seconds |
| `make_figure.py` | the figure; its first line of numbers is the quoted fit |

How `series.csv` was made:
- **ASAS-SN** (V and g): median per night; each camera and field on its own normal level. No comparison stars. No cut on their quality flags.
- **ASAS-3** (V): grades A and B; star minus the median of five stars on the same images, which is given as `comparison`.
- **SkyMapper** (u, v, g, r): single images, corrected with 5 to 17 stars on the same image, relative to the visits of 2015 to 2021. `comparison` is the bright neighbour.
- **ZTF** (g): star minus the median of eight stars on the same images.
- **Gaia** (G, BP, RP): `comparison` is a fainter star, Gaia DR3 4093722450165651456 (G 16.2, 9.7 arcsec away). Its BP and RP values are too noisy to use.

The bright neighbour is Gaia DR3 4093722450212290048 (G 11.7, 9.2 arcsec away; g 13.4, r 12.1 in SkyMapper). ASAS-3 and ASAS-SN blend it with the star. That turns 0.56 mag into about 0.31.

## Nights far from normal light, all drawn in the figure
- **ASAS-SN, too bright by 0.21 to 0.36 mag, nine nights:** 2019-03-03 (quality 3084), 2023-03-10, 2023-05-21, 2023-05-23, 2023-05-24 and 2023-05-25 (all 7948), 2023-07-26 (7692), 2026-02-20 (3076 and 7172), 2026-05-08 (3084). Every image of these nights carries a flag; unflagged images have quality 0. The night of 2023-05-22 is normal.
- **ASAS-SN, too faint:** one image of 2023-09-06 (quality 3084) reads 0.63 mag faint. Unflagged images from 15 hours later are normal, and so is the night before.
- **ASAS-3, too bright by 0.18 to 0.21 mag:** 2001-03-10, 2002-07-19, 2002-08-07, 2002-08-15.
- **ASAS-3, too faint by 0.15 to 0.21 mag:** 2005-05-27, 2008-03-05, 2008-05-05, 2008-06-09, 2008-11-10. Around those of 2008 the star was normal; around that of 2005 it was 0.07 to 0.13 low for some days. We do not count them as eclipses.
- **ASAS-SN, October 2022:** the fade reads 0.04 mag on 21 to 23 October, 0.09 on 25 and 26 October and 0.11 on 27 October. All images of 26 and 27 October carry flags; those of 25 October do not.

## Separate fits of the period

| analysis | data | period, days | middle of the next eclipse | last contact |
|---|---|---|---|---|
| `fit_period.py`, quoted | all five surveys, without the ASAS-SN nights of October 2022 | 1,517.7 ± 0.4 | 12 January 2027 | 7 February |
| the same | with October 2022 | 1,517.6 ± 0.4 | 11 January | 7 February |
| the same | without ASAS-SN | 1,517.7 ± 0.4 | 11 January | 9 February |
| the same | without 2006, with October 2022 | 1,517.3 ± 0.6 | 11 January | 6 February |
| the same, rounder eclipse shape | as the quoted fit | 1,517.7 ± 0.5 | 12 January | 9 February |
| the same, rounder eclipse shape | without ASAS-SN | 1,517.4 ± 0.7 | 10 January | 9 February |
| first analysis | ASAS-SN with October 2022, ASAS-3, SkyMapper, Gaia | 1,517.2 ± 0.3 | 11 January | 5 February |
| separate analysis, not told the result | ASAS-3, SkyMapper, ZTF, Gaia | 1,517.8 ± 0.8 | 12 to 13 January | 5 to 13 February |
| third analysis, 2026-12-26, new code from the raw files | all five surveys, without October 2022 | 1,517.4 ± 0.5 | 11 January | 7 February |

All were made by AI agents working for the same person, from the same public data. The scripts of the first, the separate and the third analysis are not in this folder. The errors are formal. With a rounder eclipse shape or another ASAS-3 aperture the separate analysis gives 1,518.0 and 1,518.5; with two other apertures the third gives 1,517.0 and 1,518.4. The page quotes 1,517.7 ± 0.8 to cover all of these. Without 2006 and October 2022 the third analysis gives 1,514 ± 5: the eclipses of 2014 and 2018 alone agree, and 2006 brings the precision.

JoHantgen et al. (2026) give a minimum period of 1,516 days, a length of 41 days and a depth of 0.31 mag. Their minimum equals the time from the start of their eclipse (2 September 2018) to 27 October 2022, the last ASAS-SN night of that season, which is what one expects if the next eclipse had only just begun. Our 53 days runs from first to last contact.

## The July 2014 control stars
37 stars on the same SkyMapper images, July 2014 against later visits, images of 40 seconds or less.
- Green: the star +0.56 mag. The others: median -0.01, typical scatter 0.015, largest fade 0.12. Two became brighter, by 0.21 and 0.18.
- Red: the star +0.51. The others: median +0.02, typical scatter 0.011. Two read 0.40 and 0.23 fainter, one 0.14 brighter.
- SkyMapper object 251782792 (0.21 brighter in green, 0.40 fainter in red) has errors of 0.1 to 0.3 mag and one red image with a flagged double detection. In a fixed aperture its green light is steady. 251744871 (0.12 and 0.23 fainter) is clearly faint only on 31 July, on flagged images. We take both as bad measurements. 251745350 (0.18 brighter in green, 0.14 in red) is well measured and may be a real variable star.

## How the search went
The 2006 eclipse was found by looking, not predicted: 13 stars with a single published eclipse, 10 of them with ASAS-3 data. The date in July 2014 was written down before the SkyMapper data were looked up. The eclipses due in February 2002 and May 2010 cannot be checked: the nearest nights are more than 100 days from the middle.

## Velocities and which star is in front
Six visits, 0.3 km/s added to each error. No motion: chi-square 2,733. Circular orbit with the eclipse period and date: 116. Eccentric orbit: 2.7 with two degrees of freedom. Eccentricities from 0.30 to 0.72 are allowed at 2 sigma, so these six values do not fix the shape; Gaia's own orbit has 0.42 ± 0.11. With a period of 2,277 or 4,553 days the best eccentric orbit has chi-square 21.5 and 35.0.

The velocity goes from -6 km/s (November 2017) through +3 (3 September 2018, eclipse beginning) to +13 (February 2019): the measured star turns from approaching to receding, so it is nearest to us at mid-eclipse. We take the measured star to be the red giant, which gives most of the red light. The eclipse is deeper in blue than in red light (Gaia on 2018-09-03: BP 0.24, RP 0.11 mag), which fits: the hidden light is less red than the light that stays.

## The neighbour has a Gaia orbit too
Gaia DR4 lists orbits for both stars: 1,484 ± 30 days for this one (significance 23.4), 1,593 ± 237 days for the bright neighbour (significance 6.6). We take them as two unrelated double stars. The orbits differ in tilt (82 and 113 degrees) and direction (nodes at 90 and 16 degrees), and the stars differ in parallax (0.40 and 0.33 mas, errors 0.02 and 0.01) and in motion across the sky. A period in this range is common: 12% of the 4.4 million orbits in that table lie between 1,400 and 1,700 days. The eclipses belong to this star, because SkyMapper, ZTF and Gaia see the two separately.

## Left out because it is not certain
- Harvard plates: a weak sign of an eclipse in June 1931.
- A shallow second eclipse at about a third of the cycle.
- The type of the hidden star.
- VSX lists a slow variable 10 arcsec away. It is the fainter star above (Gaia DR3 4093722450165651456) and changes by 0.14 mag, far too little to cause these eclipses.

## The neighbour as a comparison star
In green the star is normally 0.55 to 0.62 mag brighter than its bright neighbour (`neighbour.csv`, 2015 to 2020) and 0.67 in ZTF g (282 nights, scatter 0.016). On 29 to 31 July 2014 the difference was 0.01 to 0.05. On 3 and 4 September 2018, early in that eclipse, ZTF has 0.41 and 0.37. The two filters differ a little, so compare like with like.

## When it can be seen
The star is less than 25 degrees from the Sun from 6 December 2026 to 22 January 2027. On 23 January it stands about 8 to 13 degrees high at the end of the night (Sun 12 degrees below the horizon) from Chile, Australia, Arizona and Hawaii; on 4 February about 18 to 22 degrees. The first ASAS-SN night of each year from 2015 to 2026 fell between 7 and 24 February, except in 2016 (8 March). The eclipse after this one is due in March 2031.
