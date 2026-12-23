---
parent: gaia-dr4-4037665327298357120
id: raw-al-astrometry-and-lens-mass-audit
title: "Raw Gaia DR4 AL astrometry confirms 6.28σ microlens deflection, but parallax directly weighs M_L = 0.55 Msun (refutes BH)"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Raw Gaia DR4 epoch photometry/astrometry (381 AL CCDs, 20 nearby controls) + SkyMapper DR4 confirm a genuine 6.28σ astrometric microlens (theta_E = 0.789 ± 0.126 mas) with >12σ parallax (|pi_E| = 0.179), weighing M_L = 0.55 (+0.17/-0.10) Msun and ruling out a BH at 4.8–17.5σ."
images:
  figure: findings/followups/gaia-dr4-4037665327298357120/assets/raw-al-astrometry-and-lens-mass-audit/diagnostic.webp
  figure_caption: "Top-left: Gaia DR4 G + SkyMapper DR4 u,v,g,r,i,z light curve filling Gaia's 135-day post-peak gap, fit with annual-parallax PSPL (|pi_E|=0.179, chi2=43.8/49). Top-right: Raw Gaia DR4 AL astrometry residuals showing the 6.28σ S-curve deflection (theta_E=0.789±0.126 mas). Bottom-left: Empirical null test across 20 matched nearby Gaia DR4 stars and alternative systematic models. Bottom-right: Exact coupled joint profile likelihood over lens mass M_L."
evidence:
  - label: "Real 6.28σ astrometric microlens + SkyMapper"
    value: "Raw Gaia DR4 DataLink AL astrometry (381 CCDs, 43 transits) reproduces gaia_source to 1e-5 mas and detects theta_E = 0.789 ± 0.126 mas at 6.28σ (Delta chi2 = 39.45; LOTO min 5.48σ, LVPO min 5.02σ; 20 nearby DR4 controls have max 1D Delta chi2 = 5.28, SNR max +1.33σ). SkyMapper DR4 (object 208408469, 39 epochs) independently catches the 2019 May–July decay inside Gaia's 135-day gap."
  - label: "Exact lens mass rules out isolated BH"
    value: "Annual parallax (pi_E,N = −0.177, pi_E,E = −0.025, |pi_E| = 0.179, >12σ; already in gaiadr4.vari_microlensing) collapses Gaia G chi2 from 471.7 to 43.8/49 with f_s = 0.99–1.00. Directly combining theta_E and pi_E yields M_L = 0.55 (+0.17/-0.10) Msun (0.54 ± 0.09 unblended), excluding a 3 Msun BH at 4.78–14.7σ and a 5 Msun BH at 5.77–17.5σ. An ordinary 0.55 Msun M0V dwarf at ~1.9 kpc (G ~ 19.8, 2.9% flux) fits naturally."
  - label: "Card & Zenodo 25018728 discrepancies"
    value: "Already solved in ESA gaiadr4.vari_microlensing (paczynski3_einstein_radius = 0.695 ± 0.128 mas, 5.44σ); Zenodo's '6.13σ' matches sqrt(paczynski3_chi2) = sqrt(37.635) = 6.135 rather than detection SNR. Actual nbrs5 = 6 (not 0; closest 3.88\"), and true t_E = 111.3 d, u_0 = +0.325 (not synthetic 120.0 d, 0.350)."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with pyarrow --with requests python3 findings/followups/gaia-dr4-4037665327298357120/code/raw-al-astrometry-and-lens-mass-audit/audit.py"
  data_inputs: "Live ESA Gaia DR4 TAP, CDN77 VOParquet (EpochPhotometry, VariMicrolensing, GaiaSource), ESA DataLink EPOCH_ASTROMETRY (target + 20 matched nearby controls), SkyMapper DR4 TAP (object 208408469), and Zenodo 25018728."
  files:
    - path: findings/followups/gaia-dr4-4037665327298357120/code/raw-al-astrometry-and-lens-mass-audit/audit.py
      label: "End-to-end live-archive forensic audit and verification script"
    - path: findings/followups/gaia-dr4-4037665327298357120/code/raw-al-astrometry-and-lens-mass-audit/results.json
      label: "Machine-readable verified measurements, control tests, and archive outputs"
