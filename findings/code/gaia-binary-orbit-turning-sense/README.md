# Files for gaia-binary-orbit-turning-sense

| File | What it is |
|---|---|
| `dr3_lean.py` | Counts turning directions in ESA's DR3 file (writes `dr3_lean.csv`) and compares them with the prediction. Without an argument it only compares |
| `dr3_lean.csv` | The counts, north and south of the ecliptic, by period step. 68-88 days and over 1,000 days have no prediction |
| `prediction_dr3.csv` | The prediction, unchanged since 2026-12-23 21:05 PST (sha256 `4e0af981904037ae...`); the directions were first read at 22:06 PST or later. `modelT` is the prediction. It covers 100 to 1,000 days: 151,590 of the 168,065 orbits. The other columns are comparison models: without the RUWE cut, with orbit size only, and the DR4 lean copied |
| `filter_test.py` | ESA's scan-angle test on 220 real binaries and on their mirror images (writes `filter_strength.csv`; one second) |
| `stars.csv` | The 220 binaries: group, G, ESA's velocity period, and the period, eccentricity and phase we fitted (phase is counted from `day` 0) |
| `visits_missing.csv`, `visits_comparison.csv` | Their Gaia DR4 visits, averaged over the detectors. `day` 0 is 2017.5 |
| `filter_strength.csv` | Strength of the scan-angle signal: as observed, with the orbit turned into its mirror image, and with the orbit taken out |
| `velocity_binaries.csv` | DR4 velocity binaries by period; how many have an ESA position orbit, and an OpenOrbit orbit, with a period within 10% |
| `missing_binaries.csv` | 1,441 binaries of 88-100 days with matching velocity and OpenOrbit periods (within 10%; 99% agree within 1%) and no orbit among ESA's main solutions, in the main or the supplementary table. `turning` is from OpenOrbit. `size_ratio`: see below |
| `model_geometry.py`, `model_cuts.py`, `model_predict.py` | The model as it was run, with folder names changed. They need the DR4 scan pattern and orbit tables, which are too large to attach |
| `second_model.py`, `second_model.csv` | A second model, written separately on 2026-12-26, and its result with each cut on or off. The visit list it needs is too large to attach |
| `two_year_peak.py` | A small calculation, made after the fact, of why there is a second peak near two years. The visit list it needs is not attached |
| `make_figure.py` | Draws the figure (numpy, pandas, matplotlib, pillow) |

ESA's DR3 file: `https://cdn.gea.esac.esa.int/Gaia/gdr3/Non-single_stars/nss_two_body_orbit/NssTwoBodyOrbit_1.csv.gz` (167 MB).

## Definitions
- **Anticlockwise**: north through east on the sky, inclination below 90 degrees, A*G - B*F > 0.
- **Lean**: share turning anticlockwise north of the ecliptic minus the same share south of it, in percentage points. DR3 types `Orbital` and `AstroSpectroSB1`. Over the whole sky DR3 is even (49.7% anticlockwise); only the split shows the lean. The DR4 value of 0.8 is for 3,411,353 orbits of type `Orbital` (0.9 for the 1,560,533 of 100-1,000 days). By distance from the ecliptic, DR3 orbits of 100-1,000 days lean by -0.4 ± 1.3 points (0-5 degrees), 3.4 ± 1.3 (5-10), 7.1 ± 0.9 (10-20), 10.4 ± 0.8 (20-30), 9.6 ± 0.5 (30-45), 8.8 ± 0.5 (45-60) and 6.8 ± 0.6 (60-90). A broad alignment of all stars with the ecliptic poles, scaled to the same average, would give 0.6, 1.6, 3.3, 5.3, 7.8, 9.8 and 11.7, which does not fit. These numbers alone do not exclude aligned stars: if 9% of the orbits had axes scattered by about 14 degrees around the poles (the rest random), the lean would be flat above 20 degrees too (1.7, 4.7, 7.4, 8.5, 8.7, 8.7 and 8.7).
- **ESA's main solutions**: types `Orbital`, `AstroSpectroSB1`, `AstroSpectroSB2`, `OrbitalPoorlyConstrained`. ESA's separate exoplanet search (`OrbitalAlternative`) has an orbit for 136 of the 1,441 stars and 5 of the 100. ESA also has a supplementary table (`nss_two_body_orbit_supp`), made because some flags had been missed. All 100 tested missing stars have no main solution in the main table; one of them (6595008908203910144, below the limit in our test) has one in the supplementary table, so without it the count is 73 of 99. Two of the 60 listed stars are listed only there.
- **Strength**: amplitude of cos 3 psi and sin 3 psi (psi = scan angle) over its error, fitted together with position, motion and parallax (Arenou et al. 2026, Eq. 14), errors enlarged by the misfit. The paper gives the formula of the signal, not that of its error. Ours is the error along the direction of the signal. With the largest error in any direction the counts are 63 of 100, 2 of 60 and 2 of 60; with the mean variance 68, 2 and 3; with the chi-square of the pair 76, 4 and 5 (ours: 73, 2 and 4). ESA drops orbits shorter than one year at 5 or more.

