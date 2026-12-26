---
id: eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam
name: "8 white dwarfs that faded for months or dropped again and again"
batch_count: 8
short_description: "Eight white dwarfs that lost 3 to 19% of their light for months or longer, seen by Gaia DR4 and a second survey"
subtitle: "G = 17.0 to 20.2 · four long fades, four hot stars that fall and recover"
claim: "Eight white dwarfs lost 3 to 19% of their light for months or longer between 2015 and 2025. Gaia DR4 saw every one of them fade, and ZTF or DECam saw the same change or part of it. Four faded for months to a year and came back. Four are hot (one of them probably) and fall by 3 to 9%, three of them three to six times, as van Roestel et al. (2026) and Haden Wasserbaech described for other white dwarfs. Star 2 was flagged before by the GitHub user phillippro, and stars 3 and 8 carry a program's flag in an unvetted ZTF list. SCoPe (Healy et al. 2024), a table of class probabilities made by a computer from ZTF light, had marked six of the eight as more likely variable than not and two of these also as eclipsing, without describing a change. For the other five we found no earlier report of the changes. The cause is open."
claim_type: new candidate
status: candidate
kind: dimming-white-dwarfs
uat:
  - White dwarf stars
  - Variable stars
  - Debris disks
moving: false
discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-24"
viewer: figure
coords:
  ra_deg: 314.856167
  dec_deg: 35.810343
  epoch_mjd: 57388.5
identifiers:
  - "Gaia DR4 5040290528701395456"
  - "Gaia DR4 1306197930941817984"
  - "Gaia DR4 2484682187539605120"
  - "Gaia DR4 572046732810348800"
  - "Gaia DR4 4238079973132761984"
  - "Gaia DR4 1988651634228853376"
  - "Gaia DR4 1869749145436680576"
  - "Gaia DR4 4274246896297809408"
  - "Zenodo doi:10.5281/zenodo.25646995"
images:
  cutout: null
  figure: "findings/assets/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/figure.png"
  figure_caption: "Light of the eight stars from 2014 to 2025 as a share of their normal light. Triangles: single Gaia visits. Squares and circles: ZTF in green and red light, means of 30 days (star 4: 60 days). Violet: DECam. Bottom: the change of each star (red; open: not counted or unsettled) against other white dwarfs that Gaia measured in the same weeks (grey). Twelve others that rose by more than 9% lie outside."
summary_rows:
  - label: long fades
    value: "stars 1 to 4: 4 to 19% for months, then back"
    dim: "a cloud of dust could do it, not proven; star 4 may be a pair with weak gas exchange"
  - label: repeated falls
    value: "star 5 three times, star 7 five times, star 8 six times"
    dim: "3 to 9% each, most recoveries of months to years; star 6 fell once"
  - label: earlier reports
    value: "none found of the changes in 5 of the 8"
    dim: "star 2: phillippro on GitHub; stars 3 and 8: a program's flag without comment; SCoPe, a computer's class table, calls six of the eight variable, without describing a change"
  - label: test in Gaia
    value: "87 to 400 other white dwarfs in the same weeks"
    dim: "none fell as clearly in 10 of 13 cases, one or two stars in the other three"
  - label: test in ZTF
    value: "11 or 12 comparison stars in the same pictures"
    dim: "an automatic search finds nine falls in three of our stars and none in 71 comparison stars"
  - label: spectra
    value: "public ones for stars 2 (DESI), 5 and 8 (SDSS-V)"
    dim: "star 5 is most likely a hot white dwarf, not one of extremely low mass; we took none ourselves"
reproduce:
  command: null
  files:
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/stars.csv
      label: "The eight stars: positions, temperature, mass, what was seen and who reported what before"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/events.csv
      label: "The weeks that were compared"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/event_results.csv
      label: "Every fade and drop with both surveys and the other stars"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/gaia_dr4_epochs.csv
      label: "All 724 Gaia DR4 visits as shares of normal light"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/ztf_nights.csv
      label: "7,255 nightly means from ZTF"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/decam_pictures.csv
      label: "Stars 1 and 3 in 81 single DECam pictures"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/neighbours_test_ztf.csv
      label: "The comparison stars in the same ZTF pictures"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/sdss_line_strengths.csv
      label: "Hydrogen lines of stars 5 and 8 and of 34 comparison white dwarfs"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/desi_star2_lines.csv
      label: "Velocity and limits from the public DESI spectrum of star 2"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/analysis.py
      label: "Recomputes the numbers (needs the larger tables of the Zenodo record)"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/desi_lines.py
      label: "Measures the DESI spectrum"
    - path: findings/code/eight-white-dwarfs-that-faded-or-dropped-gaia-ztf-decam/figure.py
      label: "Draws the figures of the note"
  repo: "https://doi.org/10.5281/zenodo.25646995"
  data_inputs: "Gaia DR4 epoch photometry (ESA); ZTF light curves (Caltech/IPAC); DECam pictures (NSF NOIRLab); SDSS-V Data Release 20; DESI Data Release 1"
