# WDJ1926-0034: what each file is, and details left out of the page

| file | content |
|---|---|
| `epochs.csv`, `atlas.csv` | Gaia, ZTF, Pan-STARRS1 and ATLAS measurements, barycentric times |
| `check_period.py`, `check_atlas.py` | the 298.31-second cycle and its shortening, from those two tables |
| `keck_exposures.csv` | the 20 Keck LRIS blue exposures of 2020-09-21 (60 s each), 3700 to 5105 Å: counts and errors for the star and for a brighter star on the same slit |
| `keck_exposure_times.csv` | archive file name, mid-exposure time (BJD, TDB), wavelength shift to add to the first column of `keck_exposures.csv`, barycentric correction |
| `model_lines.csv` | 16 pure-hydrogen model spectra (TMAP), smoothed to 4.2 Å |
| `check_spectrum.py` | gravity at 30,000 K, line velocities with controls, helium, shortest spin and orbit; writes `velocities.csv` |
| `check_blend.py` | tests a steady star next to a separate source without lines, with artificial spectra |
| `fit_grid.py` | temperature and gravity from the full model grid (download needed, see the file), tests, and the two check stars; writes `chi2_map.csv` and `temperature_by_phase.csv` |
| `check_star_spectra.csv`, `check_star_velocities.csv` | mean Keck spectra (2018-09-11) and velocities of high-gravity-BLAP-2 and -3 of Kupfer et al. (2019), reduced in the same way |
| `make_figure.py` | the figure of the spectra (`spectrum.webp`) |
| `keck_spectrum.csv`, `keck_fluxes.csv`, `measure_lines.py` | our first, rough reduction (blue and red arm), line widths, and the 298-second wave in the brightness of the exposures |

## Four analyses of the same spectra

All four are ours, made by AI agents: the raw Keck frames were reduced four times with separate code. C was not shown the results of the others. D was made on 2026-12-26, before the page was updated, and fits the whole stretch from 3760 to 5060 Å at once instead of single lines. All share the same 20 exposures and the same pure-hydrogen models (TMAP, grid 2), so they share the errors of those. The numbers on the page are chosen to cover all four. Only A can be rerun from this folder.

| | A (files here) | B | C (blind) | D |
|---|---|---|---|---|
| Temperature, K | 29,800 to 30,000 ± 600 | 29,800 to 29,900 ± 600 | 29,600 ± 600 | 29,900 ± 600 |
| log g | 5.41 to 5.45 ± 0.13 | 5.41 to 5.58 ± 0.13 | 5.53 ± 0.10 | 5.56 ± 0.11 |
| log g 7 or more is worse by (chi-square) | 133 to 138 | 110 to 138 | 207 | 179 to 218; 95 to 108 without the lines from H8 on |
| Velocity half-swing, km/s | 88 to 89 ± 20 | 81 to 91 ± 20 | 70 to 74 ± 19 | 88 to 89 ± 23 |
| Chance of such a wave in shuffled exposures | 0.0005 to 0.003 | 0.002 to 0.05 | 0.015 to 0.02 | 0.005 to 0.011 |
| Fastest away from us, cycles after light maximum | 0.72 to 0.77 | 0.75 | 0.74 | 0.71 |
| Bright half-cycle minus faint half, K | 4,700 to 4,800 | 4,600 | 3,500 (from a sine of half-swing 2,800 ± 800) | 3,200 to 3,500 |
| He I 4026 / 4471, Å | 1.4 / 1.0 to 1.1 (± 0.3) | 1.3 / 1.1 (± 0.3) | 0.9 / 1.0 (± 0.2) | 1.2 / 0.9 (± 0.2) |

