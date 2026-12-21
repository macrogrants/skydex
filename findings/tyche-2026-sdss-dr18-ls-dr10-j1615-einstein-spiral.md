---
id: tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral
name: "SDSS J161556.81+212808.0: Uncataloged Northern Inclined-Disk Strong-Lens Candidate"
short_description: "Uncataloged Northern inclined-disk strong-lens candidate SDSS J161556.81+212808.0 (theta_E = 1.61 arcsec)"
claim: "A calibrated 2D multi-band (g, r, z) PSF-convolved SIE+shear strong-lens survey of 3,536 untouched Northern SDSS DR18 x DECam Legacy Surveys DR10 massive inclined/edge-on disk galaxies (Dec +6 to +32 deg, strictly disjoint from prior DECam South Dec < -6 deg searches; 448 blind high-dispersion cutouts + 113 off-disk blue-neighbor cutouts; 0 Skydex overlaps), calibrated by 58 real-DECam controls (0/20 quiet un-injected real edge-on spiral FPR, 6/18 real lenscat confirmed lens TPR with ROC AUC = 0.700, and 20 real-DECam synthetic SIE+shear injections with ROC AUC = 0.743), identifies one uncataloged inclined-disk strong-lens candidate surviving full Gate-2 multi-survey and adversarial vetting (7/8 finalists vetoed): SDSS J161556.81+212808.0 (RA = 243.986720 deg, Dec = +21.468899 deg; BOSS z_d = 0.4968 +/- 0.0002, sigma_v = 214.9 +/- 37.0 km/s, expAB_r = 0.39, g - r = +1.43). A curved blue tangential arc (SDSS type = GALAXY, r50 = 1.26 arcsec, g - r = +0.76, Delta(g - r) = -0.505 mag bluer than host in H0-subtracted photometry; primary g-band SNR = 25.7 sigma) wraps concentrically north of the deflector and is independently resolved in both DECam LS-DR10 grz and Pan-STARRS1 gri. Joint 2D g, r, z SIE+shear modeling (theta_E = 1.613 +/- 0.010 arcsec, q_L = 0.747, gamma = 0.103) decisively outperforms host-only bulge+disk H0 (dBIC = -3,994.0), symmetric ring H2 (dBIC = -2,436.7), and single unlensed Sersic clump H3 (dBIC = -1,138.7), passes bidirectional cross-band transfer (g -> r,z dchi2 = -1,831.5; r,z -> g dchi2 = -792.9) and 5/5 PSF/aperture/noise-floor perturbations (theta_E = 1.601-1.621 arcsec), and has zero prior lens entries across lenscat (32,838; min sep 1,947.9 arcsec), Skydex (1,955; min sep 4,587.3 arcsec), NED, and OpenAlex. A spectroscopic source redshift z_s and high-resolution space/AO imaging remain required to confirm the counter-image and constrain group/environment mass contribution."
claim_type: new discovery
status: candidate
kind: gravitational-lens
ra: 243.986720
dec: 21.468899
uat:
  - "Strong gravitational lensing"
  - "Spiral galaxies"
  - "Einstein rings"
  - "Disk galaxies"
  - "Galaxy dark matter halos"
moving: false
hunt: einstein-spirals-multiply-lensed

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/figure.webp"
  figure_caption: "Multi-telescope and competing-model verification of SDSS J161556.81+212808.0 (RA = 243.986720 deg, Dec = +21.468899 deg, z_d = 0.4968). (A) DECam LS-DR10 grz RGB cutout (10.7 x 10.7 arcsec, 2 arcsec scale bar). (B) Independent Pan-STARRS1 gri RGB cutout (10.7 x 10.7 arcsec) confirming the curved northern blue tangential arc. (C) H0 bulge+disk-subtracted grz RGB residual with the fitted SIE Einstein ring (theta_E = 1.613 arcsec, dashed cyan circle). (D) H0-subtracted g-band residual with H1 SIE+shear contours (dBIC vs H0 = -3,994.0, vs H3 = -1,138.7). (E) Competing-model BIC advantages and bidirectional cross-band transfer (g -> r,z = -1,831.5; r,z -> g = -792.9; 5/5 perturbations pass). (F) Calibrated 58-control benchmark under the zero-FP physical gate (0/20 quiet real spiral FPR, 6/18 real lenscat confirmed TPR, ROC AUC = 0.743 synthetic / 0.700 real)."

