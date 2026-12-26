# Close pairs of white dwarfs in Euclid DR1 pictures and in Gaia DR4

All work was done by Claude AI agents working with Haden Wasserbaech, on public data. Epoch of Gaia places: 2017.5. "Sigma" uses the quoted errors.

## Files

| File | What it is |
|---|---|
| `euclid_pairs.csv` | The 69 pairs split in Euclid pictures |
| `gaia_pairs.csv` | The 655 pairs that pass the rule in Gaia DR4. `kept` = no for 50 of them (`removed_because`): 46 with a red dwarf partner, one in the star cluster 47 Tucanae, one in the star cluster M5, and two second listings of the same star. 605 are left |
| `motion_test.csv` | Euclid place against Gaia place, 37 pairs that both see |
| `orbit_sample.csv` | 362 pairs chosen without any cut on relative motion |
| `image_angle_test.csv` | Direction of Gaia's stretched image against the two directions expected, 69 pairs |
| `chance_neighbours.py` | Expected number of unrelated neighbours; reads `field_sources.csv` (Euclid catalogue sources near the stars) and `searched_stars.csv` (stars searched, counted by magnitude and colour) |
| `known_pairs.csv` | 51 pairs of ESA's resolved-pair table, measured by us in Euclid pictures |
| `stamps.csv` | The six Euclid cut-outs in the figure (21 x 21 pixels of 0.1 arcsec, brightest = 1, north up, east left) |
| `check_numbers.py` | Recomputes the quoted numbers from these tables |
| `make_figure.py` | Draws the figure |
| `queries.adql`, `select_pairs.py` | The Gaia queries and the selection rule; run on the query results it returns the same 655 pairs |
| `measuring/` | Two separately written fitting codes, as run (`fastfit.py` with `epsf.py`, and `indepf.py`). They need Euclid files that are not attached |
| `second_analysis/` | Plan and scripts of a second analysis, written without seeing the first. Its large inputs are not attached |

## Columns that need a word

- Read source numbers as text or as 64-bit integers. As floating-point numbers they lose their last digits, and star 2 turns into star 1.
- `wdj_name`: name in the white dwarf catalogue of Gentile Fusillo et al. (2021), for the 29 pairs whose star is in it.
- `gaia_dr4_second_source_id`: second source in the table `gaia_source`. Blank for 32 pairs. For 4790830208152037376 the DR4 table `gaia_source_environment` lists one, 4790830208152037379, at 0.466 arcsec and angle 221, with a similar proper motion. For the other 31 neither that table nor `all_source_astrometry` has a source at Euclid's place (asked by position, 2026-12-26).
- Position angles named `gaia_...` run from Gaia's first star to its second, those named `euclid_...` or without a prefix in `euclid_pairs.csv` from the brighter to the fainter one in Euclid. They can therefore differ by 180 degrees for the same pair.
- `in_esa_resolved_pairs`: yes only when ESA's table `nss_resolved_pair` holds exactly the same two sources (queried by number for all 655 pairs, 2026-12-26). `other second star`: 983331804643561728, see below.
- `in_skydex_j1946_2708`: yes when our Skydex entry j1946-2708 lists the same two sources (21 pairs here, one in `euclid_pairs.csv`).
- `parallax_difference_over_error`: difference of the two parallaxes divided by its quoted error. The rule allows up to 4. It is 3 to 4 for 52 of the 605 pairs, where chance would give about two: the quoted errors are too small.
- `bp_rp_2`: blank for 239 of the 605, where Gaia gives no colour for the second star. The colour rule uses the light of both stars together (`bp_rp_1`).
- `in_euclid_tiles`, `euclid`, `euclid_second_analysis`: inside a DR1 tile; result of our first analysis; result of the second. Blank = not measured.
- `further_gaia_source_within_0p7_arcsec`: Gaia DR4 lists another source beside star 1. See "Pairs that need care".
- `separation_arcsec`, `position_angle_deg` (Euclid): from the brighter to the fainter star, east of north, in the VIS mosaic. `single_*`: the same from single exposures. `second_code_*`: the other fitting code. `second_code_gain` over 2 was that code's own limit; 39 of 45 pass it, all 45 give the same pair.
- `projected_au`: separation on the sky at the joint Gaia distance; blank where the parallax is under 4 sigma. Those 7 pairs are candidates that rest on colour and motion.
- `vis_minus_h_excess`: colour of both stars together minus that of single white dwarfs of the same Gaia colour. Under 0.3 mag counts as two white dwarfs.
- `red_partner_seen_in`: Pan-STARRS r-z over 0.4 mag above the white dwarf track; or the partner's own Gaia BP-RP over 1.8 from 20 or more observations; or a 2MASS counterpart together with too much BP and RP light.
- `unreliable_astrometry`: Gaia's flag, for either star.
- `spectrum_note`: SDSS DR20 or DESI DR1 spectrum of both stars together, tested for red dwarf bands. Of the 121, 116 pass; two hot white dwarfs and one carbon white dwarf were cleared by eye; two stay doubtful. A second band test, written separately, flags only the carbon white dwarf and 6402723394162223232, one of the two. A partner much fainter than the white dwarf would not show.

