---
parent: bps-cs-22959-0126-and-ree-ap-r2-survey
id: spectral-controls-and-companion-light
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-16'
title: BPS CS 22959-0126 permits a K dwarf companion, and the survey needs qualified Ap and r-II labels
summary: The roAp identification holds up. A K2 V companion fits both orbital scales. UVES supports all three optical matches, two infrared Ap labels need review, and Korg gives [Eu/Fe] +0.33 instead of +0.74 for GALAH 210726003001125.
evidence:
  - label: Companion test
    value: A 0.82 solar mass dwarf contributing 5.2% of G predicts 0.1158 mas and 63.5 s versus 0.1128 ± 0.0093 mas and 64.72 ± 4.97 s.
  - label: Optical and infrared spectra
    value: UVES gives 21/21, 20/21 and 20/21 positive Nd III or Pr III cores outside HERMES coverage. HD 55015 has a 15961/15965 depth ratio below one in five visits.
  - label: Metal-poor stars
    value: All 20 Eu features survive a pixel deletion test, as do 19 of 41 comparison giants below [Eu/Fe] +0.7. Of 14 DR4 selections, 13 lie within one quoted error of +0.7.
images:
  figures:
    - src: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/assets/spectral-controls-and-companion-light/REE.webp
      caption: Median blue Nd III profiles, UVES stacks at 21 additional wavelengths, and APOGEE spectra and depth ratios. Diamonds indicate star products. Gray points show usable visits.
    - src: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/assets/spectral-controls-and-companion-light/Eu.webp
      caption: Eu II profiles, pixel deletion scores, DR4 abundance uncertainties and three Eu catalog comparisons. Panel D shows the weak feature in 210726003001125 and its allstar model.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/reproduce.py
  data_inputs: GALAH DR3 and DR4, GALAH Eu VAC, ESO UVES 111.2558.001, SDSS DR20 APOGEE, parent tables and published Gaia and TESS orbit summaries.
  files:
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/reproduce.py
      label: Offline and full reduction entry point
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/requirements.txt
      label: Python dependencies
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/download.py
      label: Public survey and Eu catalog retrieval
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/fetch.py
      label: Read parent tables
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/cat.py
      label: Catalog and FITS imports
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/spectra.py
      label: UVES registration and line list checks
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/audit.py
      label: Optical and infrared profiles and pixel tests
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/test.py
      label: Visit ratios and allstar checks
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/physical.py
      label: Comparison giants and orbital examples
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/summary.py
      label: Offline summary
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/plot.py
      label: Both diagnostic figures
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/controls.txt
      label: Comparison spectrum identifiers
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/stars.csv
      label: GALAH DR4 allstar rows
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/labels.csv
      label: GALAH DR4 allspec rows
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/old.csv
      label: GALAH DR3 allspec rows
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/curves.json
      label: Extracted diagnostic profiles
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/optical.csv
      label: Optical contrasts and areas
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/uv_checks.csv
      label: UVES registration and shift results
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/infrared.csv
      label: APOGEE masks and areas
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/ratio.csv
      label: Visit and combined ratios
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/eu.csv
      label: Eu profiles and Korg comparison
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/eu_allstar.csv
      label: Allstar feature fits
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/spectral-controls-and-companion-light/korgcontrol.csv
      label: Comparison giant fits
---

### What I would retain

BPS CS 22959-0126 is a compelling roAp identification. The [independent photometry and spectroscopy](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/independent-galah-tess-retest.md) and additional blue Nd III features support that conclusion. I would keep “Przybylski analog” provisional, remove “confirmed WD” and “post-mass-transfer” from the binary interpretation, and publish the population counts as candidate selections. I did not refit TESS or Gaia or establish discovery priority.

### A luminous companion fits both orbital observables

The [astrometric follow-up](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/tess-pixel-centroid-and-85d-wd-binary.md) tests dilution with a fourth-power mass–luminosity relation. Its own grid has only 1.5–1.6σ discrepancies at 0.7–0.8 solar masses. Gaia measures a G-band photocenter. I used the [Pecaut–Mamajek dwarf sequence](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt) to check those masses against both Gaia and the [pulsation timing](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/tess-13sigma-roemer-timing-and-galex-wd.md).

