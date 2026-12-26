---
id: sixteen-white-dwarfs-eclipsed-gaia-decam-tess
name: "16 white dwarfs eclipsed every 42 minutes to 5.2 hours"
batch_count: 16
short_description: "Sixteen faint white dwarfs that a companion hides every 42 minutes to 5.2 hours, from Gaia DR4, DECam and TESS"
subtitle: "G = 17.6 to 20.5 · orbits from 41.7 min to 5.18 h"
claim: "Sixteen white dwarf candidates from the Gaia list are eclipsed by a companion on orbits of 41.7 minutes to 5.18 hours. Single dark measurements in Gaia DR4 or in DECam pictures pointed to them, and TESS gives the orbits. For eleven of them we found no earlier report of eclipses; de Wit et al. (2025) had named star 5 as eclipsing, without an orbit, and four were already classed as eclipsing in Gaia data. The period itself was already public for nine, for seven of them in tables of Gaia DR4. Star 4 vanishes completely and shows no infrared light of a companion, which is probably a brown dwarf."
claim_type: new candidate
status: candidate
kind: eclipsing-white-dwarf-binaries
uat:
  - White dwarf stars
  - Eclipsing binary stars
  - Close binary stars
  - Cataclysmic variable stars
moving: false
discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-25"
viewer: figure
coords:
  ra_deg: 322.018356
  dec_deg: -47.852219
  epoch_mjd: 57388.5
identifiers:
  - "Gaia DR4 5044321750645546112"
  - "Gaia DR4 4738158206701790464"
  - "Gaia DR4 5214011411681439488"
  - "Gaia DR4 6563276036259065472"
  - "Gaia DR4 4912426397362299648"
  - "Gaia DR4 3013404309629030528"
  - "Gaia DR4 4789079613842061056"
  - "Gaia DR4 5279040201544609536"
  - "Gaia DR4 4736425337721086592"
  - "Gaia DR4 5140372616842489728"
  - "Gaia DR4 5657682869091453952"
  - "Gaia DR4 6516348914344882688"
  - "Gaia DR4 5870587460266637440"
  - "Gaia DR4 1701012692250394624"
  - "Gaia DR4 5226376691252734336"
  - "Gaia DR4 5307360223758382848"
  - "TIC 651235858"
  - "TIC 631527651"
  - "TIC 804793846"
  - "TIC 2027325634"
  - "TIC 206653415"
  - "TIC 710216028"
  - "TIC 685499833"
  - "TIC 765183548"
  - "TIC 650749802"
  - "TIC 164695419"
  - "TIC 875335052"
  - "TIC 2055489060"
  - "TIC 1032605069"
  - "TIC 1102607337"
  - "TIC 904794393"
  - "TIC 857572230"
  - "Zenodo doi:10.5281/zenodo.25631567"
images:
  cutout: null
  figure: "findings/assets/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/figure.png"
  figure_caption: "Light of the sixteen stars around the middle of the eclipse. Grey dots: TESS, all eclipses added on the orbit, blurred by its 200-second exposures. White triangles: single Gaia visits. Violet squares: single DECam pictures. Bottom: the strongest eclipse that the same program finds in TESS on the true orbit (red) and on 400 wrong orbits per star (grey)."
summary_rows:
  - label: orbits
    value: "41.7 min to 5.18 h"
    dim: "all digits and errors in the attached table"
  - label: earlier reports
    value: "eclipses: none found for 11 of the 16"
    dim: "the period of 9 was already public, 7 of them in Gaia DR4 tables"
  - label: darkest
    value: "star 4: 0.0 ± 0.6% of the light left in r"
    dim: "no infrared light of the companion: probably a brown dwarf"
  - label: test
    value: "the true orbit beats 400 wrong ones for every star"
    dim: "strength 8 to 172, against 4 to 14 for the best wrong one"
  - label: Gaia check
    value: "12 of 1,347 visits fall into predicted eclipses, all faint"
    dim: "62 were expected by chance; Gaia does not record a star that has vanished"
  - label: spectra
    value: "public ones for stars 2 and 5 (SDSS-V)"
    dim: "broad hydrogen lines of a white dwarf, a narrow emission line and extra red light; we took none ourselves"
