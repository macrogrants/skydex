---
parent: j0509-2054-vanishing-binary-companion
id: 72-minute-cycle
title: The vanished star had a 72.29-minute cycle, went dark within eight days in autumn 2017 and is still off
kind: follow-up
author: Haden Wasserbaech (@spartanhaden)
date: '2026-12-26'
summary: From 2010 to 2017 the star brightened and faded every 72.2855 minutes; four surveys each show it when searched alone. ATLAS saw it at full light on 27 September 2017 and dark on 5 October, with no return up to 23 December 2026. A faint blue source is left at its place.
reproduce:
  command: cd findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/ && uv run --with numpy python atlas_check.py && uv run --with numpy python drift.py && uv run --with numpy python period.py
  files:
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/README.md
    label: What each file is, and how the numbers were obtained
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/measurements.csv
    label: All measurements used for the cycle
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/period.py
    label: Recomputes the period and its tests
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/drift.py
    label: Tests whether the cycle keeps perfect time
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/numbers.json
    label: Output of period.py
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/atlas.csv
    label: 5,003 ATLAS exposures, 2015 to December 2026
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/atlas_check.py
    label: Dates the switch-off and looks for a return
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/decam.csv
    label: The star in 48 DECam frames, 2014 to 2026
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/later_looks.csv
    label: WISE and SPHEREx after the switch-off
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/make_figure.py
    label: Draws the figure
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/prepare.py
    label: How the table was made (needs the raw data)
  - path: findings/followups/j0509-2054-vanishing-binary-companion/code/72-minute-cycle/fit_pair.py
    label: Second DECam measurement with planted stars (needs the raw data)
  data_inputs: Gaia DR4 epoch photometry; Pan-STARRS1 DR2 detections (MAST); AllWISE and NEOWISE single exposures, SPHEREx (IRSA); ATLAS forced photometry on difference images; DECam frames (NOIRLab Astro Data Archive)
images:
  figure: findings/followups/j0509-2054-vanishing-binary-companion/assets/72-minute-cycle/figure.webp
  figure_caption: 'Top two: Gaia and WISE measurements folded on 72.2855 minutes, two cycles shown; WISE sees both stars as one, and its wave is gone after the switch-off (grey). Third: ATLAS exposures in autumn 2017; the grey band runs from the last bright night to the first dark one. Bottom: the star alone by year, fainter downwards; DECam i and z frames and two g and r frames in poor seeing are in decam.csv but not drawn.'
evidence:
- label: Cycle
  value: 72.2855 ± 0.0001 minutes on average (639 measurements, 2010 to 2017)
- label: Each survey searched alone
  value: Gaia 72.2852 ± 0.0002, Pan-STARRS 72.2858 ± 0.0001, WISE 72.2855 ± 0.0001, ATLAS 72.2852 ± 0.0002 minutes
- label: Drift
  value: maxima wander by up to 0.09 of a cycle; a real change of period is not established
- label: Went dark
  value: between 2017-09-27 14:08 and 2017-10-05 12:02 UT (ATLAS)
- label: Still off
  value: no return in ATLAS up to 2026-12-23; off in 22 DECam frames, 2017-12-06 to 2026-04-05
- label: Left at its place
  value: g 23.2 to 23.3, r 23.6 to 23.7; z fainter than 23.6 (2 sigma)
---

## Findings
Jacob West-Roberts found that this star switched off in late 2017.

- **A 72-minute cycle.** Every 72.2855 minutes the light swung, on average, between about half and one and a half times its mean. Gaia, Pan-STARRS, WISE (3.4 micron) and ATLAS each give this as their best period, to 0.001 minutes, in a search from 12 minutes to 10 hours. Alone, each of the last three has near-rivals set by the daily or half-yearly gaps in its data (for WISE, only 0.02 minutes away), but none of these is strong in all four. The 26 DECam points follow the cycle, and all five agree in phase to 0.05 of a cycle.
- **Not quite regular.** With one constant period, the maxima wander by up to 0.09 of a cycle. A period that shortens by 0.009 ± 0.002 seconds a year fits better, as WISE alone and the others without it both show. But this rests on the data of 2010 and 2011: without them no change can be measured (+0.0015 ± 0.0079). The preference is 5 sigma if any other wander is random from one block of data to the next, but only about 2 if the maxima drift slowly, as a moving bright spot could make them. So we do not claim a real change of period.
- **Dark within eight days.** On 27 September 2017 ATLAS saw the star at its usual light (four exposures, 154 ± 35 microJy). On 5 October four exposures average 5 ± 19, where about 190 was usual at those points of the cycle.
- **Still off.** ATLAS shows no return up to 23 December 2026. The strongest of 144 monthly averages is 2.4 sigma, and nine in ten limit a return to less than 15 percent of the old light (2 sigma). ATLAS is measured against its own average since the switch-off, so it shows only changes; that the star is truly dark comes from DECam, which finds a faint blue source there in 2018 and in 2025-26.
- **Perhaps not the first time.** Palomar plates of 24 October 1955 show no more light than the partner gives; USNO-B1.0, measured from the same plates, agrees.

| Ruled out | Why |
|---|---|
| Chance | None of 200 shuffles of any of the four surveys gave as strong a peak |
| The partner, or an instrument effect | The partner shows no such wave in Gaia (0.009 ± 0.004 of its light, against 0.50); the WISE wave ends with the star |
| A normal star feeding a white dwarf on an orbit of twice the cycle (144.57 minutes) | At about 1.5 kpc it would be about 2 mag brighter than our limit in the z filter |

## Limits
- We do not know what the cycle is: the orbit, half of a 144.57-minute orbit, or the spin of a white dwarf in a longer orbit. Alternate cycles look alike to about a tenth of the wave, but so would two equal humps.
- An orbit of 72.29 minutes would be below the roughly 80-minute minimum of ordinary hydrogen-fed white dwarfs; one magnetic system is known with an even shorter orbit (Gaia19bxc, 64.42 minutes: Kato 2022, Galiullin et al. 2025). 144.57 minutes would be an ordinary length, but then the star that feeds the white dwarf would have to be unusually faint (see the table).
- The parent entry's reading, a magnetic white dwarf that stopped feeding, fits the pulsed infrared light but is unproven without a usable spectrum.
- Short returns between ATLAS exposures, or in its seasonal gaps, would be missed. The last SPHEREx visit (August 2026) is 27 ± 6 microJy above the partner, 8 percent of the old infrared light; ATLAS saw nothing then (0.4 ± 4.3 percent), so this may be calibration.

## Already known
Gaia DR4's automatic table `vari_classifier_feature` lists this frequency (19.92108 cycles a day) without comment. Three lists of variables have the star: Heinze et al. 2018 (class "dubious", another period), Mowlavi et al. 2021 and Petrosky et al. 2021 (no period). We found no other report of the cycle in VizieR with VSX (23 December 2026), ADS, arXiv, Zenodo, GitHub or Skydex (26 December); SIMBAD was offline.

Measured by Haden Wasserbaech, working with Claude AI agents. Data: Gaia DR4 (ESA/Gaia/DPAC); Pan-STARRS1 (Chambers et al. 2016; MAST); ATLAS (Tonry et al. 2018; Smith et al. 2020; Shingles et al. 2021); WISE and NEOWISE (Wright et al. 2010; Mainzer et al. 2014) and SPHEREx (arXiv:2511.15823), via IRSA; DECam (Flaugher et al. 2015), Dark Energy Survey and programme 2025A-729671, via NOIRLab; Digitized Sky Survey (STScI); USNO-B1.0 (Monet et al. 2003); Best et al. 2018; Pecaut & Mamajek 2013.
