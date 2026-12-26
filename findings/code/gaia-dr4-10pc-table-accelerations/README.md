# Files for gaia-dr4-10pc-table-accelerations

| File | What it is |
|---|---|
| `verify.py` | Recomputes the numbers in the entry from the five CSV files |
| `stars.csv` | The 13 single white dwarfs without `rv_spect`, and L 788-34. Row `acc` of `gaiadr4.nearest_stars_dynamics` (ESA archive), with `rv_astrom` from row `lin`. `accel_corr`: correlation of the two acceleration components. `zenodo_...`: the same columns in `GNSD_Individual_table.csv`, doi:10.5281/zenodo.25077138. `line_velocity`: Napiwotzki et al. 2020. `gaia_rvs`: `gaiadr4.all_source_rvs`, only where Gaia calls it valid |
| `other_no_velocity.csv` | The 18 other stars without `rv_spect` in the archive copy (8 single, 10 in binaries or triples), same columns |
| `control_stars.csv` | 140 single stars, neither white nor brown dwarfs, with `rv_spect` and an `rv_astrom_error` between 0 and 60 km/s. `across_sigma`: acceleration across the motion in units of its error, RA-Dec correlation included; 127 are below 3 |
| `velocities.csv` | 264 stars with `rv_spect` in the archive copy and a valid velocity from Gaia's spectrometer |
| `epoch_speeds.csv` | Output of `epoch_fit.py` for five white dwarfs: line-of-sight speed (km/s) and acceleration (mas/yr²) from the DR4 per-visit positions alone, without Hipparcos |
| `epoch_fit.py` | Fit to the per-CCD positions with the line-of-sight speed free. Needs `EPOCH_ASTROMETRY` from Gaia DataLink (ECSV). Usage: `python epoch_fit.py out.json file.ecsv` |
| `wolf489_halpha.py` | H-alpha velocity of Wolf 489 for several fit windows, line shapes and instruments. Needs four ESO spectra, named in the file |
| `make_figure.py` | Draws the figure |

## Method
- A star with proper motion mu, parallax p and line-of-sight speed v has a perspective acceleration of -2 mu p v / (4.7405 x 206,264,806) along its motion (mu in mas/yr, p in mas, v in km/s, result in mas/yr²). If a fit leaves v out, this term appears as an acceleration. The table lists the term it used, plus a small coordinate term that does not depend on v, as `persp_accel_ra` and `persp_accel_dec`; the formula in `verify.py` gives the listed values.
- `along` and `across` are the two parts of the listed acceleration, with their errors from the table. `verify.py` uses the correlation between the RA and Dec errors. The table's own `accel_tan_snr` differs a little from these values (Wolf 489: 12.8 here, 11.3 in the table).

## How independent the checks are
- **Wolf 489, CD-32 5613, LAWD 26, LAWD 96:** velocities from spectra, independent of Gaia's positions. Wolf 489 supplies 163 of the 208 in the chi-square, and its velocity is uncertain: the two published spectra give 204 ± 17 and 176 ± 10 km/s, and `wolf489_halpha.py` gives 156 to 236. After the redshift is taken off, what is left along the motion is +2.3 sigma for 183 km/s, +0.6 for 165 and +7.3 for 236.
- **LAWD 37, van Maanen 2:** the speeds of Lindegren & Dravins 2021 come from Hipparcos and earlier Gaia data. The table's fits for these two stars include the same Hipparcos positions (column `chi2_hip` is filled), so agreement is expected. From DR4 alone, LAWD 37's acceleration along the motion is 2.8 sigma (8.1 in the table) and van Maanen 2's 3.5.
- **HL 4:** Gaia positions only. Aannestad et al. 1993 (AJ 105, 1033) measured calcium-line velocities of 15 metal-line white dwarfs, and a text search in ADS finds HL 4 (0552-041) in that paper; we could not open it. Public ESO spectra show its calcium lines, but we have not measured them carefully. SIMBAD was offline, and most velocity catalogues at the VizieR mirror could not be reached on 26 December.

## L 788-34
- The two planets are from the abstract of Charpentier et al. 2026 (A&A 705, A243). We could not open the article itself. Its data table at VizieR (J/A+A/705/A243) lists 128 SPIRou velocities, all between -1.33 and -1.28 km/s.
- Reiners et al. 2018 (-1.789) and Lafarga et al. 2020 (-2.564 ± 0.110) both used CARMENES spectra.

## The two copies
They differ in velocity for six stars: L 788-34, LP 944-20, and the white dwarfs Wolf 489, CD-32 5613, LAWD 26 and LAWD 96, for which the Zenodo copy uses the line velocities of Napiwotzki et al. 2020 as published, without taking off the gravitational redshift (19 to 51 km/s in the table's own column).

The change is the authors' own correction. `GNSD_individual_stars_figures.zip` in the Zenodo record holds two sets of plots for exactly these six stars. The old ones (file dates 24 November 2026) are named `106_LP 944-20_bad_rv.pdf`, `139_L 788-34_bad_rv.pdf`, `188_LAWD 26_no_rv.pdf`, `195_LAWD 96_old_rv.pdf`, `199_Wolf 489_old_rv.pdf` and `209_CD-32 5613_old_rv.pdf`. The new ones (9 December) have no suffix. Page 4 of the two L 788-34 files shows the same two HARPS velocities, at -1485.46 and -1486.03 km/s in the old file and at -1.48546 and -1.48603 km/s in the new one (read off the plots).

On 26 December 2026 ESA's page of known DR4 issues listed one fault of this table (published 22 December): the Galactic coordinates and velocities of the `lin` rows are copies of those of the `acc` rows. It did not mention the line-of-sight velocities (`rv_spect`) or the listed accelerations of these stars.

## Not tested
EGGR 41, one of the 13, has a candidate planet in the paper (its Table A.8). We did not test it.
