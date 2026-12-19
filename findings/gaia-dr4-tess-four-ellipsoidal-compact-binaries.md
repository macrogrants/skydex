---
id: gaia-dr4-tess-four-ellipsoidal-compact-binaries
name: "Gaia DR4 3719202126535830912 (+ 3 New Gaia DR4/TESS Ellipsoidal Compact Binaries)"
short_description: "Gaia DR4 + TESS census recovers Gaia BH4 and finds 4 new non-eclipsing ellipsoidal compact binaries (38.7 pc K2V)"
claim: "An all-sky search of ESA Gaia DR4 (gaiadr4.nss_two_body_orbit) for short-period (P=0.2-50 d), high-mass-function (f(M)>=0.15 Msun) single-lined spectroscopic binaries around dereddened main-sequence dwarfs (M_G,0>=3.2, (BP-RP)_0>=0.55, plx/sigma>=10, catalog q_min>=1.05) yields N=85 dark-companion dwarfs (70 = 82.4% new in Gaia DR4). Our blind pipeline automatically recovers the close black-hole binary Gaia BH4 (Gaia DR4 6081751760764752640) at rank #2 in catalog q_min (29.7 sigma across 8 TESS sectors; Doppler beaming +0.354 +/- 0.072% vs +0.322% predicted; Bayesian isotropic-cos(i) mass M2=10.94 [8.68-15.62] Msun) and exposes a QLP KSPSAP_FLUX detrending trap that erases ellipsoidal waves. Auditing all 27 short-period (P<=5.0 d) systems across multi-sector NASA TESS photometry, 8 VizieR catalogs, and OpenAlex uncovers four previously unrecognized, non-eclipsing, RV-conjunction-phase-locked ellipsoidal dark-companion binaries: Gaia DR4 5681039691521742592 (G5V at 361.7 pc, exact fixed P_Gaia=1.158180 d, M2=1.14 [1.03-1.34] Msun, 22.7 sigma across 4 TESS sectors, eRASS1 L_X=1.68e30 erg/s), Gaia DR4 2061264039276344064 (F8V at 673.7 pc, phase-agnostic P_TESS=1.434282 d, M2=1.32 [1.19-1.55] Msun, 33.6 sigma across 7 TESS sectors, non-circular dphi=+0.0113 cycles), Gaia DR4 3719202126535830912 (TYC 0306-00079-1, bright G=9.15 K2V dwarf at 38.7 pc, exact fixed P_Gaia=0.661605 d, M2=1.07 [0.93-1.41] Msun, 44.4 sigma across 2 deduplicated TESS sectors, eRASS1 L_X=7.26e29 erg/s, Gaia DR4 JerkColour outer tertiary, prograde Mardling-Aarseth inner-triple fill 1.13>1), and Gaia DR4 694268892029758080 (F8V at 480.1 pc, exact fixed P_Gaia=2.462017 d, M2,min=1.34 Msun, 4.5 sigma across 6 TESS sectors, photospheric GALEX UV, reaching M2=2.71 [1.73-4.34] Msun if binary, with transparent evaluation of the detached inner K+K triple and Gaia vbroad=27.7 km/s tension)."
claim_type: new discovery
kind: ellipsoidal-compact-object-binaries
uat:
  - "Compact objects"
  - "Close binary stars"
  - "Ellipsoidal variable stars"
  - "White dwarf stars"
  - "Neutron stars"
  - "Stellar mass black holes"
