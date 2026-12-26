# Brightenings of white dwarfs, counted by temperature: files, rules and tests

| file | content |
|---|---|
| `check_counts.py` | recounts the numbers on the page from the tables (plain Python) |
| `fit_fade.py` | fits the fade of WDJ1918+5839 and estimates its energy (numpy, scipy) |
| `candidates.csv` | the 26 Gaia stars of the window and the 37 ZTF stars at 10,000 to 12,500 K (25 of them in the window), with date, size, what we found to be known, and who reported the brightening before |
| `gaia_visits.csv` | all 208 brighter or fainter Gaia visits found at 6,000 to 30,000 K, before the colour and neighbour rules; the last column says whether Gaia lists no other source within 15 arcsec |
| `gaia_stars.csv` | stars and visits searched, by temperature, and how many of the stars have no other Gaia source within 15 arcsec |
| `bad_dates.csv` | quarter-days on which over 5% of all checked Gaia passes were off to one side |
| `scan_angle.csv` | scan-angle check of the 26 stars |
| `ztf_stars.csv`, `ztf_nights.csv` | the 4,006 ZTF stars without a bright neighbour in the two temperature ranges, and their brighter and fainter nights |
| `atlas_windows.csv` | every ATLAS exposure in the 30 days around nine of the events (difference images) |
| `second_count.csv` | result of the second count, by temperature |
| `wdj0240_gaia.csv`, `wdj1918_ztf.csv` | the two light curves in the figure |
| `make_figure.py` | the figure |

Temperatures and masses are the hydrogen-model values of Gentile Fusillo et al. (2021), from colours, not spectra. Gaia times are barycentric days in TCB after 2455197.5. ZTF times are heliocentric.

## Written before counting, and what came of it
| written | outcome |
|---|---|
| Window 10,000 to 11,600 K | kept. Nine light curves had been looked at by then; WDJ0643-3834, one of them, is the reason for the test and the largest event in the window. Without it: 25 of 4,481 (0.05 mag) and 8 (0.15 mag) |
| Comparison ranges: below 9,500 K, and 13,000 to 20,000 K | the hot range on the page was changed to 12,500 to 30,000 K. The written ranges give 2 of 7,111 (from 6,000 K) and 3 of 11,311 |
| Five times the rate of the comparison, chance below 0.001 | met in Gaia, missed in ZTF (3.5 times) |
| Known outbursting pulsators come back | not met: none of the first six (Bell et al. 2017) passes the Gaia rules |
| Neighbour rule | applied to every star with an event |
| Scan-angle rule | run only after the draft was written, see below |

Between 11,600 and 12,500 K stars still pulsate, yet only 2 of 2,337 have a brighter visit (26 of 4,482 against this: chance 0.0009). So the events belong to the cooler part of the pulsation range. The largest event of all, WDJ1809+1936 (0.62 mag), is one of these two.

## The Gaia rules
Stars: candidates of Gentile Fusillo et al. (2021) with G below 18.5 and absolute G above 10.5, not classed as cataclysmic variable or eclipsing by Gaia with a score above 0.5. A visit is two or more passes less than half a day apart.
- Visit rule, written before counting: every pass brighter than the median by more than 3 times the star's own robust scatter (at least the usual scatter at that brightness); mean at least 0.05 mag and 4 times that scatter; the mean of BP and RP brighter by more than 3 errors and between half and twice the change in G. The same with the sign turned gives the fainter visits.
- Neighbour rule, written before: no Gaia source within 3 arcsec less than 3 mag fainter, none within 20 arcsec more than 2 mag brighter. Added later: none within 6 arcsec less than 1 mag fainter. It was applied to stars with events, not to the 4,482 and 14,952.
- Colour rule, added after seeing candidates: BP changes by at least 0.6 times the change in G and at least as much as RP, within 2 errors. It favours blue events, so the average colour of the list proves nothing; the three events named under "Not used on the page" are measured well enough by themselves. Without this rule the count is 37 against 10. That shows that the excess does not depend on the rule; it is not a test of red neighbours. For that, compare stars with no other Gaia source within 15 arcsec: 12 of 1,945 in the window against 3 of 6,471 at 12,500 to 30,000 K (chance 5e-6). In the second count it is 26 of 2,485 at 10,000 to 12,000 K against 4 of 12,273 below 10,000 and above 12,000 K.

`bluer_by_if_heated` is the change in BP-RP for a star that brightens by heating at constant size, from the median colours and brightnesses of 1,581 nearby white dwarfs of 0.57 to 0.63 suns. Extra light of the star's own colour would give 0. The third event (WDJ0201-1054, 0.139 +- 0.021 against 0.087) is 2.5 sigma bluer than heating predicts.

## Bad dates
The second count found quarter-days on which over 5% of all checked passes were off to one side, and left them out. The worst are days 1953 to 1960, when up to 96% of passes read faint. The first count did not leave them out. With the same cut it has 25 of 4,482 against 3 of 14,952 brighter stars and 3 against 4 fainter ones, in place of 26 against 4 and 5 against 10; the counts at 0.15 mag stay 9 against 0. None of the 26 bright visits lies in days 1953 to 1960. The one that is lost (WDJ0534+7724, 0.13 mag, day 1703.7) lies in a stretch where the usual shift is below 0.02 mag. The top left panel of the figure leaves out the bad dates.

