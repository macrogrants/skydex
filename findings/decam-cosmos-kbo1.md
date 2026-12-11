---
id: decam-cosmos-kbo1
name: "DECam COSMOS KBO1"
batch_count: null
short_description: "Candidate trans-Neptunian object tracked across four consecutive archival DECam nights (2013)"
claim: "Candidate previously unreported slow-moving Solar System object (CKB1301) identified in archival CTIO 4-m DECam (W84) observations acquired between 2013-02-10 and 2013-02-13 UTC. Supported by 21 Gaia-DR3-anchored single-exposure astrometric measurements in three bands (r, i, z) spanning 75.20 hours (271.0\" total displacement), plus one corroborating g-band frame. Preliminary TDB orbital modelling favours a distant trans-Neptunian object (acceptable bound solutions found at approximately 32–48 AU in topocentric distance within the tested parameter space), although its exact distance and orbital elements remain non-unique. No matching known object was identified in public catalogue and ITF searches performed on 2026-12-11."
claim_type: new discovery
kind: trans-neptunian object candidate
moving: true

discoverer: "Álvaro Menjón (@alvaromenjon)"
discovered_date: "2026-12-10"

viewer: solar-orbit

images:
  cutout: "findings/assets/decam-cosmos-kbo1/epoch3_20130212_r.webp"
  cutout_label: "DECam r-band 11×600s Drop-1 shifted coadd · 2013-02-12 (16.14σ, N up, E left)"
  cutouts:
    - src: "findings/assets/decam-cosmos-kbo1/epoch1_20130210_z.webp"
      label: "2013-02-10 · DECam z (3-frame mean coadd, 4.53σ, 2.32 hr; 2 astrometry frames span 24.7 min)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch2_20130211_i.webp"
      label: "2013-02-11 · DECam i (4×600s Drop-1 coadd, 7.96σ, 6.37 hr)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch3_20130212_r.webp"
      label: "2013-02-12 · DECam r (11×600s Drop-1 coadd, 16.14σ, 5.80 hr)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch4_20130213_i.webp"
      label: "2013-02-13 · DECam i (4×600s clean Drop-1 coadd, 8.67σ, 6.38 hr)"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-cosmos-kbo1/epoch5_null_blank.webp"
      label: "2013-02-11/13 · Off-epoch blank-sky null at Feb 12 early pos (14×600s i, -1.64σ)"
      crosshair: [0.50, 0.50]
  fov_arcsec: 20
  survey: auto
  blink_surveys: []
  scale_label: '5" (~130,000 km at illustrative 36 AU)'
  figure: null
  figure_caption: null

coords:
  ra_deg: 149.99920
  dec_deg: 2.04576
  epoch_mjd: 56335.24435

identifiers:
  - "CKB1301 (internal)"
  - "DECam COSMOS KBO1"
  - "NOIRLab 2013A-0351"

summary_rows:
  - label: "4-night arc"
    value: "75.20 hr (3.133 d)"
    dim: "21 Gaia-DR3 W84 obs (r,i,z) · 1D RMS 0.207\" / 2D 0.293\" · χ²/ν=1.28"
  - label: "admissible range"
    value: "Δ ≈ 32–48 AU"
    dim: "bound solutions without KBO priors (tested space); non-unique orbit"
  - label: "photometry"
    value: "r = 24.54 ± 0.16"
    dim: "i = 24.14 ± 0.37 · z = 23.98 ± 0.27 · g ~ 25.7 (corrob.)"
  - label: "L1NO & templates"
    value: "0.05\"–0.44\" L1NO"
    dim: "astrometric cross-validation · decoupled templates (6.5–9.6σ)"
  - label: "controls & inj."
    value: "50/50 PSF injected"
    dim: "CKB1301 16.12σ vs max 10.65σ (64 null v) · 0/25 blank patches"

viewer_data:
  export_pill: "Illustrative non-unique orbit (Delta=35.5 AU) · 4 nights (75.20 hr)"
  el:
    a: 36.70077
    e: 0.00656
    i: 34.19183
    node: 165.09389
    peri: 331.65846
    M0: 11.47585
    n: 0.00443294
    epoch: 2456335.44474
  obs_jd:
    - 2456333.715297
    - 2456333.732446
    - 2456334.590989
    - 2456334.598259
    - 2456334.615497
    - 2456334.856553
    - 2456335.619875
    - 2456335.627149
    - 2456335.634427
    - 2456335.641722
    - 2456335.648994
    - 2456335.656271
    - 2456335.832437
    - 2456335.839710
    - 2456335.846986
    - 2456335.854274
    - 2456335.861556
    - 2456336.582829
    - 2456336.597373
    - 2456336.841219
    - 2456336.848484
  nights:
    - [2456333.715297, 0, W84]
    - [2456333.732446, 0, W84]
    - [2456334.590989, 0, W84]
    - [2456334.598259, 0, W84]
    - [2456334.615497, 0, W84]
    - [2456334.856553, 0, W84]
    - [2456335.619875, 0, W84]
    - [2456335.627149, 0, W84]
    - [2456335.634427, 0, W84]
    - [2456335.641722, 0, W84]
    - [2456335.648994, 0, W84]
    - [2456335.656271, 0, W84]
    - [2456335.832437, 0, W84]
    - [2456335.839710, 0, W84]
    - [2456335.846986, 0, W84]
    - [2456335.854274, 0, W84]
    - [2456335.861556, 0, W84]
    - [2456336.582829, 0, W84]
    - [2456336.597373, 0, W84]
    - [2456336.841219, 0, W84]
    - [2456336.848484, 0, W84]