moving: false
hunt: ellipsoidal-compact-companions

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-tess-four-ellipsoidal-compact-binaries/figure.webp"
  figure_caption: "Top (a-f): Multi-sector spot-free NASA TESS light curves folded on the exact ESA Gaia DR4 J2017.5 RV-conjunction ephemeris (phi=0.0 superior conjunction viewing the cooler L1 nose, phi=0.5 inferior conjunction) for blind control Gaia BH4 (29.7 sigma, 8 sectors) and four newly discovered non-eclipsing ellipsoidal compact-companion binaries: DR4 5681039691521742592 (22.7 sigma at fixed P_Gaia), DR4 2061264039276344064 (33.6 sigma at phase-agnostic P_TESS), DR4 3719202126535830912 (44.4 sigma at fixed P_Gaia, 38.7 pc), and DR4 694268892029758080 (4.5 sigma at fixed P_Gaia), plus median-centered post-ellipsoidal residuals showing zero narrow eclipses. Bottom (a-c): Multi-year TESS c2 stability (2019-2026), dereddened Gaia CMD single-MS companion veto, and Bayesian isotropic-cos(i) Roche-ellipsoidal companion mass posteriors."

coords:
  ra_deg: 200.193655
  dec_deg: 7.024279
  epoch_mjd: 57936.375

identifiers:
  - "Gaia DR4 3719202126535830912"
  - "Gaia DR4 5681039691521742592"
  - "Gaia DR4 2061264039276344064"
  - "Gaia DR4 694268892029758080"
  - "TIC 390726303"
  - "TIC 432130617"
  - "TIC 11928794"
  - "TIC 172530818"

batch_count: 4

summary_rows:
  - label: All-sky Gaia DR4 dwarf census
    value: "N = 85 SB1/AstroSpectroSB1 systems (q_min >= 1.05; 70 NEW in DR4 = 82.4%); 27 audited in TESS (P <= 5.0 d)"
  - label: Blind positive control
    value: "Gaia BH4 (6081751760764752640): rank #2 in q_min, 29.7 sigma (8 sectors), beaming +0.354 +/- 0.072%, M2 = 10.94 [8.68-15.62] Msun"
  - label: Nearest compact triple (38.7 pc)
    value: "Gaia DR4 3719202126535830912 (K2V, G=9.15, P=0.661605 d): 44.4 sigma fixed P, M2=1.07 [0.93-1.41] Msun, MA01 prograde fill 1.13>1, JerkColour outer 3rd body"
  - label: Ultra-massive WD/NS candidates
    value: "DR4 5681039691521742592 (G5V, 22.7 sigma fixed P, M2=1.14 [1.03-1.34] Msun, eRASS1 1.68e30 erg/s) & DR4 2061264039276344064 (F8V, 33.6 sigma, M2=1.32 [1.19-1.55] Msun)"
  - label: Mass-gap / triple testbed
    value: "DR4 694268892029758080 (F8V, M2,min=1.34 Msun, 4.5 sigma fixed P, M2=2.71 [1.73-4.34] Msun if binary; open to detached K+K triple)"
  - label: Archival preprint DOI
    value: "10.5281/zenodo.25423941"

links:
  - label: "Zenodo Preprint, Tables & Reproduction Code (DOI: 10.5281/zenodo.25423941)"
    url: "https://doi.org/10.5281/zenodo.25423941"
  - label: "ESA Gaia DR4 Archive"
    url: "https://gea.esac.esa.int/archive/"
  - label: "MAST TESS Archive"
    url: "https://mast.stsci.edu/"

reproduce:
  command: "python3 findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/reproduce.py
      label: Zero-network pure-stdlib verification script
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/allsky_ms_dark_85.csv
      label: All-sky Gaia DR4 main-sequence dark-companion dwarf census (N=85, 70 new in DR4)
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/four_ellipsoidal_discoveries.csv
      label: Full orbital, TESS harmonic, Bayesian isotropic-cos(i) mass, and MA01 parameters (BH4 + 4 new)
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/multisector_tess_c2.csv
      label: Deduplicated per-sector TESS c2, s2, and A1 harmonic ledger across 2019-2026
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/binned_phase_curves.csv
      label: 50-bin spot-free TESS phase curves and post-ellipsoidal residuals
    - path: findings/code/gaia-dr4-tess-four-ellipsoidal-compact-binaries/summary.json
      label: Structured census funnel and five-system verification summary
---

## Summary

