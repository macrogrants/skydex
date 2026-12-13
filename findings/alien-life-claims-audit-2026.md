---
id: alien-life-claims-audit-2026
name: 'Are we alone? Every alien-life claim and candidate signal our lanes checked, December 2026'
short_description: 'Audit of 67 checked alien-life claims and candidate signals: none held up as evidence of technology or life'
claim: 'Of 89 alien-life claims and candidate signals gathered in December 2026 (59 Breakthrough Listen signals of interest, 24 infrared-excess objects, 6 claims that 3I/ATLAS may be artificial), 67 could be put through a check and none held up as evidence of technology or life; this is not "all disproved", because some remain unexplained in the same way known natural objects do.'
claim_type: audit
kind: technosignature-claims-audit
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/alien-life-claims-audit-2026/tally.webp
  figure_caption: 'Released verdicts per family. Radio: 10.5281/zenodo.25146855. Infrared (the unlabelled 1 is natural explanation SECURE): 10.5281/zenodo.25147066. 3I/ATLAS: 10.5281/zenodo.25140778.'
identifiers:
- doi:10.5281/zenodo.25153152
summary_rows:
- label: gathered / put through a check
  value: 89 / 67
  dim: 59 radio signals of interest (37 scored) · 24 infrared-excess objects · 6 claims that 3I/ATLAS may be artificial
- label: held up as evidence of technology or life
  value: '0'
  dim: not "all disproved" - unexplained ≠ debunked ≠ artificial
- label: radio signals of interest
  value: 23 RFI SECURE · 8 RFI LIKELY · 6 UNEXPLAINED
  dim: 2 of the 6 already called interference by their own authors; 4 not re-detected, sensitivity unknown
- label: infrared excess
  value: 5 no excess · 1 SECURE · 9 LIKELY · 9 UNEXPLAINED
  dim: 5 of 6 known debris disks also get UNEXPLAINED
- label: 3I/ATLAS
  value: 2 contradicted · 1 fits outgassing · 1 untestable · 2 recomputed
  dim: method gate not validated
- label: our own searches
  value: DESI laser lines · ZTF deep dimmers
  dim: 'DESI: "no compelling evidence of a technosignature"; ZTF: one fading star, nature undetermined, never framed as a technosignature'
reproduce:
  command: 'no new analysis; SOURCES.md maps every number to a released record'
  files: []
  repo: https://github.com/rpinho/alien-life-claims-audit-2026
  data_inputs: 'released records: 10.5281/zenodo.25146855, 25147066, 25140778, 25151007, 25142129; Skydex tyc-5808-328-1 follow-ups at commit ad10a76'
credit:
  observed_by: 'Breakthrough Listen (GBT, Parkes), WISE/NEOWISE, Legacy Surveys, Gaia, DESI, ZTF, MPC observers'
  measured_by: 'Ricardo Pinho (@rpinho), with AI agents (Claude); the 865.68 nm review by Craig Vander Galien, Joshua Wolk, Siam Siraji and Varun Mathur (@twobitapps)'
  found_by: 'the original authors of the nine radio paper families; Farouk Elghamry (@pharaouk), Paul Barbaste (@Paulhb7), Suazo et al. 2024, Tim Lehmann (@TiLe08), Sahin Torlakcik (@torlakciksahin) / Dyson Atlas, chiefofautism (framing not verified); Hibberd, Crowl & Loeb 2025 and Loeb; Cameron Buccellato (@astronomy-AI)'
data:
  survey: as listed per family
  release: public archives and released records
  usage_rules: public data
known_check:
  date: '2026-12-13'
  sources: [Zenodo records listed, Skydex]
  result: 'An audit of released records; no new analysis.'
reported_to: 'Zenodo, DOI 10.5281/zenodo.25153152'
---

## Evidence
- An audit of every alien-life claim and candidate signal our open-science lanes checked in December 2026, plus a survey of the detection methods (radio narrowband, optical/IR laser lines, infrared excess, transit/dimming, biosignatures, interstellar objects): what each can detect, at what sensitivity, and what our searches covered.
- It adds no new analysis. Every number is taken from a released record, and SOURCES.md in the repository maps each one to its file and line.
- A blind AI referee checked fidelity to the sources in two rounds (MINOR REVISION both times; the five framing findings of round 1 were fixed).

## Measured
| family | items | released result | DOI |
|---|---|---|---|
| Radio narrowband (Breakthrough Listen signals of interest) | 59 gathered, 37 scored | 23 RFI SECURE, 8 RFI LIKELY (band test alone), 6 UNEXPLAINED | 10.5281/zenodo.25146855 |
| Infrared excess (projects framed around Dyson-style waste heat) | 24 | 5 no excess, 1 natural explanation SECURE, 9 LIKELY (soft flag only), 9 UNEXPLAINED by contamination | 10.5281/zenodo.25147066 |
| 3I/ATLAS (claims that it may be artificial) | 6 | 2 contradicted by published measurements, 1 the right size for outgassing (a weak test), 1 untestable as quoted, 2 probability numbers recomputed; method gate not validated | 10.5281/zenodo.25140778 |
| Gaia DR4 865.68 nm line (TYC 5808-328-1) | 1 | reviewed by others on Skydex, not by our lanes: unproven, technological origin not supported | Skydex tyc-5808-328-1-gaia-dr4-865nm-transient |
| Our DESI laser-line search | 1,001,833 spectra | "no compelling evidence of a technosignature"; 4 repeating unexplained narrow lines on faint targets that need follow-up spectra | 10.5281/zenodo.25151007 |
| Our ZTF dimming search | 7,568,652,529 rows | 1 new fading star, nature undetermined; never framed as a technosignature | 10.5281/zenodo.25142129 |
| K2-18b biosignature | 1 | in progress; nothing released | - |

## Inferred
- "Held up" means the item still stands as evidence of technology or life after the check. None does.
- That is not the same as explained. Some items were explained or contradicted, some were not refuted but are not evidence either (for example the infrared LIKELY flags and three of the 3I claims), and some stay unexplained in the same way known natural objects do.
- Not all of these were claims of alien life: many radio signals of interest were called interference by their own authors, Hestia-1's finder favours natural dust, and Lehmann's finder calls it a false positive.

## Confidence
- Each released record states its own limits; the audit carries them. For example, the radio pipeline as we ran it found 0 of 1,235 injected signals at setigen S/N 8-25, the DESI search claims no whole-chain completeness, and the ZTF search skips the Galactic plane.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) did the analysis in each lane and wrote the audit; a separate blind AI referee checked it against the sources.

## Left out
- The K2-18b re-analysis had not been released when the audit was written, so no result is quoted.
- A cosmic-ray update by the 865.68 nm finder could not be located on Skydex at commit ad10a76 and is not used.

## Open questions
- The UNEXPLAINED infrared stars need spectra or resolved mid-infrared imaging; ZTF21aatsofn needs a spectrum; the four repeating DESI lines need follow-up spectra.

## Reproduce
Repository https://github.com/rpinho/alien-life-claims-audit-2026 (AUDIT.md, SOURCES.md, copies of the released records under sources/), Zenodo DOI 10.5281/zenodo.25153152.

## Corrections
None yet.
