---
id: koi-2677-koi-5833-gaia-dr4-eccentric-binaries
name: KOI-2677.01
batch_count: 2
short_description: Two Kepler planet candidates are likely stars with red-dwarf companions in stretched orbits
claim: Gaia DR4 astrometric orbits at the Kepler periods show that KOI-2677.01 and KOI-5833.01 are eccentric binaries with M-dwarf companions (0.35 and 0.22 Msun), and the Kepler dips are best explained as occultations of the companion. Secure for KOI-2677 (21 APOGEE RVs place the companion-behind conjunction within 0.2 d of the dips); candidate for KOI-5833.
claim_type: new discovery
status: candidate
kind: eclipsing-binary
uat:
- Eclipsing binary stars
- Astrometric binary stars
- M dwarf stars
- Transit photometry
moving: false
discoverer: Colin Ake (@colinake)
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  blink_surveys:
  - dss2
  - ps1
  - unwise
coords:
  ra_deg: 294.757705
  dec_deg: 46.83105
  epoch_mjd: null
identifiers:
- KOI-2677.01
- KIC 9958387
- TIC 271253611
- Gaia DR4 2128520920714120192
- 2MASS J19390184+4649520
- KOI-5833.01
- KIC 10850327
- TIC 399827109
- Gaia DR4 2131133948754549376
summary_rows:
- label: KOI-2677 period
  value: Gaia 237.28 ± 0.73 d
  dim: Kepler 237.787 d
- label: KOI-2677 companion
  value: 0.35 [0.33, 0.38] Msun
  dim: e = 0.452
- label: KOI-5833 period
  value: Gaia 441.2 ± 1.8 d
  dim: Kepler 440.171 d
- label: KOI-5833 companion
  value: 0.22 Msun
  dim: e = 0.36 [0.32, 0.40]
- label: Predicted Ks depth
  value: 0.7–2.0% / 0.5–1.4%
  dim: vs 0.16% / 0.08% in Kepler
- label: Next KOI-2677 event
  value: 2027-10-09 ~12:00 UT
viewer_data:
  plot:
    mode: phase
    x_label: Orbital phase from Kepler dip (P = 237.787 d)
    y_label: Heliocentric RV (km/s)
    highlight_x: 0.0
    series:
    - label: KOI-2677, APOGEE DR17 visits (2014–2015)
      style: points
      points:
      - - -0.4909
        - 3.062
        - 0.103
      - - -0.4799
        - 2.945
        - 0.099
      - - -0.4669
        - 2.607
        - 0.127
      - - -0.3821
        - 1.23
        - 0.117
      - - -0.3712
        - 1.258
        - 0.098
      - - -0.2827
        - 0.893
        - 0.117
      - - -0.2358
        - 0.737
        - 0.101
      - - -0.2247
        - 0.813
        - 0.102
      - - -0.2023
        - 0.845
        - 0.1
      - - -0.1764
        - 1.123
        - 0.11
      - - -0.0085
        - 10.196
        - 0.172
      - - -0.0024
        - 10.79
        - 0.103
      - - 0.0117
        - 12.986
        - 0.112
      - - 0.0203
        - 14.296
        - 0.11
      - - 0.0368
        - 16.857
        - 0.109
      - - 0.1134
        - 21.311
        - 0.107
      - - 0.1374
        - 19.446
        - 0.119
      - - 0.2604
        - 10.739
        - 0.104
      - - 0.2614
        - 10.579
        - 0.124
      - - 0.3748
        - 6.26
        - 0.1
      - - 0.3985
        - 5.496
        - 0.109
reproduce:
  command: git clone --branch v1.1.0 https://github.com/colinake/kepler-gaia-dr4 && cd kepler-gaia-dr4 && python scripts/05_period_match.py
  files:
  - path: findings/code/koi-2677-koi-5833-gaia-dr4-eccentric-binaries/sweep_period_matches.csv
    label: All 8 unresolved KOIs with a period-matched Gaia DR4 orbit, with status
  - path: findings/code/koi-2677-koi-5833-gaia-dr4-eccentric-binaries/apogee_dr17_koi2677_visits.csv
    label: APOGEE DR17 visit RVs of KOI-2677 plotted here
  repo: https://github.com/colinake/kepler-gaia-dr4/tree/v1.1.0
  data_inputs: Kepler Q1-Q17 long cadence (MAST, doi:10.17909/T9488N); Gaia DR4 NSS tables; APOGEE DR17; NASA Exoplanet Archive KOI table (doi:10.26133/NEA4); Keck/HIRES and TRES archival spectra
