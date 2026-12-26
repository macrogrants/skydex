---
id: breakthrough-listen-mirrored-comparison-scans
name: 'Seven Breakthrough Listen observations of 2016 had no comparison scan near the star, and more events passed their on/off test'
short_description: 'Seven star observations of 2016 had no nearby comparison and hold 12 of 32 flagged, later rejected, radio events'
claim: 'The survey''s authors (Price et al. 2020) had already rejected every event counted here as interference. In 7 of the 994 complete L-band sets of their 1,327-star Breakthrough Listen survey that we could rebuild from the public archive (the paper lists 1,013), all from 6 to 22 May 2016, the star was observed correctly but all three comparison scans were 23 to 32 degrees away, at the mirror-image declination. These sets hold a median of 25 events seen only on the star, against 3 in ordinary sets; 12 of the 32 L-band events labelled "Requires follow up" in the released table; and all four L-band events shown in Figure 7 of the paper. That hydrogen in these scans favours the mirror-image field was reported before us by Bulutoglulari (2026) and, for one of the seven sets, by Molty (2026); our check agrees.'
claim_type: archival audit
kind: technosignature-vetting
uat:
- Search for extraterrestrial intelligence
- Technosignatures
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  survey: auto
  figure: findings/assets/breakthrough-listen-mirrored-comparison-scans/figure.webp
  figure_caption: 'Events seen only on the star (above the detection threshold in the star scans alone), against the distance to the nearest of the three comparison scans, for 994 L-band sets. Blue: all three comparison scans at the mirror-image declination. Orange: one or two of them. Green: star and comparison scans all mirrored, so close to each other. Grey: ordinary sets.'
identifiers:
- 'Breakthrough Listen, GBT L band, HIP 99572 (MJD 57514)'
- 'Breakthrough Listen, GBT L band, HIP 116758 (MJD 57516)'
- 'Breakthrough Listen, GBT L band, HIP 54677 (MJD 57517)'
- 'Breakthrough Listen, GBT L band, HIP 56802 (MJD 57522)'
- 'Breakthrough Listen, GBT L band, HIP 1444 (MJD 57522)'
- 'Breakthrough Listen, GBT L band, HIP 100064 (MJD 57529)'
- 'Breakthrough Listen, GBT L band, HIP 113409 (MJD 57530)'
summary_rows:
- label: Events seen only on the star
  value: median 25 per set
  dim: 3 in 976 ordinary sets
- label: Events labelled for follow-up
  value: 12 of 32, in all 7 sets
  dim: the other 20 in 16 of 987 sets; all rejected by the survey
- label: Comparison scans
  value: 23 to 32 degrees from the star
  dim: planned at a few degrees
reproduce:
  command: 'cd findings/code/breakthrough-listen-mirrored-comparison-scans/ && python3 check_numbers.py'
  files:
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/README.md
    label: What each file is
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/check_numbers.py
    label: Recomputes the quoted numbers from the tables
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/sets.csv
    label: The 994 sets, with comparison-scan distances, timing and event counts
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/scans_7_sets.csv
    label: The 42 scans of the seven sets, with timing and hydrogen-line fits
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/events.csv
    label: The survey's 4,522 L-band events with its own labels, the 165 of the seven sets marked
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/flagged_events.csv
    label: The 32 L-band events labelled for follow-up, with the results of Cold Case SETI
  - path: findings/code/breakthrough-listen-mirrored-comparison-scans/make_figure.py
    label: Draws the figure
  repo: null
  data_inputs: Public data, listed under data. The scans themselves are not attached.
credit:
  observed_by: Breakthrough Listen (Green Bank Telescope)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Effect on the event lists: Haden Wasserbaech, working with Claude AI agents. Hydrogen evidence for the mirror-image field in 60 of the 65 scans: M. Bulutoglulari. The same for the MLc6 comparison scans and for the 12 star scans of HIP 69562, HIP 23512, HIP 23932 and HIP 71253: J. Molty. List of the scans with a lost sign: I. Volynets; count of 12 star scans among them: L. Persechini. Results for the flagged events: L. Persechini, Cold Case SETI. Traces of MLc4, MLc5 and MLc6 in their comparison scans: C. C. Norton, seti-tools.'
data:
  survey: Breakthrough Listen; LAB hydrogen survey; Hipparcos
  release: Breakthrough Listen open data archive (listed 2026-12-23); L-band event table of Price et al. 2020 (10.5281/zenodo.7600403)
  usage_rules: 'Public data. Breakthrough Listen: Lebofsky et al. 2019, Price et al. 2020. LAB hydrogen survey: Kalberla et al. 2005, as maps by Land & Slosar 2007 from NASA LAMBDA. Hipparcos: van Leeuwen 2007. Results for the flagged events: Cold Case SETI, L. Persechini, MIT licence. The Green Bank Observatory is a facility of the U.S. National Science Foundation operated by Associated Universities, Inc.'
