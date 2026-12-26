# White dwarfs beside brighter stars: what each file is, and details left out of the page

| file | content |
|---|---|
| `companions.csv` | the 384 companions, nearest first |
| `check_list.py` | recounts the numbers on the page that these tables can give (plain Python, no packages) |
| `comparison.csv` | companions of ordinary stars drawn in the figure: all 1,729 white dwarfs by pseudocolour, all 453 undecided, one in ten of the red dwarfs |
| `known_white_dwarfs.csv` | the 502 companions that the Montreal database types as white dwarfs |
| `weights.csv` | companions towards which their star is seen to bend, least mass known to 0.15 suns |
| `ultraviolet.csv` | far-ultraviolet (GALEX) search at pairs with a GALEX catalogue entry. An empty last column means not seen in the far-ultraviolet |
| `spectra.csv` | 124 SDSS DR20 spectra at 70 of the pairs, and 60 single red dwarfs for comparison |
| `spectra_desi.csv` | 29 DESI DR1 spectra at 24 of the pairs |
| `known_close_pairs.csv` | 35 companions in pairs that earlier SDSS or LAMOST spectra showed to hold a white dwarf and a red dwarf: where the pseudocolour puts them |
| `taken_out.csv` | 107 companions that pass the rule and were left out on 2026-12-26, with the reason: 75 are marked in another list, 32 are closer than 0.75 arcsec to their star |
| `queries.sql` | the Gaia queries that the search started from |
| `make_figure.py` | the figure |

## How the companions were chosen
Three sources: the fainter members of Gaia's resolved pairs (`nss_resolved_pair`), neighbours within 15 arcsec of stars brighter than G 13 that move more than 100 mas/yr, and neighbours within 5 arcsec of stars whose path bends (`nss_acceleration_astro`). Kept when all of this holds:
- parallax of the brighter star above 6 mas; parallax of the companion within 4 errors of it (error at least 5%); relative motion below 1.5 times escape speed plus 3 mas/yr;
- separation above 0.15 arcsec (the list itself starts at 0.75 arcsec, see "How many may be wrong"); absolute G of the companion 10.5 to 16;
- pseudocolour error below 0.06 and `astrometric_sigma5d_max` below 3;
- pseudocolour above the dividing line by 1.5 errors. The line runs through 1.74, 1.72, 1.66, 1.58, 1.50, 1.43, 1.385, 1.37, 1.36 per micrometre at absolute G 10, 10.5, 11, 12, 13, 14, 15, 15.5, 16. It was drawn after seeing the two groups.

The third source was used only where the bend is known to better than 5 errors, and with a tighter limit on relative motion (1.5 times escape speed plus 3 errors plus 1 mas/yr). A recount with the general rule for all three sources gives 171 more companions, 11 of them on the white dwarf side. Two of those are second entries of stars already counted. The other nine were not compared with any list and are not listed.

"Ordinary star" means that the brighter star is not a white dwarf itself: those with absolute G above 10.3 and BP-RP below 1.6 were set aside. All brighter stars in the list that are fainter than absolute G 10.3 have the pseudocolour of a red dwarf.

Beside ordinary stars this gives 1,729 white dwarfs, 34,809 red dwarfs and 453 undecided, 36,991 in all. Beside other white dwarfs there are 369 more white dwarfs, which this entry leaves out. Together these are the 2,098 that we compared with the lists. Among the white dwarfs, two Gaia entries within 0.4 arcsec count as one star. That dropped three numbers (2831490694929908224, 6083854679833924096, 2326992566348026496): they are second entries of HD 218261 B, HD 117600 B and 2326992566348026624, which were compared. The red dwarfs hold about 200 such pairs of entries, not merged, because some are real close pairs.

The first check (Gentile Fusillo et al. 2021, Montreal database, SIMBAD, El-Badry et al. 2021) left 904 of the 2,098. The table of Gagné et al. (Zenodo 24783628) and SIMBAD notes on the pairs removed 336 more. Of the remaining 568, we removed:
- those beside white dwarfs or beside stars that may be one;
- those marked in Gaia's `nss_masses`, in Russell's list (Zenodo 25089048), in Lantin's Skydex shortlist, or "WD?" in the table of Vaqué Barrull (Zenodo 25122768);
- one more pair with a SIMBAD type of white dwarf and red dwarf, and the cataclysmic variable V1108 Her;
- 1657296973219594496 (beside 2MASS J17531643+7749043), which Gaia's own variability classifier calls a white dwarf (`vari_classifier_result`, probability 0.73). That table also has 48 of the 384. For one, UCAC2 11105397 B, it says young star (0.95); for the others it gives no best class.