Adopt P = 85.11286 d, i = 135.6°, M₁ = 1.41 M☉, parallax 0.7414 mas and combined absolute G = 2.62, neglecting small extinction. Let a be the relative semimajor axis in AU from Kepler's law, B = M₂/(M₁+M₂) and β the secondary fraction of total G flux. The photocenter amplitude is 0.7414 a |B−β| mas, while the projected light time is 499 a B sin i seconds.

| Secondary | G fraction | Photocenter (mas) | Delay (s) |
|---|---:|---:|---:|
| Dark, 0.651 M☉ | 0 | 0.1129 | 53.1 |
| K4 V, 0.73 M☉ | 2.7% | 0.1135 | 58.1 |
| K3 V, 0.78 M☉ | 3.7% | 0.1164 | 61.1 |
| K2 V, 0.82 M☉ | 5.2% | 0.1158 | 63.5 |
| Reported | unknown | 0.1128 ± 0.0093 | 64.72 ± 4.97 |

This counterexample uses field dwarfs and the published central values. A coeval fit including metallicity, extinction, full SED and covariance could change the preferred model. The FUV constraint allows a cool WD but does not establish one. The K2 example contributes roughly 13% of Ks light at 1349 pc for Ks = 12.407 and secondary absolute Ks = 3.938. Search for a secondary at opposite quadratures with near-IR injection and recovery tests.

### Additional optical transitions

I measured mean flux in two windows centered at ±27 km/s minus the central flux, each window extending ±10 km/s. I shifted the line lists together by ±50 to ±600 km/s in 5 km/s steps. The 222 controls overlap and cannot measure survey-wide purity.

