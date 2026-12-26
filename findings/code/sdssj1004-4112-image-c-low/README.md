# SDSS J1004+4112: test of the 6.7-year delay, and the fade of image C

| File | What it is |
|---|---|
| `check.py` | Recomputes the levels, records, controls, ATLAS numbers, test limits and dates, and the last two rows of the table on image D. Needs numpy, takes seconds |
| `munoz2022.csv` | r-band light curves of images A to D, 2003-2018, from Muñoz et al. 2022 (ApJ 937, 34; VizieR J/ApJ/937/34). Magnitudes as published; dates turned into MJD |
| `ztf_nights.csv` | Nightly means of ZTF DR24 catalogue magnitudes for A to D, g and r, 2018 to October 2025 |
| `forced.csv` | All forced measurements contained in the ZTF alert packets, non-detections included, for image C (ZTF19aanfixr) and image A (ZTF22aabxwbn): difference flux divided by the reference flux. Not every exposure is there: after September 2025 the packets list 48 exposures of image C and hold 43 forced measurements. Missing: 1 November (g), 27 November (g) and 7 December 2025 (g), 12 January (r) and 16 January 2026 (r) |
| `atlas_nights.csv` | ATLAS forced photometry on difference images, nightly means in microjansky, orange (o) and cyan (c), to 23 December 2026: image C, and one point midway between A and B, which ATLAS does not separate |
| `other_lenses.csv` | The same kind of forecast for all 21 image pairs scored in 14 lenses. Copied from the first analysis; `check.py` does not recompute it |
| `make_figure.py` | Draws the figure (numpy, matplotlib, pillow) |
| `build_data.py` | How the first four tables were made from the public downloads |

## Prediction of image D
Image C (Muñoz et al., nothing after 21 June 2018) is smoothed over 15 days and moved by the published 2458.47 days. The step from C to D comes from the overlap before June 2018, and the step from Muñoz r to ZTF r from images A, B and C in spring 2018. Nothing is adjusted afterwards. Five versions exist:

| Version | Averages | Miss, rms | D "stays the same", rms | Correlation |
|---|---|---|---|---|
| First analysis | 10 days | 0.145 mag | 0.233 | 0.85 |
| Second, by an AI agent trying to break the first | 10 days | 0.18 | 0.27 | 0.81 |
| Third, by an agent not told the result | 30 days, deeper images | 0.07 | 0.21 | 0.975 |
| Fourth, by an agent that wrote new code from the raw downloads (26 December) | 10 days | 0.14 | 0.24 | 0.86 |
| `check.py` | 10 days | 0.14 | 0.23 | 0.86 |
| `check.py` | 30 days | 0.11 | 0.20 | 0.95 |

They use the same public data, so they are not independent observations. The main reason for the spread is the step between the two magnitude systems, which rests on 3 to 6 nights per image, depending on the cuts, and D being close to ZTF's limit. In every version D came out slightly brighter than predicted, by 0.02 to 0.12 mag on average.

`check.py` leaves out three wild single nights of D in r: 17 February 2022, 29 December 2023 and 15 September 2025 (the last is later than the comparison). With them the 10-day averages give a miss of 0.16 mag, 0.25 for "no change" and a correlation of 0.81.

Controls: wrong delays (184 here, 173, 313 and 324 in other versions) reach a correlation of at most 0.65. D against A, B or C at the same moment: -0.13 to +0.25 across versions.

How well is the delay confirmed? In 10-day averages every delay from 2430 to 2480 days fits equally well (scatter 0.122 to 0.126 mag); 2420 and 2490 are worse. The third analysis prefers 2450 to 2470. The published error is about 1 day, so this is agreement, not a better value. The third analysis gave a miss of 0.07, 0.085 or 0.13 mag, depending on how shallow the images were allowed to be ("no change": 0.21 each time).

