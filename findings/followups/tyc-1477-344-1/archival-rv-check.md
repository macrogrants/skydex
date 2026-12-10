---
parent: tyc-1477-344-1
id: archival-rv-check
title: 26 Gaia epoch velocities and one 2023 APOGEE spectrum show two brief velocity dips, but no period
kind: follow-up
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "Gaia DR4 epoch RVs (26 transits, 16 visits) sit at 31.6-39.0 km/s except for two dips to 19.3 and 12.6 km/s, 802 d apart. A 2023 SDSS-V APOGEE visit gives +35.58 km/s, single-lined. The period is still not determined."
reported_to: "not yet"
reproduce:
  command: cd findings/followups/tyc-1477-344-1/code/archival-rv-check/code && python3 12_tyc1477.py && python3 18_tyc1477_period_scan.py
  files:
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/code/18_tyc1477_period_scan.py
      label: Period scan of the Gaia epoch velocities, with shuffled-velocity and known-binary controls
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/code/12_tyc1477.py
      label: Epoch table from APOGEE, LAMOST and Gaia; moonlight test for the LAMOST MRS spectrum
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/code/15_gaia_bulk_epoch_rv.py
      label: Reads one star's Gaia DR4 epoch velocities from the ESA bulk-download Parquet files
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/code/04_xmatch.py
      label: Archive cone searches (APOGEE, SDSS, GALAH, RAVE, DESI, ESO, KOA, SIMBAD)
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/out/tyc1477_rv_epochs.csv
      label: APOGEE and LAMOST epochs
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/out/gaia_bulk/tyc-1477-344-1_rvs_epoch_parameters_single.csv
      label: The 26 Gaia DR4 epoch velocities
    - path: findings/followups/tyc-1477-344-1/code/archival-rv-check/out/archive_holdings.csv
      label: Every archive query, its status and row count
  data_inputs: "Gaia DR4 rvs_epoch_parameters_single (ESA bulk-download repository) and TAP; SDSS-V DR19/DR20 (valis API, SkyServer); LAMOST DR10-DR12 v2.0; APOGEE DR17; GALAH DR4; RAVE DR6; DESI DR1; ESO and Keck archives; SIMBAD (CfA mirror). Accessed 2026-12-10 UTC."
evidence:
  - label: New data
    value: "Gaia DR4 epoch RVs: 26 valid transits in 16 visits, 2014-09-08 to 2018-08-09. SDSS-V APOGEE: one visit, 2023-05-26, S/N 172"
  - label: Gaia epoch velocities
    value: "14 visits between 31.6 and 39.0 km/s; 19.30 +/- 0.31 km/s on 2016-05-29 (two transits) and 12.58 +/- 0.45 km/s on 2018-08-09 (one transit)"
  - label: Fastest change
    value: "39.01 km/s on 2018-06-16 to 12.58 km/s on 2018-08-09: 26.4 km/s in 54 days"
  - label: APOGEE 2023
    value: "+35.575 +/- 0.023 km/s (formal), one cross-correlation component; inside the Gaia high-velocity band, 4.5 yr after the last Gaia RVS transit"
  - label: Period
    value: "Not determined. Best string-length period 67 d; shuffled velocities do as well 14% of the time. Same scan recovers HD 241325 at 940 d (Gaia orbit 942.7 d)"
  - label: Archives with no spectrum
    value: "APOGEE DR17, GALAH DR4, RAVE DR6, DESI DR1, SDSS optical/BOSS (DR17, DR19, DR20), ESO (Phase 3 and raw), Keck KOA. LAMOST DR10-12 hold only the three spectra the parent already listed"
---

## Findings

