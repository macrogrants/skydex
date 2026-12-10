---
id: gaia-dr4-bdasoi-00278-00101-refuted
name: HD 31560 (GJ 2037)
batch_count: 2
short_description: Gaia DR4's two shortest-period brown dwarf candidates are not there. Archival radial velocities are flat to a few m/s
subtitle: Gaia-BDASOI-00278 (HD 31560) and Gaia-BDASOI-00101 (HIP 108930) · predicted K at least 2,379 and 3,060 m/s · HARPS and HIRES allow at most 9 and 15 m/s
claim: 'Archival radial velocities rule out the two shortest-period candidates in the Gaia DR4 brown dwarf list (Gaia-BDASOI). For Gaia-BDASOI-00278 around HD 31560 (GJ 2037; P = 1.577 d, 47 MJup dark companion) the Gaia orbit predicts a primary semi-amplitude of at least 2,379 m/s (99.85% lower bound), but a Keplerian at the Gaia period allows at most 138 m/s in 5 HARPS nights over 8.2 years and at most 8.8 m/s in 28 Keck/HIRES nights over 21.9 years (K + 3 sigma). For Gaia-BDASOI-00101 around HIP 108930 (GJ 847 A; P = 1.583 d, 38 MJup) the prediction is at least 3,060 m/s, while 16 HARPS nights over 6.9 years allow at most 15 m/s. At the Gaia periods this excludes companions above 0.04 MJup and 0.08 MJup. Both orbits are new in DR4 (2026-12-02), and no earlier test of either was found on 2026-12-10.'
claim_type: null-result
kind: astrometric-companion-refutation
moving: false
discoverer: Ajinkya Mulay (@thehimalayanleo)
discovered_date: '2026-12-10'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: 60" across
  figure: null
  figure_caption: null
coords: {ra_deg: 73.92567, dec_deg: -28.56501, epoch_mjd: null}
identifiers: [Gaia-BDASOI-00278, HD 31560, GJ 2037, HIP 22907, Gaia DR4 4879850208590379904, Gaia-BDASOI-00101, HIP 108930, GJ 847 A, L 118-273, Gaia DR4 6395797879656439936]
summary_rows:
- {label: HD 31560 predicted, value: 'K at least 2,379 m/s', dim: 'Gaia DR4 P 1.5771 d, 47 MJup dark companion, 99.85% lower bound'}
- {label: HD 31560 allowed, value: 'K at most 8.8 m/s', dim: 'Keck/HIRES, 28 nights over 21.9 yr (HARPS alone: 138 m/s, 5 nights)'}
- {label: HIP 108930 predicted, value: 'K at least 3,060 m/s', dim: 'Gaia DR4 P 1.5827 d, 38 MJup dark companion, 99.85% lower bound'}
- {label: HIP 108930 allowed, value: 'K at most 15 m/s', dim: 'HARPS, 16 nights over 6.9 yr, rms 6.85 m/s'}
- {label: mass limit at Gaia P, value: 'below 0.04 and 0.08 MJup', dim: 'against 47 and 38 MJup in the Gaia candidate list'}
- {label: controls, value: 'injection recovered, null refuted', dim: '1,355 m/s injected, 1,354.5 +/- 0.1 m/s found; quiet star at 1.583 d gives K + 3 sigma 0.76 m/s'}
- {label: coords, value: 'RA 73.9257° · Dec -28.5650° (HD 31560)', dim: 'HIP 108930: RA 331.0330° · Dec -69.9253°'}
viewer_data:
  export_pill: Two Gaia DR4 brown dwarf candidates refuted · HARPS + HIRES
  plot:
    mode: timeseries
    title: The stars barely move. The Gaia orbits need swings of thousands of m/s every 1.6 days
    x_label: Year
    y_label: Radial velocity minus instrument mean (m/s)
    y_ref: 0
    series:
    - label: HD 31560, HIRES (nightly)
      color: '#2563eb'
      style: points
      points:
      - [1996.7736, -5.82, 1.47]
      - [1998.7093, -4.94, 1.29]
      - [1998.9797, -3.48, 1.32]
      - [1999.1356, -1.62, 1.35]
      - [2000.0173, 2.43, 1.51]
      - [2000.1047, 5.15, 1.25]
      - [2000.9297, 1.79, 1.46]
      - [2001.8494, -1.44, 1.83]
      - [2002.7177, -0.38, 1.46]
      - [2002.8978, 3.78, 1.76]
      - [2003.706, 6.6, 1.55]
      - [2004.6451, 3.32, 1.37]
      - [2004.9158, 0.78, 1.48]
      - [2004.9951, -4.92, 1.43]
      - [2005.1505, 3.41, 1.26]
      - [2006.7887, 3.82, 1.56]
      - [2008.8556, -16.15, 11.55]
      - [2008.8584, -2.18, 13.46]
      - [2012.6616, -2.4, 1.4]
      - [2012.7681, -3.98, 1.53]
      - [2012.9946, 5.78, 1.11]
      - [2013.0987, 5.32, 0.89]
      - [2013.1015, 2.42, 0.83]
      - [2013.1041, 2.02, 0.87]
      - [2013.7129, -14.61, 1.28]
      - [2014.0489, -6.4, 1.02]
      - [2016.9812, -4.42, 1.82]
      - [2018.6793, -4.84, 1.76]
    - label: HD 31560, HARPS (nightly)
      color: '#0891b2'
      style: points
      points:
      - [2003.8228, -2.77, 0.76]
      - [2003.9895, -1.13, 0.91]
      - [2004.1262, 0.34, 0.83]
      - [2006.2177, 2.38, 0.89]
      - [2012.0469, 2.3, 0.93]
    - label: HIP 108930, HARPS (nightly)
      color: '#dc2626'
      style: points
      points:
      - [2003.8333, 16.81, 2.1]
      - [2004.7942, -0.48, 1.53]
      - [2008.6058, 1.13, 2.69]
      - [2009.5122, -4.17, 2.12]
      - [2009.7118, -2.5, 1.63]
      - [2010.4349, -3.6, 2.35]
      - [2010.5251, -0.31, 1.59]
      - [2010.5936, -16.52, 20.12]
      - [2010.6259, 8.03, 2.52]
      - [2010.6372, 0.9, 1.99]
      - [2010.6481, -8.69, 2.09]
      - [2010.6507, -0.94, 1.79]
      - [2010.6646, -2.29, 1.76]
      - [2010.6836, -1.23, 2.14]
      - [2010.7108, 1.79, 1.89]
      - [2010.7354, 2.43, 3.38]
    - label: 'HD 31560, smallest K Gaia allows (+2,379 m/s)'
      color: '#2563eb'
      style: line
      points:
      - [1996.5, 2378.6]
      - [2019.0, 2378.6]
    - label: 'HD 31560, smallest K Gaia allows (-2,379 m/s)'
      color: '#2563eb'
      style: line
      points:
      - [1996.5, -2378.6]
      - [2019.0, -2378.6]
    - label: 'HIP 108930, smallest K Gaia allows (+3,060 m/s)'
      color: '#dc2626'
      style: line
      points:
      - [1996.5, 3059.6]
      - [2019.0, 3059.6]
    - label: 'HIP 108930, smallest K Gaia allows (-3,060 m/s)'
      color: '#dc2626'
      style: line
      points:
      - [1996.5, -3059.6]
      - [2019.0, -3059.6]
