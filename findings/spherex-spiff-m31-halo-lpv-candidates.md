---
id: spherex-spiff-m31-halo-lpv-candidates
name: PS1 DR2 J005907.13+415752.9
batch_count: 3
short_description: Three "new brown dwarfs" near Andromeda that pulse like giant stars in its halo
claim: Three SPIFF SPHEREx-library "New Discoveries" typed L4–L6 and lying 3.1–5.8° from M31 are candidate long-period variables, not nearby L dwarfs. Each varies by 24–43% rms in WISE W1 (2010–2020), above all 21 matched controls, with no significant proper motion. J0041's and J0059's periods are 529 and 518 d; J0055's is probably 510 d, but that rests on one UKIRT measurement. M31 distance is inferred, not measured.
claim_type: candidate reclassification
status: candidate
kind: long-period-variable-candidates
uat:
  - Long period variable stars
  - Asymptotic giant branch stars
  - Andromeda Galaxy
  - Galaxy stellar halos
moving: false
discoverer: "Will (@wstrinz), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: unwise
  blink_surveys: ["ps1", "unwise"]
  fov_arcsec: 60
coords:
  ra_deg: 14.77971
  dec_deg: 41.96469
identifiers:
  - PS1 DR2 J005907.13+415752.9
  - PS1 DR2 J004143.17+372035.9
  - PS1 DR2 J005516.07+355902.8
  - WISEA J005907.14+415752.8
  - WISEA J004143.16+372035.9
  - WISEA J005516.07+355902.9
  - SDSS J005907.12+415752.7
summary_rows:
  - label: W1 rms, 2010–2020
    value: "24%, 43%, 36%"
    dim: "J0059, J0041, J0055; controls 2–19%"
  - label: Best period (WISE, Pan-STARRS, UKIRT)
    value: "518 d, 529 d, 510 d"
    dim: "J0059, J0041 well constrained; J0055 may still be 134 d"
  - label: Mira PL distance modulus
    value: "24.5, 25.0, 24.8"
    dim: "M31 24.45; inferred, ~510–530 d periods"
  - label: Projected distance from M31
    value: "43, 54, 80 kpc"
reproduce:
  command: python3 findings/code/spherex-spiff-m31-halo-lpv-candidates/untimely_fetch.py findings/code/spherex-spiff-m31-halo-lpv-candidates/untimely_objects.csv && python3 findings/code/spherex-spiff-m31-halo-lpv-candidates/gate1_untimely.py
  files:
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/untimely_fetch.py
      label: Download unTimely epoch catalogues and cut 25′ around each object
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/gate1_untimely.py
      label: Ensemble-corrected light curves, field percentiles, period search
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/pl_check.py
      label: SPHEREx synthetic K−W1 and Mira period-luminosity consistency check
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/fig_groups.py
      label: Figure
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/untimely_objects.csv
      label: The 3 objects and 21 controls (library rows)
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/lightcurves_untimely.csv
      label: W1/W2 light curves of the three objects
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/variability_summary.csv
      label: Variability statistics for all 24 objects
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/pl_check.csv
      label: Period-luminosity check
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/spherex_synthetic_mags.csv
      label: SPHEREx synthetic J, Ks, W1, W2 per pass
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_periods.py
      label: "Correction 2026-12-21: periods from AllWISE + NEOWISE 2010–2024, SPHEREx comparison"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_periods.csv
      label: Best period and every alias, with chi-square and predicted SPHEREx change
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_periods.txt
      label: The same, readable, with control-star limits
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_ukirt.py
      label: "Update 2026-12-24: periods with UKIRT, leaving out one band at a time (needs census_periods3.py and its inputs, in the census entry)"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_ukirt.txt
      label: "Result: period margins and UKIRT penalties per alias"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_ukirt.csv
      label: "The margins as a table"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_colors.py
      label: "UKIRT and SPHEREx colours against the census stars"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/trio_colors.txt
      label: "Result of the colour comparison"
    - path: findings/code/spherex-spiff-m31-halo-lpv-candidates/lookups_2026-12-19.csv
      label: Known-object lookup log, failures included
  repo: null
  data_inputs: "unTimely neo7 catalogues (portal.nersc.gov/project/cosmo/data/unwise/neo7/untimely-catalog); SPIFF library, Zenodo 10.5281/zenodo.19051216 (QR2-2026-04-24); IRSA AllWISE source catalogue for tile lookup"
credit:
  observed_by: "WISE/NEOWISE (NASA/JPL-Caltech); SPHEREx (NASA/JPL-Caltech); Pan-STARRS1; UKIRT Hemisphere Survey"
  measured_by: "unTimely catalogue (Meisner et al. 2023); SPIFF library (Gagné et al. 2026)"
  found_by: "Will (@wstrinz), with Claude (Anthropic)"