We conduct an all-sky search of ESA Gaia DR4 (`gaiadr4.nss_two_body_orbit`) for short-period ($P = 0.20$--$50$\,d), high-mass-function ($f(M) \ge 0.15\,M_\odot$) single-lined spectroscopic binaries around dereddened main-sequence dwarfs ($M_{G,0} \ge 3.2$, $(B_P - R_P)_0 \ge 0.55$, $\varpi/\sigma_\varpi \ge 10$, uniform catalog $q_{\min,\mathrm{cat}} \ge 1.05$). This blind funnel yields **$N = 85$** `SB1`/`AstroSpectroSB1` dark-companion dwarfs (**70 = 82.4% newly discovered in Gaia DR4**), automatically recovers the close black-hole binary **Gaia BH4** (`Gaia DR4 6081751760764752640`) at rank #2 in catalog $q_{\min}$, and uncovers a critical QLP `KSPSAP_FLUX` detrending trap that suppresses smooth sinusoidal ellipsoidal signals (requiring raw `SAP_FLUX` with gentle per-sector polynomial detrending for QLP sectors).

Auditing all **27** short-period ($P \le 5.0$\,d) systems across deduplicated multi-sector NASA TESS photometry (`SPOC`/`TESS-SPOC` `PDCSAP_FLUX` + `QLP` `SAP_FLUX`), eight VizieR catalogs (`VSX`, `TESS EB`, `ASAS-SN`, `SB9`, `2RXS`, `eRASS1`, `GALEX`, `LAMOST`), and OpenAlex eliminates known eclipsers (`CoRoT 205946335`), grazing eclipsers, and spotted twins while confirming **four previously unrecognized, non-eclipsing, RV-conjunction-phase-locked ellipsoidal dark-companion binaries**.

## Blind Positive Control & Four Newly Discovered Systems

| System (SpT, $d$, $G$) | $P_{\mathrm{use}}$ (d) [Mode] | $f(M)$ ($M_\odot$) | $M_{2,\min} \to M_2$ [16--84\%] ($M_\odot$) | TESS $c_2$ [S/N, $N_{\mathrm{sec}}$] | $\Delta\phi_{\mathrm{ell}}$ (cyc) | MA01 Pro / Ret $f_{\mathrm{in},\min}$ | X-ray / UV / Accel |
| :--- | :--- | ---: | :---: | :---: | ---: | :---: | :--- |
| **Gaia BH4** (F8V, 808 pc, 13.43) | 1.877724 [TESS $A_2$] | 6.2514 | 8.32 $\to$ **10.94** [8.68--15.62] | $-0.514\%$ [29.7$\sigma$, 8] | $+0.0320$ | **1.22** / 0.85 | Undet.\ eRASS1; beaming $+0.354\pm0.072\%$ |
| **DR4 5681039691521742592** (G5V, 362 pc, 12.95) | 1.158180 [Fixed Gaia] | 0.2928 | 1.05 $\to$ **1.14** [1.03--1.34] | $-0.898\%$ [22.7$\sigma$, 4] | $-0.0084$ | 0.86 / 0.60 | eRASS1 $1.68\times 10^{30}$\,erg/s |
| **DR4 2061264039276344064** (F8V, 674 pc, 13.11) | 1.434282 [TESS $A_2$] | 0.3249 | 1.22 $\to$ **1.32** [1.19--1.55] | $-0.874\%$ [33.6$\sigma$, 7] | $+0.0113$ | 0.87 / 0.61 | Outside eRASS1-DE ($l=76^\circ$); 0/8 VizieR |
| **DR4 3719202126535830912** (K2V, **38.7 pc**, **9.15**) | 0.661605 [Fixed Gaia] | 0.2497 | 0.90 $\to$ **1.07** [0.93--1.41] | $-0.892\%$ [44.4$\sigma$, 2] | $-0.0311$ | **1.13** / 0.79 | eRASS1 $7.26\times 10^{29}$; GALEX; `JerkColour` |
| **DR4 694268892029758080** (F8V, 480 pc, 12.33) | 2.462017 [Fixed Gaia] | 0.3439 | 1.34 $\to$ **2.71** [1.73--4.34]* | $-0.075\%$ [4.5$\sigma$, 6] | $+0.0281$ | 0.61 / 0.42 | Photospheric GALEX; beaming $+0.158\pm0.046\%$ |

