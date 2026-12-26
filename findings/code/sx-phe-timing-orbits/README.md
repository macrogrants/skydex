# Forty pulsating stars with a repeating delay: what each file is, and details left out of the page

| file | content |
|---|---|
| `orbits.csv` | the 40 stars, one line each (columns below) |
| `sample.csv`, `apply_rule.py` | all 131 stars that could be timed, and the rule |
| `timing.py` | the timing method; `python timing.py j1712_ztf.csv 3625.32` searches one star, `drift` at the end adds a steady change of the beat |
| `j1712_ztf.csv`, `j1611_ztf.csv` | two ZTF light curves; `time` is BJD (TDB) minus 2,459,500, `set` numbers the ZTF objects (each has its own zero point) |
| `get_ztf.py` | fetches any other star in the same format |
| `gaia_visits.csv`, `check_gaia.py`, `gaia_check.csv` | Gaia DR4 G magnitudes visit by visit, turned into BJD (TDB); the check against ZTF and its result |
| `two_clocks.py`, `two_clocks.txt` | ZTF J161109.33+554051.9: pulsation and close binary timed together; full output with 300 random draws |
| `second_beats.py`, `second_beats.csv` | the 23 stars with a second pulsation |
| `check_velocities.py`, `desi_velocities.csv` | test of the orbits with DESI velocities; `light_mag` is the star's brightness change at that moment from the ZTF wave in g |
| `make_figure.py` | the figure |

**Columns of `orbits.csv`.** `pulse_s` the beat; `orbit_d` the period of the delay; `delay_s` half of its full swing in seconds; `cos_s`, `sin_s` the delay as cos_s cos(2 pi t/P) + sin_s sin(2 pi t/P); `least_mass_for_1_sun` the least companion mass for a star of 1.0 Sun; `speed_km_s` how fast the star should move towards and away from us at most, if the delay is a round orbit; `strength` the drop in chi-square; `next_strength` the next best period outside the yearly aliases; `year_alias_strength` the best period inside them; `drift_used` the steady change of the beat in the listed fit (zero for 38 stars), `drift_if_fitted`, `e_drift` and `chi2_drop_drift` what a fit with such a change gives, in seconds of delay per (1000 days) squared; `gaia_above_3_sigma` and `second_rhythm_above_3_sigma` whether each star is also supported on its own.

## How the stars were chosen
Variables in the AAVSO index VSX (copy of 2026-10-18) of type SXPHE, HADS or DSCT, period 0.0286 to 0.0500 days, listed magnitude 14.8 to 19.2, north of declination -20. A random 45 were first measured for another purpose; 43 had enough ZTF points. Many showed delays, so a rule was written down, and then 100 more were drawn at random; 88 could be timed. The 15 of 88 are the clean count; the 12 of 43 suggested the rule. The 131 beats run from 48.8 to 72.0 minutes. About 350 stars of the same list have not been looked at.

**The rule** (`apply_rule.py`): strength above 60 and above 2.5 times the next best period, the change in the wave's size at that same period below 0.15 of it (`strength_in_size`), period 20 to 1,000 days and not within 1/2800 per day of one year, first and second half of the data within 3 sigma of the common delay. "Next best period" leaves out the two yearly aliases, 1/P +- 1/365.25 per day (each +- 0.0006 per day): ZTF sees a star for only part of the year, so every real delay casts such copies. This was part of the rule from the start.

- With the aliases counted, eight of the 40 would fall below 2.5 (compare `strength` with `year_alias_strength` in `orbits.csv`). The closest case is ZTF J124307.62+440236.9: 269 days against about 1,000 days. In seven of the eight Gaia's delay is in step at the listed period and not at the strongest alias; for ZTF J155510.09+452648.7 Gaia cannot tell.
- Thirteen stars fail only the clause about one year. They are listed because Gaia confirms them as a group.
- `sample.csv` comes from our first program, `orbits.csv` from `timing.py`, so sizes, periods and strengths differ slightly.

**Counted again.** On 26 December 2026 an AI agent wrote a new program and ran it on the raw ZTF light curves of all 131 stars. It passes the same 40 stars and one more, ZTF J160158.74+330710.0 (148 days, about 100 s), which misses the rule in `sample.csv` by a hair (`late_off_sigma` 3.04). For the 40, periods and delays agree with `orbits.csv` within 0.4 of the listed errors. Its shifted-leftovers control passes 0 of 131.

**The other 91 stars are not all steady.** Eleven have strong slow delays (strength above 200) with best periods of 1,300 to 4,000 days, too long for the rule and for our data. The rule also misses real cases: in ZTF J175345.90+372114.1 a separate analysis found a delay of 113 s every 232 days on top of a large steady drift.

