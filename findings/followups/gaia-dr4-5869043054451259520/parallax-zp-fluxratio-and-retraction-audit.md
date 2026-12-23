---
parent: gaia-dr4-5869043054451259520
id: parallax-zp-fluxratio-and-retraction-audit
title: "Refuted: Gaia DR4 parallax ZP bias reveals 5.4σ luminous companion (nss_masses fluxratio = 0.13); Zenodo retracted"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Both cited Zenodo DOIs were retracted on 2026-12-21. Independent fit to 1,055 raw Gaia DR4 AL CCDs + 40 RVs shows omitting DR4's −0.0644 mas parallax bias created a fake 'dark' r = 1.00; ZP-corrected r = 0.795 (5.4σ luminous, matching nss_masses fluxratio = 0.130 ± 0.025)."
images:
  figure: findings/followups/gaia-dr4-5869043054451259520/assets/parallax-zp-fluxratio-and-retraction-audit/diagnostic.webp
  figure_caption: "Top-left & Top-center: Joint fit to 40 raw Gaia DR4 epoch RVs and 1,055 AL CCD astrometric observations (P = 1520.2 d, e = 0.397, next periastron 2027-01-07 ± 16 d). Top-right: Smoking gun — applying Gaia DR4's −0.0644 mas parallax bias drops r = a0/a1 from 1.000 to 0.795 ± 0.038 (5.4σ luminous, matching an inner 2×1.4 Msun F+F pair). Bottom-left: Uncalibrated vs calibrated log g (M1 = 1.65 Msun). Bottom-center: SkyMapper DR4 UV colors vs 89 matched local giants. Bottom-right: Clean SB1 RVS Ca II spectrum and 9.2\" TESS contact-binary blend."
evidence:
  - label: "Zenodo retraction & parallax ZP smoking gun"
    value: "Both Zenodo DOIs (25105725 & 24785335) return HTTP 410 retracted on 2026-12-21. Joint fit to 1,055 raw Gaia DR4 AL CCDs + 40 RVs confirms a real orbit (P = 1520.2 ± 8.6 d, e = 0.397, i = 72.99°, chi2/dof = 0.868), but applying Gaia DR4's published tentative_parallax_bias = −0.06438 mas (varpi 0.249 → 0.313 mas, d 4.02 → 3.19 kpc) drops r = a0/a1 from 1.000 ± 0.039 to 0.795 ± 0.038 (5.4σ luminous). ESA's gaiadr4.nss_masses independently detects fluxratio = 0.1302 (+0.0254/-0.0251) (5.2σ luminous)."
  - label: "Calibrated host mass & inner F+F binary match"
    value: "The cited Teff = 4853 K, log g = 2.7 are uncalibrated GSP-Spec RVS values (not GSP-Phot). Both calibrated GSP-Spec (log g = 2.185) and GSP-Phot MARCS/FLAME (log g = 2.201, L = 128 Lsun, R = 16.8 Rsun) give M1 = 1.65 ± 0.12 Msun, lowering M2 from 3.70 to 2.77 ± 0.17 Msun. SkyMapper DR4 UV colors vs 89 local giants (Delta(u−g) = −0.04 ± 0.07, Delta(v−g) = −0.15 ± 0.09) match an inner binary of two ~1.4 Msun F-type stars (l_G ~ 0.10–0.15, r ~ 0.80–0.86)."
  - label: "Periastron ephemeris & TESS deblending"
    value: "Verified Gaia DR4 t_periastron uses J2017.5 TCB (chi2 = 41.6 vs 5324 for J2016.0), placing next periastron at 2027-01-07 ± 16 d. The 25 ppt, P = 0.1511 d TESS QLP signal is 100% aperture contamination from the 9.2\" neighbor Gaia DR4 5869043058802290688 (vari_eclipsing_binary, P_orb = 0.30216 d)."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with pyarrow --with requests python3 findings/followups/gaia-dr4-5869043054451259520/code/parallax-zp-fluxratio-and-retraction-audit/audit.py"
  data_inputs: "Live ESA Gaia DR4 TAP & CDN77 VOParquet (EpochAstrometryGoldenSample, RvsEpochParametersSingle, NssTwoBodyOrbit, NssMasses, ApRvs, ApXp, EpochPhotometry), SkyMapper DR4 TAP (target + 89 local giants), TESS QLP light curves, and Zenodo API."
  files:
    - path: findings/followups/gaia-dr4-5869043054451259520/code/parallax-zp-fluxratio-and-retraction-audit/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/gaia-dr4-5869043054451259520/code/parallax-zp-fluxratio-and-retraction-audit/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

