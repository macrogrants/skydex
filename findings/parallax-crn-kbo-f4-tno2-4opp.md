---
id: parallax-crn-kbo-f4-tno2-4opp
name: "F4-TNO-2: Uncatalogued 4-Opp Cold Classical"
short_description: "Blind machine-learning search finds an uncatalogued 7.1-year cold classical Kuiper belt object"
claim: "A blind Parallax-CRN search of archival DECam images discovers F4-TNO-2, an uncatalogued cold classical Kuiper belt object locked across four oppositions (2014–2021, 7.11 yr; a = 44.247 AU, e = 0.1164, i = 2.451°, ~86–193 km). Twenty-five Gaia DR3-anchored observations yield 0.1078″ RMS, 4/4 cold-start holdouts ≤ 0.70″ (≤ 1.99σ), and 0 catalog matches."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Classical Kuiper belt objects"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-16"
viewer: figure
coords:
  ra_deg: 226.825248
  dec_deg: -16.950878
  epoch_mjd: 59374.174163
identifiers:
  - "F4-TNO-2"
images:
  crosshair: false
  fov_arcsec: 16.0
  scale_label: "16″ × 16″ North-up East-left DECam VR single-epoch and stack stamps across all four oppositions (2014–2021)"
  cutout_label: "Cycling North-up East-left DECam proofs across 2014 (N13), 2015 (S12→S21), 2018 (N8), and 2021 (N16)"
  cutouts:
    - src: findings/assets/parallax-crn-kbo-f4-tno2-4opp/cutout_2021_n16.webp
      label: "2021-06-09 UTC · N16 (2020B-0300) · +12.9σ vs. −2.9σ blank 3.67 h earlier"
    - src: findings/assets/parallax-crn-kbo-f4-tno2-4opp/cutout_2018_n8.webp
      label: "2018-05-12 UTC · N8 (2018A-0393) · 38-min intra-night dipole (−3.19″/hr RA)"
    - src: findings/assets/parallax-crn-kbo-f4-tno2-4opp/cutout_2015_s12_s21.webp
      label: "2015 Apr–Jun UTC · S12→S21 (2015A-0610) · Blind Parallax-CRN discovery (17.4σ)"
    - src: findings/assets/parallax-crn-kbo-f4-tno2-4opp/cutout_2014_n13.webp
      label: "2014-04-30 UTC · N13 (2014A-0283) · 14.8σ vs. blank sky 4 days later"
  figure: findings/assets/parallax-crn-kbo-f4-tno2-4opp/diagnostic_4opp_orbit.webp
  figure_caption: "All 27 true O − C residuals including 2 disclosed quarantined frames (A), 4/4 cold-start 80-clone N-body LOOO holdouts ≤ 0.70″ (B), cold classical belt context (C), and 7.11-year phase-corrected H_VR stability (D)."
summary_rows:
  - label: object
    value: "Uncatalogued cold KBO"
    dim: "H_VR 7.68 ± 0.11 · ~86–193 km (p_V 0.20–0.04)"
  - label: arc & epochs
    value: "7.11 yr · 4 oppositions"
    dim: "25 clean DECam W84 epochs (2014, 2015, 2018, 2021)"
  - label: orbit (bary)
    value: "a 44.247 AU · q 39.099 AU"
    dim: "e 0.1164 · i 2.451° · P 294.3 yr (MJD 61000)"
  - label: astrometry
    value: "0.1078″ RMS (0.1364″ all)"
    dim: "2D-quad Gaia DR3 WCS · 4/4 LOOO 0.18″–0.70″"
  - label: confirmation
    value: "2021 blind 0.65″ (+12.9σ)"
    dim: "−2.9σ blank 3.67 h earlier · 0 catalog hits"