identifiers:
  - "SDSS J161556.81+212808.0"
  - "SDSS SpecObjID 4567939014536222720"
  - "BOSS 4057-55357-593"

summary_rows:
  - label: Discovery
    value: "SDSS J161556.81+212808.0 (z_d = 0.4968, b/a = 0.39)"
    dim: "Curved northern blue tangential arc (theta_E = 1.613 +/- 0.010 arcsec) in DECam LS-DR10 & Pan-STARRS1"
  - label: Competing models
    value: "dBIC(H1-H0) = -3,994.0 | dBIC(H1-H2) = -2,436.7 | dBIC(H1-H3) = -1,138.7"
    dim: "Bidirectional transfer g->rz = -1,831.5, rz->g = -792.9; 5/5 perturbations pass"
  - label: Calibration
    value: "0/20 quiet spiral FPR | 6/18 real lenscat TPR (AUC 0.700) | AUC 0.743 synthetic"
    dim: "3,536 Northern SDSS DR18 massive inclined disks (Dec +6 to +32 deg); 7/8 finalists vetoed at Gate-2"
  - label: Novelty
    value: "Zero prior art across lenscat (32,838), Skydex (1,955), NED & OpenAlex"
    dim: "Min sep 1,947.9 arcsec (lenscat) and 4,587.3 arcsec (Skydex)"

reproduce:
  command: "python3 findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/reproduce.py"
      label: "Pure-stdlib offline verifier for SHA-256 receipts, BIC/transfer checks, Planck-2018 cosmology, perturbations, and benchmarks"
    - path: "findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/candidate_evidence.json"
      label: "Frozen SDSS DR18 spectroscopy, LS-DR10/PS1 photometry, H0-H3 2D model parameters, 5-perturbation sweep, and novelty checks"
    - path: "findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/survey_benchmarks.json"
      label: "Survey funnel totals and 58-control benchmark (20 quiet nulls, 20 synthetic SIE injections, 18 real lenscat controls)"
    - path: "findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/finalists_ledger.csv"
      label: "Gate-2 forensic ledger for flagship SDSS J161556.81+212808.0 and all 7 vetoed finalists"
  data_inputs: "Frozen JSON/CSV evidence bundle in findings/code/tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral/ derived from public SDSS DR18, DECam LS-DR10, Pan-STARRS1, and lenscat archives."

credit:
  observed_by: "SDSS/BOSS DR18, DECam Legacy Surveys DR10 (NOIRLab), and Pan-STARRS1 (STScI)"
  measured_by: "Chris Korhonen (@ckorhonen) with tyche-astro-v4.9 (AI-assisted analysis; not human peer-reviewed)"
  found_by: "Chris Korhonen (@ckorhonen) with tyche-astro-v4.9"

data:
  survey: "SDSS DR18 SpecObj/Galaxy/PhotoPrimary (3,536 massive inclined disks, Dec +6 to +32 deg), DECam Legacy Surveys DR10 calibrated g, r, z FITS cutouts (0.262 arcsec/px), and Pan-STARRS1 gri cutouts"
  release: "Public archival releases (SDSS DR18, LS-DR10, PS1 DR2, lenscat v2026)"
  usage_rules: "Public archival data only; no proprietary observations used"

known_check:
  date: "2026-12-21"
  catalogs: "lenscat (32,838 strong lenses), Skydex archive (1,955 findings), NED TAP, SDSS DR18 PhotoPrimary, and OpenAlex literature search"
  result: "Zero prior lens or galaxy-pair detections for SDSS J161556.81+212808.0 (min sep 1,947.9 arcsec in lenscat, 4,587.3 arcsec in Skydex, 0 NED lens entries, 0 OpenAlex hits)."
---

## Evidence

### 1. Survey Footprint & Zero-Overlap Selection

Prior Skydex searches for edge-on Einstein spirals targeted the DECam South footprint ($\mathrm{Dec} < -6^\circ$) and HSC-SSP PDR3 equatorial overlap. We executed an independent, strictly disjoint Northern DECam survey ($\mathrm{Dec} \in [+6^\circ, +32^\circ]$) combining **SDSS DR18** spectroscopy (`SpecObj` + `Galaxy`, requiring `class='GALAXY'`, `zWarning=0`, high stellar velocity dispersion $\sigma_v \ge 165\;\mathrm{km\,s^{-1}}$, and inclined/edge-on disk axis ratio `expAB_r` $\le 0.48$, `fracDeV_r` $< 0.80$) with deep **DECam Legacy Surveys DR10** (`g, r, z`, $0.262''/\mathrm{px}$) FITS cutouts:

