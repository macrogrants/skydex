# Gaia DR4 5797927780548228992: what each file is, and details left out of the page

| file | content |
|---|---|
| `gaia.csv` | Gaia DR4 epoch photometry: band, time, flux and its error (electrons per second) at each visit |
| `tess_s65.csv` to `tess_s102.csv` | TESS 200-second full-frame images: time and brightness of the star, pixels weighted by a round star image, sky and slow changes removed |
| `make_tess.py` | makes these five tables from TESS cut-outs, and says how to download them |
| `tess_pixels.csv` | size of the wave in each TESS pixel around the star, at the phase of the 3 x 3 sum, with its random error; pixel centres in arcsec east and north of the star |
| `neighbours.csv` | the 19 Gaia DR4 stars within 22 arcsec; positions (Gaia DR3) only for the brighter ones |
| `check_period.py` | recomputes the numbers on the page (numpy only, 2 to 10 minutes), except the colours, the numbers quoted from papers, and columns A to C below |
| `shuffles.py` | the test with 100 shuffled copies of the Gaia data (numpy and finufft) |
| `clock_test.py`, `clock_gaia.csv` | the test of the TESS clock on an eclipsing star (numpy, scipy and astropy), and the Gaia DR4 brightness of that star |
| `make_figure.py` | the figure |

All times are barycentric (TDB), in days after JD 2457850.5. Gaia times were converted from TCB to TDB. TESS times were corrected for the position of the star.

"Test value" is n ln(chi-square without the wave / chi-square with it).

## Four analyses of the same data

All are ours, made by AI agents. B checked A. C was given the star and the data sources, but not the results. D is in this folder: new code, the Gaia light curve fetched again from ESA, and TESS brightness measured anew on 2026-12-26.

| | A | B | C | D (files here) |
|---|---|---|---|---|
| Period, s | 539.479 | 539.479 | 539.479 | 539.479 to 539.480 |
| Half-size in G, % | 8.6 | 8.5 | 8.4 ± 0.3 | 8.3 ± 0.2 |
| in BP, % | 8.9 | 8.9 | 9.2 ± 1.1 | 8.7 ± 0.8 |
| in RP, % | 6.8 | 7.5 | 7.0 ± 1.1 | 7.4 ± 1.1 |
| TESS sectors used | 65, 101, 102 | all five | 65, 101, 102 | all five |
| TESS signal, times the random error in single sectors | not given | 4.2 to 6.4 | 7.4 to 7.6 | 8.7 to 11.5 |
| Lengthening of the period, 10^-7 of itself a year | about 0.9 | 1.0 (0.7 to 1.2) | not needed | 1.1 (0.8 to 1.3) |

A, B and C give half-sizes relative to the median flux, D relative to the mean, which makes D a little smaller. A and B added up 3 x 3 TESS pixels; the neighbours' light in those pixels adds noise, which is why weighting the pixels (D) does better. D uses the image cut-outs that B fetched; C read the image cubes itself.

## Period, error and times of light maximum

- Gaia G alone gives 539.47936 ± 0.00003 s, the mean period of 2014 to 2019 (chi-square curve and resampled visits agree). The page quotes 539.4794 ± 0.0001 s.
- Light maximum of the fitted sine: BJD 2458012.04543 ± 0.00003 (Gaia G) and 2461139.33498 ± 0.00010 (TESS sector 102, April 2026), both TDB. New observations should start from the later one.

## The period is not constant

