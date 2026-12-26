---
id: fashi-dr2-hidden-oh-megamasers
name: 'Eight radio lines listed as nearby hydrogen are probably OH megamasers in distant dusty galaxies'
short_description: Eight lines in a hydrogen survey are probably OH megamasers in dusty galaxies at redshift 0.18 to 0.27
claim: 'Candidates, as a group: eight lines that FASHI DR2 lists as nearby hydrogen are probably OH megamasers at redshift 0.18 to 0.27. Each lies within 50 arcsec of a dusty galaxy whose DESI redshift fits the 1667 MHz line of OH within 220 km/s. For none of them did we find a galaxy within 90 arcsec that would hold a normal amount of gas if the line were hydrogen, judging by photometric redshifts. Up to about one of them may be a chance match. A ninth, J131353.59+415019.3, fits a quasar at redshift 0.234 (+14, -80 or -296 km/s, depending on which of its three FASHI rows is used) but has two possible nearby hosts without a redshift. None is confirmed: as far as we know only FAST has seen these lines, DR2 lists no separate second OH line for the eight, and no accurate radio position exists.'
claim_type: new identification of known survey lines (candidates)
kind: OH megamaser candidates
uat:
- Megamasers
- Hydroxyl masers
- Luminous infrared galaxies
- Radio spectroscopy
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 42
  survey: auto
  figure: findings/assets/fashi-dr2-hidden-oh-megamasers/figure.webp
  figure_caption: 'Left: the galaxy matched to each line, with its measured redshift (Legacy Surveys images, 42 arcsec wide). For J021201 it is one of several possible galaxies of the same group. The green and purple colours of the two stars next to J083140 are image artefacts. Right: if a line is hydrogen, the gas needed per unit of red light from the brightest galaxy within 90 arcsec whose photometric redshift allows it. Blue: 60 ordinary FASHI lines. Orange: the eight lines. We set the limit of 9.5 after seeing the candidates. J131353 is not in this test.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- FASHI J140528.78+074255.4
- FASHI J172617.40+350404.8
- FASHI J205352.21+020242.2
- FASHI J083140.68+390247.3
- FASHI J021201.69-013046.9
- FASHI J225323.20+061654.6
- FASHI J230844.79+071824.0
- FASHI J221718.56+035500.6
- FASHI J131353.59+415019.3
- IRAS F14030+0756
- IRAS F17245+3506
- IRAS F08284+3912
- IRAS F22508+0600
- IRAS F23061+0702
- IRAS F13116+4206
summary_rows:
- label: Lines
  value: eight, plus one with an open question
  dim: FASHI DR2, listed there as hydrogen
- label: Redshift of the galaxies
  value: 0.177 to 0.274
  dim: DESI DR1; SDSS DR20 for the ninth
- label: Strict colour cut
  value: 7 lines found, about 0.6 expected by chance
  dim: four of the eight, the two of Open-Space and one ordinary hydrogen galaxy; never more than 3 in 542 chance tests
- label: Looser colour cut
  value: 12 lines found, 6 to 7 expected by chance
  dim: adds the other four and one line that is probably hydrogen, but no excess of its own; the four rest on the gas test
- label: Confirmed as OH
  value: none
  dim: needs the 1665 MHz line or a sharper radio position
reproduce:
  command: 'cd findings/code/fashi-dr2-hidden-oh-megamasers/ && uv run --with numpy,pandas,scipy python check.py'
  files:
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/README.md
    label: What each file is, how the lines were found, open points for each line
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/candidates.csv
    label: The nine lines, their galaxies and infrared sources
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/check.py
    label: Rebuilds the numbers from the tables here
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/numbers.json
    label: Its results, with the expected 1665 MHz frequencies
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/j131353_rows.csv
    label: The three FASHI rows of J131353
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/controls.csv
    label: Check by the second agent at shifted positions and at ordinary lines
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/gas_test.csv
    label: Gas needed per red light if the lines were hydrogen, with 364 ordinary lines
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/isolation.csv
    label: Distance to the nearest neighbour if the lines were hydrogen
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/isolation_test.py
    label: The isolation test (needs the public catalogues)
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/red_host_matches.csv
    label: All 28 matches with a red galaxy, including those left out
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/match_red_hosts.py
    label: The match and its chance rate (needs the public catalogues)
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/match_red_hosts_output.txt
    label: What the match printed
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/match_second_check.py
    label: The same count with separate code and two other chance tests
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/match_second_check_output.txt
    label: What the second count printed
  - path: findings/code/fashi-dr2-hidden-oh-megamasers/make_figure.py
    label: Draws the figure
  repo: null
  data_inputs: Public catalogues, listed under data. The full catalogues are not attached.