The fainter visits are not all noise either: WDJ0139+5245 has known debris transits, and Guidry et al. (2021) list WDJ0923+4236 and WDJ0347-1802 as new candidates for them.

## Scan angle
A neighbour inside the window would brighten a star each time Gaia scans in the same direction, and two passes 106 minutes apart have nearly the same direction. So we looked at all other visits at a similar angle. The pass mark was written before looking at any angle: at least three other passes within 15 degrees, their mean brightening below a third of the event, fewer than a quarter of them above half the event. 25 of the 26 stars pass. WDJ0506-1405 is undecided (3 of 11 such passes are above half its event), but it is often bright at other angles too. For no star does a fit with the scan angle explain more than 9% of the variance.

## The second count
Made by a separate AI agent that did not see the first result. Its rules: two neighbouring passes at least 100 minutes apart, both brighter by 3 times the scatter and 0.05 mag; BP at least as much as RP; neighbours removed from events and searched stars alike; bad dates left out (added after its first count). Without that last cut it has 49 brighter stars in place of 48, but 23 fainter in place of 5. For ZTF it needs points in both filters: 50 of 603 stars at 10,500 to 12,000 K, 98 of 4,649 below 10,000 and above 12,000 K. There 95 stars have a fainter night, so that floor is false alarms. No star has an event in both surveys in this count; 0.6 would be expected. In the first count one star is in both lists (WDJ0201-1054).

## Chance pairs of pulses
These stars pulsate, so two passes can both fall on pulses.
- Each star's measurements shuffled among its own times, with the colour rule but without the neighbour rule, G below 18.7, 10,000 to 11,600 K: 9.3 brighter visits expected, 37 seen; 14 fainter ones seen.
- Pairs taken from different visits of the same star, a stricter rule, G below 18.5. Brighter: 2.8 expected, 13 of 4,466 stars seen, against 2 of 3,807 at 13,000 to 20,000 K (chance 0.009). Fainter: 3.0 expected, 8 of 4,466 seen, against 2 of 3,807 (chance 0.09). So here the fainter visits lean towards the window too, and the contrast with hot stars is 5.5-fold, not 22-fold. Four of the 8 fainter stars, and none of the 13 brighter ones, are lost when bad dates are left out.
- Second count: 13.6 stars expected, 48 seen.
- ZTF, pairs from different nights within 20 days: up to 10.9 stars expected, 28 seen by that test. A second version with new code expects up to 11.6 of the 25 stars in the window, and up to 11.4 of the 19 hot ones. These are upper limits, since repeated real events raise them. The page gives the larger share, about half.
- Two more tests of the Gaia count, made later from the raw passes with new code (not attached). In the first, every visit keeps one pass and the others are replaced by passes of other visits of the same star at most 120 days away; all rules on, stars that fail the neighbour rule left out. Brighter: 7.1 stars expected, 27 seen (26%; 19 to 23% with limits of 60 days, a year, or none). Fainter: 1.2 expected, 5 seen. At 12,500 to 30,000 K it expects 4.1 brighter stars, and 5 are seen. The second pairs each pass with one from another visit within 120 days: 10.7 stars expected, 31 seen (35%). This is rather an upper limit: the neighbour rule was applied only to stars with a listed event, and at 12,500 to 30,000 K the test expects 9.1 stars where 7 are seen.
- Beating, that is, pulses that grow stronger for only some hours, is not covered by any of these tests. But pulses of any strength leave the mean light of a star nearly unchanged, so the pass next to a bright one should average about zero. Where one pass is at least 10% bright, its neighbour within 4.8 hours averages +1.3 +- 0.4% at 10,000 to 11,600 K (336 pairs) and 0.0 +- 0.1% at 12,500 to 30,000 K (463 pairs). So beating alone does not make the excess, but its share is not measured.

## The ZTF rules
A night counts when two or more points at least 20 minutes apart all lie on one side by 3 times the star's scatter and 0.03 mag. A star needs four times as many brighter as fainter nights, and no Gaia source within 15 arcsec that is less than 1 mag fainter than the star. Two points of one filter within 10 minutes must agree to 0.15 mag (added later). The written target compared all stars at 10,000 to 11,600 K with those at 13,000 to 17,100 K and asked for a factor of five in candidates (two brighter nights, or one of 0.10 mag): 75 of 1,099 against 45 of 2,298, a factor of 3.5. The split by Gaia class and the wider window for it (10,000 to 12,500 K) came afterwards. For events of 0.15 mag or more:

| stars | 10,000-11,600 K | 10,000-12,500 K | 13,000-17,100 K |
|---|---|---|---|
| all | 25 of 1,099 | 37 of 1,708 | 19 of 2,298 |
| variable white dwarfs (Gaia class) | 18 of 342 | 25 of 533 | 2 of 192 |
| the others | 7 of 757 | 12 of 1,175 | 17 of 2,106 |

