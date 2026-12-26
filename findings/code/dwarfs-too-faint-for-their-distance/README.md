# Earlier work
Both results of this page were public on GitHub or Zenodo first. We found the three projects on 26 December 2026, after our own analysis.
- **DreamScale123**, github.com/DreamScale123/tyc-1463-557-1, 7 and 8 December 2026: a first census (27 CN-strong stars at least 0.75 mag below the main sequence, 7 more at 0.65 to 0.75) and a second, blind count (13 CN-strong stars of 129), both from LAMOST DR10 and Gaia. It also reports strong sodium, stronger magnesium and normal iron. A gravity test (folder `gravity_census`, 7 December) gives fewer than 6.3 in 100,000 dwarfs of 4,600 to 6,500 K and near-solar iron that are normal-size stars with half their light missing, and 4.6 in 100,000 with 70% missing (95% limits). Ours are 39 and 7.3 in 100,000. One of our 39 stars, 2872318241729122816, is among its three stars with a possibly low gravity, which it calls weak and what noise would give.
- **James Jewiss**, Zenodo 25160161 (github.com/eethon88/alien-starmind-search), 13 December 2026: 203,504 stars within 100 pc with Gaia DR3. None of 20,853 stars of types F, G and K with Gaia iron contents hides 90% or more (fewer than 0.014%), and fewer than 0.065% hide 50% or more. This is close to our limits (0.012% and 0.039%). None of our 39 stars is in its tables; one of our other 157 is.
- **Zer0codestuff**, github.com/Zer0codestuff/exploringtheuniverse, folder nodes/faint-nitrogen-rich-dwarfs, 24 December 2026: 558,846 dwarfs with Gaia DR4 spectra, 59 stars at least 0.4 mag too faint, 17 of the best 44 with strong CN, fewer than 1 in 63,000 stars hiding 70% and 1 in 14,000 hiding 90%.

Column `earlier_list` of `faint_stars.csv` marks the stars that are on DreamScale123's lists of CN-strong stars or on Zer0codestuff's list of 59: 19 of the 196, and 7 of the 39 with strong CN and sodium. Of the stars on DreamScale123's lists (first census with its 7 edge cases, and the blind count) 16 are among our 196; 14 of these also have strong CN by our measure, and 5 have strong sodium too. 27 of our 39 stars are cooler than 5,400 K, below the range of the CN-strong DreamScale123 stars (5,366 to 6,272 K with the edge cases). Of the 32 that are on neither list, four (1289137358769126144, 2658389214953146752, 2742187742045886336, 2762055504842622336) are also in DreamScale123's list of 1,893 too-faint stars used for the gravity test, without a statement about CN. The other 28 are in no table of that repository. On Skydex, `technosignature-search-controlled-nulls` (Craig R. Walton, 19 December 2026) includes a search for under-luminous stars with no unexplained star and no stated limit.

None of the three projects is peer reviewed, as far as we know, and neither is this page.

# Files

| File | What it is |
| --- | --- |
| `check.py` | Recomputes the numbers of the page from the tables (seconds). The exceptions are listed below |
| `measure_lines.py` | Measures the CN, sodium and iron lines and makes the ratio spectrum; needs the spectra from LAMOST (823 files of about 58 KB: 705 stars and 118 reference stars) |
| `make_figure.py` | Draws the figure |
| `faint_stars.csv` | The 196 clean stars at least 0.3 mag beyond the faint edge |
| `comparison_stars.csv` | 269 twins and 240 stars from other steps of brightness |
| `brightness_counts.csv` | All 783,289 clean stars, counted in steps of 0.01 mag (first row: everything brighter than -2.99) |
| `dropped_by_colour.csv` | The 166 stars beyond 1.5 mag that only the colour rule removed |
| `left_out_gaia_fit.csv` | 85 stars beyond 0.75 mag with a fitting colour, left out because they have no RUWE value (64) or a poor fit (21) |
| `edge_map.csv` | The faint edge and the usual colour for each temperature and iron content; `stars` is the number behind each cell, 0 means filled in from neighbours and not used |
| `colour_sequence.csv` | Median brightness at each BP-RP colour, for iron like the Sun and for [Fe/H] about -0.5 |
| `reference_stars.csv` | The 118 ordinary stars that set the scale of the line strengths |
| `ratio_spectrum.csv` | Bottom panel of the figure |
| `apogee_stars.csv` | APOGEE DR17 dwarfs that are faint (0.25 mag or more beyond the edge) or rich in both nitrogen and sodium. `n_fe`, `na_fe`, `c_fe`, `o_fe` are differences from the median of similar dwarfs; `below_median` is the brightness compared with that median, plus means fainter |

# Not reproducible from this folder
These numbers come from tables too large to add, or from look-ups:
- The counts of all stars: 1,286,515 dwarfs, of which 123,085 have no RUWE value (9.6%), and 933,822 stars whose colour fits, whatever their Gaia fit.
- That the 166 and the 85 stars are all there are, and the 92 stars that fail both the colour and the Gaia fit.
- No neighbour within 5 arcsec less than 3 mag fainter (all 39 stars, Gaia DR3).
- The 57,359 APOGEE dwarfs among which Gaia DR4 4819203273209176576 is the faintest.
- Everything from the second analysis except the column `second_beyond_edge`.

