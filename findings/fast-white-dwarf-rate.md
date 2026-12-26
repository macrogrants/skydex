---
id: fast-white-dwarf-rate
name: 'About 1 in 270 cool white dwarfs in a brightness-limited list varies by 1.5 per cent or more either way every 5 to 65 minutes'
short_description: About 1 in 270 white dwarfs of 6,900-10,000 K (brightness-limited list) varies 1.5% or more either way in 5-65 minutes
claim: 'In a brightness-limited list of 17,935 white dwarf candidates of 6,900 to 10,000 K, 3.7 ± 0.7 per 1,000 have a steady brightness wave of 5 to 65 minutes and 1.5 per cent or more (middle to top), after correcting for the stars our searches miss. Two searches of the same Gaia DR4 and ZTF data, with separate code, agree within their errors. Of the stars with hydrogen lines in DESI spectra, we count such a wave in 10 of 599 at 0.75 solar masses or more, and in none of 3,665 lighter ones. We found no earlier rate for this range that corrects for missed stars.'
claim_type: 'measurement: occurrence rate (no earlier corrected rate found as of 2026-12-26)'
kind: occurrence rate of fast periodic white dwarfs
uat:
- White dwarf stars
- Periodic variable stars
- Stellar rotation
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/fast-white-dwarf-rate/figure.webp
  figure_caption: 'Stars per 1,000 with a steady wave of 5 to 65 minutes and 1.5 per cent or more either way (middle to top), corrected for missed stars, from two searches of the same data. Bars: 68% ranges from the number of stars found. Arrows: none found, 95% upper limit. Masses of stars without lines assume an atmosphere mostly of helium, which makes them come out lower, so the two lighter groups cannot be compared directly. Between 5,000 and 6,900 K only the 784 most variable stars were searched; the limit assumes that nearly all waves sit in such stars, as in the main list.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- WDJ031501.62+052111.32
- Gaia DR4 3327500143290624
- WDJ052947.34+013149.95
- Gaia DR4 3222024473357675136
- WDJ063750.69-154407.09
- Gaia DR4 2950054053115854336
- WDJ080333.93-090658.50
- Gaia DR4 3039398650000089600
- WDJ091750.96+194201.44
- Gaia DR4 636002193165577472
- WDJ101035.38+413134.69
- Gaia DR4 805327086922681600
- WDJ184022.25+422134.58
- Gaia DR4 2110776658467416704
- WDJ191219.51+204426.63
- Gaia DR4 4519552097987369088
- WDJ204108.01-191324.35
- Gaia DR4 6858253084478011776
summary_rows:
- label: Rate, whole list
  value: 3.7 ± 0.7 per 1,000
  dim: brightness-limited, G 15.5 to 19.5
- label: Rate within 100 parsecs
  value: 6.4 ± 1.7 per 1,000
- label: Hydrogen-line stars with such a wave (DESI spectra)
  value: 10 of 599 at 0.75 solar masses or more; none of 3,665 lighter
- label: Stars counted
  value: 40 in search A, 39 in search B, 36 in both
reproduce:
  command: uv run --with numpy,pandas,scipy python findings/code/fast-white-dwarf-rate/rate.py --boot
  files:
  - path: findings/code/fast-white-dwarf-rate/rate.py
    label: Every rate, the heavy and light counts and the nine stars of the table; explains the columns of the tables (seconds; with --boot under a minute)
  - path: findings/code/fast-white-dwarf-rate/stars.csv
    label: 'The 52 stars with a wave, any size, plus J0138+0614 (too slow) and J0628+6626 (failed the further check): wave, size, earlier report, state of our check'
  - path: findings/code/fast-white-dwarf-rate/new_stars.csv
    label: Waves and full cycles of the nine stars of the table
  - path: findings/code/fast-white-dwarf-rate/epochs_new.csv
    label: Measurements of the nine stars of the table, barycentric times (TDB)
  - path: findings/code/fast-white-dwarf-rate/planted.csv
    label: The 10,400 artificial waves and whether each was caught
  - path: findings/code/fast-white-dwarf-rate/population_1.csv
    label: The 17,935 stars, first half
  - path: findings/code/fast-white-dwarf-rate/population_2.csv
    label: Second half
  - path: findings/code/fast-white-dwarf-rate/cooler.csv
    label: The 784 most variable stars of 5,000 to 6,900 K
  data_inputs: Gaia DR4 epoch photometry; ZTF light curves through the SNAD viewer. The tables hold the search results, not the light curves of all stars.
