# Files

| File | What it is |
| --- | --- |
| `check.py` | Works out the quoted numbers from the tables below and writes `numbers.json` (numpy, under a minute) |
| `sample_1.csv` | First analysis: 266 stars, one line each |
| `sample_2.csv` | Second analysis: 571 stars, 258 of them also in the first |
| `other_masses.csv` | 225 stars left out because the companion is outside the mass range: 41 of the first analysis, 184 of the second |
| `fast_rotators.csv` | 149 ordinary stars with a TESS period under 2 days within 200 pc, the check on active stars |
| `far_stars.csv` | 217 stars at 465 to 729 parsecs with Gaia's own rotation period; ZTF period where a clear one was found (65) |
| `ztf_check.csv` | 100 nearer stars with both a ZTF and a TESS period |
| `braking.py` | The braking law. `python braking.py` tests it on the Sun |
| `weigh.py` | Weighs and dates the white dwarfs of `sample_1.csv` again; needs the Montreal tables, which are not attached |
| `make_figure.py` | Draws the figure (numpy, matplotlib) |

Columns: `distance_pc`; `G` as observed; `reddening` = E(B-V), `extinction_V` = A(V); `colour`, `abs_G`, `abs_FUV` = BP-RP, absolute G and absolute far-ultraviolet (AB) magnitude, all corrected for dust; `FUV_err`; `abs_FUV_limit` = faintest absolute magnitude GALEX could have seen; `orbit_d` = orbital period in days; `gamma` = size of the light-centre orbit in au divided by the orbital period in years to the power 2/3 (GAMS catalogue); `ms_offset` = absolute G minus that of the main sequence at the same colour (negative: brighter); `host_mass`, `wd_mass` in Suns; `age_myr` = cooling age of the white dwarf in million years; `period_d` = rotation period from TESS (TARS table 2) in days; `tars_doubled` = 1 if TARS doubled the period; `tars_possible_binary` = 1 if TARS flags a possible binary; `tess_neighbours` = other stars TARS counts in the TESS light; `eclipsing` = 1 if the star is in the Gaia DR4 table of eclipsing binaries (`vari_eclipsing_binary`) or carries an eclipsing, ellipsoidal, reflection or nova-like type in VSX (VizieR copy of 2026-10-18, within 2 arcsec); `wd_neighbour_arcsec` = distance to a separate Gaia DR4 source within 3 arcsec that could be a white dwarf at the same distance (absolute G 8 to 14 at the star's distance, BP-RP below 0.7 or not measured, parallax within 4 errors or not measured).

# How the stars were chosen
The two analyses use the same public data: Gaia DR4 orbits, GALEX, the TESS periods of TARS and the Montreal models. They differ in code, cuts, star masses and dust. Every shared star has the identical TESS period in both. The 313 stars that only the second has are the closest thing here to an independent check.

| | First analysis | Second analysis |
| --- | --- | --- |
| Orbits | GAMS catalogue of Gaia DR4, period over 30 d, significance 7 or more, not marked as blended | Gaia DR4 `nss_two_body_orbit`, period over 30 d, parallax over 10 times its error, without the type OrbitalPoorlyConstrained |
| Star | BP-RP from 0.7 (dust removed), dwarf, absolute G fainter than 4.4 | BP-RP from 0.7 (dust removed), within -1.3 and +0.8 mag of the main sequence |
| Far ultraviolet | GALEX within 3 arcsec, absolute magnitude under 13, 2 mag or more above ordinary stars, error under 0.2 mag | the same without the limit on the error |
| White dwarf | 0.47 to 1.0 Suns | 0.45 to 1.3 Suns |
| Distance | under 505 pc | under 520 pc |
| Star mass from | the catalogue's masses, averaged by brightness | Pecaut & Mamajek 2013 |
| Dust | map of Schlegel et al. 1998 times 0.86 (Schlafly & Finkbeiner 2011), reduced for nearby stars | extinction given in the TARS table |

The second analysis fixed its cuts and its statistic before any rotation period was looked at. The first had not fixed limits for the TESS comparison beforehand; its limits had been written for Gaia's rotation periods.

"Colour removed" means that the ranks of period and age were each fitted against the rank of colour (a line in the first analysis, a parabola in the second) and the leftovers compared.

# What happens with other cuts
- Lighter companions. The second analysis found 755 far-ultraviolet-bright stars with a TESS period; 571 have a companion in the mass range fixed beforehand. The 183 with a companion up to 0.45 Suns show no trend (-0.05 with age, -0.16 with far-ultraviolet brightness), and all 755 together give +0.34. In the first analysis the 41 stars under 0.47 Suns give +0.37, and all 307 give +0.50. The 183 look like a different mixture: median eccentricity 0.34 against 0.12, and typically 0.45 mag further up from the main sequence. Third stars explain at least part of it, see the next section.
- Heavier stars. The 92 stars of the second analysis with absolute G of 4.4 or brighter (1.05 to 1.46 Suns) give +0.14 (p = 0.19). Without them the second analysis gives +0.66 (479 stars). That cut was fixed for the first analysis only.
- With a line in place of the parabola the 571 stars give +0.49.
- The 487 stars up to 1.05 Suns of both analyses pooled (values of the first where both have the star) give +0.66 with a line. This pooling was done afterwards.
- Without stars that share their TESS light with a neighbour: +0.59 (492 stars). Without periods that TARS doubled: +0.66 (451 stars).
- Among the faintest companions (absolute far-ultraviolet magnitude 12 to 13, 144 stars) there is no trend (-0.03). These cover a narrow range of ages.

# Third stars
Added on 2026-12-26, after the results were known.

- An eclipsing pair inside the Gaia orbit has a TESS period that is an orbit, not a rotation, and can shine in the far ultraviolet by itself. A white dwarf 1 to 3 arcsec away falls into the same GALEX source, although the Gaia orbit belongs to another companion.
- Among the 183 stars with companions up to 0.45 Suns, 18 are listed as eclipsing (13 in Gaia DR4, 5 only in VSX) and 14 have a white-dwarf-like neighbour within 3 arcsec (chance would give one or two, judged by the ring from 3 to 6 arcsec). For 8 of the 14 the neighbour's own parallax is measured to better than 20% and fits within 4 errors. Without these 32 stars there is still no trend (+0.07, p = 0.4, 151 stars). White dwarfs closer than about 1 arcsec would not show up separately, so more third stars are likely, but we have not shown that.
- Among the 92 stars above 1.05 Suns, 8 are listed as eclipsing (7 in Gaia DR4, 1 only in VSX), with periods of 0.31 to 0.72 days that TARS reads as rotation. Without them the correlation is +0.30 (p = 0.006, 84 stars).
- Up to 1.05 Suns the flags touch 16 of 487 stars, and none of these is in the Gaia DR4 table. Nine carry a VSX type, mostly set by automatic classifiers; for five of these the VSX period is twice the TESS period, so one of the two is wrong or the star is a close pair. Without the 16 the correlation goes from +0.66 to +0.67.
- The fastest stars up to 1.05 Suns (period under 0.35 days, 52 stars) have companions of 0.53 to 0.62 Suns (middle two thirds) and a median eccentricity of 0.10, like the rest. If their periods came from hidden close pairs, the companion masses would scatter.

- TYC 1783-665-1 (Gaia DR4 110827340403809280, only in `sample_2.csv`) has an orbit of 340 days in Gaia DR4, but Garbutt et al. (2024, MNRAS 529, 4840) list it with a spectroscopic orbit of 18 days from Gaia DR3. Either it has a third star or one orbit is wrong. It carries no flag here, and we did not search for other cases of this kind.

# What to watch out for
- TARS estimates that 93% of its periods are rotation periods. It flags 550 of the 571 stars as possible binaries; they are binaries, and 81% of the ordinary Gaia orbit stars carry the flag too.
- Ages: 95% of the stars have a white dwarf younger than 324 (first) and 362 million years (second). Ten are older than 400. Nothing is shown for older ones.
- In the table of the entry, the cell for colour 1.0 to 1.5 over 200 million years reads 3.0 and 6.2 days. The shared stars have the same periods; the stars that only the second analysis let in turn more slowly, and the spread is wide (middle half 1.5 to 5.8 and 2.4 to 7.8 days).
- Of the 313 stars found only in the second analysis, 155 were never looked up in ultraviolet in the first: its list of GALEX fields lacked the places of 130, and 25 had an orbit significance under 7. The other 158 failed its stricter cuts.
- Star masses above 0.85 Suns differ by about 3% between the two analyses.
- ZTF periods: strongest peak between 0.1 and 5.5 cycles per day, without 0.02 around whole cycles per day. 73 of 100 agree with TESS within 5%; the others are mostly one-day aliases.
- `far_stars.csv`: this set was meant as a test of the braking law with limits written down in advance (465 to 575 pc, then beyond 575 pc). The first part passed. The second failed on the ratio of observed to predicted period. That ratio was worked out with an uncorrected constant (next section), so neither verdict is used here.

# The braking law
- The law needs a starting period, which it does not predict. `check.py` tries 14 starts from 0.1 to 2 days and keeps the one with the least scatter. This was done after seeing the data.

| Star mass | Best start, days (both analyses, `chi` 10 and 14) | Scatter in log period | Scatter with one period for all ages |
| --- | --- | --- | --- |
| under 0.65 Suns | 0.15 to 0.3 | 0.24 to 0.31 | 0.25 and 0.33 |
| 0.65 to 0.85 | 0.25 to 0.6 | 0.33 to 0.35 | 0.47 and 0.51 |
| 0.85 to 1.04 | 0.8 to 1.2 | 0.22 to 0.25 | 0.33 and 0.32 |

- For the lightest stars the law does hardly better than one fixed period. Started at 0.3 days it misses the heaviest stars (scatter 0.32 to 0.55). An earlier draft called that a failure of the law; it was the choice of start.
- Matt et al. (2015) used moments of inertia 1.5 times too large (erratum 2019, ApJL 870, L27). With true ones the torque constant is 6.3e30 erg (Breimann et al. 2021, arXiv:2103.13410). An early version of this work used the uncorrected 9.5e30, which would give the Sun a rotation period of 36 days; that version is not used. The erratum itself was read only in its abstract.
- The point where magnetic activity stops growing with spin (`chi`) is 10 in the paper, which quotes 10 to 15 from other work. Radii, moments of inertia and temperatures in `braking.py` are rounded values typed in by us.

# Could active stars or chance matches do it?
- Fast-turning stars make far-ultraviolet light of their own. `fast_rotators.csv` holds 149 ordinary stars in Gaia orbits (light companion, TESS period under 2 days, within 200 pc). GALEX sees 60. One is brighter than absolute magnitude 13; at 8.4 it is far brighter than the rest and probably has a hot companion of its own. The next is at 13.4. Out to 300 pc (327 stars, not attached) two more stand at 12.6 and 12.9 and could be either.
- None of 148 still allows about 2% (95% limit). The second analysis searched 2,747 ordinary stars with periods under 2 days, so some tens of active stars between 12 and 13 cannot be excluded by this count. They cannot make the trend: with companions brighter than 12 it is +0.57 (234 stars) and +0.59 (427 stars).
- Chance matches (not in `check.py`, table not attached): positions moved by 45 arcsec gave 1 false candidate among 12,000 stars, where the true positions give 135. Moved by 60 arcsec, with the first analysis's cuts, 1 against 224.
