---
id: two-rubin-outer-classical-kbo-decam-recoveries
name: "2026 ES128 and 2023 FV47"
short_description: "Archival DECam images lock 9.1-year orbits for two outer classical Kuiper belt objects"
claim: "Seven archival DECam detections lock 9.1-year orbits for two high-perihelion outer classical Kuiper belt objects (2026 ES128 and 2023 FV47; q = 43.34 and 42.64 AU, ~106–252 km). Gaia DR3-anchored eight-planet N-body fits yield 0.053–0.078″ DECam RMS, 6/6 cold-start holdouts ≤ 1.585σ, and 0/200 null false positives."
claim_type: precovery
status: candidate
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Classical Kuiper belt objects"
moving: true
batch_count: 2
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-16"
viewer: figure
coords:
  ra_deg: 198.740691
  dec_deg: -6.535546
  epoch_mjd: 58578.132969
identifiers:
  - "2026 ES128"
  - "K26EC8S"
  - "2023 FV47"
  - "K23F47V"
images:
  crosshair: false
  fov_arcsec: 24.0
  scale_label: "24″ × 24″ North-up East-left DECam single-epoch stamps vs. off-epoch Legacy Survey DR10"
  cutout_label: "Cycling DECam archival recoveries (Science | Off-epoch DR10 | Sci − Ref) for both outer classical KBOs"
  cutouts:
    - src: findings/assets/two-rubin-outer-classical-kbo-decam-recoveries/cutout_2026_es128.webp
      label: "2026 ES128 · Outer Classical (q 43.34 AU) · 2017 g pair & 2018 r"
    - src: findings/assets/two-rubin-outer-classical-kbo-decam-recoveries/cutout_2023_fv47.webp
      label: "2023 FV47 · Cold Outer Classical (q 42.64 AU) · 2017 VR & 2019 VR (13.5σ)"
  figure: findings/assets/two-rubin-outer-classical-kbo-decam-recoveries/diagnostic_orbit_looo.webp
  figure_caption: "All 108 eight-planet N-body residuals including the 0.72″ W93 outlier (A), 6/6 exact N-body cold-start LOOO holdouts ≤ 1.585σ (B), high-q outer classical belt orbits (C), and blind X05+W84 predictions onto 2023 KMTNet W93 (D)."
summary_rows:
  - label: objects
    value: "2 outer classical KBOs"
    dim: "H_V 7.11–7.23 · ~106–252 km (p_V 0.20–0.04)"
  - label: arc upgrade
    value: "9.14 yr & 9.13 yr (3–4 opp)"
    dim: "95 X05 + 6 W93 + 7 archival DECam W84"
  - label: orbits
    value: "a 44.9–45.9 AU · q 42.6–43.3"
    dim: "Low-e (0.051–0.056), i 2.76° & 7.87°"
  - label: astrometry
    value: "DECam RMS 0.053″ & 0.078″"
    dim: "Gaia DR3 tied (45–96 ★/CCD) · 6/6 LOOO ≤ 1.585σ"
  - label: controls
    value: "0/200 shifted-orbit nulls"
    dim: "Per object (95% UB ≤ 1.5%) · SkyBoT & PS1 clean"
