# Files for gaia-dr4-asteroid-blue-red-magnitudes

| File | What it is |
|---|---|
| `row_offsets.csv` | The seven row numbers per band (0.001 mag). Subtract them from `bp_mag` and `rp_mag` |
| `drift_loss.csv` | Light lost by drift, for each telescope and brightness range (0.001 mag, positive = too faint), with the share of missing magnitudes |
| `scatter.csv` | Scatter of BP-G, RP-G and BP-RP inside one asteroid, before and after cleaning (0.001 mag), and the share of transits kept |
| `row_checks.csv` | The row numbers again for parts of the sample: brightness, bluest and reddest third, each telescope |
| `numbers.json` | Sample sizes, controls, the loss with flag 0, Metis and Lutetia |
| `g_rows.csv` | G alone against CCD row, reduced for distance and phase, from both programs (0.001 mag) |
| `g_pairs.csv` | G, preceding minus following telescope (0.001 mag), when the same asteroid is seen again 106 or 254 minutes later |
| `second_program.csv` | Loss by drift from the second program, with its own bins, and G alone by drift (0.001 mag) |
| `star_rows.csv` | The same row test on stars in Gaia DR4 epoch photometry (0.001 mag); the first four lines come from `star_rows.py` |
| `star_rows.py` | The row test on ordinary stars, with the names of the ESA files it needs |
| `raw_star_rows.csv` | Sums of partially calibrated star spectra against calibrated magnitudes, by CCD row (0.001 mag) |
| `random_asteroids.csv` | 13,361 transits of 271 asteroids drawn at random (fixed seed) from the 2,605 with median G below 17; 12,686 have both BP and RP |
| `sample.csv` | 5,370 transits of the 100 brightest asteroids used (median G below 13), with times and positions, to test the drift |
| `measure.py` | Makes the first five files from a table with the columns of `random_asteroids.csv` |
| `orbit_drift.py` | Computes the drift from Gaia's orbits; `gaia_state.csv` and `orbits.csv` are a test for it (every tenth transit of the sample) |
| `drift.py` | Computes the drift from the published positions alone |
| `make_figure.py` | Draws the figure |
| `full_table.sql` | Archive queries for the full table |

`python measure.py random_asteroids.csv` (numpy and pandas) runs in seconds and prints the same tables for the attached asteroids; a second argument, such as `new_`, writes them to files with that prefix. **The attached results come from the same script on the full table** (501,114 transits with BP and RP, 35,474 numbered asteroids, transits brighter than G 18.2), which is too large to attach. To rebuild it: `full_table.sql`, then `orbit_drift.py`, then `measure.py`. We read the columns from ESA's file server and have not run these exact queries.

The 271 random asteroids give the numbers of the entry for G below 17 within their larger errors; they hold no asteroids of G 17 to 18, so their last scatter group is not comparable. At +17 to +20 mas/s BP loses 0.83 +- 0.07 / 0.43 +- 0.09 mag (full table 0.87 / 0.47) and RP 1.53 +- 0.13 / 1.27 +- 0.13 (1.64 / 1.09); from CCD row 1 to 7 BP changes by 0.098 mag and RP by 0.092 (0.098 and 0.094). The very bright asteroids of `sample.csv` are not typical: with them the losses differ by up to about 40%.

## Definitions
- **Drift** is the speed of the asteroid across the scan, relative to the stars, in mas/s. With `position_angle_scan` = psi it is `-cos(psi) * v_east + sin(psi) * v_north`, so positive drift points to position angle psi minus 90 degrees. The column `drift` comes from the orbit. `orbit_drift.py` gives the same within 0.03 mas/s for 98% of its 537 test transits. `drift.py` needs no orbit, but works only where Gaia saw the asteroid again within 0.3 days: 4,220 of the 5,370 transits, 98% within 0.05 mas/s.
- **Telescope** and **CCD row** come from `transit_id`: telescope = `(transit_id >> 15) & 3` (0 = preceding, 1 = following), row = `(transit_id >> 12) & 7`.
- **Loss** is BP-G or RP-G of a transit, after subtracting the row numbers, minus the median of the same asteroid at drift below 3 mas/s (at least 4 such transits). The medians are quoted; errors come from redrawing whole asteroids. All losses are relative to G, so a loss in G itself does not show.
- **Brightness** of an asteroid is its median G. The entry quotes asteroids below G 17: 120,356 transits of 2,605 asteroids. The bins at +17 to +20 mas/s hold 1,073 and 1,076 transits.
- **Flag** is `spectrophotometric_outcome_transit`. 0 = used by ESA for the mean reflectance spectrum; 2 = left out because it moves faster than 10 mas/s across the scan. It says nothing about `bp_mag` and `rp_mag`. Of 110,686 transits above 10 mas/s, 85% carry a 2. Nearly all the others carry a 3, 4 or 5 (a calibrated spectrum is missing), so leaving out only the 2s is not enough: keep the 0s.
- **Row numbers** are measured on slow transits (below 3 mas/s, G below 17) with one free level per asteroid. Their zero is the mean of the seven rows, so they do not say which row is right. In `scatter.csv` each half of the asteroids is cleaned with numbers from the other half.

