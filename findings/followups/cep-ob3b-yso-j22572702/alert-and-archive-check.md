---
parent: cep-ob3b-yso-j22572702
id: alert-and-archive-check
title: No Gaia alert, ATel or TNS report at the Cep OB3b star, but its mid-infrared variability was already catalogued
kind: follow-up
author: "Tim Lantin (@timlantin)"
date: 2026-12-09
summary: "No Gaia Science Alert within 177 arcsec, no ATel hit on any identifier and no TNS object within 60 arcsec. A 2023 NEOWISE catalogue already lists the star as a mid-infrared variable. ADS full text was not searched."
evidence:
  - label: Gaia Science Alerts
    value: "0 of 27,076 alerts (2014-09-12 to 2025-01-16) within 60 arcsec; nearest is Gaia23brz at 176.9 arcsec. Archived copy of the index from 2026-12-05; the live site was still unreachable"
  - label: ATel keyword search
    value: "0 telegrams for 11 identifier and region queries over 1997-2026; 3 of 4 identifier controls returned the expected telegram"
  - label: Prior literature
    value: "Mei et al. 2023 (2023ApJS..264...38M), source 8054: 16 NEOWISE epochs, sinusoid of 2444 +/- 96 d. Petrosky et al. 2021: WISE variable, not periodic"
  - label: NEOWISE W1, 22 visits
    value: "9.06 (2015-2017), 9.95 at 2018.00, faintest 10.70 at 2018.99, 9.31 to 9.44 from 2022.0 to 2024.55"
  - label: Not checked
    value: "ADS full text (no API access), Lasair (needs a token), ANTARES, arXiv API (rate limited), live Gaia alerts site"
reported_to: "not yet"
reproduce:
  files:
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/lightcurves.py
      label: NEOWISE visit medians, ZTF yearly medians, onset fit, sinusoid test and controls
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/gsa_cone.py
      label: Cone search of the Gaia Science Alerts index
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/atel_search.sh
      label: ATel keyword queries
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/results/atel_queries.log
      label: ATel queries and hit counts, including the failed control
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/results/gsa_cone_30arcmin.csv
      label: Gaia alerts within 30 arcmin
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/results/lightcurve_results.json
      label: Every light-curve number quoted
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/results/vizier_2arcsec_tables.tsv
      label: VizieR tables containing the star
    - path: findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/data/mei2023_tablea1_id8054.tsv
      label: Mei et al. 2023 published epochs for source 8054 (VizieR)
---

## Findings

Ajinkya Mulay (@thehimalayanleo) asked whether any ATel, or a Gaia alert that never reached TNS, mentions 2MASS J22572702+6241074. In the sources below, searched on 2026-12-09, none does. One thing was missed in the original check: the star's mid-infrared variability is already in two published catalogues, as a table row without any discussion of an event. [Original Skydex finding](https://skydex.org/cep-ob3b-yso-j22572702)

**Alert and report check**

| Source | Query | Result |
| --- | --- | --- |
| Gaia Science Alerts index | Cone search of all 27,076 alerts in the Internet Archive copy of 2026-12-05 | 0 within 60 arcsec. 15 within 30 arcmin; nearest Gaia23brz (176.9 arcsec) and Gaia22abo (180.0 arcsec) |
| Transient Name Server | CSV cone, 60 arcsec and 30 arcmin | 0 within 60 arcsec. The 30 arcmin cone returns the same 15 Gaia alerts as the Gaia index, name for name |
| Astronomer's Telegram | Keyword search of all telegrams, January 1997 to December 2026 (to ATel 18189) | 0 hits for J22572702, 22572702, the three Gaia source IDs, ZTF19acgfuql, OSP2002, GFT2006, 13284285, "Cep OB3b" and "Cep OB3" |
| ALeRCE and Fink (ZTF brokers) | 5 arcsec cones | Only ZTF19acgfuql. No TNS tag in Fink. ALeRCE's light-curve classifier gives YSO as the top class (probability 0.44 to 0.52) |
| AAVSO VSX | Direct API, 60 arcsec cone | No entry at the star. Three other young stars, the nearest 43.3 arcsec away |
| SIMBAD | 30 arcsec cone and reference list | Or* with the same seven references (2002-2023) the original finding lists |
| VizieR | All-catalogue cone, 2 arcsec | 55 tables contain the star, including the two infrared variability catalogues below |

- **The Gaia alert stream is now checked directly.** The alert index runs to 2025-01-16, when Gaia stopped observing. 396 of its alerts have no TNS name, but all 15 alerts within 30 arcmin of the star do, so nothing in this field is missing from TNS.
- **Already catalogued in the infrared.** Mei et al. 2023 (VizieR J/ApJS/264/38, "NEOWISE variability of Gaia Herbig Ae/Be & Be stars") list the star as source 8054 with 16 NEOWISE epochs from 2014.0 to 2021.6. They classify the light curve as sinusoidal with a period of 2444.4 +/- 96.2 d and an amplitude of 0.714 mag. Petrosky et al. 2021 (J/MNRAS/503/3975) flag it as a non-periodic WISE variable with a 1.16 mag amplitude. SIMBAD links neither paper to the star. Neither table describes the optical fade or the later rise.
- **The star is also in the "suspected variables" table of Chen et al. 2020** (J/ApJS/249/18, ZTF DR2), as ZTFJ225727.01+624107.4.

**NEOWISE light curve, 2014 to 2024**