reproduce:
  command: python3 -I -W error findings/code/two-rubin-outer-classical-kbo-decam-recoveries/verify.py
  repo: null
  data_inputs: "Public NOIRLab DECam InstCal single-CCD FITS (W84, 2017–2019), live MPC Rubin (X05) and KMTNet (W93) astrometry (2023–2026), ESA Gaia DR3 TAP, canonical NERSC Legacy Survey DR10 South Tractor bricks and cutouts, Pan-STARRS1 DR2, and IMCCE SkyBoT."
  files:
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/verify.py
      label: "Pure standard-library verifier recomputing weighted RMS, orbits, Gaia ties, LOOO, and W93 blind residuals"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/orbits_summary.csv
      label: "Barycentric and heliocentric elements (MJD 61000.0 TDB), fixed and empirical uncertainties, and controls"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/decam_archival_detections.csv
      label: "All 7 Gaia DR3-anchored archival DECam (W84) detections with EXPNUM/CCD/PROPID/MD5, PSF, and Tractor audits"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/astrometry_all_obs.csv
      label: "All 108 observations (95 X05 + 6 W93 + 7 W84) with true O − C eight-planet N-body residuals"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/cold_start_looo.csv
      label: "All 6 cold-start Leave-One-Opposition-Out holdouts with 80-clone eight-planet N-body sky uncertainties"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/fv47_w93_blind_residuals.csv
      label: "Blind X05+W84 vs. weighted and unweighted true O − C residuals for all 6 2023 KMTNet (W93) observations"
    - path: findings/code/two-rubin-outer-classical-kbo-decam-recoveries/summary.json
      label: "Mutual cross-blanking, drop-frame ablation, tight-core pull, Mode 1–3 comparisons, and 200-trial nulls"
credit:
  observed_by: "Vera C. Rubin Observatory (X05, 2026), KMTNet-CTIO (W93, 2023), and CTIO Blanco 4 m / DECam archival observers (W84; proposals 2014B-0404, 2017A-0367, and 2019A-0332)"
  measured_by: "Public Rubin X05 and KMTNet W93 astrometry as archived at MPC; Gaia DR3-registered archival DECam W84 measurements by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher, https://x.com/nnnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + MPC Rubin Observatory (X05) + KMTNet (W93) + Gaia DR3 + Legacy Survey DR10"
  release: "Public NOIRLab DECam InstCal archive, live MPC Distant.txt & get-obs, Gaia DR3, NERSC DR10 South Tractor, PS1 DR2, and IMCCE SkyBoT as of 2026-12-16"
  usage_rules: "100% public archival data (NOIRLab DECam, MPC, Gaia DR3, Legacy Survey DR10, Pan-STARRS1 DR2)."
reported_to: "not yet"
known_check:
  date: "2026-12-16"
  sources:
    - "Live MPC get-obs & fresh 9,581-object Distant.txt (2026 ES128: 28 X05 obs in 2026 only; 2023 FV47: 6 W93 + 67 X05 obs in 2023/2026; 0 archival W84 observations and 0 known TNOs within 180″)"
    - "SkyDex findings/ on main and open/closed PRs, arXiv:2611.38833, rubin.community, and Belzedar94/rubin-fink-146-tno-recoveries (0 prior claims across 1,282 excluded designations)"
    - "Live IMCCE SkyBoT 60″ cone searches at all 7 archival epochs (0 interlopers within 44″; nearest is MBA 2000 DS67 at 44.53″ on 2023 FV47 2019-04-05)"
    - "Canonical NERSC Legacy Survey DR10 South Tractor bricks (3.5″ cone) and Pan-STARRS1 DR2 (3.5″ cone, 0 nDet ≥ 2 sources within 3.0″ across all 7 primary frames)"
---

## Evidence

Outer classical Kuiper belt objects orbiting beyond 42 AU on nearly circular paths preserve the fossil architecture of the outer protoplanetary disk before giant-planet migration. Yet short Rubin Observatory discovery arcs leave perihelion distance and eccentricity poorly constrained, making it hard to separate quiescent cold classical bodies from hotter or mildly scattered neighbors without multi-year baselines.

Searching a decade of public CTIO 4 m Dark Energy Camera (DECam, W84) single-CCD exposures locks 9.1-year orbits for two unclaimed high-perihelion worlds: 2026 ES128 (42.9-day Rubin X05 arc upgraded to 3 oppositions, 9.144 years) and 2023 FV47 (KMTNet W93 plus Rubin X05 arc upgraded to 4 oppositions, 9.130 years). Seven Gaia DR3-anchored archival detections combine with 101 public MPC observations for 0.053″ and 0.078″ DECam RMS.