## Missing magnitudes
ESA does not publish BP and RP magnitudes fainter than 20.7 or with an uncertainty above 0.2 mag (documentation, section 12.3.5). The transits that lost most light are therefore the likeliest to be missing: the missing share rises with drift and towards faint asteroids. Medians of the rest are too small. In `drift_loss.csv`, `bp_missing` and `rp_missing` give the share of transits with G but without the band, and `..._if_missing_are_fainter` gives the median if every missing one were fainter than it (empty if half or more are missing). Cellino et al. (2026, Section 2) list more cuts, on G-BP, on G-RP and on relative flux errors above 1% when the flux error itself is large. Bright asteroids lack some magnitudes too: below G 15, about 2% of BP and 3% of RP.

- G below 17, +20 to +25 mas/s: 31% of RP and 16 to 21% of BP are missing. The end points of the curves are lower limits. RP goes from 2.53 / 2.23 to 2.87 / 2.83 mag if the missing ones are fainter.
- G 17 to 18, +17 to +20 mas/s: 29% / 24% of RP are missing, against 5% at drift below 3. RP goes from 1.36 / 0.96 to 1.67 / 1.25, about the same as for brighter asteroids. The table stops at transits of G 18.2; without that limit even more are missing.
- G below 17, +17 to +20 mas/s: 4 to 9% are missing, and the effect is small (RP 1.64 / 1.09 to 1.70 / 1.17).

## Checks
- Shuffling the CCD rows among the slow transits of each asteroid leaves at most 1.3 of the 98 (BP) and 94 (RP) thousandths of a magnitude.
- Inside one asteroid, transits at +14 to +25 mas/s are typically 0.44 (BP) and 0.77 (RP) mag too faint against those below 5. With the drift shuffled: 0.002 and 0.003.
- A second program, written without sight of the first results and starting from the archive (143,861 transits, G below 17, drift from Gaia's own orbits, clipped means in place of medians), gives 0.81 / 0.48 mag in BP and 1.48 / 1.10 in RP at +16 to +20 mas/s (preceding / following), and 0.101 (BP) and 0.097 (RP) from row 1 to row 7.
- A third program, written on 2026-12-26 from the same ESA columns with its own orbit calculation and a least-squares fit for the rows (500,303 transits), gives 0.870 / 0.467 mag in BP and 1.639 / 1.092 in RP at +17 to +20 mas/s, and 0.100 +- 0.001 (BP) and 0.096 +- 0.001 (RP) from row 1 to row 7. Its row numbers do not change between the first and the second half of the mission by more than 0.002 mag.
- Speed along the scan does not matter when the drift is small: medians within 0.007 mag wherever there are more than 900 transits.
- G by drift: at 20 to 25 mas/s the preceding telescope reads 0.06 to 0.08 mag fainter than the following one, in both orders of the pairs, so the time order is not the cause. The second program finds G itself up to 0.07 mag too faint there. This is a loss on top of those in `drift_loss.csv`.
- Stars: 3,445 ordinary stars (210,017 transits, G 13 to 17) with BP-RP between 0.8 and 1.1, the colours of most asteroids, from six files of DR4 epoch photometry (`star_rows.py`, added on 2026-12-26). Their seven rows agree within 0.004 mag in each telescope and band. With the row numbers of the asteroids added to these stars, the same program finds them again within 0.002 mag. Also 5,063 hot subdwarf candidates (Culpan et al. 2022) and about 640 white dwarfs (Gentile Fusillo et al. 2021) with BP-RP between 0.5 and 1.4: rows within 0.01 mag.

## What may cause the row offset
Mahlke et al. (2026, arXiv:2612.11155), citing section 5.3.4 of the DR4 documentation, report that the asteroid epoch spectra are not corrected for time, telescope and CCD row, and they fit one factor per row. A missing row correction is the obvious candidate for our offset too. One test points that way: in 56 white dwarfs, sums of the partially calibrated spectra follow CCD row almost as the asteroid magnitudes do (correlation over the seven rows 0.98 in RP, 0.80 in BP). But those sums also change with time by up to 0.2 mag and differ between the telescopes, while the asteroid magnitudes stay steady to about 0.005 mag. So the magnitudes are not simply uncorrected sums, and the cause is not shown.

## Two examples
Cellino et al. (2026) fitted no BP and RP phase slopes for (9) Metis and (21) Lutetia. They give large numbers of outliers (Table 4) and substantial variegation in BP and RP (Section 6) as reasons, and link outliers of Lutetia in G to real differences on its surface. In our numbers drift explains most of the scatter of BP-RP: 0.353 mag over all 66 transits of Metis, 0.043 over the 21 with flag 0 and 0.011 over the 9 with drift below 5 mas/s; for Lutetia 0.257 (65), 0.036 (20) and 0.008 (8). We did not fit new slopes.

## Correcting instead of leaving out
We also tried to add the lost light back with a table of drift, telescope and row. On asteroids not used for the table it lowered the scatter of BP-G by about half, but that of BP-RP by only a fifth. Leaving out the fast transits works far better.