credit:
  observed_by: ESA Gaia (DPAC); ZTF; DESI; SDSS; Pan-STARRS
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. White dwarf list, temperatures and masses: Gentile Fusillo et al. (2021). DESI types and masses for the comparison of heavy and light stars: Kilic et al. (2026). Of the 52 stars with a wave, 24 were reported before by others and 16 by us, and 7 more have a period in a public table; `stars.csv` names a source for each. For one of our 16, J1112+3943, an earlier table by Bustabad Alonso (doi:10.5281/zenodo.25522086) already held the full cycle.'
data:
  survey: Gaia DR4; ZTF; DESI; SDSS; Pan-STARRS
  release: Gaia DR4 epoch photometry; ZTF public light curves (through the SNAD viewer); DESI DR1 types and masses (arXiv:2606.25377); SDSS DR17 and DR20 spectra; Pan-STARRS DR2 detections
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). ZTF: Bellm et al. 2019, Masci et al. 2019; Samuel Oschin 48-inch Telescope, Palomar Observatory, supported by the U.S. National Science Foundation; read through the SNAD mirror (Malanchev et al. 2023). DESI DR1. SDSS and SDSS-V (www.sdss.org). Pan-STARRS1 Surveys (Chambers et al. 2016), through MAST.'
known_check:
  date: '2026-12-26'
  sources:
  - ADS full-text searches for rates of fast periods in white dwarfs and for the star names (2026-12-23, repeated 2026-12-26), and about 40 papers searched for passages, among them Hermes et al. 2017 (arXiv:1709.07004), Oliveira da Rosa et al. 2024 (arXiv:2407.05214), Moss et al. 2025 (arXiv:2507.06102), Manser et al. 2023, Reding et al. 2023, Steen et al. 2024, Lin et al. 2026, Xiang et al. 2026, Burdge & Householder 2026 (arXiv:2612.20959), Graham et al. 2026 (arXiv:2611.16166)
  - 'Zenodo white dwarf period tables, by Gaia number: Flanagan, Krone, Devine, Sharma, Stahl, Bustabad Alonso (doi:10.5281/zenodo.25558495, also 25522074, 25522086 and 25626130), with the records added up to 2026-12-26'
  - 'Automatic ZTF catalogue SCoPe (Healy et al. 2026, doi:10.5281/zenodo.20057104), by position, for the stars without an earlier claim (2026-12-26)'
  - Skydex entries, data files and pull requests, by name and Gaia number (2026-12-26); AAVSO VSX (2026-12-26); Gaia DR4 variability tables (2026-12-23); GitHub code by Gaia number (2026-12-26)
  result: 'No rate for this range of periods and temperatures that corrects for missed stars was found. Moss et al. (2025) list periods of magnetic stars within 100 parsecs; by our count 13 of 3,146 (4.1 ± 1.1 per 1,000, all temperatures, not corrected) lie between 5 and 65 minutes. We found no paper or entry that claims a period for the nine stars of the table. Automatic tables hold related periods of five of them (see Earlier work). The ZTF Variability Archive (Graham et al. 2026) needs a login and was not checked; it may hold some of these waves. SIMBAD was offline.'
reported_to: not yet
---

## Plain-language summary
White dwarfs are burnt-out stellar cores. Most shine steadily, but a few brighten and fade every few minutes to an hour, probably because a spotted star spins. We counted them, allowing for those we miss.

## Methods
- **List:** 17,935 white dwarf candidates (Gentile Fusillo et al. 2021) of 6,900 to 10,000 K (catalogue values, hydrogen atmosphere assumed), Gaia brightness G 15.5 to 19.5, north of −28°.
- **Two searches**, A and B, with separate code, looked for a steady wave in the same Gaia DR4 and ZTF data. Sizes are half the full range.
- **Missed stars:** we planted 10,400 artificial waves in real data and searched again (A without its last step, which loses 1 to 4 per cent more).

## Results
- **Rate** of waves of 1.5 per cent or more: 4.0 ± 0.7 per 1,000 in A (40 stars) and 3.5 ± 0.6 in B (39; 36 in both). We quote 3.7 ± 0.7. Within 100 parsecs: 6.4 ± 1.7.
- **Mass** (DESI, Kilic et al. 2026): with hydrogen lines, 10 of 599 stars of 0.75 solar masses or more have such a wave, and none of 3,665 lighter ones. Corrected: 27 ± 9 (A) and 26 ± 8 (B) per 1,000, against below 1.4 (95%). We can show this contrast for hydrogen-line stars only: of those without lines, 5 (A) or 6 (B) of 677 lighter ones have such a wave, and none of 32 heavy ones.
- **Lighter hydrogen-line stars** with such a wave exist, but are rare: among those with SDSS types in Gentile Fusillo et al. (2021), partly the same stars, A counts 5 of 334 heavy ones and 1 of 2,012 lighter ones (J0130+0403; catalogue masses, not in the attached tables). Outside both samples, J1133+2402 (0.50, SDSS spectrum) is another, and so probably are J2041-1913 (0.49) and J0529+0131 (0.71, but 0.76 in Vincent et al. 2024), typed only from Gaia's coarse spectra.
- At least 11 of A's 40 stars take two unequal humps per full cycle.

Most counted stars were reported before, by others or by us (`stars.csv`). For these nine we found periods in automatic tables at most (see Earlier work):