Both objects were drawn from an unclaimed high-perihelion subset of live MPC `Distant.txt` (q ≥ 42 AU, H ≤ 7.0) after excluding 1,282 previously claimed or linked TNOs across SkyDex, arXiv, and Rubin Community threads. Every archival DECam CCD was re-registered directly to proper-motion-propagated Gaia DR3 field stars (45–96 stars per CCD) prior to cold-start eight-planet barycentric N-body orbit fitting, reporting true O − C (observed minus computed) residuals throughout.

| Property | 2026 ES128 (K26EC8S) | 2023 FV47 (K23F47V) |
| :--- | :--- | :--- |
| Dynamical class | Outer Classical KBO | Cold Outer Classical KBO |
| Oppositions (arc) | 3 (9.144 yr) | 4 (9.130 yr) |
| Years locked | 2017, 2018, 2026 | 2017, 2019, 2023, 2026 |
| Obs (X05 / W93 / W84) | 28 / 0 / 3 (31 total) | 67 / 6 / 4 (77 total) |
| Bary. a (AU, MJD 61000) | 45.9024 ± 0.0125 | 44.9450 ± 0.0020 |
| Bary. q / Q (AU) | 43.342 / 48.463 | 42.639 / 47.251 |
| Bary. e / i (°) | 0.0558 / 7.873° | 0.0513 / 2.761° |
| Period ratio P/P_N | 1.8861 | 1.8274 |
| RMS_1D / W84 RMS (″) | 0.0457 / 0.0529 | 0.1067 / 0.0784 |
| H_MPC / H_V (X05) | 6.89 / 7.11 | 6.97 / 7.23 |

Per-exposure positions, NOIRLab exposure numbers, CCD names, proposal IDs, MD5 hashes, Gaia DR3 shifts, PSF ratios, and NERSC Tractor lookups sit in `decam_archival_detections.csv`; all 108 true O − C residuals sit in `astrometry_all_obs.csv`.

## Measured

Each archival detection was centroided with a 2D Gaussian at exact mid-exposure UTC (`DATE-OBS` plus half exposure time) and tied to Gaia DR3 using unsaturated field stars (14.5 ≤ G ≤ 21.0, `ruwe` < 1.4). All seven primary detections match local stellar PSFs (FWHM/★ = 0.86–1.34, pkFrac/★ = 1.07–1.55) and agree cleanly with phase-corrected Rubin H_V photometry.

**2026 ES128 (K26EC8S)** is locked across three oppositions by three primary DECam detections (uniform 0.15″ weighting; overall RMS_1D = 0.0457″, X05 = 0.0448″, W84 = 0.0529″): a 24.25-hr g-band pair on 2017-03-02 (S20, 116 s, 7.6σ, |O − C| = 0.089″) and 2017-03-03 (N31, 114 s, 5.7σ, |O − C| = 0.087″) moving 66.42″ across two CCDs with mutual opposite-night cross-blanking (ap4 = +0.48σ and +0.15σ), plus 2018-05-15 r (S24, 175 s, 6.2σ, |O − C| = 0.036″). A 23.61-hr later exposure on 2018-05-16 (S24, g 76 s) shows 34.71″ motion with mutual cross-blanking (ap4 = −0.67σ and −0.78σ; +3.10σ forced flux at the blind ephemeris) and is kept out of the primary fit.

**2023 FV47 (K23F47V)** is locked across four oppositions by four primary VR-band DECam detections: an 88-min same-night triplet on 2017-03-26 (CCD S2, 190 s each; 7.5σ, 6.7σ, and 7.8σ; |O − C| = 0.057″–0.142″) verified blank in all 18/18 checks against six 2017-03-24/25 S2 frames (ap4 = −2.78σ to +0.93σ), plus a high-signal 2019-04-05 VR detection (N22, 340 s, 13.5σ, |O − C| = 0.135″ weighted and 0.013″ on X05+W84 alone).