reproduce:
  command: null
  files:
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/stars.csv
      label: "The sixteen stars: orbits, times, lengths, errors, what each one is and who reported what before"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/gaia_dr4_epochs.csv
      label: "All 1,347 Gaia DR4 visits as shares of normal light"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/pictures.csv
      label: "The star in 339 single DECam pictures"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/tess_folded.csv
      label: "TESS light added on the orbits"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/orbit_test.csv
      label: "Strength on the true orbit and on 400 wrong orbits per star"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/published_first_by_others.csv
      label: "15 pairs from the same search that others published first"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/analysis.py
      label: "Recomputes the numbers (needs tess_light_curves.csv.gz from the Zenodo record)"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/figure.py
      label: "Draws the figure of the note"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/sdss_spectra.csv
      label: "Public SDSS-V spectra of stars 2 and 5"
    - path: findings/code/sixteen-white-dwarfs-eclipsed-gaia-decam-tess/sdss_lines.py
      label: "Measures the hydrogen lines and the red light in them"
  repo: "https://doi.org/10.5281/zenodo.25631567"
  data_inputs: "Gaia DR4 epoch photometry (ESA); TESS full-frame images (TESSCut, MAST); NOIRLab Source Catalog DR2 and DECam pictures (NSF NOIRLab); SDSS-V spectra (Data Release 20)"
credit:
  observed_by: "ESA Gaia (DPAC); NASA TESS; the DECam observers behind the NOIRLab Source Catalog; Zwicky Transient Facility; SDSS-V"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic). Star 1 was recognised as a helium pair by Hernández-Díaz et al. (arXiv:2607.27855). Rebassa-Mansergas et al. (A&A 699, A153, 2025) and Li et al. (ApJS 279, 47, 2025) list star 10 as a pair of a white dwarf and a red dwarf. De Wit et al. (RNAAS 9, 270, 2025) named star 5 as an eclipsing pair. Raymond Flanagan (doi:10.5281/zenodo.25340803) gave the period of star 16, and so did the TARS table (doi:10.5281/zenodo.19917941); the table of Filippo Odorico (doi:10.5281/zenodo.23992463) has the period of star 5. Stefan Parimucha (doi:10.5281/zenodo.19074779) classed star 14 as an eclipsing pair with the Gaia DR3 period. Alejandro Zarco noted the hydrogen emission of star 2, Craig Vander Galien dips of stars 8 and 15"
data:
  survey: "Gaia; TESS; DECam; ZTF; VISTA; SDSS-V"
  release: "Gaia DR4; TESS sectors 1 to 111; NSC DR2; ZTF DR24; SDSS DR20"
  usage_rules: "Public data. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC), and of data collected by the TESS mission, obtained from the MAST archive. Funding for the Sloan Digital Sky Survey V has been provided by the Alfred P. Sloan Foundation, the Heising-Simons Foundation, the National Science Foundation and the Participating Institutions."
known_check:
  date: "2026-12-26"
  sources:
    - "Gaia DR4: stars 8, 10 and 15 are classed as eclipsing and star 1 as a cataclysmic variable; the table vari_classifier_feature holds the period of stars 8, 9, 10, 12, 14, 15 and 16; none of the 16 is in the table of eclipsing binaries"
    - "Gaia DR3 and VSX: star 14 is listed as eclipsing with another period (0.250809 d); VSX has star 5 as a variable with 20.99 min"
    - "Skydex: the page erosita-dr1-tess-xrb-cv-periodic-survey gives 41.69 min for star 1; the table of the page sdss-dr20-compact-binaries-vlass41-racs-radio-transients names star 5 as a known 43 min binary"
    - "VizieR by position; 237 arXiv papers with their tables; the lists of Oddsky, Star Hunter and EMONT"
    - "Zenodo (23,585 files of 8,318 works) and GitHub (532 public projects), compared by number, name and place: the credits found there are in the table below"
    - "OGLE collection of variable stars, with the 1,330,024 pairs of arXiv:2611.25024: none of the 16. TARS survey: star 16. Five long class lists made by computers (PLATO field, SCoPe, ZTF/4MOST, ALeRCE, PRIMVS): none of the 16"
    - "SIMBAD: all 16 are listed only as white dwarfs or candidates for one; the papers that it lists for each star were checked. RNAAS 9, 270 (2025) names star 5 as eclipsing with an M8 to M9 companion, ApJ 998, 153 (2026) has star 2 among 430 candidates for a period bouncer"
    - "Not read: the full text of NASA ADS, journals behind a paywall, VarWISE, OpenOrbit, table 4 of TARS, about 1,500 Zenodo files of more than 60 MB and 383 that our network refused"
  result: "No earlier report of eclipses was found for 11 of the 16. The credit for each star is in the table below."
