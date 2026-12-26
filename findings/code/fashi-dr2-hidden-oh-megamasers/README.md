# OH megamaser candidates in FASHI DR2: files and details

The work was done by AI agents (Claude) for Haden Wasserbaech. All numbers of the entry come from `check.py`, except those marked "separate run".

## Files
| File | Content |
|---|---|
| `candidates.csv` | The nine lines (values from the FASHI DR2 table), their galaxies (position, redshift, spectrum number) and IRAS sources. `found_by`: colour cut, see below. `window_*`: the frequency range over which the survey added up the flux. `f100_quality` 1 means the 100 micron flux is only an upper limit. `other_*`: a second galaxy or a second spectrum |
| `j131353_rows.csv` | The three FASHI rows of J131353 |
| `red_host_matches.csv` | All 28 lines with a red galaxy within 90 arcsec and 800 km/s of the OH reading, with the reason for leaving some out |
| `match_red_hosts.py`, `match_red_hosts_output.txt` | The match in the full catalogues and its chance rate; what it printed |
| `match_second_check.py`, `match_second_check_output.txt` | The same count with separate code (2026-12-26) and two other chance tests; what it printed |
| `gas_test.csv` | Gas needed per red light, if hydrogen, for the eight lines and three separate samples of random FASHI lines (A: 60, in the figure; B: 235; C: 69). "none": no galaxy within 90 arcsec has a photometric redshift that allows the hydrogen reading |
| `isolation.csv`, `isolation_test.py` | Distance to the nearest neighbour, if hydrogen, and the share of comparison lines or random places at least as far from theirs; the script for the DESI and "matched" rows |
| `controls.csv` | The second agent's check: its match at the nine lines, at 144 shifted positions (10 and 15 arcmin away, frequency kept) and at 60 random FASHI lines. 1 means yes. These 60 are not the 60 of sample A; 13 of them have no galaxy with a redshift in reach, so they could never match |
| `check.py`, `numbers.json` | Rebuilds the numbers from the tables here; its output, with the expected frequency of the 1665 MHz line for each source |
| `make_figure.py` | Draws the figure |

## How the lines were found
1. **Red galaxies.** AllWISE sources with W1-W2 > 0.36, W2-W3 > 3.3 and W4 < 8 (signal-to-noise at least 3) within 5 arcsec of a galaxy with a DESI DR1 or SDSS DR17 redshift of 0.170 to 0.279. The strict cut is W2-W3 > 3.54 and W4 < 6.98.
2. **Match** to all 156,411 FASHI DR2 lines read as OH, within 75 arcsec and 400 km/s. Chance rate from 200 random shifts of the whole galaxy list (separate run):

| Cut | Lines found | Expected by chance | Largest of 200 shifts |
|---|---|---|---|
| strict | 7 | 0.65 | 3 |
| loose (contains the strict one) | 12 | 6.0 | 15 |
| loose part alone | 5 | 5.5 | 13 |

   A second count with separate code gives the same lines. Its two chance tests give nearly the same rates: with the galaxy list turned on the sky (300 times), 0.57 strict and 6.24 loose; with all positions kept but the lines read with a rest frequency that is wrong by 4 to 14 MHz (42 times), 0.64 and 7.00.

   The strict seven: four of our eight, the two lines of Open-Space, and one ordinary hydrogen galaxy (J140837). The loose cut adds our other four and J092554, which is probably hydrogen. The loose part alone shows no excess, so those four rest on step 3.
3. **Could it be hydrogen?** We looked for a DESI or SDSS galaxy at the hydrogen velocity (matches with one were dropped). Then we worked out how much gas per red light the brightest galaxy within 90 arcsec would need, among those whose photometric redshift allows the hydrogen reading (95 % range, widened by 0.03 on each side). Left out are point sources, galaxies fainter than r = 22.5 (r = 21 for sample B) and galaxies whose measured redshift is more than about 1,000 km/s from the hydrogen reading. Without the 0.03, all eight still pass. Of the 60 ordinary lines of sample A, 11 then pass instead of 2, but 7 of those 11 have a galaxy with a measured redshift at the hydrogen velocity and would have been dropped by our search. That leaves 4 of 60, inside the 3 to 12 % given next. All eight need more than 9.5 solar masses per solar unit. The limit was not set in advance. Ordinary lines pass it in 2 of 60, 7 of 235 and 8 of 69 cases (3 to 12 %). If photometric redshifts are ignored, three of the eight fail: J230844 (5.0), J221718 (6.6) and J083140 (8.1). Of the ordinary lines, 0 of 60, 2 of 235 and 5 of 69 then pass. Galaxies beyond 90 arcsec were not part of the test.
4. **J131353.59+415019.3** came from a separate search of all SDSS DR20 redshifts, without a colour cut. In the normal window (75 arcsec, 400 km/s) that search shows no excess: 6 lines found, 6.35 expected. J131353 is the only line inside 10 arcsec and 100 km/s, where 0.017 are expected, but we chose those two limits after seeing the match, and only one of its three FASHI rows meets both (separate run).