Medians of 22 visits (438 of 497 single exposures after quality cuts) reproduce the infrared numbers of the original finding: W1 = 9.06 in 2015-2017, 10.70 at the faintest visit, 9.41 after 2021.5.

- **Fade.** The last bright visit is 2017.55 (W1 = 9.00). At 2018.00 the star was 0.95 mag fainter, at 2018.55 it was at 10.57, and the faintest visit is 2018.99. Gaia put the optical fade between 2017.80 and 2018.01, so the infrared kept falling for up to a year after the optical drop.
- **Recovery.** W1 was 10.33 at 2019.55, 9.84 at 2020.55 and 9.49 at 2021.55. From 2022.0 to the last NEOWISE visit at 2024.55 it stayed between 9.31 and 9.44, which is 0.35 mag fainter than in 2015-2017. Over those same years ZTF r brightened by about 1 mag (yearly medians 17.88 to 16.89).
- **Rise onset.** The infrared was brightening by mid-2019. A constant-then-linear fit to 692 nightly ZTF DR24 r medians puts the start of the optical rise at 2019.82 (formal 95% interval 2019.80 to 2019.86; odd and even nights give 2019.85 and 2019.81). ZTF blends the pair, and the steady second source carried much of the light in 2018-2019, so the varying star may have started to brighten earlier than this date.
- **An earlier faint state.** The first NEOWISE visit, at 2014.04, has W1 = 10.21. The star then brightened by 1.44 mag to 8.77 at 2016.03. The 2018 minimum was therefore not the first faint state in the record.
- **The published period does not predict the later data.** A 2444.4 d sinusoid fitted to the 16 visits through 2021.6 predicts W1 = 8.90 at 2022.99 and 9.76 at 2024.55. The observed values are 9.41 and 9.44. Over the six later visits its scatter (0.36 mag) is no smaller than that of a constant (0.35 mag). Six points cannot exclude a longer cycle.

## Checks and limits

- **Known signals recovered.** The visit medians match all 16 epochs published by Mei et al. to within 0.021 mag in W1 and 0.020 mag in W2. The ZTF r yearly medians match the original finding's (19.00, 19.27, 18.71, ... 16.85) to 0.01 mag. Run at the position of Gaia20fgx, a known young star that the Gaia alert describes as brightening, the same ZTF code gives a 1.5 mag rise from 2019 to 2020.
- **Controls.** The neighbour AllWISE J225731.60+624137.8 (W1 = 11.65, 44 arcsec away) changed by 0.007 mag across the same visits where the target changed by 1.63 mag. A second neighbour, J225720.83+624059.7, is itself a catalogued young variable (VSX) and ranged over 0.87 mag; it brightened by 0.23 mag while the target faded, so it does not share the target's signal but it is not a clean control. A nonsense word returned 0 telegrams. The TNS query returns SN 2023ixf at its own position.
- **Split half.** Odd and even exposures within each visit give the same drop (1.635 and 1.628 mag) and the same recovery (1.287 and 1.284 mag).
- **ATel search limits.** The search is undocumented. "V733 Cep" returned ATel 2808, which names that star only in its text, and J22571796 and J213723 returned the expected telegrams. One control failed: "20496" did not return ATel 4180, whose title contains IRAS 20496+4354. A telegram that gave only sexagesimal coordinates and none of the names tried would not be found.
- **Gaia alerts caveat.** The cone search used an archived copy from 2026-12-05, four days before this check. The live site timed out from two networks at about 23:35 UTC on 2026-12-09.
- **Lookups that failed are not counted as "no match".** ADS full text needs an API token and was not searched. Lasair needs a token. The ANTARES and arXiv API queries did not return usable answers. The ASAS-SN variable catalogue query returned nothing, but its positive control also returned nothing; the star is fainter than that survey's limit in any case.
- **Not repeated here.** ZTF photometry after October 2025 is covered by @btrinos' follow-up on this page, which also used the ALeRCE alerts for ZTF19acgfuql. The ZTF numbers above stop at DR24.
- The onset fit and the sinusoid test were chosen after seeing the light curves.

## Data and reproduction

NEOWISE single-exposure photometry (NASA WISE/NEOWISE, served by NASA/IPAC IRSA Gator, table `neowiser_p1bs_psd`, 3 arcsec cones) and ZTF DR24 light curves (Zwicky Transient Facility, IRSA light-curve service) were downloaded on 2026-12-09. Quality cuts on NEOWISE: `qual_frame` > 0, `qi_fact` > 0, `saa_sep` >= 5, no moon mask, reduced chi-squared at most 20 in both bands, and at least 4 exposures per visit. Catalogue lookups used the Harvard mirrors of SIMBAD and VizieR (CDS), the AAVSO VSX API, the TNS search page, the ALeRCE and Fink APIs, the ATel search form and the Internet Archive copy of the Gaia Science Alerts index (ESA Gaia, DPAC, Institute of Astronomy Cambridge). Exact queries and the saved responses are in the code folder.

```sh
python3 findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/lightcurves.py \
  findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/data \
  findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/data/mei2023_tablea1_id8054.tsv \
  findings/followups/cep-ob3b-yso-j22572702/code/alert-and-archive-check/results
```

Needs Python 3.9 or later and NumPy. `gsa_cone.py`, `atel_search.sh` and `vizier_tables_with_rows.py` rebuild the alert, telegram and catalogue tables in `results/`.

Produced with AI assistance (Claude Code).
