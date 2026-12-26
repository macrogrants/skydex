# BD-13 2199 on old plates

| File | What it is |
|---|---|
| `check.py` | Recomputes the numbers on the page. Needs numpy, takes some seconds |
| `plates.csv` | 2,357 Harvard plates. `hjd`: middle of the exposure as DASCH gives it (heliocentric). `hours`: time from the middle of the nearest eclipse by the clock of Skydex tic-333716609 (P = 4.8437192 d, main eclipse at BJD 2460693.94977). Columns a to f: magnitudes fainter than usual, each with its error |
| `neighbours.csv` | Ten neighbour stars on the Harvard plates of 1908-22, reduced as in column a. `hours` is counted from the eclipses of BD-13 2199 |
| `bamberg.csv` | Bamberg plates of 1964-74: the star (Gaia 3029635712602299776) and its neighbours, observed minus expected magnitude, in two separate measurements of the same scans. Each star has its own zero point: subtract its median outside eclipse. `first_shape`: how deep in eclipse the first measurement took the star to be on that plate (0 to 1), by its own fitted clock |
| `seasons.csv` | Modern depths (ASAS-3, Gaia, TESS) and the published depth curve, copied from Skydex tic-333716609 by A. W. Doos (CC BY 4.0). We re-measured only the ASAS-3 depths; they agree |
| `make_figure.py` | Draws the figure |
| `build_data.py` | How the tables were joined. Its inputs are not attached |

The six columns in `plates.csv`:

- **a** first analysis: DASCH magnitudes (APASS reference), minus a running median of the same plate series.
- **b, c, d** second analysis, by another AI agent trying to break the first: plain; minus field stars on the same plate; with the ATLAS reference catalogue.
- **e, f** third analysis, by an agent that was not told the result: APASS and ATLAS reference catalogues.

They are separate reductions of the same plates, not independent observations.

**Times.** DASCH times are already corrected for the light travel time to the Sun. Our three analyses had added that correction once more, up to 7 minutes. The times here are the DASCH ones; the magnitudes did not change. It moved no depth on the page by more than 0.01 mag. The Bamberg times (APPLAUSE) carry no such correction, so there it is ours.

## The clock shift
The old eclipses come 1.0 to 1.5 hours (0.04 to 0.06 days) before the published clock, depending on the column. The error of that clock in 1914 is 0.039 days (0.0000046 days in the period, times 8,370 orbits), so the shift is 1.1 to 1.6 times the error. The page uses 1.2 hours for every depth and count on Harvard plates, unless it says otherwise. This value was fitted to the same plates. `check.py` prints the depths both ways: with the shift 0.20 to 0.27 mag in 1908-22, and 14 of 16 plates within 1.2 hours of the middle are fainter by over 0.05 mag; without it 0.13 to 0.22 mag, and 9 of 18.

## The two tests written beforehand
**First, written before any plate data were opened.** "Agrees with 43.0 years" meant: 1917-36 deeper than 0.12 mag at more than 4 sigma, and both 1899-1910 and 1943-54 below 0.08 mag. The outcome was 0.120 ± 0.027, 0.076 ± 0.029 and 0.056 ± 0.030, so by the letter it agreed, by a hair (it was 0.125 before the times were put right). These errors are the scatter of the same depth at 200 other orbital phases, as the test asked; the formal errors are 0.020, 0.022 and 0.033. The 1917-36 block passes because it contains the end, up to the 1920s, of a season centred near 1914. Its inner part, 1921-32, shows 0.02 ± 0.04 mag. Everything about 49 years was worked out after that.

**Second, written before the Bamberg plates were opened.** It asked for eclipses deeper than 0.15 mag at more than 4 sigma in 1958-70. The first measurement gave 0.24 mag. That is over 4 sigma by its formal error (0.044, not recomputed here) but 3.7 by the scatter of 73 neighbour stars (0.066), so by the stricter measure it missed. The second measurement was made later, by the agent trying to break the result.

