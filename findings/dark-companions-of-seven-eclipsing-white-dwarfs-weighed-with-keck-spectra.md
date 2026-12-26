---
id: dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra
name: "Dark companions of seven eclipsing white dwarfs, weighed with public Keck spectra"
batch_count: 7
short_description: "Keck spectra weigh the dark companions of seven eclipsing white dwarfs: about 50 to 70 Jupiters, probably brown dwarfs"
subtitle: "orbits from 83 minutes to 4.8 hours · three more pairs with an upper limit · about 16 such pairs within 100 parsecs"
claim: "The swing of the white dwarf in public Keck spectra gives the dark companions of seven eclipsing white dwarfs a weight between about 50 and 70 Jupiters. Each of the seven is probably a brown dwarf (81 to 97%, our own estimates); that all seven are has a chance of only about 55 to 67%. Periods and eclipse times come from the public list of J. van Roestel, and five of the seven companions had been named as brown dwarf candidates by others before. We found no earlier report of a measured speed of these white dwarfs, or of a weight that follows from it. Five other pairs have a published answer: in four the swing agrees within the errors, which are large in two; two of these four failed in a second data set. In the fifth, a magnetic white dwarf, the line of the companion is 7% too fast. From published pairs and these, about 16 such pairs with orbits of 1 to 12 hours should live within 100 parsecs of the Sun (68% range 10 to 25, at least about 6). Two are known there, and a third lies just outside."
claim_type: measurement
status: candidate
kind: white-dwarf-brown-dwarf-binaries
uat:
  - White dwarf stars
  - Brown dwarfs
  - Eclipsing binary stars
  - Radial velocity
moving: false
discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-26"
viewer: figure
coords:
  ra_deg: 207.738862
  dec_deg: 25.931639
  epoch_mjd: null
identifiers:
  - "Gaia DR4 1450496114687715968"
  - "Gaia DR4 1178961307207633920"
  - "Gaia DR4 955404243657681920"
  - "Gaia DR4 4301778014627043584"
  - "Gaia DR4 836510989033113472"
  - "Gaia DR4 1181968643308319104"
  - "Gaia DR4 3070712053964938624"
  - "Gaia DR4 2513989906200756480"
  - "Gaia DR4 2989388566201582848"
  - "Gaia DR4 2739033964740707328"
  - "ZTF J1350+2555"
  - "ZTF J1434+1133"
  - "ZTF J0626+3748"
  - "ZTF J1949+1000"
  - "ZTF J1100+5210"
  - "ZTF J1458+1313"
  - "ZTF J0804-0215"
  - "ZTF J0217+0248"
  - "ZTF J0508-1225"
  - "ZTF J0003+0152"
  - "Zenodo doi:10.5281/zenodo.25649660"
images:
  cutout: null
  figure: "findings/assets/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/figure.png"
  figure_caption: "(a) Speed of the white dwarf ZTF J1350+2555 on two nights with two spectrographs; dashed: the swing that the lightest star would cause. (b) Weights of the companions; triangles are upper limits (95%), open circles are published values of others, grey is the border between brown dwarfs and stars. (c) Our speed divided by the published one. (d) Number of close pairs of a white dwarf and a brown dwarf within 100 parsecs: known, expected by a population model of 2026, and counted."
summary_rows:
  - label: weighed
    value: "seven companions, about 50 to 70 Jupiters"
    dim: "each probably a brown dwarf, 81 to 97% (our own estimates); all seven together only 55 to 67%"
  - label: best measured
    value: "ZTF J1350+2555: 68 (64 to 72) Jupiters"
    dim: "two nights, two spectrographs, speeds of both bodies"
  - label: limits only
    value: "three more pairs"
    dim: "ZTF J0217+0248 below about 50 Jupiters if its white dwarf weighs about 0.8 suns"
  - label: test
    value: "four of five published speeds agree within the errors"
    dim: "two of the four failed in a second data set; the fifth, a line of the companion of a magnetic white dwarf, is 7% too high"
  - label: how common
    value: "about 16 within 100 parsecs (10 to 25)"
    dim: "at least about 6; published weights alone give 9 (5 to 16); two are known there, a third lies at 102 parsecs"