1. **Parent SDSS DR18 sample (`Dec +6 to +32 deg`, $\sigma_v \ge 185\;\mathrm{km\,s^{-1}}$):** 3,536 massive inclined/edge-on disk galaxies (`0` overlaps within $60''$ of all 1,955 prior Skydex findings; 4 known `lenscat` lenses recovered inside the parent cuts).
2. **Stage-1 imaging scan:** 448 blind highest-$\sigma_v$ ($\ge 230\;\mathrm{km\,s^{-1}}$) cutouts plus 113 targeted off-disk ($\Delta\mathrm{PA} \ge 35^\circ$) blue-neighbor ($1.0''\text{–}3.5''$, $g-r < 0.95$) cutouts, ranked by 2D multi-band residual-arc detection and fitted with four competing PSF-convolved 2D models (`H0, H1, H2, H3`).
3. **Gate-2 multi-survey & adversarial vetting:** 8 top finalists were inspected in $96\times 96$ DECam LS-DR10 `grz` cutouts, independent **Pan-STARRS1 `gri`** imaging, SDSS `PhotoPrimary` star/galaxy morphology, SDSS/BOSS 1D spectra, NED, `lenscat`, and OpenAlex. **Seven of eight finalists were ruthlessly vetoed** (foreground star in `SDSS J172812.46+270831.9`, intrinsic barred spiral arm in `SDSS J015057.24+273653.2`, merging red galaxy pair with foreground [O III] 5007 in `SDSS J131533.45+234448.9`, bright companion galaxies in `SDSS J011247.21+103811.1` and `SDSS J004632.58+202645.5`, and non-robust `H1 vs H3` / boundary fits in `SDSS J002403.84+180416.0` and `SDSS J213437.88+074022.3`). Exactly **one** uncataloged candidate survived every quantitative and multi-survey gate: **SDSS J161556.81+212808.0**.

### 2. Flagship Discovery: SDSS J161556.81+212808.0

| Property | Value | Source / Method |
|---|---|---|
| Coordinates (ICRS) | `RA = 243.986720 deg`, `Dec = +21.468899 deg` | SDSS DR18 `SpecObjID 4567939014536222720` |
| Deflector redshift $z_d$ | $0.4968 \pm 0.0002$ | BOSS `4057-55357-593` (`zWarning = 0`) |
| Stellar velocity dispersion $\sigma_v$ | $214.9 \pm 37.0\;\mathrm{km\,s^{-1}}$ | BOSS pipeline |
| Host morphology & color | `expAB_r = 0.39`, $r_{50} = 1.41''$, $g = 22.15$, $r = 20.73$, $g - r = +1.43$ | SDSS DR18 `Galaxy` |
| Northern blue arc | `type = GALAXY`, $r_{50} = 1.26''$, $g = 21.56$, $r = 20.80$, $g - r = +0.76$ | SDSS DR18 `PhotoPrimary` + LS-DR10 + PS1 |
| $H_0$-subtracted arc contrast | $\Delta(g - r)_{\mathrm{arc-host}} = -0.505\;\mathrm{mag}$; $g$-band SNR $= 25.7\sigma$ | 2D LS-DR10 `g, r` photometry |
| SIE Einstein radius $\theta_E$ | $1.613'' \pm 0.010''$ (`5/5` perturbations: $1.601''\text{–}1.621''$) | 2D `g, r, z` PSF-convolved SIE+shear (`H1`) |
| Lens ellipticity & shear | $q_L = 0.747$, $\phi_L = 19.6^\circ$, $\gamma_{\mathrm{ext}} = 0.103$ | Non-boundary physical SIE solution |
| Competing-model $\Delta\mathrm{BIC}$ | `H1 vs H0`: **$-3,994.0$**; `H1 vs H2`: **$-2,436.7$**; `H1 vs H3`: **$-1,138.7$** | $N_{\mathrm{pix}} = 5,043$ (`3 x 41 x 41`) |
| Bidirectional transfer | $g \to r,z$: $\Delta\chi^2 = \mathbf{-1,831.5}$; $r,z \to g$: $\Delta\chi^2 = \mathbf{-792.9}$ | Frozen cross-band SIE geometry transfer |
| Einstein mass $M_E$ ($\sigma_{\mathrm{SIE}}$) | $7.29 \times 10^{11}\,M_\odot$ ($314\;\mathrm{km\,s^{-1}}$) at $z_s=1.5$; $6.51 \times 10^{11}\,M_\odot$ ($297\;\mathrm{km\,s^{-1}}$) at $z_s=2.0$ | Planck-2018 flat $\Lambda$CDM |

