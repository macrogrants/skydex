# What is sure and what is not

Strength (S) means light divided by its noise. "Level" is what 1 in 200 of 2,000 random places of the same night exceeds. Way A adds the night's exposures along the motion after taking away the light that stands still; way B measures each raw exposure at the place and adds the measurements, with no stack. The words below are the check's.

## How it was found and checked

- A first search added up DECam images of the Dark Energy Survey's supernova field X3 of November 2014 along trial motions, and claimed X011 on three nights: 2014-11-11, 11-18 and 11-25.
- A second session, with separately written programs, checked those nights at the claimed places and then followed X011 night by night. That one session did both; no third session and nobody outside has looked.

## The three claimed nights: all confirm

| night | S way A / B | level A / B |
|---|---|---|
| 2014-11-11 | 13.5 / 13.2 | 3.7 / 3.3 |
| 2014-11-18 | 13.0 / 12.1 | 3.3 / 2.8 |
| 2014-11-25 | 10.0 / 9.5 | 3.7 / 3.1 |

On each: both halves of the night show it; it moves (added along the reversed motion it keeps 0.08 to 0.31 of its strength, held still 0.06 to 0.53, each under the night's limit); nothing stands there on other nights; and no random place of 2,000 is as strong in both ways.

## The 25 nights it was followed to

- **Found on 16, missed on 0.** 7 could not decide, 1 is open, 1 had no usable image. Every night is in `nights.csv`.
- **Each night's region was written down before its images were fetched.** For all 25 of 25 follow nights the file with the region, the motion and the brightness to expect was committed to git first, and the fetch was recorded at that commit; the night's planted bodies and random places were committed next, and only then was the region searched.
- **The nights of 2015 were foretold from 2014.** 2015-11-02, 2015-11-12, 2015-11-18 were foretold from the 14 nights of 2014 alone. The first two could not decide (below); on 2015-11-18 X011 lay 0.45 arcsec from the centre of a region 1.3 by 2.3 arcsec (99 %, half-axes). The 4 later nights of 2015, all found, were each foretold from 2014 and the nights of 2015 found before it. So five nights of 2015 were found where the orbit from earlier nights put them, but only one of them was foretold from 2014 alone.
- **Why the undecided nights decide nothing.** A night is "missed" only if planted copies of stars at V 25.5 are found there at least 80 % of the time and X011 is not. On these nights they are not:
  - 2013-08-12: S 2.8 / 3.2 below the level (way A and way B), and planted bodies of V 25.5 reach both levels only 0% of the time (0.80 needed to call it missed); way B's level 18 on chip 56.
  - 2014-07-13: S 1.8 / 1.9 below the level (way A and way B), and planted bodies of V 25.5 reach both levels only 4% of the time (0.80 needed to call it missed); three i and three z exposures.
  - 2014-08-28: S 3.1 / 2.7 below the level (way A and way B), and planted bodies of V 25.5 reach both levels only 0% of the time (0.80 needed to call it missed); no z exposure.
  - 2014-10-30: S 3.3 / 2.5 below the level (way A and way B), and planted bodies of V 25.5 reach both levels only 14% of the time (0.80 needed to call it missed).
  - 2014-11-04: S 2.8 / 3.0 below the level (way A and way B), and planted bodies of V 25.5 reach both levels only 1% of the time (0.80 needed to call it missed); z exposures only.
  - 2015-11-02: S 3.7 / 4.1 below the level (way A), and planted bodies of V 25.5 reach both levels only 56% of the time (0.80 needed to call it missed).
  - 2015-11-12: S 8.8 / 8.1 below the level (way B), and planted bodies of V 25.5 reach both levels only 9% of the time (0.80 needed to call it missed); way B 8.05 against a level of 8.09, short by 0.04; one image set aside after server errors.
  - 2014-10-12 (open): passes all but one condition: held still at its place, 2016-09-04 shows S 6.7, and that night's single spoilt exposures had raised its random level to 44.9. Its place is not used.
  - 2014-10-31 (no data): no usable exposure: cloud (3 to 5 Gaia stars on the chip).

## The weak nights

- **2014-07-16 is the weakest found night**: S 5.2 / 5.9 over levels of 4.1 / 5.6, on a night where planted bodies of V 25.5 never reach both levels. X011 is half a magnitude brighter there (V 24.73), which is what an upward fluctuation looks like. 2 of 2,000 random places did as well. Left out, the rest foretell it, and the orbit does not need it.
- 2014-08-20 and 2015-12-09 are the weakest nights of the file sent: without their strongest exposure each keeps S 6.6.
- **Chance that one or more of the 16 found nights is a false point or another body: 0.010**, counted from random places as strong in both ways (1 in 2,000 taken where none was) and from the bodies beyond Neptune expected in each region.
- In single exposures X011 is weak: 13 of the 217 single exposures behind the file that the check measured at its place reach S 5, on 7 of the 11 nights. These are strengths at places known from the stacks, not detections in a search.

## What the check is not

- **X011 was looked for at given places and not found blind a second time**: the claimed nights where the claim put them, every other night where the orbit put it.
- The first search and the check are both the work of AI agent sessions under one person's direction. Their programs were written separately, but nobody outside has repeated this.
- All nights are of one camera on one telescope.

## Orbit

- **From two seasons**: 19 nights, 14 in 2014 (2014-06-22 to 2014-11-25) and 5 in 2015 (2015-11-18 to 2015-12-09). Best fit chi-square 59.5 for 60 degrees of freedom, with 0.069 arcsec added to every place as an error common to a night.
- About the Sun, epoch 2014-12-09: **a 67.12 au (67.08 to 67.17, 95 %), e 0.3405 (0.3398 to 0.3413), i 29.862 degrees, perihelion distance q 44.27 au (44.25 to 44.29)**. About the solar system's barycentre a is 67.20 au; the check's report quotes that figure and calls it about the Sun.
- **What kind of orbit**: its closest approach to the Sun is 44 au, beyond the reach of Neptune's pull at close range; tilted 30 degrees, moderately eccentric. In 2014 it was 44.3 au from the Sun, near perihelion, which it passed around 2011; one orbit takes about 550 years.
  Such orbits are often called detached; a = 67.1 also lies near Neptune's 3:10 resonance (about 67.1 au). Whether it is in that resonance was not tested: that needs long integrations, and two seasons may not settle it.
- **Other choices of nights** (`orbits_with_errors.json`): the 22 positions sent alone give the same orbit within its errors; 2014 alone gives a 67.09 au; the three claimed nights alone allowed a from 63 to 742 au.
- **Tied to Gaia chip by chip**: what is left common to a night after the tie is at most 0.0027 arcsec (48 to 94 bright Gaia stars a night). The 0.07 arcsec common to a night is in X011's stacked places, not in the tie.

## The year 2036: a narrow pass

- The region where X011 can be on 2036-12-01 (95 %) is **0.194 degrees long**; the check's limit for an orbit good for ten years was 0.2. (Corrected 2026-12-21: the 0.196 first given here, and the other 2036 figures of this file, were computed for 2036-11-01 through a mistyped date; they were not computed again and should differ by a per cent or so.)
- **It needs the error common to a night that the fit itself asks for**, 0.069 arcsec: at 0.02 the region is 0.156, at 0.067 0.195; it would reach 0.2 at about 0.072 arcsec.
- **It needs nearly every night**: with any one of 10 of the 19 nights left out it is over 0.2 (worst 0.268, without 2015-11-18; best 0.158). The 22 positions sent alone give 0.212; 2014 alone 0.58.
- Each night left out is foretold by the rest: 19 of 19 inside the 99 % region.
- A third season would settle it. None of the survey's nights holds X011 on a chip after 2015: it leaves the field.

## Brightness

V comes from g, r, i and z stacks with assumed colours (g-V 0.45, r-V -0.30, i-V -0.60, z-V -0.78), which the check took as typical of bodies beyond Neptune from recall, unchecked against a source: found nights give 24.7 to 25.4, median 25.2. The colours were not measured: if X011's differ, so does V.

## Who else could know

The survey's own team has the same images. X011 is not in its three published tables. What it has not published cannot be known from here.

## Another body

One more body of that work, followed through one season of 2016 only, has no orbit and is not reported; it is not in this entry.
