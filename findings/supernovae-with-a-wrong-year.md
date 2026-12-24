---
id: supernovae-with-a-wrong-year
name: 37 supernovae with a wrong year
batch_count: 37
short_description: 37 typed supernovae exploded up to eight years later than their names say, and eight are counted twice
claim: At least 37 typed supernovae exploded 0.3 to 7.9 years later than their official names say, because an older detection had been reported as the discovery, in at least 20 cases a false alarm or a passing asteroid. In eight cases a second name of the same explosion carries a type too, so lists count it twice.
claim_type: correction
kind: wrong-supernova-date
uat:
- Supernovae
- Catalogs
- Time domain astronomy
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: data-plot
identifiers:
- SN 2013ld
- SN 2018lqi
- SN 2018lrd
- SN 2020fkb
- SN 2018mqc
- SN 2025agse
- SN 2018mpx
- SN 2025wxi
- SN 2023aeej
- SN 2023aeev
summary_rows:
- label: years too early
  value: 0.34 to 7.86
  dim: median 3.5
- label: reported after the real explosion
  value: 37 of 37
  dim: 18 of them within two days of its first detection
- label: with a second name
  value: '13'
  dim: in 8 of these pairs both names carry a type
- label: known asteroids
  value: '2'
  dim: (17569) 1994 LB8 and (177561) 2004 FN105
viewer_data:
  plot:
    mode: scatter
    x_label: Date in the official list (year)
    y_label: Years until the real supernova
    y_ref: 0
    series:
    - label: old detection is not public
      color: '#7A7A7A'
      points:
      - [2020.821, 5.11]
      - [2018.382, 7.26]
      - [2022.571, 2.83]
      - [2022.776, 2.45]
      - [2022.494, 2.09]
      - [2018.355, 5.03]
      - [2018.27, 5.0]
      - [2018.412, 4.33]
      - [2018.355, 4.16]
      - [2013.629, 7.86]
      - [2018.437, 0.78]
    - label: old detection was a false alarm
      color: '#B4472E'
      points:
      - [2021.506, 4.44]
      - [2018.656, 7.27]
      - [2021.681, 3.36]
      - [2021.837, 2.98]
      - [2018.346, 3.5]
      - [2019.34, 5.14]
      - [2018.96, 5.28]
      - [2022.762, 1.45]
      - [2019.65, 4.04]
      - [2018.357, 5.0]
      - [2019.362, 3.93]
      - [2018.431, 4.63]
      - [2019.576, 3.13]
      - [2018.921, 3.79]
      - [2018.656, 3.13]
      - [2018.606, 2.91]
      - [2018.656, 1.34]
      - [2019.806, 0.34]
    - label: old detection was an asteroid
      color: '#3B5BA5'
      points:
      - [2023.762, 2.07]
      - [2023.576, 2.05]
    - label: single or poor detection, not confirmed
      color: '#D9902F'
      points:
      - [2019.666, 5.96]
      - [2020.32, 3.71]
      - [2021.465, 2.47]
      - [2018.686, 1.0]
      - [2018.363, 0.7]
      - [2018.026, 2.21]
reproduce:
  command: null
  files:
  - path: findings/code/supernovae-with-a-wrong-year/wrong_years.csv
    label: All 37 names with both dates, second names and what the old detection was
  repo: https://doi.org/10.5281/zenodo.25592126
  data_inputs: Transient Name Server pages and public list; ZTF public alerts (ALeRCE) and DR24 light curves (IRSA)
credit:
  observed_by: Observers named on the Transient Name Server; Zwicky Transient Facility
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: Transient Name Server; ZTF
  release: official pages read in December 2026; ZTF DR24
  usage_rules: Public data
known_check:
  date: '2026-12-24'
  sources:
  - 'Transient Name Server: the official page of every object, with its remarks'
  - OpenAlex full text of papers, by name of every object
  - about 400 arXiv papers on supernova samples and on objects with two events
  - VizieR, VSX and Milliquas by position
  - D. Bishop's lists of removed objects
  - Zenodo, Skydex and web search by name
  result: 'Two of the 37 had been named before: SN 2013ld by Terwel et al. 2025 (arXiv:2503.19558) and SN 2018ltk by S. Smartt on its official page (14 October 2021). Kangas et al. 2022 (arXiv:2207.12059) use SN 2018lqi with its maximum of October 2019, without a remark on the name, and the registry itself moved a report from SN 2018mef to SN 2023bch on 31 January 2023. For the others no earlier report was found. SIMBAD could not be opened, and most CBET circulars are behind a paywall.'
reported_to: 'Zenodo doi:10.5281/zenodo.25592126; Transient Name Server: not yet'
---

## Plain-language summary
Thirty-seven supernovae carry the name of a year in which they had not exploded yet. An older detection, often a false alarm and twice a passing asteroid, had been taken for the first sight of the explosion.

## Introduction
Names and dates of supernovae go into counts per year and into searches for light from before an explosion. With a wrong year, one supernova can also be counted twice.

## Methods
The official dates of 18,520 typed supernovae were compared with the brightness record of ZTF at the same place. Where the explosion came later than the official date, the old detection was examined, and the official page was read for the time at which the first report was received. As a control, cases whose early light is real were left out, for example SN 2021ahpl.

## Results
The names are 0.34 to 7.86 years too early, 3.5 years in the middle. The official pages show the mistake directly: all 37 first reports were received only after the real supernova had appeared, 18 of them within two days of its first detection, but they carry the old date. The old detection was a false alarm in 18 cases, a known asteroid in two, and a single or poor detection in six. In eleven cases it is not public.

Thirteen of the 37 have a second name with the right year, and in eight of these pairs both names carry a type. SN 2018lrd and SN 2020fkb, for example, are one supernova: the spectrum behind SN 2018lrd was taken three weeks after SN 2020fkb was brightest, and it shows the same type. A published count of the supernovae in Arp 299 (Michałowski et al. 2020, arXiv:2008.08091) lists both.

## Discussion
Two of the 37 had been named before, SN 2013ld by Terwel et al. (2025) and SN 2018ltk by S. Smartt on its official page. The time stamps of the reports do not depend on our own measurements, so by our own estimate less than one of the 37 is wrong. Where the old detection is not public, only its observers can say what it was. SN 2020achd and SN 2025yla have a wrong date but the right year and are not counted.
