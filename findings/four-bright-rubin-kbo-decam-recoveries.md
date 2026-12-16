---
id: four-bright-rubin-kbo-decam-recoveries
name: "2026 BP17, 2026 HS19, 2026 EE143 & 2025 MB350"
short_description: "Archival DECam images lock 6–11 year orbits for four bright 200–400 km Rubin outer Solar System worlds"
claim: "Sixteen archival DECam detections recover four bright one-opposition Rubin outer Solar System worlds (2026 BP17, 2026 HS19, 2026 EE143, and 2025 MB350; H_V 5.95–6.25, ~167–429 km) across 3–4 oppositions over 6.2–11.1 years. Gaia DR3-anchored eight-planet N-body fits yield 0.035–0.076″ DECam RMS, 15/15 cold-start holdouts ≤ 1.25σ, and 0/200 null false positives."
claim_type: precovery
status: candidate
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Scattered disk objects"
moving: true
batch_count: 4
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-16"
viewer: figure
coords:
  ra_deg: 215.819270
  dec_deg: -29.562673
  epoch_mjd: 57850.322722
identifiers:
  - "2026 BP17"
  - "K26B17P"
  - "2026 HS19"
  - "K26H19S"
  - "2026 EE143"
  - "K26EE3E"
  - "2025 MB350"
  - "K25MZ0B"
images:
  crosshair: false
  fov_arcsec: 24.0
  scale_label: "24″ × 24″ North-up East-left DECam single-epoch stamps vs. off-epoch Legacy Survey DR10"
  cutout_label: "Cycling DECam archival recoveries (Science | Off-epoch DR10 | Sci − Ref) across all four worlds"
  cutouts:
    - src: findings/assets/four-bright-rubin-kbo-decam-recoveries/cutout_2026_bp17.webp
      label: "2026 BP17 · High-i Outer Classical · 2018 i (5.2σ) & 2019 VR (25.2σ)"
    - src: findings/assets/four-bright-rubin-kbo-decam-recoveries/cutout_2026_hs19.webp
      label: "2026 HS19 · 2:1 Twotino cand · 2015 r (13.2σ) & 2017 r (18.0σ)"
    - src: findings/assets/four-bright-rubin-kbo-decam-recoveries/cutout_2026_ee143.webp
      label: "2026 EE143 · High-e SDO (Q 121 AU) · 2017 VR (18.8σ) & 2021 i (6.6σ)"
    - src: findings/assets/four-bright-rubin-kbo-decam-recoveries/cutout_2025_mb350.webp
      label: "2025 MB350 · Cold Classical · 2020 i (5.9σ) & 2021 VR (24.9σ)"
  figure: findings/assets/four-bright-rubin-kbo-decam-recoveries/diagnostic_orbit_looo.webp
  figure_caption: "Eight-planet N-body residuals (A), 15/15 cold-start LOOO holdouts ≤ 1.25σ (B), locked outer-belt to scattered-disk orbits (C), and confirmed 2025 MB350 intra-night Rubin X05 rotational brightening of −0.57 mag over 49 min (D)."
summary_rows:
  - label: objects
    value: "4 bright TNOs (167–429 km)"
    dim: "H_V 5.95–6.25 · H_MPC 5.70–6.09"
  - label: arc upgrade
    value: "3 mo → 6.2–11.1 yr (3–4 opp)"
    dim: "71 Rubin X05 + 16 archival DECam W84"
  - label: orbits
    value: "a 45.5–78.9 AU · q 34.1–40.3"
    dim: "Cold & hot classical, 2:1 cand, high-e SDO"
  - label: astrometry
    value: "DECam RMS 0.035–0.076″"
    dim: "Gaia DR3 tied (46–237 ★/CCD) · 15/15 LOOO ≤ 1.25σ"
  - label: controls
    value: "0/200 shifted-orbit nulls"
    dim: "Per object (95% UB ≤ 1.5%) · SkyBoT & PS1 clean"