reproduce:
  command: "python3 findings/code/decam-cosmos-kbo1/verify_orbit.py"
  files:
    - path: findings/code/decam-cosmos-kbo1/verify_orbit.py
      label: "Weighted TDB orbit verification, 2D (Delta, v_r) admissible-region scan, 6-body DOP853 cross-check, L1NO, and clone generator"
    - path: findings/code/decam-cosmos-kbo1/extract_candidate.py
      label: "Candidate-specific image-level extraction, Gaia DR3 anchoring, negative/injection controls, and WebP cutout builder from archival MEFs"
    - path: findings/code/decam-cosmos-kbo1/astrometry.psv
      label: "21-observation full-precision Gaia-DR3 IAU MPC ADES PSV (v2022, W84, unstacked, calibrated per-obs uncertainties)"
    - path: findings/code/decam-cosmos-kbo1/astrometry_mpc80.txt
      label: "21-observation legacy 80-column MPC astrometry block derived from the same measurements"
    - path: findings/code/decam-cosmos-kbo1/measurements.csv
      label: "Original native CCD pixel centroids, Gaia DR3 per-CCD biases/scatters, full ICRS coords, SNRs, photometry, uncertainties, and quality flags"
    - path: findings/code/decam-cosmos-kbo1/exposure_manifest.csv
      label: "Complete 39-exposure archival inventory (38 NOIRLab DECam InstCal MEFs with MD5s + 1 nsc_dr2 g-band cutout) with exact keep/reject reasons"
    - path: findings/code/decam-cosmos-kbo1/astrometric_residuals.csv
      label: "Per-observation O-C RA, Dec, radial, and normalized weighted residuals (6-body TDB DOP853 cross-check)"
    - path: findings/code/decam-cosmos-kbo1/orbit_clones.csv
      label: "242 reproducible orbital clones (115 bound without KBO priors + 127 KBO-prior-conditioned) with likelihood weights and 2014/2026 ephemerides"
    - path: findings/code/decam-cosmos-kbo1/results.json
      label: "Single machine-readable source of truth driving all statistics and captions in this report"
    - path: findings/code/decam-cosmos-kbo1/catalogue_checks.md
      label: "Reproducible log of all MPC, SkyBoT, JPL sb_ident/Horizons, MPC obs_sbn, MPC ITF, Gaia DR3, and Skydex checks"
    - path: findings/code/decam-cosmos-kbo1/requirements.txt
      label: "Tested Python dependency versions (CPU-only)"
    - path: findings/code/decam-cosmos-kbo1/README.md
      label: "Step-by-step instructions for offline verification, image-level reproduction from NOIRLab archive, and MPC SARC W84 reporting"
  repo: null
  data_inputs: "NSF NOIRLab Astro Data Archive public CTIO 4-m Blanco/DECam InstCal MEF exposures: NOIRLab Prop. ID 2013A-0351 (PI A. Dey; FITS OBSERVER='Dey, Atlee, Smith' on caldat 2013-02-09/10 and 'Dey, Atlee' on 2013-02-11/12; 30 MEFs in z, i, r plus 1 nsc_dr2 g cutout) and Prop. ID 2012B-0003 (PI J. Frieman; 8 Full Moon non-detection MEFs on caldat 2013-02-22)."

credit:
  observed_by: "CTIO 4-m Blanco / DECam (W84), NOIRLab Prop. ID 2013A-0351 (PI: A. Dey; FITS OBSERVER headers: Dey, Atlee, Smith on 2013-02-10/11 and Dey, Atlee on 2013-02-12/13)"
  measured_by: "Álvaro Menjón (@alvaromenjon)"
  found_by: "Álvaro Menjón (@alvaromenjon)"

data:
  survey: "NSF NOIRLab Astro Data Archive — CTIO Blanco 4-m / DECam (COSMOS, Prop. ID 2013A-0351)"
  release: "Public InstCal calibrated multi-extension FITS (Community Pipeline V3.3.0/V3.5.0 and Legacy Surveys DR10/V5.1); corroborating g cutout via Astro Data Lab NSC DR2"
  usage_rules: "Public archival data hosted by NSF NOIRLab CSDC Astro Data Archive (proprietary period expired) and ESA Gaia DR3; used with full NSF NOIRLab, CTIO/Blanco/DECam, proposal PI, and Gaia acknowledgments per NOIRLab data-use policy."

