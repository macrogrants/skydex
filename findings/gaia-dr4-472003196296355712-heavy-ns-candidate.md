---
id: gaia-dr4-472003196296355712-heavy-ns-candidate
name: "Gaia DR4 472003196296355712: Edge-On, Ultra-Dark Heavy Neutron Star Candidate"
short_description: "Edge-on (88.6°) 1.63 kpc red giant orbiting an unseen 1.75–2.05 Msun heavy NS candidate every ~7 yr (l95 <= 3.5%)"
claim: "The red giant Gaia DR4 472003196296355712 (2MASS J04253116+6036061, V = 13.17, d_ZP = 1.63 kpc) orbits an unseen edge-on (i = 88.6°–88.8°) companion every 6.86–7.07 years whose optical flux contribution is l95 <= 3.1%–3.5% (6.6% at +0.058 mas parallax zero-point shift). After diagnosing an APOGEE ASPCAP grid-edge failure (v_micro = 0.3035 km/s, rchi2 = 37) on this moderately rotating giant (v sin i ~ 13.5 km/s), clean non-ASPCAP gravity clocks (GSP-Spec, ZGR XP, FLAME, StarHorse) yield M1 = 1.25–1.75 Msun and M2 = 1.75–2.05 Msun (heavy neutron star candidate; lower mass-gap ~2.4 Msun strictly an upper bound pending optical Fe I/Fe II log g), while a close 0.85+0.85 K-dwarf or WD+K inner binary remains unfalsified until one R >= 40,000 optical spectrum is taken."
claim_type: new discovery
kind: neutron-star-candidate
uat:
  - Neutron stars
  - Astrometric binary stars
  - Red giant stars
moving: false
discoverer: "River Baig (@AlchemistChaos)"
discovered_date: "2026-12-19"
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  figure: findings/assets/gaia-dr4-472003196296355712-heavy-ns-candidate/figure.webp
  figure_caption: "Four-panel diagnostic for Gaia DR4 472003196296355712: joint Gaia DR4 AL + RV orbit (P = 2506–2576 d, i = 88.6°–88.8°), K35 orbital-leakage clearance (sp_sig35 9.60 -> 1.15, Delta BIC = +6,192), non-ASPCAP M1–M2 ladder showing APOGEE's v_micro = 0.3035 km/s wall failure, and extinction-corrected inner-triple optical light budget."
coords:
  ra_deg: 66.379889
  dec_deg: 60.601716
  epoch_mjd: null
identifiers:
  - "Gaia DR4 472003196296355712"
  - "2MASS J04253116+6036061"
  - "TIC 148288037"
  - "UCAC4 754-034238"
summary_rows:
  - label: Orbit
    value: "P = 2506–2576 d, e = 0.20–0.21, i = 88.6°–88.8°"
    dim: "97 strict-AGIS AL transits + 54 RVs (50 DR4 RVS + 3 APOGEE + 1 LAMOST MRS); K1 = 13.4–13.5 km/s, f(M) = 0.60 Msun"
  - label: Companion mass
    value: "M2 = 1.75–2.05 Msun (heavy NS candidate)"
    dim: "clean non-ASPCAP clocks give M1 = 1.25–1.75 Msun (central M2 = 1.91 +/- 0.16 Msun); APOGEE log g = 2.78 flagged at v_micro = 0.3035 km/s grid edge"
  - label: Darkness
    value: "l95 <= 3.1%–3.5% (6.6% at +0.058 mas ZP)"
    dim: "kills single MS star & 1.21+1.21 F+F pair (l = 9.3–11.5%); 0.85+0.85 K+K (1.7%) and 0.95 WD + 0.85 K (0.85%) still open"
  - label: K35 & crowding
    value: "sp_sig35 9.60 -> 1.15 (Delta BIC = +6,192)"
    dim: "100% pure Keplerian leakage into 5p scan harmonics (100/100 synthetic match); 0 Gaia neighbors < 10\", spotless TESS/ZTF, 0 X-ray/radio"
  - label: Decisive test
    value: "1 high-res optical spectrum (R >= 40,000, 380–700 nm)"
    dim: "20–40 min on V = 13.17 (NOT/FIES, Keck/HIRES, Gemini/GRACES); settles optical Fe I/Fe II log g, s-process, blue veiling, & breaks 2.7–3.8 km/s P split"
