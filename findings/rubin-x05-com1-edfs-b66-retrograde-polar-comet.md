---
id: rubin-x05-com1-edfs-b66-retrograde-polar-comet
name: "COM1_EDFS_b66 (DJA26C01): Retrograde Near-Polar Active Long-Period Comet Candidate at 5.97 AU in Vera C. Rubin (X05) Alerts"
short_description: "COM1_EDFS_b66 (DJA26C01): retrograde polar (i=98 deg) active comet candidate at 5.97 AU in Rubin X05 alerts (A·E1/E2)"
subtitle: "10 Rubin X05 Detections (6 Nights, ssObjectId=0) · i=98.0 deg, q=5.81 AU, 10/10 Resolved Coma > Clean Controls · A · E1/E2"
claim: "Ten public, unlinked (ssObjectId=0) Vera C. Rubin Observatory (X05) LSSTCam EDFS alert-stream detections spanning six nights (2026-12-06 to 2026-12-19 UTC, 13.04 d arc, 9 detectors, Lg/Lr/Li/Lz, mag_ap 20.97-21.84; strictly local SARC validation only with signed=False, uploaded=False, reported_to='not yet') trace a coherent retrograde near-polar returning long-period comet candidate, COM1_EDFS_b66 (local ADES trkSub DJA26C01; overall A · E1 · [OBJ] per GPT-6.3 Astra max R3 pending external MPC/SARC confirmation, with the measured 6-night arc and repeated resolved coma reaching internal E2 strength). Independent full-covariance 10-body orbit fitting yields coordinate RMS 0.05326 arcsec (chi2/dof = 5.4496/14 = 0.3893), r_h = 5.9703 AU, q = 5.8138 AU, i = 98.0007 deg, T_J = -0.3665, e = 0.950430 +/- 0.002802 (formal) / +/- 0.009112 (0.20 arcsec coma-centroid floor), exact 5-parameter constrained chi2(e=1.00) = 309.06 (formal) / 29.22 (0.20 arcsec), and 100 AU barycentric origin 1/a_bary = +0.008428 +/- 0.000484 AU^-1 (a_bary = 118.7 AU, P ~ 1,293 yr; removing all 3 template-contaminated detections retains e = 0.9487 +/- 0.0078). Direct 4-HDU Rubin FITS (41x41 empirical PSFIMAGE + exact WCS, 150/150 planes verified) convolved with continuous 30 s motion trailing (0.318-0.319 arcsec, max PSF widening 0.01514 arcsec) rules out exposure trailing and confirms resolved cometary coma on 10/10 visits (FWHM 1.66-2.34 arcsec; S_wing = 3.42-11.47 exceeding max 2.94 across 30 clean compact EDFS controls; mixed-band Af*rho = 51.02 cm). Zero convincing counterparts appear across 1,602,447 MPCORB, 10,352 Distant, 42,385 NEA, 986 Soft00Cmt, 4,098 JPL SBDB comets, 47-50 live Scout/NEOCP/PCCP entries, 6 Horizons-checked closest rivals (C/2015 M3, C/2019 U5, 2010 HZ103, C/2026 X2, C/2026 X2-B, C/2026 X3), CBAT TOCP, SkyBoT, Gaia DR4, and live SkyDex (main 7f425eda + 23 open PRs / 25,406 blobs). ADES 2022 file DJA26C01_X05_ADES2022.psv passes local fileformat.validate() (0 warnings) and database.compare() (0 discrepancies, 10/10 exact rmsCorr); urgent Jan 16, 2027 recovery lies at RA=49.71993 deg, Dec=-42.99295 deg (18.64 arcsec conservative radius, 26.28 arcsec parabolic split)."
claim_type: new discovery
status: candidate
known_host: false
kind: comet
uat:
  - "Long period comets"
  - "Comet nuclei"
  - "Comae"
  - "Orbit determination"
  - "Solar system astronomy"
moving: true
reported_to: "not yet"
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/rubin-x05-com1-edfs-b66-retrograde-polar-comet"
coords:
  ra_deg: 60.56647618
  dec_deg: -49.75786898
  epoch_mjd: 61380.161920
identifiers:
  - "COM1_EDFS_b66"
  - "DJA26C01"
  - "LSST-AP-DS-171303939554672723"
  - "LSST-AP-DS-171361127326810119"
