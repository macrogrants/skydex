---
id: thirteen-false-supernovae
name: Thirteen supernovae that were stars or galaxy cores
batch_count: 13
short_description: 13 objects in the official supernova lists are ordinary stars or flickering galaxy cores, the oldest from 1953
claim: 'Thirteen objects that stand in the official lists as supernovae are something else: seven are stars of our Galaxy (SN 1953L, 1988aa, 2000aw, 2000be, 2000bl, 2001ao, 2001as) and six are active galaxy cores (SN 1998db, 2000ay, 2001by, 2001cb, 2019gwl, 2025awl). No earlier report that says so was found.'
claim_type: correction
kind: misidentified-supernova
uat:
- Supernovae
- RR Lyrae variable stars
- Active galactic nuclei
- Catalogs
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutouts:
  - src: findings/assets/thirteen-false-supernovae/plate-1953.webp
    label: 'Palomar plate of 14 October 1953: SN 1953L at the cross; the fainter spot is the core of the galaxy UGC 3267'
  - src: findings/assets/thirteen-false-supernovae/plate-1994.webp
    label: 'Palomar plate of 31 October 1994: the star has moved 7.4 arcsec and now stands in front of that core'
  fov_arcsec: 61
  scale_label: null
  figure: findings/assets/thirteen-false-supernovae/figure.webp
  figure_caption: 'Top: SN 1953L in 1953 and 1994 (blue: report, orange: star). Bottom: the core listed as SN 2019gwl flares again and again.'
coords:
  ra_deg: 78.943833
  dec_deg: 71.461556
  epoch_mjd: null
identifiers:
- SN 1953L
- Gaia DR4 498064787267291136
- SN 1988aa
- SN 2000aw
- SN 2000be
- SN 2000bl
- SN 2001ao
- SN 2001as
- SN 1998db
- SN 2000ay
- SN 2001by
- SN 2001cb
- SN 2019gwl
- SN 2025awl
summary_rows:
- label: stars of our Galaxy
  value: 7 of 13
  dim: three RR Lyrae stars, an eclipsing pair, three others
- label: active galaxy cores
  value: 6 of 13
  dim: redshift 0.031 to 1.335
- label: SN 1953L
  value: orange dwarf, 172 pc
  dim: within 0.3 arcsec on both plates of 1953
- label: expected wrong cases
  value: 0.4 of 13
  dim: our own estimate
reproduce:
  command: python3 findings/code/thirteen-false-supernovae/figure.py
  files:
  - path: findings/code/thirteen-false-supernovae/cases.csv
    label: All 13 cases with positions, tests and earlier work
  - path: findings/code/thirteen-false-supernovae/figure.py
    label: Draws the figure from the tables in data/
  - path: findings/code/thirteen-false-supernovae/sn1953l_plate_1953.csv
    label: Plate cut-out of 1953 around the place of SN 1953L
  - path: findings/code/thirteen-false-supernovae/sn1953l_plate_1994.csv
    label: Plate cut-out of 1994
  - path: findings/code/thirteen-false-supernovae/sn2019gwl_core_gaia.csv
    label: Light of the core of IC 1337, Gaia DR4
  - path: findings/code/thirteen-false-supernovae/sn2019gwl_core_ztf.csv
    label: Extra light of the same core, ZTF
  repo: https://doi.org/10.5281/zenodo.25592126
  data_inputs: Gaia DR4 (ESA); Digitized Sky Survey (STScI); SDSS; ZTF alerts and DR24; NEOWISE; DESI DR1; Open Supernova Catalog; Transient Name Server
credit:
  observed_by: Observers named in the discovery circulars and on the Transient Name Server; Palomar Sky Surveys; ESA Gaia (DPAC); SDSS; ZTF; NEOWISE; DESI
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: Gaia; Digitized Sky Survey; SDSS; ZTF; NEOWISE; DESI
  release: Gaia DR4; ZTF DR24; DESI DR1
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
  result: No earlier report that these 13 are no supernovae was found. SN 1953L had been marked as doubtful in the Asiago catalogue and by Lennarz et al. 2012 (A&A 538, A120), without naming the star. Hakobyan et al. 2012 (arXiv:1206.5016) list the star or core itself as the host galaxy of seven of them. SIMBAD could not be opened, and most CBET circulars are behind a paywall.
reported_to: 'Zenodo doi:10.5281/zenodo.25592126; Transient Name Server: not yet'
---

## Plain-language summary
Thirteen objects that stand in the official lists as exploding stars are something else. Seven are stars of our own Galaxy, and six are galaxy cores in which a black hole swallows gas and flickers.

## Introduction
Supernova lists are used to count how often stars explode and how far away they are, so wrong entries matter. Gaia DR4 now gives motions and brightness records that can be compared with reports of past decades.

## Methods
About 60,000 reports in the Open Supernova Catalog and 18,520 typed supernovae were compared with Gaia DR4 stars moved back to the date of the report. The common position shift of each old survey was measured first on sister objects, for example on SN 2001at, which Hakobyan et al. (2012) had already recognised as a star. A case counts only if two independent tests agree and a separate AI review could not break it. That is not peer review, and no outside referee has seen this work. As a control, the same search found 27 more objects that others had already identified, fully or in part.

## Results
| Listed as | What it is | Deciding tests |
| --- | --- | --- |
| SN 1953L | orange dwarf star, 172 pc | within 0.3 arcsec, and as bright, on both plates of 1953 |
| SN 1988aa | red dwarf star | reported B, R and I are those of the star, seen since 1951 |
| SN 2000aw | RR Lyrae star | at maximum light on the date of the report |
| SN 2000be | fast-moving star | 0.33 arcsec after moving it back; faint in four earlier scans |
| SN 2000bl | RR Lyrae star | 0.16 arcsec; the supposed host is a second star |
| SN 2001ao | RR Lyrae star | an SDSS image four days later shows only the star |
| SN 2001as | eclipsing pair of stars | period 0.264 days in Gaia, ZTF and VSX |
| SN 1998db | quasar candidate, z 0.382 | Gaia redshift, infrared colour, changes of 1.5 mag |
| SN 2000ay | active core, z 0.318 | DESI spectrum; 1.6 mag brighter in 2001 than later |
| SN 2001by | quasar, z 1.203 | DESI spectrum; bright 60 days later |
| SN 2001cb | quasar, z 1.335 | DESI spectrum; changes |
| SN 2019gwl | core of IC 1337 | larger flares in 2015, 2017, 2021, 2024 and 2025 |
| SN 2025awl | active core, z 0.18 | changed by 1.6 mag from 2014 to 2020 |

By our own estimates each case is 95 to 99.5% sure, so about 0.4 of the 13 should be wrong. Positions and tests are in `cases.csv`.

On the plate of 1994 the star of SN 1953L stands in front of the core of the galaxy, so the two pictures look as if a supernova had vanished. Its measured motion, its brightness and its spectrum show that it is the same star.

## Discussion
A real supernova on top of an active core cannot be excluded by position alone (SN 2000ay, 2019gwl, 2025awl). SN 2019gwl and SN 2025awl carry the official type II, and the official spectrum of SN 2025awl alone would not exclude it; its changes from 2014 to 2020 decide. SN 1998db has no slit spectrum, and one would test it. The circular of SN 2000bl gives a date on which the star should have been faint; a student thesis gives a date two days later, which fits. Left out are two cases that others had questioned first, SN 2025xsq (J. Sollerman) and SN 2020nps (Hiramatsu et al., arXiv:2411.07287; Iskandarli et al., arXiv:2602.12955), and eight likely cases. All are in the Zenodo record. The original images of the old surveys would close the remaining doubt.
