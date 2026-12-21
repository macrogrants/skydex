# What is sure and what is not

Strength (S) means light divided by its noise. "Level" is what 1 in 200 of 2,000 random places of the same night exceeds. Way A adds the night's exposures along the motion after taking away the light that stands still; way B measures each raw exposure at the place and adds the measurements, with no stack. The verdicts and their words are the check's (projects/x008-z003-z007-check, RULES.md, committed before any real place was looked at).

## How they were found and checked

- **X008** was found by a blind search of the Dark Energy Survey's supernova field X3 in November 2014 (three nights: 2014-11-11, 11-18, 11-28), and that search then went back to 4 earlier nights of 2014 (2014-09-23, 2014-10-12, 2014-10-18, 2014-10-25) and measured it where its orbit put it.
  It was **found blind a second time** by a separate search of the same field's season of 2013 (2013-09-28, 10-09, 10-10), which joined it to the body of 2014 by one orbit. So two searches found it, each without knowing where to look: the search of 2014 first, the search of 2013 second.
- **Z003** was found by that blind search of 2013 (2013-09-28, 2013-10-02, 2013-10-09, 2013-10-10), which then measured it where its orbit put it on 10 more nights of 2013 and on 2013-07-15, a night it called doubtful.
- A **separate session, with separately written programs**, then checked every claimed night where the claims put the bodies, and tested each body on nights nobody had used. It looked at given places only: it did not find either body blind. Nobody outside has repeated any of this.

## X008

- **Claimed nights: 9 of 10 confirm, 1 is open (2014-11-28: it is not clearly weaker held still or reversed), none is refuted.**
  - 2013-09-28 (search): S 7.0 / 4.6
  - 2013-10-09 (search): S 4.6 / 4.2
  - 2013-10-10 (search): S 8.9 / 6.8
  - 2014-09-23 (return): S 12.0 / 6.7
  - 2014-10-12 (return): S 9.2 / 5.1
  - 2014-10-18 (return): S 8.5 / 7.6
  - 2014-10-25 (return): S 7.4 / 6.2
  - 2014-11-11 (search): S 11.3 / 7.9
  - 2014-11-18 (search): S 8.1 / 6.0
  - 2014-11-28 (search): S 5.0 / 4.4
- **2014-10-25 confirms but does not fit**: foretold from the other nights of 2014, one of its halves lies 0.50 arcsec off, outside the 99 % region (Mahalanobis squared 13.7); with it the orbit's chi-square is 56.8 for 36. By the check's rule it is taken out of the orbit; it still counts as a night where X008 is seen.
- **Test on unused nights (fixed beforehand): passes.** 4 nights chosen before their images were fetched, deepest first, each with where X008 had to be written down and committed first (4 of 4 in that order, from git history and the fetch records).
  Found on 2: 2014-08-20 (S 6.3 / 3.5 against levels 3.3 / 3.2; planted bodies found 8%); 2014-12-09 (S 8.6 / 7.5 against levels 3.2 / 3.3; planted bodies found 100%). Missed on none. Could not decide: 2014-10-05 (planted bodies found 16%), 2014-12-13 (planted bodies found 24%).
  **2014-08-20 is a thin find**: on a night where only 8% of planted bodies of its brightness are found. Foretold from the other nine nights, one of its halves falls outside the 99 % region (Mahalanobis squared 13.8). Without it, a is 51.75 au instead of 52.36, outside the 95 % range of the orbit with it (51.89 to 52.87), and the 2036 region is 0.54 degrees (`orbits_with_errors.json`).
- **2014 alone foretells 2013.** The seven nights of 2014 put X008, on each of its 5 places of 2013, inside a region of 1.5 by 29 arcsec (99 %, half-axes), and every place lies inside it, 3.7 to 4.2 arcsec from its centre (Mahalanobis squared at most 1.83, against 9.21 at the 99 % edge). The other way round, 2013's twelve days foretell 2014 only loosely, as expected.
- **Chance that the two years are two bodies**: other bodies as bright, moving alike, expected in that region: 6.5e-5; a false chain in 2013: 1.3e-10. The check's report puts it as 7 in 100,000.
- **One orbit through both years**: chi-square 38.5 for 28 on the claimed nights; with the two test nights found, 43.0 for 32 (10 nights, 19 places).

## Z003

- **Claimed nights: 9 of 15 confirm, 6 are open, none is refuted.** Confirm: 2013-07-15, 2013-09-01, 2013-09-23, 2013-09-28, 2013-10-02, 2013-10-09, 2013-10-10, 2013-10-14, 2013-11-05 (2013-07-15, doubtful before the check, among them). Open:
  - 2013-09-07 (return): one half is weak; level 3.5, planted bodies found 92%
  - 2013-09-22 (return): its random places reach high levels, one half is weak; level 17.3, planted bodies found 0%
  - 2013-09-27 (return): its random places reach high levels, one half is weak; level 7.3, planted bodies found 3%
  - 2013-10-13 (return): its random places reach high levels; level 8.4, planted bodies found 5%
  - 2013-10-25 (return): its random places reach high levels, one half is weak; level 11.4, planted bodies found 0%
  - 2013-11-11 (return): it is not clearly weaker held still or reversed; level 5.2, planted bodies found 92%
  On four of the six (09-22, 09-27, 10-13, 10-25) planted bodies as bright are found 5 % of the time or less: those nights cannot decide. On 09-07 and 11-11 Z003 shows at its place (way A 5.9 and 5.3, over the levels) but fails the one condition named. None counts against the body.
