# OGLE-SMC-CEP-2046: what each file is, and details left out of the page

| file | content |
|---|---|
| `measure.py`, `measure_output.txt` | the swings of both pulsations, the mean brightness, the rescaling factor, the timing and the two-period test, from the tables below (numpy only), and its full output |
| `seasons.csv` | swing of both pulsations and mean brightness, season by season (written by `measure.py`) |
| `ogle.csv` | OGLE magnitudes in I and V: the OGLE-II database (difference images and profile fits, 1997-2000), the OGLE-III Cepheid file (1997-2009) and the OGLE-IV Cepheid file (2010-2016) |
| `rescaling.csv` | how the 1997-2000 I points of this star and 24 other Cepheids were rescaled in the OGLE-III files |
| `gaia.csv` | Gaia DR4 G magnitudes, visit by visit |
| `tess_flux.csv`, `tess_flux_comparison.csv`, `tess_stars.csv` | TESS brightness in one-hour bins (electrons per second; `btjd` is BJD minus 2,457,000) of this star and of five steady Cepheids within 4 arcmin, and their OGLE-IV values |
| `tess_extract.py` | how the TESS tables were made from MAST cut-outs |
| `make_figure.py` | the figure |

## Definitions
- **Main pulsation:** first overtone, 0.7346764 days. **Second pulsation:** second overtone, 0.59283 days (period ratio 0.807).
- **Swing:** largest minus smallest value of the fitted main pulsation. Errors are from 200 resamplings.
  - OGLE: two waves, fitted together with the second pulsation (one wave). Fits with other numbers of waves, made separately, give 0.27 to 0.29 mag for 1997, 0.25 to 0.29 for late 2015 and 0.02 to 0.04 for 2003 to 2009; hence the ± 0.02 mag quoted for 2015.
  - Gaia: only 14 to 20 points a season, so the shape of the OGLE curve of 2015-16 is kept fixed and only its size and timing are fitted; the second pulsation is not fitted. A single wave gives 0.21, 0.31, 0.30, 0.31 and 0.28 mag for the five seasons, two free waves 0.23, 0.32, 0.36, 0.34 and 0.39 with errors up to 0.12.
  - TESS: three waves and the second pulsation.
