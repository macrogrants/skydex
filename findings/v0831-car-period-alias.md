---
id: v0831-car-period-alias
name: "V0831 Car: 14.758 d period is an alias of 1.0712 d"
batch_count: null
short_description: "A bright binary listed at 14.8 days really repeats every 1.07 days"
claim: "The VSX period of V0831 Car (14.758 d, from ASAS-3) is an alias; TESS shows an EB with P = 1.071186 d, the ASAS-3 data refold cleanly at that period, and TESS shows an additional 0.1830 d signal (0.01 mag), possibly beta Cep pulsation."
claim_type: refinement
kind: "eclipsing binary (period correction)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-11-24"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/v0831-car-period-alias/figure.webp
  figure_caption: "Top: TESS fold at 1.0712 d. Middle: TESS periodogram with 1/14.758 d marked, and O-C of sector minima. Bottom: ASAS-3 folded at the short period and at 14.758 d."
coords:
  ra_deg: 168.81036287861
  dec_deg: -60.16465401452
  epoch_mjd: null
identifiers: ["V0831 Car", "V831 Car"]
summary_rows:
  - label: "VSX period"
    value: "14.758 d (EA:)"
  - label: "revised period"
    value: "1.071186 d (EB), 7 TESS sector minima 2019 to 2026"
  - label: "extra signal"
    value: "0.1830 d, about 0.01 mag in TESS"
  - label: "range"
    value: "7.70 to 7.80 V (unchanged)"
reproduce:
  command: "Download code.zip from https://vsx.aavso.org and follow its README"
  files:
    - path: findings/assets/v0831-car-period-alias/figure.webp
      label: "TESS fold, periodogram, O-C and ASAS-3 folds"
  repo: "https://vsx.aavso.org"
  data_inputs: "TESS SPOC 2-min (sectors 64, 90, 99, 100) and QLP (10, 11, 37) light curves; ASAS-3 V photometry"
credit:
  observed_by: "NASA TESS; ASAS-3"
  measured_by: "TESS-SPOC and QLP; ASAS-3"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "TESS; ASAS-3"
  release: "TESS sectors 10 to 100; ASAS-3 (2000 to 2009)"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-11-24"
  sources: ["AAVSO VSX record and revision history", "IJspeert et al. 2021", "Gaia DR3 (Mowlavi et al. 2023)", "Otero 2007 (OEJV 72)", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "The 1.07 d period was already published by IJspeert et al. (2021) and Gaia DR3 (Mowlavi et al. 2023); VSX still carries 14.758 d. This entry shows why the 14.758 d value is an alias and asks VSX to update."
reported_to: "AAVSO VSX revision 853558 (submitted 2026-11-24, pending; VSX closed to new submissions until its 2027 rebuild)"
---

## Evidence
- TESS SPOC and QLP light curves show a continuous binary light curve with unequal minima, 0.097 and 0.078 mag deep in the TESS band.
- In the ASAS-3 data of Otero (2007), 14.758 d is an alias: the dominant half-period signal (1.8671 c/d) has an alias at 2 c/d + 1 c/yr minus 1.8671 = 0.1356 c/d (7.38 d, doubled to 14.75 d).
- Refolded at 1.07115 d, the same ASAS-3 data give 7.70 to 7.80 V, and Otero's epoch falls on a primary minimum.

## Measured
- Linear fit to seven sector minima: P = 1.0711855 +/- 0.0000017 d (errors scaled by reduced chi2 = 243); O-C reaches +/- 7 min with a parabolic trend.
- Residual signal at 5.466 c/d (P = 0.1830 d, semi-amplitude 5.1 ppt).

## Inferred
- Type EB (unequal minima, continuous light changes). The 0.1830 d signal fits beta Cep pulsation in a B1/2 giant, but TESS pixels cannot say which component pulsates.

## Confidence
Computed: period and alias arithmetic. Judgment call: the pulsation interpretation.

## Left out
- The O-C trend is not modelled.

## Open questions
- Whether VSX accepts the revision when moderation resumes.

## Corrections