reproduce:
  command: python3 -I -W error findings/code/four-bright-rubin-kbo-decam-recoveries/verify.py
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84, 2015–2022), live MPC Rubin Observatory (X05) astrometry (2025–2026), ESA Gaia DR3 TAP, canonical NERSC Legacy Survey DR10 South Tractor bricks and cutouts, Pan-STARRS1 DR2, and IMCCE SkyBoT."
  files:
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/verify.py
      label: "Pure standard-library verification script recomputing RMS, orbits, Gaia ties, LOOO, and rotational swing"
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/orbits_summary.csv
      label: "Barycentric and heliocentric elements (MJD 61000.0 TDB), fixed & empirical uncertainties, and controls"
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/decam_archival_detections.csv
      label: "All 16 Gaia DR3-anchored archival DECam (W84) detections with NOIRLab EXPNUM/CCD/MD5, PSF, and Tractor audits"
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/astrometry_all_obs.csv
      label: "All 87 observations (71 Rubin X05 + 16 DECam W84) with 8-planet N-body O − C residuals"
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/cold_start_looo.csv
      label: "All 15 true cold-start Leave-One-Opposition-Out holdouts with 80-clone N-body sky uncertainties"
    - path: findings/code/four-bright-rubin-kbo-decam-recoveries/summary.json
      label: "Cross-blanking, multiband DR10 self-coadd, ablation, and 200-trial null-control receipts"
credit:
  observed_by: "Vera C. Rubin Observatory (X05, 2025–2026) and CTIO Blanco 4 m / DECam archival observers (W84; proposals 2014B-0404, 2015A-0616, 2017A-0367, 2017A-0388, 2018A-0914, 2019A-0305, 2019A-0332, 2021A-0149, and 2021B-0332)"
  measured_by: "Public Rubin X05 astrometry as archived at MPC; Gaia DR3-registered archival DECam W84 measurements by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher, https://x.com/nnnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Rubin Observatory (X05) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC Distant.txt & get-obs, Gaia DR3, NERSC DR10 South Tractor, PS1 DR2, and IMCCE SkyBoT as of 2026-12-16"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10, Pan-STARRS1 DR2)."
reported_to: "not yet"
known_check:
  date: "2026-12-16"
  sources:
    - "Live MPC get-obs & fresh 9,581-object Distant.txt (confirmed 1-opposition 2025–2026 X05 arcs only, 0 archival W84/568 observations, and 0 unrelated known TNOs within 60″)"
    - "SkyDex findings/ on main and open/closed PRs, arXiv:2611.38833, rubin.community, and Belzedar94/rubin-fink-146-tno-recoveries (0 prior claims across 1,282 excluded designations)"
    - "Live IMCCE SkyBoT 72″ cone searches at all 16 archival epochs (0 interlopers within 30″; nearest is MBA 2006 ST454 at 36.7″ on 2026 EE143 2021-03-26)"
    - "Canonical NERSC Legacy Survey DR10 South Tractor bricks (3.5″ cone) and Pan-STARRS1 DR2 (3.5″ cone, 0 sources within 3.0″ across covered fields)"
---

## Evidence

Early Vera C. Rubin Observatory detections are rapidly uncovering bright icy worlds across the 200–400 km dwarf-planet transition, yet single-season discovery arcs lasting barely three months leave their orbits uncertain by tens of astronomical units. Without multi-year follow-up, a resonant trans-Neptunian object, a high-inclination classical body, and an eccentric scattered-disk world remain indistinguishable for years.

Searching a decade of public CTIO 4 m Dark Energy Camera (DECam, MPC code W84) single-CCD exposures recovers four bright one-opposition Rubin discoveries—2026 BP17, 2026 HS19, 2026 EE143, and 2025 MB350—across 16 archival detections spanning 2015 through 2022. Combined with 71 public Rubin (X05) measurements, these recoveries lock 3-to-4-opposition orbits over 6.2 to 11.1 years with sub-0.08″ DECam scatter.

