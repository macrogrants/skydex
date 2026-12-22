---
id: wasp-121b-tres-1b-period-change-clock-errors
name: "WASP-121 b is not measurably drifting outward: clock errors behind two published claims"
short_description: "Two claims that a hot Jupiter is drifting outward trace to transit times that look clock-corrected twice"
claim: "The published orbital period growth of WASP-121 b (+13.9 ± 3.3 and +15.1 ± 0.8 ms/yr) is not supported. TESS transits from 2019 to October 2026 give -2.5 ± 3.0 ms/yr, and each claim depends on one or two transit times that are 67 s or 90 s later than the values first printed, the shift expected if a conversion from UTC to barycentric TDB was applied to times that had already been converted. A related missed correction in 21 early times shrinks the published orbital decay of TrES-1 b, which stays undecided."
claim_type: refutation
kind: transit-timing-audit
uat:
  - Transit timing variation method
  - Hot Jupiters
  - Orbital evolution
  - Ephemerides
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-22"
viewer: figure
images:
  cutout: null
  fov_arcsec: 120
  survey: auto
  figure: findings/assets/wasp-121b-tres-1b-period-change-clock-errors/figure.webp
  figure_caption: "Transit times behind three period-change claims, as used (orange) and with the clock corrected (blue)."
coords:
  ra_deg: 107.60025
  dec_deg: -39.09738
  epoch_mjd: null
identifiers:
  - "WASP-121 b"
  - "TIC 22529346"
  - "TrES-1 b"
summary_rows:
  - label: WASP-121 b, TESS only
    value: "−2.5 ± 3.0 ms/yr"
    dim: "7 sectors, 2019 to October 2026; ±3.8 after injection tests"
  - label: Adams et al. 2024
    value: "+13.9 ± 3.3 becomes +3.7 ± 3.1 ms/yr"
    dim: "first transit time put back to its 2016 printed value, 66.6 s earlier"
  - label: Kutluay et al. 2026
    value: "+18.3 ± 4.1 becomes +4.3 ± 1.6 ms/yr"
    dim: "refit of plotted points (15.1 ± 0.8 printed); two JWST times put back 89.7 s"
  - label: TrES-1 b
    value: "−16.5 ± 4.9 becomes −8.0 ± 4.5 ms/yr"
    dim: "21 early times moved from UTC to TDB; still undecided"
viewer_data: {}
reproduce:
  command: "python3 findings/code/wasp-121b-tres-1b-period-change-clock-errors/analyze.py"
  files:
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/analyze.py
      label: Every refit and clock correction quoted here
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/tess_transit_times.py
      label: Measures the TESS transit times from the public light curves, with an injection test
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/figure.py
      label: Draws the figure
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/results.json
      label: Output of analyze.py
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/tess_sector_times.csv
      label: New TESS transit time for each sector of WASP-121 b, from both codes
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/iw22_time_scale_audit.csv
      label: Database rows with a wrong time scale, with the wording in each source paper
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/adams2024_table5_rows.csv
      label: Published times, Adams et al. 2024 Table 5 (WASP-121 b and TrES-1 b)
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/kutluay2026_fig7_wasp121_digitised.csv
      label: Points read from Kutluay et al. 2026 Fig. 7
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/kutluay2026_wasp121_tess_times.csv
      label: Published TESS times, Kutluay et al. 2026 (WASP-121 b)
    - path: findings/code/wasp-121b-tres-1b-period-change-clock-errors/kutluay2026_tres1_times.csv
      label: Published times, Kutluay et al. 2026 (TrES-1 b)
  repo: null
  data_inputs: "TESS SPOC light curves of TIC 22529346 from MAST, sectors 7, 33, 34, 61, 87, 88 and 109; literature transit times from github.com/transit-timing/tt (Ivshina & Winn 2022)."
credit:
  observed_by: "NASA TESS (SPOC); original transit observers, including Delrez et al. 2016, Evans et al. 2018, Splinter et al. 2025, Charbonneau et al. 2005, Winn et al. 2007, Narita et al. 2007 and Alonso et al. 2004"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic). Earlier doubts about the WASP-121 b signal: Adams et al. 2024, Ma et al. 2025, Wu et al. 2026"
