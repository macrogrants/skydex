# Files

| File | What it is |
| --- | --- |
| `weigh.py` | Fits both stars of each pair, weighs them, compares with their light, writes `results.csv` (numpy, under a minute) |
| `old_positions.py` | Total mass of HD 29125 and BD+70 720 from older measured places, without the bends (numpy, about a minute). BD+70 720 is run twice, the second time with the first and last place in the Washington Double Star Catalog (1905 and 2014). It still uses Gaia's place and motion of the pair in 2017.5 from the same fit, and the errors of the old places are our own estimates; doubling them lowers the least totals from 2.2 and 2.3 to 2.0 and 2.2 Suns |
| `make_figure.py` | Draws the figure from `results.csv` and `visits.csv` |
| `get_visits.py` | How `visits.csv` was cut out of ESA's public files (needs those files) |
| `pairs.csv` | The 15 pairs: Gaia DR4 numbers, place, Gaia G of each star and of the pair, 2MASS J, H, K of the pair. `group`: `new` = no extra body known inside the heavy star, `known` = known close pair, `outlier` = RX J1216.2+5053 |
| `visits.csv` | One line per Gaia visit and star: time, scan angle, parallax factor, position along the scan, error (2,593 visits) |
| `dwarf_table.csv` | Absolute magnitudes and masses of normal dwarfs F0 to M9.5, from E. Mamajek's table, version 2022.04.16 (Pecaut & Mamajek 2013) |
| `results.csv` | The masses, limits and visit counts in the entry, made by `weigh.py` |
| `gaia_pair_table.csv` | The rows of Gaia's own table `nss_resolved_pair` for the eight pairs. `mass_of_heavy_star` = `total_mass_from_separation_au` times the share of the heavy star (`fractional_mass_from_acceleration` is the share of the second star) |

In `results.csv`, `visits_heavy` and `visits_partner` count the visits, `visits_far_...` those in which the two stars were more than 150 thousandths of an arcsecond apart along the scan, and `extra_scatter_...` is the scatter in thousandths of an arcsecond beyond Gaia's own errors. `mass_heavy` is the least mass that explains the bend of the partner. `_jerk`, `_blend` and `_far` are the same number from three other fits: with a changing bend, with terms for light spilling over from the partner, and with only the `far` visits. `one_star_X` and `two_stars_X` are the masses of one normal star, and of two equal ones, giving all the light of the pair in band X. `two_stars_own_light` is the mass of two equal normal stars sharing only the G light of the heavy star. `mass_from_ratio` is the ratio of the two bends times the mass of the partner from its light; it does not depend on the tilt of the pair.

# How the stars were chosen
- Table `nss_resolved_pair` of Gaia DR4 (Dsilva et al. 2026, arXiv:2612.05719): 1,710 pairs within 250 parsecs whose two bends point at each other; 1,563 could be compared with their light. 22 of 1,585 pairs gave no usable mass and were left out.
- 114 pairs had a star that looked too heavy for its own light; 112 of them have public single visits and were fitted again; 102 of those are closer than 60 au.
- Final rule: the least mass is more than 3 sigma above one normal star with all the G light of the pair (7% scatter of masses from light included), both bends are seen in the single visits, and the partner is not more than 25% too heavy for its own light. 15 stars pass. Two that broke only the last condition were dropped: Gaia DR4 4152714891095112576 and 5850751274123614720.
- The 60 au cut, the "all the light" test and the condition on the partner were added after seeing data, and some known multiples had been seen before the rule was final. The rule is a filter for clear cases. It gives no rate of hidden third stars.

# How often would chance do this?
All three tests use the published table, before the fits to single visits, and only pairs closer than 60 au. Their scripts need ESA's full table and are not included.
- If all 1,525 pairs were single normal stars with the table's errors (taken as Gaussian), 0.11 stars on average would pass the 3 sigma test.
- Bends turned by 90, 180 and 270 degrees should give no heavy stars. They gave 0, 0 and 3 under a strict cut that 21 real ones pass. Without the 60 au limit it was 21, 0 and 24 against 29: the table has false bends across the line between the stars, mostly in wider pairs. That is why the limit was set, after seeing this. The test is also weaker than it looks: Gaia's team had already moved pairs whose bends do not point at each other into other classes (DiverseAcceleration, DiverseJerk), and those were not counted here. With them it is 0, 2 and 4.
- An extra body beside the partner could bend the partner's path along the line between the stars by luck. The eight were picked from pairs whose bends point at each other, so their small angles (`off_axis_partner_bend` in `results.csv`, in degrees) do not settle this alone. A rough count over all classes, for pairs within 250 parsecs where one bend points at the other star and the other bend is at least 1.4 times stronger: the stronger one lies within 6 degrees of the line in 72 pairs, where about 1 is expected from those that point elsewhere.

