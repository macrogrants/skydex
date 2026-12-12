---
parent: roman-white-dwarf-infrared-excess-search
id: j1346-ztf-eclipses
title: "SDSS J134604.41+494957.3 is the known eclipsing white dwarf MGAB-V3367; ZTF shows its 5.16 h period, not claimed by our rule"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-12
summary: "ZTF peak at 0.214991 d, 4 times the highest shuffle but below one comparison star (a 1-day alias), so no period by our rule. Seven single faint points all fall at phases 0.48-0.54. VSX already lists the star as eclipsing (MGAB-V3367, 0.2149916 d)."
credit:
  observed_by: "Zwicky Transient Facility light curves and object table (IRSA); AAVSO International Variable Star Index (VSX), read through VizieR; Gaia DR3 (ESA). The parent entry used NASA Nancy Grace Roman Space Telescope commissioning data served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"
images:
  figure: findings/followups/roman-white-dwarf-infrared-excess-search/assets/j1346-ztf-eclipses/j1346_ztf.webp
  figure_caption: "SDSS J134604.41+494957.3, ZTF g, r and i folded on the 0.21499-day periodogram peak (two cycles, 20 phase bins, medians; phase 0 = maximum light in r). Orange: the single points more than 5 robust sigma fainter than the band median, all near phase 0.5. The per-band point counts in the panels (g 973, r 770, i 210) leave out these faint points."
evidence:
  - label: "ZTF data"
    value: "977 g, 772 r and 211 i points with catflags 0 over 2661 days; g+r periodogram of 885,633 frequencies, periods 0.03 to 20 d (rules T1-T2)"
  - label: "Period test (rule T3 with amendments E9, E10)"
    value: "highest peak 0.214991 d (5.160 h), power 0.081; highest of 300 shuffles 0.020; one of 10 comparison stars is higher (0.536 at 1.0024 cycles/day), the target ranks 2 of 11; so NO PERIOD is claimed"
  - label: "Amplitude at the peak"
    value: "semi-amplitude g 0.025 +- 0.004, r 0.058 +- 0.005, i 0.113 +- 0.015 mag; the same peak is the highest in r (0.214993 d) and i (0.214989 d) alone"
  - label: "Injection limit (rule T4, E9)"
    value: "0.15 mag: injected sinusoids of 0.10 mag or less are recovered in 0 of 100 trials, of 0.15 mag and more in 92, because the comparison star at 0.536 sets the threshold"
  - label: "Eclipse-like points (rule T5, E10, E18)"
    value: "6 g+r points more than 5 robust sigma faint against 0 to 2 in each comparison star; the rule calls for a box search, which was not run"
  - label: "Phases of the faint points (post hoc)"
    value: "all 7 faint points (g 4, r 2, i 1; 0.59 to 1.81 mag below the median, on 7 nights from 2018 to 2024) fall at phases 0.481 to 0.537 after maximum light; for 1000 random trial periods the median number within +-0.05 cycles of one phase is 3 and none reaches 7"
  - label: "Peak without the faint points (post hoc)"
    value: "still the highest peak, 0.214991 d, power 0.082; semi-amplitude r 0.057 +- 0.004 mag; the faint points do not make the peak"
  - label: "Known object"
    value: "AAVSO VSX: MGAB-V3367, type EA/WD, period 0.2149916 d, r 19.4 to fainter than 21.3, spectral type DA (VizieR B/vsx, queried 2026-12-12); not in the Gaia DR3 eclipsing-binary or variability-class tables; not in Chen et al. 2020 ZTF periodic variables (that query path was not shown to work); the SIMBAD query failed"
  - label: "Verdict by the pre-stated rule"
    value: "unchanged (no period claimed). The period and the eclipses are not new: VSX lists them"