On 2026-12-26 we read more lists and removed 75 further companions (`taken_out.csv`). First 38:
- 17 in a table of stars on the white dwarf sequence of Gaia DR4 (Lima Alves, Zenodo 25603998, published 2026-12-24), among them G 117-34 B, MCC 561 B, LP 553-43 B and HD 117635 B;
- 12 in pairs chosen by their SDSS colours as a white dwarf with a red dwarf (Rebassa-Mansergas et al. 2013, MNRAS 433, 3398);
- 2 beside stars with an ultraviolet excess for which a white dwarf companion was proposed (Parsons et al. 2016, MNRAS 463, 2125); one of them is also among the 17;
- 3 with a white dwarf probability of 0.53 to 0.72 in the Gaia Catalogue of Nearby Stars (Gaia Collaboration 2021, A&A 649, A6). Four that stay in the list have 0.32 to 0.49 there;
- 2 in lists of white dwarfs chosen by Gaia DR3 colour (Bustabad Alonso, Zenodo 25522074 and 25522086);
- 3 in tables of Russell (Zenodo 25059536, 25089073, 25089055).

Then 37 more, after a last reader found that we had missed lists of unresolved pairs of a white dwarf with an ordinary star. Those lists name the star, or the pair as one source:
- 28 in Nayak et al. 2026 (A&A 709, A114): all are among its 6,559 ultraviolet-bright sources (table 4), which the paper counts as candidates for such pairs, and five are also among its 347 pairs with a well fitted white dwarf (table 2);
- 2 more in Nayak et al. 2024 (MNRAS 527, 6100, tables in Zenodo 10149072), which also has three of the 28;
- 3 more in Li et al. 2025 (ApJS 279, 47, table of 30,131 candidates in Zenodo 14569070), which also has one of the 28;
- 3 in lists of Srinivas (two in Zenodo 23793621, one in Zenodo 20614895);
- 1 among the comparison white dwarfs of Stasiulis (Zenodo 25646995, published 2026-12-26).

Being a candidate in such a list is not proof of a white dwarf, but these authors had the pair first.

One more was left out because its distance is in doubt (it is not in `taken_out.csv`): 4052419536341090816, 3.8 arcsec from a star of G 19.5 towards the crowded centre of the Milky Way. Gaia's pair table puts the pair at a parallax of 7.1 +- 0.8 mas, but Gaia's main table gives the brighter star 0.7 +- 0.6 mas.

Gaia's `gbms` table holds 168 of the 384. It is a catalogue of faint dwarfs from which white dwarfs were removed by their BP and RP colours (Gaia Collaboration, arXiv 2612.03434), the colours that a bright neighbour spoils.

## Columns of `companions.csv` that need a word
- `class`: "candidate" when red in BP-RP, above 2.6 (15), or more than 0.12 off the pseudocolour of known white dwarfs of that brightness (5), or published as a red dwarf (1). The class does not use the spectra: one companion with white dwarf features in a spectrum is a candidate by this rule. All others are "probable".
- `sigma_above_line`: distance from the dividing line in errors of the pseudocolour. 161 of the 363 probable ones are less than 3 errors from it.
- `galex_fuv`: far-ultraviolet magnitude of the source within 4 arcsec, "not seen", or empty where not looked at. GALEX cannot split the closest pairs, and active red dwarfs are seen too.
- `least_mass_suns`: least mass that explains the bend of the star's path, if the companion causes it.
- `sdss_dr20_spectrum`, `desi_dr1_spectrum`: result of the tests below; empty when there is no spectrum that we studied.
- Epoch of the places: 2017.5.

## The spectrum test
The rule was written before a spectrum was opened. We looked at SDSS DR20 BOSS spectra with a fibre within 2.5 arcsec of the companion and a signal-to-noise above 3. In 21 listed pairs at least 0.8 arcsec apart a fibre sat within 0.35 arcsec of the companion. SDSS fibres are 2 arcsec wide, so most spectra hold light of both stars.