## Controls
- The same search in the size of the wave instead of its timing, and with the leftovers shifted in time: 0 of 131 pass.
- Planted clocks: 81 each with plain noise, a steady change of the beat, and an orbit of 1,500 to 6,000 days: none pass. Of 243 clocks that wander at random (30 to 200 s), 3 pass, with periods of 727 to 889 days. So a long period deserves the most doubt. ZTF J165541.33+371937.4 (836 days) is the only one above 520 days, Gaia says nothing about it, and it is the least certain of the 40.
- Not excluded by any test here: a star that slowly changes its size or density as a whole. All its periods would change by the same fraction, so all its rhythms would be late by the same number of seconds, as in an orbit. Velocities would settle this.
- Planted orbits with a 0.5-Sun companion (star of 1.0 Sun, 100 to 900 days, random tilt): 80 of 168 are found, 59 of 168 when periods near one year are left out. So the true number of stars with such companions is higher than the number found.
- A separate analysis by an AI agent that was given only four star names and the question (its own ZTF download from IRSA, its own code) found the same delays: 178.8, 286.2, 167.7 and 199.7 days for J161109, J174143, J180109 and J154802. In those four the size of the wave changes by less than about 2% at the delay period; two close rhythms beating would change it by 14 to 34%.
- In all 40 stars the wave's size changes at the delay period by less than a third of what two beating rhythms would give. The largest share is 0.24 +- 0.11 in one recount and 0.31 +- 0.08 in another (largest change 5 to 6%).
- Not covered by the size test: three evenly spaced rhythms, as in a slowly turning star, can shift the timing without changing the size. The star would have to turn once in a few hundred days, and the second rhythms would not shift by the same number of seconds.

## Gaia
The Gaia times (2014 to 2020) are converted from TCB to TDB. `check_gaia.py` keeps the ZTF orbit period and fits Gaia's own beat, wave and delay. "Along" is the part of Gaia's delay in step with ZTF, "across" the part a quarter turn off, which should be zero.

- Along: 0.96 +- 0.02 of the ZTF size, chi-square 46 for 40 stars. Above 3 sigma in 33 of the 40. The others rest on ZTF: ZTF J180758, MGAB-V1176, ZTF J170246, J155510, J174337, J180525 and J165541. Six of these seven have a second beat that shifts alike above 3 sigma; MGAB-V1176 has not.
- Across: chi-square 122 for 40, and 72 when the error of the ZTF period is carried back over four years. That is still too large. Either the listed errors are too small or round orbits are too simple. The worst is ZTF J154802.28+301958.7 (-40 +- 9 s).
- `python check_gaia.py blind` searches Gaia alone: the ZTF period is on top in 27 of 40, by chance about 2.
- The new program of 26 December, starting from the raw Gaia tables, gives 0.95 +- 0.02, chi-square 45, 33 stars above 3 sigma, and 26 of 40 in the search of Gaia alone.
- None of the 40 stars is in the orbit, acceleration or eclipsing-binary tables of Gaia DR4 (asked on 26 December 2026), and Gaia DR4 gives no valid velocity for any of them.

## Steady change of the beat
A fit with a steady change is better by more than 15 in chi-square in four stars. In two of them Gaia's earlier times follow the drift measured with ZTF alone (one beat through both data sets), and the listed orbits include it:

| star | drift, s per (1000 d)^2 | Gaia's chi-square without and with it | in `orbits.csv` |
|---|---|---|---|
| ZTF J161109.33+554051.9 | -120 +- 7 | 177 and 78 for 80 visits | included |
| ZTF J150113.38+174552.4 | -70 +- 18 | 199 and 92 for 77 visits | included; the delay grows from 165 to 186 s |
| ZTF J115044.31+591724.6 | -95 +- 16 | 722 and 658 for 105 visits | not included; it would move the period from 377 to about 380 to 385 days |
| ZTF J175517.62+211547.6 | 45 +- 9 | 1,351 and 1,379 for 159 visits | not included |

## ZTF J161109.33+554051.9
- Second signal: 3.166 hours, half-swings of 30, 39 and 41 mmag in g, r and i, sharp dips and broad tops. A pulsating star of this type swings less in red light, not more. We read it as a close binary of near contact with two almost equal dips per 6.332-hour orbit.
- Each clock gets its own delay and its own steady drift. Without any drift chi-square is 276 higher.
- Outer orbit 178.9 +- 0.2 days; pulsation 197 +- 6 s; binary 206 +- 37 s opposite to it and 44 +- 41 s across. Mass of the pulsating star over that of the binary: 1.04 +- 0.19. If the pulsating star has 1.0 Sun, the binary has at least about 1.0 in total.
- The binary's clock was tested for the opposite delay after the signal had been seen in the leftovers. At the pulsation's period its delay has a chi-square drop of 31.4; with the leftovers of each night given random signs, the highest of 300 draws is 13.3. Searched over all periods of 20 to 3,000 days it is strongest at 182 days (33.1; highest of 300 draws 31.0). The same delay as the pulsation is worse than the opposite one by 117 in chi-square, a steady clock by 31.
- Separate fits of ours, with other code or without the drift, gave 178.8 to 179.3 days, 196 to 204 s for the pulsation, and 170 to 255 s (errors 30 to 70 s) for the binary.
- The outer period is not far from half a year. The best alias, near 353 days, has half the strength, and Gaia, which has no yearly gap of the ZTF kind, agrees with 179 days.
- There may be some eccentricity (about 0.2, 2 to 4 sigma in different fits); it is not claimed.
- Gaia cannot test the binary's delay: its own error is about 110 s or more. The new program of 26 December gives the same result from ZTF: 178.93 +- 0.19 days, 197 +- 6 s, and the binary 207 +- 37 s the opposite way.
- **Open question.** The binary's clock seems to drift the same way as the pulsation (-224 +- 57 s per (1000 d)^2, noticed only after the drift of the pulsation). If both clocks share one drift, the whole triple is being pulled by something further out. This needs its own test and is not claimed.