reproduce:
  command: "python3 findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/code/1_swing_from_speeds.py"
  files:
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/speeds.csv
      label: "714 single speeds of 22 pairs, one row for each exposure and arm, as measured and with the false speed from the slit taken off"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/pairs.csv
      label: "The 28 pairs: orbit, eclipse time, outcome, swing, weights, who named each pair before"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/keck_exposures_and_programmes.csv
      label: "Nights, programmes and their leaders for all Keck files"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/swings_by_measurer.csv
      label: "The swing as each measurer and each reviewer gave it"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/tests.csv
      label: "Our speeds against published ones"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/weights_input.csv
      label: "Adopted swing, weight of the white dwarf and tilt"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/infrared_light.csv
      label: "Light at 3.4 microns"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/brown_dwarf_models.csv
      label: "Brightness of brown dwarfs (Marley et al. 2021)"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/count_sample.csv
      label: "The 14 counted pairs"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/count_chance_of_finding.csv
      label: "Chance to find each pair at every distance"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/count_loss_towards_faint_stars.csv
      label: "Share of faint pairs that the list holds"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/count_results.csv
      label: "All counts"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/data/published_pairs.csv
      label: "Published pairs with sources"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/code/1_swing_from_speeds.py
      label: "From single speeds to the swing"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/code/2_weights.py
      label: "From the swing to the weight of the companion"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/code/3_how_many.py
      label: "How many such pairs live within 100 parsecs"
    - path: findings/code/dark-companions-of-seven-eclipsing-white-dwarfs-weighed-with-keck-spectra/code/figure.py
      label: "Draws the figure"
  repo: "https://doi.org/10.5281/zenodo.25649660"
  data_inputs: "Raw LRIS and ESI spectra from the Keck Observatory Archive; list of eclipsing white dwarfs from ZTF (doi:10.5281/zenodo.15007293); SDSS-V spectra (data release 20); Gaia DR4; NEOWISE single pictures; Pan-STARRS1, UKIDSS and DESI Legacy Imaging Surveys brightness"
credit:
  observed_by: "Keck Observatory: programmes led by J. van Roestel (C229, C272, C289), T. Prince (C262, C269, C273, C275, C281, C282, C308, C322, C429), I. Caiazzo (C291, C292, C293), Z. Vanderbosch (C267, C415), L. Bildsten (U076), S. Kulkarni (C423) and M. Graham (C215, C253, C354); Zwicky Transient Facility; SDSS-V; ESA Gaia (DPAC); NASA WISE and NEOWISE"
  measured_by: "Danielius Stasiulis with Claude (Anthropic); all checks were made by separate runs of the same AI"
  found_by: "J. van Roestel (list of eclipsing white dwarfs, periods and times, doi:10.5281/zenodo.15007293). Eclipses also found or published by others: ZTF J1100+5210 (Keller et al. 2022; Kosakowski et al. 2022) and, in VSX, J0626+3748, J1949+1000, J0804-0215, J1458+1313, J1100+5210 and J0508-1225. Named as brown dwarf candidates before: ZTF J1458+1313 and J0804-0215 by Brown et al. (2023, arXiv:2302.11392), J1100+5210 by Keller et al. (2022, arXiv:2105.14028) and Kosakowski et al. (2022, arXiv:2205.03431), J1350+2555 by Wang et al. (2026, arXiv:2603.10481) and Josh Ludan (Skydex), J1434+1133 by Josh Ludan (Skydex); the two Skydex pages were withdrawn by their author because the eclipses were already in van Roestel's list"
data:
  survey: "Keck LRIS and ESI; ZTF; SDSS-V; Gaia; WISE and NEOWISE; Pan-STARRS1; UKIDSS; DESI Legacy Imaging Surveys"
  release: "Keck Observatory Archive, public files of 2019 to 2024; Gaia DR4; SDSS DR20; ZTF DR24"
  usage_rules: "Public data. This research has made use of the Keck Observatory Archive (KOA), which is operated by the W. M. Keck Observatory and the NASA Exoplanet Science Institute (NExScI), under contract with the National Aeronautics and Space Administration. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC). Funding for the Sloan Digital Sky Survey V has been provided by the Alfred P. Sloan Foundation, the Heising-Simons Foundation, the National Science Foundation and the Participating Institutions."
