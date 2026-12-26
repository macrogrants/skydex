# Files

| File | What it is |
| --- | --- |
| `check_speeds.py` | Speeds, ranks, simulated samples and every limit on the merged share (numpy, a few minutes) |
| `make_figure.py` | Draws the figure |
| `stars.csv` | The 52 stars: position, motion, wave, who reported the period, spectral type, mass and temperature for hydrogen (`_H`), mixed and helium (`_He`) atmospheres, cooling age (`cool_`) and life of the parent star (`life_`) in billion years. `hydrogen` is 1 if `type` begins with DA. `p_hydrogen` is the hydrogen probability from Gaia low-resolution spectra (Vincent et al. 2024) |
| `quiet.csv` | 4,270 quiet white dwarfs: all that the matching picks for one of the 52 stars or of the second analysis, with and without the hydrogen condition |
| `quiet_sample.csv` | 291 quiet stars, up to 6 for each of the 52, with positions and motions, to fit a merged share for quiet stars |
| `ordinary.csv` | 2,028 quiet white dwarfs with a hydrogen class (probability 0.8 or more): mass, total age as a single star, motion, speed |
| `delays.csv` | Time from birth to merger, read by pixel from figure A1 of Cheng et al. (2020), for three mass ranges; heights are relative. 56%, 70% and 78% of the mergers lie within 3 billion years, so the late tail carries the limit |
| `control_carbon.csv` | The 16 warm carbon white dwarfs used as a control. Eleven are above 1.15 solar masses, all are hotter than 11,000 K; most of the 52 are lighter and cooler |
| `second_analysis.csv` | The 61 stars of the second analysis; 42 are among the 52 |

# How the stars were chosen
- White dwarf candidates of Gentile Fusillo et al. (2021), hydrogen mass 0.75 to 1.05 with an error of 0.08 or less, parallax at least 10 times its error, outside 10,000 to 14,000 K (pulsating stars) unless a spin or a magnetic field is published.
- Period below 3 hours, either seen by both Gaia DR4 and ZTF in one of our own searches, or given in a paper. We went through the tables of Oliveira da Rosa et al. 2024, Moss et al. 2025, Jewett et al. 2024, Hernandez et al. 2024 (which also collects older periods), Bagnulo & Landstreet 2024, Steen et al. 2024, Lin et al. 2026 and Xiang & Li 2026. Other papers may hold more.
- `wave_min` is the strongest wave in minutes, and "period" on the page means this wave. The full turn can be two or three times as long: 6.66 hours in WDJ0006+0755. Without that star the mean rank is 0.51 and the first limit 0.30.
- No period is new; `reported_by` names who reported each one. "Through" means that we read the credit in the second paper, not in the first. Skydex names are entries on this site: `lspm-j2310-2652-modulation` is by Josh Ludan, the others come from the searches of this page's authors.
- Four periods are doubtful. WDJ0722+6226 and WDJ1310+6746: only one of two searches found them. WDJ1257+3414: seen in one of three TESS sectors (Oliveira da Rosa et al. 2024), and Moss et al. (2025) do not see it. WDJ0140+1048: 4.2 sigma in one TESS sector. Without the four the mean rank is 0.50 and the first limit 0.30.
- An earlier draft had 39 stars. It had missed 13 whose period was already in a paper, among them the fastest of all, WDJ1029+1127 (88 km/s). With 39 stars the rank was 0.51 ± 0.05 and the first limit 0.38 instead of 0.29.
- Many published stars were picked by others for reasons we do not control, such as brightness or a known magnetic field.
- Quiet stars: the same list and cuts, no wave above what 98% of scrambled light curves give where the Gaia light curve was searched, none of the varying stars named here.

# Hydrogen or not
`type` is from the Montreal White Dwarf Database, except WDJ0035-1225 and WDJ1430-5623 (Reding et al. 2023) and WDJ1536-0552 (Hernandez et al. 2024). The Gaia low-resolution classes fail on magnetic stars: 18 of the 42 hydrogen stars get a hydrogen probability below 0.5 there. For some stars the database type itself comes from the Gaia spectra. With the 24 stars of probability 0.5 or more alone, the first limit is 0.53.

