# V991 Her: what each file is, and details left out of the page

| file | content |
|---|---|
| `plates.csv` | Harvard plates (DASCH DR7, APASS calibration, about Johnson B): Julian date, plate series, magnitude of V991 Her, of six steady giants (`hip...`) and of 19 more (`g01` to `g19`) on the same plate. Kept: local scatter under 0.35 mag, at least 0.5 mag above the plate limit, none of the quality flags 6 to 9, 16 and 26, and at least three of the six giants measured |
| `giants19.csv` | the 19 giants: Gaia DR4 number, position, G, BP-RP and `b_est`, their B estimated from Gaia (good to 0.03 mag). Chosen by analysis C: near V991 Her in the sky, in brightness and in colour, and steady in Gaia |
| `like_giants.csv` | 3,721 single Hipparcos giants with BP-RP 1.25 to 1.45, absolute G brighter than 3 and V 8 to 10, not variable in Hipparcos or Gaia DR4: V and B from Gaia DR3 spectra (2014-17), Hp, VT and BT from Hipparcos and Tycho (1990-93) |
| `hipparcos.csv` | Hipparcos epoch photometry (Hp), quality flag 0 to 2 |
| `bordeaux.csv` | Bordeaux meridian circle (M2000, VizieR I/272): magnitude in its own band, close to V, for V991 Her and the four of the six giants it covers |
| `asas3_yearly.csv` | ASAS-3 V, grades A and B, third aperture: median, mean level and height of a 20.18-day sine for each year |
| `gaia_brightness.csv`, `gaia_velocities.csv` | Gaia DR4 G, BP, RP and radial velocity on every visit. `day` counts from 2010.0 (Gaia's own time scale, TCB) |
| `stars.csv` | V991 Her and the six giants: B and V computed by Gaia from its DR3 spectra (2014-17); Hp, VT and BT from Hipparcos and Tycho (1990-93); mean G and BP-RP |
| `check.py` | recomputes the numbers (about 25 seconds) |
| `make_figure.py` | the figure: `uv run --with numpy,pandas,matplotlib,pillow python make_figure.py figure.webp` |
| `build_data.py` | raw downloads to tables. Raw data: DASCH `querycat` and `lightcurve` services, the ESA Hipparcos epoch photometry page (HIP 90417), the ASAS-3 light curve page, and the Gaia DR4 files `EpochPhotometry` and `RvsEpochParametersSingle`. Not covered: `like_giants.csv` and `b_est`, which come from the Hipparcos and Tycho catalogues joined with the Gaia DR4 source table and Gaia DR3 synthetic photometry |

## Four analyses

All four are ours, made by AI agents with separate code. B was asked to break the result of A. C was given the question but not the answer, and used the 19 other giants for the plates. D (2026-12-26) was the last check before publication: it went back to the raw downloads, used all 25 giants, and undid the scale of the plates. They share the same archives. The ranges on the page cover all four.

| | A (`check.py`) | B | C (blind) | D |
|---|---|---|---|---|
| 1990-93 against 2014-17 | 0.95 to 0.97 mag (medians in Hp, VT, BT); 0.91 (mean of the 27 dates) | 0.96 to 1.00 (same three bands) | 0.84 (level of one sine through all Hipparcos points) | 0.95 to 0.96 (medians, against 3,721 giants); 0.86 (level of one sine) |
| Plates, 1900-15 to about 1950 | 0.25 mag (1940-53) | 0.25 | 0.21 to 0.25 (1950-54) | 0.20 |
| to the early 1980s | 0.53 (1978-85) | 0.52 | 0.38 to 0.43 (1980-85) | 0.45 |
| to 1985-89 | 0.72 | 0.73 | 0.63 to 0.71 | 0.78 |
| 2014-17 below 1900-15 in blue light | 0.24 ± 0.07 | 0.23 ± 0.07 | 0.17 ± 0.05 | 0.21 |
| Wave on the plates of 1980-89 | not found, under 0.3 mag | not tested | about 0.13 mag at 20.4 days | about 0.2 mag at 20.5 days, under 0.3 mag |
| Largest velocity swing K at 20.18 d (95%) | 0.7 to 0.8 km/s | 0.8 | 0.55 | 0.75 (all scatter from an orbit), 0.45 (scatter from the star) |

With all 25 giants as the reference, A's three plate values become 0.19, 0.42 and 0.67.

**Scale of the plates.** Two giants that differ by one magnitude in B (from Gaia) differ by only 0.81 to 0.89 mag on the plates. Undoing this turns 0.19, 0.42 and 0.67 into 0.20, 0.48 and 0.78 (`check.py`; D has 0.45 for the second). C did it with the giants' Tycho magnitudes, A and B did not. The figure has it undone.

In A and B the limit on K counts only the measurement errors as noise, so all of the extra scatter may belong to an orbit. C treats that scatter as noise from the star.

## Plates: how steady are the other giants?

- **All plates together.** From 1930 on, V991 Her has faded more than every one of the 25 giants in every period. The giants fade by at most 0.14 mag. Three of them (g04, g07, g11) come out brighter by 0.20 to 0.25 mag in 1940-53, which we did not explain. In the figure, which has the plate scale undone and a separate point for 1950-54, they reach 0.3 to 0.5 mag. A fit of the drifts on brightness and colour gives only 0.01 to 0.02 mag for a giant like V991 Her.
- **Series by series.** V991 Her fades by 0.18 mag in series ac, 0.18 in am and 0.15 in ai from 1900-15 to 1940-53, and by 0.35 in dnb from 1965-78 to 1985-90. The strongest fade of any other giant in the same series is 0.09, 0.14, 0.12 and 0.04. The margin is thin in am and ai, and in the 1930s one or two giants in those series faded as much as V991 Her. With the cuts of D one giant (`g05`, 11 plates before 1915) fades by 0.21 in ai, more than V991 Her. So the page rests only on all plates together and on series dnb.
- **Six giants are too few for this test.** With only the six as reference, HIP 89590 seems to fade by 0.15 mag in ac and by 0.21 in ai, and to brighten by 0.17 in am. Against the 25 it moves by at most 0.05. The six fall into two groups of brightness (B 9.3 and 10.2 to 10.8), so their median probably jumps from one group to the other. Leaving out any one of the six changes V991 Her's fade by at most 0.05 mag.
- **One giant left out.** C downloaded a 20th giant (Gaia DR4 4509488993913431168) and left it out. It comes out 0.3 mag brighter on the late plates. With it included, V991 Her still fades more than all others.

## The 20-day wave

- **1990-93.** The height comes out between 0.46 and 0.64 mag, depending on how slow changes are removed. The Hipparcos catalogue period of 40.48 days is twice the true one. The points of 1990 alone (8 dates) cannot fix a wave.
- **1980-89 plates.** With the phase free in each year, A finds no wave: the strongest one near 20 days explains 0.20 of the scatter, the same as in shuffled data (0.21). C finds about 0.13 mag at 20.4 days. D, with all 25 giants as reference, finds a wave at 20.5 days that explains 0.32 of the scatter (shuffled data do as well in 0.5% of trials), as a planted wave of about 0.2 mag would. A planted wave of 0.3 mag beats the real data in 98 to 100% of trials in A and D. In 1985-89 alone nothing is found. So the star had lost 0.4 to 0.8 mag without a wave like that of 1990-93: most of the loss was spread evenly around the star.
- **1900-40 plates.** Planted waves of 0.15 mag (new phase every year) beat the real data in every trial for 1900-15, 1915-30 and 1930-40. For 1940-47, C and D both find a wave of about 0.1 mag, C at 20.2 and D at 19.8 days; in D none of 200 shuffled sets and none of the 25 giants does as well. A's first test, which assumed one steady phase, did not see it. It is not on the page.
- **Bands.** Plates measure blue light, Hipparcos Hp, ASAS V and Gaia G. These are not the same, but that is a small effect next to a factor of five.

## Spots, dust and colour

- **Size of spots.** Blackbodies, no limb darkening. Losing 0.84 to 1.0 mag over a whole turn needs 54 to 60% of the disc covered if the spots are black, 63 to 70% if they have 3,500 K on a 4,750 K star, and up to 79% if the level of 1900-15 is the unspotted one. Such spots would change B-V by 0.08 to 0.11 mag. The measurement, 0.01 ± 0.08, can neither show nor exclude that.
- **What others found.** Oláh et al. (2014) attribute about half of the luminosity change of IL Hya and one third of that of XX Tri to temperature changes from spots and bright patches, and suggest that the stars' radii change too. Their third star, DM UMa, varies by 0.6 mag with little or no change of B-V, as here. Kővári et al. (2025) find that the unspotted brightness of XX Tri itself has risen. We found no list of the larger group of Tang (2012). Her talk slides of 2012 place the new stars in the Kepler field, whose centre is 32 degrees from V991 Her. The text of the thesis, of two talks and of a poster contains neither the names nor the position of V991 Her; we did not read star names inside pictures.
- **Dust.** Ordinary dust that takes 0.95 mag in V takes about 1.26 in B; we see 0.96 ± 0.07. Dust with large grains is not excluded for 1990-93. The small fade seen by Gaia is not grey: yearly medians of BP-RP go from 1.325 (2016) to 1.361 (2019) while G fades by 0.13 mag (2017-19 minus 2014-16: 0.029 ± 0.009). Infrared magnitudes (2MASS K 5.97; WISE W3 5.83, W4 5.72) show no large excess, so no warm shell that takes half of the light was seen in 2010. They say nothing about a cloud in our line of sight.

## Other details

- **1970s.** Photoelectric photometry published by Yoss et al. (1981, AJ 86, 36) gives V 8.73 and B-V 1.12, so B 9.85: 0.13 mag fainter than in 2014-17. The plates of 1965-78 give 0.16 ± 0.07.
- **1998.6.** The Bordeaux value is a mean of 11 observations taken within about four years.
- **Gaps.** Few plates exist from 1954 to 1970. We have nothing between March 1993 and the Bordeaux observations, and nothing from 2010 to September 2014.
- **Against 2019.** Gaia's last full year is 0.11 mag fainter than 2014-17. Measured from there, 1990-93 is about 0.7 to 0.9 mag fainter.
- **After 2019.** TESS images of 2020 to 2024 suggest that the star brightened again by about 0.15 mag. Our TESS measurements failed their own test on steady stars (23% were off by more than 0.025 mag, 10% was allowed), so this is not on the page.
- **Neighbours.** Gaia DR3 has no star brighter than G 14.5 within 45 arcsec.
- **Velocities.** Mean -33.6 km/s. Published values agree: -33.1 (Pozhath & Lambert 2024, arXiv:2406.10526) and -32.4 ± 0.8 from three observations (catalogue of Barbier-Brossat & Figon 2000). The 41 visits scatter more than their errors (chi-square per visit 3.0), as spots would cause. The best sine near 20 days has K 0.34 km/s; shuffled visits do as well in about 5% of trials, so it is not claimed.
- **Mass limits** assume a star of 1 to 2.5 solar masses. Its mass has not been measured. A companion of 0.08 solar masses at 20.18 days, edge-on, would give K 3.3 to 5.9 km/s; K under 0.8 then needs an orbit within 8 to 14 degrees of face-on (1 to 3% of random orbits). For orbits up to 1,500 days the limit on M sin i stays below 0.1 solar masses.
- **Tilt of the spin.** A radius of 6 to 7 solar radii (Gaia DR3 gives 6.8 and 6.9 from its low-resolution spectra) and 20.18 days mean 15 to 18 km/s at the equator. The line broadening is 14 km/s in Gaia DR4 and 9.5 in DR3, so the spin axis is roughly 30 to 70 degrees from our line of sight. An orbit in the same plane as the spin could not hide a star. The broadening includes turbulence, and the shared plane is an assumption.
- **Turn or pulsation.** A giant of 6 to 7 solar radii and 1 to 2.5 solar masses should pulsate (lowest radial tone) in roughly 0.4 to 1.7 days, taking a pulsation constant of 0.04 to 0.09 days. A tone of 20 days needs a radius of about 40 solar radii or more. So we read the 20.18 days as the turn of the star, although the GCVS type is SRD: (semi-regular, uncertain).
- **No other sign of a companion.** Gaia DR3 fits the star well as a single point (RUWE 0.97), and its motion between Hipparcos and Gaia shows no significant acceleration (Brandt 2021). The Gaia DR4 two-body orbit tables have no entry within 15 arcsec of it.
- **Older papers that contain the star.** ADS full text finds the number 170052 in Griffin (1971, velocities), Eggen (1976, 1977, 1979, photometry), Shectman et al. (1983) and Kent (1990). The last two used it as a velocity standard. We saw only the passages that ADS shows for these two and could not open the scans of the others, so we cannot say if one of them remarks on its brightness.
- **How it was found.** The search compared Hipparcos magnitudes with the level predicted from Gaia for 58,096 stars. Its fixed rule selects stars that Hipparcos did not call variable; V991 Her is not one of them. It stood out afterwards, in the list of all changes.

References: Adelman 2001, Baltic Astronomy 10, 589. Barbier-Brossat & Figon 2000, A&AS 142, 217. Brandt 2021, ApJS 254, 42. Dubath et al. 2011, MNRAS 414, 2602. Eggen 1976, PASP 88, 426; 1977, ApJ 215, 812; 1979, ApJ 229, 158. Freund et al. 2022, A&A 664, A105. Griffin 1971, MNRAS 155, 1. Kent 1990, AJ 100, 377. Kiraga 2012, Acta Astronomica 62, 67. Kővári et al. 2025, A&A 701, A103. Oláh et al. 2014, A&A 572, A94. Pozhath & Lambert 2024, MNRAS 531, 4823. Rapaport et al. 2001, A&A 376, 325. Richards et al. 2012, ApJS 203, 32. Shectman et al. 1983, AJ 88, 477. Tang et al. 2010, ApJ 710, L77. Tang 2012, PhD thesis, Harvard University (dasch.cfa.harvard.edu/publications/thesis_bound_20120510.pdf), and AAS Meeting 219, abstract 104.04. Yoss et al. 1981, AJ 86, 36.