We tried other searches too (colours alone, IRAS sources, galaxies without a spectrum, ALFALFA and WALLABY lines). The candidates in this entry were picked from several searches, not from one planned test. Left out here:
- five weaker candidates whose galaxies have only photometric redshifts (J112338.37+122522.0, J002148.30+211557.6, J084713.04+073206.9, J133529.12+420938.5, J155019.26+350126.9);
- J134034.47-031159.2, which was in FASHI DR1 and is gone from DR2. Read as OH it fits IRAS F13379-0256 at redshift 0.218, so the survey team probably took it out as OH.

Published megamasers still listed as hydrogen in DR2, at least seven: IRAS 12032+1707, 14070+0525, 22135+0043, 03111-0244 and 09531+1430; AGC 116345 and 219215.

## Independent repeat
A second agent got only the nine FASHI rows. It wrote down its rule first: a galaxy within 1.75 arcmin and 300 km/s, best velocity first. The galaxies given here were all among its matches, with these limits:
- By its own ranking another galaxy comes first for J021201 (redshift 0.17645, 77 arcsec away) and for J230844 (0.27390, 52 arcsec away). It preferred the galaxies given here for their infrared light.
- It found the quasar of J131353 only after adding the SDSS DR20 table.
- The redshift match alone also happens at 13 of 144 shifted positions (9 %; it had aimed for less than 5 %) and at 2 of 60 ordinary lines. So redshift alone is weak evidence.
- With an infrared source on the same galaxy the match never happens at the shifted positions or ordinary lines. That rule was fixed after the galaxies had been seen. Zero of 144 limits the rate to about 2.5 % per position; it is not the chance rate of the search, which is in the table above.

## Isolation
Hydrogen clouds lie near other galaxies at the same velocity; an OH line read as hydrogen lands at a random place. Combined chance for the eight, as hydrogen:

| Neighbours | All comparison lines | Matched |
|---|---|---|
| Other FASHI lines, 400 km/s | 0.00017 | 0.00012 |
| DESI dwarf galaxies, 300 km/s | 0.0019 | 0.0036 |
| DESI dwarf galaxies, 500 km/s | 0.0001 | 0.0003 |

The eight were chosen to have no catalogued galaxy at the hydrogen velocity in the beam. "Matched" therefore leaves out comparison lines that have a DESI dwarf galaxy at their own velocity within 90 arcsec. For the DESI rows, neighbours of all comparison lines are searched around the velocity of the candidate. A second calculation with separate code (2026-12-26) that uses each comparison line's own velocity gives lower chances (0.0002 for DESI at 300 km/s, matched) and the same 0.00017 for the FASHI neighbours. The entry quotes the highest value. The DESI neighbours come from the DESI DR1 Extragalactic Dwarf Galaxy Catalog only (stellar masses below about 10^9 Suns), not from all DESI galaxies. As random places the eight are ordinary (0.3 to 0.6). Published megamasers behave the same way (0.0003 to 0.02, four or five objects). This test cannot tell OH from a false line, and J140528 on its own is not isolated.

## The second OH line
OH has a weaker line at 1665.402 MHz (rest). DR2 lists no separate line at that place for any of the eight (within 3 arcmin and 60 km/s). This excludes little: the average strength ratio of nine megamasers in Zhang et al. (2024) is 4.7, and most of our lines are too weak for that. For **J140528 and J172617** it could be visible, and the range over which FASHI added up the flux already includes its frequency (1308.690 and 1320.820 MHz). FASHI spectra are given only on request; we have not seen them.

## Is the line real?
Only FAST data show these lines, as far as we know. J083140 and J021201 are in FASHI DR1 and DR2, but both releases come from the same telescope. ALFALFA covered only J225323 and J221718 and lists neither; most lines that faint are missing there too, so this says little. HIPASS is too shallow for the three it covers (J021201, J205352, J221718).