`depth_h_beta`, `depth_h_gamma`, `depth_h_delta`: mean depth within 12 angstroms of the line, against the light 45 to 75 angstroms to both sides. In 8 pairs all three lines are 0.13 to 0.43 deep in the best spectrum. The 60 single red dwarfs reach at most 0.024 in the weakest of the three. HD 4169 B also passes, but the lines are those of its bright F star, so it counts as undecided. The best spectrum of each of the 21 was also looked at by eye, as was a pair where the fibre sat near the star and was wide enough for both: 284786572591476864 (1.04 arcsec). Its brighter star is a red dwarf, which has no such hydrogen lines. The same holds for 6892327813110793984 (0.49 arcsec), which shows the lines too but is left out with the other pairs under 0.75 arcsec.

Two companions have no clear hydrogen lines but show a white dwarf:
- **LEHPM 2953 B** (4722011191252497152): on three nights, broad bands near 4,570, 5,000 and 5,400 angstroms, which a fibre on the star itself does not show. They look like the shifted carbon bands of the rare "peculiar DQ" white dwarfs. We did not model them.
- **2MASS J01192820-7129200 B** (4687654098587894528): smooth and blue in two spectra. SDSS labels one of them a magnetic white dwarf.

`blue_over_red` is the light at 4,000 to 4,300 over that at 7,300 to 7,500 angstroms. Our rule would also have allowed a smooth blue excess as proof. We did not use it, because a fibre off the centre of a star distorts the colour. None of the 11 undecided pairs contradicts a white dwarf.

**DESI.** On 2026-12-26 the same rule, again written down before a spectrum was opened, was applied to the DESI DR1 spectra within 2.5 arcsec of a listed companion (29 spectra at 24 pairs that are still listed; fibres 1.5 arcsec wide). A fibre sat on the companion in 3 of these pairs:
- 2533922746345587456 shows the hydrogen lines, 0.34 to 0.36 deep. SDSS shows them too. (So does 2261445833490772224, taken out because Srinivas has the pair.)
- 1507585614556455040 (1.34 arcsec) is smooth and blue, without hydrogen lines, at a signal-to-noise of 5. It shows no red dwarf bands at all, which the rule for DESI accepted as proof when judged by eye. The star is a candidate because its BP-RP is 3.3; the spectrum shows that this BP-RP is wrong.
- 1147656050797163776 is undecided. It has flat blue light on top of the red dwarf's bands.

In a fourth pair, 1768058025097779328 (1.69 arcsec), the fibre sat 0.55 arcsec from the companion, outside our limit of 0.35. The three lines are clear, 0.14 to 0.17 deep, and the brighter star is a red dwarf (BP-RP 2.56), so we count it with the SDSS pair where the fibre sat near the star. No DESI spectrum contradicts a white dwarf.

Together the two surveys had a fibre on the companion in 23 listed pairs: 8 with hydrogen lines, 3 with other white dwarf features, 12 undecided. With the two pairs where the fibre sat elsewhere, 13 of the 384 show white dwarf features.

## How many may be wrong
Blends can shift the pseudocolour. Marquart (arXiv 2612.32202) advises care with the pseudocolours of blended sources; among his bright stars (G < 13, RUWE > 1.4) whose image changes most with scan angle, 77% have one more than 3 errors bluer than their photometry says and 1% one redder. Blue is the direction that makes a red dwarf look like a white dwarf. His stars are blends that Gaia did not resolve, ours are resolved, so his shares do not carry over directly.

Our own estimate starts from companions that are red in BP-RP (above 2.6) and counts how many land on the white dwarf side. That share, applied to all red dwarfs at the same distance:

| arcsec | red in BP-RP | of these on the white dwarf side | all red dwarfs | expected false | listed |
|---|---|---|---|---|---|
| 0.15 to 0.75 | 7,784 | 5 | 14,263 | 9 | left out |
| 0.75 to 1 | 863 | 1 | 2,586 | 3 | 43 |
| 1 to 1.5 | 1,386 | 10 | 4,702 | 34 | 169 |
| 1.5 to 2 | 2,280 | 4 | 3,395 | 6 | 91 |
| over 2 | 6,752 | 0 | 9,863 | 0 | 81 |

