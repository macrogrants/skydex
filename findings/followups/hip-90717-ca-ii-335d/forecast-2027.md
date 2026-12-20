---
parent: hip-90717-ca-ii-335d
id: forecast-2027
title: "HIP 90717 · A 2027 spectroscopic test of the inner-pair hypothesis"
kind: follow-up
author: "Tymoteusz Pers (@timlogy)"
date: "2026-12-20"
summary: "A fit to 23 paired Gaia spectra predicts a +39.3 km/s change in broad minus narrow velocity between May and October 2027. August can discriminate between two candidate periods. The third star remains unconfirmed."
evidence:
  - label: "Historical sample"
    value: "45 Gaia RVS transits, 23 paired in 17 groups"
  - label: "October minus May"
    value: "+39.3 km/s if the templates trace an inner pair"
  - label: "August minus May"
    value: "+38.1 or −8.4 km/s with two different phase estimates"
images:
  figure: findings/followups/hip-90717-ca-ii-335d/assets/forecast-2027/forecast.webp
  figure_caption: "Conditional velocity differences in 2027. The shaded band measures sensitivity within the two-template fit only."
reproduce:
  command: "python findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/hip13_forecast.py"
  data_inputs: "Derived Gaia DR4 RVS measurements and three illustrative outer orbits, included below"
  files:
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/hip13_forecast.py
      label: "Refit seven velocity models and test sensitivity"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/hip13_gravity.py
      label: "Simulate gravitational perturbations"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/hip13_score.py
      label: "Evaluate future measurements without refitting"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/input.csv
      label: "Gaia DR4 derived transit measurements"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/outer.csv
      label: "Three visual orbit scenarios"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/clocks.csv
      label: "Fixed orbital parameters for scoring"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/windows.csv
      label: "Signed predictions for each observing window"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/daily.csv
      label: "Daily predictions in km/s at 00 UTC"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/sensitivity.csv
      label: "Residual perturbations and deletion ranges"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/omit.csv
      label: "Delete one paired group at a time"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/swaps.csv
      label: "Reverse the assignments in one group at a time"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/validation.csv
      label: "Held-out paired-group errors in km/s"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/outer_predictions.csv
      label: "Visual orbit velocities and separations"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/gravity.csv
      label: "384 illustrative three-body trials"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/schedule.csv
      label: "Possible observing intervals and midpoint predictions"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/observed_template.csv
      label: "Empty input for future nightly measurements"
    - path: findings/followups/hip-90717-ca-ii-335d/code/forecast-2027/protocol.md
      label: "Observing plan, scoring rules and reproduction"
---

## A test for independent observers

HIP 90717 (HD 170566, WDS 18305−1052, Gaia DR4 4154933568122610944) is a known visual pair. Could one point itself contain two stars? The [original finding](https://skydex.org/hip-90717-ca-ii-335d) concerns variability in blended calcium lines. This forecast tests a **conditional interpretation** of that signal. All fits use archival data. No 2027 measurements enter the analysis.

Let D be the radial velocity of the broad profile minus that of the narrow profile, positive for recession of the broad component relative to the narrow one. Identify the profiles by their spectra throughout, even if they cross. Compare changes in D to remove a constant template offset. The table gives predicted fast contributions in km/s, averaged every six hours over inclusive UTC dates.

| 2027 window | Two-template fit | Ca II core timing | Fixed year |
| --- | ---: | ---: | ---: |
| May 9–16 | −23.0 | −11.5 | −35.3 |
| June 8–15 | −33.5 | −21.2 | −30.9 |
| July 9–16 | −6.6 | −30.0 | −2.5 |
| August 9–16 | +15.1 | −19.9 | +8.4 |
| September 9–16 | +18.4 | +11.3 | +12.7 |
| October 15–22 | +16.3 | +22.2 | +14.2 |
| **October minus May** | **+39.3** | **+33.6** | **+49.6** |

The primary prediction is a **+39.3 km/s change** in D, with fast changes of +22.6 and −16.7 km/s in the broad and narrow profiles. Three illustrative visual orbits alone give absolute changes of only 0.27–1.63 km/s. The two endpoints also admit a one-year cycle. Add August and at least one other intermediate window. The predicted August minus May changes differ particularly strongly at +38.1 and −8.4 km/s for the first two models.

## Why this could fail

Of 45 Gaia RVS transits, only 23 in 17 groups have paired velocities. The primary fit uses their signed differences because these match the proposed measurement. Its local period is 332.31 d. The 335.44 d alternative takes its phase from all 45 calcium cores and fits the velocity amplitudes on the paired subset. Both use the same underlying spectra. A 1,000-draw visit-level sensitivity test gives +26.6 to +46.8 km/s for the primary change (5th–95th percentiles). It assumes the selected period family, sample and profile assignments. It does not quantify the probability of a third star.

[Gaia template identities](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_double.html) need not track physical stars. Removing any one paired group gives +31.5 to +42.7 km/s. Reversing the single pair in group 13 instead raises the in-sample RMS from 1.51 to 1.90 km/s yet changes the forecast to −3.7 km/s. A separate wing-only timing fit gives −42.5 km/s. Blending, line-shape changes, pulsations and seasonal sampling remain concerns. No third spectrum has been established.

## Proposed decision rule

Obtain high-resolution spectra on at least three usable nights in each endpoint window with one stable setup. Repeat within nights, test recovery of blended profiles with injections and check independent photospheric lines outside the calcium triplet. Flag ambiguous decompositions before scoring. Report all attempts.

Compare the unweighted October and May nightly means. The directional screen requires an increase of more than three times the scatter estimate defined in the protocol, a rising broad-profile velocity and a falling narrow-profile velocity. With at least four windows including both endpoints, also compare all frozen predictions against a constant and a fixed year at the actual times, allowing one offset per model. Keep the primary result even if another model wins. A positive screen alone cannot identify a third star. An unresolved spectrum is inconclusive.

The attached protocol, derived inputs and scripts specify the calculations. The [published visual orbit](https://www.astro.gsu.edu/wds/bsl/cir209.pdf#page=11) and two long-period alternatives are illustrative. This work uses ESA Gaia observations processed by DPAC.

Tymoteusz Pers initiated the search and requested this prospective test. OpenAI Codex performed the numerical analysis and drafted the protocol and text.
