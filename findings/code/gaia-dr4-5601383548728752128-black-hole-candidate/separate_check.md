# Separate check of the old photographs, 25 December 2026

This is the report of a separate checker, unchanged. The checker was another run of the same AI (Claude, Anthropic) that wrote the note, not an outside astronomer. It knew the star and the photographs, but not our result, until its own places were written down. Only then did it open our list of claims and try to refute them. That list is printed after the report, unchanged too; its numbers are those of that day, and the note has the final ones. "Loss" is the growth of chi-square. "DR3 line" is the straight path of Gaia DR3.

## The report

**Verdict: I could not break it. The star's old places are real, and with Gaia they need one unseen body of 6.4 to 20 Suns (99.7 %, best about 8).**
**One part is weaker than claimed: a close pair of neutron stars (up to 4.6 Suns) is excluded only if the Harvard plates are trusted. A single neutron star (2.3 to 2.8) is excluded without them.**

## My places (mas from the reference place, E/N; errors = robust scatter of like-bright neighbours, each left out of its own solution)
| group | year | E | N | error | off own Gaia DR3 line | neighbours as far off theirs |
|---|---|---|---|---|---|---|
| Harvard, 4 plates | 1901.5 | -1808 | -1077 | 84/87 | +642/-1079 | 0 of 105 |
| Harvard, 15 | 1924.4 | -1460 | -880 | 45/37 | +508/-881 | 0 of 103 |
| Harvard, 7 | 1930.9 | -1422 | -842 | 66/60 | +403/-841 | 0 of 104 |
| Harvard, 3 | 1938.2 | -1342 | -788 | 94/63 | +333/-789 | 0 of 107 |
| POSS-I, 2 | 1956.2 | -1092 | -528 | 57/70 | +203/-529 | 13 of 209 |
| UK Schmidt J+I, 2 | 1979.9 | -643 | -308 | 48/69 | +147/-310 | 12 of 284 |
| UK Schmidt R, 1 | 1992.2 | -522 | -114 | 70/82 | +12/-116 | 94 of 247 |

All epochs together: target chi-square 1412 for 14 numbers; 81 neighbours have median 14, largest 264. Plate a14595 (streak) not used.

## Best chi-square against mass (127 transits, 57 velocities with errors x1.33, 14 plate numbers; 12 free; periods to 2000 years; robust errors, taken as independent)
| Suns | 1.4 | 2.3 | 2.8 | 3.5 | 5 | 6 | 8 | 12 | 20 | 40 | 99.7 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all plates | 986.9 | 567.4 | 444.1 | 329.7 | 200.6 | 159.6 | 128.1 | 128.3 | 141.9 | 194.0 | 7.2-17.2 |
| plate errors x2 | 366.2 | 268.8 | 231.8 | 191.3 | 147.3 | 133.6 | 123.3 | 124.7 | 130.5 | 160.3 | 6.2-21 |
| Schmidt only | 182.5 | 153.8 | 145.3 | 136.8 | 127.0 | 124.6 | 124.2 | 125.5 | 128.4 | 140.8 | 3.9-27 |
| Harvard only | 945.2 | 545.5 | 428.4 | 319.5 | 195.9 | 156.2 | 125.2 | 125.9 | 138.5 | 175.7 | 7.2-17.4 |
| no plates | 118.7 | 118.8 | 119.1 | 119.4 | 120.1 | 120.4 | 121.1 | 122.0 | 123.3 | 128.1 | below 1.4-38 |

Two bodies on stable orbits: 2 x 1.4 gives 543.7 (232.0 with errors x2); 2 x 2.3 gives 293.7 (167.3). One body: 126.8 (123.3).
My final range (6.4-20) uses larger errors: the plain scatter of "twins" of the target, plus the error that plates of one kind really share, measured on neighbours (Harvard 32/24 mas, Schmidt 43/40). It loses 300 for 1.4 Suns, 180 for 2.3, 130 for 2.8, 39 for 4.6, 13 for 6.