All four objects came from an unclaimed bright subset of live MPC `Distant.txt` (5.5 < H ≤ 6.2, q < 42 AU, a < 100 AU) after excluding 1,282 previously claimed or linked TNOs across SkyDex, arXiv, and Rubin Community threads. Every archival DECam frame was re-anchored directly to Gaia DR3 using 46–237 proper-motion-propagated field stars per CCD before fitting cold-start eight-planet barycentric N-body orbits.

| Property | 2026 BP17 | 2026 HS19 | 2026 EE143 | 2025 MB350 |
| :--- | :--- | :--- | :--- | :--- |
| Dynamical class | High-i Outer Class. | 2:1 Twotino cand. | High-e SDO | Cold Classical |
| Oppositions (arc) | 3 (8.19 yr) | 4 (11.10 yr) | 4 (9.19 yr) | 4 (6.24 yr) |
| Years locked | 2018/19/26 | 2015/17/22/26 | 2017/19/21/26 | 2019/20/21/25 |
| Obs (X05 + W84) | 10 + 4 | 22 + 4 | 12 + 4 | 27 + 4 |
| Bary. a (AU) | 46.7064 ± 0.0084 | 47.8423 ± 0.0037 | 78.9063 ± 0.0219 | 45.5446 ± 0.0032 |
| Bary. q / Q (AU) | 36.988 / 56.424 | 34.121 / 61.564 | 36.687 / 121.126 | 40.295 / 50.794 |
| Bary. e / i (°) | 0.2081 / 21.928° | 0.2868 / 17.973° | 0.5351 / 16.850° | 0.1153 / 3.383° |
| Period ratio P/P_N | 1.9359 | 2.0070 | 4.2510 | 1.8641 |
| RMS_1D / W84 (″) | 0.0851 / 0.0601 | 0.0422 / 0.0480 | 0.0611 / 0.0347 | 0.1156 / 0.0759 |
| H_MPC / H_V (X05) | 5.70 / 5.95 | 5.88 / 6.13 | 5.95 / 6.14 | 6.09 / 6.25 |

Per-exposure positions, NOIRLab exposure numbers, CCD names, MD5 hashes, Gaia DR3 zero-point shifts, PSF ratios, and Tractor lookups sit in `decam_archival_detections.csv`; all 87 residuals sit in `astrometry_all_obs.csv`.

## Measured

Each archival target was centroided with a 2D Gaussian at exact mid-exposure UTC (`DATE-OBS` plus half exposure time) and tied to Gaia DR3 using unsaturated field stars (14.5 ≤ G ≤ 21.0, `ruwe` < 1.4). All 16 detections match local stellar PSFs (pkFrac/★ = 1.01–1.77), and all 13 zero-point-calibrated detections stay within 0.56 mag of phase-corrected Rubin H_V.

**2026 BP17 (K26B17P)** is anchored by a 3-night VR triplet on 2019-03-04/05/06 (390–530 s, 24.7σ/25.2σ/22.9σ, VR = 23.56–23.58 mag) plus 2018-02-05 i (90 s, 5.2σ, i = 22.51 mag). All six mutual opposite-night cross-blanking checks across the VR triplet are empty (−3.2σ to +0.9σ), extending its 85.8-day Rubin arc to 8.19 years.

**2026 HS19 (K26H19S)** spans four oppositions over 11.10 years via 2015-06-07 r (120 s, 13.2σ, radial FWHM/★ = 0.88, O − C = 0.022″), a 3.92-hr same-night pair on 2017-04-07 in z (143 s, 8.7σ) and r (90 s, 18.0σ) moving 9.9″ with mutual cross-blanking (1.9σ/1.4σ), and 2022-05-11 i (90 s, 9.3σ). An independent fifth detection on 2015-01-26 VR (150 s, 5.1σ, DR10 blank, PS1 = 0) lies 0.191″ from the 4-W84 blind ephemeris.