reproduce:
  command: 'cd findings/code/gaia-dr4-bdasoi-00278-00101-refuted && python3 rvtest7.py rv_HIP108930_harps.csv HIP108930 1.583 0.0 0.274 6015 45443 3060 && python3 analyze.py   (needs numpy; see README.md for all runs)'
  files:
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/rvtest7.py, label: 'Keplerian fit, period scan and refutation scan (the pre-registered test)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/analyze.py, label: 'Plot points, rms and companion mass limits from the fits'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/summary.json, label: Output of analyze.py}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/results_HD31560_harps.json, label: 'Fit result, HD 31560 HARPS (registered)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/results_HIP108930_harps.json, label: 'Fit result, HIP 108930 HARPS (registered)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/results_HD31560_hires_posthoc.json, label: 'Fit result, HD 31560 HIRES (post hoc)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/results_null_control_HD59468.json, label: 'Null control: HD 59468 HARPS at P = 1.583 d'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/rv_HD31560_harps.csv, label: 'HARPS RVs, HD 31560 (Perdelwitz et al. 2024, VizieR J/A+A/683/A125)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/rv_HIP108930_harps.csv, label: 'HARPS RVs, HIP 108930 (same catalogue)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/rv_HD31560_hires.csv, label: 'HIRES RVs, HD 31560 (Teklu et al. 2025, VizieR J/A+A/702/A68)'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/rv_HD59468_harps_null_control.csv, label: 'HARPS RVs used for the null control'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/gaia_dr4_validation_criteria.csv, label: 'Gaia DR4 validation-criteria rows for both candidates'}
  - {path: findings/code/gaia-dr4-bdasoi-00278-00101-refuted/README.md, label: Archive queries and every command}
  repo: null
  data_inputs: 'HARPS: VizieR J/A+A/683/A125 table4, targets GJ2037 and HIP108930. HIRES: VizieR J/A+A/702/A68 tablea1, Simbad = HD31560. Gaia DR4: gaiadr4.nss_two_body_orbit, nss_orbital_alternative_validation_criteria_k1_a0 and nss_masses for the two source_ids.'