**Verdict: REFUTED** (as a dark ~3.7 M☉ lower mass-gap black hole candidate; both source Zenodo records were also **retracted by the author on 2026-12-21**).

---

## Executive Summary

1. **Author Retraction Verified Live:** Both Zenodo records cited by the Skydex entry (`doi:10.5281/zenodo.25105725` v2 and `doi:10.5281/zenodo.24785335` v1.0.1) return HTTP 410 tombstones (`removal_reason: "retracted"`, `removal_date: 2026-12-21T14:04Z`).
2. **Smoking Gun — Omitted Gaia DR4 Parallax Zero-Point Bias Creates a Spurious "Dark" Companion:**
   - Our independent 14-parameter joint Keplerian fit to all **1,055 raw Gaia DR4 AL CCD astrometric observations** (`EpochAstrometryGoldenSample`, 126 NSS transits, 1,954 d baseline) plus **40 raw Gaia DR4 epoch RVs** (`RvsEpochParametersSingle`, 1,852 d baseline) confirms that the **orbit itself is clean and real**: $P = 1520.2 \pm 8.6\ \text{d}$, $e = 0.397 \pm 0.014$, $i = 72.99^\circ \pm 0.65^\circ$, $K_1 = 19.85 \pm 0.47\ \text{km s}^{-1}$, $\gamma = -41.59 \pm 0.30\ \text{km s}^{-1}$, $a_0 = 0.6620 \pm 0.0089\ \text{mas}$, $\chi^2 = 938.2 / 1081\ \text{dof}$ ($\chi^2_\nu = 0.868$, astrometric RMS $= 0.097\ \text{mas}$, RV RMS $= 2.26\ \text{km s}^{-1}$).
   - From RV + inclination, $a_1 = 2.663 \pm 0.066\ \text{AU}$ and $f(M) = 0.953 \pm 0.067\ M_\odot$ ($f(M)/\sin^3 i = 1.090 \pm 0.077\ M_\odot$).
   - **Without** applying Gaia DR4's published parallax zero-point bias (`tentative_parallax_bias = -0.06438 mas`, Lindegren et al. 2026), raw $\varpi_{\rm raw} = 0.2490 \pm 0.0067\ \text{mas}$ ($d = 4.02\ \text{kpc}$) yields $a_{0,\rm raw} = 2.658 \pm 0.080\ \text{AU}$ and **$r_{\rm raw} = a_0 / a_1 = 1.000 \pm 0.039$** — reproducing the Skydex claim ($r = 0.998 \pm 0.044$) and creating the illusion of a dark companion ($r = 1$).
   - **With** Gaia DR4's official correction ($\varpi_{\rm corr} = \varpi_{\rm raw} - \text{bias} = 0.3134 \pm 0.012\ \text{mas}$, $d_{\rm corr} = 3.19\ \text{kpc}$, independently corroborated by `GSP-Phot MARCS` $d = 3.00 \pm 0.05\ \text{kpc}$), the photocenter semi-major axis shrinks by 20.5% to $a_{0,\rm corr} = 2.112 \pm 0.086\ \text{AU}$, yielding **$r_{\rm corr} = a_0 / a_1 = 0.795 \pm 0.038$** — a **$5.4\sigma$ deficit below dark ($r = 1$)**.
   - **Direct Gaia DR4 Confirmation:** Gaia DR4's own `gaiadr4.nss_masses` table (`ORBITAL_SB1_M1`, reverse-engineered implied $\varpi = 0.308\ \text{mas}$) explicitly measures a **$5.2\sigma$ luminous companion**: **`fluxratio = F2/F1 = 0.1302 (+0.0254 / -0.0251)`** in Gaia $G$-band.