- **Test on unused nights (fixed beforehand): passes, but on one night only.** Of 4 nights chosen before their images were fetched (4 of 4 in order), it was found on 2013-10-26 (S 5.8 / 4.7 against levels 3.4 / 3.2; planted bodies found 56%) and missed on none. The other 3 could not see a body this faint: 2013-08-12 (planted bodies found 1%), 2013-09-16 (planted bodies found 0%), 2013-10-29 (planted bodies found 0%).
- **One season.** 9 nights over 113 days of 2013 fix the orbit well for that season. No night after 2013-11-11 was looked at for Z003; whether the survey's later images hold it was not asked.

## Orbits (all errors 95 %, from the check's family of 2,000 orbits)

| | X008 | Z003 |
|---|---|---|
| nights, places | 10, 19 (2013-09-28 to 2014-12-09) | 9, 16 (2013-07-15 to 2013-11-05) |
| chi-square | 43.0 for 32 | 16.6 for 26 |
| a about the Sun, au | 52.36 (51.89 to 52.87) | 83.17 (82.88 to 83.55) |
| e | 0.318 (0.306 to 0.332) | 0.5357 (0.5336 to 0.5385) |
| i, degrees | 18.806 | 33.07 |
| perihelion q, au | 35.69 (35.34 to 36.02) | 38.62 (38.56 to 38.65) |
| a about the barycentre, au | 52.27 | 82.98 |
| distance from the Sun when seen, au | 46.7 | 38.6 |
| region on 2027-10-15 | 0.16 degrees long | 0.38 degrees long |
| region on 2036-12-01 | 0.47 degrees (0.49 with the night error doubled) | 0.90 degrees (0.94) |
| region longer than 0.2 / 1 degree from | 2031 / 2047 | 2025 / 2039 |
| positions sent alone: region 2036 | 1.21 degrees | 4.1 degrees |

The check's report quotes a about the barycentre (52.3 and 83.0 au); the table gives both. Elements are osculating, ecliptic J2000, epoch 2014-12-09.

- **X008 is NOT good for ten years.** Two years of nights fix it well for now, but its 2036 region, 0.47 degrees, is over the 0.2-degree limit the check uses for an orbit good for ten years; the region passes 0.2 degrees in 2031. Without the two test nights it is 0.63; from 2014 alone 0.65; from the ten positions sent alone 1.21. A look by about 2031 keeps it easy to find.
- **Z003 is looser.** Its region passed 0.2 degrees in 2025 and reaches 1 degree in 2039: to be found again with one small look it should be seen again before 2039, and a look in 2026 or 2027 would fix its orbit. Its earliest night, 2013-07-15, carries much of this: without it the 2036 region is 1.77 degrees. The ten positions sent alone give 4.1 degrees in 2036: whoever has only those could not find it again without the other nights.
- **Kind of orbit**: X008, perihelion 36 au, tilt 19 degrees, moderately eccentric; Z003, perihelion 39 au, e 0.54, tilt 33 degrees, a scattered-looking orbit. Neither has been tested for resonances.
- Each night left out is foretold by the rest, inside the 99 % region: every night but one half of 2014-08-20 for X008, every night for Z003.
- Places are tied to Gaia DR3 exposure by exposure; what is left common to a night after the tie is at most 0.0016 arcsec. The check's places differ from the claims' by at most 0.32 arcsec (X008) and 0.22 (Z003).

## Brightness

V comes from g, r, i and z stacks with assumed colours (g-V 0.45, r-V -0.30, i-V -0.60, z-V -0.78), typical of bodies beyond Neptune, taken by the checks from recall, unchecked against a source. Found nights give V 25.1 to 25.6 for X008 and 24.9 to 25.5 for Z003. If their colours differ, so does V.

## The positions sent

Ten positions on five nights each, two per night from halves of the night's exposures that share none (ADES note K): X008 on 2013-10-10, 2014-09-23, 2014-10-12, 2014-11-11, 2014-12-09; Z003 on 2013-09-23, 2013-09-28, 2013-10-02, 2013-10-10, 2013-11-05. Strength of each position 6.0 to 9.2 (X008) and 5.0 to 8.7 (Z003). In single exposures both are weak: 2 of 93 (X008) and 4 of 62 (Z003) of the exposures behind the files reach S 5 at the place.

## Who else could know

The survey's own team has the same images. Neither body is in its three published tables. What it has not published cannot be known from here.

## Other bodies of the 2013 search

Three more uncatalogued bodies of that search were checked or seen; they are not reported and are not in this entry.