---

**Verdict: REFUTED** *(as an isolated stellar-mass black hole / dark compact-remnant candidate; the underlying Gaia DR4 astrometric + photometric microlensing event is **genuine**, but directly measures a low-mass $M_L = 0.55\,M_\odot$ M-dwarf or white dwarf lens, excluding a stellar-mass black hole at $4.8\sigma\text{--}17.5\sigma$).*

---

## Executive Summary

An independent archival forensic audit of **Gaia DR4 4037665327298357120** ($\alpha = 274.1068855^\circ$, $\delta = -37.1486715^\circ$; $\ell = 355.973^\circ$, $b = -9.638^\circ$; $G = 15.972$, $T_{\rm eff} = 5247\,\mathrm{K}$, $\log g = 3.76$ subgiant at $D_S \approx 2.6\text{--}2.8\,\mathrm{kpc}$) using live public archive data from **ESA Gaia DR4 TAP**, **Gaia DR4 CDN77 VOParquet** (`EpochPhotometry`, `VariMicrolensing`, `VariEpochFlags`, `VariSummary`, `SpuriousSignal`, `GaiaSource`), **ESA Gaia DR4 DataLink `EPOCH_ASTROMETRY`** (raw CCD-level AL astrometry for both the target and 20 matched nearby control stars), **SkyMapper DR4 TAP** (`dr4.photometry`, object `208408469`), and **Zenodo 25018728** (`paper16_joint_microlens_bh.tex`) reaches a decisive two-part conclusion:

1. **The photometric + astrometric microlensing signal is 100% REAL.**
   - Raw Gaia DR4 epoch photometry (49 $G$, 47 $BP$, 47 $RP$ transits) exhibits a textbook $+1.22\,\mathrm{mag}$ brightening peaking near $t_0 = \mathrm{MJD}\;58574.5$ (2019 March 31). Independent ground-based **SkyMapper DR4** photometry (`object_id = 208408469`, 39 clean epochs in $u,v,g,r,i,z$) caught the exact 2019 May–July decay ($\Delta g = -0.96$, $\Delta r = -0.90$, $\Delta i = -0.88$, $\Delta z = -0.86$ at MJD 58610.7; $\Delta i = -0.26$ at MJD 58684.6) directly inside Gaia's 135-day post-peak data gap.
   - Raw Gaia DR4 AL epoch astrometry (381 used CCD observations across 43 transits, reproducing `gaia_source` `astrometric_chi2_al = 428.49`, $\varpi = 0.30685\,\mathrm{mas}$, and proper motion to $10^{-5}\,\mathrm{mas}$) reveals a genuine **$6.28\sigma$ ($\Delta\chi^2 = 39.45$) astrometric microlensing deflection** with $\theta_E = 0.789 \pm 0.126\,\mathrm{mas}$, reducing $\chi^2/\mathrm{dof}$ from $1.140$ to $1.037$.
   - The astrometric signal survives **all** robustness tests: Leave-One-Transit-Out (min $5.48\sigma$, $\Delta\chi^2 = 30.06$), Leave-One-Visibility-Period-Out (min $5.02\sigma$, $\Delta\chi^2 = 25.22$), pre-peak-only ($t \le t_0 + 30\,\mathrm{d}$: $3.89\sigma$, $\theta_E = 0.88 \pm 0.23\,\mathrm{mas}$), unconstrained 2D deflection (PA $= +17.5^\circ \pm 12.9^\circ$, independently aligned within $9.5^\circ$ of $-\boldsymbol{\pi}_E$ at $+8.0^\circ$), alternative systematics (blend shift $\Delta\chi^2 = 5.71$, $2\psi$ harmonic $\Delta\chi^2 = 10.83$, constant acceleration $\Delta\chi^2 = 26.56$), and **20 matched nearby Gaia DR4 control stars** within $0.23'\text{--}1.68'$ (control 1D $\Delta\chi^2$ median $0.45$, max $5.28$; SNR mean $+0.01\sigma$, std $0.96\sigma$, max $+1.33\sigma$ vs target $+6.28\sigma$).