credit:
  observed_by: "ESA Gaia (DPAC); Zwicky Transient Facility; the DECam observers; SDSS-V; DESI"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic). Star 2 was flagged before by phillippro (GitHub), stars 3 and 8 by the ZTF list of UoA-eResearch (GitHub). SCoPe (Healy et al. 2024) had marked stars 1, 3, 4, 5, 7 and 8 as more likely variable than not"
data:
  survey: "Gaia; ZTF; DECam; SDSS-V; DESI"
  release: "Gaia DR4; ZTF public light curves; SDSS DR20; DESI DR1"
  usage_rules: "Public data. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC). Funding for the Sloan Digital Sky Survey V has been provided by the Alfred P. Sloan Foundation, the Heising-Simons Foundation, the National Science Foundation and the Participating Institutions. This research used data obtained with the Dark Energy Spectroscopic Instrument (DESI), managed by the Lawrence Berkeley National Laboratory."
known_check:
  date: "2026-12-26"
  sources:
    - "SIMBAD: the papers that it lists for the eight stars are catalogues and surveys, none is about these changes"
    - "VSX: none of the eight"
    - "Gaia DR4 tables of variable stars: stars 1, 2, 6 and 7 have the automatic class WD"
    - "Public GitHub lists: phillippro flags star 2; UoA-eResearch lists stars 3 and 8 among 970 unvetted ZTF stars"
    - "VizieR by position: star 2 is called variable from Gaia data that end just before its fade (Maíz Apellániz et al. 2023); star 3 is probably variable but of the final class not variable in a ZTF catalogue (Arévalo et al. 2026); star 7 is listed as a pulsating star of the type GW Virginis (Gavras et al. 2023, after Eyer et al. 2019); none names these changes"
    - "More than 200 arXiv papers with their tables; the lists of Skydex, Oddsky, Star Hunter and EMONT"
    - "Zenodo (23,585 files of 8,318 works) and GitHub (585 public projects), compared by number, name and place: no other report of these changes"
    - "SCoPe (Healy et al. 2024, ApJS 272, 14; table doi:10.5281/zenodo.8410825, read in the record 20057104 of 6 May 2026), class probabilities made by a computer from ZTF light, the higher of its two methods: variable 0.97 for star 3, 0.88 for star 7, 0.82 for stars 1 and 4, 0.64 for star 5, 0.51 for star 8; eclipsing 0.89 for star 3 and 0.68 for star 4. No change is described"
    - "OGLE collection of variable stars, with the 1,330,024 pairs of arXiv:2611.25024, the TARS survey and four more long class lists made by computers (PLATO field, ZTF/4MOST, ALeRCE, PRIMVS): none of the eight as a varying star"
    - "Gaia DR4 prints a strongest period for all eight, as for very many stars; for stars 1, 2, 4 and 7 it is 1,400 to 2,000 days, a slow wave fitted to the change"
    - "Not read: the full text of NASA ADS, journals behind a paywall, VarWISE, OpenOrbit, table 4 of TARS, about 1,500 Zenodo files of more than 60 MB and 383 that our network refused"
  result: "No earlier report of the changes was found for 5 of the 8. The credit for each star is in the table below."
reported_to: "Zenodo doi:10.5281/zenodo.25646995"
---

## Plain-language summary
A white dwarf is the burnt-out core of a star and normally shines very steadily. Here are eight that did not: they lost 3 to 19% of their light for months or longer. Four faded for months and came back. The other four are hot (one of them probably) and fall by a few per cent, three of them again and again.

## Introduction
A white dwarf that fades for months may be hidden by dust, for example from an asteroid or planet that broke up near it. About twenty white dwarfs with crossing debris are known. Van Roestel et al. (2026, arXiv:2609.08923) described three hot white dwarfs that vary irregularly, one of which dropped within weeks and recovered over a year; they call them candidates for debris. Haden Wasserbaech showed more such stars on this site. Why they do it is not known, so every further star helps.

## Methods
We searched the Gaia DR4 light curves of 517,587 white dwarf candidates for stars that stay fainter than normal for weeks to years, and kept a star only if a second survey shows the change too. A second search looked for sudden drops of hot white dwarfs. Its rule for ZTF was chosen after we had looked at five known examples. Each star was measured again with separately written programs whose task was to disprove it. All eight changes held; on the advice of this check one fall of star 7 is not counted and one of star 5 is called unsettled. In every case we measured other white dwarfs (Gaia) and neighbouring stars (ZTF) in the same weeks. The weeks were chosen after looking at the curves.