# Columns
- `first_set`: 1 for the 61 stars in which the CN and sodium pattern was first noticed.
- `beyond_edge`: magnitudes fainter than the faint edge. `second_beyond_edge`: the same from the second analysis (own code, own edge). Four stars fall outside its map.
- `cn`, `na`: strength of the CN band at 4,142-4,177 angstroms and of the sodium D lines, minus that of ordinary stars of the same temperature and iron content, divided by their scatter. "Strong" means above 4 in both.
- `iron_lines`: iron content from four iron lines (near 5,270, 5,335, 5,406 and 6,495 angstroms) minus the catalogue's, in dex. It is noisy for hotter stars and poor spectra. It uses the same spectrum and temperature as the catalogue, so it shows whether CN and sodium misled the catalogue, not whether the temperature is right.
- `dr3_parallax`: from Gaia DR3. `ks`: 2MASS, for the stars we looked up. `earlier_list`: see above. `desi_...`: DESI's own temperature and iron content, and the distance beyond the faint edge of similar DESI stars.
- `twin_of`: the faint star a twin belongs to, 0 where that was not recorded. The other twins were drawn by the same rule.
- `redder_by`: BP-RP minus the usual colour for the spectrum (minus: bluer).
- `left_out_gaia_fit.csv`: `number_in_dr3` is the number LAMOST lists (DR3); for some stars DR4 has another number. `multi_peak`: percent of images with two peaks. `dr3_...`: the same source in Gaia DR3 (`dr3_found` 0: not found; empty parallax: DR3 gives only a position). `dr3_close_source`: 1 if DR3 has another source within 1.5 arcsec.

# How the stars were chosen
1. LAMOST DR10 v2.0, low-resolution AFGK table, best spectrum of each star: 3,900 to 6,000 K, log g above 4.1, S/N in g above 20. The edge map covers 3,937.5 to 5,962.5 K, so the final sample does too.
2. Gaia DR4: parallax more than 20 times its error, RUWE below 1.4, at most 2% of images with two peaks. Stars whose number changed between DR3 and DR4 are included, matched through Gaia's own neighbour table (50,452 of 1,286,515 dwarfs).
3. Brightness W = G - 1.9 (BP-RP) + 5 log10((parallax + 0.03)/100). Ordinary reddening cancels in W.
4. The faint edge is the 90th percentile of W among stars of the same temperature and iron content, smoothed (`edge_map.csv`). It was made from 89% of the sky and kept. 53,040 dwarfs with rare combinations of temperature and iron fall outside it and were not tested. A second edge, with other cells and no smoothing, gives 259, 55, 8, 1 and 0 stars beyond 0.3, 0.5, 0.75, 1 and 1.5 mag, and nearly the same limit (1 in 8,500).
5. BP-RP within 0.08 mag of the usual colour for the spectrum. This removes 226,342 of 1,009,631 stars that pass the other steps, probably mostly because of dust or a wrong temperature.

# What was left out beyond 1.5 mag
- **Colour (step 5).** 166 stars: 160 far too red and 6 far too blue, all by more than 0.2 mag, so the spectrum probably belongs to another star. A cover that changes the colour would be missed. Another 92 stars fail both the colour and the Gaia fit.
- **Gaia fit (step 2), colour fits.** 25 stars: 16 without a RUWE value and 9 with a poor fit. 21 of them have only a position in Gaia DR3 and no parallax. Two are less than 0.3 mag beyond the edge with their DR3 parallax. The other two have a poor fit in DR3 too (RUWE 2.4 and 7.7), and one of them is 0.9 arcsec from a star 2 mag brighter. Close pairs with a wrong distance are the likely cause, but we did not show it star by star.
- These are the stars a search for covered stars would look at next. If all 25 were covered, the limit for 90% hidden light would be 1 in 800 instead of 1 in 8,000.
- An earlier version of the sample had 770,509 stars. It missed stars whose Gaia number changed and 11% of the sky area. The 196 faint stars are the same in both.

# How the limit works
A star that hides a share h of its light looks dm = -2.5 log10(1-h) fainter. At a given apparent brightness it is then nearer, and only 10^(-0.6 dm) times as many are seen if stars are spread evenly. `check.py` shifts the whole sample by dm, counts the share found beyond a threshold, and treats every real star beyond that threshold as possibly covered. The threshold is the largest of 0.5, 0.75, 1.0 and 1.5 mag that still finds half of the shifted stars.

| Light hidden | Fewer than |
| --- | --- |
| 50% | 1 in 2,500 |
| 60% | 1 in 7,300 |
| 70% | 1 in 13,600 |
| 80% | 1 in 13,800 |
| 90% | 1 in 8,000 |
| 99% | 1 in 260 |

This assumes that LAMOST would have picked a covered star like any other star of the same brightness and colour.