## How the Euclid pairs were found

The stars came from two sources: the white dwarf catalogue of Gentile Fusillo et al. (2021, MNRAS 508, 3877), which gave 29 of the 69 pairs, and our own selection in Gaia DR4 without quality cuts, which gave 40. About 2,330 stars were fitted with one and with two star images, after a pilot with the same code (about 1,085 stars). Most were picked because Gaia had trouble fitting them as single stars, so the list gives no rate. A pair counts when its score is over 300, the separation is 0.13-0.6 arcsec, the brightness ratio is over 0.05, and chi-square per pixel is under 12 (or under 100 with a score over 4,000). Only pairs whose light in Euclid's visible and H bands together has the colour of white dwarfs were kept (`vis_minus_h_excess` under 0.3 mag; the largest kept is 0.27). Pairs in star clusters and the Magellanic Clouds, pairs with a red partner and doubtful faint neighbours (brightness ratio up to 0.08) were left out.

## Controls

- Planted pairs at 0.20 arcsec: 50 of 50 found at each brightness ratio 0.1, 0.25 and 0.5. At 0.13 arcsec: 14, 32 and 32 of 50.
- Single stars not used before: 3 of 518 looked double (0.6%), all in the class of doubtful faint neighbours that is not counted.
- Known pairs: **the first rule failed.** It recovered 34 of 51 (67%); 80% had been asked for beforehand. The limit on chi-square was widened after the first 28 had been read. The final rule recovers 47 of 51, among them 21 of the 23 not yet read. Another 21 known pairs were too bright to fit.
- Turned motion: 1,373 pairs share parallax and motion before the colour rule. With one motion turned by 90, 180 and 270 degrees, 9, 3 and 8 do.
- Pairs of the Gaia list in Euclid pictures: 44 of the 605 lie inside the DR1 tiles. The first analysis measured 30 and found the second star at Gaia's place in 27. Of the other 14, the second analysis measured 7 and found it in all 7; 4 fall in gaps of the mosaic and 3 were not measured. The 7 were not used to tune the colour rule. The three pairs counted as misses are double too: in 4891397206689258240 and 4784697304091341184 the first fit failed and the second analysis finds the star at Gaia's place, and 2328290196226368896 is under "Pairs that need care".
- Do the two stars move together where Gaia has no second source? Gaia's image of a close pair is stretched along the pair (`ipd_gof_harmonic_phase`, around 2017). A second star that stands still would have had another direction then than in Euclid's picture of 2024-25. The test decides when the star moved by over half the separation in between, the two directions differ by over 25 degrees (both fixed before looking) and the stretch amplitude is over 0.12 (set later). Then 9 of the 32 can be tested and all 9 fit a second star that moves along; so do all 6 that can be tested among the 37 with a second source. Without the limit on amplitude it is 13 of 14; the exception, 4911772359742218880, has an amplitude of 0.02, which is noise.
- Chance neighbours of the Euclid pairs: 6,458 Euclid catalogue sources with both fluxes lie 3 to 30 arcsec from 66 of the 69 stars. At that density about 6 of the roughly 20,000 searched stars with a picture would have an unrelated source at 0.13-0.6 arcsec that passes our limits on brightness ratio and joint colour, 5 or 6 of them under a fifth of the star's brightness, and about 1 that looks point-like. That is the number to expect in the list if every such neighbour made Gaia stumble and so led to a fit. If neighbours had no part in the choice, it is about 1 among the 3,415 stars fitted. The truth lies in between. Of the 69 pairs 14 have a second star that faint, and 5 of these 14 have a second Gaia source or pass the test above.
- Mirror images: those counts allow the two stars to be swapped. For the 37 Euclid pairs with a second Gaia source we also compared absolute places, with Gaia's motion applied. In 35 both stars lie within 40 mas of Gaia's two places; in 4 of these Gaia's first star is the fainter one in Euclid. The exceptions are 1697583422859302272 and 4808278255095992832.
- Red partners left: Pan-STARRS flagged 38 of 442 tested pairs (8.6%). The same share of the 213 untested ones is 18; other tests took out 8 of them, so about 10 probably remain.
- The colour rule was tuned on pairs of the same list that Euclid had typed. Euclid's colours are therefore no independent test of it. The spectra and the orbit test are.