credit:
  observed_by: ESO HARPS (archive, many programmes); W. M. Keck Observatory HIRES; ESA Gaia
  measured_by: 'Perdelwitz et al. 2024 (HARPS SERVAL RVs, NZP corrected); Teklu et al. 2025 (HIRES RVs, NZP corrected); Gaia Collaboration (DR4 orbits, masses and candidate list)'
  found_by: 'Ajinkya Mulay, with Claude (Anthropic) running the archive search and fits'
data:
  survey: HARPS, Keck/HIRES, Gaia
  release: Perdelwitz et al. 2024 HARPS RV database; Teklu et al. 2025 HIRES RV database; Gaia DR4 (released 2026-12-02)
  usage_rules: All public catalogue data. The RV tables here are copies of the public VizieR rows used.
known_check:
  date: '2026-12-10'
  sources:
  - 'Gaia DR4 exoplanet candidate catalogue paper (Gaia Collaboration 2026, DR4-DPACP-292), full text: its HARPS comparison (Sect. 6.5.2) covers only Gaia-ASOI planet candidates. Neither star, alias or BDASOI number appears'
  - 'Gaia DR4 brown dwarf desert paper that defines Gaia-BDASOI (arXiv:2612.06171), full-text queries for both stars and their aliases: not mentioned, and no RV test of BDASOI candidates is reported. It warns that short-period solutions are the main contamination'
  - 'Gaia DR3: no NSS solution of any kind for either source (RUWE 0.95 and 1.07, non_single_star = 0), so the orbits first appeared in DR4 and earlier follow-up of DR3 candidates could not have tested them'
  - 'SIMBAD (Harvard mirror) bibliographies: HD 31560, 108 references; HIP 108930 = GJ 847 A, 34 references, latest 2025. Object type PM* for both, no companion reported. Both are on the HWO TSS25 target list'
  - 'NASA Exoplanet Archive: no planet for either host. Feng et al. 2022 (VizieR J/ApJS/262/21), 30 arcsec: no rows'
  - 'alphaXiv searches for Gaia DR4 brown dwarf candidate follow-up: only DR3-era programmes (HARPS-N, CARMENES, NIRPS) and the DR4 papers above'
  - 'Skydex main at bec1faf and open pull requests: no entry for either star or for any Gaia-BDASOI candidate'
  - 'NOT checked: ADS full text, and papers posted after 2026-12-10'
  result: 'No earlier test of either Gaia DR4 orbit was found.'
reported_to: not yet
---

## Evidence

- **A test fixed before looking.** The model, period window and pass rule were written into a dated lab log before any RV value was read. The rule calls a candidate refuted when the largest K + 3 sigma allowed within 1% of the Gaia period, at the Gaia eccentricity and at e = 0, is below the 99.85% lower bound on K predicted from the Gaia orbit for a dark companion. A luminous companion would shrink the photocentre orbit, so it would make the true K larger, not smaller.
- **Controls.** A 1,355 m/s signal at 1,139.9 d injected into the HD 59468 HARPS RVs comes back at 1,354.5 +/- 0.1 m/s. The same quiet RVs tested at P = 1.583 d allow at most 0.76 m/s and are refuted, as expected.
- **The same code confirms real companions.** In the same run, two long-period Gaia-BDASOI orbits with HARPS data, HD 42936 (P 506.6 d) and HD 203771 (P 1,139.9 d), are supported. Their fitted K values, 2,829 +/- 7 and 1,346 +/- 8 m/s, fall inside the Gaia-predicted ranges. Both companions were already published (Barnes et al. 2020; Feng et al. 2022), so they are not claimed here.
- **Independent second dataset (post hoc).** For HD 31560 the HARPS test rests on 5 nights, the minimum the rule allows. The Keck/HIRES RVs (different telescope, different pipeline), added after the HARPS verdict, give the same answer with 28 nights: K + 3 sigma at most 8.8 m/s.
- **Gaia's own RVs agree (post hoc).** Gaia DR3 RVS robust peak-to-peak amplitudes over 29 transits are 0.88 km/s (HD 31560) and 3.1 km/s (HIP 108930), against at least 4.8 and 6.1 km/s predicted.
- **Same star.** Both HARPS targets lie 0.0 arcsec from the Gaia source in the HARPS catalogue match. HD 31560 has no other Gaia source within 18 arcsec. HIP 108930 has a co-moving G = 12.7 companion 14.3 arcsec away, far outside the 1 arcsec HARPS fibre.