**2026 EE143 (K26EE3E)** locks four oppositions over 9.19 years via 2017-03-26 VR (550 s, 18.8σ), 2019-02-07 z (250 s, ap3 = 5.5σ, ap4 = 4.3σ), 2019-05-13 i (90 s, 5.6σ), and 2021-03-26 i (153 s, 6.6σ), achieving 0.0347″ DECam RMS across its 95.8-day Rubin seed arc.

**2025 MB350 (K25MZ0B)** spans four oppositions over 6.24 years via 2019-06-26 i (90 s, 4.1σ), 2020-11-25 i (90 s, 5.9σ), and a 3.38-hr same-CCD S13 VR pair on 2021-08-29 (20.5σ and 24.9σ, 8.15″ motion, 2/2 mutual cross-blanking at −0.55σ/−0.28σ). Public Rubin photometry on 2025-08-14 confirms a −0.57 mag i-band rotational brightening over 49.1 min (23.01 → 22.44 mag) alongside −0.36 mag in r-band, explaining its 0.67 mag peak-to-peak H_V range.

Three archival exposures were coadded into single bands of Legacy Survey DR10 itself (`summary.json`): 2026 HS19 2015-06-07 r appears solely in DR10 r (ap4 = +29.8σ, Tractor r = 22.46) with g/i/z blank (−0.5σ to −0.1σ) and PS1 = 0; 2026 HS19 2017-04-07 z appears solely in DR10 z (ap4 = +7.0σ, Tractor z = 22.69) with g/r/i blank (−1.2σ to 0.0σ) and PS1 = 0; and 2026 EE143 2019-05-13 i appears solely in DR10 i (ap4 = +6.3σ) with g/r/z blank (+1.0σ to +1.7σ).

## Inferred

Osculating orbits in `orbits_summary.csv` are propagated to MJD 61000.0 TDB in both barycentric and heliocentric J2000 ecliptic frames, with 400-clone uncertainties reported under both fixed 0.15″ weights and empirical reduced-χ² scaling.

Using Neptune's barycentric semi-major axis (30.069 AU), 2026 BP17 sits at P/P_N = 1.9359 with i = 21.93°, reclassifying it as a **high-inclination outer classical KBO** rather than a 2:1 Twotino. By contrast, 2026 HS19 lies directly at P/P_N = 2.0070 (a = 47.842 AU, e = 0.2868), making it a strong **2:1 Twotino candidate**; actual resonant libration is not claimed without multi-Myr integration. 2026 EE143 is an eccentric **scattered-disk object** reaching Q = 121.1 AU, and 2025 MB350 is a **cold classical KBO** (i = 3.38°, q = 40.30 AU).

Converting Rubin photometry via standard red-TNO offsets (g−V = +0.55, r−V = −0.25, i−V = −0.55, z−V = −0.75) yields H_V = 5.95–6.25. Across geometric albedos p_V = 0.20–0.04, implied diameters span 192–429 km (2026 BP17), 177–395 km (2026 HS19), 176–393 km (2026 EE143), and 167–374 km (2025 MB350); raw H_MPC (5.70–6.09) raises these bounds by ~8–12%.

## Confidence

Four independent falsification gates confirm every linkage beyond joint RMS:

| Verification Gate | 2026 BP17 | 2026 HS19 | 2026 EE143 | 2025 MB350 |
| :--- | :--- | :--- | :--- | :--- |
| 6D shift (fixed / emp) | 1.42σ / 2.32σ | 0.15σ / 0.51σ | 1.06σ / 2.32σ | 1.27σ / 1.53σ |
| Per-DOF √(χ²/6) | 0.58σ / 0.95σ | 0.06σ / 0.21σ | 0.43σ / 0.95σ | 0.52σ / 0.62σ |
| Archival LOOO → X05 | 1375″ (0.12σ) | 0.97″ (0.34σ) | 0.51″ (0.28σ) | 42.2″ (0.41σ) |
| Max LOOO z (fixed) | 0.67σ (3/3) | 0.47σ (4/4) | 0.51σ (4/4) | 1.25σ (4/4) |
| Equalized nulls | 0/200 (≤ 1.5%) | 0/200 (≤ 1.5%) | 0/200 (≤ 1.5%) | 0/200 (≤ 1.5%) |