- The constant Gaia period predicts the TESS maximum of 2023 to 0.02 ± 0.03 cycle, but the four of 2026 come 0.21 to 0.22 cycle late, each with an error of about 0.035 (TESS noise, 0.015 cycle added for other TESS errors, and the error of the Gaia period).
- One clock through Gaia and the five TESS sectors: chi-square 173 with a constant period, 114 with a steady lengthening, for about 107 degrees of freedom. Even with the lengthening the 2023 maximum comes 0.07 cycle early.
- If the TESS wave may run ahead or behind the Gaia one by a constant amount (the two see different colours): 155 against 107.
- Time stamps: in all five sectors the times in the cut-outs are the middle of the exposure, to about 1 second, judged by the start times in the names of seven images per sector. The correction to the barycentre was made for the star itself (up to 42 s different from the detector centre).
- The TESS clock: the eclipsing star ASASSN-V J140155.45-751333.7 (period 0.131531 d, 4 degrees away), measured in the same way, follows one constant period to within 9 s in sectors 38, 39, 65, 66, 93, 99, 100 and 101. A constant period through its Gaia eclipses (2014 to 2020) and those of 2023 misses the ones of 2026 by 8 to 9 s. The maxima of our star in 2026 come about 119 s late, so the clock is not the cause. (Against the TESS period alone, Gaia's eclipses come 46 +- 6 s late, so that star may change its own period a little. It is not in sector 102.)
- Analysis C found that a constant period fits (chi-square 6.8 for 5 degrees of freedom), but its yearly averages left out the last 23 of the 106 Gaia visits, and it used three TESS sectors with larger errors.
- Related stars change their periods in both directions, for BLAPs usually by about 10^-7 a year (Pietrukowicz et al. 2025). So a change of this size would be ordinary. The pull of a companion, or a clock that wanders, could look the same in six years of Gaia and five TESS sectors.

## Is the star hot?

- Colours: Gaia DR4 BP-RP is -0.12. The SDSS colour u-g that Gaia DR4 derives from its low-resolution spectrum is -0.12 ± 0.02 (a 10,000 K star of ordinary size has about +1). SkyMapper gives u-g of -0.13 (DR1, Wolf et al. 2018) and -0.50 (DR4, Onken et al. 2024), read through VizieR. The dust on the whole line of sight is E(B-V) = 0.195 (table of Geier et al. 2019), so the true colours may be bluer: BP-RP down to about -0.4, as in the hot subdwarfs of Bradshaw et al. (-0.22 to -0.49).
- Automatic catalogue temperatures are 10,000 to 12,200 K (GSP-Phot in Gaia DR3 and DR4, StarHorse 2019 and 2021). They rest on models of ordinary stars, with almost no dust, and do not cover hot subdwarfs.
- Gaia DR4 also labels the star a white dwarf from its low-resolution spectrum (two automatic methods, ESP-ELS and UCA). The parallax excludes an ordinary one. We derived no temperature from the spectrum ourselves. Gaia's table of hot-star temperatures has no row for this star.
- Luminosity: 0.148 mas is 6.8 kpc and absolute G 3.7 before dust, but the parallax is only 2.5 times its error (2.6 to 4.4 for one sigma).

## Similar stars

Half-size means the change to either side of the mean. Papers that give the full swing are halved here.

| Stars | Period, minutes | Half-size, % |
|---|---|---|
| this star | 8.99 | 8.4 in G |
| four high-gravity BLAPs (Kupfer et al. 2019) | 3.3 to 7.9 | 5 to 14 in r |
| eight OGLE BLAPs with 9.0 to 9.9 minutes: OGLE-BLAP-134, 162, 165, 167, 171, 178, 182, 184 (Borowicz et al. 2025, table 1) | 9.02 to 9.90 | 5 to 11 in I |
| 12 hot subdwarfs with one wave (Kupfer et al. 2021) | 5.8 to 16 | 2 to 7 in r |
| these 12 with newer data, and 5 more (Bradshaw et al. 2026, table 2) | 3.5 to 16.6 | 1 to 4 in r, 1 to 6 in g |
| three stars of Raymond Flanagan (Zenodo, December 2026) | 8.29, 8.54, 8.71 | 4.5, 5 to 6, about 4 |
| five more of his (25 December 2026; the slowest first found by Lin et al. 2026) | 5.26 to 11.53 | 1 to 4 in G |

Bradshaw et al. class two of their stars (10.75 and 16.57 minutes) as BLAPs. The one nearest to this star, ZTF-sdBV9 (8.80 minutes, half-size 4 in r and 6 in g), they class as a pulsating hot subdwarf. They put a rough line at a full swing of 10%, with exceptions; this star has 17%.

## Other details

- Errors: each Gaia G error has 1.2 percent added. The wave is not a perfect sine: an overtone of 1.2 percent lowers the chi-square from 148 to 112 (106 visits).
- Shuffled copies: `shuffles.py` searches 100 of them on a grid of 10 million frequencies; the highest test value is 47. `check_period.py` does five and reaches 43.
- 1 BP and 3 RP visits, more than 60 percent off the median, are left out.
- At half the frequency (an 18-minute orbit with two unequal halves) the test value is 9 in Gaia, below the level of shuffled data, and TESS shows 2.2 times the random error, also below what noise reaches.
- Gaia's DR4 table of short-timescale variables gives 55.10 cycles a day (26.1 minutes). The test value there is 38, against 252 at 539.479 s. Its table of variability classes has the star but gives no best class; no single class reaches 1 percent.
- The size of the wave in TESS, as a percentage, is not quoted: the pixels (21 arcsec) hold light of other stars. Gaia DR4 lists 19 within 22 arcsec, two of them brighter by 2.5 to 3 magnitudes (19 and 20 arcsec away) and two about as bright (18 arcsec away). The nearest is 5.6 arcsec away with G 20.8.
- Where the TESS signal sits: a round star image fitted to the wave in every pixel, all five sectors together, lies 0 ± 1 arcsec from the star. Chi-square is 203 for 245 pixels at the star, and 444 to 486 at the four stars just named.
- TESS alone cannot tell 539.5 s from 317.8 s, because the images are 200 s apart. Gaia can: the test value at 317.8 s is 15.
- The parallax limit: at 3 sigma the star is farther than 3.1 kpc, so its absolute G magnitude is brighter than 5.4 before any correction for dust. Ordinary white dwarfs are fainter than about 8; one of absolute G 8 would be at 925 parsecs.
- Hydrogen emission: in the median of 99 red spectra of single Gaia DR4 visits, the counts at H-alpha are 0.93 of those in the redder continuum. The same measure gives 1.17 and 1.08 for the known cataclysmic variables WZ Sge and GW Lib, so there is no strong emission. The spectra are not attached.
- A nine-minute orbit: ES Ceti (620 s, two white dwarfs exchanging mass) lengthens its period by 1.6 x 10^-7 of itself a year (P divided by its rate of change = 6.2 million years, de Miguel et al. 2018). It has absolute G 5.5 (Gaia DR3: G 16.80, parallax 0.561 +- 0.068 mas). At that luminosity this star would have a parallax of 0.35 mas; Gaia measures 0.148 +- 0.058. BGEM J1853-1854 (540.0 s, Kosakowski et al. 2026), the closest match in period, is fainter still (absolute G about 6 at its published distance of 3.7 kpc), and its period shortens. The parallax therefore speaks against such a pair but does not exclude it. The eRASS1 X-ray catalogue (Merloni et al. 2024, read through VizieR) has no source within 2 arcmin of this star.
- TESS sectors 12, 38 and 39 also cover the star, but their images are 30 and 10 minutes long and blur a nine-minute wave to about a tenth of its size, so they were not used.
- The same search brought back the 462.388 s period of Gaia DR4 5929109825689001856, published by Ranaivomanana et al. (2025, A&A 693, A268, arXiv:2411.18609). It serves as a check that the method finds such stars.

## References

Baran et al. 2026, PASA 43, e106. Barlow et al. 2022, ApJ 928, 20. Borowicz et al. 2025, arXiv:2510.20823. Bradshaw et al. 2026, arXiv:2603.00240. Brasseur et al. 2019, ASCL 1905.007. Burdge & Householder 2026, arXiv:2612.20959. Culpan et al. 2022, A&A 662, A40. de Miguel et al. 2018, ApJ 852, 19. Flanagan 2026, Zenodo records 24984098, 25013468 and 25511482 (periods 8.29, 8.54 and 8.71 minutes) and 25639078 (five stars). Geier et al. 2019, A&A 621, A38. Kosakowski et al. 2026, arXiv:2612.27753. Kupfer et al. 2019, ApJ 878, L35, arXiv:1906.00979. Kupfer et al. 2021, MNRAS 505, 1254, arXiv:2105.02758. Lin et al. 2026, ApJ 1010, 121, arXiv:2608.19493. Merloni et al. 2024, A&A 682, A34. Mowlavi et al. 2021, A&A 648, A44. Onken et al. 2024, PASA 41, e061. Pietrukowicz et al. 2025, arXiv:2404.16089. Ricker et al. 2015, JATIS 1, 014003. Wolf et al. 2018, PASA 35, e010.