## The model
Real DR4 binaries with periods of 900 to 1,100 days are moved to other periods, with random orientation, once as they are and once as the mirror image. The error of each orbit follows from the star's own Gaia visits. The published DR3 cuts (Halbwachs et al. 2023) are applied to both, and the survivors are counted by direction. No number was tuned to the directions. A rerun of the attached code with new random draws agrees with the prediction within 1.3 points in every step.

**What was known beforehand.** The lean of DR4 by period was known when the model was designed, and the model was first tried on DR4 (chi-square 1,095 to 74 for 17 steps). 85% of the DR3 orbits (143,297) have a DR4 orbit of the same period (within 10%), so the stars are not new. The DR3 directions were. (The orbits found again lean by 8.1 ± 0.3 points, the others by 6.3 ± 0.6.) Copying the DR4 lean at the same periods does not predict them: it leaves 1,128 of 1,432.

**Which cut does it.** Average lean between 100 and 1,000 days, weighted by the number of DR3 orbits per step:

| | Points | At 345-385 days | At 700-760 days | Chi-square |
|---|---|---|---|---|
| observed | 8.0 | 34.0 | 16.3 | |
| all cuts | 6.4 | 33.0 | 15.2 | 1,198 to 69 |
| parallax cut alone (parallax/error > 20,000/period) | 8.2 | 31.7 | 17.5 | 1,310 to 56 |
| all others, without the parallax cut | 1.9 | 10.3 | 4.1 | 1,427 to 767 |

(These runs use the corrected size cut, see "slips". The starting chi-square differs because the error of the model is included.)

**Why.** Near one year an orbit that turns like the star's parallax loop (clockwise north of the ecliptic, anticlockwise south) is hard to tell from it, its parallax error grows, and the cut drops it. The degeneracy, and that this cut removes almost all one-year orbits, are in El-Badry et al. 2024 (arXiv:2411.00088). But 345-385 days holds only 778 orbits and 2% of the summed lean; 63% comes from 600 to 1,000 days. The model gives the second peak near two years, mainly through the same cut. The likely reason is that a free eccentricity adds a loop of half the period, turning the same way, and near two years that loop looks like the parallax. A small calculation made after the fact (`two_year_peak.py`: Gaia's visit pattern, random orientations, the parallax cut alone, stars above a parallax significance s taken as s^-2) gives a lean at 700-760 days of 2 points with the eccentricity and the time of periastron held fixed, but 52 (eccentricity 0.05) and 35 to 36 (0.3) with both free. With s^-3 it gives 3, and 66 to 67 and 51. DR3 has 16, so this supports the cause, not the size. As it predicts, the DR3 lean at 660-800 days falls with eccentricity, except below 0.05: 22 ± 3 (0-0.05), 33 ± 2 (0.05-0.1), 27 ± 1 (0.1-0.2), 16 ± 1 (0.2-0.3), 10 ± 1 (0.3-0.45), 5 ± 2 (0.45-0.6) and -4 ± 2 (above 0.6).