known_check:
  date: "2026-12-11"
  sources:
    - "MPC MPChecker (W84, 20' radius at 2013-02-12.24 UT, V <= 30.0, 1,593,724 objects checked; also checked all 4 nights 15'-20'; positive control returned 27 MBAs/Trojans incl. 2013 CP266 V=22.8 & 2013 CH268 V=23.4)"
    - "IMCCE SkyBoT (W84, 15' radius at JD 2456335.744353; positive control returned 17 known MBAs/Trojans down to V=24.8)"
    - "NASA/JPL sb_ident.api + Horizons 3-sigma check (W84, 2013-02-12 05:51:52 UT, +/-2 deg box, TNO/CEN, V <= 35; 14 outer-SS objects returned and excluded >= 5.56x outside 3-sigma ellipses or via N-body trajectory checks)"
    - "MPC Distant.txt (all 9,551 TNOs/Centaurs/SDOs) and CometEls.txt (all 983 comets) propagated to 2013-02-12.24 UT"
    - "MPC Isolated Tracklet File (itf.txt.gz downloaded 2026-12-11, sha256 e7ec6b35..., 8,960,910 lines; 2,758 optical positions on 2013-02-10..13 UT plus Jan-Apr 2013 COSMOS slow tracklets)"
    - "MPC obs_sbn public replica (LIneA): same-night W84 duplicate search (2013-02-10..13, 531 rows) and seasonal search (2013-01-15..03-16, 27,829 rows across 594 bound trial orbits)"
    - "ESA Gaia DR3 TAP static-star veto around all 4 nights' sky positions"
    - "All existing Skydex solar-orbit entries (24 fitted orbits propagated to 2013-02-12.24 UT) plus GCT 407-TNO batch catalog"
  result: "0 matches across all public catalogues and archives checked on 2026-12-11: MPC MPChecker (0 slow bodies), IMCCE SkyBoT (nearest MBA 2011 UV108 at 152.3\"), JPL sb_ident + Horizons (nearest outer-SS body 2015 FB562 at 3,984\", 38.6x outside its 3-sigma ellipse), MPC Distant.txt (nearest 2026 EX126 at 60.7'), MPC CometEls.txt (nearest 78P/Gehrels at 196.5'), MPC ITF (0 matches within 15\"; nearest t6f62eb at 483.3\"; positive control recovered 6 fast W84 Feb 11-13 MBAs), MPC obs_sbn (0 matches in 531 concurrent W84 rows and 27,829 seasonal rows), Skydex entries (nearest 82347d3c at 3.79 deg), and Gaia DR3 (nearest static star 21.58\" away). See catalogue_checks.md for exact queries."

reported_to: "not yet (pending local review and MPC SARC W84 archival coordination)"
---

## Evidence

All numerical values and cutout SNRs below are generated from a single machine-readable file (`results.json`) using one unified matched-filter Gaussian smoothing kernel (`σ = 1.5 px` = `0.39"`).

- **Blind discovery on Night 0 and targeted recoveries at predicted positions across 3 additional nights:**
  - **Night `0` (`2013-02-12 UTC`, DECam `r`-band — blind discovery):** Discovered in a CPU shift-and-stack scan of 3 COSMOS DECam CCDs (`N4, S4, N5`, `45` tiles of `913 × 913` px, `2,739` velocity vectors/tile in the `±45°` retrograde ecliptic cone over `0.6–7.0"/hr`, totaling `9.92 × 10¹⁰` pixel-velocity trials / `~5.60 × 10⁹` independent PSF-beam-velocity trials). On the 11 clean `600s` exposures covering `CKB1301` (`5.80 hr` span across CCDs `N3, N4, N10`), the `20" × 20"` (`77 × 77` px) Drop-1 shifted coadd measures **`16.14σ`** at the exact center pixel (`16.12σ` on the `105" × 105"` control cube, verified directly at exact candidate center pixel `(200, 200)` / `0.00"` offset, `H1 = 10.58σ`, `H2 = 12.94σ`; `17.23σ` on the tighter `61 × 61` extraction box, `Full = 17.06σ`, `H1 = 13.19σ`, `H2 = 12.49σ`).
  - **Night `-2` (`2013-02-10 UTC`, New Moon `z`-band — targeted recovery):** The 3-frame uncontaminated coadd (`05:10`, `05:34` on `N10` + corroborating `1.97σ` frame `07:29` on `N4`; spanning `2.32 hr`) measures **`4.53σ`** at the exact center of the `20" × 20"` WebP cutout (`4.44σ` full / `4.09σ` Drop-1 on the `61 × 61` box). Only the **2 frames exceeding the `2.8σ` single-frame threshold** (`05:10:01` and `05:34:43 UTC`, spanning **`24.7 minutes`** on `N10`) are retained in the 21-observation astrometry table.
  - **Night `-1` (`2013-02-11 UTC`, `i`-band — targeted recovery):** Four clean `600s` exposures on `N4` spanning `6.37 hr` (`23.0"` intra-night motion) measure **`7.96σ`** on the `20" × 20"` Drop-1 cutout (`Drop-1 = 8.49σ`, `Full = 9.04σ`, `H1 = 7.39σ`, `H2 = 5.34σ` on the `61 × 61` extraction box with the nominal Night `+1` `i`-band template).
  - **Night `+1` (`2013-02-13 UTC`, `i`-band — targeted recovery):** Four visually uncontaminated `600s` exposures on `N10` and `N4` spanning `6.38 hr` (`23.0"` intra-night motion; 3 contaminated frames explicitly excluded below) measure **`8.67σ`** on the `20" × 20"` Drop-1 cutout (`Drop-1 = 8.58σ`, `Full = 8.53σ`, `H1 = 6.22σ`, `H2 = 4.84σ` on the `61 × 61` box).
  - **Corroborating Night `0` `g`-band frame (photometric corroboration only, excluded from astrometry):** One archival `600s` `g`-band cutout (`c4d_130212_073241_ooi_g_v2.fits.fz`, `2013-02-12 07:37:41 UTC`, via NOIRLab `nsc_dr2` SIA) shows a marginal **`3.5σ`** source (`g ≈ 25.73 ± 0.30`) at the predicted position.