From 0.75 arcsec on, the sum is 43, or 52 when split by brightness as well. It rests on 15 companions; counting noise alone allows 36 to 59 (68%) and up to about 75 (95%). It counts all white dwarfs by pseudocolour, not only the listed ones, and some of the 15 are white dwarfs whose BP-RP is spoiled, as the DESI spectrum of 1507585614556455040 shows. All 15 are in the list, as candidates.

This estimate assumes that red dwarfs without a BP-RP stray towards the line as often as those that are red in BP-RP. They stray more: fainter than absolute G 11.5, the number lying 0.05 to 0.2 short of the line, per 100 lying further away, is 10, 17, 13 and 8 without BP-RP against 2, 4, 5 and 2 with a red one (at 0.15 to 0.5, 0.5 to 0.75, 0.75 to 1 and 1 to 1.5 arcsec).

A second estimate continues the falling tail of the red group across the line. It gives about 20 red dwarfs among the 384 (95%: 10 to 41; other choices of bins give 11 to 31), most of them at 0.75 to 1 arcsec. So the two estimates agree roughly on the total, not on where the red dwarfs are.

**Under 0.75 arcsec** the second estimate gives 29 to 33 red dwarfs among the 33 companions that pass the rule there. The numbers fall smoothly across the line, with no separate white dwarf group. An earlier version listed these 33 as candidates; they are now left out (32 for this reason, one is also in the list of Li et al.). At least one of them is a white dwarf: 6892327813110793984 shows hydrogen lines.

Further points:
- At the same brightness the listed stars are redder in pseudocolour than white dwarfs more than 4 arcsec from their star, by 0.04 to 0.09 at absolute G 11 to 14. White dwarfs that were marked before and lie within 2 arcsec show the same shift, so it goes with closeness.
- An F, G or K star has a pseudocolour of about 1.35 to 1.6 itself, so its leaked light would imitate a white dwarf. This is not a general effect: 143 red dwarfs 2 to 5 arcsec from a star at least 8 magnitudes brighter keep a median of 1.26. Eight listed companions are within 0.03 of the value of such a star: those of HD 88072, HD 214635, HD 3726, CPD-65 4043, HD 8306, HD 171982, BD+61 1392 and BD+04 2352.
- BP-RP beyond 2 arcsec: of the 69 listed companions that have one, 56 are below 1.7, 13 between 1.7 and 2.3, none above. Of 9,333 red dwarfs by pseudocolour, 543 (6%) are below 1.7 and 2,585 (28%) below 2.6. Within 2 arcsec 64 of 118 listed ones are at 1.7 or more, 15 of them above 2.6.

## The other tests
- **Known white dwarfs**: 502 companions of ordinary stars that the Montreal database types as white dwarfs, matched by Gaia number, or by place when nearer to the companion than to its star; mixed types such as DA+M left out. 487 fall on the white dwarf side, 14 are undecided, 1 falls on the red side. That one, 4482248181007207552, is also red in BP-RP (2.58), so the entry may belong to another star. Only 11 of the 502 lie within 2 arcsec, none within 1.
- **Known close pairs**: 35 of the 36,991 companions sit within 2 arcsec of a pair that earlier spectra showed to hold a white dwarf and a red dwarf (Rebassa-Mansergas et al. 2010, MNRAS 402, 620, and 2016, MNRAS 458, 3808, from SDSS; Ren et al. 2018, MNRAS 477, 4641, from LAMOST). Those spectra did not split the pairs. If the white dwarf is the fainter star that Gaia resolved, it should fall on the white dwarf side: 22 of 24 do at 0.75 to 2 arcsec, 1 is undecided and 1 is on the red side; under 0.75 arcsec 3 of 6 do, beyond 2 arcsec 5 of 5. Five of the 24 are also among the 502. This test was made on 2026-12-26 with the line already fixed. None of the 35 is in the list.
- **Chance neighbours**: the same rule with the star's motion reversed accepts 1 star on the white dwarf side; with the true motion it accepts 1,698. This counts pairs where the star moves fast enough for the test, 373 of the 384. For the 335 listed pairs that come from Gaia's pair table it is a weaker test, because Gaia had already chosen them as pairs.
- **Weights** come from Gaia DR4 accelerations (`nss_acceleration_astro`), only where the pull points at the companion. For companions of absolute G 11.5 to 15.5: 17 on the white dwarf side have a median least mass of 0.49 suns, and 13 are heavier (by 2 errors) than two red dwarfs of their light; 52 on the red side have 0.15, and none is heavier. Every least mass is a lower limit from geometry.
- **Far-ultraviolet**, pairs with a GALEX catalogue entry, absolute G 10.6 to 12.1: 27 of 27 listed here are seen, 161 of 162 other white dwarfs, 72 of 289 red dwarfs. Median far-ultraviolet minus G: 0.7, 0.3 and 6.5. Red dwarfs without any GALEX entry are not counted; of 660 red dwarfs within 0.5 degrees of the centre of a GALEX far-ultraviolet field, 52 (8%) are seen. From absolute G 12.1 to 12.6: 10 of 15, 65 of 90, 13 of 59. This says nothing about the fainter, cooler ones. The automatic match (within 4 arcsec of the star) missed HD 27635 B; its source, 4.25 arcsec from the star at the place of the companion, was entered by hand, so 26 of the 27 are automatic matches.

