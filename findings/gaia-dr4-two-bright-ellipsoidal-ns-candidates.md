---
id: gaia-dr4-two-bright-ellipsoidal-ns-candidates
name: "TIC 435074133 & TIC 100518083: Two Bright (G = 11.5) Gaia DR4 Ellipsoidal Compact-Companion Candidates"
batch_count: 2
short_description: "Two bright (G = 11.5) Gaia DR4 SB1 ellipsoidal binaries phase-locked to multi-year TESS data with NS-regime f(M)"
claim: >-
  Two previously uncatalogued, bright (G = 11.54-11.56) detached non-eclipsing ellipsoidal variable
  binaries with newly released Gaia DR4 single-lined spectroscopic (SB1) orbits and compact-companion
  mass functions, independently phase-locked to multi-sector NASA TESS photometry over 5-6 years:
  (1) Gaia DR4 2015106850361339648 (TIC 435074133 / TYC 4278-433-1; P = 4.34824 d, K1 = 89.95 km/s,
  f(M) = 0.328 Msun, M1 = 1.71 Msun, M2_min = 1.50 Msun at 90 deg, M2 = 1.86 Msun at 60 deg,
  R1/RL1 = 0.58; TESS S17/S77/S85 A2 = 0.347-0.393%, SNR = 69-109, |dphi| = 0.0019 cycles under
  J2017.5); and (2) Gaia DR4 6474877573424271232 (TIC 100518083 / TYC 8418-826-1; P = 2.09590 d,
  K1 = 110.84 km/s, f(M) = 0.296 Msun, F8V M1 = 1.16 Msun, M2_min = 1.17 Msun at 90 deg, M2 = 1.46
  Msun at 60 deg, R1/RL1 = 0.38, synchronous vbroad = 29.8 km/s; TESS S27/S67/S104 A2 = 0.180-0.338%,
  SNR = 45-72, |dphi| = 0.0085 cycles under J2017.5). Both are independently checked candidates;
  high-resolution optical spectroscopy (400-700 nm) at quadrature is required to exclude a rapidly
  rotating luminous SB2 companion.
claim_type: new discovery
kind: ellipsoidal-compact-companion-candidate
moving: false
hunt: ellipsoidal-compact-companions

discoverer: "Ricardo Pinho (@rpinho)"
discovered_date: "2026-12-15"

viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: dss2
  blink_surveys: ["dss2", "unwise"]
  figure: "findings/assets/gaia-dr4-two-bright-ellipsoidal-ns-candidates/figure.webp"
  figure_caption: >-
    Phase-folded NASA TESS-SPOC light curves (two orbital cycles, 4-harmonic Fourier fits in red,
    Gaia DR4 predicted spectroscopic conjunctions as blue dashed lines) showing clean non-eclipsing
    ellipsoidal modulation for Tier-1 candidates Gaia DR4 6474877573424271232 (TIC 100518083, top
    left) and Gaia DR4 2015106850361339648 (TIC 435074133, top right), alongside visually rejected
    Beta Lyrae eclipsing binary TIC 144310337 (bottom left) and Tier-2 reddened system TIC 43390840
    (bottom right).

coords:
  ra_deg: 346.536554
  dec_deg: 61.621011

identifiers:
  - "Gaia DR4 2015106850361339648"
  - "TIC 435074133"
  - "TYC 4278-433-1"
  - "2MASS J23060877+6137156"
  - "Gaia DR4 6474877573424271232"
  - "TIC 100518083"
  - "TYC 8418-826-1"
  - "2MASS J20362509-5103052"

summary_rows:
  - label: candidate 1
    value: "TIC 435074133 (TYC 4278-433-1)"
    dim: "G = 11.56 · P = 4.34824 d · f(M) = 0.328 M☉ · M₂ ≥ 1.50 M☉ (1.86 M☉ at 60°)"
  - label: candidate 2
    value: "TIC 100518083 (TYC 8418-826-1)"
    dim: "G = 11.54 · P = 2.09590 d · f(M) = 0.296 M☉ · M₂ ≥ 1.17 M☉ (1.46 M☉ at 60°)"
  - label: tess phase lock
    value: "|Δφ| = 0.0019 & 0.0085 cycles"
    dim: "5–6 yr multi-sector TESS stability (S17/77/85 & S27/67/104); positive control 2XMM J1255 |Δφ| = 0.0022"
  - label: archive & doi
    value: "10.5281/zenodo.25243224"
    dim: "CLEAN_ROOM referee ACCEPT · optical SB2 follow-up required"