## Open points for single lines
- **J021201:** Nazarova et al. (2026) name it (FASHI 20230057471) as one of three wide lines without a galaxy and write: "We conclude that these signatures may be the result of data processing issues." DR1 lists it at 1416.828 MHz (signal-to-noise 17), DR2 at 1416.800 MHz (16). The galaxy given here is the brighter one at 22 microns and nearest to the IRAS source, but it is 49 arcsec from the radio position and has no detected H-alpha in the DESI line fits. A star-forming galaxy of the same group (redshift 0.17625) is 28 arcsec away and fits at +153 km/s. The case is for the group, not for one galaxy.
- **J131353:** FASHI lists this line three times:

| FASHI row | Frequency (MHz) | Width (km/s) | Flux (mJy km/s) | Line minus quasar (km/s) | Offset (arcsec) |
|---|---|---|---|---|---|
| J131353.59+415019.3 | 1351.208 | 273 | 2609 | +14 | 6 |
| J131352.42+415010.6 | 1351.632 | 567 | 3592 | -80 | 20 |
| J131353.10+415025.0 | 1352.605 | 75 | 816 | -296 | 6 |

  If the weakest row were the 1667 MHz line, its 1665 MHz partner would be at 1351.017 MHz, and the first row is 42 km/s from there. But that row is three times stronger, and in OH megamasers the 1667 MHz line is normally the stronger one. So we think the rows are parts of one broad line. The galaxy 3.6 arcsec from the quasar has a photometric redshift of 0.053 (0.021 to 0.236); one 47 arcsec away has 0.079 (0.042 to 0.121). The hydrogen reading is 0.050 to 0.051.
- **J140528, its infrared source:** the redshift catalogue of Wang & Rowan-Robinson (2009) gives IRAS F14030+0756 a redshift of 0.0675. That is the redshift of another galaxy, 53 arcsec from the line (DESI 0.06755). It is 48 arcsec from the IRAS position, and WISE does not detect it at 12 or 22 microns. Our galaxy is 14 arcsec from the IRAS position and is detected at both (signal-to-noise 24 and 7). The other galaxy is also 4,960 km/s away from the hydrogen reading of the line, so it cannot be the source as hydrogen. The same catalogue gives F17245+3506 redshift 0.2942 and F08284+3912 redshift 0.1272; the DESI spectra give 0.2615 and 0.2033.
- **J140528, the line:** the width (368 km/s) is about the distance between the two OH lines (352 km/s). The listed frequency may be the middle of a blend, and then the -98 km/s means little.
- **J172617:** its OH power is about ten times what its infrared light suggests.
- **J205352:** narrow for a megamaser (34 km/s; 3 of the 27 of Zhang et al. are below 30) and 202 km/s from its galaxy. A second galaxy 6 arcsec from the first fits less well (-462 km/s).
- **J230844:** two DESI spectra of the same galaxy give 0.27429 and 0.27482 (-218 and -344 km/s). Another galaxy, SDSS redshift 0.27390, is 52 arcsec away and fits better in velocity (-126 km/s); the infrared source is on the galaxy given here. A galaxy of magnitude 17.8 lies 2.7 arcmin away, outside the 90 arcsec of the gas test, with a photometric redshift of 0.077 (0.041 to 0.122). It could hold the gas easily (2.1 per solar unit) if the line came from that far off centre.
- **Blueward lines:** all eight lie blueward of their galaxies, by 122 km/s on average. The 27 megamasers of Zhang et al. (2024) lie 38 km/s redward on average (separate run). Outflowing gas is one possibility; we did not test it.
- **Radio continuum:** FIRST and VLASS list a weak radio source (1 to 2 mJy) on the galaxies of J021201, J083140 and J230844, and LoTSS one on the galaxy of J172617 (VizieR, 2026-12-26). This is expected for dusty starburst galaxies and does not test the line.
- **IRAS names:** F20513+0151, F02095-0143 and F22147+0339 are 26 to 38 arcsec from the galaxies of J205352, J021201 and J221718. They are in `candidates.csv` but not among the identifiers of the entry, because the link is less certain.

## OH power
`log_LOH` (solar units, Hubble constant 70) assumes the FASHI flux is added up over rest-frame velocity, which the survey's own mass formula implies. If it is optical velocity, the values are lower by at most 0.035. On the scale of Zhang et al. (Hubble constant 75), J140528 has 3.70 and J172617 has 3.80. Of their 27 megamasers, 2 (IRAS 10597+5926, 11161+6020) and 1 are brighter; a third, IRAS 10106+4708, has the same 3.70 as J140528. Of the 66 with a value in Darling & Giovanelli (2002), 3 (IRAS 02524+2046, 14070+0525, 20100-4156) and 2 are. IRAS 12032+1707 (4.11, Darling & Giovanelli 2001) is brighter than both and is not in the 2002 tables. Together that makes 6 and 4. IRAS 02524+2046 counts with its 2002 value (3.71); Zhang et al. give 3.24.

