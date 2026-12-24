---
id: gaia-dr4-tess-74-pairs-changing-eclipses
name: 74 star pairs with changing eclipses
short_description: "74 star pairs whose eclipses fade, grow or vanish between 2018 and 2026"
subtitle: "G = 8.2 to 17.7 · periods 0.9 to 17.6 days"
claim: "The eclipses of 74 eclipsing binaries changed by about 15 to 100 % of their depth between 2018 and 2026 in TESS images. In 12 pairs both eclipses are gone and in 4 more one of the two is gone. For 59 of the 74 we found no earlier report of the change; the other 15 are credited to those who reported them first. A list of 21 probable pairs is added."
claim_type: new measurement
kind: eclipsing-binary
moving: false
discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-24"
viewer: data-plot
coords:
  ra_deg: 44.115851
  dec_deg: 56.844676
  epoch_mjd: 57936.4
identifiers:
  - "Gaia DR4 460637647677687936 (no. 1 of the list)"
  - "Zenodo doi:10.5281/zenodo.25590811"
summary_rows:
  - label: objects
    value: "74 pairs, and 21 probable ones"
    dim: "59 without an earlier report that we found"
  - label: eclipses gone
    value: "both in 12 pairs, one of two in 4"
    dim: "nos. 1 to 16"
  - label: still there
    value: "40 fade, 14 grow, 4 mixed"
    dim: "nos. 17 to 74"
  - label: third star
    value: "Gaia lists an outer orbit for 42 of the 74"
    dim: "in 32 of them it can be strong enough to tilt the orbit as fast as we see"
viewer_data:
  export_pill: "74 pairs with changing eclipses"
  plot:
    mode: timeseries
    title: "Depth of the main eclipse of six of the pairs"
    x_label: "Year"
    y_label: "Light lost in mid-eclipse (%)"
    series:
      - label: "No. 1, Gaia DR4 460637647677687936"
        color: "#dc2626"
        style: points
        points:
          - [2019.87, 30.02, 1.25]
          - [2022.87, 10.72, 0.34]
          - [2024.89, 0.06, 0.28]
      - label: "No. 10, Gaia DR4 5523887014259626496"
        color: "#7c3aed"
        style: points
        points:
          - [2019.16, 18.20, 0.42]
          - [2021.14, 20.54, 0.65]
          - [2023.15, 21.44, 0.65]
          - [2025.16, 12.88, 0.42]
          - [2026.89, 0.04, 0.07]
      - label: "No. 8, Gaia DR4 5548127019415102336"
        color: "#64748b"
        style: points
        points:
          - [2019.09, 20.26, 0.61]
          - [2021.11, 13.12, 0.43]
          - [2023.08, 5.75, 2.52]
          - [2025.08, 0.06, 0.27]
          - [2026.86, -0.13, 0.31]
      - label: "No. 31, Gaia DR4 5611623918997465472"
        color: "#ea580c"
        style: points
        points:
          - [2019.05, 31.60, 1.02]
          - [2021.07, 27.03, 0.87]
          - [2023.08, 20.47, 0.87]
          - [2025.08, 15.27, 0.55]
          - [2026.84, 9.70, 0.24]
      - label: "No. 67, Gaia DR4 5879312016358491776"
        color: "#2563eb"
        style: points
        points:
          - [2019.39, 16.93, 0.74]
          - [2021.36, 27.11, 0.82]
          - [2023.38, 39.91, 1.21]
          - [2026.16, 40.73, 0.81]
      - label: "No. 60, Gaia DR4 2935200789197185792"
        color: "#059669"
        style: points
        points:
          - [2019.05, 19.88, 0.65]
          - [2021.04, 21.86, 1.32]
          - [2025.00, 25.31, 0.77]
          - [2026.83, 29.59, 0.76]
reproduce:
  command: null
  files:
    - path: findings/code/gaia-dr4-tess-74-pairs-changing-eclipses/table1_changing_pairs.csv
      label: "The 74 pairs: positions, periods, depths, remarks, credits"
    - path: findings/code/gaia-dr4-tess-74-pairs-changing-eclipses/table2_probable_pairs.csv
      label: "The 21 probable pairs"
    - path: findings/code/gaia-dr4-tess-74-pairs-changing-eclipses/depths_by_season.csv
      label: "Eclipse depths in every season, with errors"
  repo: "https://doi.org/10.5281/zenodo.25590811"
  data_inputs: "TESS full-frame images, sectors 1 to 111 (TESSCut, MAST); Gaia DR4 (ESA); ZTF DR24 (IPAC)"