credit:
  observed_by: FAST (FASHI survey); DESI; SDSS; WISE; IRAS; DESI Legacy Imaging Surveys
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The lines were detected and published by the FASHI team. The same method was used earlier by the Open-Space project (github.com/dovvnloading/Open-Space, pull request 81, 2026-11-15), which named two other lines as OH candidates, J155203.29+073157.2 and J044309.63-064912.3.'
data:
  survey: FASHI; DESI; SDSS; AllWISE; IRAS; Legacy Surveys
  release: FASHI DR2 source table; DESI DR1 redshifts and its Extragalactic Dwarf Galaxy Catalog; SDSS DR17 and DR20; AllWISE; IRAS Faint Source Catalogue; Legacy Surveys DR9 and DR10 images and photometric redshifts
  usage_rules: 'Public data. FASHI: FASHI DR2 (arXiv:2606.31539). This work has used the data from the Five-hundred-meter Aperture Spherical radio Telescope (FAST). FAST is a Chinese national mega-science facility, operated by the National Astronomical Observatories of Chinese Academy of Sciences (NAOC). DESI DR1: DESI Collaboration et al. 2026, AJ 171, 285 (CC BY 4.0), through the Astro Data Lab at NSF NOIRLab; neighbours from its Extragalactic Dwarf Galaxy Catalog (V. Manwadkar et al., in preparation). DESI is managed by Lawrence Berkeley National Laboratory for the U.S. Department of Energy, Office of Science; the full acknowledgement text is in the README. SDSS (www.sdss.org). AllWISE and the IRAS Faint Source Catalogue: NASA/IPAC, the latter through VizieR (CDS). Images: Legacy Surveys / D. Lang (Perimeter Institute), CC BY 4.0. Photometric redshifts for the Legacy Surveys: Zhou et al. 2023 (arXiv:2309.06443), funded by the U.S. Department of Energy, grant DE-SC0007914.'
known_check:
  date: '2026-12-26'
  sources:
  - ADS full text by the FASHI, WISE and IRAS names of all nine; arXiv; the text of the FASHI DR2 paper (version 3), the FASHI web page and the research page of its lead author
  - Tables of Darling & Giovanelli (2002), Suess et al. (2016), J. S. Zhang et al. (2014), C.-P. Zhang et al. (2024); printed tables of Roberts et al. (2025)
  - VizieR (Harvard mirror), within 2 arcmin of the lines, in megamaser, infrared, redshift and radio catalogues
  - Skydex entries and pull requests; Open-Space pull requests; GitHub code search; Zenodo; OpenAlex
  result: 'In these searches none of the nine was found named as OH. But the FASHI team may know them. The DR2 paper (arXiv:2606.31539) says that OH lines were left out where a DESI or SDSS redshift matched. It reports 18 sources consistent with OH among about 64,000 lines with such a redshift, without naming them, and expects about 26 more among the other lines. All eight have a DESI redshift and are still listed as hydrogen, so they may be among the 18. The research page of the lead author (zcp521.github.io/research) says that over 40 megamasers have been identified; the 2024 paper lists 27. J021201.69-013046.9 is on the list of empty fields (no suitable optical counterpart) of Nazarova et al. (2026, arXiv:2604.09082), who conclude that it and two other wide lines may be the result of data processing issues; the Skydex entry fashi-dr1-dark-galaxy-candidates-dr2-audit lists it as hydrogen. J230844.79+071824.0 is a row of an infrared table in Open-Space pull request 81, without a claim. Skydex pull request 2887 (@VictorLiwentao) announced the same kind of search and named no source. Not checked: the online-only tables of Roberts et al. (2025), and SIMBAD, which was offline. A SIMBAD mirror answered once, on 2026-12-24, and lists one paper for IRAS 14029+0757, the infrared source at J140528; we have not seen that paper, and ADS full text finds none under that name.'