### 3. Competing Models, Perturbation Robustness & 58-Control Calibration

Across $41\times 41$ pixel ($10.7'' \times 10.7''$) calibrated `g, r, z` cutouts ($N_{\mathrm{pix}} = 5,043$), we jointly fit four PSF-convolved physical models solving per-band linear amplitudes via weighted non-negative least squares (`nnls`):
- **`H0` (Host-only, $k=13$):** 2D elliptical bulge ($n=3$) + exponential disk ($n=1$).
- **`H1` (Host + SIE+shear strong lens, $k=24$):** `H0` plus exact Kormann et al. (1994) SIE deflection + external shear ray-traced on a $2\times$ oversampled grid onto an extended background source, enforcing exact achromaticity across `g, r, z`.
- **`H2` (Host + symmetric elliptical ring, $k=18$):** Tests whether a concentric blue star-forming ring explains the residual.
- **`H3` (Host + single unlensed elliptical Sersic clump, $k=21$):** Tests whether tangential curvature and lensing morphology are statistically required over a single chance interloper galaxy.

`SDSS J161556.81+212808.0` passes **5/5 perturbation sweeps** (`+15%` PSF, `-15%` PSF, $35\times 35$ crop, $47\times 47$ crop, and `5%` systematic floor) with $\Delta\mathrm{BIC}(H_1 - H_3) \in [-1,168.5, -1,011.1]$ and $\theta_E \in [1.601'', 1.621'']$ ($\sigma_{\theta_E} = 0.010''$).

Under our frozen zero-FP physical gate ($\Delta\mathrm{BIC}_{H1-H0} < -500$, $\Delta\mathrm{BIC}_{H1-H2} < -500$, $\Delta\mathrm{BIC}_{H1-H3} < -200$, bidirectional transfer $\Delta\chi^2 < -100$, primary $g$-band $\mathrm{SNR} \ge 12$, $\Delta(g-r)_{\mathrm{arc-host}} \le -0.35\;\mathrm{mag}$, non-boundary $q_L > 0.40$ and $\gamma < 0.20$):
- **Quiet un-injected real edge-on spirals ($N=20$):** **0/20 FPR (0.0%)**.
- **Real `lenscat` confirmed strong lenses in DECam LS-DR10 ($N=18$):** **6/18 TPR (33.3%)**, ROC AUC $= 0.700$ (consistent with DECam ground-based seeing limits for $\theta_E \lesssim 1.1''$).
- **Real-DECam synthetic SIE+shear blue-arc injections ($N=20$):** ROC AUC $= 0.743$ (median $|\Delta\theta_E| = 0.042''$ for ultra-pure recoveries).

### 4. Gate-2 Adversarial Caveats & Required Follow-Up

1. **No spectroscopic $z_s$ yet:** BOSS spectrum `4057-55357-593` establishes $z_d = 0.4968$ cleanly, but the northern arc lies at $r \approx 1.8''\text{–}2.7''$ outside the $1''$-radius BOSS fiber; long-slit or IFU spectroscopy targeting the arc is required to measure $z_s$ and confirm $z_s > z_d$.
2. **Counter-image & $\sigma_{\mathrm{SIE}}$ vs $\sigma_v$:** No $>5\sigma$ southern counter-image is detected at DECam depth (expected if the counter-image is demagnified and reddened by the inclined disk), and the SIE-implied velocity dispersion ($\sigma_{\mathrm{SIE}} \approx 297\text{–}314\;\mathrm{km\,s^{-1}}$ for $z_s = 2.0\text{–}1.5$) exceeds the BOSS fiber $\sigma_v = 214.9 \pm 37.0\;\mathrm{km\,s^{-1}}$ by $\sim 2.2\text{–}2.7\sigma$, indicating either a high source redshift ($z_s > 2$), disk-inclination/rotational support, or external group-halo convergence ($\gamma_{\mathrm{ext}} = 0.103$). High-resolution HST/Euclid/AO imaging plus arc spectroscopy will decisively resolve the counter-image and mass profile.