credit:
  observed_by: "NASA TESS; ESA Gaia (DPAC); Zwicky Transient Facility"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic); 15 of the changes were reported first by others (last column of the table)"
data:
  survey: "TESS; Gaia; ZTF"
  release: "TESS sectors 1 to 111; Gaia DR4; ZTF DR24"
  usage_rules: "Public data"
known_check:
  date: "2026-12-24"
  sources:
    - "VizieR catalogues by position and Gaia number"
    - "Zenodo, arXiv, Skydex, GitHub and web search"
    - "Public map of the Paradigma project"
  result: "15 of the 74 changes had been reported by others since 10 December 2026 and are credited. For the other 59 no earlier report of the change was found. 57 of the 74 stars were already listed as eclipsing and 14 as candidates. SIMBAD and NASA ADS were not checked."
reported_to: "Zenodo doi:10.5281/zenodo.25590811"
---

## Plain-language summary
Two stars that circle each other edge-on to us hide each other twice per orbit. These eclipses normally keep the same depth. Here are 74 pairs where they fade, grow or vanish within a few years. The most likely reason is a third star that slowly tilts the orbit.

## Methods
We searched 45,051 eclipsing binaries of Gaia DR4 in public TESS light curves and images; 36,745 of them had usable eclipse depths. This gave 68 of the 74 pairs. Four more (nos. 3, 23, 24 and 40) are in the list of TESS planet candidates by Roth et al. (2026, ApJS 284, 19), and two (nos. 5 and 12) are from our general search for variable stars. For all of them we measured both eclipses in every TESS sector with our own point-source photometry, which fits the neighbours at their Gaia positions, and again with a second, separately written program. All periods were tested with odd and even eclipses. The whole orbit was searched, so that an eclipse that only moved does not count as vanished.

## Results
Both programs find a change of more than 15 % of the depth in all 74 pairs. In 29 pairs Gaia or ZTF data show the change too. In 68 of the 71 pairs with two clear eclipses both became shallower, or both deeper, by at least 15 %, as expected when the orbit tilts. In no. 71 one eclipse fades and the other grows. In 22 pairs the second eclipse also moved against the main one by half an hour or more.

As a last test, made after the PDF on Zenodo was finished, we compared the depths with the brightness level of the star in the same sector, because a wrong brightness scale of a sector would change both. In 73 of the 74 pairs the change stays. In no. 63 about half of the growth goes with the level: about 15 % remain, not 24 %, so read no. 63 as a probable change.

The table gives the light lost in mid-eclipse, in percent of the brightness expected from Gaia, in the first and in the last season. Values near zero mean that no eclipse was seen.