known_check:
  date: "2026-12-26"
  sources:
    - "The list of J. van Roestel (Zenodo 15007293): all pairs, without weights. Its record says that weights of 921 companions stand in a closed file for a paper in preparation"
    - "VizieR by position (all tables but lists of observations) and VSX: eclipses and periods, no weight of a companion"
    - "About 200 arXiv papers by name and number: the candidates named above, no speed of these white dwarfs"
    - "Zenodo (23,585 files of 8,318 works) and GitHub (585 public projects), compared by number, name and place: several lists hold the pairs or their periods (named in the note), none gives a measured speed or a weight that follows from it"
    - "SCoPe (Healy et al. 2024, Zenodo 20057104, classes made by computer from ZTF light): it holds all 28 pairs, eleven with their orbit and two with half of it, no weight or speed. Of the seven weighed pairs it has the orbit of J1350+2555 and J1100+5210, and one of its two methods calls these two and J0804-0215 eclipsing"
    - "Brown et al. (2023) give upper limits from light curves for two companions: 0.067 ± 0.006 suns for J1458+1313 and 0.069 ± 0.007 suns for J0804-0215"
    - "Skydex: Josh Ludan weighed another such pair with public Keck spectra on 22 December 2026 (wdj0836p2258-eclipsing-brown-dwarf-candidate)"
    - "Not read: the closed file of weights, the paper lists of SIMBAD (server down on 26 December 2026), NASA ADS, journals behind a paywall, files on Zenodo of more than 60 megabytes (about 1,500), with names in other alphabets (383), or that we judged unlikely to matter"
  result: "No earlier report was found of a measured speed of these ten white dwarfs, or of a weight that follows from it. Five of the seven companions had been named as candidates before."
reported_to: "Zenodo doi:10.5281/zenodo.25649660"
---

## Plain-language summary
A white dwarf is the hot core that is left of a star like the Sun. In these seven pairs a small dark body covers it once per orbit, every 83 minutes to 4.8 hours. The heavier that body, the faster the white dwarf swings. Free spectra of the Keck telescope show the swing, and it says that the dark bodies weigh about 50 to 70 Jupiters. That makes each of them probably a brown dwarf, a body too light to shine as a star.

## Introduction
Pairs of a white dwarf and a brown dwarf are rare, and they show how a small body can survive inside a dying star. J. van Roestel's list of eclipsing white dwarfs from the Zwicky Transient Facility holds many pairs with a dark companion. Several teams have taken Keck spectra of them, and the files that we used are public. Eclipses alone do not tell a brown dwarf from a small star. The swing does.

## Methods
We took the raw Keck pictures of 28 eclipsing white dwarfs, reduced them with our own programs and tried to measure the speed of the white dwarf in every exposure. Five of the 28 turned out to hold, or were known to hold, a small star, and for others the data decide nothing. The period and the time of the eclipse are known, so only the size of the swing is free. A star that is not in the middle of the slit seems to move, and where we could measure that false speed with the bands of our own air, we took it off. The weight of the white dwarf comes from its brightness, distance and lines, for two pairs from fast eclipse pictures of Brown et al. (2023). For three pairs the missing light at 3.4 microns narrows the weight. All measuring and all checks were done by separate runs of an AI (Claude). The checks used programs of their own and were told to break the result; for five pairs they started again from the raw pictures. No outside astronomer has read this, and it is not refereed.