Because the six 2023 KMTNet (W93) discovery frames have 0.40″/px sampling and W93_RMS = 0.2708″, our primary 4-opposition fit uses realistic observatory weights (0.40″ for W93, 0.15″ for X05 and W84), yielding RMS_1D = 0.1067″ and W84 = X05 = 0.0784″. Fitting X05 + W84 alone (71 observations, zero W93) achieves RMS_1D = 0.0775″ and W84 = 0.0592″, blindly predicting 5/6 KMTNet observations within 0.17″–0.53″ (all-6 median 0.360″, 5-clean median 0.347″, below 1 KMTNet pixel) while isolating a single-frame +0.905″ RA outlier at MJD 60027.19918 (+0.717″ weighted, +0.619″ unweighted in true O − C; full comparison in `fv47_w93_blind_residuals.csv`).

| 2023 FV47 Fit Mode | RMS_1D (″) | W84 RMS (″) | 6D Shift (fix) | Max LOOO z (fix) |
| :--- | :--- | :--- | :--- | :--- |
| Mode 2 weighted (primary) | 0.1067 | 0.0784 | 1.55σ | 1.585σ (4/4) |
| Mode 1 unweighted (0.15″) | 0.1037 | 0.1178 | 3.25σ | 2.59σ (4/4) |
| Mode 3 X05 + W84 only | 0.0775 | 0.0592 | 0.45σ | 0.30σ (3/3) |

## Inferred

Osculating elements in `orbits_summary.csv` are propagated to MJD 61000.0 TDB in both barycentric and heliocentric J2000 ecliptic frames, with 400-clone uncertainties reported under both fixed observatory weights and empirical reduced-χ² scaling.

Both worlds occupy the high-perihelion outer classical belt well clear of Neptune's 2:1 mean-motion resonance (a_N = 30.069 AU, P/P_N = 1.8861 for 2026 ES128 and 1.8274 for 2023 FV47). With i = 2.761°, e = 0.0513, and q = 42.639 AU, 2023 FV47 is a textbook **cold outer classical KBO** near the cold-belt kernel; 2026 ES128 sits slightly farther out (a = 45.902 AU, q = 43.342 AU, e = 0.0558) at moderate inclination (i = 7.873°), placing it in the dynamically warm outer classical population.

Converting Rubin photometry via standard red-TNO offsets (g−V = +0.55, r−V = −0.25, i−V = −0.55, z−V = −0.75) with IAU H–G phase corrections (G = 0.15) gives median H_V = 7.11 for 2026 ES128 (W84 median 6.86) and H_V = 7.23 for 2023 FV47 (W84 median 7.32, |ΔH_V| = 0.095 mag). Across geometric albedos p_V = 0.20–0.04, implied diameters span 113–252 km for 2026 ES128 (124–278 km from H_MPC = 6.89) and 106–238 km for 2023 FV47 (120–268 km from H_MPC = 6.97).

## Confidence

Four independent falsification gates confirm both 9.1-year linkages beyond joint RMS:

| Verification Gate | 2026 ES128 | 2023 FV47 (weighted) |
| :--- | :--- | :--- |
| 6D branch shift (fix / emp) | 0.38σ / 1.25σ | 1.55σ / 2.92σ |
| Per-DOF √(χ²/6) (fix / emp) | 0.16σ / 0.51σ | 0.63σ / 1.19σ |
| Cold-start LOOO (80 clones) | 2/2 ≤ 0.53σ | 4/4 ≤ 1.585σ |
| Blind holdout offsets | 0.51″ (2017), 0.75″ (2018) | 0.44″, 0.23″, 0.36″, 1.72″ |
| Equalized shifted nulls | 0/200 (95% UB ≤ 1.5%) | 0/200 (95% UB ≤ 1.5%) |