Chance: pairs of unrelated random curves with a memory of 200, 400 or 800 days, sampled like the data, reach a correlation of 0.81 in 0.01, 0.2 and 1.0% of 10,000 trials. In the third analysis the best of 3,000 random curves reached 0.83 and time-reversed curves 0.80, against 0.975 for the real one.

An erratum to Muñoz et al. 2022 exists (ApJ 941, 211). As far as we could find out it corrects one sentence of the introduction; we did not read it at the publisher.

## Image C
- "Month" means a 30-day block with at least 3 nights. The faintest before October 2025: r 20.4 (December 2008), g 20.5 (February 2024; g starts in 2018). There are gaps every summer, and the season 2014-15 has only 7 nights. The faintest single night is r 20.62 on 2 November 2007, about 0.2 mag brighter than the present level.
- Level from October 2025 to January 2026: r 20.77 ± 0.05, g 21.12 ± 0.07. In two halves: r 20.77 and 20.78, g 21.02 and 21.20 (October; November to January), each ± 0.07 to 0.10. A 5% error in the reference flux would move them by up to 0.2 mag. Two other estimates that treat non-detections as limits give r 20.8, g 21.2.
- The ZTF catalogue, which only lists detections, has C on three nights of October 2025: g 20.82 ± 0.22, g 20.21 ± 0.17, r 20.57 ± 0.20. On most nights of that month it is missing, though A is there.
- Image A in the same period: r 19.84 and 19.79, g 20.23 and 19.99.
- Different methods: the levels since October 2025 are forced photometry on difference images, the older points catalogue magnitudes. In January and February 2024 both exist: forced r 20.35 and g 20.41, catalogue r 20.27 and g 20.52. They agree to about 0.1 mag at a faint level.
- With the 5% error included, C is r 20.65 to 20.92, that is 0.2 to 0.5 mag below the earlier record month.
- Colour: C went from g 19.4 to 19.5 (January 2025) to g 21.0 to 21.2, a larger fall than in r. g minus r is about 0.0 when C is at g 19.2 to 19.5, +0.15 at 19.8 to 20.4, +0.29 at 20.4 to 20.8, and +0.35 in the low state. So the colour follows the earlier habit of C.
- Speed: C lost about 1.25 mag in r between mid January and early October 2025. Its largest earlier fade within 330 days was 0.6 to 0.7 mag, depending on where the 30-day blocks start (up to 0.8 with a sliding 30-day window and medians); image B once lost 0.7 to 0.9 (May 2010 to February 2011). Rises of about 1 mag happened in 2009 and 2011-12.
- Before 2003: image D in 2004 repeats image C in 1997. With D minus C = 0.49, C was then at r 20.4 to 20.5 at its faintest, still brighter than now.

## ATLAS
ATLAS separates C (12 arcsec from A) but not A from B. The numbers are changes of light on difference images, so the zero is arbitrary.
- C in orange light: -1 ± 1 microjansky in winter 2024-25, -22 ± 3 from late May to mid June 2025, -36 ± 1 from late September 2025 to 10 May 2026, -21 ± 2 from late May to June 2026, -19 ± 2 in autumn 2026. The fall is about 65% of its light (ZTF r: 68%), and 48 ± 7% of the loss had come back by autumn 2026. In cyan light: 62% lost, 38 ± 6% regained. ZTF g and r together would give a deeper fall in cyan, about 73%; we did not find out why.
- A and B together: the ZTF curve of C up to May 2025, moved by the published delays, says what they should do. We wrote that forecast on 23 December 2026 and had the ATLAS data only afterwards. The comparison itself was set up on 26 December. In orange light, relative to April and May 2026: mid December 2025 to January 2026 +16 ± 3 (expected +16), November 2026 +17 ± 4 (expected +33), 11 to 23 December 2026 +43 ± 7 (expected +40). Over 95 nights chi-squared is 131 with the forecast and 222 with a constant. A second reading of the raw ATLAS files, with other code, gives 121 against 175 for 94 nights. November disagrees; for part of that month the forecast for A comes from a summer gap in the data of C, bridged with a straight line. The expected numbers include a factor 0.78 for a point placed between two images.
- This checks the forecasting on the changes of C in 2024. It says nothing yet on the cause of the fall of 2025.