reported_to: not yet
---

## Plain-language summary
A radio survey with the FAST telescope lists about 156,000 lines as hydrogen in nearby galaxies. A few are really natural microwave lasers of the molecule OH in dusty galaxies 2 to 3 billion light-years away. We probably found eight of these still listed as hydrogen, and perhaps a ninth. None is confirmed yet.

## Introduction
At least seven published OH megamasers are still listed as hydrogen in FASHI DR2, so we looked for more. The Open-Space project did the same earlier and named two others. The DR2 paper reports 18 unnamed sources consistent with OH; ours may be among them.

## Methods
We read each line as OH (1667 MHz), looked for a dusty galaxy at that redshift (with a strict and a looser infrared colour cut), and asked whether a nearer galaxy could hold the gas if the line were hydrogen. To count chance matches we moved the galaxies on the sky, or used a wrong OH frequency.

## Results
| FASHI line | Signal-to-noise | Width (km/s) | Galaxy redshift | Line minus galaxy (km/s) | Offset (arcsec) |
|---|---|---|---|---|---|
| J140528 | 51 | 368 | 0.2730 | -98 | 18 |
| J172617 | 32 | 189 | 0.2615 | -143 | 25 |
| J205352 | 21 | 34 | 0.1925 | -202 | 18 |
| J083140 | 18 | 204 | 0.2033 | -3 | 24 |
| J021201 | 16 | 135 | 0.1774 | -147 | 49 |
| J225323 | 11 | 241 | 0.2249 | -96 | 41 |
| J230844 | 8.8 | 151 | 0.2743 | -218 | 10 |
| J221718 | 7.6 | 182 | 0.1822 | -69 | 23 |
| J131353 (ninth; first row) | 60 | 273 | 0.2339 | +14, -80, -296 | 6 |

Catalogue errors: 2 to 9 km/s in width, below 10 km/s in velocity (31 for J131353).

As OH, J140528 and J172617 would be very powerful: in the lists of Darling & Giovanelli (2001, 2002) and C.-P. Zhang et al. (2024), about six megamasers are stronger than J140528 and four than J172617. FASHI's own spectra of both should reach the second OH line (1665 MHz), which would be a direct test. The FASHI team gives them on request; we have not seen them.

**Ruled out, or unlikely**

| Alternative | Why |
|---|---|
| Hydrogen in a galaxy of known redshift | none within 3 arcmin and 500 km/s (we selected for this) |
| Chance neighbours | strict colour cut: 7 lines found, about 0.6 expected; looser cut: 12 found, 6 to 7 expected |
| Hydrogen, for the eight together | unusually far from other galaxies (chance 0.004 or less) |
| False line or interference | not ruled out: seen only by FAST |

## Discussion
- **Not confirmed.** DR2 lists no separate 1665 MHz line for the eight. Radio positions are only good to tens of arcsec, so a faint gas-rich galaxy could still make any of these lines.
- **Gas test.** J140528, J172617, J205352 and J083140 come from the looser cut, which alone shows no excess over chance, so they rest on this test. All eight need more than 9.5 solar masses of hydrogen per solar unit of red light, like 3 to 12 % of ordinary lines. We set that limit after seeing the candidates. J230844, J221718 and J083140 pass only because of photometric redshifts. Among the eight and Open-Space's two we expect 0.2 to 0.8 chance cases.
- **J140528:** Wang & Rowan-Robinson (2009) list its infrared source at redshift 0.0675. That is another galaxy, 48 arcsec away and undetected by WISE at 12 and 22 microns.
- **J021201:** Nazarova et al. (2026) suspect a data-processing artefact. Several galaxies of one group fit: the infrared source favours the one shown, the emission lines another.
- **J131353:** FASHI lists it in three rows, hence three velocities. We think all are one broad line. Two galaxies without a redshift could be nearby hosts.
- **J172617** would be unusually strong in OH for its infrared light. **J230844 and J221718** are weak lines, and a second DESI spectrum of J230844's galaxy gives -344 km/s.
- All eight lie blueward of their galaxies, by 122 ± 25 km/s on average; we do not know why.