2. **The isolated stellar-mass black hole / dark compact-remnant claim (`P_compact = 0.95`, ceiling 90) is REFUTED.**
   - The long-timescale light curve exhibits a strong ($>12\sigma$) **annual microlens parallax** signal: $\pi_{E,N} = -0.177$, $\pi_{E,E} = -0.025$ ($|\boldsymbol{\pi}_E| = 0.179$; already present in `gaiadr4.vari_microlensing` as `paczynski2_parallax_north = -0.177`). Including annual parallax collapses Gaia $G$-band $\chi^2$ from $471.7$ (no-parallax PSPL) and $150.9$ (blended no-parallax PSPL) to **$43.8$ for 49 epochs** ($\chi^2/\mathrm{dof} = 1.02$) with **zero blending** ($f_{s,G} = 0.99\text{--}1.00$).
   - Combining $\theta_E$ and $|\boldsymbol{\pi}_E|$ directly measures the lens mass with no mass–distance degeneracy:
     $$M_L = \frac{\theta_E}{\kappa\,\pi_E} = \mathbf{0.55^{+0.17}_{-0.10}\,M_\odot} \quad (0.54 \pm 0.09\,M_\odot\;\text{unblended})$$
   - Exact coupled profile likelihood over $M_L = \theta_E / (\kappa\,\pi_E)$ excludes a stellar-mass black hole decisively:
     - **$M_L = 3.0\,M_\odot$**: excluded at **$3.66\sigma$** (Gaia free-blend), **$4.78\sigma$** (Gaia+SkyMapper free-blend), and **$14.7\sigma$** (unblended).
     - **$M_L = 5.0\,M_\odot$**: excluded at **$4.83\sigma$** (Gaia free-blend), **$5.77\sigma$** (Gaia+SkyMapper free-blend), and **$17.5\sigma$** (unblended).
     - **$M_L = 10.0\,M_\odot$**: excluded at **$7.14\sigma$** (Gaia free-blend), **$7.74\sigma$** (Gaia+SkyMapper free-blend), and **$19.3\sigma$** (unblended).
     - Even a **$1.4\,M_\odot$ neutron star** is disfavored at $2.64\sigma\text{--}3.63\sigma$ (free-blend) and $7.91\sigma$ (unblended).
   - **No dark compact remnant is required.** At $\pi_{\rm rel} = \theta_E\pi_E = 0.141\,\mathrm{mas}$, the lens parallax is $\varpi_L = \varpi_S + \pi_{\rm rel} \approx 0.533\,\mathrm{mas}$ (ZP-corrected, $D_L \approx 1.88\,\mathrm{kpc}$; or $2.08\,\mathrm{kpc}$ raw) with normal Galactic disk kinematics ($\boldsymbol{\mu}_L = (+0.25, -3.70)\,\mathrm{mas/yr}$, $v_{\perp,L} \approx 33\,\mathrm{km/s}$). An ordinary **$0.55\,M_\odot$ M0V main-sequence dwarf** ($M_G \approx +8.3$) at $1.9\,\mathrm{kpc}$ has $G_L \approx 19.8\,\mathrm{mag}$, contributing only **$\sim 2.9\%$ of the baseline flux** ($f_s \approx 0.97$)—completely consistent with the unblended light curve and naturally explaining the subtle blueward color shift at peak ($\Delta(BP-RP) = -0.025 \pm 0.004\,\mathrm{mag}$ in Gaia; $\Delta g = -0.96$ vs $\Delta z = -0.86$ in SkyMapper). A $0.55\,M_\odot$ white dwarf is also photometrically allowed, but a main-sequence M-dwarf is far more probable a priori.