## Single stars
- **LP 720-27 B** (58 pc): the clearest weight, at least 0.69 +- 0.09 suns, with the pull pointing at the companion within 1 degree. Gaia flags its own position fit as unreliable.
- **HD 88072 B** (36 pc, candidate): published as about M5 V (González-Payo et al. 2024, arXiv 2407.20138). Its pseudocolour, 1.557, is close to that of its own star, 1.558. The pull seen on the star has been explained by a planet (Feng et al. 2022, ApJS 262, 21).
- **LEHPM 2953 B** (55 pc, the coordinates of the page): NED lists two infrared sources 1.5 and 3.3 arcsec away as extragalactic. They are most likely this pair itself, which moves fast enough for old positions to be off.
- **BD+69 1323 B** and **168885127765243392**: the stars are pulled far more than these companions can explain, probably by an unseen inner body.
- **G 117-34 B** (21 pc, taken out, see above): DESI DR1 has a 5,624 s spectrum with the fibre 0.2 arcsec from the companion. The star's light dominates it, but the star's blue absorption features are only about three quarters as deep as expected, shallower than in any of 77 single red dwarfs of the same type. That is what added light from a white dwarf does; it fell just short of the limit that we had set beforehand, so we call it undecided. LeBlanc et al. 2026 (arXiv 2609.17729) keep the companion as a red dwarf.
- **Young-group matches**: `gbms` gives a group probability of 0.63 or more to one star in 13 of the listed pairs, for example the partners of 5971318015482312192 (0.99), 254769286681638400 (0.98) and 153541855311574784 (0.85). For the faint, cool ones among them, either the match or the class must be wrong, because such a white dwarf is much older than a young group. The matches used no radial velocities. For the partner of 254769286681638400 the measured velocity, -96 km/s, rules a young group out. We did not check the others one by one.

## Checks
Two further analyses by separate AI agents were made before this text: one tried to break the claim, the other typed the companions again without seeing the first result. They shortened the list, turned the closest pairs into candidates, and led to the notes on single stars. A third agent then read the draft and checked its numbers. That removed one more star, made two more into candidates, and added the section on how many may be wrong. A fourth, on 2026-12-26, recounted the search from the Gaia tables with its own program, read more lists, and added the DESI spectra and the known close pairs. That removed 38 stars. A fifth read the page as a hostile outsider and found lists that we had missed and a flaw in our estimate of wrong ones. Checking both removed another 37 stars and the 32 pairs under 0.75 arcsec.

SIMBAD was read on 2026-12-23 through its South African mirror; it was offline on 2026-12-26. Not read, because no server that we could reach had the tables: Rebassa-Mansergas et al. 2012 (MNRAS 419, 806; the 2010 list was read) and 2021 (MNRAS 506, 5201), Anguiano et al. 2022 (AJ 164, 126) and Garbutt et al. 2026 (MNRAS 552, 1766, arXiv 2609.25216; 2,597 stars with an ultraviolet excess). Not read either: papers on each single star. Some of the 384 may be in these.