## Results
| No. | Star | Gaia DR4 | RA, Dec (deg, 2016.0) | G | What it is | What we saw | Known before |
|---|---|---|---|---|---|---|---|
| 1 | WD J0127-2436 | 5040290528701395456 | 21.89464, -24.60558 | 18.7 | very massive white dwarf | one fade, October 2015 to summer 2016, about 9% at the deepest point | nothing found on the fade; class WD in Gaia DR4; SCoPe: variable 0.82 |
| 2 | WD 1653+256 | 1306197930941817984 | 253.91238, +25.56208 | 17.0 | very massive white dwarf | one fade, June 2017 to 2018, about 8% in the lowest visits | flagged by phillippro (GitHub, 19 December 2026); class WD in Gaia DR4; called variable before the fade (Maíz Apellániz et al. 2023) |
| 3 | WD J0130-0214 | 2484682187539605120 | 22.70795, -2.24631 | 18.7 | ordinary white dwarf | one fade, spring 2019 to spring 2020, 5 to 7% | program's flag in an unvetted ZTF list (UoA-eResearch, GitHub); probably variable, final class not variable, in Arévalo et al. 2026; SCoPe: variable 0.97, eclipsing 0.89 |
| 4 | WD J0141+8153 | 572046732810348800 | 25.44386, +81.89112 | 20.2 | unsteady star, perhaps with weak gas exchange | one long fade of 16 to 19%, September 2018 to September 2019, slow return until 2021-22; fainter also on single dates in 2015 and 2016 | nothing found on the fade; SCoPe: variable 0.82, eclipsing 0.68 |
| 5 | WD J1945-0107 | 4238079973132761984 | 296.48258, -1.12318 | 18.4 | probably a very hot white dwarf | three falls of 5 to 8%: early 2019, July 2022, August 2024; a fourth, early 2017, is unsettled | nothing found on the falls; once a candidate for a white dwarf of extremely low mass; SCoPe: variable 0.64 |
| 6 | WD J2242+4926 | 1988651634228853376 | 340.60166, +49.44152 | 18.5 | hot white dwarf | one drop of about 7% in June 2018, close to normal after four to five years | nothing found on the drop; class WD in Gaia DR4 |
| 7 | WD J2059+3548 | 1869749145436680576 | 314.85617, +35.81034 | 17.9 | hot white dwarf | five falls of 4 to 9% between 2017 and 2025 | nothing found on the falls; class WD in Gaia DR4; listed as a pulsating GW Virginis star (Gavras et al. 2023, after Eyer et al. 2019); SCoPe: variable 0.88 |
| 8 | WD J1810-0110 | 4274246896297809408 | 272.59840, -1.17124 | 17.9 | hot white dwarf | six falls of 3 to 6% between 2016 and 2024 | program's flag in an unvetted ZTF list (UoA-eResearch, GitHub); SCoPe: variable 0.51 |

SCoPe (Healy et al. 2024) is a table of class probabilities made by a computer from ZTF light; the numbers are the higher of its two methods. We tested the two marks for eclipses with the single exposures of ZTF, which are public and not part of this package. SCoPe calls star 3 eclipsing only from its light in the near infrared (i), with a period of 33.1 minutes. Our 1,081 exposures in green and red light show no eclipse and no wave above about 1 per cent at this period. Star 4 is called eclipsing only from its green light, with a period of 82.6 minutes. We see no eclipse there either. A weak wave of about 4 per cent, in step with the green light, shows in red light (2 sigma) and in Gaia (2.7 sigma), but TESS does not show it. So it stays open whether star 4 is a pair with this orbit.

Stars 1 and 2 are very massive, about 1.28 suns. The public DESI spectrum of star 2, taken almost five years after its fade, shows hydrogen lines shifted to the red by 197 ± 13 km/s, as the gravity of such a star should do (186 km/s), and no calcium. Star 5 stands in catalogues as a much cooler star of very low mass. Its public SDSS-V spectrum shows weak hydrogen lines, no helium and almost no H-alpha, so it is most likely a hot white dwarf. Its red colour is not fully explained by the dust along the line of sight.

Measured in the falls themselves, red light loses 1.08 (68% range 0.92 to 1.29) times as much as green in star 5, 1.04 (0.90 to 1.20) in star 7 and 1.20 (0.96 to 1.54) in star 3. Ordinary dust between the stars would give about 0.7 and does not fit there well (2.4 to 2.7 sigma each). Star 6 has 0.76 (0.66 to 0.87) and star 8 has 0.56 (0.46 to 0.68), where ordinary dust fits. Each result rests on one to five falls.

## Discussion
All eight are candidates until others confirm them. The deep part of star 2's fade, the unsettled fall of star 5 in early 2017, the June 2017 drop of star 7 and the 2016 fall of star 8 rest on Gaia alone. Two of the six falls of star 8 are weak in ZTF (3.2 and 3.7 sigma). Dust, or a change of the star's own surface, could make the losses. A spectrum around the calcium line at 3,934 Å would show whether stars 1 and 3 swallow planetary material, one spectrum of star 4 could show gas exchange, and brightness in two colours every few nights would catch the next drop of stars 5 to 8.