**Where it is weak.**
- Number of orbits per day of period, relative to 490-540 days: the model has 2.3 to 2.7 times too few at 100-200 days, 1.5 times too many at 600-660 days, and 3.3 to 3.9 times too many at 860-1,000 days. DR3 tried acceleration solutions first and kept them when they were good enough. The model leaves this step out, which probably explains the excess. The model of El-Badry et al. 2024 includes it. So above 600 days the sizes of the predicted leans are less certain than the signs.
- At 490-600 days it gives half the observed lean. The best single factor is 1.17 ± 0.03.
- Outside 100-1,000 days there is no prediction: 517 orbits of 68-88 days lean by -22.1 ± 4.4 points (-23 ± 5 for the 485 that DR4 confirms), unexplained; 15,306 orbits over 1,000 days lean by +7.1 ± 0.8.
- The published cuts do not apply to orbits confirmed by velocities (Halbwachs et al. 2023, Table 1), which covers `AstroSpectroSB1`, 33,467 of the orbits. The model applies them to all. In the data only 101 of these fail the parallax cut, and an accepted `Orbital` solution was needed first (El-Badry et al. 2024). At 100-1,000 days type `Orbital` alone leans by 8.9 ± 0.3 points (chi-square 1,191 to 96, factor 1.27), `AstroSpectroSB1` alone by 4.5 ± 0.6 (137 to 33, factor 0.77).

**Second count.** A second program, written without sight of these results, counts the same DR3 shares (53.7% and 45.9%).

**Second model.** Written from the published description on 2026-12-26, sharing no code with the first, with 3,401 other stars (periods of 500 to 1,500 days in DR4). The DR3 directions were known by then, so it is a check of the first model, not a new prediction. Nothing was tuned. Average lean at 100-1,000 days, weighted as above: 6.3 points with all cuts, 8.1 with the parallax cut alone, 1.4 without it (observed 8.0). Chi-square 1,022 to 67, with its errors included; the sign is right in all 15 clear steps; the best single factor is 1.17. It gives 36 ± 5 points at 345-385 days and 15 ± 1 at 700-760 days. It has 1.5 to 3.6 times too many orbits beyond 600 days, as the first has.
Run outside its range, it gives +5 points beyond 1,000 days (observed +7.1 ± 0.8) and -5 ± 1 at 68-88 days (observed -22 ± 4). Only 32 of its stars pass the cuts there, so this does not settle the 68-88 day lean.

## The 220 binaries
Drawn at random from stars whose velocity period (ESA) and position period (OpenOrbit, El-Badry et al. 2026) agree within 10%, with an orbit size over 8 times its error, and which OpenOrbit does not flag, or flags only because the period lies near one of the scan pattern's: 100 missing at 88-100 days, 60 missing at 76-86 or 101-112 days, 60 listed at 88-100 days. The sample, the script and the rules were fixed before the test was run.

- 72 of 100 is the count of the script fixed beforehand. It leaves out the constant term of ESA's formula; with it the count is 73. A second program with its own averaging and orbit fit gives 71 and 73.
- Turned into their mirror images, 40 or 41 of them would pass, and one of the other missing stars would fail. For missing stars this is partly expected, because they were chosen for being missing. The listed stars are the fairer test: 4 of 60 reach the limit as they are, 18 to 20 as mirror images (16 or 17 only as mirror images, 1 or 2 only as they are).
- ESA kept the 4 listed stars, so its own value for them must be below 5. Ours are 5.1 to 5.9. This shows the error of the recomputed value: about 7% of such stars land on the wrong side.
- With the orbit taken out, no star reaches the limit.
- Of the 73, all pass ESA's published cuts on parallax, orbit size, eccentricity error and inclination error, and at least 71 pass each of the image-quality cuts we checked. We did not check ESA's cut on brightness changes with scan angle, on goodness of fit, or on the number of visits.
- Simulated random orbits with the same signal-to-noise as the velocity binaries: the limit removes 17 ± 1% at 88-100 days, 26% of those turning one way and 9% of their mirror images. A second simulation with separate code gives 18 ± 1%, 27% and 9%, and 0.3 to 0.9% at 76-86 and 101-112 days. That is the lower end of "17-23%". The upper end is an extrapolation: 72% of all missing stars (1,441 to 1,448), out of about 4,450 expected orbits. The 100 tested stars were drawn from 1,265 with an orbit size over 8 times its error and no other OpenOrbit flag.