## Orbit test

The sample is separate from the list and better measured: joint parallax over 10 sigma, error of the relative speed under 0.6 km/s, no cut on relative speed, no further Gaia source beside the pair. 343 of its 362 pairs are also on the list. One pair that is not on it, 5505173395070601984, moves at 34 km/s, about eight times the escape speed, so it is not a bound pair; without it the power is -0.53 +- 0.05. Relative speed on the sky (errors taken off) against separation on the sky. Circular or eccentric orbits of similar total mass give a power of -0.5.

| Sample | Pairs | Power |
|---|---|---|
| All | 362 | -0.52 +- 0.05 |
| Second star not flagged by Gaia | 265 | -0.58 +- 0.06 |
| Second star flagged | 97 | -0.29 +- 0.11 |
| Speeds shuffled among the pairs | 362 | 0.00 +- 0.06 |
| Second analysis, both parallaxes over 5 sigma | 299 | -0.57 +- 0.06 |
| Second analysis, best measured | 176 | -0.62 +- 0.07 |

A harder version fits the relative motion in mas per year against angle and parallax separately, so that blending at small angles cannot imitate an orbit. The powers are -0.67 +- 0.08 and 1.40 +- 0.07; orbits give -0.5 and 1.5.

The second analysis gets steeper values, up to -0.74, when crowded fields and poorly measured pairs are left in. ESA warns that the errors of secondary stars from the source environment analysis are underestimated; the second analysis finds errors of relative motion 2.4 to 3.4 times too small. No masses are given for this reason.

## Second analysis

Its own cuts, its own pair list and its own fitting code. In uncrowded fields 1,408 pairs of white-dwarf-like stars and any neighbour agree in parallax and motion where the motion is large enough to tell, and none do when one motion is reversed. Of its 33 pairs of two white dwarfs with a usable Euclid picture, 30 show the second star at Gaia's place (one of them only in a second fit). 19 of the 33 are on our list, all 19 seen. The same test found nothing beside 37 single white dwarfs.

## Pairs that need care