data:
  survey: "unWISE/unTimely (WISE + NEOWISE), SPHEREx, Pan-STARRS1, CatWISE2020, UKIRT Hemisphere Survey"
  release: "unTimely neo7; SPIFF QR2-2026-04-24 (CC BY 4.0); ApJ 1009, 15 machine-readable table (revision 2); UHS DR3"
  usage_rules: "Public archive data; SPIFF library CC BY 4.0"
known_check:
  date: "2026-12-19"
  sources:
    - Skydex main and open pull requests
    - NED (30″)
    - DESI DR1 zpix (60″)
    - Gaia DR3 (20″) and DR4 (10″)
    - AAVSO VSX API (15″)
    - SIMBAD CfA mirror (15″, 2026-12-18)
    - VizieR CfA mirror, 27 named catalogues (4″, 2026-12-18)
    - OpenAlex (works citing the library paper)
    - Web search on all three designations
    - Published ApJ 1009, 15 machine-readable table
    - VarWISE extended catalogue (IRSA, 4″, added 2026-12-21)
  result: "Corrected 2026-12-21: J0041+37 is in the VarWISE catalogue as VarWISE J004143.18+372035.8 (period 523 d, class AGN); J0059+41 and J0055+35 are not. Otherwise no prior identification, redshift, variable-star entry or Skydex claim. NED lists only AllWISE IR sources; DESI DR1 has no spectrum of any of the three; the ApJ table still lists them as New Discoveries (L6, L5, L4). Failed, not non-matches: SIMBAD (CDS and CfA mirror) and the VizieR all-catalogue cone search on 2026-12-19; NED and IRSA TAP failed on 2026-12-18 but NED worked on 2026-12-19. Legacy Surveys DR9/DR10 do not cover these fields."
reported_to: "not yet"
viewer_data:
  plot:
    mode: timeseries
    x_label: MJD
    y_label: W1 (Vega mag)
    invert_y: true
    series:
    - label: J0059+41 W1 (unTimely)
      color: '#2563eb'
      points:
      - - 55213.42
        - 15.434
        - 0.033
      - - 55400.93
        - 15.962
        - 0.048
      - - 55577.09
        - 15.483
        - 0.039
      - - 56676.5
        - 15.442
        - 0.036
      - - 56865.77
        - 15.826
        - 0.045
      - - 57039.13
        - 16.132
        - 0.074
      - - 57227.62
        - 15.342
        - 0.031
      - - 57401.56
        - 15.844
        - 0.05
      - - 57593.23
        - 15.741
        - 0.046
      - - 57760.45
        - 15.445
        - 0.029
      - - 57958.81
        - 15.987
        - 0.057
      - - 58122.58
        - 15.632
        - 0.038
      - - 58322.92
        - 15.399
        - 0.032
      - - 58483.29
        - 15.995
        - 0.058
      - - 58688.73
        - 15.432
        - 0.027
      - - 58849.59
        - 15.622
        - 0.039
      - - 59054.35
        - 16.19
        - 0.073
    - label: J0041+37 W1 (unTimely)
      color: '#dc2626'
      points:
      - - 55209.64
        - 16.098
        - 0.068
      - - 55396.36
        - 15.666
        - 0.039
      - - 55573.32
        - 15.248
        - 0.029
      - - 56672.35
        - 15.449
        - 0.035
      - - 56859.84
        - 16.169
        - 0.059
      - - 57035.58
        - 15.174
        - 0.029
      - - 57223.22
        - 15.621
        - 0.04
      - - 57399.3
        - 16.16
        - 0.066
      - - 57590.74
        - 15.185
        - 0.028
      - - 57756.71
        - 15.589
        - 0.038
      - - 57952.98
        - 16.579
        - 0.075
      - - 58117.08
        - 15.106
        - 0.023
      - - 58318.61
        - 15.83
        - 0.05
      - - 58479.16
        - 16.323
        - 0.079
      - - 58685.1
        - 15.153
        - 0.028
      - - 58847.37
        - 15.879
        - 0.054
      - - 59049.96
        - 16.347
        - 0.081
    - label: J0055+35 W1 (unTimely)
      color: '#059669'
      points:
      - - 55210.11
        - 16.054
        - 0.063
      - - 55397.02
        - 16.401
        - 0.072
      - - 55573.85
        - 15.688
        - 0.039
      - - 56672.94
        - 15.687
        - 0.047
      - - 56860.17
        - 16.428
        - 0.079
      - - 57036.04
        - 15.55
        - 0.042
      - - 57223.75
        - 15.713
        - 0.042
      - - 57399.66
        - 16.286
        - 0.073
      - - 57591.1
        - 15.519
        - 0.037
      - - 57757.04
        - 16.038
        - 0.057
      - - 57953.57
        - 16.166
        - 0.065
      - - 58119.04
        - 15.545
        - 0.041
      - - 58319.13
        - 16.504
        - 0.091
      - - 58479.69
        - 16.316
        - 0.075
      - - 58685.42
        - 15.845
        - 0.054
      - - 58847.66
        - 16.52
        - 0.081
      - - 59050.49
        - 15.646
        - 0.048