## Share of missing orbits
Three separate estimates for 88-100 days, with different comparison periods: 32 ± 1%, 31% and 30%; among binaries that OpenOrbit also has, 27%. OpenOrbit has no such limit but also finds fewer orbits at 90-96 days, so part of the loss is lower sensitivity. Smaller dips at 31-32, 46-48 and 176-190 days were not tested star by star.

The share may be too low. The velocity binaries, which it is measured against, dip at 88-100 days themselves: 7,896 against 8,560 to 8,920 from smooth curves through the neighbouring periods (8 to 11% fewer; 14% with one very local curve). Combined solutions (`AstroSpectroSB1`) fall from about 280 to 150 a day, and separate velocity orbits do not make up for it. If those stars dropped out because their position orbits were lost, 37 to 39% are missing.

91% of the 1,441 missing binaries have G between 10 and 13.5.

## Direction and size of the missing orbits
Binaries of 88-100 days with matching velocity and OpenOrbit periods, share turning anticlockwise (OpenOrbit's inclination):

| | Orbits | North | South |
|---|---|---|---|
| all | 3,881 | 49.6% | 50.3% |
| listed among ESA's main solutions, main or supplementary table | 2,440 | 56.4% | 41.5% |
| missing from both | 1,441 | 38.1% | 65.1% |
| missing from both, 76-86 and 101-112 days | 1,245 | 49.8% | 52.1% |

Errors of position that follow the scan angle can also reach Gaia's velocities (Holl et al. 2023), so a matching period alone could be one shared error. The size is a second check. `size_ratio` is the orbit size from positions (times sin i, divided by the parallax) over the size from the velocity amplitude. A real binary with a faint companion gives nearly 1, and light from the companion lowers it. It is given where the position size is over 8 times its error and the velocity amplitude is known to 20%.

| | Orbits | Median | Between 0.3 and 1.15 |
|---|---|---|---|
| missing | 1,305 | 0.94 | 89% |
| listed | 2,214 | 0.94 | 91% |
| missing, with another star's velocity amplitude | 1,305 | | 64% |

(These use the eccentricity of the velocity orbit. With OpenOrbit's eccentricity the shares are 87%, 90% and 64%.)

## Plans that failed, and slips
- Planned: DR3 orbits that DR4 does not confirm lean at more than 5 sigma in some period step. Found: 4.8. No claim is made about false orbits.
- Planned: DR3 orbits lost in DR4 follow the scan direction star by star (periods below 330 days, 5 sigma), and turn one way at 88-100 days (3 sigma). Found: 2.6 sigma (30 orbits) and 2.3 sigma (33 orbits). Both failed; the sign was as expected.
- Planned check of our strength against ESA's published `astro_scanangle_ampl3_over_error`: correlation above 0.8. Found 0.57. That column comes from a fit with 3 psi and 5 psi together, not from the 3 psi fit of the limit. For the joint fit our code gives a rank correlation of 0.98 and a median ratio of 1.02. The check was replaced after seeing only the listed stars, before the missing ones and their control group.
- Until 2026-12-26 our list of missing binaries had 1,448 stars. Seven of them have an orbit in ESA's supplementary table, which we had overlooked. They are taken out; no share moved by more than 0.4 points.
- `model_cuts.py` rounds the cut 158/sqrt(period) down by mistake. With the correct cut chi-square is 69 instead of 74, and no step moves by more than 0.7 points.
