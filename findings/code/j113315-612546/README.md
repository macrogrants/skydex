# J113315.3-612546: what each file is

| file | content |
|---|---|
| `measure.py` | rebuilds the quoted numbers from the tables here (about a minute); writes `numbers.json` |
| `water_check.py` | the water bands measured with another expected light |
| `decam_check.py` | a second, separately written measurement of the 2013 image |
| `shape_fit.py` | compares a gas disc with a star plus a cooler body over 0.44 to 4.9 µm; brightness in Suns if it is a disc |
| `rvs_check.py`, `gaia_rvs.csv` | Gaia DR4 high-resolution mean spectrum (847 to 870 nm, vacuum) and a search for the calcium triplet in it |
| `make_figure.py` | the figure |
| `decam_2013-02-20_i.csv`, `decam_2014-05-09_i.csv` | pixels around the star, 0.26 arcsec each, from the two DECam i images |
| `decam_2013_stars.csv` | stars fitted in the 2013 image: place in pixels, i magnitude in 2016 (used for the brightness scale) |
| `decam_catalogue.csv` | the star in NOIRLab Source Catalog DR2 |
| `neowise_exposures.csv` | single NEOWISE exposures, 3.4 µm (`w1`) and 4.6 µm (`w2`) |
| `gaia_epochs.csv` | Gaia DR4 G, BP, RP on every visit |
| `gaia_spectra.csv` | Gaia DR4 mean low-resolution spectra of the star and of the M dwarf Gaia DR4 5334225312956791168 |
| `spherex_frames.csv` | SPHEREx brightness per image; `src` 0 is the star, the others are field stars |
| `spherex_binned.csv` | binned SPHEREx spectrum used in `shape_fit.py` (an earlier reduction) |
| `spherex_second_reduction.csv` | water bands from a separate reduction by a second agent: light in the band over the light expected without it (`w14`, `w19`); `src` 0 is the star |
| `comparison_stars.csv` | water bands of three published FU Orionis stars and of this star, each pair measured with the same code (first or second reduction); empty = not measurable or not recorded |
| `spherex_photometry.py` | how `spherex_frames.csv` was measured (needs the raw images) |
| `other_measurements.csv` | single values taken from catalogues |

**Water bands, all reductions (percent of light missing at 1.4 / 1.9 µm):** 8.1 ± 2.5 / 7.7 ± 1.5 (`measure.py`), 9.9 ± 2.5 / 9.5 ± 1.2 (second reduction), 8.8 ± 3.2 / 7.7 ± 1.3 (first reduction, not attached). The rule for a detection (deeper than 5 percent and than 4 times the scatter of field stars) was written down before the first extraction. The expected light was first drawn as a straight line, then as a power law after the spectra had been seen; the change makes the bands shallower.

**Another way of drawing the expected light** (`water_check.py`: one smooth curve through 1.0 to 2.4 µm, of second to fourth order, both bands fitted at once) gives 10.1 to 10.2 (± 1.3) percent at 1.4 µm and 8.3 to 8.5 (± 1.0 to 2.0) percent at 1.9 µm. The curve suits ordinary stars less well: the median field star then shows dips of 0 to 4 percent and the deepest 9.2 and 6.5 percent. None of the 28 is as deep as this star in both bands together.

**Field stars:** no field star has a dip deeper than 3.4 percent in either reduction, but light above the expected level reaches 7.1 percent (`measure.py`) and 8.4 percent (second reduction; 9 of 64 stars are more than 5 percent high at 1.9 µm). The two field stars closest to this star in colour show dips of at most 2.2 percent.

**Published FU Orionis stars with our code** (`comparison_stars.csv`): FUOr-Aur 0544+3330 (Hillenbrand et al. 2025, arXiv:2505.11440) 25 ± 6 percent and Gaia17bpi (Hillenbrand et al. 2018, arXiv:1812.06640) 25 ± 6 percent, both at 1.4 µm in the first reduction, with only three images inside the band; Parsamian 21 (a probable FU Orionis star, Kóspál et al. 2008, arXiv:0710.1431) 14 ± 2 percent at 1.4 µm and 12 ± 2 percent at 1.9 µm in the second. PTF14jg and V1057 Cyg were tried and gave no usable measurement.

**Rise inside one NEOWISE visit:** brightening from 22 to 27 January 2014 of 0.030 ± 0.006 magnitudes a day at 3.4 µm and 0.017 ± 0.005 at 4.6 µm. None of the 21 later visits has a slope above three times its error at 3.4 µm. One does at 4.6 µm: January 2019, a fade of 0.014 ± 0.003 a day. It rests on a single exposure five days after the others (without it the slope is -0.002 ± 0.011), and 3.4 µm shows nothing (0.001 ± 0.004).

**Gaia's high-resolution spectrum** (signal-to-noise 3.7 per pixel): the calcium triplet pattern gives 6.2 sigma of absorption near +130 km/s and 4.9 sigma of emission near -170 km/s, but about 1 percent of random line patterns do as well in each case. We claim no line from it.

**A cool giant beside a slow nova** is excluded separately: in 2008 the place was over 50 times fainter at 4.5 µm than now, too faint for a giant that gives the present infrared light.

**Dust clearing from a steady star:** the light at 4.5 µm rose by 4.9 magnitudes (13.93 in 2008, 9.04 in July 2014). Dust dims 4.5 µm by 0.035 (Cardelli et al. 1989) to 0.048 (Indebetouw et al. 2005) of what it dims visible light, so 100 to 140 magnitudes in visible light would have had to go.

**Earlier work with the same method:** Karambelkar et al. 2026 (arXiv:2602.07129) classified NEOWISE outbursts as FU Orionis stars by the water bands in SPHEREx spectra. Their eight objects do not include this star.

**Earlier listing of the star:** VarWISE J113315.34-612546.9 (Paz et al. 2026, arXiv:2605.19059; IRSA, DOI 10.26131/IRSA656), class "cv", in both the pure and the extended catalogue.

**Brightening in 2025-26:** percent a year, from a straight line in the logarithm of the light over 412 days.

**Left out:** ATLAS difference images show orange light rising in 2025-26, in the same direction as SPHEREx. No comparison position has been measured, so we do not use it.

**DECam image of 2013-02-20:** NOIRLab file tu1956286, 100 s, i. A joint fit of all stars in the cut-out gives i 21.48 for the light at the place (`measure.py`); a second fit and an aperture sum give 21.37 and 21.27 (`decam_check.py`). We quote 21.4 ± 0.2. Of the places without a listed star, 1 to 3 percent hold as much light, so the speck can be a star that has nothing to do with this one. Adding three times the scatter of those places to the speck gives a rise of at least 6.3 magnitudes in the first fit and 6.1 in the second. A trial of the second fit with another star list gave 6.0; we quote that lowest value.