## Results
| Pair | Gaia DR4 | RA, Dec (deg) | Orbit (min) | K1 (km/s) | White dwarf (suns) | Companion (Jupiters, 68%) | Chance that it weighs less than 0.075 suns (%) | Known before as |
|---|---|---|---|---|---|---|---|---|
| ZTF J1350+2555 | 1450496114687715968 | 207.73886, +25.93164 | 105.5 | 52.7 ± 2.5 | 0.43 ± 0.02 | 68 (64 to 72) | 97, 97 | brown dwarf candidate (Wang et al. 2026; Josh Ludan) |
| ZTF J1434+1133 | 1178961307207633920 | 218.70457, +11.55618 | 82.9 | 33 to 39, ± 5 | 0.48 to 0.55 | 50 (41 to 58) | 96, 95 | brown dwarf candidate (Josh Ludan) |
| ZTF J0626+3748 | 955404243657681920 | 96.64308, +37.81298 | 289.6 | 30 ± 4.2 | 0.60 ± 0.05 | 66 (55 to 76) | 97, 96 | eclipsing (VSX: PMID-V28) |
| ZTF J1949+1000 | 4301778014627043584 | 297.30386, +10.01350 | 101.4 | 38 ± 8.5 | 0.56 ± 0.10 | 55 (41 to 70) | 92, 89 | eclipsing (VSX: PMID-V29) |
| ZTF J1100+5210 | 836510989033113472 | 165.18812, +52.17878 | 96.3 | 60 ± 9 | 0.34 to 0.40 | 69 (57 to 81) | 87, 81 | brown dwarf candidate (Keller et al. 2022; Kosakowski et al. 2022) |
| ZTF J1458+1313 | 1181968643308319104 | 224.58144, +13.22410 | 132.6 | 41 ± 4.5 | 0.581 ± 0.010 | 63 (57 to 69) | 97, 93 | brown dwarf candidate (Brown et al. 2023) |
| ZTF J0804-0215 | 3070712053964938624 | 121.17482, -2.26269 | 174.2 | 31 ± 6 | 0.577 ± 0.010 | 53 (43 to 63) | 96, 93 | brown dwarf candidate (Brown et al. 2023) |
| ZTF J0217+0248 | 2513989906200756480 | 34.40641, +2.81381 | 125.2 | below about 25 (95%) | about 0.8 | below about 50 (95%) | 96, 95 | a pair that draws gas (Hou et al. 2026: dwarf nova; Inight et al. 2026: "WZ Sge:") |
| ZTF J0508-1225 | 2989388566201582848 | 77.11668, -12.42143 | 90.6 | 18 ± 20 | 0.46 | below about 78 (95%) | 95, 88 | brown dwarf candidate (the observers' own target name of 2020) |
| ZTF J0003+0152 | 2739033964740707328 | 0.75122, +1.87505 | 101.1 | below 56 (95%) | 0.69 | no weight, below about 105 (95%) | 87, 82 | magnetic white dwarf (Kepler et al. 2019) |

The two chances are judgements of two AI runs, one that checked the pair and one that checked the whole set, not a sum that can be repeated. A star would need at least about 79 Jupiters.

- **Best measured:** ZTF J1350+2555. Two nights a year apart agree, and the warm side of the companion is seen as well.
- **Least certain:** ZTF J1100+5210 lies at the border to stars, and its weight hangs on the Gaia parallax. The shapes of the white dwarf's lines would make the companion a star.
- **ZTF J1434+1133:** three short exposures of a second night, the last at dawn, give twice the speed. We do not use them. If they were right, this companion would be a star.
- **ZTF J0626+3748, J1458+1313 and J0804-0215:** the missing infrared light speaks against a star more strongly than the speed. J0626+3748 was seen only in two short visits.
- **ZTF J0217+0248** draws gas from its companion. The companion may also be a star that was eaten down.
- **Tests:** the swings of SDSS J1411+2009, ZTF J0404+1112, ZTF J1828+2308 and ZTF J2212+5347 agree with the published ones, the first two with errors of 30 and 50%. For ZTF J1828+2308 two short visits with the other spectrograph gave a wrong speed, and for ZTF J2212+5347 the other spectrograph gave one 20% too low. The line of the companion of ZTF J0218+0711 came out 7% too fast, three times the error.
- **How common:** 14 eclipsing pairs with a companion below 0.075 suns qualify, seven published and these seven. They stand for about 16 pairs within 100 parsecs with white dwarfs hotter than about 7,000 K (68% range 10 to 25, at least about 6). Published pairs alone give 9 (5 to 16).

## Discussion
Most weights rest on one night. The pairs were chosen because they looked dark, so nothing here says which share of all companions is dark. The count says nothing about colder white dwarfs, and dark pairs that nobody has weighed are missing in it. The population model of Santos-García et al. (2026) gives 1 ± 1 close pairs within 100 parsecs with its standard setting and about 2 at the most, and its authors say themselves that the standard setting makes too few. Weights of 921 companions stand in a closed file that belongs to van Roestel's list. The observers have had these spectra for years and may have had these weights before us, and their paper may give better values. Fast pictures of the eclipses would give the size and weight of the white dwarfs, and infrared spectra the type of the companions. Until others confirm them, all companions are candidates.