- **Error of temperature and gravity.** Leaving out one group of lines moves the answer between 27,200 and 30,500 K and between log g 5.1 and 5.6. The two check stars come out 600 to 1,400 K hotter than published. Hence 29,500 ± 1,500 K and 5.4 ± 0.2.
- **Other models.** Models with a trace of helium give log g 5.3 to 5.5 (30,000 K, the coolest in that set). TMAP grid 4, tried at 30,000 K only, has weaker line wings and gives log g about 0.4 higher than grid 2, for this star and for both check stars. For the check stars grid 2 comes out within 0.14 of the published gravities, so grid 4 would miss them by 0.3 to 0.5. We therefore use grid 2. Even at log g 6.0 a spin of 298 s is too fast (limit 7 to 10 minutes). The white dwarf models of Koester (2010), 10,000 to 80,000 K and log g 7 to 9, fit worse by 183 or more.
- **Velocity.** C had set a limit of 1 percent for the chance in advance and missed it. The wave comes mostly from H-beta (179 ± 48 km/s) and the lines from H8 on (127 ± 42); H-gamma and H-delta together give 40 ± 32. With the period left free, A finds 301 s (2 percent of shuffled orders do as well) and B finds 321 s (23 percent). So the velocities agree with the light, but would not have found the period.
- **Temperature over the cycle.** In A, 2 of 200 shuffled orders give as large a difference; in B, none of 100; in D, 2 to 4 of 200; C did not run this test. The difference is real only if all the light is the star's (next section). For both reasons it is not used on the page.
- **Helium.** With the same method, log(He/H) is about -1.0 to -1.1 for this star and -1.8 to -2.2 for the two check stars (published: -2.2 and -2.0). Another set of models gives -0.3 for this star, so only "several times more helium than the check stars" is safe. Pietrukowicz et al. (2025) find that BLAPs with short periods, 3 to 8 minutes, have little helium (log(He/H) under -2) and those with longer periods mostly have much (-0.9 to -0.5). If the value here holds, this star breaks that pattern. The eight stars that Bradshaw et al. (2026) measured and class as radial-mode subdwarfs have -2.2 to -3.5. The nearest case we know is ZTF-sdBV8, which they class as an sdBVr star (many short pulsations at once): 7.3 minutes, -1.34. He II 4686 is not seen. The hydrogen fits leave the helium lines out. Models with 10 to 50 percent helium by mass lower log g by 0.1 to 0.2.
- **Light from a disc?** Lines from a disc would be broad. Broadening the model lines by 400 km/s fits worse by 15, by 600 km/s worse by 47. Adding featureless light of 25 percent of the star is worse by 15; 10 percent (worse by 4) is allowed and would lower the temperature to 28,000 K. H-alpha is in absorption (4.2 ± 0.9 Å, `measure_lines.py`) and no emission line is seen.
- **Which star.** The trace on the slit was matched to the Gaia positions of this star and two neighbours. The bright stars 4.8 and 5.1 arcsec away are off the slit. The 20 exposures show the 298-second light wave with its maximum 17 ± 9 s before the time ZTF predicts (6 percent of a cycle).

## A second source without lines?

The limits on spin and orbit hold for the star that makes the hydrogen lines. A steady hot star could in principle sit next to, or in front of, another source without lines (a spinning or accreting compact star, or a close pair) that carries the 298-second wave. The lines would then look weaker at light maximum because they are diluted, and not because the star is hotter. `check_blend.py` fits all 20 exposures one by one:

| Explanation | Chi-square |
|---|---|
| 1. The star changes temperature, 29,000 ± 3,500 K over the cycle | best |
| 2. Steady star, lineless light carries the whole wave | worse by 12 to 20 |
| 3. Steady star, lineless light carries about half of the wave | worse by 7 |
| Steady star, no extra light | worse by 18 |

- The range for explanation 2 covers a wave of 0.19 to 0.235 of the mean light and several colours of the extra light. The mildest cases have the colour that the wave itself has (0.49 mag in g, 0.42 in r). Of 400 artificial data sets made from explanation 2 in each of six versions, none favoured explanation 1 by as much as the real spectra; the most was 12, in the version where the real value is 20.
- With two half-cycles instead of single exposures and the full model grid, explanation 2 is worse by 7 to 23 and depends more on the colour of the extra light. Explanation 3 is worse by 1 to 5 there if the extra light has about the colour of the wave, and by 9 to 12 if it is flat in wavelength. The script for this version is not in this folder.
- Analysis D, with its own code and log g left free (5.0 to 6.0), finds explanation 2 worse by 11 to 28 (none of 150 artificial data sets in each of ten versions came as far) and explanation 3 worse by only 2 to 7.
- So explanation 2 is disfavoured, not excluded: one night, one family of models. Explanation 3 shows that the temperature change depends on the assumption that there is no lineless light. A line velocity that follows the cycle, if real, also speaks against explanation 2.