Milton (@miltonsilvero) noted in the [parent finding](https://skydex.org/tyc-1477-344-1) that Gaia DR4 epoch radial velocities could not be retrieved at audit time, and that the orbital period is unknown. This follow-up adds two public datasets the parent did not use: the 26 Gaia DR4 epoch velocities, read from the ESA bulk-download repository, and one SDSS-V APOGEE spectrum from 2023. **They show the shape of the variation but do not fix a period.** The star spends most of its time between 31.6 and 39.0 km/s and was caught twice at much lower velocity.

![All public radial velocities of TYC 1477-344-1 against time: Gaia DR4 RVS visits, two LAMOST low-resolution epochs, one LAMOST medium-resolution epoch and the 2023 SDSS-V APOGEE visit.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/tyc-1477-344-1/assets/archival-rv-check/tyc1477_rv_epochs.png)

**Gaia DR4 epoch velocities** (transits within 0.6 d averaged into one visit; all 26 are flagged valid by Gaia)

| Date (UTC) | Days from J2010.0 | RV (km/s) | Error | Transits |
| --- | ---: | ---: | ---: | ---: |
| 2014-09-08 | 1710.52 | 34.21 | 0.78 | 2 |
| 2014-12-21 | 1815.22 | 38.44 | 0.52 | 1 |
| 2015-01-16 | 1841.22 | 37.42 | 0.64 | 1 |
| 2015-02-11 | 1866.96 | 37.69 | 0.44 | 1 |
| 2015-07-07 | 2013.29 | 32.46 | 0.57 | 1 |
| 2015-08-31 | 2068.21 | 34.31 | 0.47 | 2 |
| 2016-01-30 | 2220.44 | 37.06 | 0.50 | 1 |
| **2016-05-29** | 2340.08 | **19.30** | 0.31 | 2 |
| 2016-08-21 | 2423.57 | 32.18 | 0.51 | 1 |
| 2017-03-02 | 2616.79 | 37.50 | 0.49 | 1 |
| 2017-09-08 | 2806.81 | 31.57 | 0.29 | 3 |
| 2017-09-18 | 2816.80 | 31.70 | 0.30 | 3 |
| 2017-12-17 | 2906.90 | 35.55 | 0.35 | 2 |
| 2018-03-11 | 2990.72 | 37.19 | 0.37 | 2 |
| 2018-06-16 | 3088.22 | 39.01 | 0.34 | 2 |
| **2018-08-09** | 3142.16 | **12.58** | 0.45 | 1 |

- The 2016 dip is measured twice, 1.8 hours apart: `19.28 ± 0.44` and `19.32 ± 0.44 km/s`. The 2018 dip rests on a single transit.
- The dips are 802.1 d apart. The velocity fell `26.4 km/s` in the 54 days before the second dip, and had returned to `32.2 km/s` 83 days after the first.
- The 14 high visits are not constant either: mean `35.45`, standard deviation `2.66 km/s`, against errors of 0.3 to 0.8 km/s.
- These numbers match the parent's Gaia summary statistics (26 transits, robust range 12.58 to 39.09 km/s, median 34.36 km/s).

**SDSS-V APOGEE, 26 May 2023** (APOGEE_ID `2M14362956+1557295`, plate 10089, fibre 141, MJD 60090, Apache Point 2.5 m)

- `V_helio = +35.575 ± 0.023 km/s` in DR19 and `+35.588 ± 0.023 km/s` in the DR20 reprocessing. The error is the pipeline's formal value; APOGEE visit velocities are usually trusted to about 0.1 km/s. S/N 172, visit flag 0.
- The pipeline found one cross-correlation component, so there is no second set of lines in the H band at that date. Its stellar parameters (`Teff 4962 K`, `log g 3.43`, `[Fe/H] −0.18`) agree with the parent's Gaia values. The star-level flag `RV_SUSPECT` is set.
- The velocity lies inside the Gaia high band (31.6 to 39.0 km/s), 4.5 years after the last Gaia RVS transit. It is consistent with the Gaia series and adds nothing on the period.

**Period search.** A string-length scan from 40 to 1,600 d over the 16 Gaia visits gives its best period at 67 d, but 14% of scans on shuffled velocities do as well. Many periods from 42 d to about 900 d fold the data acceptably. No period is supported. The pattern of short excursions below a steadier level is what an eccentric orbit seen near periastron would give, and also what a short-period orbit sampled this sparsely could give. The data do not separate the two.

**The other archives.**

- LAMOST DR10, DR11 and DR12 hold the same three observations the parent listed: low-resolution spectra on 2015-01-23 (`36.6 ± 5.0 km/s`) and 2016-02-24 (`33.3 ± 5.2 km/s`), and one medium-resolution visit on 2018-05-27 at S/N 1 to 3. The Gaia visit of 2015-01-16, a week before the first, reads `37.4 km/s`.
- The medium-resolution visit reports `−14.5 ± 3.2 km/s`. The parent rejected it for low S/N, and it should stay rejected. Gaia measured `+39.0 km/s` 19 days later. A candidate explanation: the Moon was 26° away and about two days before full, and scattered moonlight would appear at the barycentric correction, which was `−13.7 km/s` on that date.
- No spectrum in APOGEE DR17, GALAH DR4, RAVE DR6, DESI DR1, SDSS optical or BOSS (DR17, DR19, DR20), the ESO archive or the Keck archive. SIMBAD lists only the Gaia DR2 velocity.

## Checks

- **Bulk-repository route validated.** The same reader returns, for HD 241325 and TYC 5538-1204-1, the epoch velocities their Skydex findings published from Gaia DataLink: 20 of 20 and 32 of 32 transits, largest difference 0.0005 km/s.
- **Known signal recovered.** The period scan run on HD 241325's Gaia epochs finds 940 d (Gaia orbit: 942.7 d), better than all but 0.5% of shuffles.
- **Control that can fail.** Shuffled velocities for the target reach the observed string length in 14% of trials, so the 67 d value is not a detection. TYC 5538-1204-1, whose 2,534 d period is longer than its velocity coverage, also returns no significant period (8%), as it should.
- **Out-of-sample check.** The 2023 APOGEE point was compared with the Gaia curve folded at each acceptable period. It rules out a few narrow period windows near 73 d and from 858 to 873 d, where it would fall on a dip, and is compatible with the rest.
- **Archive queries validated on known binaries.** Each query was first run on a star known to be in that archive: Gaia BH1 (LAMOST, ESO, Keck), Gaia BH2 (GALAH, ESO), 2M05215658+4359220 (APOGEE DR17, Keck), a six-visit SDSS-V APOGEE binary, and a six-epoch RAVE binary. All were recovered.

## Caveats

- No orbit was fitted. With two dips, any period is a guess.
- The 2018 dip is one transit. Gaia flags it valid and it is the minimum in Gaia's own robust statistics, but it has no same-day repeat.
- APOGEE and Gaia RVS velocity zero points can differ by a few tenths of a km/s. That does not matter at this precision.
- Lookups that failed and are not counted as empty: the CADC archive (HTTP 503), the OHP ELODIE/SOPHIE archive (refuses automated access), and CDS VizieR and SIMBAD in Strasbourg (offline; a SIMBAD mirror with data to October 2026 was used, and VizieR journal tables were not searched exhaustively). LAMOST DR13 and DESI DR2 are not public.

## Credit

Parent finding and the RV-variability audit: Milton (@miltonsilvero). Data: ESA Gaia DR4 and DPAC; SDSS-V and the APOGEE team; LAMOST; GALAH, RAVE, DESI, ESO and Keck Observatory Archive for the searches that came back empty; SIMBAD. Produced with AI assistance (Claude Code); the numbers come from the attached scripts.