reproduce:
  command: null
  files:
    - path: findings/code/gaia-dr4-472003196296355712-heavy-ns-candidate/ephemeris_2026_2028.csv
      label: Biweekly 2026–2028 RV & Keck/NOT airmass ephemeris
    - path: findings/code/gaia-dr4-472003196296355712-heavy-ns-candidate/clean_refit_summary_v2.json
      label: ZP-parallax & extinction-corrected joint MCMC posterior summary
  repo: "https://github.com/AlchemistChaos/gaia-dr4-dark-companions/tree/v1.0.0"
  data_inputs: "Public ESA Gaia DR4 (nss_two_body_orbit, epoch_astrometry, rvs_epoch_parameters_single, spurious_signal), SDSS APOGEE DR17/DR19, LAMOST DR12 MRS, 2MASS, AllWISE, TESS (4 sectors), ZTF, 2RXS, VLASS. Full offline verification pack: doi:10.5281/zenodo.25403308."
credit:
  observed_by: "ESA Gaia (DPAC); SDSS/APOGEE; LAMOST; NASA TESS; ZTF; 2MASS; WISE; VLASS"
  measured_by: "River Baig (with Google Antigravity / Gemini 4 Neon)"
  found_by: "Gaia DR4 AstroSpectroSB1 orbit catalogued by ESA DPAC; joint raw-epoch refit, K35 orbital-leakage proof, APOGEE grid-edge diagnosis, and heavy neutron-star candidacy by River Baig."
data:
  survey: "Gaia DR4"
  release: "Gaia DR4 (Dec 2026)"
  usage_rules: "Public archival data; standard mission acknowledgements in the Zenodo release."
known_check:
  date: "2026-12-19"
  sources:
    - "ESA Gaia DR4 nss_two_body_orbit & BhTwoBodyOrbit"
    - "Shahaf et al. (2026) GAMS DR4 (arXiv:2612.15890)"
    - "Zenodo REST API, Skydex, Askully, arXiv, SIMBAD/VSX/SB9/WDS"
  result: "Zero prior compact-object claims found across 23,930 catalogued compact-object rows and live Zenodo/Skydex/arXiv checks."
reported_to: "Zenodo archive doi:10.5281/zenodo.25403308 (2026-12-19); prepared for northern high-resolution spectroscopy follow-up"
---

## Plain-language summary
A red giant star 5,300 light-years away (`Gaia DR4 472003196296355712`) is being pulled around almost perfectly edge-on every ~7 years by an unseen companion weighing roughly `1.75–2.05` times the mass of the Sun — squarely in the heavy neutron star range — while contributing at most ~3% of the system's optical light. A single 20–40 minute high-resolution optical spectrum can pin down the giant's exact mass and test whether the unseen partner is a genuine heavy neutron star or a faint hidden pair of cool dwarf stars.

## Introduction
Gaia DR4's `AstroSpectroSB1` catalog contains long-period giant binaries whose catalogued orbits span close to the 66-month mission baseline and are frequently flagged by Gaia's 5-parameter spurious-signal harmonic metric (`K35`). `Gaia DR4 472003196296355712` (`2MASS J04253116+6036061`, `V = 13.17`) stands out as an unpublished, uncrowded, nearly exact edge-on (`i = 88.6°–88.8°`) `f(M) = 0.60 Msun` binary whose apparent `sp_sig35 = 9.60` warning turns out to be pure orbital leakage.

