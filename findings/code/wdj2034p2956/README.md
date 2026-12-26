# WDJ2034+2956 in public Keck spectra

| File | What it is |
| --- | --- |
| `j2034_blue_<night>.csv` | The 54 blue exposures (6, 35 and 13), one row per detector row, 3800 to 5520 angstrom: wavelength in vacuum, flux and error of every exposure in counts (no flux calibration) |
| `j2034_red_average.csv` | Average red spectrum of 2021-07-05 (6 exposures) and 2022-09-24 (11), 5800 to 7560 angstrom in 5 angstrom steps |
| `frames.csv` | Every exposure: Keck archive file, middle of the exposure (MJD, barycentric, TDB), exposure time, phase of the light cycle (0 = brightest) |
| `carbon_lines.csv` | 115 neutral carbon lines: vacuum wavelength and strength from the NIST Atomic Spectra Database, scaled to 13,500 K, strongest = 1; effective quantum numbers of both states |
| `carbon_levels.csv` | 189 neutral carbon lines, 3850 to 9300 angstrom, with the energy levels of both states, same source |
| `lines_other_elements.csv` | Lines of 29 other atoms and ions, 3850 to 5650 angstrom, above 1 per cent of the strongest (1 = neutral, 2 = once ionised), same source; size = n^4/Z^2 of both states |
| `hydrogen_in_field.csv` | Absorption of hydrogen at 15,000 K for 67 fields from 0.9 to 14.4 million gauss in 5 angstrom steps, from our own calculation of the atom in a field; light polarised along the field (pi) and across it (sigma) |
| `check_lines.py` | Change of the lines with the cycle, period from the lines alone, blank windows, the three parts of the split carbon lines |
| `check_shift.py` | Search for a shift of the lines by a companion, also with a shift put in |
| `check_elements.py` | First carbon test: field, 29 other elements in place of carbon, and 400 lists of moved carbon lines |
| `second_carbon_test.py` | Second carbon test, written separately: own hydrogen atom, line places worked out from the energy levels, field of the changing part of the spectrum, and the red spectra |
| `third_carbon_test.py` | Third carbon test: places of the lines only, without the parts of the spectrum near hydrogen lines, 3,000 lists of moved lines, blue and red separately |
| `make_figure.py` | The figure |

Phase 0 is MJD 59600.00186 (barycentric, TDB), a time of maximum light from Gaia DR4 and ZTF, good to about 0.015 of a cycle; the period is
428.57397 s. The depth of a line is measured against a straight line through the light on both sides of it.

How the spectra were made: raw LRIS frames from the Keck Observatory Archive, overscan removed, star traced and extracted with
profile weights, sky taken from both sides, no flat field. Wavelengths come from one arc lamp exposure per night. For 2022-06-03 (another
grism) they were corrected by up to 6 angstrom with one standard star. The dips agree between the nights to between 1 and 5 angstrom.

Shifts by a companion: `check_shift.py` finds none (95 per cent of random orders below about 23 km/s; 100 km/s put in comes back as about 84). A
separate program that follows three wavelength ranges one by one gave up to 38 +- 21 km/s, hence the limit of about 50 km/s in the entry.

Carbon: the blue part of the 5054 line falls on the red part of the 4933 line, so the dip near 4980 belongs to both. The middle part of
the 4933 line is not clearly seen. The tests are rough: no model atmosphere was computed. In the third test the blue
spectra favour carbon, but the red ones do not confirm it, and there its lines are only 0.2 to 0.35 times as strong as the blue predicts, so carbon is not settled. Helium (tried only in the second test's model, with 13
strong lines typed in by hand; not attached) explains no more than randomly moved carbon lists do.

Hydrogen patchy, or one field seen from changing angles? One of our fits (off-centre dipole, both halves of the cycle) found both equally good; another
found that a changing angle alone explains little. Neither is attached.