| Star | RA, Dec (deg, epoch 2016.0) | G | Temperature (K), mass (Suns), if hydrogen-rich | Wave (s) | Size in Gaia, ZTF (%) | Spectrum | Further check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| J0315+0521 | 48.75696, +5.35311 | 19.5 | 9,100 ± 1,700, 0.86 ± 0.30 | 2670.583 ± 0.001 (cycle: twice) | 2.9 ± 0.6, 3.9 ± 0.4 | none found | clear |
| J0529+0131 | 82.44748, +1.53026 | 18.2 | 7,000 ± 190, 0.71 ± 0.05 | 2477.050 ± 0.001 (cycle: perhaps twice) | 1.6 ± 0.2, 1.9 ± 0.2 | hydrogen (Gaia) | clear |
| J0637-1544 | 99.46132, -15.73568 | 18.6 | 8,400 ± 480, 0.81 ± 0.10 | 2225.661 ± 0.001 (cycle: twice) | 1.6 ± 0.3, 1.4 ± 0.3 | no lines (Gaia) | likely |
| J0803-0906 | 120.89134, -9.11632 | 19.0 | 8,700 ± 530, 0.84 ± 0.11 | 2720.232 ± 0.001 | 2.9 ± 0.6, 2.4 ± 0.5 | hydrogen (Gaia) | likely |
| J0917+1942 | 139.46255, +19.70019 | 18.6 | 8,000 ± 540, 0.79 ± 0.12 | 3091.844 ± 0.002 (cycle: twice) | 1.8 ± 0.3, 1.9 ± 0.2 | no absorption lines; hydrogen emission suspected (SDSS) | clear |
| J1010+4131 | 152.64774, +41.52601 | 19.1 | 8,000 ± 480, 0.94 ± 0.10 | 2837.367 ± 0.002 | 1.6 ± 0.3, 1.5 ± 0.3 | hydrogen (SDSS) | likely |
| J1840+4221 | 280.09282, +42.35964 | 19.4 | 8,200 ± 860, 0.96 ± 0.15 | 1097.3247 ± 0.0002 | 1.8 ± 0.4, 1.9 ± 0.2 | hydrogen (SDSS) | likely |
| J1912+2044 | 288.08136, +20.74075 | 19.2 | 9,800 ± 460, 0.98 ± 0.08 | 1605.3644 ± 0.0004 | 1.7 ± 0.3, 1.8 ± 0.2 | hydrogen (SDSS) | clear |
| J2041-1913 | 310.28338, -19.22355 | 19.2 | 7,400 ± 480, 0.49 ± 0.12 | 957.8625 ± 0.0002 | 2.3 ± 0.5, 1.9 ± 0.4 | hydrogen (Gaia) | likely |

Our entry [cool-waves-on-schedule](https://skydex.org/cool-waves-on-schedule), posted the same day, follows five of the stars in `stars.csv` in surveys not used here: J0529+0131 and J0917+1942 of this table, and J0138+0614, J0744+6004 and J0840-1428.

A third program found all nine again. "Clear": chance below 1 in 1,000. "Likely": less clear (weakest: J2041-1913, about 1 in 25), or not seen in older Pan-STARRS data (J1840+4221, also J0637-1544), which are too few to settle it. "Gaia" types: Vincent et al. (2024).

## Ruled out
- **Chance:** of 1,618 stars past its Gaia step, B passed none with shuffled ZTF data. Not repeated for all of A.
- **J0628+6626** passed B but failed the further check, so it is left out. With it, B is 3.6 and one lighter hydrogen star counts.
- **Cooler stars:** among the 784 most variable of 7,335 stars at 5,000 to 6,900 K we found no such wave; 11 were expected. Our 6,900 K limit lies just below the coolest star counted, which raises the rate a little.

## Limits
- A coding error made A skip 453 stars. Tested later by the same rules, two passed and are counted (J1840+4221, J1912+2044).
- Without the five "likely" stars the rates are 3.4 (A) and 3.3 (B).
- Five of the ten heavy hydrogen-line stars are magnetic, against 99 of all 599. We do not show whether mass, magnetism, spin or something else causes the contrast.
- Light curves alone do not prove spin: Lin et al. (2026) list three counted stars, two of them among these ten, as possible close pairs.

## Earlier work
- Heavier stars were suspected to spin faster (Hermes et al. 2017; Oliveira da Rosa et al. 2024). Among magnetic stars, Moss et al. (2025) find periods more often in heavy ones, but no strong trend of period with mass.
- Graham et al. (2026) find periods of any cause automatically in 0.3 to 0.7 per cent of 566,987 white dwarf candidates, depending on the cut, not corrected for missed ones.
- Automatic tables already hold the full cycles of J0315+0521 (Healy et al. 2026) and J0917+1942, the wave of J1912+2044, and one-day copies for J0315+0521, J0529+0131 and J1840+4221 (Bustabad Alonso 2026).