reproduce:
  command: null
  files:
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/ztf_1400.json
      label: "Period search, shuffles, comparison stars, injection limit and eclipse-point count"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/cmp_1400.csv
      label: "Comparison stars: highest power, its frequency, faint-point count"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/faint_points_1400.csv
      label: "The faint points (post hoc)"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/faint_phase_1400.json
      label: "Their phases and the random-period reference (post hoc)"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/without_faint_1400.json
      label: "Periodogram and amplitudes without the faint points (post hoc)"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/tables/known_1400.json
      label: "Known-object queries and their results"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/rules_followup.txt
      label: "Rules written before the tests, with dated amendments (E18 corrects the eclipse-point test)"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f15_ztf.py
      label: "ZTF period search, shuffles, comparison stars, injections"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f24_faint_points_1400.py
      label: "Faint points"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f25_faint_phase_1400.py
      label: "Phases of the faint points"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f26_without_faint_1400.py
      label: "Periodogram without the faint points"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f27_known_1400.py
      label: "Known-object queries"
    - path: findings/followups/roman-white-dwarf-infrared-excess-search/code/j1346-ztf-eclipses/code/f32_figure_1400.py
      label: "Figure"
  data_inputs: "ZTF public light curves and object table (IRSA); AAVSO VSX, Gaia DR3 and Chen et al. 2020 through VizieR"
---
The companion-tests follow-up left the ZTF search of SDSS J134604.41+494957.3 unfinished. It has now been run under the same rules as the lead object. The parent entry flagged this white dwarf for an infrared excess, but it failed the entry's colour test.

## Findings
- **No period by the rule.** The highest peak of the g+r periodogram is at 0.214991 d (5.160 h), with power 0.081. That is four times the highest of 300 shuffles (0.020). One of the 10 comparison stars has a higher maximum: 0.536, at 1.0024 cycles per day, which is the daily sampling alias. The rule requires the target to beat every comparison star, so no period is claimed. The comparison stars' median maximum is 0.036. Remarks about that star are post hoc and do not change the verdict. The same star also sets the injection limit, 0.15 mag, which is above the measured amplitude.
- **The signal itself.** At the peak the semi-amplitude is 0.025 +- 0.004 mag in g, 0.058 +- 0.005 in r and 0.113 +- 0.015 in i, rising to the red. The r and i light curves each give the same peak on their own.
- **Faint points at one phase (post hoc).** Six g and r points lie more than 5 robust sigma below the band median, against 0 to 2 in each comparison star. Our script tested this rule wrongly for 10 comparison stars (corrected in amendment E18), so the box search that the rule calls for was not run. With i included there are 7 such points, 0.6 to 1.8 mag deep, each on a different night. On the 0.21499-day peak, all seven fall between phases 0.481 and 0.537 after maximum light. Among 1000 random trial periods, the median count within +-0.05 cycles of one phase is 3, and none reaches 7. With the seven points removed, the peak stays at the same period with the same power and amplitude, so the agreement in phase is not circular. Eclipses at minimum light fit a white dwarf passing behind a red star whose heated face is turned away at that phase. This reading is post hoc.
- **Already known.** AAVSO VSX lists the star as MGAB-V3367: type EA/WD (an eclipsing binary containing a white dwarf), period 0.2149916 d, r 19.4 out of eclipse and fainter than 21.3 in eclipse, spectral type DA. Our periodogram peak differs from that period by 5e-7 d. The period and the eclipses are therefore not new. What this note adds: the infrared excess of the parent entry belongs to a known eclipsing binary, and by its own pre-stated rule our ZTF test would not have claimed the period.

## Verdict
- By the pre-stated rule: **unchanged**, because no period is claimed. Outside the rule, the published VSX classification and the ZTF phases together make a close pair of a white dwarf and a red star very likely, the same reading as for the lead object. The parent entry's colour test rejected this object; this note does not change that test, but its result should be read against this one.

## Limits
- The box search of rule T5 was not run.
- The ZTF eclipsing white dwarf catalogues (for example van Roestel et al.) and the literature were not searched. The SIMBAD query failed. The Chen et al. (2020) query path returned no rows for its control position, so it is not shown to work.
- Our ephemeris was not compared with the VSX epoch.
- The comparison star that defeats the rule (ZTF 757214400006675) was not examined.