On the ZTF images, measured against comparison stars, seven of the eight largest events that we looked at held up; the eighth (WDJ0619+2422) is not counted.

## Recount from the raw Gaia files
On 2026-12-26 the Gaia count was made again from the raw epoch photometry with new code, using only the rules above. It returned the same 26 stars, with the same counts in the comparison ranges to within one star (one extra hot star and one extra star at 11,600 to 12,500 K near the limits of the rules; one extra star in the window, WDJ1756+6403, fails the neighbour rule because of a 14.6 mag star 19 arcsec away, beyond the neighbour lists used in the recount). Shuffling each star's measurements among its own times, with all rules on, gave 6.8 brighter stars by chance where 27 were seen, and 1.1 fainter ones where 5 were seen.

## ATLAS
Thirty-day windows of ATLAS forced photometry on difference images were requested for ten events and had arrived for nine. An image is used when its 5-sigma limit is 18.5 mag or fainter and chi per pixel is below 10. Changes are given in percent of the quiet star, taken from its ZTF red magnitude, so the scale is good to about 10%.
- WDJ2105-1912 (2024-08-31): four images 2.4 to 3.5 hours before the ZTF points, +7, +46, +5 and +40%. The first two are five minutes apart.
- WDJ0938+2758 (2020-11-28): eight images between the two ZTF points, -4, -5, +44, +32, +20, +44, +40 and +22%. The second and third are three minutes apart.
- WDJ0201-1054 (2022-10-01): four images 3.1 to 3.9 hours before the ZTF points, +19, +12, +15 and +16%.
- The visit at the event is the brightest of all ATLAS visits in each of the three windows; the next brightest average 3, 8 and 10%.
- The other six windows have no usable image within six hours of the event (the nearest are 9 to 409 hours away), so they say nothing for or against. WDJ1448+5724 was observed 1.1 hours after ZTF, through cloud.
- Eight of the windows are around brightenings in ZTF, one (WDJ0643-3834) around the Gaia event. WDJ0942+5733 was bright in ZTF on two evenings, up to 63% in red light on 2023-11-01 and 15 to 20% on the next, which is the night in the count. WDJ1819+4318 is on the Gaia list; its ZTF brightening of 2025-07-01 is not in the ZTF count, which stops at G 17.8.

WDJ0938+2758 is a known pulsator with a main period of 563 seconds (Vincent et al. 2020). Large changes within minutes fit pulses that grow during an outburst, as Hermes et al. (2026) saw in GD 1212, but four to eight images cannot show it. Known asteroids do not explain these three events: SkyBoT lists none within 60 arcsec at the times of the ZTF points and the ATLAS images that we checked, except (9139) Barrylasker, 47 to 54 arcsec from WDJ2105-1912 during the ATLAS images. For the Gaia events no asteroid check was made.

## WDJ1918+5839
The energy is not on the page, because it rests on a model. It assumes that the white dwarf itself brightened, as a black body of constant radius (0.0126 suns) at 10,956 K when quiet. That gives about 2e36 erg, of which about 0.9e36 falls in the 0.8 days without data after the first night, joined by a straight line in the logarithms. Only observed times: 1.1e36. A second estimate with the brightness-temperature relation of real white dwarfs gave about 3e36. The power law is not a perfect fit either (chi-square 54 for 33 degrees of freedom). Guidry et al. gave the event as about 150% over about 10 days. They name a flare of a cool companion in the line of sight as something still to rule out, though the infrared J-band brightness fits a single white dwarf.

## Not used on the page
In the three large Gaia events with the best colours, BP-RP became bluer by 0.085 +- 0.006, 0.067 +- 0.013 and 0.139 +- 0.021 mag (WDJ0240+6636, WDJ0052-4707, WDJ0201-1054); heating would give 0.085, 0.059 and 0.087.

Gaia's spectra of single passes also point to heating. On five new stars the test did not meet the pass mark written for it (measured rise 1.8 +- 0.4 times the predicted one), so it stays undecided. A search of TESS light curves of 31 stars found no new event.

## Papers named on the page
Bell et al. 2015 (arXiv 1506.07878), 2016 (1607.01392) and 2017 (1609.09097); Hermes et al. 2015 (1507.06319) and 2026 (2606.09987); Guidry et al. 2021 (2012.00035); Vincent et al. 2020 (AJ 160, 252); Bognár & Sódor 2026 (2610.38798); Krone 2026 (Zenodo 23290445); Gentile Fusillo et al. 2021 (MNRAS 508, 3877). Bognár and Sódor searched TESS light curves of known pulsators. They kept three candidates (EC 11266-2217, G 117-B15A, GD 842) and traced most other events to asteroids. A Skydex entry (wd-1126-222-later-brightening-source) places the later brightenings of the first one on its red-dwarf companion. None of the three is among our events. Clark & Kawaler 2026 (AAS meeting 247) announce four new outbursting stars from TESS without naming them.