**True cold-start LOOO (`cold_start_looo.csv`):** Dropping each opposition and refitting from scratch with 80-clone eight-planet N-body sky covariances hits 0.04″–0.72″ on all 11 archival holdouts. Purely archival DECam fits predict 2026 Rubin positions 4–5 years ahead to 0.97″ (2026 HS19) and 0.51″ (2026 EE143), with all 15/15 oppositions ≤ 1.25σ.

**Canonical NERSC DR10 Tractor & ablation:** Direct queries of canonical DR10 South Tractor bricks (3.5″ radius) find 0 unrelated static sources within 1.22″ across all 16 frames, logging four faint offset field objects within 3.0″ (1.23″–2.96″) and one at 3.36″ (2026 BP17 2019-03-05 at 2.96″, 2019-03-06 at 2.34″; 2026 EE143 2019-02-07 z at 1.23″, z = 25.48 PSF; 2025 MB350 2019-06-26 at 2.89″, i = 22.33). Dropping 2026 EE143 2019-02-07 z still locks all four oppositions (DECam RMS 0.0372″, 2026 blind LOOO 0.231″) and blindly predicts 2019-02-07 z to 0.051″.

**Nulls & interlopers:** Equalized shifted-orbit trials inside DR10 coverage yield 0/200 multi-frame false positives per target (95% upper bound ≤ 0.0149). Live IMCCE SkyBoT cones (72″) and local propagation of all 9,581 `Distant.txt` orbits return 0 interlopers within 30″.

## Left out

- **Excluded archival frames:** Any exposure with a static Tractor source within 1.2″ or marginal PSF was excluded from primary fits.
- **2026 HS19 fifth epoch:** 2015-01-26 VR (5.1σ, DR10 blank) stays blind corroboration (0.191″); adding it gives 11.46 yr, 0.0612″ W84 RMS, 0.360″ LOOO (`summary.json`).
- **Seven non-locked targets:** 2025 MD350, 2025 MO399, 2025 JD13, 2026 GY23, 2026 JJ12, 2025 LU5, and 2026 HU18 lacked clean multi-opposition locks.
- **Deferred follow-up:** Multi-Myr resonant integrations and formal MPC ADES submissions are deferred to subsequent work.

## Open questions

- **Resonant libration of 2026 HS19:** Does a 10–100 Myr eight-planet clone integration confirm 2:1 resonant libration, and which island does it occupy?
- **Rotation and binarity of 2025 MB350:** Does the −0.57 mag swing in 49 min reflect a fast elongated rotator or a cold-classical contact/wide binary?
- **Surface colors and albedos:** Multi-band optical/NIR photometry and thermal observations can narrow the factor-of-2.2 albedo-driven diameter ranges.

## Reproduce

Run the zero-dependency Python standard-library verifier from the repository root:

```bash
python3 -I -W error findings/code/four-bright-rubin-kbo-decam-recoveries/verify.py
```

The script ingests `orbits_summary.csv`, `decam_archival_detections.csv`, `astrometry_all_obs.csv`, `cold_start_looo.csv`, and `summary.json` to recompute every RMS, reduced χ², Keplerian identity, period ratio, diameter range, Gaia DR3 tie sign check, 15/15 LOOO ratio, 2025 MB350 rotational swing, and 0/200 binomial bound directly from the bundled tables. Raw DECam CCDs are retrievable from NOIRLab using `expnum`, `ccd`, and `md5sum` in `decam_archival_detections.csv`.

## Corrections

None.