---

## Plain-language summary
A new SPHEREx catalogue lists three faint red objects near the Andromeda Galaxy as newly found brown dwarfs about 250 light-years away. Ten years of WISE infrared data show all three brightening and fading by about a factor of two to three, which brown dwarfs do not do. Together with their lack of motion on the sky, this points to pulsating giant stars in Andromeda's outer halo, about 2.5 million light-years away.

## Introduction
The SPIFF SPHEREx ultracool-dwarf library (Gagné et al. 2026, ApJ 1009, 15) labels these three Pan-STARRS-selected objects "New Discoveries" of type L4–L6. Its Pan-STARRS selection uses colour cuts without a proper-motion requirement, so it can admit stationary red sources. These are its only low-proper-motion Pan-STARRS-selected entries within 6° of M31.

## Methods
We built W1 and W2 light curves from unTimely (unWISE time-resolved catalogues, 15–17 epochs, 2010–2020). After an ensemble zero-point correction per epoch, each object was compared with 250–900 isolated field sources of the same magnitude within 25′. The identical pipeline was run on two control groups: the nine low-proper-motion Pan-STARRS-selected library entries far from M31, and 12 moving Pan-STARRS-selected L dwarfs of similar SPHEREx brightness.

## Results
All three vary strongly and coherently in W1 and W2: W1 rms is 24%, 43% and 36% for J0059+41, J0041+37 and J0055+35. Their 90th-to-10th-percentile flux ratios are 1.79–2.93, at the 99.9–100th percentile of their field samples. Every one of the 21 controls stays at or below 1.63 (2–12% rms for the far low-motion entries). CatWISE gives no significant motion for J0059 (−5 ± 18, +3 ± 17 mas/yr), and none has a Gaia source. With NEOWISE data to 2024, Pan-STARRS and single UKIRT J, H and K epochs (UHS DR3) added, the best periods are 518, 529 and 510 d (J0059, J0041, J0055; method in the [census entry](https://skydex.org/m31-wise-untimely-lpv-census)). J0041's is well constrained with or without UKIRT, and VarWISE, from the same NEOWISE data, lists 523 d for it. For J0059, UKIRT now disfavours the 282 d alias (Δχ² = 12, and at least 10 whichever band is left out). For J0055, 510 d leads 134 d by Δχ² = 11, but by only 3 without its single H-band measurement, so 134 d is not excluded. If ~510–530 d are Mira periods, the O-rich Mira K-band relation gives distance moduli of 24.5, 25.0 and 24.8 (M31: 24.45), an inference, not a measurement. The two SPHEREx passes change as the WISE light curves predict, but the aliases predict nearly the same change, so this confirms the variability and not the periods.

![W1 amplitude of the three objects against both control groups, and their W1/W2 light curves](findings/assets/spherex-spiff-m31-halo-lpv-candidates/figure.webp)

## Discussion
We read these as candidate long-period AGB variables in the M31 halo, 43–80 kpc in projection from its centre. A background red AGN is the main alternative, but quasi-periodic ~500 d variability with W1−W2 of 0.3–0.7 (below the usual 0.8 AGN cut) argues against it. VarWISE does class J0041 as an AGN. J0041 has a Pan-STARRS neighbour 4.1″ away, so its amplitude is the least secure. Its K−W1 colour is also unusual: 1.29 ± 0.16 from UKIRT after phase correction (0.9–1.0 in SPHEREx), redder than 91% of our census stars. That makes J0041 the least certain of the three. SIMBAD and the VizieR all-catalogue search failed on the check date; these are recorded as failed lookups, not non-matches. A near-infrared spectrum showing giant-star gravity, or a radial velocity near M31's −300 km/s, would decide the case. J0055 still needs epochs at other times of year than WISE's to fix its period.

## Corrections
- 2026-12-20: first posted.
- 2026-12-21: (1) The entry said none of the three had a variable-star entry. That was wrong: J0041+37 is in VarWISE, typed AGN; we had not searched that catalogue. (2) Periods redone with NEOWISE to 2024. First posted as 513, 525–529 and 134 d (W1); J0055's best period is now 510 d.
- 2026-12-24, update: UKIRT photometry added. J0059's 282 d alias, previously open, is now disfavoured. J0055's 510 d passes the same threshold but depends on one measurement. J0041's unusual K−W1 colour is noted.

## AI disclosure
Anthropic Claude (Opus 5.5, in a chat session and then Claude Code) ran the archive queries and the analysis and drafted this entry. Claude (Claude Code) also prepared the 2026-12-21 corrections and the 2026-12-24 update. Will (@wstrinz) directed the work, checked it, and takes responsibility for it.