| No. | Gaia DR4 | RA, Dec (deg) | Period (d) | Change | Main eclipse (%, year) | Second eclipse (%, year) | Change reported first by |
|---|---|---|---|---|---|---|---|
| 1 | 460637647677687936 | 44.115851, 56.844676 | 9.99915 | both eclipses gone | 30.0 (2019.9) → 0.1 (2024.9) | 30.4 (2019.9) → 0.04 (2024.9) |  |
| 2 | 3215360784353478400 | 77.684765, -1.389989 | 16.2039 | both eclipses gone | 7.6 (2018.9) → 0.4 (2026.9) | 3.9 (2018.9) → -0.7 (2026.9) |  |
| 3 | 5477621626546643584 | 92.446951, -63.760523 | 7.079272 | both eclipses gone | 3.2 (2018.8) → 0.8 (2025.9) | 2.4 (2018.8) → 0.5 (2025.9) |  |
| 4 | 3328426073301355392 | 93.33282, 8.657159 | 7.70555 | both eclipses gone | 32.1 (2019.0) → -0.01 (2025.0) | 32.5 (2019.0) → -0.02 (2025.0) |  |
| 5 | 5479189731987379456 | 103.333152, -60.607356 | 2.581864 | both eclipses gone | 24.8 (2018.8) → 0.6 (2025.7) | 26.5 (2018.8) → 0.1 (2025.7) |  |
| 6 | 3031271888984936448 | 109.278916, -15.509136 | 3.74482 | both eclipses gone | 8.0 (2019.0) → 0.08 (2026.8) | 1.6 (2019.0) → 0.11 (2026.8) |  |
| 7 | 3029635712602299776 | 116.133977, -14.141037 | 4.84372 | both eclipses gone | 15.3 (2019.0) → 0.0 (2026.8) | 12.2 (2019.0) → 0.3 (2026.8) | [Doos 2026a](https://doi.org/10.5281/zenodo.25174899) |
| 8 | 5548127019415102336 | 124.654854, -31.180472 | 6.176819 | both eclipses gone | 20.3 (2019.1) → -0.1 (2026.9) | 16.1 (2019.1) → 0.2 (2026.9) |  |
| 9 | 5752732733031831040 | 124.971291, -8.865004 | 7.998792 | both eclipses gone | 16.6 (2019.0) → -0.1 (2026.1) | 14.3 (2019.0) → -0.7 (2026.1) |  |
| 10 | 5523887014259626496 | 132.640347, -43.42117 | 7.509753 | both eclipses gone | 18.2 (2019.2) → 0.04 (2026.9) | 8.1 (2019.2) → 0.05 (2026.9) |  |
| 11 | 1965765475798269312 | 320.305854, 41.002791 | 16.06228 | both eclipses gone | 13.2 (2019.7) → 0.2 (2024.7) | 14.0 (2019.7) → -0.0 (2024.7) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 12 | 6462349256900948480 | 326.689982, -52.735922 | 10.177363 | both eclipses gone | 12.8 (2018.6) → 0.5 (2026.4) | 10.1 (2018.6) → -0.1 (2026.4) |  |
| 13 | 5522301174903396480 | 130.150858, -45.046872 | 17.30972 | one eclipse gone | 23.1 (2019.2) → 17.3 (2026.9) | 36.3 (2019.2) → -0.1 (2026.9) |  |
| 14 | 5313283941440177280 | 141.012727, -51.607151 | 5.16297 | one eclipse gone | 17.3 (2019.2) → -0.1 (2026.9) | 8.0 (2019.2) → 1.8 (2026.9) |  |
| 15 | 1663830129576968960 | 200.241205, 61.749918 | 9.09905 | one eclipse gone | 26.1 (2019.7) → -0.0 (2024.2) | 28.3 (2019.7) → 5.6 (2024.2) |  |
| 16 | 5872882244152590720 | 227.384255, -64.947641 | 14.134992 | one eclipse gone | 37.7 (2019.4) → 10.5 (2026.2) | 28.3 (2019.4) → 0.5 (2026.2) |  |
| 17 | 420262004460066560 | 1.352319, 53.882725 | 6.95714 | fading | 22.2 (2019.8) → 11.3 (2024.8) | 22.2 (2019.8) → 11.2 (2024.8) | [Liang 2026](https://doi.org/10.5281/zenodo.25586425) |
| 18 | 458455357614792064 | 35.565066, 57.224742 | 11.609529 | fading | 15.7 (2019.9) → 13.0 (2022.9) | 10.1 (2019.9) → 6.0 (2024.8) |  |
| 19 | 3411497990709162624 | 72.973461, 19.800589 | 3.933566 | fading | 7.8 (2021.8) → 6.4 (2023.8) | 6.3 (2021.8) → 5.2 (2023.8) |  |
| 20 | 3451176719658347136 | 88.19299, 32.468417 | 3.401626 | fading | 13.2 (2019.9) → 8.2 (2023.9) | 9.9 (2019.9) → 6.8 (2023.9) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 21 | 3428336388516117888 | 88.500024, 25.491002 | 4.64161 | fading | 18.9 (2021.8) → 12.7 (2023.9) | 17.9 (2021.8) → 12.5 (2023.9) |  |
| 22 | 3314812229561669632 | 90.473647, 0.852624 | 2.682623 | fading | 25.9 (2019.0) → 15.2 (2026.9) | 11.5 (2019.0) → 6.7 (2026.9) | [eclipses-by-appointment 2026](https://github.com/Snowstar38/eclipses-by-appointment) |
| 23 | 5549740136101187840 | 92.833895, -51.466615 | 6.125311 | fading | 4.2 (2018.6) → 2.5 (2025.9) | not seen |  |
| 24 | 5266039576057851776 | 97.029843, -72.224167 | 7.362283 | fading | 3.8 (2018.8) → 1.0 (2025.7) | not seen |  |
| 25 | 3098543961740082688 | 101.43314, -8.843199 | 3.73236 | fading | 31.8 (2019.0) → 21.5 (2026.9) | 28.0 (2019.0) → 21.8 (2026.9) | [Ludan 2026](https://skydex.org/v1032-mon-eclipses-switched-on) |
| 26 | 3125738423345810048 | 101.745131, 1.326194 | 1.079022 | fading | 14.3 (2019.0) → 6.0 (2026.9) | 1.6 (2019.0) → 0.3 (2026.9) | [Ludan 2026](https://skydex.org/v507-mon-fading-eclipses) |
| 27 | 3353017746071186304 | 103.885586, 12.753422 | 15.37619 | fading | 15.9 (2019.0) → 8.2 (2025.0) | 13.4 (2019.0) → 4.5 (2025.0) |  |
| 28 | 3100774217999452288 | 104.606581, -6.608894 | 2.442642 | fading | 32.8 (2019.0) → 24.7 (2026.9) | 32.8 (2019.0) → 23.8 (2026.9) |  |
| 29 | 2947802944795426176 | 105.01019, -15.712105 | 8.328628 | fading | 23.5 (2019.0) → 19.6 (2026.9) | 11.1 (2019.0) → 7.2 (2026.9) |  |
| 30 | 2934745896317127424 | 108.080751, -17.454061 | 14.986566 | fading | 6.5 (2019.0) → 5.3 (2026.8) | 2.2 (2019.0) → 1.4 (2026.8) |  |
| 31 | 5611623918997465472 | 112.528826, -28.750985 | 2.967183 | fading | 31.6 (2019.0) → 9.7 (2026.8) | 31.2 (2019.0) → 9.4 (2026.8) |  |
| 32 | 5618983156476990976 | 115.013505, -22.167379 | 8.55902 | fading | 14.2 (2019.0) → 9.7 (2026.8) | 8.8 (2019.0) → 3.6 (2026.8) |  |
| 33 | 5692863672076076416 | 122.895625, -28.782911 | 2.530469 | fading | 7.6 (2019.1) → 2.0 (2026.9) | 7.5 (2019.1) → 2.4 (2026.9) |  |
| 34 | 5257356152942035584 | 145.914164, -59.55976 | 9.25575 | fading | 5.2 (2019.3) → 0.9 (2025.2) | 2.5 (2019.3) → 0.4 (2025.2) |  |
| 35 | 5407429491430905856 | 152.139804, -48.550386 | 6.33468 | fading | 11.2 (2019.2) → 3.4 (2026.9) | 8.1 (2019.2) → 2.1 (2026.9) |  |
| 36 | 5251785404239089920 | 158.024923, -64.521364 | 5.6634 | fading | 5.8 (2019.3) → 4.4 (2025.2) | 5.7 (2019.3) → 4.2 (2025.2) |  |
| 37 | 5350340128991101440 | 161.920338, -59.57054 | 1.14379 | fading | 8.4 (2019.3) → 2.5 (2026.0) | 8.2 (2019.3) → 2.2 (2026.0) |  |
| 38 | 5337014567780493824 | 169.282724, -61.77174 | 7.93832 | fading | 32.8 (2019.3) → 20.0 (2026.1) | 31.6 (2019.3) → 17.1 (2026.1) |  |
| 39 | 5335645022995735296 | 174.916443, -61.746753 | 3.740695 | fading | 4.7 (2019.3) → 3.0 (2026.1) | 4.6 (2019.3) → 2.6 (2026.1) |  |
| 40 | 6072643750053655680 | 184.477496, -56.450344 | 5.263488 | fading | 0.76 (2019.3) → 0.19 (2026.1) | 0.12 (2019.3) → 0.03 (2026.1) |  |
| 41 | 6056821601613871360 | 194.709714, -59.769147 | 6.151184 | fading | 14.2 (2019.3) → 3.4 (2026.1) | 12.7 (2019.3) → 3.2 (2026.1) |  |
| 42 | 5891066036166950272 | 214.534141, -59.089218 | 6.089889 | fading | 26.5 (2019.3) → 12.6 (2026.2) | 26.3 (2019.3) → 12.9 (2026.2) |  |
| 43 | 5932746563514530176 | 240.398947, -54.210069 | 3.430936 | fading | 13.4 (2019.4) → 2.4 (2026.3) | 13.0 (2019.4) → 2.6 (2026.3) |  |
| 44 | 5946046938986039808 | 266.033169, -51.498228 | 6.658911 | fading | 26.5 (2021.4) → 10.2 (2026.4) | 21.6 (2021.4) → 8.7 (2026.4) |  |
| 45 | 2025117972507515264 | 295.213536, 27.217025 | 4.526166 | fading | 12.8 (2019.6) → 8.8 (2022.5) | 8.4 (2019.6) → 5.9 (2022.5) | [Ludan 2026](https://skydex.org/fw-vul-fading-eclipses) |
| 46 | 2071788014838874752 | 298.150745, 36.855875 | 11.051153 | fading | 34.0 (2019.6) → 17.7 (2024.6) | 28.5 (2019.6) → 14.6 (2024.6) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 47 | 2059175443906316416 | 302.85751, 36.326182 | 2.948141 | fading | 9.7 (2019.6) → 5.1 (2024.6) | 8.7 (2019.6) → 5.2 (2024.6) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 48 | 2068619256656310144 | 304.609272, 41.847142 | 4.973191 | fading | 29.6 (2019.6) → 13.2 (2024.6) | 20.0 (2019.6) → 11.9 (2024.6) | [Kapsoulis 2026](https://doi.org/10.5281/zenodo.25571914) |
| 49 | 2067842657845295744 | 307.865784, 41.488088 | 5.466864 | fading | 12.4 (2019.6) → 5.6 (2024.1) | 1.5 (2019.6) → 0.4 (2024.1) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 50 | 2167922817551556864 | 311.834816, 48.2928 | 1.687964 | fading | 2.2 (2019.7) → 1.3 (2024.7) | not seen |  |
| 51 | 2005522201357433472 | 331.092486, 53.999877 | 12.96073 | fading | 32.4 (2019.8) → 3.6 (2024.8) | 19.8 (2019.8) → 2.2 (2024.8) |  |
| 52 | 1958426063878063744 | 334.101774, 42.745733 | 10.88913 | fading | 10.9 (2019.7) → 5.2 (2024.7) | 1.4 (2019.7) → 0.6 (2024.7) |  |
| 53 | 2198515972683388928 | 334.899021, 57.385712 | 3.693596 | fading | 34.5 (2019.8) → 23.3 (2024.8) | 29.2 (2019.8) → 20.0 (2024.8) | [Ludan 2026](https://skydex.org/mnic-v69-eclipses-come-and-go) |
| 54 | 1904037037580702080 | 338.90869, 35.628237 | 11.28462 | fading | 17.3 (2019.7) → 4.4 (2024.7) | 16.2 (2019.7) → 4.3 (2024.7) |  |
| 55 | 2212732589300463488 | 339.141433, 66.421228 | 6.355219 | fading | 14.2 (2019.8) → 7.7 (2024.8) | 14.2 (2019.8) → 7.5 (2024.8) |  |
| 56 | 1994531826713526016 | 356.320167, 54.371723 | 7.35583 | fading | 17.0 (2020.3) → 8.4 (2024.8) | 11.7 (2020.3) → 2.6 (2024.8) |  |
| 57 | 350003172783209856 | 27.419342, 45.418208 | 8.026706 | growing | 21.0 (2019.9) → 27.2 (2024.8) | 12.1 (2019.9) → 14.6 (2024.8) |  |
| 58 | 456695765359987072 | 34.531591, 55.267648 | 2.59591 | growing | 5.5 (2019.9) → 6.9 (2024.8) | 5.3 (2019.9) → 6.7 (2024.8) |  |
| 59 | 185767716491526144 | 77.455465, 36.962228 | 4.578706 | growing | 13.4 (2019.9) → 19.5 (2024.9) | -0.1 (2019.9) → 6.2 (2024.9) |  |
| 60 | 2935200789197185792 | 108.361186, -16.000179 | 7.549874 | growing | 19.9 (2019.0) → 29.6 (2026.8) | 10.6 (2019.0) → 20.9 (2026.8) |  |
| 61 | 5603230762619166208 | 109.479526, -32.793189 | 17.644878 | grew until 2023, steady since | 15.2 (2019.0) → 21.4 (2026.8) | 14.4 (2019.0) → 16.2 (2026.8) |  |
| 62 | 3058511430567600896 | 111.174755, -5.778114 | 1.720895 | growing | 5.1 (2019.0) → 7.9 (2026.9) | 3.2 (2019.0) → 6.0 (2026.9) |  |
| 63 | 5425388261518718592 | 145.190594, -41.642328 | 1.308447 | growing | 13.6 (2019.2) → 17.7 (2026.9) | 11.8 (2019.2) → 15.6 (2026.9) |  |
| 64 | 5254874211610984704 | 154.139947, -60.96088 | 12.13904 | growing | 26.8 (2019.3) → 42.3 (2025.2) | 25.4 (2019.3) → 41.1 (2025.2) |  |
| 65 | 5245188471908603392 | 156.836377, -66.538884 | 1.848305 | growing | 9.5 (2019.3) → 14.0 (2025.2) | 8.8 (2019.3) → 12.6 (2025.2) |  |
| 66 | 5353377151908876032 | 162.579779, -54.964672 | 0.891022 | growing | 5.3 (2019.3) → 14.3 (2026.9) | 5.2 (2019.3) → 14.2 (2026.9) | [Doos 2026b](https://doi.org/10.5281/zenodo.25047082) |
| 67 | 5879312016358491776 | 220.829921, -58.739376 | 4.267138 | growing | 16.9 (2019.4) → 40.7 (2026.2) | 15.6 (2019.4) → 41.0 (2026.2) |  |
| 68 | 5820178081970832768 | 233.057322, -69.066171 | 8.650236 | growing | 12.9 (2019.4) → 15.4 (2026.2) | 6.9 (2019.4) → 9.5 (2026.2) |  |
| 69 | 2106784198605744640 | 283.925245, 44.964333 | 14.14308 | growing | 22.2 (2019.6) → 37.3 (2024.6) | 21.0 (2019.6) → 35.3 (2024.6) |  |
| 70 | 2011951733036729344 | 359.202802, 61.402025 | 1.609012 | growing | 6.6 (2019.8) → 13.0 (2024.8) | 8.3 (2019.8) → 13.7 (2024.8) | [Barbhuiya 2026](https://doi.org/10.5281/zenodo.25199199) |
| 71 | 5338459532240900992 | 166.290408, -60.243191 | 3.628314 | main eclipse fades, second eclipse grows | 11.9 (2019.3) → 9.6 (2026.1) | 0.2 (2019.3) → 2.6 (2026.1) |  |
| 72 | 3113221892214257408 | 102.756569, -0.443438 | 2.079784 | main eclipse fades, second eclipse much less | 5.8 (2019.0) → 2.3 (2026.9) | 5.3 (2019.0) → 4.5 (2026.9) |  |
| 73 | 5584826930832558336 | 111.752303, -40.256139 | 4.143222 | faded, then grew | 8.8 (2019.1) → 7.5 (2026.8) | 7.9 (2019.1) → 6.8 (2026.8) |  |
| 74 | 5428253107785339648 | 135.65588, -42.293639 | 3.3784 | faded, then grew | 36.3 (2019.2) → 44.9 (2026.9) | 36.8 (2019.2) → 45.7 (2026.9) |  |

## Discussion
Gaia lists an outer orbit for 42 of the 74 pairs. At the best angle and with middle values for the masses, the third star is strong enough in 32 of them to tilt the orbit as fast as we see. In 8 it is strong enough only if the masses are favourable too, in one the result is unclear and in one the star looks too slow. For the other 32 pairs Gaia lists no outer orbit, so a third star cannot be tested. In ten pairs others had claimed or suggested a third star before us (named in table1_changing_pairs.csv). We have no spectra. The two programs use the same TESS images. Twelve pairs lie in crowded fields, where the test is weaker. If the fading goes on as in the last years, nos. 15, 34 and 51 lose their last eclipses between 2025 and 2028. A few spectra per pair could show the third star and give the masses.