## Second beats
Second rhythms of five of the 40 stars (J115044, J124307, J135806, J165541, J172639) were already listed by Jia et al. (2024), who searched ZTF for stars with several rhythms; that paper does not treat delays or companions.

In `second_beats.csv` the second beat is late by 0.99 +- 0.03 of the main delay over 23 stars (chi-square 32 for equal, 1,034 for a steady second beat); without ZTF J165541, which carries about a third of the weight, 1.02 +- 0.04. The same delay fits better than none in 20 of the 23; J170108, J180109 and J115044 cannot tell. One by one, the second beat's delay is above 3 sigma in 15. The other 17 stars show no second pulsation strong enough to time.

## Velocities
**SDSS** has spectra of 13 of the 40 stars (2002 to 2025), nearly all classed A; the ten with fitted values have 7,300 to 8,100 K and few metals ([Fe/H] -1.1 to -2.3). Velocities run from +3 to -440 km/s, so several are halo stars. Two stars have two dates: ZTF J160910.55+462315.1 with -241 +- 6 km/s (2002) and -206 +- 3 km/s (2009), and ZTF J124307.62+440236.9 with a second spectrum of poor quality. The orbit of the first would allow a difference of up to 19 km/s and the pulsation adds a few, so two values from different surveys settle nothing.

**DESI DR1** has 37 single exposures of 15 of the 40 stars (January 2021 to June 2022; stellar catalogue v1.0, Koposov et al. 2025), with 7,200 to 8,000 K and [Fe/H] -1.3 to -3.0. Together SDSS and DESI cover 19 stars. Four stars have more than one good DESI exposure, 26 in all (`desi_velocities.csv`).

We wrote down a test before opening these 26 velocities (`check_velocities.py`): each star has its own constant; s times the speed predicted from the timing, and the pulsation taken from the ZTF light wave, are common to all. s should be 1 for real orbits and 0 without them. We had also set that an error of s above 0.33 means no answer.

- s = 2.0 +- 0.5, so by our own limit there is no answer. Orbits with random phases do as well in 27% of 2,000 tries.
- The pulsation is clearly seen: 92 +- 7 km/s per magnitude.
- Nearly all the pull comes from six exposures of ZTF J161109.33+554051.9 within 27 days (s = 2.7 +- 1.0). They change in the predicted direction but by more than predicted.
- The 2.3 km/s added to each error was chosen afterwards, so that chi-square is about 1 per free point.

DESI acknowledgement: This research used data obtained with the Dark Energy Spectroscopic Instrument (DESI). DESI construction and operations is managed by the Lawrence Berkeley National Laboratory. This material is based upon work supported by the U.S. Department of Energy, Office of Science, Office of High-Energy Physics, under Contract No. DE-AC02-05CH11231, and by the National Energy Research Scientific Computing Center, a DOE Office of Science User Facility under the same contract. Additional support for DESI was provided by the U.S. National Science Foundation (NSF), Division of Astronomical Sciences under Contract No. AST-0950945 to the NSF's National Optical-Infrared Astronomy Research Laboratory; the Science and Technology Facilities Council of the United Kingdom; the Gordon and Betty Moore Foundation; the Heising-Simons Foundation; the French Alternative Energies and Atomic Energy Commission (CEA); the National Council of Humanities, Science and Technology of Mexico (CONAHCYT); the Ministry of Science and Innovation of Spain (MICINN), and by the DESI Member Institutions: www.desi.lbl.gov/collaborating-institutions. The DESI collaboration is honored to be permitted to conduct scientific research on I'oligam Du'ag (Kitt Peak), a mountain with particular significance to the Tohono O'odham Nation. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the U.S. National Science Foundation, the U.S. Department of Energy, or any of the listed funding agencies.

## Limits of single stars
- Stars with many beats (for example J155510 and J180758) have larger true errors than listed, because `orbits.csv` fits one beat only. ZTF J155510.09+452648.7 also has a Gaia RUWE of 3.4, which such a small orbit at its distance would not explain.
- V0432 Boo is star NH 35 of the globular cluster NGC 5466 (Jeon et al. 2004), a crowded field.
- No eccentricities are given.
- Orbits from pulse timing can be wrong: the black hole claimed in this way around the pulsating star BE Lyncis was refuted (Nagarajan et al. 2026, arXiv 2601.22071); the authors think that its beat simply wanders.