---

## Key Discrepancies Between Skydex Card, Zenodo 25018728, and Raw Gaia DR4

| Metric | Skydex Card | Zenodo 25018728 (`paper16`) | Verified Raw Gaia DR4 + SkyMapper DR4 |
| :--- | :---: | :---: | :---: |
| Catalog status | "0 SIMBAD/arXiv hits" | "Uncatalogued" | Already solved in ESA `gaiadr4.vari_microlensing` (`paczynski0–3`); absent from Gaia Alerts, DR3 `vari_microlensing` |
| $t_E$ / $u_0$ | $120.0\,\mathrm{d}$ / $0.350$ (synthetic) | $107.46 \pm 2.90\,\mathrm{d}$ / $0.330$ (`paczynski0`) | $111.3\,\mathrm{d}$ / $+0.325$ (annual-parallax PSPL, $f_{s,G} = 0.99\text{--}1.00$) |
| Neighbors $< 5''$ (`nbrs5`) | `0` *(incorrect)* | `6` | **`6`** (closest $3.88''$, $G=20.58$; brightest $4.66''$, $G=17.85$) |
| Astrometric $\theta_E$ | Claimed BH deflection | "$6.13\sigma$" (value omitted) | Gaia `paczynski3`: $0.695 \pm 0.128\,\mathrm{mas}$ ($5.44\sigma$); $\sqrt{\texttt{paczynski3\_chi2}} = \sqrt{37.635} = 6.135$ (total fit $\chi^2$, not SNR!). Independent 381-CCD fit: **$0.789 \pm 0.126\,\mathrm{mas}$ ($6.28\sigma$)** |
| Microlens parallax $|\boldsymbol{\pi}_E|$ | Omitted | Flagged as "degeneracy" | **$0.179$** ($\pi_{E,N}=-0.177$, $\pi_{E,E}=-0.025$); breaks $u_0^\pm$ via astrometry ($\Delta\chi^2 = 6.36$ favoring $u_0>0$) |
| Lens mass $M_L$ | `P_compact = 0.95` (BH) | Not computed | **$0.55^{+0.17}_{-0.10}\,M_\odot$** (M0V dwarf or WD; $5\,M_\odot$ BH ruled out at $5.8\sigma\text{--}17.5\sigma$) |

---

## Why `ruwe = 1.041` and `ipd_gof_harmonic_amplitude = 0.165` Are Consistent

- **Pre-event Gaia DR3** (2014.5–2017.4, prior to the 2019 peak): `ruwe = 0.969`, `astrometric_chi2_al = 202.77` for `212` good AL observations (`astrometric_gof_al = -0.61`, `astrometric_excess_noise = 0.0 mas`).
- **Gaia DR4** (2014.5–2020.0, spanning the 2019 peak): `astrometric_chi2_al = 428.49` for `381` good AL observations (`ruwe = 1.041`, `excess_noise = 0.036 mas`). The astrometric microlensing deflection ($\delta_{\max} = 0.354\,\theta_E = 0.28\,\mathrm{mas}$) operates over only $\sim 10$ of 43 transits, contributing exactly $\Delta\chi^2 = 39.45$ to 376 dof—quantitatively explaining the mild RUWE increase from $0.969 \to 1.041$.
- **Clean epoch flags**: All 381 used CCD observations have `gates = 0`, `multipeak = 0`, `blended = 0`, and window class `g_class` $\in \{2, 3\}$. Scan-angle $2\psi$ harmonics explain only $\Delta\chi^2 = 10.83$ (vs $39.45$ for microlensing).

---