reproduce:
  command: "git clone https://github.com/rpinho/gaia-dr4-ellipsoidal-ns-2026 && cd gaia-dr4-ellipsoidal-ns-2026 && pytest -v"
  files:
    - path: findings/code/gaia-dr4-two-bright-ellipsoidal-ns-candidates/candidates.csv
      label: Machine-readable Gaia DR4 orbital and TESS harmonic parameters for both Tier-1 candidates
  repo: "https://github.com/rpinho/gaia-dr4-ellipsoidal-ns-2026"
  data_inputs: >-
    ESA Gaia DR4 TAP (gaiadr4.nss_two_body_orbit, gaiadr4.gaia_source, gaiadr4.vari_compact_companion),
    ESA Gaia DR3 TAP (gaiadr3.astrophysical_parameters, gaiadr3.nss_two_body_orbit), NASA MAST TIC v8.2
    and TESS SPOC / TESS-SPOC / QLP light curves, SIMBAD (Harvard CfA TAP mirror), VizieR (Harvard CfA
    mirror: VSX, SB9, 4XMM-DR14, eRASS1), and arXiv API.

credit:
  observed_by: "ESA Gaia (DPAC, DR4/DR3); NASA TESS (SPOC/TESS-SPOC/QLP); 2MASS; Tycho-2"
  measured_by: "Ricardo Pinho (@rpinho), with AI-assisted Gaia DR4 x TESS ellipsoidal screening and blind CLEAN_ROOM referee verification"
  found_by: "Ricardo Pinho (@rpinho), in response to Skydex hunt ellipsoidal-compact-companions (requested by Tharindu Jayasinghe)"

data:
  survey: "Gaia DR4; Gaia DR3; TESS; 2MASS; Tycho-2"
  release: "Gaia DR4; Gaia DR3; TESS Sectors 17, 27, 67, 77, 85, 104"
  usage_rules: "Public archival data; no proprietary data used. Zenodo archival DOI: https://doi.org/10.5281/zenodo.25243224"

known_check:
  date: "2026-12-15"
  sources:
    - "SIMBAD TAP (Harvard CfA mirror, 30 arcsec cone)"
    - "VizieR (Harvard CfA mirror, 15 arcsec cone: AAVSO VSX, SB9, 4XMM-DR14, eRASS1)"
    - "Gaia DR3 nss_two_body_orbit"
    - "arXiv API (Gaia DR4 IDs, TIC IDs, Tycho-2 IDs, 2MASS IDs)"
    - "macrogrants/skydex (all existing findings/ and ellipsoidal PRs)"
  result: >-
    Zero prior compact-companion, variable-star, X-ray, or literature claims for either candidate.
    SIMBAD lists TYC 4278-433-1 (TIC 435074133) as an unstudied plain star (otype='*', nbref=0) and
    TYC 8418-826-1 (TIC 100518083) as a plain star (otype='*', nbref=3, exclusively RAVE DR4/DR5/DR6
    survey catalog papers). Zero hits in VSX, SB9, 4XMM-DR14, eRASS1, Gaia DR3 NSS, arXiv, or Skydex.

reported_to: "not yet"
---

## Evidence

- **Blind Pipeline Benchmark Recovery:** Screening Gaia DR4 `nss_two_body_orbit` near-circular `SB1` systems ($P \in [0.2, 5.5]\,\mathrm{d}$, $e < 0.15$, $N_{\mathrm{RV,good}} \ge 20$, `significance >= 20`, $G \le 14.5$, $f(M) \ge 0.25\,M_\odot$) against NASA TESS light curves blindly recovered the published dormant neutron-star ellipsoidal candidate `2XMM J125556.57+565846.4` (`Gaia DR4 1577114915964797184` / `TIC 150388416`) with exact J2017.5 conjunction phase lock ($|\Delta\phi| = 0.0022$ cycles over 886 cycles).
- **Tier-1 Candidate 1 — `Gaia DR4 2015106850361339648` (`TIC 435074133` / `TYC 4278-433-1`):**
  - **Coordinates & Astrometry:** $\alpha = 346.53655^\circ$, $\delta = +61.62101^\circ$, $\varpi = 1.208 \pm 0.007\,\mathrm{mas}$ ($d \approx 828\,\mathrm{pc}$), $\mathrm{RUWE} = 1.033$, `contratio = 0.116`.
  - **Gaia DR4 SB1 Orbit:** $P = 4.348244 \pm 0.000103\,\mathrm{d}$, $K_1 = 89.95 \pm 1.73\,\mathrm{km\,s^{-1}}$, $e = 0.0216 \pm 0.0194$, $f(M) = 0.3277\,M_\odot$, $N_{\mathrm{RV,good}} = 35$, `significance = 52.1`, `gof = 2.83`, `conf_spectro_period = 1.0`.
  - **Primary & Companion Mass:** $G = 11.56$, $T_{\mathrm{eff}} = 7466\,\mathrm{K}$, $M_1 = 1.71\,M_\odot$, $R_1 = 3.73\,R_\odot$, `vbroad` $= 56.4 \pm 6.9\,\mathrm{km\,s^{-1}}$ (consistent with near-synchronous rotation $v_{\mathrm{rot}} = 43.4\,\mathrm{km\,s^{-1}}$). Edge-on minimum companion mass is $M_{2,\min}(90^\circ) = 1.50\,M_\odot$ (exceeding the Chandrasekhar limit); at $i = 60^\circ$, $M_2 = 1.86\,M_\odot$ with detached Roche filling $R_1/R_{L1} = 0.58$.
  - **Multi-Sector TESS Stability (2019–2024):** Sector 17 (TESS-SPOC): $A_2 = 0.347\%$ ($\mathrm{SNR} = 109.0$), $A_2/A_1 = 16.7$, $R^2 = 0.927$, $|\Delta\phi| = 0.0019$ cycles under J2017.5 ($0.4\sigma$). Sector 77 (QLP): $A_2 = 0.347\%$ ($\mathrm{SNR} = 89.1$). Sector 85 (QLP): $A_2 = 0.393\%$ ($\mathrm{SNR} = 68.6$). Zero eclipses across 5 years.