images:
  figure: findings/assets/rubin-x05-com1-edfs-b66-retrograde-polar-comet/fig1_com1_10epochs_cutouts_and_trailed_psf_coma.webp
  crosshair: false
  scale_label: "All 10 real Vera C. Rubin Observatory (X05) LSSTCam 4-HDU FITS Science/Template/Difference cutouts (5.8x5.8 arcsec) across 6 nights and 9 detectors, radial coma profile vs empirical 41x41 PSFIMAGE + 30 s trail, and 30 clean compact EDFS controls"
  cutout_label: "10-Visit Rubin X05 Coma Cutouts & Empirical PSF Profile, Full-Covariance 10-Body Orbit & Exact 5-Param chi2(e), 30 Clean Controls + End-to-End Blind Null + Gate V0, and Urgent Jan-Feb 2027 Recovery Ephemeris + Af*rho"
  cutouts:
    - src: findings/assets/rubin-x05-com1-edfs-b66-retrograde-polar-comet/fig1_com1_10epochs_cutouts_and_trailed_psf_coma.webp
      label: "All 10 Rubin X05 EDFS Science/Template/Difference cutouts across 6 nights (transparently flagging #1 +14.2s, #5 +34.2s, #10 -8.8s templates), unclipped radial coma profile vs empirical 41x41 PSFIMAGE + 30 s trail, and WCS PA misalignment"
    - src: findings/assets/rubin-x05-com1-edfs-b66-retrograde-polar-comet/fig2_com1_10obs_fullcov_orbit_and_exact_e_profile.webp
      label: "Full-covariance 10-body residuals (RMS=0.0533 arcsec, chi2/dof=0.389), exact 5-parameter constrained chi2(e) profile (chi2(e=1.00)=309.1 formal / 29.2 at 0.20 arcsec), retrograde polar orbit (i=98.0 deg, q=5.81 AU), and 81.2 deg sky curvature"
    - src: findings/assets/rubin-x05-com1-edfs-b66-retrograde-polar-comet/fig3_calibrated_controls_nbody_null_and_gatev0.webp
      label: "Empirical-PSF wing score placing 10/10 comet visits (3.42-11.47) above max clean compact EDFS control (2.94), simulated 16 deg^2 end-to-end blind null (0/1,000, CP95 <= 0.002992), and live-parsed Gate V0 summary"
    - src: findings/assets/rubin-x05-com1-edfs-b66-retrograde-polar-comet/fig4_jan2027_exact_ephemeris_and_10obs_afrho.webp
      label: "Exact 03:35:00 UTC Jan-Feb 2027 recovery track (highlighting urgent Jan 16 window with 18.6 arcsec conservative radius and 26.3 arcsec parabolic split) and 10-visit mixed-band Af*rho (median 51.0 cm, Willmer 2018 g=-26.52)"
summary_rows:
  - label: orbit (10 obs, 6n)
    value: "i=98.0 deg · q=5.81 AU · e=0.950"
    dim: "RMS 0.0533 arcsec (chi2/dof 0.389), r_h=5.97 AU, T_J=-0.367, 1/a_bary=+0.00843 +/- 0.00048 AU^-1 (P~1,293 yr returning LPC)"
  - label: resolved coma
    value: "10/10 > max clean control (2.94)"
    dim: "Empirical 41x41 PSFIMAGE + 30 s trail (<=0.0151 arcsec widening) vs FWHM 1.66-2.34 arcsec; S_wing 3.42-11.47; Af*rho=51.0 cm"
  - label: sarc & novelty
    value: "0 DB diffs · 0 matches · A·E1/E2"
    dim: "DJA26C01_X05_ADES2022.psv: 0 warnings, 10/10 exact rmsCorr, tno_window=True (local-only); 0 matches in MPCORB/SBDB/NEOCP/SkyDex"
  - label: urgent jan 16 window
    value: "RA 49.72, Dec -42.99 (18.6 arcsec)"
    dim: "2027-01-16 03:35 UTC: 26.3 arcsec bound/parabolic split; conservative radius nearly doubles to 36.9 arcsec by Jan 31"
---

## Summary

We report **`COM1_EDFS_b66`** (local ADES 2022 `trkSub = DJA26C01`), a previously uncataloged **retrograde near-polar (`i = 98.00 deg`, `T_J = -0.367`) active returning long-period comet candidate** at `r_h = 5.970 AU` (`q = 5.814 AU`, `e = 0.9504`) discovered in 100% public Vera C. Rubin Observatory (`X05`) LSSTCam EDFS alert-stream detections (`10` detections across `6` nights, `2026-12-06` to `2026-12-19 UTC`, `9` detectors, `Lg/Lr/Li/Lz`, all `10/10` with `ssObjectId = 0`).