reported_to: "Zenodo doi:10.5281/zenodo.25631567"
---

## Plain-language summary
A white dwarf is the burnt-out core of a star, about as big as Earth. Here are sixteen that go dark on a clock because a companion passes in front of them, every 42 minutes to 5.2 hours. The eclipse lasts only 1 to 11 minutes, so it is easy to miss.

## Introduction
Eclipses are the best way to weigh and measure white dwarfs and their companions. Pairs this close are also rare, and each one shows a step in how such pairs shrink and exchange gas. Gaia DR4 and old public pictures hold single moments in which such a star was dark. A single dark moment does not give an orbit, but it tells where to look.

## Methods
We looked for single dark measurements of 517,587 white dwarf candidates in Gaia DR4 and in the NOIRLab Source Catalog DR2 (DECam pictures from 2012 to 2019). We measured each dark star again in the picture itself. For every suspect we then searched the TESS full-frame images for a repeating dip, and kept a star only if one orbit puts every dark measurement inside the eclipse and every normal one outside. Each star was then measured again by separately written programs whose task was to disprove it. All sixteen held.

## Results
| No. | Gaia DR4 | RA, Dec (deg, 2016.0) | G | Orbit | Mid-eclipse (MJD, TDB) | Length (min) | Companion, most likely | Known before |
|---|---|---|---|---|---|---|---|---|
| 1 | 5044321750645546112 | 44.30440, -40.65052 | 19.0 | 41.687 min | 60375.11188 | 2.4 | helium-rich donor of a known pair that exchanges gas | helium spectrum; period on Skydex |
| 2 | 4738158206701790464 | 34.52248, -58.96554 | 19.4 | 80.674 min | 60000.03482 | 5.1 | red dwarf, M8 to M9 | hydrogen emission; candidate for a period bouncer |
| 3 | 5214011411681439488 | 122.52517, -74.37767 | 20.5 | 82.239 min | 60000.04880 | 4.8 | donor near the brown dwarf limit, probably exchanges gas | X-ray source |
| 4 | 6563276036259065472 | 322.01836, -47.85222 | 19.6 | 83.735 min | 60000.02041 | 4.0 | probably a brown dwarf, L4 or later | nothing found |
| 5 | 4912426397362299648 | 23.88639, -54.77662 | 17.6 | 86.138 min | 60322.42348 | 5.2 | red dwarf, about M8 | eclipsing, M8 to M9 companion (de Wit et al. 2025); period as a bare number (Odorico, Nov 2026) |
| 6 | 3013404309629030528 | 81.23247, -10.36572 | 20.1 | 96.228 min | 60234.93577 | 6.5 | very light red dwarf | nothing found |
| 7 | 4789079613842061056 | 67.56961, -47.19024 | 20.4 | 2.16080 h | 60000.01640 | 6.4 | cool dwarf, about M8.5 to L2 | nothing found |
| 8 | 5279040201544609536 | 102.33155, -69.06067 | 20.1 | 2.25342 h | 60949.15441 | 6.0 | heated red dwarf | classed eclipsing, period (Gaia DR4); two dips |
| 9 | 4736425337721086592 | 53.41799, -51.32060 | 20.0 | 2.60750 h | 60000.09506 | 6.0 | red dwarf | period (Gaia DR4) |
| 10 | 5140372616842489728 | 24.90827, -18.96360 | 17.7 | 2.78263 h | 57951.78320 | 1.2 | red dwarf, grazing eclipse | known pair (Rebassa-Mansergas et al. 2025, Li et al. 2025); classed eclipsing, period (Gaia DR4) |
| 11 | 5657682869091453952 | 145.23130, -28.22021 | 20.2 | 2.84415 h | 59927.50925 | 10.5 | heated red dwarf | nothing found |
| 12 | 6516348914344882688 | 344.03954, -46.47549 | 19.1 | 3.10310 h | 60000.11942 | 10.8 | red dwarf | period (Gaia DR4) |
| 13 | 5870587460266637440 | 208.49483, -59.52830 | 18.0 | 3.54380 h | 60135.04725 | 8.0 | red dwarf | nothing found |
| 14 | 1701012692250394624 | 227.84311, +75.35756 | 19.9 | 4.08813 h | 59986.08439 | 6.6 | heated red dwarf | classed eclipsing with another period (Gaia DR3, VSX, Stefan Parimucha 2026), period (Gaia DR4) |
| 15 | 5226376691252734336 | 164.88921, -73.14380 | 19.2 | 5.16168 h | 59279.58820 | 4.5 | small dark companion, type open | classed eclipsing, period (Gaia DR4); three dips |
| 16 | 5307360223758382848 | 143.01642, -55.66626 | 18.8 | 5.17547 h | 60008.91039 | 10.4 | heated red dwarf | period (Gaia DR4; TARS; Raymond Flanagan, 17 Dec 2026) |