# The CN and sodium stars: tests in detail
- **Iron content.** The faint edge gets brighter with iron: at 5,000 K by 0.26 mag from [Fe/H] 0 to +0.4. If the catalogue iron were 0.1, 0.2, 0.3 or 0.4 dex too high, 33, 28, 20 or 17 of the 39 stars would stay more than 0.3 mag beyond the edge. The group is iron-rich: 18 of the 39 have [Fe/H] above +0.2. The iron lines give the catalogue's iron (median difference 0.00, range -0.12 to +0.12 dex), and with the iron of the lines 38 of 39 stay beyond 0.3 mag. A repeat with other code, scaled on the 269 twins, gives a median of +0.02 and a range of -0.11 to +0.15 dex. Five weaker iron lines gave no useful value for single stars (a spread of about 0.3 dex or more), but the same median as in the twins (-0.08 dex in both). This test was added after a reader asked for it.
- **Colour.** Below stars of the same colour and iron, iron-rich ones compared with iron like the Sun: 0.30 mag or more for 36 of 39, twins 8 of 269. Continuing the line between the two columns of `colour_sequence.csv` to iron-rich stars: 38 of 39, twins still 8. Compared with iron like the Sun whatever the star's own iron: 36 of 39, twins 37 of 269.
- **Distance.** DR4 contains the DR3 observations, so agreement between the two is not independent. Gaia DR4 794373034829990912 drops to 0.15 mag beyond the edge with the DR3 parallax.
- **Other lines** (median of 22 stars over their twins): CN 3,850-3,884 angstroms 18% deeper, CN 4,142-4,177 13%, sodium 8,175-8,200 3.5%, magnesium and MgH 5,160-5,200 2.4%, sodium 5,680-5,692 1.4%; CH 4,285-4,315 2.4% weaker; two iron lines within 1.3%.
- **APOGEE.** The faintest of 57,359 dwarfs, Gaia DR4 4819203273209176576, is rich in nitrogen (+0.41 dex) and sodium (+0.56). But the 79 dwarfs rich in both have a median brightness 0.21 mag above normal, so this chemistry alone does not make a star faint.

# The second analysis
Written without seeing the first, from a fresh download of the LAMOST table and Gaia DR4. It allowed a wider range of colours (1,033,879 stars).
- Two stars lie beyond 1.5 mag. Both are 0.17 mag or more redder than usual, so our colour rule drops them, and both are close to a bright star.
- Its limit for 90% hidden light is 1 in 40,000 if those two stars are set aside as light from a neighbour, and about 1 in 18,500 if both are counted. It uses its own rough estimate of how many covered stars LAMOST and Gaia would miss. The page quotes our weaker limit.
- Among 239 faint stars without a bright neighbour, 29 (12%) have strong CN in two bands and weak CH, against 3 of 682 ordinary stars (0.4%). Its definition and sample differ from ours, so the shares are not expected to be equal.

# What was planned and what was not
- Planned before any result: the brightness test and the test with dimmed stars. The plan had other limits (4,000 to 7,000 K, candidates from 0.75 mag). The range of 3,900 to 6,000 K, the faint edge as reference and the rule for the threshold came later, after a first look at part of the data.
- The CN and sodium pattern was noticed in the first 66 faint stars. The definition was then fixed, before the spectra of the twins and of the other faint stars were fetched. In the final list of 196 it is in 22 of the 61 stars that come from this first set and in 17 of the other 135.
- One prediction failed: at least a third of the later stars above 0.45 mag should have shown the pattern. It was 2 of 9.
- The dividing temperature of 5,600 K was chosen after seeing the result. Without it: the median temperature is 5,149 K with the pattern and 5,716 K without (rank test p = 2e-8).

# Other things to know
- In hotter stars CN is harder to see, so the low share above 5,600 K does not show that those stars are normal.
- 0 of 269 twins still allows about 1% of ordinary stars to have the pattern, which would be thousands of stars.
- Seven of the 157 other faint stars are more than 0.25 mag less faint with the DR3 parallax. None of the 39 CN and sodium stars is. Seven of the 157 also have a neighbour within 5 arcsec less than 3 mag fainter.
- Gaia DR4 3368665106499374976 (1.24 mag beyond the edge) is listed as an eclipsing binary in the AAVSO index (VSX); its spectrum is diluted and its class is unreliable.
- GSP-Spec, Gaia's own spectral analysis (DR4), gives no star beyond 0.75 mag among 198,123 clean dwarfs. It uses the same distances and brightness, so it checks only the temperatures and iron contents.
- The cut at 4 is a choice. With a slightly different clipping of the reference stars 41 stars pass instead of 39; with other line windows and the twins as the scale, 38 pass, 33 of them the same, and still none of the 269 twins.
- The comparison stars were partly chosen from an earlier version of the sample. 22 of the 269 twins fail the final Gaia fit rule or were not found again; without them it is 0 of 247. All values in the table use the final edge map.
- VSX lists 16 of the 196 stars as variable, two of them among the 39 (small changes with rotation).