## Spin and orbit

A star breaks up when its spin period is under 2π √(R³/GM), and fills its Roche lobe when the orbital period is under about 0.35 days / √(mean density in g/cm³), unless the partner has much less mass. A very light partner could come closer, but never closer than the surface of the star, where an orbit takes as long as the break-up spin. With g = GM/R² both follow from log g and depend only weakly on the mass. We used 0.2 to 0.5 solar masses and log g 5.2 to 5.6: 15 to 38 minutes for the spin and for the closest possible orbit, 38 to 96 minutes for an orbit with a partner of similar mass. A spin of 298 s needs log g over 6.2 to 6.4, an orbit of 298 s with a partner of similar mass over 6.8 to 6.9. This concerns the star that makes the lines. Extra stars in wide orbits are not excluded.

## Distance

A star of 0.13 to 0.18 solar radii, as the period and gravity of a radial pulsator imply, would be 6 to 12 kpc away, depending on the dust and on the brightness correction used. The parallax in Gaia DR4 is 0.54 ± 0.40 mas; 0.08 to 0.17 would be expected.

## Period and gravity

For BLAPs, Pietrukowicz et al. (2025, arXiv:2404.16089) find log g = -1.14 log(period in minutes) + 6.30, with the four high-gravity BLAPs included. For 298.3 s this gives 5.51. Pulsation theory with the factors in Kupfer et al. (2019) gives 5.46 to 5.66 for the fundamental mode of a star of 0.17 to 0.6 solar masses, and about 0.2 less for the first overtone. We wrote both down before fitting the spectra. Hot subdwarfs that do not pulsate also have log g 5 to 6, so the agreement is a consistency check and not a proof.

## The cycle: numbers on the page without a script here

`check_period.py` and `check_atlas.py` give the period, its change and the ATLAS test. These numbers come from earlier runs whose scripts are not in this folder: the shuffled Gaia magnitudes (56), the test for 597 seconds (2.8), the wave of half the period (25), the 60 artificial ATLAS light curves (11), the stricter ATLAS cuts (5.3 sigma) and the random shifts between the surveys (12 percent).

- A repeat with new code on 2026-12-26 gave: shuffled Gaia magnitudes, at most 62 (real signal 96); 597 seconds, 3.4 (one in twenty random periods reaches 12.6); Gaia maxima 7 to 9 seconds early (3 to 14 at two sigma). The wave of half the period gave 22, and 6 of 3,000 random periods did as well. With the brightness of the Moon's cycle fitted too, none did; with nine outliers removed, 45 did. So the shape is probably, not certainly, different from a sine.
- Gaia alone: our first search gave a gain of 89, `check_period.py` gives 93, and a new check 96. The next peak, 66 to 69, is an alias: it falls to 12 when the wave is taken out. "Gain" is n ln(chi-square without the wave / chi-square with it).
- ATLAS: 11.5 sigma, and the 9.0, 7.2 and 5.3 on the page, use the formal errors. With errors scaled to the scatter we find 7.4 and Wolk's follow-up 7.2.
- The period shrinks by 8.8 × 10⁻¹² s per s, or 9.3 × 10⁻⁷ of its length a year. Of 29 BLAPs with OGLE periods about a quarter shrink and the others grow, typically by a few 10⁻⁷ a year and often irregularly (Pietrukowicz et al. 2025); those stars mostly have longer periods and lower gravity. CS 1246, a hot subdwarf with one radial pulsation of 372 s, first shrank and may now grow (Hutchens et al. 2017, arXiv:1712.02392).

## Rights

The model spectra are not ours: TMAP (Werner & Dreizler 1999; Werner et al. 2003; Rauch & Deetjen 2003), through the SVO theory server. `model_lines.csv` holds only smoothed pieces of 16 of them, so that the check can be repeated.