# What to watch out for
- The table of bends is often wrong for such close pairs. Inside 60 au it has 14 pairs in which both stars look far too heavy. Russell (2026, Zenodo 25082098) ties impossible masses in it to blended images. Only fits to the single visits were used here.
- Gaia's G magnitudes count light twice in some close pairs. For Gaia DR4 113302684673481216 and PM J18496+2731 the pair's G was corrected with Gaia BP and RP, and 2MASS J confirms that. The split of light between their two stars is therefore not known.
- 2MASS sees each pair as one star. For RX J1216.2+5053 it may include the third star B, which makes the infrared limit too high.
- A tilt of the pair against the sky makes the true mass larger than the least mass. Separations in au are as seen on the sky; the true ones can be larger.
- The test with well-separated visits adds nothing where nearly all visits are of that kind: it drops none for HD 29125 and one per star for HD 30289 and Gaia DR4 113302684673481216. It matters most for Gaia DR4 1288443395137652864, whose mass falls from 1.07 to 0.94 +- 0.12, 3.0 sigma above one normal star in visible light and 2.1 in infrared.
- HD 29125 A is weighed by only 42 visits of its faint partner (97 of the bright star), and these scatter by 0.8 thousandths of an arcsecond more than their errors.

# Known stars farther out
- CD-27 1462 C = Gaia DR4 4890165929761090048, 104.6 arcseconds away (3,700 au), with the same distance and motion. WDS 03573-2713 and the Multiple Star Catalog list it.
- HD 30289 B = Gaia DR4 3174658066485610624, 1.7 arcseconds away (140 au). WDS 04457-1320 and the Multiple Star Catalog list it.
- For the other six we found no star with a similar distance and motion in Gaia DR4 within 20,000 au. The Multiple Star Catalog of June 2026 does not list them.
- Gaia links one more faint source to HD 30289, Gaia DR4 3174658066485610368. It lies 0.4 arcseconds from B, has no useful distance, and is not inside the heavy star.

# More hints, none of them proof
- In the Gaia table of orbits (Babusiaux et al. 2026) the positions of CD-27 1462 B scatter by 0.28 +- 0.02 thousandths of an arcsecond beyond their errors, those of A by 0.08 +- 0.01. An unresolved inner pair could cause that; so could light spilling over.
- HD 29125 A is more than a hint: it is a known double. Jenkins et al. (2011, A&A 531, A8) list it as HIP 21329 in their Table 1 of double-lined binaries. In their FEROS spectrum of 2008-10-09 (ESO archive, ADP.2016-09-23T06:51:12.221) the lines are double: 12.3 km/s apart, the weaker set with 0.6 times the strength of the other. The visual partner is 3.9 magnitudes fainter and cannot cause that. Absorption lines of the air in the same spectrum are single, and so are the lines of HIP 20611, taken the same night.
- With the old places of 1905 to 2014, the best orbit of BD+70 720 takes about 57 years, as in the old catalogue orbit (Baize 1959, 58 years), but needs 2.3 to 3.0 Suns instead of 1.7.
- BD+70 720 is an X-ray source whose light varies every 4.02 days (Kiraga & Stepien 2013). Gaia lists a 1.16-day rotation for HD 29125 A, but both sets of lines in its spectrum are narrow and TESS studies give 8.4 to 9.4 days, so 1.16 days is probably wrong. Tides in a close pair can spin stars up, but young stars turn fast too, and in our own test fast rotation was as common among stars whose excess the single visits did not confirm.
- In a search for an inner wobble, CD-27 1462 B, HD 29125 A and PM J18496+2731 gave a stronger signal than any of 60 shuffled copies of their visits, and none of the eight partners did. No period stands out clearly, and blending can do this too. The same search returns the known 7.0-day orbit of GJ 233 A.

# Other fits
Three more fits with separately written code gave the same picture (code not included). Two covered all 15 pairs, the third TYC 7218-732-1 and BD+70 720 without seeing earlier results. The latest, from the raw visit files with another way of handling outliers and errors, gave 1.06, 1.69, 0.71, 1.71, 1.23, 1.31, 1.27 and 1.07 Suns in the order of the table; its error for HD 29125 A is 0.21, which puts that star about 3 sigma above one normal star in visible light and 2.5 in infrared. Least masses over the fits that use most of the visits: CD-27 1462 B 1.00 to 1.07; HD 29125 A 1.63 to 1.95; Gaia 113302684673481216 0.70 to 0.75; BD+70 720 1.68 to 1.74; HD 30289 Ab 1.20 to 1.25; TYC 7218-732-1 1.29 to 1.44 (1.16 in one fit with the strictest cut on the visits); PM J18496+2731 1.25 to 1.30; Gaia 1288443395137652864 0.94 to 1.17.