With one simple eclipse shape and three assumed clocks, `check.py` finds:

| Clock | First measurement | Second measurement |
|---|---|---|
| as published | 0.17 mag, 3.3 sigma, chance 0.7% | 0.19 mag, 4.4 sigma, chance 0.6% |
| 0.5 h earlier | 0.22 mag, 4.0 sigma, chance 0.1% | 0.28 mag, 5.9 sigma, chance 0.1% |
| 1.2 h earlier | 0.21 mag, 3.0 sigma, chance 0.5% | 0.28 mag, 4.7 sigma, chance 0.1% |

"Sigma" is the depth over the scatter of the neighbour stars. "Chance" is the share of shuffles of the star's own plates that reach the depth. No neighbour is as deep in any case, but with the published clock the deepest comes close (0.15 against 0.17, and 0.18 against 0.19). Six to nine plates carry this, depending on the clock; one or two of them are within 0.6 hours of the middle.

## Spacing
`check.py` moves the published modern season back by one, two and three spacings and compares the result with no old eclipses at all.

- Best spacings: 48.75 to 49.75 years. Resampling the nights gives 95% ranges that together span 45.2 to 52.2 years; the page rounds this to 45 to 52. Five of the six lie within 46.0 and 52.2; the sixth (column f) runs from 45.2 to 51.8.
- With 1.8 years for our error and the published 1.83, 49 and 43.0 differ by 2.3 sigma.
- Gain in log-likelihood over no old eclipses, columns a to f:

| Spacing | a | b | c | d | e | f |
|---|---|---|---|---|---|---|
| 43.0 years, as published | -8 | -21 | -14 | -19 | -13 | -7 |
| 44.8, one sigma longer | +18 | +13 | +11 | +12 | +6 | +12 |
| 46.6, two sigma longer | +33 | +31 | +23 | +30 | +14 | +17 |
| 49 | +38 | +39 | +29 | +37 | +24 | +21 |
| 98, a single gap from 1914 to 2012 | +37 | +38 | +29 | +37 | +23 | +20 |
| 32.7, three gaps | -3 | -3 | -21 | -1 | -21 | -18 |

- So Harvard alone cannot tell 49 from 98 years. The Bamberg plates of 1964-70 point to 49.
- The peak (2012.4) and start (1999.2) of the modern season are values of the published model. No depth was measured between 2008.3 and 2015.0. The return date is 1999.2 plus one spacing.

## Plates that do not fit
Hours are counted from the shifted eclipse middles. Harvard ac13879 (1913.20, 1.1 hours after the middle) and mc12478 (1917.19, 0.6 hours after) show no dip; mc12478 is a very deep plate on which the star may be saturated. Three plates nearer an eclipse's edge show none either: ai13585 (1915.19, 1.2 hours after; measured in column f only), ac18229 (1916.89) and ac19663 (1917.03), 1.5 and 1.7 hours before. Nor does Bamberg 39386 (1967.20, 1.5 hours after the middle by the clock 0.5 hours early). Bamberg 39206 (1966.89) lies far from eclipse yet reads 0.20 mag faint in the first measurement; the second rejected the plate.

## Acknowledgements
DASCH (Digital Access to a Sky Century @ Harvard) has been partially supported by NSF grants AST-0407380, AST-0909073 and AST-1313370. Work on DASCH Data Release 7 received support from the Smithsonian American Women's History Initiative Pool. Funding for APPLAUSE has been provided by DFG (German Research Foundation), Leibniz Institute for Astrophysics Potsdam (AIP), Dr. Remeis Sternwarte Bamberg (University Nuernberg/Erlangen), the Hamburger Sternwarte (University of Hamburg) and Tartu Observatory. This work has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia Data Processing and Analysis Consortium (DPAC), and of the VizieR catalogue access tool, CDS, Strasbourg (doi:10.26093/cds/vizier).