## Getting the two large catalogues
- `fashi2.csv`: the DR2 source table (Table 2), linked from https://zcp521.github.io/fashi, unchanged.
- `red_hosts.csv`: from the Astro Data Lab, `desi_dr1.zpix` (zwarn = 0, spectype GALAXY, z 0.170 to 0.279), `sdss_dr17.specobj` (zwarning = 0, same z) and `allwise.source` (Dec -15 to 67, colours as in step 1), joined within 5 arcsec, one row per AllWISE source: 17,023 rows. For W1-W2 above 0.5 we also asked for a W2 signal-to-noise above 5. Columns are named in `match_red_hosts.py`.
- `desi_dwarfs_y1_catalog.fits`: https://data.desi.lbl.gov/doc/releases/dr1/vac/extragalactic-dwarfs/

## Sources
- FASHI DR2: C.-P. Zhang et al. 2026, Sci. China Phys. Mech. Astron. 69, 129811 (arXiv:2606.31539). FASHI megamasers: C.-P. Zhang et al. 2024, ApJ 971, 131 (arXiv:2401.15397).
- DESI DR1: DESI Collaboration et al. 2026, AJ 171, 285. DESI DR1 Extragalactic Dwarf Galaxy Catalog: value-added catalogue; papers by V. Manwadkar et al. announced there.
- Photometric redshifts for the Legacy Surveys (DR9, DR10): Zhou et al. 2023 (arXiv:2309.06443).
- SDSS DR17 and DR20; AllWISE; IRAS Faint Source Catalogue (VizieR II/156A).
- Megamaser lists: Darling & Giovanelli 2001, AJ 121, 1278 (arXiv:astro-ph/0102345); Darling & Giovanelli 2002, AJ 124, 100 (arXiv:astro-ph/0205185); Haynes et al. 2018, ApJ 861, 49 (table 3); J. S. Zhang et al. 2014, A&A 570, A110; Suess et al. 2016 (arXiv:1603.05695); Roberts et al. 2025, ApJ 986, 70 (arXiv:2506.06115).
- Nazarova et al. 2026, RAA 26, 095018 (arXiv:2604.09082).
- Wang & Rowan-Robinson 2009, MNRAS 398, 109 (IRAS redshift catalogue, read through VizieR).

## Acknowledgements
This research used data obtained with the Dark Energy Spectroscopic Instrument (DESI). DESI construction and operations is managed by the Lawrence Berkeley National Laboratory. This material is based upon work supported by the U.S. Department of Energy, Office of Science, Office of High-Energy Physics, under Contract No. DE-AC02-05CH11231, and by the National Energy Research Scientific Computing Center, a DOE Office of Science User Facility under the same contract. Additional support for DESI was provided by the U.S. National Science Foundation (NSF), Division of Astronomical Sciences under Contract No. AST-0950945 to the NSF's National Optical-Infrared Astronomy Research Laboratory; the Science and Technology Facilities Council of the United Kingdom; the Gordon and Betty Moore Foundation; the Heising-Simons Foundation; the French Alternative Energies and Atomic Energy Commission (CEA); the National Council of Humanities, Science and Technology of Mexico (CONAHCYT); the Ministry of Science and Innovation of Spain (MICINN), and by the DESI Member Institutions: www.desi.lbl.gov/collaborating-institutions. The DESI collaboration is honored to be permitted to conduct scientific research on I'oligam Du'ag (Kitt Peak), a mountain with particular significance to the Tohono O'odham Nation. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the U.S. National Science Foundation, the U.S. Department of Energy, or any of the listed funding agencies.

The Photometric Redshifts for the Legacy Surveys (PRLS) catalog used in this paper was produced thanks to funding from the U.S. Department of Energy Office of Science, Office of High Energy Physics via grant DE-SC0007914. Legacy Surveys acknowledgements: https://www.legacysurvey.org/acknowledgment/

This work has used the data from the Five-hundred-meter Aperture Spherical radio Telescope (FAST). FAST is a Chinese national mega-science facility, operated by the National Astronomical Observatories of Chinese Academy of Sciences (NAOC).