**Exact eight-planet N-body LOOO (`cold_start_looo.csv`):** Holding out each opposition cleanly (`init_state = None`) and propagating 80 eight-planet N-body covariance clones predicts every held-out opposition within 0.25σ–1.585σ under fixed weights. For 2023 FV47, holding out all 67 2026 Rubin observations predicts 2026 three years ahead to 1.72″ (0.81σ fixed, 1.46σ empirical).

**Canonical NERSC DR10 Tractor & ablation (`summary.json`):** Direct queries of canonical DR10 South Tractor bricks (3.5″ cone) find zero sources within 3.5″ on 5/7 primary frames and two faint offset PSFs disclosed here. On 2026 ES128 2017-03-02 g, Tractor brick 1793m037 (`objid` 3613) lies 1.175″ north (g = 26.60 at 1.30σ, r = 24.66); dropping 2017-03-02 still locks all three oppositions (RMS_1D = 0.0436″, W84 = 0.0206″) and blindly predicts 2017-03-02 to 0.172″ (0.87σ) with ΔDec = −0.146″ south—opposite the northern field source—confirming zero centroid pull alongside 24-hr mutual cross-blanking. On 2023 FV47 2019-04-05 VR, Tractor brick 1987m065 (`objid` 4105) lies 1.958″ northwest (g = 25.18, r = 24.96); a tight-core (r ≤ 3.5 px) vs. full-patch Gaussian centroid shifts by just 0.023″, and the X05+W84 fit lands within 0.013″.

**Nulls & interlopers:** Equalized shifted-orbit trials strictly inside DR10 coverage yield 0/200 multi-opposition false positives per object (95% upper bound ≤ 0.0149). Live IMCCE SkyBoT 60″ cones and local propagation of all 9,581 `Distant.txt` orbits return 0 interlopers within 44″.

## Left out

- **2023 FV47 quarantined 2015-04-14 VR:** Excluded because Tractor brick 1946m045 (`objid` 582, REX at 1.007″ S, r = 23.79) and PS1 (0.878″) blend the PSF.
- **2026 ES128 2018-05-16 g frame:** Kept as 24-hr cross-blanking corroboration (+3.10σ forced flux) rather than a primary point due to short 76 s depth.
- **Killed impostors and nulls:** Preliminary locks on 2025 VF39, 2026 HY20, and 2026 DX69 failed DR10 hole or opposite-night motion checks and were rejected.
- **MPC submission:** Formal ADES 2022 archival submission is deferred to subsequent work.

## Open questions

- **2023 KMTNet W93 single-frame offset:** Did the +0.91″ RA jump at MJD 60027.19918 arise from a cosmic ray, background blend, or timing offset?
- **Surface colors and albedos:** Multi-band optical/NIR photometry can test whether 2023 FV47 shares the ultra-red colors typical of cold classical KBOs.
- **Binarity and rotation:** High-resolution imaging and light curves can test for wide cold-classical binaries or rotational modulation (H_V scatter 0.58–0.97 mag).

## Reproduce

Run the zero-dependency Python standard-library verifier from the repository root:

```bash
python3 -I -W error findings/code/two-rubin-outer-classical-kbo-decam-recoveries/verify.py
```

The script reads `orbits_summary.csv`, `decam_archival_detections.csv`, `astrometry_all_obs.csv`, `cold_start_looo.csv`, `fv47_w93_blind_residuals.csv`, and `summary.json` to recompute every weighted RMS, reduced χ², Keplerian identity, period ratio, diameter range, Gaia DR3 sign tie, 6/6 N-body LOOO ratio, blind 2023 W93 residual check, DECam proposal-ID credit parity, and 0/200 binomial bound. Raw DECam CCDs are retrievable from NOIRLab via `expnum`, `ccd`, and `md5sum` in `decam_archival_detections.csv`.

## Corrections

None.