3. **Host Giant Mass Overestimated by $\sim 2\times$ (Uncalibrated vs. Calibrated $\log g$):**
   - The Skydex entry attributes $T_{\rm eff} = 4853\ \text{K}, \log g = 2.7$ to "GSP-Phot" and adopts $M_1 = 3.12\ M_\odot$. In `gaiadr4.ap_rvs`, these are actually **uncalibrated `GSP-Spec` RVS values** (`teff_gspspec = 4853.0 K`, `logg_gspspec = 2.700`, `[M/H] = +0.32`), which drove `FLAME_spec` (`mass_flame_spec = 2.94 M☉`) into an unphysical model (`teff_flame_model_spec = 6401 K`).
   - Both **calibrated `GSP-Spec`** (`logg_gspspec_calib = 2.185 ± 0.012`, `Teff_calib = 4912 K`) and **actual `GSP-Phot MARCS` / `FLAME`** (`ApXp`: `Teff = 4750 K`, `logg = 2.201 ± 0.027`, `[M/H] = -0.36`, $A_V = 1.50$, $d = 3.00\ \text{kpc}$, $L = 128\ L_\odot$, $R = 16.8\ R_\odot$, age $1.74\ \text{Gyr}$) converge on **$M_1 = 1.65 \pm 0.12\ M_\odot$** (an evolved intermediate-mass bright giant, $\sim 1.1\ \text{mag}$ brighter than the red clump at $M_{K_s} = -2.73$, $M_G = -0.42$ for $d_{\rm corr} = 3.19\ \text{kpc}$, where $g = GM_1/R^2$ independently yields $\log g = 2.20\text{--}2.26$).
   - With $M_1 = 1.65 \pm 0.20\ M_\odot$, the companion mass drops from $3.70\ M_\odot$ to **$M_2 = 2.77 \pm 0.17\ M_\odot$** (range $2.26\text{--}3.02\ M_\odot$ for $M_1 = 1.0\text{--}2.0\ M_\odot$).
4. **Hierarchical Inner MS+MS Binary Explains All Data:**
   - Using **SkyMapper DR4** ($u=16.774, v=16.284, g=14.052, r=13.224, i=12.563, z=12.174$) against **$N = 89$ local reddened giants** within $0.25^\circ$ matched in $(g-r, r-i, i-z)$, we measure $\Delta(u-g) = -0.042 \pm 0.072\ \text{mag}$ ($-0.6\sigma$) and $\Delta(v-g) = -0.152 \pm 0.091\ \text{mag}$ ($-1.7\sigma$).
   - This **rules out a single $2.8\text{--}3.7\ M_\odot$ B9/A0 MS companion** ($l_G = 0.57\text{--}1.31$, $\Delta(u-g) = -1.5\text{ to }-2.0\ \text{mag}$, excluded at $>15\sigma$).
   - However, a **hierarchical inner MS+MS binary of two $\sim 1.4\ M_\odot$ F-type stars** ($M_{\rm tot} \approx 2.8\ M_\odot$, near turnoff at the $\sim 1.7\ \text{Gyr}$ system age, $T_{\rm eff} \approx 6300\text{--}6600\ \text{K}$) naturally produces $l_G \approx 0.10\text{--}0.15$ ($r \approx 0.80\text{--}0.86$, matching both $r_{\rm corr} = 0.795 \pm 0.038$ and `NssMasses` `fluxratio = 0.130 ± 0.025`), modest blue colors $\Delta(u-g) \approx -0.2\ \text{mag}$ / $\Delta(v-g) \approx -0.15\ \text{mag}$ (matching SkyMapper), clean single-lined Ca II triplet RVS spectra, zero X-ray detections (XMM, Chandra, Swift, ROSAT), and dynamical stability for any $P_{\rm in} \lesssim 150\ \text{d}$ ($q_{\rm peri} \approx 2.7\ \text{AU}$).