known_check:
  date: '2026-12-26'
  sources:
  - Skydex entries and pull requests; ADS full text; arXiv; Zenodo; GitHub; SETI Commons
  - Bulutoglulari 2026 (10.5281/zenodo.25502130 and 10.5281/zenodo.25533033); Molty 2026 (10.5281/zenodo.25241481)
  - Volynets 2026 (github.com/ivolunu-rgb/bl-declination-sign-audit); UCBerkeleySETI/breakthrough issue 19 (dvgyl); kriskrajnovich8-spec 2026 (SETI Commons C-00098)
  - Persechini 2026, Cold Case SETI (10.5281/zenodo.25565714, repository as of 2026-12-26); Pinho 2026 (10.5281/zenodo.25209489)
  - Price et al. 2020; Ma et al. 2023; Margot et al. 2023; Painter et al. 2025 (arXiv:2412.05786)
  - Norton 2026, seti-tools (github.com/CharlesCNorton/seti-tools, papers/ml_signals), which does not discuss the pointing; Aparicio 2026 (Skydex december-2026-15-unexplained-claims-forensic-audit)
  result: 'The mirrored pointing was already public. We found no earlier count of what it did to the event lists. The audit by kriskrajnovich8-spec covers header positions of star scans, not the comparison scans.'
reported_to: not yet
---

## Plain-language summary
This revives no signal: the survey's authors (Price et al. 2020) had already rejected every event counted here as interference. Breakthrough Listen points at a star, then at a comparison spot a few degrees away, three times over (one set). Local interference should show up in both. In spring 2016 a minus sign was apparently lost, and some comparison scans were made at the mirror-image place across the celestial equator. Seven sets then had no comparison near the star. Six of them show far more events "seen only on the star" than usual.

## What was known
- Volynets listed, among other header faults, 195 files (65 scans) of stars at declination -10 to -20 that had lost the minus sign.
- Hydrogen gas in our galaxy gives a radio line whose shape differs from place to place in the sky, so it shows roughly where the telescope pointed. Bulutoglulari found that this line favours the mirror-image field in all 60 usable scans, 36 of them decisively by the preprint's own rule, and that the time between scans broadly agrees.
- Molty found the same for HIP 56802, whose comparison scans the NRAO archive itself places 29 degrees away.
- Persechini (Cold Case SETI) noticed that the events labelled for follow-up come mostly from stars of low declination in a few months of 2016, and left the cause open.

We add the effect on the event lists.

## Results
| L-band sets (1.1 to 1.9 GHz) | Number | Events per set, median | Range |
|---|---|---|---|
| All three comparisons mirrored | 7 | 25 | 9 to 30 |
| One or two mirrored | 7 | 4 | 1 to 12 |
| Star and comparisons mirrored | 4 | 3.5 | 2 to 10 |
| Ordinary | 976 | 3 | 0 to 37 |

"Seen only on the star" means above the detection threshold in the star scans alone. One event here is one "event group" of the survey's table, which joins detections close together in frequency.

The seven sets hold 12 of the 32 L-band events labelled "Requires follow up" in the released table, at least one each, and all four L-band events in Figure 7 of the survey paper. Cold Case SETI found 9 of the 12 in the far comparison scans too, where they were too weak to count, and a tenth toward other stars. The survey's authors describe this weakness of the method themselves.

The same recordings hold the signals MLc4, MLc5 and MLc6 of Ma et al. (2023) and three of the six candidates in Figure 10 of Painter et al. (2025). All six had already been judged interference or likely interference: MLc4 and MLc5 by Margot et al. (2023), MLc6 by Molty, the other three by Painter et al., and all three MLc signals by Norton (2026), who found faint traces of them in these same far comparison scans, added together.

## Ruled out
| Idea | Check |
|---|---|
| The star was missed too | The 21-cm hydrogen line in the scans, compared with the LAB sky survey, fits the star in all 18 usable star scans. The 3 of HIP 113409 cannot decide |
| Only the label is wrong | Hydrogen fits the mirror place in all 21 comparison scans. Scans start on average 398 to 415 s apart in the seven sets, 336 to 372 s in 20 ordinary sets of the same days, which fits the longer trip |
| Season, or low southern stars | 12 ordinary sets of the same weeks with stars at declination -20 to -5: median 4, maximum 15. With the seven that makes 19 sets; only 4 of the 50,388 ways to pick 7 of them hold as many events |

## Limits
- Seven sets within 17 days; events in one set are not independent.
- HIP 54677, with the best-known signals, has only 9 events, which is not unusual.
- That the far comparison scans let the extra events through is an inference: we counted events and did not filter the raw spectra again with nearby comparison scans.
- One of our hydrogen fits slightly preferred the star's own place for one of the 21 comparison scans (HIP 609).
- Why the sign was lost is unknown. We did not have the antenna's own position records; the hydrogen line tells the two places apart and the timing agrees, but neither gives an exact pointing.

## Also affected
HIP 69562, HIP 23512, HIP 23932 and HIP 71253 were themselves observed at the mirror place, judging by the hydrogen line (our fit and those of Bulutoglulari and Molty) and by the NRAO records that Molty quotes. Molty asks for the telescope's own position records to be checked before any survey count is corrected. HIP 23512 was repeated correctly on 30 May 2017. For the other three the archive listing shows later S-band scans on the star, but no L-band scan.