- **Decoupled static-sky template verification (removing Feb 11 ↔ Feb 13 template sharing):** Because the nominal `i`-band reductions used Nights `-1` and `+1` as static-sky templates for each other, both nights were independently re-extracted with **two completely disjoint template sets** (`extract_candidate.py`):
  - **Night `-1` (`2013-02-11 i`)** with intra-night self-templates separated by `>= 4 hr` (zero Feb 13 data; `CKB1301` moved `23"` between halves): **`Drop-1 = 6.47σ`, `Full = 6.93σ`, `H1 = 5.46σ`, `H2 = 5.41σ` at `(0.00", 0.00")`**; with cross-band Night `0` `r`-band templates (zero Feb 13 data): **`Drop-1 = 9.28σ`, `Full = 9.63σ`, `H1 = 7.24σ`, `H2 = 7.42σ` at `(0.00", 0.00")`**.
  - **Night `+1` (`2013-02-13 i`)** with intra-night self-templates (`>= 4 hr`, zero Feb 11 data): **`Drop-1 = 8.79σ`, `Full = 8.96σ`, `H1 = 6.02σ`, `H2 = 5.43σ` at `(0.00", 0.00")`**; with cross-band Night `0` `r`-band templates (zero Feb 11 data): **`Drop-1 = 7.60σ`, `Full = 7.36σ`, `H1 = 4.84σ`, `H2 = 5.29σ` at `(0.00", 0.00")`**.
- **Expanded negative controls & raw-pixel synthetic PSF injections (`seed = 20261211`, Night `0` `105" × 105"` cube):**
  - **64 null velocities (4 cardinal + 60 random velocities over `1.5–7.0"/hr`, excluding a `1.2"/hr` cone around `CKB1301`):** `0/4` cardinal controls pass `(Drop-1 >= 7.0σ, H1 >= 4.0σ, H2 >= 4.0σ)` (`max = 5.92σ`). Across the `60` random velocities, `5/60` (`8.3%`) exceed the bare single-night `7σ/4σ/4σ` threshold (median peak `5.90σ`, 95th percentile `7.42σ`, overall max **`10.65σ`**), illustrating that single-night blind search thresholds carry a real false-positive tail—yet **none approach `CKB1301`'s `16.12σ`** (verified at exact candidate pixel `(200, 200)` / `0.00"` offset) on the exact same cube. Because the original blind search spanned `~10¹⁰` pixel-velocity combinations, these local detection statistics and finite negative controls provide diagnostic context rather than a calibrated global false-positive probability.
  - **25 scrambled-timestamp permutations** at `CKB1301`'s exact velocity: `2/25` exceed `7σ/4σ/4σ` (median `5.18σ`, overall max **`8.94σ`**, including partial self-alignment of `CKB1301` itself at `1.0 px`).
  - **25 random blank-sky patches** (`41 × 41` px across `N4` away from `CKB1301`) shifted at `CKB1301`'s velocity: **`0/25` pass** (median `2.55σ`, max `4.07σ`).
  - **Off-epoch blank-sky nulls (`14 × 600s` `i`-band coadd from Nights `-1/+1`):** At the exact Night `0` early position (`150.00163°, +2.04467°`), the `20" × 20"` WebP null cutout measures **`-1.64σ`** (`+0.02σ` at the Night `0` late position `149.99692°, +2.04686°`). Zero Gaia DR3 stars lie within `21.5"` of any of the 21 measured positions (`nearest = 21.58"`).
  - **50 raw-pixel synthetic PSF injections (`r = 24.59`, `FWHM = 1.24"`, injected before template subtraction):** **`50/50` (`100.0%`) recovered**, with median recovered `Drop-1 = 16.17σ` (16th–84th percentile `14.28–17.35σ`)—closely matching `CKB1301`'s `16.12σ`. Across `493` single-frame synthetic detections, the empirical 1D centroid RMS is `0.154"` with centroid-error scaling `k_cent = 1.431 × FWHM / (2.35482 · SNR)` and photometric bias `-0.010 mag`. This independent synthetic calibration sets each observation's per-frame `rmsRA`/`rmsDec` without tuning to `CKB1301`'s orbital residuals.