5. **Periastron Ephemeris & TESS Contaminant Deblending:**
   - Verified directly against the 40 raw epoch RVs: Gaia DR4 `t_periastron` uses **J2017.5 TCB (`JD 2457936.875`)** ($\chi^2 = 41.6$, vs. $5324$ for J2016.0). Our joint fit predicts next periastron on **2027-01-07 ± 16 d** (`JD 2461412.6 ± 16.2`, consistent with the Skydex date `2027-01-12`), with RV descending from $-24.1\ \text{km s}^{-1}$ (2026-12-15) through $-27.9\ \text{km s}^{-1}$ (2027-01-07) to $-38.2\ \text{km s}^{-1}$ (2027-03-01).
   - **TESS QLP Sectors 11, 38, 65** (TIC 315949417) show a coherent $25\ \text{ppt}$, $P = 0.1511\ \text{d}$ oscillation — proven to be **100% aperture contamination** from the $9.2''$ neighbor `Gaia DR4 5869043058802290688` ($G = 15.03$, `vari_eclipsing_binary` contact binary with $P_{\rm orb} = 0.30216\ \text{d}$, $P/2 = 0.15108\ \text{d}$). Gaia DR4 `EpochPhot` of our target itself shows only slow $7.8\ \text{mmag}$ $G$-band scatter ($\text{BP}/\text{RP}$ RMS ratio $= 2.77$, $\text{Abbe} = 0.189$).

---

## Key Audit Numbers

| Quantity | Skydex Claim | Independent Audit (Live Archives) |
|---|---|---|
| Zenodo `25105725` / `24785335` | Active v2 (2026-12-11) | **HTTP 410 RETRACTED (2026-12-21T14:04Z)** |
| Joint Orbit ($P$, $e$, $i$) | $1517.4\ \text{d}$, $0.404$ | $1520.2 \pm 8.6\ \text{d}$, $0.397 \pm 0.014$, $72.99^\circ \pm 0.65^\circ$ |
| Raw vs. ZP-Corrected Parallax | $0.247\ \text{mas}$ (raw only) | Raw $0.2490 \pm 0.0067$ → **ZP-corr $0.3134 \pm 0.012\ \text{mas}$** (`bias = -0.0644 mas`) |
| Photocenter Ratio $r = a_0 / a_1$ | $0.998 \pm 0.044$ ("dark") | Raw $1.000 \pm 0.039$ → **ZP-corr $0.795 \pm 0.038$ ($5.4\sigma$ luminous)** |
| Gaia DR4 `nss_masses` `fluxratio` | Not reported | **$0.1302 (+0.0254 / -0.0251)$ ($5.2\sigma$ non-zero)** |
| Giant Gravity & Mass $M_1$ | $\log g = 2.7$ ("GSP-Phot"), $3.12\ M_\odot$ | Calib $\log g = 2.185$, GSP-Phot $\log g = 2.201$ → **$1.65 \pm 0.12\ M_\odot$** |
| Companion Mass $M_2$ | $3.70\ M_\odot$ (3.36–4.01) | **$2.77 \pm 0.17\ M_\odot$** ($2.26\text{--}3.02\ M_\odot$ for $M_1 = 1.0\text{--}2.0\ M_\odot$) |
| SkyMapper Blue Excess ($N=89$) | Not tested | $\Delta(u-g) = -0.04 \pm 0.07$, $\Delta(v-g) = -0.15 \pm 0.09\ \text{mag}$ (allows $2\times 1.4\ M_\odot$ pair) |
| Next Periastron | `2027-01-12` | **`2027-01-07 ± 16 d`** (J2017.5 TCB confirmed) |
| Archival X-ray / GALAH / DR4 BH | — | 0 matches in XMM, Chandra, Swift, ROSAT, GALAH DR3/4, DR4 `bh_two_body_orbit` |

---