## Methods
We jointly fit 97 strict-AGIS along-scan (`AL`) Gaia DR4 transits and 54 barycentric radial velocities (`50` DR4 RVS, `3` APOGEE DR17, `1` LAMOST DR12 MRS; `0` SB2 detections) using both coupled dark (`l = 0`) and free-flux-ratio MCMC models with Lindegren parallax zero-point (`-0.0609 mas`) and extinction (`A_G = 1.126 mag`) corrections, and checked synthetic injection-recovery across 100 orbit-only and 100 pure-K35-blend realizations on the exact Gaia scan geometry. We also audited APOGEE DR17/DR19 ASPCAP flags and ionization balance (`[Ti II/Ti I]`) against four independent non-ASPCAP gravity clocks (`GSP-Spec`, Zhang-Green-Rix XP, `FLAME`, and `StarHorse`), plus 4-sector TESS, 7.56 yr ZTF, 2RXS, and VLASS archives.

## Results
| Quantity | Coupled ZP-Dark (`l = 0`) | Decoupled ZP Envelope | Notes |
| :--- | :--- | :--- | :--- |
| Period $P$ | `2505.6 [2416.2, 2599.5] d` | `2576–2582 d` | `0.6σ` shift along partial-arc `corr(P, a0) = +0.83` |
| Eccentricity $e$, Inclination $i$ | `0.202`, `88.60° [88.14°, 89.03°]` | `0.210`, `88.7°–88.8°` | Edge-on; self-lensing `b ~ 2.8 R*` (`P(b<1) ~ 5%`) |
| RV $K_1$, Photocenter $a_0$ | `13.50 km/s`, `1.870 mas` | `13.38 km/s`, `2.00 mas` | `d_ZP = 1.63 +/- 0.03 kpc`, `l95 <= 3.1%–3.5%` |
| Primary $M_1$ -> Companion $M_2$ | `1.25–1.75` -> `1.75–2.05 Msun` | `1.91 +/- 0.16 Msun` central | Clean non-ASPCAP clocks (`GSP-Spec`, `ZGR`, `FLAME`, `StarHorse`) |

Subtracting the Keplerian orbit collapses `sp_sig35` from `9.60` to `1.15` (`Delta BIC = +6,192`, matching `100/100` synthetic orbits vs `0/100` blends). Forensic inspection revealed that APOGEE's higher `log g = 2.77–2.79` (which would push `M2 ~ 2.45 Msun` into the lower mass gap) is compromised because the giant's rotation (`v sin i ~ 13.5 km/s`) forced FERRE's microturbulence against its lower grid wall (`v_micro = 0.3035 km/s`, `VMICRO_WARN`, `rchi2 = 37`, `[Ti II/Ti I] = +0.245 dex`), so we adopt the conservative non-ASPCAP heavy neutron-star mass range.

## Discussion
While `l95 <= 3.1%–3.5%` (`6.6%` at `+0.058 mas` extra ZP) rules out any single `~1.9 Msun` main-sequence companion and any `1.21+1.21 Msun` F-dwarf pair (`l_G = 9.3%–11.5%`), a compact inner `0.85+0.85 Msun` K-dwarf binary (`l_G = 1.7%`) or `0.95 Msun` WD + `0.85 Msun` K-dwarf pair (`l_G = 0.85%`) remains open; a single `u`/UVOT photometric snapshot is not decisive because `A_V = 1.31 +/- 0.10` uncertainty drowns `Delta u = -0.03 mag`. One `R >= 40,000` optical spectrum (`380–700 nm`, `SNR >= 80–100`, ~20–40 min on `V = 13.17` at NOT/FIES, Keck/HIRES, or Gemini/GRACES — currently near prime northern opposition) will simultaneously measure uncorrupted Fe I/Fe II `log g`, test true s-process/blue-veiling signatures, and split the `2506` vs `2576 d` period models by `2.7–3.8 km/s`.