- **Stellar PSF & detector-drift rejection:** On the Night `0` `r`-band coadd, a 2D Gaussian fit measures `FWHM = 1.22"` (`1.23" × 1.21"`, elongation `1.01`), consistent with 16 field stars on `N4` (`median FWHM = 1.18" ± 0.24"`). Telescope boresight dithers spanned `[-225", +386"]` in RA and `[-275", +274"]` in Dec, placing `CKB1301` across three distinct CCDs (`N3, N4, N10`).
- **Gaia DR3 per-CCD anchoring & Leave-One-Night-Out (L1NO) astrometric cross-validation:** Re-anchoring every retained exposure against `64–122` ESA Gaia DR3 stars (propagated with Gaia proper motions to each exposure's exact epoch) removed a `(+0.07", +0.12")` pre-Gaia `_v2` WCS offset on Nights `-2` and `0` (while `_ls10` Nights `-1/+1` agreed with Gaia DR3 within `0.001"–0.040"`). As an astrometric consistency check on the extracted 21-observation table (note that Pass 2 patch centering used the 4-night ephemeris, so this tests astrometric coherence rather than independent blind image-level discovery), holding out each of the 4 nights in turn and fitting weighted 3D TDB orbits (`Δ = 35.5 AU, v_r = 0`) on the remaining 3 nights predicts the held-out night to **`0.052"–0.436"`** radial mean offset:
  - Hold out `2013-02-10` (extrapolation, `N=2`): mean `O-C = (+0.171", -0.401")`, radial `0.436"`, 1D RMS `0.392"` / 2D RMS `0.555"`
  - Hold out `2013-02-11` (interpolation, `N=4`): mean `O-C = (-0.037", +0.210")`, radial `0.214"`, 1D RMS `0.347"` / 2D RMS `0.491"`
  - Hold out `2013-02-12` (interpolation, `N=11`): mean `O-C = (-0.047", +0.022")`, radial `0.052"`, 1D RMS `0.139"` / 2D RMS `0.196"`
  - Hold out `2013-02-13` (extrapolation, `N=4`): mean `O-C = (+0.126", -0.101")`, radial `0.161"`, 1D RMS `0.147"` / 2D RMS `0.208"`

## Measured

- **Astrometric arc (`astrometry.psv`, unrounded `float64` Gaia-DR3 ICRS):** 21 single-exposure CTIO DECam (`W84`) detections spanning **`75.1965 hours` (`3.1332 days`)**, from `2013-02-10T05:10:01.668Z` to `2013-02-13T08:21:48.979Z`, moving **`271.01"` (`4.52'`)** across `RA = 150.0434814° → 149.9751209°`, `Dec = +2.0253403° → +2.0569637°` across three astrometric filters (`r`, `i`, `z`; ADES `Sr`, `Si`, `Sz`).
- **Per-night retained astrometry spans:** Night `-2`: `2` obs (`24.7 min` on `N10`); Night `-1`: `4` obs (`6.37 hr` on `N4`); Night `0`: `11` obs (`5.80 hr` on `N3, N4, N10`); Night `+1`: `4` obs (`6.38 hr` on `N10, N4`).
- **Discovery anchor (`2013-02-12 05:51:52 UTC`, `MJD 56335.24435`):** `RA = 149.99920°`, `Dec = +2.04576°`, ecliptic latitude `β = -9.56°`, solar elongation `165.6°`.
- **Linear sky-plane motion:** `3.601"/hr` (`dRA·cosDec = -3.270"/hr`, `dDec = +1.507"/hr`).
- **Per-observation uncertainties (synthetically calibrated, `measurements.csv`):** `rmsRA = rmsDec ∈ [0.111", 0.270"]` (median `0.149"`); `rmsMag ∈ [0.15, 0.50]` (median `0.24`).
- **Weighted TDB fit residuals (illustrative `Δ = 35.5 AU, v_r = 0`, 6-body DOP853 cross-check):** `χ² = 48.58` (`dof = 38`, **`χ²/ν = 1.279`**), weighted 1D RMS `= 0.1668"`, unweighted **1D per-coordinate RMS `= 0.2071"`** (`RA = 0.1419"`, `Dec = 0.2562"`), **2D radial RMS `= 0.2929"`** (agrees with 2-body RK4 to `0.00001"`).
- **Calibrated DECam aperture photometry (`4.5`-px aperture with per-CCD Gaia-star growth-curve correction, FITS `PHOTREF=PS1`):**
  - `r` (`N = 11`, Night `0`): mean **`24.54 ± 0.16`** (pop std; `0.17` sample std; weighted mean `24.47 ± 0.06`, mean ap-corr `0.16 mag`)
  - `i` (`N = 8`, Nights `-1/+1`): mean **`24.14 ± 0.37`** (pop std; `0.40` sample std; weighted mean `23.97 ± 0.09`, mean ap-corr `0.24 mag`)
  - `z` (`N = 2`, Night `-2`): mean **`23.98 ± 0.27`** (pop std; weighted mean `23.94 ± 0.28`, mean ap-corr `0.19 mag`)
  - Corroborating `g` (`N = 1`, Night `0`, `nsc_dr2` cutout, not in astrometry): `g ≈ 25.73 ± 0.30` (`3.5σ`).
  - Non-simultaneous mean differences: `r - i ≈ +0.40`, `r - z ≈ +0.56`, `g - r ≈ +1.19`. Preliminary non-simultaneous colours suggest a relatively red spectral slope, but non-simultaneity across nights, modest `g`-band SNR (`3.5σ`), and possible rotational brightness variation preclude a firm colour taxonomy.

## Inferred

- **Short-arc orbital non-uniqueness & joint 2D `(Delta, v_r)` admissible region (without KBO population priors):**
  - An unconstrained 6-parameter weighted TDB fit (`verify_orbit.py`) is severely ill-conditioned (`Jacobian condition number = 5.75 × 10⁵`, `χ² = 46.67`, `dof = 36`), confirming that a 3.13-day arc cannot uniquely determine all six orbital elements.
  - Scanning the 2D `(Δ, v_r)` grid (`273` discrete points across `Δ ∈ [1.5, 60.0] AU` and `v_r ∈ [-1.0, +1.0] v_esc`, without KBO population priors) disfavours inner Solar System interlopers both by astrometric `χ²` and by gravitational boundness: main-belt distances (`1.5–3.0 AU`) give `χ² = 3,319–13,117` (`1D RMS = 1.84"–3.66"`), Jupiter Trojans (`5.2 AU`) give `χ² = 1,045` (`1.04"`), and Centaurs (`10–30 AU`) give `χ² = 50.4–254.0`—all unbound across the tested radial-velocity grid.
  - **Within the tested orbital parameter space, acceptable bound solutions (`e < 1`) were found at approximately `32–48 AU` in topocentric distance** (`32.0–47.5 AU` on the discrete 273-point grid, with continuous accepted clones in `orbit_clones.csv` spanning `31.81–47.59 AU`, `r_hel ≈ 32.8–48.6 AU`), with a flat `χ²` minimum (`χ² = 47.63–49.86`, `1D RMS = 0.200"–0.213"`). The astrometry therefore favours a distant trans-Neptunian object, while the precise boundaries and orbital elements remain uncertain.
- **Reproducible orbital-clone ensembles (`orbit_clones.csv`, `seed = 20261211`, likelihood-weighted by `exp(-0.5 · Δχ²)` for `Δχ² < 12`):**
  - **Bound admissible ensemble without KBO population priors (`115/300` accepted; assumes bound orbit `e < 1` and uniform sampling in `Δ ∈ [28, 60] AU`, `|v_r| <= 0.9 v_esc`, with no `a/e/i` cuts):** `r_hel = 40.62 (+6.04 / -4.18) AU`, `a = 67.3 (+91.7 / -35.4) AU`, `e = 0.70 (+0.20 / -0.24)`, `q = 17.5 (+17.2 / -6.8) AU`, `i = 69.0° (+65.0° / -34.8°)`. This wide distribution shows explicitly that without KBO population priors, high-eccentricity or high-inclination bound orbits remain compatible with the 3.13-day arc.
  - **KBO-prior-conditioned ensemble (`127/500` accepted; conditioned on `18 < a < 150 AU`, `e < 0.65`, `i < 55°`, `|v_r| <= 0.25 v_esc`):** `r_hel = 36.70 (+1.79 / -1.33) AU`, `a = 36.0 (+14.3 / -6.6) AU`, `e = 0.32 (+0.12 / -0.15)`, `q = 29.4 (+4.5 / -11.0) AU`, `i = 35.4° (+11.5° / -5.9°)`. All quoted uncertainties in this ensemble are explicitly **conditional on the adopted KBO orbital priors**.
- **Illustrative non-unique orbit shown in the viewer:** 6-body barycentric DOP853 cross-check (Sun + Earth + Jupiter + Saturn + Uranus + Neptune, exact cubic-spline planetary ephemerides in TDB) at fixed `Δ = 35.5 AU, v_r = 0` (`epoch JD_TDB 2456335.44474`): `r_hel = 36.465 AU`, `a = 36.701 AU`, `e = 0.0066`, `i = 34.19°`, `Ω = 165.09°`, `ω = 331.66°`, `M0 = 11.48°`, `n = 0.00443294°/d`. This orbit is one representative member of the admissible region, not a unique determination.
- **Conditional absolute magnitude & indicative diameter:** Conditioned on the illustrative distance (`r_hel = 36.46 AU`, `Δ = 35.50 AU`), mean `r = 24.54`, an assumed `V - r = +0.25` conversion, and an assumed KBO geometric albedo range `p_V = 0.15–0.05`, the inferred absolute magnitude is `H_r ≈ 8.98` (`H_V ≈ 9.23`), corresponding to an indicative diameter of **`~49–85 km`**. Because distance, albedo, and `V - r` are all assumed rather than measured, this is an order-of-magnitude physical estimate rather than a measured size.

## Confidence

The multi-night detections, consistent `3.60"/hr` apparent motion, circular stellar point-spread function (`1.22"`), decoupled intra-night and cross-band template reductions (`6.5–9.6σ`), leave-one-night-out astrometric cross-validation (`0.05"–0.44"`), off-epoch blank-sky nulls (`-1.64σ`), negative controls, and `50/50` synthetic-source injection tests provide strong evidence supporting a genuine moving astronomical source.

Preliminary TDB orbital modelling favours a distant trans-Neptunian object (acceptable bound solutions at `~32–48 AU` within the tested parameter space), although its exact distance, orbital elements, and dynamical classification remain uncertain. Extensive public catalogue and MPC ITF searches performed on `2026-12-11` identified no matching known object.

`CKB1301` is submitted as a candidate for independent community verification. Additional archival observations are desirable to constrain its orbit, and formal IAU MPC reporting and review remain pending.

## Left out

All 39 archival exposures inspected across the 5 nights are itemized with exact MD5 checksums and status codes in `exposure_manifest.csv`:

- **Excluded exposures within the 4-night `2013-02-10..13` arc (9 exposures out of 30 science MEFs):**
  - `c4d_130210_044434_ooi_z_v2.fits.fz` (`2013-02-10 04:52:54`, `1000s z`): FITS header `WCSCAL=Failed`; noisy `0.6σ` initial `z` frame.
  - `c4d_130210_072504_ooi_z_v2.fits.fz` (`2013-02-10 07:29:14`, `500s z`): corroborates `CKB1301` in the 3-frame `epoch1` stack (`4.53σ`), but single-frame `SNR = 1.97σ` fell below the `2.8σ` astrometry threshold.
  - `c4d_130211_081756`, `c4d_130211_083855`, `c4d_130212_084607`, and `c4d_130213_020444`: predicted sky position fell inside inter-CCD gaps (`4` frames).
  - `c4d_130213_022541_ooi_i_ls10.fits.fz` (`2013-02-13 02:30:41`, `600s i`): bright cosmic ray `5 px` (`1.3"`) east of target biases single-frame centroid.
  - `c4d_130213_075552_ooi_i_ls10.fits.fz` (`2013-02-13 08:00:52`, `600s i`): vertical cosmic-ray muon streak crosses directly through target position.
  - `c4d_130213_082716_ooi_i_ls10.fits.fz` (`2013-02-13 08:32:16`, `600s i`): target falls on a static-sky template CCD edge boundary in the Night `-1` `i`-band template (masking half the subtracted cutout, even though the raw frame is interior at `N4 (1276, 752)`).
  - Note: One retained Night `-1` observation (`c4d_130211_020601`, `2013-02-11T02:11:01.456Z`) lies `21.7 px` (`5.7"`) from the `N4` border; it is retained transparently with ADES flag `notes=E` and `quality_flag=NEAR_EDGE` (`O-C = (+0.09", +0.17")`).
- **Unsuccessful archival arc-extension attempts (depth-limited non-detections):**
  - **DECam `2013-02-23` (`+11 days`, Prop. ID `2012B-0003`, `8 × 110s i`):** All 8 exposures covered the predicted trajectory (`exposure_manifest.csv`), but the 98%-illuminated Full Moon `~10°` away elevated sky background `~15×`, limiting `5σ` depth to `i = 21.9–22.6` (non-detection).
  - **CFHT MegaPrime `2013-02-04/05` (`-7.5` to `-6.5 days`, `7 × 120s r/i` via CADC SODA):** Subtracted stack showed only a marginal `2.3σ` peak consistent with `~6×` lower photon collection; held out as a non-detection.

## Open questions

### Scientific uncertainties & archival recovery opportunities
- **Short-arc orbital degeneracy & multi-epoch recovery:** The `3.133`-day arc leaves `(Δ, v_r)` and `(a, e, i)` non-unique within the `~32–48 AU` bound admissible region. Searching deep dark-time archival imaging from `2014–2021` (e.g., Subaru HSC-SSP UltraDeep COSMOS or dark-time DECam `2014-02-28..03-04` exposures across the `orbit_clones.csv` recovery swath for `2014-03-01`: `RA ≈ 151.22° ± 0.42°, Dec ≈ +2.62° ± 0.14°` with KBO priors; `RA ≈ 150.28° ± 1.08°, Dec ≈ +2.93° ± 0.38°` without KBO priors) would break the orbital degeneracy and constrain current-epoch ephemerides.
- **Preliminary physical properties & novelty scope:** Non-simultaneous colours (`g` is marginal at `3.5σ`) and conditional size (`~49–85 km`, assuming distance, `V - r`, and albedo) require deeper multi-band/time-series data to refine. Public catalogue checks cannot exclude private or embargoed survey queues prior to MPC processing.

### Pending MPC administrative & formal reporting steps (separate from SkyDex candidate posting)
- **MPC SARC coordination for archival `W84` astrometry:** Per IAU MPC Singletons and Archival Observations Committee (SARC) guidance, formal archival DECam (`W84`) submissions to the MPC should first be coordinated with the designated SARC `W84` contact (**Tyler Linder**) to confirm archival `# observers` metadata (FITS `OBSERVER` headers list surnames `Dey, Atlee, Smith` and `Dey, Atlee`) and whether an archival program code is needed under MPC's post-August-2025 policy.
- **Final live validation & external orbit cross-check:** `astrometry.psv` passes local offline validation against official MPC ADES `v2022` / `submit.xsd` rules (`0` errors, `0` warnings); running MPC's live `submit_psv_test` validator (and optionally local `Find_Orb`) is reserved for the formal MPC submission step.

## Reproduce

1. **Offline orbit, 2D admissible-region, L1NO, and clone verification (~20 s, CPU-only):**
   ```bash
   pip install -r findings/code/decam-cosmos-kbo1/requirements.txt
   python3 findings/code/decam-cosmos-kbo1/verify_orbit.py
   ```
2. **Full image-level reproduction from public NOIRLab DECam archival MEFs:** Download the 38 `.fits.fz` exposures listed in `exposure_manifest.csv` (`https://astroarchive.noirlab.edu/api/retrieve/<md5>/`) and run `extract_candidate.py --data-dir <dir> --run-controls` (see `findings/code/decam-cosmos-kbo1/README.md`).

## Acknowledgments & AI-Assisted Analysis Disclosure

- **NSF NOIRLab & CTIO Blanco / DECam:** Based on observations at NSF Cerro Tololo Inter-American Observatory, NSF NOIRLab (NOIRLab Prop. ID `2013A-0351`, PI: A. Dey; and Prop. ID `2012B-0003`, PI: J. Frieman), which is managed by the Association of Universities for Research in Astronomy (AURA) under a cooperative agreement with the U.S. National Science Foundation. This research uses services and public archival data provided by the Astro Data Archive and the Astro Data Lab (NSC DR2), which are part of the Community Science and Data Center (CSDC) Program of NSF NOIRLab.
- **ESA Gaia DR3:** This work makes use of data from the European Space Agency (ESA) mission *Gaia* (`https://www.cosmos.esa.int/gaia`), processed by the *Gaia* Data Processing and Analysis Consortium (DPAC).
- **AI-assisted analysis disclosure:** Code development, archival querying, image extraction, statistical control testing, orbital modelling, and report drafting for this submission were materially assisted by AI coding agents (Antigravity / Gemini) directed, reviewed, and visually audited by Álvaro Menjón (`@alvaromenjon`). All astrometric measurements, catalogue lookups, and orbital calculations are independently reproducible from public archival images via the attached Python scripts.

## Corrections

- 2026-12-11 (v2.1 pre-publication polish): Qualified bound distance interval as approximately `32–48 AU` within the tested parameter space (noting continuous clones span `31.81–47.59 AU`), replaced `"prior-free"` with `"without KBO population priors"`, described leave-one-night-out as astrometric cross-validation, recorded exact control-cube peak `(200, 200)` (`0.00"` offset from `CKB1301`) in `results.json`, noted that local controls do not yield a calibrated global false-alarm probability, separated MPC administrative steps from scientific uncertainties, and refined the Confidence statement for candidate submission.
- 2026-12-11 (v2 local revision): Reconciled all markdown, caption, and `results.json` figures under a single `σ = 1.5 px` matched-filter kernel; regenerated ADES `astrometry.psv` (`v2022`) directly from unrounded `float64` measurements with synthetically calibrated per-observation uncertainties, valid `photCat=UNK`, non-deprecated `Sr/Si/Sz` bands, removed `notes=K` from single exposures, and added `notes=E` on the `21.7 px` edge frame; upgraded `verify_orbit.py` to weighted TDB fits, joint 2D `(Δ, v_r)` admissible-region scanning, cubic-spline 6-body DOP853 cross-check, Leave-One-Night-Out validation, and dual orbital-clone ensembles; added decoupled-template checks, 64 null-velocity controls, 25 scrambled-time permutations, 25 blank-sky patches, 50 raw-pixel synthetic PSF injections, `extract_candidate.py`, `exposure_manifest.csv`, `measurements.csv`, `astrometric_residuals.csv`, `orbit_clones.csv`, `catalogue_checks.md`, `requirements.txt`, `README.md`, NOIRLab/Gaia acknowledgments, MPC SARC guidance, and AI-assisted analysis disclosure.
- 2026-12-11 (v1 local draft): Initial Skydex staging entry prepared following 4-night Gaia-DR3 recalibration.