reproduce:
  command: python3 -I -W error findings/code/parallax-crn-kbo-f4-tno2-4opp/verify.py
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84; 2014A-0283, 2015A-0610, 2018A-0393, 2020B-0300), ESA Gaia DR3/DR4 TAP, canonical NERSC Legacy Survey DR10 South Tractor bricks, Pan-STARRS1 DR2, AllWISE/CatWISE, live MPC Distant.txt/Unusual.txt/ITF, and IMCCE SkyBoT."
  files:
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/verify.py
      label: "Zero-dependency standard-library verifier checking RMS, orbits, LOOO, H_VR, UTC times, and credit parity"
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/f4_tno2_all27_epochs.csv
      label: "All 27 Gaia DR3-anchored DECam W84 observations with exact UTC times, EXPNUM/PROPID/MD5, and 5-dp O − C"
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/f4_tno2_4opp_orbits.csv
      label: "Barycentric (MU_SSB) and heliocentric (MU_SUN) MJD 61000.0 TDB elements for clean-25 and all-27 modes"
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/f4_tno2_4opp_looo.csv
      label: "All 4 cold-start 80-clone eight-planet N-body LOOO holdouts under per-epoch and uniform 0.15″ weights"
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/f4_tno2_4opp_clean25.psv
      label: "Schema-formatted MPC ADES 2022 PSV for all 25 clean W84 epochs with original FITS observer attribution"
    - path: findings/code/parallax-crn-kbo-f4-tno2-4opp/f4_tno2_4opp_summary.json
      label: "Full photometry, 2018 motion, 2021 3.67-hr cross-blanking, DR10 Tractor, and 400-clone covariance telemetry"
credit:
  observed_by: "CTIO Blanco 4 m / DECam archival observers (W84): D. Trilling, J. Rajagopal, L. Allen, T. Axelrod, and D. James (2014A-0283); C. Fuentes (2015A-0610); and S. Sheppard (2018A-0393, 2020B-0300)"
  measured_by: "Nikhil Vinay Sharma (Gaia DR3 2D-quadratic proper-motion WCS astrometry and photometry from public NOIRLab DECam InstCal FITS)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher, https://x.com/nnnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + Gaia DR3/DR4 + Legacy Survey DR10 South + Pan-STARRS1 DR2"
  release: "Public NOIRLab DECam InstCal archive, live MPC Distant.txt/Unusual.txt/ITF, Gaia DR3/DR4, NERSC DR10 South Tractor, PS1 DR2, AllWISE/CatWISE, and IMCCE SkyBoT as of 2026-12-16"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, ESA Gaia, Legacy Survey DR10, Pan-STARRS1 DR2, IRSA WISE)."
reported_to: "not yet"
known_check:
  date: "2026-12-16"
  sources:
    - "Live MPC Distant.txt (9,581 objects) + Unusual.txt (9,585 unique a ≥ 5 AU orbits) propagated via eight-planet N-body across all 4 oppositions: 0 matches within 283″ (nearest is 2026 ED146 at 283.8″ in 2014)"
    - "Live MPC Isolated Tracklet File (itf.txt.gz) and IMCCE SkyBoT 180″ cones at all 4 oppositions (2014, 2015, 2018, 2021): 0 TNO/KBO/Centaur matches; a 2015-06-21 single-epoch 4.7″ proximity was unrelated main-belt asteroid 2012 UW46 (3.25 AU, −13.1″/hr)"
    - "Published OSSOS, DES, DEEP, and GCT TNO catalogs, SIMBAD, Gaia DR3/DR4, AllWISE/CatWISE, Rubin Community latest threads, and SkyDex findings/ + PRs as of 2026-12-16: 0 prior claims or stationary hosts"
    - "Canonical NERSC Legacy Survey DR10 South Tractor bricks across all 27 epochs: 0/22 sources within 3.0″ across 2014, 2015 Jun, 2018, and 2021; 2015 Apr template-subtracted background neighbors disclosed below"
---

## Evidence

Cold classical Kuiper belt objects circling the Sun near 42–45 AU with inclinations under a few degrees are dynamical fossils of the outer protoplanetary disk. Faint ~24-magnitude worlds are easy to miss in single exposures, so deep shift-and-stack searches must track curved reflex-parallax motion across weeks and multiple detector chips without mistaking stationary noise for real orbits.