Why the page gives two ranks: quiet stars without hydrogen lines probably have helium in their atmospheres, and then their hydrogen masses are too high. Such stars are really lighter and older, so they are fast and make the quiet stars look fast. Among quiet stars with a hydrogen class (probability 0.5 or more) the 42 hydrogen stars rank 0.57 ± 0.05 instead of 0.53. That is not a significant excess, but it is the fairer comparison.

# What was planned and what was not
- Planned before any speed was read: the test of speed rank against matched quiet stars, expecting faster stars; the merger times falling as 1/t from 0.1 to 10 billion years.
- Not planned: the merger times of Cheng et al. (2020), the upper mass limit of 1.05, the restriction to sure periods, the hydrogen-only comparison and the fitted speed law.
- The planned sample of 54 stars (0.75 to 1.35 solar masses) looked slower than its quiet stars (rank 0.40 ± 0.04). A fresh sample of 41 published stars did not confirm that (0.55 ± 0.05), so it is not claimed. These two samples are not attached.
- Above 1.05 solar masses 24 sure stars gave a merged share of 0.76 (0.39 to 0.98), and quiet stars 0.61 (0.42 to 0.82): no answer.

# How much the speed law matters
The limit rests on how fast stars of a given age move. For merger times of Cheng et al. (2020) and all 52 stars it is 0.21, 0.29, 0.54 and 0.91 for model speeds 10% higher, as printed, 10% lower and 20% lower. A law fitted to the ordinary white dwarfs in `ordinary.csv` is 12% faster than the printed one at 1 billion years, 10% slower at 5 and 13% slower at 7. It gives 0.35, and 0.44 for the 42 hydrogen stars. Some of those ordinary stars are merged pairs themselves, which may make the fitted law a little too fast.

The law of Caliskan et al. (2026, arXiv:2610.10675; table 4, total speed of their thin-disc white dwarfs of all masses, power 0.145) gives 0.60 in the fit. The stars in `ordinary.csv` prefer a power of 0.38.

# The fit and the speed rank
The fit uses both directions of motion and the whole spread of speeds. The mean speed rank alone says less. Largest share by the rank alone, merger times of Cheng et al. (2020); in brackets the share that matches the observed rank best:

| Speed law | All 52 | 42 hydrogen stars |
| --- | --- | --- |
| printed | 0.68 (0.30) | 0.82 (0.38) |
| fitted | 0.76 (0.26) | 0.92 (0.38) |
| printed, 10% lower | 0.88 (0.52) | no limit (0.60) |

The fit was also tried on 400 simulated samples for each true share (all 52 stars, printed law). The middle value of its largest share is 0.27, 0.38, 0.51, 0.62 and 0.79 for true shares of 0, 0.1, 0.2, 0.3 and 0.5. It is 0.29 or less, as for the real stars, in 64%, 23%, 6%, 1% and 0% of the samples.

The comparison with quiet stars does not need the law at all.

# Two ways to simulate merged pairs
With the speed law, samples made only of merged pairs (merger times of Cheng et al. 2020) never rank as low as the 52 stars in 2,000 runs. With the measured speeds of ordinary white dwarfs of the same age instead, 0.1 to 0.5% do. For the hydrogen-only comparison the numbers are 0.3% and 1 to 4%. For merger times falling as 1/t from 0.1 to 10 billion years they are 5% and 9 to 15%, and 15% and 27 to 38% with hydrogen stars only, so the rank alone does not exclude that case; the fit of all speeds puts the limits in the table of the page.

# The second analysis
It was written separately, with its own period search, ages, speed law and reading of the merger times, and gives a largest share of 0.47 (0.29 to 0.85 under other assumptions). `check_speeds.py` puts its 61 stars through the fit of this page: 0.35. Its stars that come from its own search have not been looked at one by one and are not claimed as new periodic stars.

# Assumptions
- Speeds of stars of a given age: 25 km/s at 1.5 billion years rising to 55 at 7 (Cheng et al. 2019, after Holmberg et al. 2009).
- Cooling ages: Bédard et al. (2020), thick hydrogen layers. Parent stars: Cummings et al. (2018) and Hurley et al. (2000).
- Time from birth to merger plus cooling age is at most 11.5 billion years.
- Sixteen of the 52 stars are below 0.8 solar masses, outside the range of Cheng et al. (2020). They get the merger times of 0.8 to 0.9.