The period of stars 1, 5, 8, 9, 10, 12, 14, 15 and 16 was public before. For these we add that it is the period of an eclipse, and the length and time of the eclipse. For star 5 it stood as a bare number in an [automatic table by Filippo Odorico](https://doi.org/10.5281/zenodo.23992463); other published values are half and a quarter of it, and four times it in the TESS mission's own lists of automatic signals. De Wit et al. (2025, RNAAS 9, 270) had already named star 5 as an eclipsing pair with an M8 to M9 companion, without an orbit. Raymond Flanagan ([Zenodo, 17 December 2026](https://doi.org/10.5281/zenodo.25340803)) had given the period of star 16, without naming a cause. Stefan Parimucha ([Zenodo, 17 March 2026](https://doi.org/10.5281/zenodo.19074779)) had classed star 14 as an eclipsing pair, with the Gaia DR3 period, which is not the right one. The [TARS survey](https://doi.org/10.5281/zenodo.19917941) has the period of star 16 as a rotation period of a neighbour.

Of 339 DECam pictures of ten of the stars, 26 overlap a predicted eclipse, and 25 of these are clearly faint. No picture taken outside the eclipses shows a star clearly below 80% of its normal light.

Our search also found 15 pairs that others published first on this site, on 25 December 2026: ten in [13 white dwarfs Gaia caught switching off](https://skydex.org/white-dwarfs-gaia-caught-switching-off) (Wentao Li, Samir Mohammad, Mithil Salunkhe) and five in [the page on likely brown dwarfs](https://skydex.org/white-dwarfs-eclipsed-by-likely-brown-dwarfs) (Wentao Li). The credit is theirs. We had measured them independently, and all 15 orbits agree.

Stars 2 and 5 have public spectra in SDSS-V Data Release 20. Both show the broad hydrogen lines of a white dwarf, 1.6 times the light near 9,000 Å that the hot star alone should give, and a narrow hydrogen-alpha emission line. Seven ordinary white dwarfs measured in the same way show neither the extra light nor the line.

## Discussion
All sixteen are candidates until others confirm them. For most of them the type of the companion comes from brightness, colour and the shape of the eclipse. For stars 6, 11, 13, 14 and 16 the proof that the star itself fades rests on one Gaia visit. Star 5 does not keep one steady clock: on 26 July 2014 its eclipse came about 41 seconds early. One eclipse of each star, filmed with exposures of 5 seconds or shorter, would confirm the clocks and give the sizes. Star 4 needs a J-band picture in eclipse.