data:
  survey: "TESS; published transit times"
  release: "SPOC light curves, sectors 7 to 109"
  usage_rules: "Public NASA/MAST data; published times quoted with their sources"
known_check:
  date: "2026-12-22"
  sources:
    - "Skydex findings (no entry on the timing of WASP-121 b or TrES-1 b)"
    - "arXiv and web search for WASP-121 b and TrES-1 b timing papers"
    - "arXiv:2404.07339, 2602.01446, 2202.03401, 1506.02471, 2509.09760, 2610.19328, 2501.05704, 1411.3093, 0909.1564"
  result: "Wu et al. 2026 (arXiv:2610.19328) already found the WASP-121 b claim inconsistent with their data and Ma et al. 2025 (arXiv:2501.05704) measured no change. No source found that names the clock errors behind the two claims."
reported_to: "not yet"
---

## Plain-language summary
Two papers reported that the 30.6-hour orbit of the hot Jupiter WASP-121 b is getting about 14 or 15 milliseconds longer every year, as if the planet were drifting away from its star. New TESS transits up to October 2026 show no such change, and each claim turns out to lean on one or two transit times that appear to have had the same clock correction applied twice.

## Introduction
Slow period changes show whether close-in planets spiral in or out, and one mistimed point far from the rest can fake such a signal. Adams et al. (2024) reported +13.9 ± 3.3 ms/yr for WASP-121 b and Kutluay et al. (2026) +15.1 ± 0.8, while Ma et al. (2025) and Wu et al. (2026) found no change.

## Methods
Transits in seven TESS sectors were timed twice with separate code, agreeing within 4.3 s in every sector. The literature times behind the two claims were then compared with the values printed in their source papers, and so were 3,752 literature rows of the Ivshina & Winn (2022) database, using the 459 source papers that could be obtained. As a control, the refits first reproduce both published fits with no time changed; the quadratic term printed by Kutluay et al. implies 18.3 ms/yr, not the 15.1 they quote.

## Results
| Data | Rate as used (ms/yr) | Rate with the clock corrected | ΔBIC for a changing period |
| :--- | :--- | :--- | :--- |
| WASP-121 b, TESS only | | −2.5 ± 3.0 | −1.2 |
| WASP-121 b, Adams et al. | +13.9 ± 3.3 | +3.7 ± 3.1 | 37.6 → −1.5 |
| WASP-121 b, Kutluay et al. | +18.3 ± 4.1 | +4.3 ± 1.6 | 13.9 → 2.7 |
| TrES-1 b, Adams et al. | −16.5 ± 4.9 | −8.0 ± 4.5 | 69.2 → 12.7 |

- **Adams et al.:** the first time, a composite of 2013 and 2014 transits, came through the database as 2456635.70909. Delrez et al. (2016) print 2456635.70832 and label it HJD_TDB; reading that as HJD_UTC adds exactly the 66.6 s difference. A constant period from TESS alone lands 5 ± 8 s from the printed value and 72 s from the database value. (An appendix fit in the 2016 paper gives 2456635.7077 in BJD with no scale stated; read as UTC, it agrees with the main value to 14 s.) Four HST times in the same table appear never to have been converted; with those fixed too, a constant period fits all 93 times (χ² = 90.5, ΔBIC −0.1).
- **Kutluay et al.:** two JWST/NIRISS times are plotted 89.7 s later than Splinter et al. (2025) print them; converting the printed values from UTC to BJD_TDB would add 89.6 s. As printed, they already fall within 4 s of the TESS line.
- **TrES-1 b:** 21 times from 2004 to 2007, printed as plain HJD, were listed as BJD_TDB with no conversion.
- **Database:** WASP-68 and WASP-72 also appear corrected twice, and one row each for HAT-P-16, 25, 29, 35 and 38 not corrected at all.

## Discussion
The causes are inferred from printed numbers (arXiv versions, plus the published 2016 paper): the original time stamps were not available, and the Kutluay et al. points were read from their figure. Changes of a few ms/yr in either direction are still allowed for WASP-121 b, and the Kutluay et al. list for TrES-1 b keeps a decay of −14.8 ± 4.1 ms/yr after correction, so that claim is reduced and not refuted. The decisive check is for the original authors to confirm the time scale of the 2013 epoch and of the two JWST times.