## The claims
1. **Confirmed.** My 1924 place is 98 mas east and 54 south of theirs; a real error of about 60 fits better than their 40. Their line uses 21.6 mas/yr, DR3 has 21.12: about 60 mas too much in E in 1901.
2. **Confirmed with Harvard, weaker on Schmidt alone:** there 7 of 183 neighbours are as far off. Six of them have a Gaia star at 3-4.5", or an equally bright one at 9-11"; the target has neither.
3. **Confirmed.** Their places in my orbit code give 6.2-14.8. I did not re-measure the CCD surveys or ZTF.
4. **Confirmed for stable orbits:** losses 417 and 167 (109 and 44 with errors x2). If stability is ignored, 2 x 2.3 fits as well as one body.
5. **White dwarf or single neutron star: confirmed**, also without Harvard. **Close pair: weaker**, see the end.

## What I tried to break it with
- **Blends:** copies of the three faint neighbours set beside like stars pull a Harvard image 4-96 mas west, against the measured shift, and at most 34 south. Removed in the table.
- **Brightness and colour:** without such terms the place moves by at most 48 mas; 19-24 "twins" (within 0.45 mag, 0.25 in colour) average 0 to 40 mas, about 2 sigma at worst.
- **Shared calibrators, local distortion:** split by side, half, brightness, colour, or only within 5': up to 54 mas in 1924 and on the Schmidts, 100 in 1901 and 1931, 212 in 1938.
- **Dates, sign, scale:** the neighbours' motions give the plate dates back to 0.5 year (errors 0.4-1.3).
- **Wrong star, trailed images:** brightness fits to 0.03 mag; best and worst plates of 1923-26 agree to 25 mas.
- **Shared error of all plates of one kind:** plain scatter and shared part both doubled: 5.2-26 Suns, 4.6 loses 14. Offsets of 200 (Harvard) and 100 mas (Schmidt) with the table's errors: 4.7-24.5.
- **Data outside my fit:** SPM4 (another telescope, 1967) has -812/-427 +-66: chi-square 1.9 for my 10-Sun orbit, 11 for 2.8, 25 for 1.4. ZTF drift of the earlier review: 0.6, 10, 20.

## What remains weak
- Gaia alone allows any mass from below 1.4 to 38; only the old places decide.
- Without Harvard (Schmidt + SPM4) the range is 4.2-26, and 4.6 Suns loses only 5 to 6.
- To allow 4.6 Suns every Harvard group must be 0.2-0.3" too far south, and Palomar 0.09"; for 2.8 Suns 0.35-0.5" and 0.19".
- The upper limit is soft: above 15 Suns the best period runs into the 2000-year limit.
- I assumed that the companion gives no light, and did not test it.

## The list of claims that the checker opened after its own measurement

**The claims to attack** (open only after step 2 is written to disk)
1. On the old photographs the star does not sit where its Gaia motion of 2016 (21.6, 0.0 mas a year; place at 2016.0 = reference place at 2017.5 minus 1.5 years of it) would put it. Measured minus straight line, east/north in mas, averages of two centring methods: 1956 about +190/-515, 1979-80 about +180 to +200/-305 to -390, 1992 about +45/-95; Harvard about 1901.5 +680/-1050 (errors about 110), 1924.3 +454/-826 (40), 1933.8 +371/-803 (60).
2. None of the neighbour stars of like brightness, treated the same way and left out of their own solution, imitates this.
3. Together with Gaia's own visits (places and speeds), surveys of 1998 to 2005 and ZTF images of 2020 to 2025 this needs ONE unseen body of about 8 Suns, 5.7 to 15.6 Suns at 99.7 %; still above 5.2 when the errors of the old plates are doubled. Losses in chi-square with Gaia + older surveys + ZTF + plates: 1.4 Suns 302, 2.3 Suns 157, 2.8 Suns 112, 3.5 Suns 65, 4.2 Suns 37, 5 Suns 18, 6 Suns 5.
4. Two separate unseen bodies fail too: each up to 1.4 Suns loses 122, each up to 2.3 Suns loses 31.
5. So the body is heavier than any white dwarf, any neutron star and any close pair of them: a black hole.
Known weak points: the Harvard plates carry most of the weight; their stars are measured near the limit of a blurred, sometimes trailed image, with two Gaia neighbours of G 16 to 18 about 10 to 15 arcsec away; the plates' errors may depend on brightness and colour; the same Gaia stars calibrate every plate.