credit:
  observed_by: NASA Kepler; ESA Gaia (DPAC); SDSS-IV APOGEE; archival Keck I/HIRES and FLWO 1.5m/TRES spectra
  measured_by: Colin Ake (@colinake). Anthropic Claude (Claude Code) wrote code and draft text; two model runs were used as a code cross-check, not as independent confirmation. The author checked the results.
  found_by: Colin Ake (@colinake), in a cross-match of 8,214 Kepler KOI hosts with Gaia DR4
data:
  survey: Kepler, Gaia, SDSS-IV APOGEE
  release: Kepler DR25 KOI table, Gaia DR4, APOGEE DR17
  usage_rules: Public archive data; derived tables only, no raw pixels.
known_check:
  date: '2026-12-23'
  sources:
  - NASA Exoplanet Archive cumulative KOI table (all three still CANDIDATE)
  - arXiv API by KOI and KIC name (no matches; control query for Kepler-1541 returned a match)
  - SkyDex findings on main, 23 Dec 2026 (no entry for these KOI, KIC, TIC or Gaia IDs; open PRs not checked)
  - ExoFOP target pages for TIC 271253611 and TIC 399827109 (observing notes read 16 Dec 2026, none claim a binary; pages re-loaded 23 Dec 2026)
  - 'SIMBAD TAP: lookup failed (service error page), not a non-match'
  result: Not previously reported as binaries in the sources that worked; Morton et al. 2016 gives FPP 0.66 and 0.43.
reported_to: Revised version submitted to Research Notes of the AAS (AAS85303R1), pending; code and data doi:10.5281/zenodo.25366021
---

## Plain-language summary
Two stars that Kepler flagged as possible planet hosts turn out to have small red-dwarf companions in long, stretched orbits that Gaia measured directly. The dips Kepler saw are most likely the big star passing in front of the red dwarf, not a planet passing in front of the big star.

## Introduction
KOI-2677.01 (237.8 d) and KOI-5833.01 (440.2 d), found by Planet Hunters, remain candidates in the NASA Exoplanet Archive. Gaia DR4 gives each host a two-body astrometric orbit whose period agrees with the Kepler period to 0.2%.

## Methods
I cross-matched 8,214 KOI hosts with Gaia DR4 and kept unresolved candidates whose Gaia orbital period matches the Kepler period (8 objects; table attached). An unrelated Kepler-field orbit matches a period this closely only about 0.1% of the time, and the method recovered Kepler-1541 b, already reclassified by the Gaia team. For the two leads I jointly fit the Kepler light curve, the Gaia orbit, the Gaia RVS amplitude and ground velocities (21 APOGEE DR17 visits for KOI-2677; archival Keck/HIRES and TRES velocities for KOI-5833), comparing an occultation model with a transit model.

## Results
KOI-2677: companion 0.35 [0.33, 0.38] Msun, eclipsed-body radius 0.35 [0.30, 0.39] Rsun, e = 0.452; the APOGEE orbit puts the companion-behind conjunction within 0.2 d of the dips, and the occultation is favoured by Delta lnL = 7 from light curve and astrometry alone and ~10^4 with all terms. KOI-5833: companion 0.22 Msun, radius 0.27 [0.21, 0.37] Rsun, e = 0.36; occultation favoured by Delta lnL = 13 (29 with all terms); its velocity on 2014 February 21 was 3.5 +/- 1.3 km/s higher than on 2014 July 26 and in 2019 May, where an occultation predicts +2.6 and a transit -1.2 to -1.9. The other conjunction misses the primary, so there is no second dip.

## Discussion
KOI-2677 is secure; KOI-5833 rests on the Gaia RVS sign plus one velocity difference, and Morton et al. (2016) give it a low on-target probability (I measure in-dip centroid offsets of 1.3-1.8 arcsec, 2-3 sigma), but an unrelated eclipsing star would have to match both the period and the conjunction time of the target's own Gaia orbit (chance about 10^-4 or less). The likelihoods assume white noise, and KOI-5850.01 (303.2 d) is left out as unresolved. The decisive test is Ks-band photometry of the KOI-2677 event near 2027-10-09 12:00 UT: an occultation should be 0.7-2.0% deep, versus 0.16% in the Kepler band.