- **Times:** as given by each source. The same measurements carry times 8.6 minutes earlier in the OGLE-II database than in the OGLE-III file, always by the same amount (0.01 of a cycle); we do not know why, and it does not affect the swings.
- **Gaia to I:** G swing divided by 1.43, the median ratio for the overtone Cepheids of both Clouds (two thirds lie between about 1.37 and 1.49).
- **TESS to I:** through the known I swings of five steady Cepheids. The scale scatters by about 16%. One comparison star is 84% off in sector 95, which is noisy; the median of all sectors and stars is used. With each sector's own scale the values are 0.38 (2018), 0.19 to 0.21 (2020) and 0.12 to 0.14 mag (2023, 2025). Four other TESS reductions, made separately, give 0.38 to 0.44, 0.19 to 0.23 and 0.09 to 0.14 mag.
- **Gaia and TESS in 2018:** 0.32 ± 0.04 mag (early 2018) and 0.42 ± 0.08 (mid-2018) agree within the errors. The later fade does not depend on this: it is seen inside TESS alone.
- **TESS comparison stars:** from 2018 to 2023-25 the median swing in electrons per second fell to 0.99, 0.84, 0.88, 0.90 and 0.78 of its first value, that of this star to 0.28. In single sectors a comparison star can be 36% low or 62% high. In a separate reduction (the wave fitted in every pixel, then a point source at the star's place) this star fell to 0.32 and four comparison stars to 0.95, 0.89, 0.92 and 1.00; the fifth and faintest, OGLE-SMC-CEP-2111, did not repeat: its wave appears 1.5 pixels off the star there, so other light probably gets in. The page therefore quotes four stars.

## The rescaled points
- `measure.py` part 1: file = 0.2232 x database + constant, 0.0003 mag left over, 322 points from 1997 to 2000. The profile-fit reduction gives 0.217.
- V points of the same file are shifted (by 0.216 mag against the OGLE-II catalogue), not rescaled. In 1997 V swings by 0.46 ± 0.08 mag: 1.6 times the database I, as usual (1.7), but 7 times the I of the file. The V points of 1997-98 scatter by about 0.1 mag more than they should.
- **Other stars** (`rescaling.csv`). A first look at 1,217 overtone and double-overtone Cepheids compared fitted swings and flagged 18 others. We then took their difference-image points from the OGLE-II database, with those of two stars that had changed without being flagged and of four steady ones. These 24 are a chosen sample, not a random one.
  - In 23 of them the file equals the database times one constant (0.0002 to 0.0004 mag left over, mostly rounding). OGLE-SMC-CEP-3666 does not follow a single line.
  - Factors go from 0.51 (OGLE-LMC-CEP-0636) to 1.65 (OGLE-LMC-CEP-0916); the four steady stars have 0.97 to 1.05.
  - In 21 stars the factor is within 17% of the change of swing between 1997-2000 (database) and 2001-2009. It looks as if early points were scaled to the later swing. That is our inference; we found no description of it.
  - Two stars changed strongly but have factors near 1: OGLE-SMC-CEP-1270 (swing 0.05 to 0.08 depending on the period used, later 0.18 mag) and OGLE-SMC-CEP-1166 (0.07, later 0.03). Their files show the change.
- The catalogue papers (Soszynski et al. 2008, 2010) say that the OGLE-II data were shifted to agree with OGLE-III. The 2008 paper adds that for "some peculiar Cepheids with variable mean magnitudes more advanced procedure should be applied", without describing it. Neither mentions a change of scale.
- Early I points in these files should therefore not be used to study changes of swing; the OGLE-II database (ogledb.astrouw.edu.pl/~ogle/photdb, by field and star number) has the original values.

## Timing, and two close periods
- `measure.py` part 6, on one clock of 0.7346764 days: the pulsation ran late by 0.16 cycle between 1997 and 2000, stayed within 0.1 cycle from 2000 to 2015, and ran late by half a cycle between 2016 and 2019 (Gaia period 0.734857 days).
- Such slips are not unusual by themselves: Rathour et al. 2025 (arXiv:2503.00661) find irregular period changes in 68% of the overtone Cepheids they analysed in the Clouds. This star is not in the tables of that series that we could search (see the last section).
- Part 7: two steady close periods can fade and return by drifting in and out of step. Against the size and timing of the 18 OGLE seasons the best such fit has a chi-square of 1,165 for 30 degrees of freedom, or 262 if every season gets an extra error of 0.01 mag. It gives 0.17 to 0.19 mag for 1997 where 0.27 is seen (first wave only). A separate fit straight to the 1997-2016 magnitudes gives 0.20 where 0.28 is seen, and leaves a scatter of 0.024 mag against 0.017 when each season is fitted by itself. The fit to the seasons misses the timing by up to 0.12 or 0.13 cycle. The real curve has a flat bottom, and the timing does not jump by half a cycle at the minimum.

## Not in these files
- The place of the wave on the TESS pixels: in a separate reduction with one map per sector it lies 0.02 to 0.25 pixel from the star in the seven sectors.
- The Gaia factor 1.43 and the first look at 1,217 stars come from the public OGLE and Gaia tables.

## The second pulsation
- `measure.py` part 4 (OGLE) and part 5 (TESS). In TESS sector 1 (2018) it is stronger than at any of 81 other periods; in sectors 27 and 28 (2020) taken together it is 0.73 against at most 0.43 electrons per second, with the same phase in both sectors.
- Three comparison Cepheids show nothing at this period in sectors 1 and 27 (separate reduction).
- Gaia: the separate analyses disagree on whether it is seen, so no claim is made.

## Looked up on 2026-12-26
- Rathour et al. 2025 (irregular period changes of Magellanic Cepheids, second paper): not among the 4,456 stars of its three tables (VizieR J/A+A/695/A114, searched by name; OGLE-SMC-CEP-1201, searched the same way, was found).
- Rathour et al. 2026 (third paper, overtone Cepheids with extra weak signals): not among the 449 stars of its three tables (Zenodo 22644776). The first paper of the series (binary candidates, 2024) could not be searched.
- Marquette et al. 2009 (double-mode Cepheids in EROS-2, 1996 to 2003): not among the 129 first/second-overtone stars of the Small Magellanic Cloud. The comparison stars OGLE-SMC-CEP-1963 and 2022 are, 2114 is not. So its absence proves nothing about the swing in those years.
- Smolec et al. 2023 (MNRAS 519, 4010; OGLE-IV data of the overtone Cepheids of both Clouds, very probably with this star among the 1,784 analysed in the Small Cloud): not in the text, and not among the 1,037 stars of the online tables A1 to A3 (copy on the authors' page, users.camk.edu.pl/smolec/cep1O_MNRAS). Those tables list only stars with extra signals, so they do not tell whether the authors noticed the change of swing.
- SIMBAD was offline on 2026-12-23, 24 and 26 and was not searched.