## Key Verification Diagnostics & Transparent Caveats

- **Non-circular phase locking & unbiased Bayesian posteriors:** Three discoveries (`5681`, `3719`, `6942`) are reported at exact fixed $P_{\mathrm{Gaia}}$ with zero free parameters; `Gaia BH4` and `2061` use a strictly phase-agnostic OLS $A_2 = \sqrt{c_2^2 + s_2^2}$ periodogram blind to Gaia $T_p$ and $\omega_1$. Companion masses use 60,000-draw Bayesian importance sampling under an exact isotropic $\cos i \sim U[0,1]$ prior plus the Gomel et al. (2021) finite-Roche-filling correction $C(f)$.
- **Double veto on `3719202126535830912` ($38.7$\,pc, $G=9.15$):** Single-MS companion brightening ($+1.14$\,mag vs $+0.15$\,mag obs) is excluded; prograde Mardling--Aarseth (2001) stability caps any inner M+M binary at $P_{\mathrm{in}} \le 3.06$\,h ($f_{\mathrm{in},\min} = 1.13 > 1$, strictly overcontact), while even an extreme retrograde inner binary ($P_{\mathrm{in}} \le 5.22$\,h, $f_{\mathrm{in},\min} = 0.79$) lies below the $5.3$\,h empirical contact cutoff and is disfavored by the $<0.25\%$ TESS high-frequency upper limit. Strong $4.4$--$6.5\%$ starspots drive $3f/4f$ residual ripples ($c_3 = -0.185\%$, $A_4/A_2 = 0.105$) while the $2f$ wave remains locked across a $0.67$-cycle spot-phase drift.
- **Persistent $c_1$ & crowding on `2061264039276344064`:** Located at $b=+1.60^\circ$ ($C_{\mathrm{TIC}} = 0.480$, $\pm 12\%$ dilution error propagated), `2061` matches Gaia's RV period to $0.006\%$ ($+2.40\sigma$) and lands in phase with J2017.5 conjunction ($\Delta\phi_{\mathrm{ell}} = +0.0113$). Per-sector $s_1$ is spot-dominated ($+0.127 \pm 0.165\%$, null beaming), and per-sector $c_1 = -0.451 \pm 0.082\%$ is negative in $7/7$ sectors (same sign as $L_1$-nose gravity darkening, warranting spectroscopic check for active longitude or subtle grazing/irradiation asymmetry).
- **Mass-gap vs. detached K+K triple & $v_{\mathrm{broad}}$ tension on `694268892029758080`:** While $M_{2,\min} = 1.34\,M_\odot$ and $c_2 = -0.075\%$ yield $M_2 = 2.71\,[1.73\text{--}4.34]\,M_\odot$ ($i = 40.9^\circ$) if binary, prograde MA01 stability permits a detached $0.67 + 0.67\,M_\odot$ K+K triple ($P_{\mathrm{in}} \le 11.4$\,h, $f_{\mathrm{in},\min} = 0.61$), and Gaia DR3 RVS $v_{\mathrm{broad}} = 27.7$\,km/s exceeds $v_{\mathrm{sync}}\sin i \approx 15$\,km/s at $41^\circ$. Two quadrature $R \gtrsim 25{,}000$ optical/NIR spectra will immediately separate a mass-gap NS/BH, a higher-inclination Chandrasekhar WD/NS, and a detached K+K triple.

**Archival Preprint & Data:** Zenodo DOI [`10.5281/zenodo.25423941`](https://doi.org/10.5281/zenodo.25423941) (full-length manuscript staged for peer-reviewed journal submission).