- Shared with our Skydex entry j1946-2708, which took 42 pairs from ESA's table of resolved pairs: 4816850803659294464 (Euclid list) and, in the Gaia list, 2612787318084350336, 3686830094737135104, 2973397582623796992, 26113779117304960, 88155032680237440, 6631259944016104320, 4784697304091341184, 1021269731805320448, 2896635723787975296, 502654767276165760, 1587939436142648448, 6405737430413681792, 218147440575772288, 6424057424433721728, 6103322460907747328, 108959819902448640, 1343370151335463936, 5764051414963993856, 6364428091361853440, 6519688307257795840 and 6460149099772545664 (the number that entry gives first). That entry marks four as doubtful: 4816850803659294464, 1343370151335463936 and 6519688307257795840, because the G magnitudes of the single stars add up to more light than BP and RP allow (likely some light of the neighbour in each; for the first the bend of the path also points 37 degrees off the other star), and 6405737430413681792, because Gaia's separate curved solutions of the two stars do not fit two white dwarfs. Its distances and separations come from ESA's table of resolved pairs and can differ slightly from ours: 4816850803659294464 is 21 au wide there and 23 au here.
- LSPM J2059+1334 is published by Kilic et al. 2026 (arXiv:2612.07721); PG 1502+351 is WDS 15040+3455. Gaia DR4 836327993361167488 was noted as a split or close double by Tim Lantin (Skydex entry gaia-dr4-ucac4-692-013003-b).
- ESA's table `optical_pair` (best fitted by two chance-aligned stars) holds two pairs of the list: 1356629746168028544 + 1356629746166977536 and 3164438380782589568 + 3164438380780100352. In `gaia_source` their two stars agree in parallax (1.6 and 1.4 sigma) and differ in motion by 0.9 and 3.1 mas per year, 1.1 and 2.5 km/s, below escape speed. ESA's fit gives 0.406 and 0.492 arcsec, against 0.466 and 0.574 here. We keep them as candidates.
- Third Gaia sources: 14 first stars have another DR4 source within 0.7 arcsec, often on the opposite side. For most of them the total light, estimated from BP and RP, fits two stars better than three, so one entry is probably false and the separation may be wrong. In 616968654752751616 it fits three better, and in 5175692258925700224 it does not decide. 5175692258925700224 and 3262143320486746880 passed the rule with two different second stars each; one listing was kept, the one with the better parallax match. For 983331804643561728 the first source holds the light of both stars, and ESA's table gives 0.378 arcsec with another second source, against 0.245 here. All of these are left out of the orbit test.
- VSX lists a star of three pairs as a cataclysmic variable, under its Gaia DR3 number and with Gaia's range: 4940766863620990976 (17.66-19.43), 659730654820390144 (19.50-21.41), 686640171118003968 (19.40-21.03). In each the bright end is within 0.2 mag of both stars together (17.49, 19.57 and 19.44 in DR4), as if Gaia had sometimes recorded both stars and sometimes part of the light. ZTF covers the last two: all its points for both stars together, 476 and 1,143 of them, lie within 0.6 mag of their median, with errors near 0.1 mag. The first is not in ZTF. In Gaia DR4's light curve of its second source 27 visits lie at 17.7-18.0 and 52 at 18.3-19.5, and visits within 1.5 days of each other are always in the same group (21 groups of two or more), as expected if the direction of the scan decides how much of the other star is included; its first source is steady near 18.4. Euclid and ESA's table both show it as two stars. We keep all three as pairs. The explanation by blended light is likely, not proven.
- 4689637755024388480: its second source moves like the star cluster 47 Tucanae, within 0.11 mas per year. Taken out.
- 4421572009792648448: 1.6 arcmin from the centre of the star cluster M5, in a very crowded field, with a parallax error of 1.3 mas and a motion about 3 mas per year from the cluster's. Taken out. It is the only pair of the list with more than four other stars of our parent list within 0.1 degrees.
- WDJ043409.10-365502.31: three measurements, 0.105, 0.144 and 0.155 arcsec. Double each time, separation not settled.
- WDJ094928.79+630245.76: shown in Perez-Couto et al. 2026 (arXiv:2611.36036), Fig. 5b, as an infrared-excess candidate with an ambiguous neighbour. We infer, and have not tested, that the neighbour explains most of the excess: a cooler white dwarf giving 14% of the visible light would make the pair about 0.12 mag too red in visible minus H, and we measure 0.19. Their full list was not available to compare.
- WDJ235009.17-274018.50 is double in Euclid, but 0.04 arcsec wider than in Gaia; it counts as "not found at Gaia's place".