- **Tier-1 Candidate 2 — `Gaia DR4 6474877573424271232` (`TIC 100518083` / `TYC 8418-826-1`):**
  - **Coordinates & Astrometry:** $\alpha = 309.10474^\circ$, $\delta = -51.05145^\circ$, $\varpi = 2.888 \pm 0.009\,\mathrm{mas}$ ($d = 346\,\mathrm{pc}$), $\mathrm{RUWE} = 1.033$, `contratio = 0.013` (cleanly isolated).
  - **Gaia DR4 SB1 Orbit:** $P = 2.095898 \pm 0.000014\,\mathrm{d}$, $K_1 = 110.84 \pm 1.26\,\mathrm{km\,s^{-1}}$, $e = 0.0152 \pm 0.0109$, $f(M) = 0.2956\,M_\odot$, $N_{\mathrm{RV,good}} = 33$, `significance = 88.2`, `gof = 4.52`, `conf_spectro_period = 1.0`, `flags = 0`.
  - **Primary & Synchronous Rotation Lock:** Virtually unreddened ($E(B-V) = 0.021$) F8V primary ($G = 11.54$, $M_G = 3.85$) with consistent temperatures across GSP-Phot ($6167\,\mathrm{K}$), RVS ($6250\,\mathrm{K}$), and TIC ($6330\,\mathrm{K}$); $M_1 = 1.16\,M_\odot$, $R_1 = 1.30\,R_\odot$. Gaia DR4 `vbroad` $= 29.8 \pm 3.7\,\mathrm{km\,s^{-1}}$ matches synchronous rotation ($v_{\mathrm{rot}} = 31.4\,\mathrm{km\,s^{-1}}$). Edge-on floor $M_{2,\min}(90^\circ) = 1.17\,M_\odot$; at $i = 60^\circ$, $M_2 = 1.46\,M_\odot$ (detached $R_1/R_{L1} = 0.38$). A normal main-sequence companion with $M_2 \ge 1.17\text{--}1.79\,M_\odot$ would equal or outshine the F8V primary, in tension with the high-S/N `SB1` solution.
  - **Multi-Sector TESS Stability (2020–2026):** Sector 27 (TESS-SPOC): $A_2 = 0.338\%$ ($\mathrm{SNR} = 67.9$); Sector 67 (TESS-SPOC): $A_2 = 0.256\%$ ($\mathrm{SNR} = 72.2$, $A_2/A_1 = 3.02$, $|\Delta\phi| = 0.0085$ cycles under J2017.5); Sector 104 (QLP): $A_2 = 0.180\%$ ($\mathrm{SNR} = 45.1$). Zero eclipses across 6 years.
- **Independent Verification & Archival Release:** Passed an independent blind `CLEAN_ROOM` referee audit (`REFEREE.md`, `VERDICT: ACCEPT`) and 7/7 unit tests (`pytest`). Full code, data tables, and diagnostic plots are archived on GitHub ([rpinho/gaia-dr4-ellipsoidal-ns-2026](https://github.com/rpinho/gaia-dr4-ellipsoidal-ns-2026)) and Zenodo ([10.5281/zenodo.25243224](https://doi.org/10.5281/zenodo.25243224)).

## Caveats & Required Follow-Up

- **Candidates Only (Spectroscopic SB2 Check Required):** Gaia RVS covers only the narrow Ca II triplet ($845\text{--}872\,\mathrm{nm}$), where a hot, rapidly rotating A/F star or stripped-star companion can have broad, shallow lines missed by the `SB1` pipeline. High-resolution optical spectroscopy ($400\text{--}700\,\mathrm{nm}$) at orbital quadrature is the decisive test for both bright ($G = 11.5$) targets.
- **Gaia DR4 Quality Flag Note:** `Gaia DR4 2015106850361339648` carries `flags = 335544320` in `gaiadr4.nss_two_body_orbit` (whereas `6474877573424271232` has `flags = 0`), though its `conf_spectro_period = 1.0`, `RUWE = 1.033`, and 5-year TESS phase lock confirm the orbit is real.