Running our blind Parallax-CRN machine-learning pipeline (Zenodo [10.5281/zenodo.25301587](https://doi.org/10.5281/zenodo.25301587), Concept [10.5281/zenodo.25301586](https://doi.org/10.5281/zenodo.25301586)) on public 2015 Dark Energy Camera (DECam, W84) VR exposures discovered F4-TNO-2, an uncatalogued ~86–193 km cold classical Kuiper belt object. Line-of-variation archival recoveries in 2014 and 2018 plus a blind +3.08-year 2021 confirmation lock a 7.110-year, four-opposition orbit with 0.1078″ astrometric RMS and zero catalog matches.

The initial blind detection crossed CCDs S12 and S21 over 59.76 days in 2015A-0610 (17.42σ Huber stack, 15.69σ leave-one-epoch-out, 13.73σ leave-one-night-out), scoring a Parallax-CRN log-odds of 4.60 against a 0.20 negative-null ceiling on the same 23-CCD block. Extending its eight-planet N-body line of variation recovered seven clean 2014A-0283 detections on N13, six 2018A-0393 detections on N8, and a blind 2020B-0300 confirmation on N16 (2021-06-09 UTC) just 0.654″ from the three-opposition prediction.

| Opposition | UTC Dates | Proposal / CCD | Clean Epochs | Clean RMS_1D (″) |
| :--- | :--- | :--- | :--- | :--- |
| 2014 | 2014-04-30 to 2014-05-04 | 2014A-0283 / N13 | 7 (1 quar.) | 0.0572 |
| 2015 | 2015-04-25 to 2015-06-24 | 2015A-0610 / S12, S21 | 11 (1 quar.) | 0.1440 |
| 2018 | 2018-05-12 | 2018A-0393 / N8 | 6 | 0.0804 |
| 2021 | 2021-06-09 | 2020B-0300 / N16 | 1 (+480 s ref) | 0.0189 |
| Joint 4-opp | 2014-04-30 to 2021-06-09 | 4 DECam proposals | 25 (27 all) | 0.1078 (0.1364 all) |

Full per-epoch UTC timestamps, exposure numbers, MD5 hashes, Gaia DR3 WCS fits, PSF ratios, and 5-decimal-place true O − C residuals sit in `f4_tno2_all27_epochs.csv`; ready-to-inspect MPC ADES 2022 astrometry sits in `f4_tno2_4opp_clean25.psv`.

## Measured

Every mid-exposure timestamp was computed directly from raw FITS `DATE-OBS` plus half `EXPTIME` in UTC (correcting Chilean evening calendar dates). All 2014, 2018, and 2021 CCDs were re-registered directly to proper-motion-propagated Gaia DR3 field stars (113–177 unsaturated stars per frame) using a 2D-quadratic distortion model (0.019″–0.038″ WCS RMS), while 2015 mosaic detections used Gaia DR3 polynomial astrometry.

**2014 (2014A-0283, N13):** Seven clean 300 s VR exposures across three nights (9.2σ–14.8σ; 21.4σ stack, 19.8σ LOEO, 15.1σ LONO vs. 3.2σ negative null) match stellar PSFs (FWHM/★ = 0.97, pkFrac/★ = 1.16) and move 4.9′ over four nights.

**2015 (2015A-0610, S12 → S21):** Eleven clean 300 s VR exposures across five nights (59.76 d arc; 12.7σ April stack, 11.9σ June stack; FWHM/★ = 1.06, pkFrac/★ = 1.15) form the blind Parallax-CRN discovery track.

**2018 (2018A-0393, N8):** Six 160–165 s VR exposures (14.7σ stack, 12.5σ LOEO vs. 4.4σ negative null; FWHM/★ = 1.10, pkFrac/★ = 1.17) directly resolve 38-minute intra-night motion of −2.02″ RA (−3.19″/hr) and +0.43″ Dec (+0.69″/hr).

**2021 (2020B-0300, N16):** A 330 s VR exposure at 2021-06-09T04:10:47.66Z yields a +12.87σ stellar source (FWHM/★ = 0.95, pkFrac/★ = 0.91) 0.654″ from the blind three-opposition ephemeris; a deeper 480 s N16 frame taken 3.67 hours earlier (9.30″ away) measures −2.89σ at the exact detection site, giving a +11.82σ clean difference image.

Two degraded frames are cleanly quarantined from the primary 25-epoch orbit while remaining in the all-27-epoch solution for full transparency: 2014-05-01T03:37:01.60Z (EXP 308409, 1.4 mag clouds, 2.05σ, 0.48″ offset) and 2015-06-20T23:27:37.03Z (EXP 452527, S21 frame-wide −0.35″ to −0.46″ Dec WCS outlier, 0.48″ offset). Both weighting schemes and both epoch sets yield nearly identical orbits:

| Orbit Solution (MJD 61000.0 TDB) | N | RMS_1D (″) | χ² / dof | Bary. a (AU) |
| :--- | :--- | :--- | :--- | :--- |
| Clean 25, per-epoch wt (primary) | 25 | 0.1078 | 63.51 / 44 (1.44) | 44.24735 ± 0.00294 |
| Clean 25, uniform 0.15″ wt | 25 | 0.1054 | 24.68 / 44 (0.56) | 44.24648 ± 0.00257 |
| All 27, per-epoch wt | 27 | 0.1364 | 85.57 / 48 (1.78) | 44.24951 ± 0.00303 |
| All 27, uniform 0.15″ wt | 27 | 0.1301 | 40.63 / 48 (0.85) | 44.24727 ± 0.00296 |

## Inferred

Propagating the eight-planet DOP853 N-body state vector to MJD 61000.0 TDB yields both Solar-System-barycentric (using MU_SSB) and heliocentric (using MU_SUN) J2000 ecliptic osculating elements in `f4_tno2_4opp_orbits.csv`, with 400-clone uncertainties reported under both fixed and empirical reduced-χ² scaling.

**Barycentric orbit (primary clean 25):** a = 44.24735 ± 0.00294 AU (0.00244 AU fixed), e = 0.11636 ± 0.00005, q = 39.09862 ± 0.00224 AU, Q = 49.396 AU, i = 2.4511 ± 0.0001°, Ω = 62.9805°, ω = 82.3347°, M = 76.7520° (P = 294.33 yr, P/P_N = 1.7851).

**Heliocentric orbit (MJD 61000.0 TDB):** a = 44.10068 AU, e = 0.11779, q = 38.90597 AU, Q = 49.295 AU, i = 2.4542°, Ω = 62.9671°, ω = 80.6430°, M = 78.2647°.

With i = 2.451°, a = 44.247 AU, and q = 39.099 AU, F4-TNO-2 lies squarely in the low-inclination cold classical Kuiper belt core, well clear of Neptune's 3:2 (39.45 AU) and 2:1 (47.73 AU) mean-motion resonances and near the outer edge of the 7:4 zone (43.79 AU). Its modest eccentricity (e = 0.1164) sits slightly above the circular kernel (e ≤ 0.08), making long-term dynamical integration valuable to test mild resonant or secular excitation.

Because the 2014 DECam InstCal header `MAGZERO` values were corrupted by ~0.5–1.0 mag, we calibrated 2014, 2018, and 2021 photometry directly against unsaturated Gaia DR3 field stars alongside clean InstCal zero points in 2015, 2018, and 2021. Applying exact 3D Earth–Sun phase angles (α = 0.03° in 2014, 1.02° in 2015, 0.13° in 2018, 0.66° in 2021) with the IAU H–G phase curve (G = 0.15) gives remarkable seven-year photometric stability: Gaia-tied VR_gaia = 23.93, 23.89, and 23.97 (H_VR_gaia = 7.58 ± 0.06), and canonical InstCal-calibrated H_VR = 7.68 ± 0.11 (2015: 7.68, 2018: 7.86, 2021: 7.58). Across geometric albedos p_V = 0.20–0.04, the implied diameter is 86–193 km.

## Confidence

Four independent falsification tests lock F4-TNO-2 far beyond joint astrometric RMS:

**Exact cold-start eight-planet N-body LOOO (`f4_tno2_4opp_looo.csv`):** Holding out each opposition with zero warm start (`init_state = None`) and propagating 80 eight-planet covariance clones blindly predicts all four oppositions to 0.18″–0.70″ (≤ 1.99σ empirical per-epoch; ≤ 1.60σ fixed uniform 0.15″).

**Same-night and multi-night motion:** The object exhibits verified motion across four nights in 2014, two CCDs and 59.76 days in 2015, 38 minutes in 2018 (−2.02″ dipole), and 3.67 hours in 2021 (+12.9σ vs. −2.9σ blank sky).

**Canonical NERSC DR10 South Tractor audit:** Direct queries of DR10 South Tractor bricks find 0/22 static sources within 3.0″ across 2014, 2015 June, 2018, and 2021 (nearest is 3.19″ in 2014 and 3.40″ in 2021). In 2015 April (brick 2198m145), temporal-buffer template subtraction cleanly removed two faint background sources: a r = 23.56 REX galaxy (`objid` 3801) 1.09″ from epoch 0 (3.78″ away 50 min later) and a r = 23.84 PSF (`objid` 3180) 1.27″/1.74″ from epochs 3–4.

**Exhaustive live anti-scoop clearance:** Propagating all 9,585 unique MPC `Distant.txt` + `Unusual.txt` orbits, querying live IMCCE SkyBoT, MPC ITF, OSSOS, DES, DEEP, GCT, SIMBAD, Gaia DR3/DR4, PS1 DR2, AllWISE/CatWISE, Rubin Community, and SkyDex yields zero known TNO matches or static hosts.

| Held-Out Opp (N) | Blind Offset (per-ep / 0.15″) | 1σ (tot emp / eph fix) | Holdout z (emp / fix) |
| :--- | :--- | :--- | :--- |
| 2014 (7) | 0.183″ / 0.211″ | 0.128″ / 0.132″ | 1.43σ / 1.60σ |
| 2015 (11) | 0.665″ / 0.645″ | 0.510″ / 1.187″ | 1.31σ / 0.54σ |
| 2018 (6) | 0.238″ / 0.256″ | 0.161″ / 0.180″ | 1.48σ / 1.43σ |
| 2021 (1) | 0.654″ / 0.703″ | 0.328″ / 0.444″ | 1.99σ / 1.58σ |

## Left out

- **Two quarantined frames:** Excluded from the primary fit for clouds (2014 EXP 308409) and S21 WCS offset (2015 EXP 452527); retained in all-27 solution.
- **Single-opposition candidate F4-TNO-1:** Second 2015 Parallax-CRN cold classical candidate (59.76 d, 17.1σ) hit a 2014 chip gap; awaits 2020B-0300 confirmation.
- **MPC archival submission:** Packaged in `f4_tno2_4opp_clean25.psv` (ADES 2022); formal MPC submission awaits archival-submitter onboarding.

## Open questions

- **Resonant stability:** Does a 10 Myr eight-planet integration show F4-TNO-2 librating near Neptune's 7:4 resonance or circulating in the classical belt?
- **Colors and binarity:** Optical/NIR colors and high-resolution imaging can test for ultra-red cold-classical reflectance or a wide binary companion.
- **2026–2027 recovery:** Sub-arcsecond ephemeris uncertainty over the 7.11-year baseline enables direct recovery in Rubin LSST or archival DECam fields.

## Reproduce

Run the zero-dependency Python standard-library verifier from the repository root:

```bash
python3 -I -W error findings/code/parallax-crn-kbo-f4-tno2-4opp/verify.py
```

The verifier reads `f4_tno2_all27_epochs.csv`, `f4_tno2_4opp_orbits.csv`, `f4_tno2_4opp_looo.csv`, `f4_tno2_4opp_clean25.psv`, and `f4_tno2_4opp_summary.json` to recompute clean-25 and all-27 RMS_1D/2D, weighted χ², Keplerian identities, P/P_N, 4/4 LOOO holdout ratios, 7.11-year arc span, IAU H–G phase-corrected H_VR and diameters, true UTC timestamp parity, ADES 2022 row counts, and exact DECam proposal-ID credit parity. Raw DECam CCDs are retrievable from NOIRLab Astro Data Archive using `expnum`, `ccd`, and `md5sum` in `f4_tno2_all27_epochs.csv`.

## Corrections

None.