## Could it be microlensing of C alone?
After removing the delays, the difference between B (or A) and C changes over 200 to 450 days by 0.10 to 0.13 mag rms and at most 0.35 to 0.46 mag, depending on where the 30-day blocks start. If months with a single night are counted, the largest value is 0.85 mag (B) and 0.45 mag (A). All are smaller than 1.25 mag. That favours the quasar itself, but nothing here proves it.

The literature gives reasons for care. Fian et al. 2016 (ApJ 830, 149, arXiv:1608.03831) find microlensing events of about 0.5 mag in C and 0.7 in D in the seasons 2003 to 2010 (with a delay for D predicted by a lens model, before it was measured). Muñoz et al. 2022 find a largest amplitude of roughly 0.5 mag between the images over 13 years; they write that the likeness of the A and B curves suggests C as the main source, and that the D curve argues against it. Forés-Toribio et al. 2024 (A&A 691, A97, arXiv:2410.06853) analyse the microlensing in the same light curves. Hawkins 2020 (A&A 643, A10, arXiv:2010.15007) gives larger changes, 1.10 mag for C against A and 0.98 mag for C against B over about 4.5 years, in half-year means. With the Muñoz et al. data, the published delays and the same bins we get 0.37 and 0.24 mag. We do not know where the difference comes from.

## Dates
C was last seen before the summer gap in mid June 2025 (ATLAS; already down by about 0.6 mag) and was at its low level at the first clear measurements after it, on 3 October 2025 (ZTF and ATLAS; one ATLAS night on 24 September points the same way). It left the low level in the first three weeks of May 2026 (ATLAS): a sudden step fits best on 16 to 20 May, a gradual rise starts between 6 and 12 May. We use 10 May, good to about 3 weeks. Adding the delays: B is low by 24 November 2027 at the latest and until about the end of June 2028, A from 6 January to about 12 August 2028, D from 26 June 2032 to about the end of January 2033. The start is a latest possible date: the stretch in which C was not seen falls in B between early August and 24 November 2027, and B is behind the Sun for part of it.

Before that, B should fade from g 19.2 in March 2027 to 19.45 in early June, only 0.25 mag before the field gets low in the evening sky, and to about 19.7 in July.

## Level of image B and how the test will be read
Since 2020 B has been 0.23 mag brighter in g than C moved by the delay (between 0.18 and 0.33 in every stretch of 120 days with data). Moving the low level of C (g 21.12) gives g 20.9 for B, 20.7 to 21.1 with a 5% error of the reference flux. Tested on the past, the C to B forecast in g missed by 0.09 to 0.12 mag rms. At B's deep minimum of early 2011 (r 20.66, February 2011, 7 nights) B was up to 0.26 mag fainter than the shifted C, so at deep minima the error can be larger.

Before the gap C had reached g 19.95, which puts B at 19.72. If the quasar did a share q of the rest of the fall (to g 21.12, counted in magnitudes), B reaches 20.01 for q = 0.25, 20.30 for q = 0.5 and 20.89 for q = 1. Hence the two limits, set on 26 December 2026, for 30-day averages of B in g between 24 November 2027 and June 2028: fainter than 20.3, at least half of it was the quasar; brighter than 20.0, at least three quarters of it was C alone; in between, undecided. "B stays bright" would not be a test, because B should already be near g 19.7 by July 2027 from the part of the fall seen before the gap. A private change of B itself in 2027-28 could also blur the verdict; image A, 43 days later, is the second check.

## Other lenses
In `other_lenses.csv` forecasts beat "no change" in 16 of 21 image pairs. With equal weight per lens the gain is not significant.