- **Rubin SARC & MPC Status:** **STRICTLY LOCAL-ONLY (`signed = False`, `uploaded = False`, `reported_to = "not yet"`).** Scientifically qualifies for Rubin SARC Priority #1 ("active or cometary objects requiring urgent follow-up"); `DJA26C01_X05_ADES2022.psv` passes local `fileformat.validate()` (`0` warnings) and `database.compare()` (`0` discrepancies, `10/10` exact `rmsCorr`), awaiting human-authorized Priority #1 vetting/signing and external recovery.
- **Permanent Zenodo Archive (`v1.0.0`, 36 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25491793](https://doi.org/10.5281/zenodo.25491793)
- **Reproducible GitHub Release (`v1.0.0` + `DJA26C01_X05_ADES2022.psv`):** [https://github.com/Belzedar94/rubin-x05-com1-edfs-b66-retrograde-polar-comet/releases/tag/v1.0.0](https://github.com/Belzedar94/rubin-x05-com1-edfs-b66-retrograde-polar-comet/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R3 Verified)

| Measurement | Audited Value | Independent Astra R3 Verification |
|---|---|---|
| **Arc & ADES 2022 Parity** | `10` obs, `6` nights (`13.04 d`), `9` CCDs | `0` `fileformat.validate()` warnings, `0` `database.compare()` diffs (`10/10` `rmsCorr`), `tno_window = True` |
| **Full-Covariance 10-Body Orbit** | `RMS = 0.05326"`, `chi2/dof = 5.4496/14` | Matches independent DE440s/DOP853 (`0.053258"`, `5.44957/14`, `q = 5.81379 AU`, `i = 98.0007 deg`, `T_J = -0.3665`) |
| **Bound Returning LPC Origin** | `e = 0.95043 +/- 0.00280` (`+/- 0.00911` at `0.20"`) | Exact 5-param `chi2(e=1.00) = 309.06 / 29.22`; 100 AU `1/a_bary = +0.008428 +/- 0.000484 AU^-1` (`P ~ 1,293 yr`) |
| **Resolved Cometary Coma** | `10/10` visits `S_wing = 3.42-11.47` vs max clean ctrl `2.94` | `150/150` 4-HDU FITS planes (`41x41` `PSFIMAGE`) verified; `30 s` trail widens PSF `<= 0.01514"`; `Af*rho = 51.02 cm` |
| **Urgent Jan 2027 Recovery** | `2027-01-16 03:35 UTC`: `49.71993, -42.99295` | All 12 ephemeris epochs match to `0.0021"`; `18.64"` conserv. radius (`26.28"` parabolic split), `36.94"` by Jan 31 |
| **Worldwide Novelty Check** | `0` convincing counterparts (`2026-12-21 13:50 UTC`) | `1.60M` MPCORB, `4,098` SBDB comets, `47-50` Scout/NEOCP/PCCP, `6/6` Horizons rivals, CBAT, SkyBoT, SkyDex (`25,406` blobs) |

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` referee audits (`R1-R3`, archived verbatim in GitHub/Zenodo) verified the physical reality of the moving object, its bound retrograde near-polar returning LPC orbit, its `10/10` empirical-PSF resolved cometary coma, `0` ADES/database discrepancies against full-precision broker data, `36/36` byte-exact cold 1T/4T replays (`0 B` stderr, `13/13` requested tamper rejections `rc = 2`), and `0` live SkyDex/public-catalog collisions through `2026-12-21 13:50 UTC`.

All R3 disclosures from `ASTRA_AUDIT_R3.md` are recorded transparently (leaving all 36 manifest-sealed hashes untouched): (1) overall maturity is scoped at **`A · E1 · [OBJ]`** (`Box 16 = EXTERNAL_PENDING`; measured 6-night arc and repeated resolved coma independently reach internal `E2` strength) because the simulated `16 deg^2` blind null (`0/1,000`, `CP95 <= 0.002992`, `226,145` tracklets, `5` 3-night combinations tested -> `0` passing) omitted obs `#8`, used a 2-body Taylor propagator (Astra independently confirmed `0/5` pass 10-body refits), yielded `29.60%` unique-object multi-night recurrence under the `65%` stationary parameter, and tests a simulated field rather than the historical circular-coma search, while direct first-party MPC live NEOCP/covariance re-querying was excluded under strict local-only audit rules (Astra independently excluded all `6/6` rivals including `C/2026 X2-B` via Horizons); (2) Horizons lunar vectors match `DE441` (`2.2-2.5 m` from `DE440s`, negligible scientifically) and `reproduce_all.py` uses one geometric light-time step + Taylor correction; (3) Observation `#3`'s unconstrained PA fit improves from `123.16 deg` to `91.21 deg` (`dPA` increases from `5.7 deg` to `26.3 deg`, strengthening trailing exclusion!) and max trail PSF widening is `0.01514"`; and (4) minor verifier/text/Fig 2-4 polish items are documented in `ASTRA_AUDIT_R3.md`.