Four blue Nd III positions from [Holdsworth & Brunsden, Table 1](https://doi.org/10.1088/1538-3873/aba841) at 4759.55, 4769.62, 4796.51 and 4810.37 Å all show excess absorption. The flagship's mean contrast after subtracting the GALAH model is 24.9%, versus at most 3.64% for 32 warm comparison spectra. Eu II 6645 gives 197 mÅ in reduced red-arm counts and 189 mÅ after archive normalization on the same observation.

For ESO programme **111.2558.001, PI S. Borisov**, I registered the positive, clean UVES reduced spectra against overlapping GALAH bands, excluding principal target features. I then tested 15 Nd III and six Pr III positions from the same paper outside HERMES coverage.

| Target | ESO product | Positive cores | Median contrast |
|---|---|---:|---:|
| UCAC4 243-181189 | ADP.2023-09-25T11:36:20.400 | 21/21 | 15.3% |
| TYC 503-1614-1 | ADP.2023-09-25T11:36:20.436 | 20/21 | 12.7% |
| HD 182178 | ADP.2023-07-06T14:51:26.240 | 20/21 | 8.0% |

Both ion lists separately beat every offset in all three spectra. This strengthens the two weaker GALAH cases. The parent JSON has has_eso false throughout A1 despite three correct matches in the prose. None is the flagship.

All eleven A1 stars have nonzero DR4 allstar flag_sp and flag_eu_fe = 2 (unavailable). For BPS the DR3, DR4 single and DR4 allstar temperatures are 7068, 6554 and 6773 K. Saturation, magnetic intensification, blends and atmospheric structure affect line strengths. The [HD 101065 analysis](https://www.aanda.org/articles/aa/pdf/2010/12/aa13750-09.pdf) illustrates why summed line areas cannot establish vertical stratification or the same abundance pattern. Measure both ionization stages and obtain spectropolarimetry.

### Two infrared classifications need review

I used the [SDSS DR20 APOGEE products](https://www.sdss.org/dr20/data_access/get_data/) on the stellar-frame vacuum wavelength grid, rejecting flagged pixels and invalid flux or errors. All six show absorption near 15961 and 16133 Å. Ce III also occurs in Am/Fm spectra. Following [Chojnowski et al.](https://academic.oup.com/mnras/article/496/1/832/5850773), I compared the 15961 feature with the 15965 blend using ±1.1 Å windows and a common local continuum. [Domoto et al.](https://doi.org/10.3847/1538-4357/acf65a) discuss blending with Al and Si.

| Star | Depth ratio | Area ratio | Interpretation |
|---|---:|---:|---|
| BD+60 805 | 1.80 | 1.87 | Ap-like across eight visits |
| HD 55015 | 0.90 | 0.87 | Am/Fm-like in all five visits |
| TYC 4239-1147-1 | 2.19 | 2.13 | Ap-like across 15 visits |
| J21020727+4328549 | 1.53 | 1.56 | Ap-like, one visit |
| BD+46 892A | 0.80 | 0.98 | Three usable visit ratios span 0.81–2.38 |
| TYC 503-1614-1 | 1.63 | 1.63 | Ap-like with UVES corroboration |

HD 55015 gives 0.864–0.892 across visits. Neither changing the continuum percentile from 70 to 95 nor using area reverses its combined-spectrum ranking. Keep it and BD+46 892A as chemically peculiar candidates pending optical classification. This ratio alone cannot establish magnetism. For BD+60 805 the three tabulated areas total 884.6 mÅ versus 1086.2 mÅ reported. Please specify any additional windows.

### Eu absorption survives, abundance labels remain uncertain

I evaluated all 20 archived Track B rows. The tables do not identify the two omitted from the headline 18. A sloping continuum plus Gaussian at 6645.094 Å gives single-fit profile areas of 16.8–67.5 mÅ. The median change from the 50th to 90th percentile sideband continuum is 10 mÅ in rectangular integration. For a separate fixed-center test I used σ = 0.136 Å and deleted each central pixel in turn. Even the worst deletion leaves all 20 above five formal errors in both single and allstar reductions of overlapping observations. This disfavors isolated bad pixels. The scores omit continuum systematics, correlated noise, blends and selection.

Of 41 comparison giants near [Fe/H] −1.65 with Korg [Eu/Fe] below +0.7, **19 also pass** the deletion test. Five additionally have profile areas ≥20.5 mÅ. This illustrates why detecting the feature cannot classify a star as r-II. The comparison does not estimate the survey false-positive rate.

The [GALAH element schema](https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/schema_galah_dr4_flag_x_fe) confirms the Eu upper reporting boundary. It cannot convert a model residual to an abundance lower bound. Six selections use DR3 Eu with no DR4 allstar Eu value. Of the 14 DR4 selections, 13 are within one quoted error above the [Holmbeck et al.](https://arxiv.org/abs/2007.00749) +0.7 boundary. Check [Ba/Eu] separately. The three CEMP labels have [C/Fe] near +0.72 with errors 0.12–0.14 dex. Carbon depletion on the giant branch could raise the inferred initial values.

The [Eu value-added catalog](https://academic.oup.com/mnras/article/547/2/stag209/8444584) recommends Korg for metal-poor stars. For the three unflagged matches I subtracted its [Fe/H] from its [Eu/H]. These analyses reuse GALAH observations.

| GALAH ID | DR4 [Eu/Fe] | Korg [Eu/Fe] |
|---|---:|---:|
| 230806003201269 | +0.884 ± 0.346 | +0.93 |
| 201004002101274 | +0.823 ± 0.259 | +0.76 |
| 210726003001125 | +0.745 ± 0.167 | +0.33 |

The first is promising. For **210726003001125** my allstar feature area is 16.6 mÅ versus 19.7 mÅ in its fitted model. Its CEMP-r+s assignment needs reassessment. Use consistent atmospheric parameters, CH, multiple Ba and Eu lines, isotope and hyperfine components, blends and [non-LTE corrections](https://arxiv.org/abs/2412.06277) before assigning enrichment histories.

### Reproduction

This AI-assisted audit uses public GALAH, SDSS/APOGEE and ESO data. From the repository install the adjacent requirements.txt. The command below runs offline from the supplied measurements and profile samples plus the parent results.json. Append --full to fetch the spectra and [Korg table](https://zenodo.org/records/17737173) and repeat the reductions. Both modes use fixed catalog extracts and comparison IDs. The 32 warm comparisons use clean GALAH flags, S/N above 35 and approximate matching in temperature, gravity, broadening and metallicity. The 42 Korg comparisons use eu_flag zero, log g below 2.5 and temperature below 4900 K, ranked by proximity to [Fe/H] −1.65. Removing one target leaves 41. In the optical table contrasts are per thousand. Read survey IDs as strings.