## Measured

| | HD 31560, HARPS | HD 31560, HIRES (post hoc) | HIP 108930, HARPS |
|---|---|---|---|
| Gaia candidate | Gaia-BDASOI-00278 | same | Gaia-BDASOI-00101 |
| Gaia P (d), e | 1.57712 +/- 0.00013, 0.23 +/- 0.33 | same | 1.58270 +/- 0.00012, 0.27 +/- 0.39 |
| Gaia inclination, significance | 96.9 deg, 5.0 | same | 133.5 deg, 4.1 |
| Predicted K, dark companion (m/s) | 9,662 (95%: 5,504 to 51,313) | same | 6,992 (95%: 6,015 to 45,443) |
| 99.85% lower bound (m/s) | 2,379 | 2,379 | 3,060 |
| RVs (nights), span | 5 (5), 8.22 yr | 33 (28), 21.91 yr | 17 (16), 6.9 yr |
| RV rms (m/s) | 2.0 | 5.63 | 6.85 |
| K at Gaia P and e (m/s) | 1.84 +/- 1.31 | 3.23 +/- 1.26 | 3.59 +/- 1.97 |
| Largest K + 3 sigma in the window (m/s) | 137.71 | 8.75 | 14.91 |
| Bound / largest allowed | 17.3 | 271.8 | 205.2 |
| Verdict | refuted | refuted | refuted |

- RVs: HARPS SERVAL velocities with the nightly zero-point correction (DRVmlcnzp); HIRES NZP-corrected velocities (RVcor). Nightly weighted bins. HARPS data are all from before the 2015 fibre upgrade; HIRES has separate offsets before and after the August 2004 detector upgrade.
- Gaia DR4 diagnostics (nss_orbital_alternative_validation_criteria_k1_a0): both are in the strict sample, with Delta BIC against no orbit of 7.4 and 8.1 (the strict cut is 5) and periodogram FAP of 0.5% and 0.1%.

## Inferred

- Companion mass allowed at the Gaia period (largest K + 3 sigma, host masses 0.758 and 0.563 Msun from Gaia DR4 nss_masses, worst-case eccentricity, Gaia inclination): below 0.041 MJup for HD 31560 (HIRES; 0.659 MJup from HARPS alone) and below 0.077 MJup for HIP 108930. The candidate list gives 46.8 and 37.8 MJup.
- So the two DR4 astrometric orbits are spurious. Both are marginal signals that only just passed the strict cuts. This fits the DR4 papers' warning that orbits shorter than about 10 d are heavily contaminated by spurious solutions, and it shows that for two specific brown dwarf candidates.

## Confidence

High, computed. The predicted minimum amplitudes exceed the largest allowed amplitudes by factors of 17 (HD 31560, HARPS), 272 (HD 31560, HIRES) and 205 (HIP 108930). The weakest single piece is the 5-night HARPS set for HD 31560, which is why the HIRES check is shown. The claim covers only an orbit near the Gaia period. It says nothing about longer-period companions.

## Left out

- Four other Gaia-BDASOI stars have HARPS data in the same catalogue. HD 42936 and HD 203771 were supported but their companions are already published. HD 14651 (8 nights within 8 days) and HIP 13685 (2 RVs) were inconclusive.
- The other 24 Gaia-BDASOI candidates with P under 10 d have no HARPS RVs in this catalogue and were not tested.

## Open questions

- What made the astrometric signals? The DR4 epoch astrometry for these two sources could show whether a few transits drive the 1.58 d peaks.
- The remaining short-period Gaia-BDASOI candidates could be tested the same way with other public RVs (HIRES, CARMENES, SOPHIE).

## Reproduce

See findings/code/gaia-dr4-bdasoi-00278-00101-refuted/README.md. Run from that folder with numpy installed:

```
python3 rvtest7.py rv_HD31560_harps.csv GJ2037 1.577 0.0 0.231 5504 51313 2379
python3 rvtest7.py rv_HIP108930_harps.csv HIP108930 1.583 0.0 0.274 6015 45443 3060
UPGRADE=2453237.5 RVCOL=RVcor python3 rvtest7.py rv_HD31560_hires.csv GJ2037-HIRES-posthoc 1.5771 0.00013 0.231 5504 51313 2379
python3 rvtest7.py rv_HD59468_harps_null_control.csv CONTROL-flat-1.583d 1.583 0.0 0.274 6015 45443 3060
python3 analyze.py
```

The short-period scans take a few minutes each, and the null control (164 nights) up to half an hour. The registered runs used P rounded to 0.001 d; the scan window is 1% of P, more than 100 times the Gaia period error.

## Corrections
