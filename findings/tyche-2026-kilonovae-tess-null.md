---
id: tyche-2026-kilonovae-tess-null
name: "Kilonovae-in-TESS: 106.4 Galaxy-Year Calibrated Null Search (HECATE 10-60 Mpc)"
batch_count: 1980
short_description: "TESS FFI kilonova null search across 1,980 HECATE galaxy-sectors (106.4 gal-yr): R_KN < 1.55e5 Gpc^-3 yr^-1 (90% CL)"
claim: "No uncatalogued GW170817-like kilonovae are detected across 1,980 verified on-chip TESS FFI galaxy-sectors (Cycles 1-8, Sectors 1-111; 384 massive HECATE galaxies within 10-60 Mpc, 106.42 galaxy-years, median 6-hr 5-sigma depth T = 17.05 mag), placing a stellar-mass-weighted 90% CL volumetric rate upper limit of R_KN < 1.55e5 Gpc^-3 yr^-1."
claim_type: null-result
kind: kilonova-rate-limit
uat:
  - Gravitational wave sources
  - Transient sources
  - Neutron stars
  - Sky surveys
moving: false
hunt: kilonovae-in-tess
discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-20"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: "findings/assets/tyche-2026-kilonovae-tess-null/completeness_and_rate.webp"
  figure_caption: "Left: 400-injection GW170817-template end-to-end recovery efficiency across 25 verified on-chip quiet TESS FFI cubes with 68% Wilson intervals (0% recovery at T >= 17.5 mag). Right: Per-sector 6-hr 5-sigma depth vs. HECATE distance overlaid with the GW170817 peak magnitude horizon (M_T = -15.9, range -15.5 to -16.2)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
  - "Catalog: HECATE (J/MNRAS/506/1896)"
  - "Survey: TESS FFI (Cycles 1-8, Sectors 1-111 via MAST TESSCut)"
  - "Software: tyche-space/tyche-1 (DOI 10.57967/hf/12508)"
summary_rows:
  - label: galaxy-sectors
    value: "1,980"
    dim: "384 HECATE galaxies (210 net-new / 1,020 sectors)"
  - label: clean exposure
    value: "106.42 gal-yr"
    dim: "38,869.2 gal-days (Sectors 1-111)"
  - label: median depth
    value: "T = 17.05 mag"
    dim: "5-sigma in 6-hr bins (on-chip verified)"
  - label: injections
    value: "400 GW170817"
    dim: "25 verified on-chip quiet TESS cubes"
  - label: real KNe found
    value: "0"
    dim: "23 raw triggers (4 PASS_PIPELINE), all refuted"
  - label: R_KN (90% CL)
    value: "< 1.55e5 Gpc^-3 yr^-1"
    dim: "M_T = -15.9 (1-sigma Wilson: < 1.75e5)"
viewer_data: {}
reproduce:
  command: "python3 findings/code/tyche-2026-kilonovae-tess-null/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-kilonovae-tess-null/reproduce.py"
      label: "Standalone rate upper limit & audit reproduction script"
    - path: "findings/code/tyche-2026-kilonovae-tess-null/survey_coverage.csv"
      label: "All 1,980 verified on-chip TESS galaxy-sectors (Sectors 1-111)"
    - path: "findings/code/tyche-2026-kilonovae-tess-null/triggers_vetting.json"
      label: "Complete 7-Gate + tyche-1 audit of all 23 raw triggers (incl. 4 PASS_PIPELINE)"
    - path: "findings/code/tyche-2026-kilonovae-tess-null/injection_recovery.json"
      label: "400-injection GW170817-template efficiency calibration on 25 on-chip cubes"
    - path: "findings/code/tyche-2026-kilonovae-tess-null/rate_upper_limit.json"
      label: "Canonical & sensitivity-variant 90%/95% CL rate upper limits"
    - path: "findings/code/tyche-2026-kilonovae-tess-null/silent_null_audit.json"
      label: "arXiv:2612.27051 Silent-NULL, on-chip guard & prior-art overlap audit"
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "MAST TESSCut 11x11 FFI cutouts (Cycles 1-8, Sectors 1-111; excluding special pointing Sector 1751) for HECATE galaxies (J/MNRAS/506/1896, 10 <= D <= 60 Mpc, logMtot >= 10.5, |b| >= 15 deg)."
credit:
  observed_by: "NASA TESS Mission (MAST FFI Archive)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (Project Tyche; tyche-1)"
data:
  survey: "TESS Full-Frame Images (FFIs) + HECATE"
  release: "TESS Cycles 1-8 (Sectors 1-111 via TESSCut) & HECATE v1.1"
  usage_rules: "Public NASA/MAST and CDS/VizieR archival data (CC BY 4.0 finding, MIT code)."
known_check:
  date: "2026-12-20"
  sources:
    - "SIMBAD TAP (Harvard CfA mirror)"
    - "ALeRCE ZTF Alert Broker"
    - "IMCCE SkyBoT"
    - "Gaia DR3 (VizieR I/355/gaiadr3)"
    - "AAVSO VSX & Asiago/VizieR SN Catalog (B/sn/sncat)"
    - "Skydex kilonovae-in-tess prior entries (6 merged: tess-ffi-nearby-galaxy-kilonova-search-and-rate-bound, tess-1230-uncovered-galaxies-kilonova-null, southern-tess-200s-kilonova-search-158gal, tess-sn2026aaoq-335gal-kilonova-null, northern-tess-ztf-kilonova-search-42-84mpc, tess-cvz-extended-kilonova-null)"
  result: "0 surviving kilonovae across 23 vetted triggers (4 PASS_PIPELINE refuted). Exact prior-art cross-match against all 6 merged Skydex kilonovae-in-tess entries shows 174/384 (45.3%) overlapping galaxies and 210 strictly net-new galaxies (1,020 net-new galaxy-sectors)."
reported_to: "not yet"
---

## Plain-language summary
We searched 1,980 verified on-chip NASA TESS space-telescope observations covering 384 massive nearby galaxies (within 10 to 60 megaparsecs, Cycles 1–8, Sectors 1–111) for the fast, fading optical glow of neutron-star mergers known as kilonovae. Finding zero genuine kilonovae across 106.4 galaxy-years of clean monitoring—including 210 galaxies (1,020 galaxy-sectors) not covered by the six prior Skydex searches—we establish a transparent, reproducible upper limit on the local kilonova rate.

## Introduction
Binary neutron-star mergers produce rapidly evolving red-optical kilonovae (peaking near $M_T \approx -15.9$ mag and fading by $\sim 0.5\text{--}1.0$ mag/day) well matched to TESS's continuous 27-day monitoring (Mo et al. 2023). Six prior Skydex entries (`tess-ffi-nearby-galaxy-kilonova-search-and-rate-bound`, `tess-1230-uncovered-galaxies-kilonova-null`, `southern-tess-200s-kilonova-search-158gal`, `tess-sn2026aaoq-335gal-kilonova-null`, `northern-tess-ztf-kilonova-search-42-84mpc`, and `tess-cvz-extended-kilonova-null`) established strong archival TESS constraints; here we add an independent massive-galaxy HECATE sweep spanning Cycles 1–8 (Sectors 1–111), contributing 210 net-new galaxies (1,020 net-new galaxy-sectors) alongside 174 overlapping hosts (45.3% overlap) for cross-pipeline verification.

## Methods
We selected massive HECATE galaxies ($10 \le D \le 60$ Mpc, $\log M_* \ge 10.5$, $|b| \ge 15^\circ$, excluding LMC/SMC/M31 and special pointing Sector 1751) across three disjoint sweeps and analyzed $11\times 11$-pixel TESSCut FFI cubes with `QUALITY==0` filtering, $0.25$ d edge/gap trimming, an explicit on-chip/dark-strip guard (central $3\times 3$ median $\ge 10\,\mathrm{e}^-\,\mathrm{s}^{-1}$, $5\times 5$ zero/NaN fraction $< 5\%$, $\mathrm{MAD} \ge 0.25\,\mathrm{e}^-\,\mathrm{s}^{-1}$; purging 126 off-chip/edge-strip rows), 2D linear-plane sky subtraction, 2-pass sigma-clipped outer-ring PCA cotrending, 6-hour median binning, and 4-corner control-aperture rejection. End-to-end recovery efficiency $\epsilon(\Delta m)$ (including real mid-sector downlink gaps) was calibrated via 400 GW170817-template injections across 25 verified on-chip quiet TESS cubes ($T_{\mathrm{peak}} = 14.5\text{--}18.0$ mag, yielding 0/100 recoveries at $T \ge 17.5$ mag). All 23 raw triggers—including 4 `PASS_PIPELINE` events—underwent deterministic 7-gate vetting (sector-boundary/gap proximity, multi-galaxy same-sector coincidence, SIMBAD, ALeRCE/ZTF, IMCCE SkyBoT, Gaia DR3, AAVSO VSX, and VizieR SN catalogs) plus independent `tyche-1` (`tyche-astro-v4.9`) review and an `arXiv:2612.27051` Silent-NULL audit.

## Results
Across 1,980 verified on-chip galaxy-sectors (384 unique galaxies; 38,869.25 galaxy-days = 106.42 galaxy-years; median $D = 29.2$ Mpc; median $T_{5\sigma,6\mathrm{h}} = 17.05$ mag), 23 raw triggers occurred and **0 real kilonovae survived**. All 4 `PASS_PIPELINE` triggers were deterministically refuted: `NGC3516_S0041` and `NGC6869_S0041` are coincident Sector 41 bin-0 start ramps ($\Delta t_{\mathrm{start}} = 0.000$ d, with NGC 3516 a known Sy1 AGN), `NGC3783_S0090` is a Sector 90 start ramp ($\Delta t_{\mathrm{start}} = 0.188$ d) on a SIMBAD-confirmed Sy1 AGN, and `NGC3166_S0035` is a Sector 35 pre-downlink scattered-light spike coincident within 59 minutes of `NGC3081_S0035` ($\mathrm{SNR}=75.0$, $\mathrm{ctrl\_SNR}=35.5$). Weighting by HECATE stellar mass ($\rho_* = 2.6 \times 10^8\,M_\odot\,\mathrm{Mpc}^{-3}$) yields the following Poisson upper limits:

| Template Variant | $M_T$ (mag) | Eff. Gal-Yr | $V_{\mathrm{eff}} T$ ($\mathrm{Gpc}^3\,\mathrm{yr}$) | $\mathcal{R}_{\mathrm{gal}}$ (90% CL) | $\mathcal{R}_V$ (90% CL) | $\mathcal{R}_V$ (1$\sigma$ Wilson) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Canonical GW170817 | $-15.9$ | 46.77 | 1.49e-05 | $< 0.049\,\mathrm{gal}^{-1}\,\mathrm{yr}^{-1}$ | $< 1.55\times 10^5\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ | $< 1.75\times 10^5$ |
| Faint / Red KN | $-15.5$ | 35.14 | 1.02e-05 | $< 0.066\,\mathrm{gal}^{-1}\,\mathrm{yr}^{-1}$ | $< 2.25\times 10^5\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ | $< 2.59\times 10^5$ |
| Bright / Blue KN | $-16.2$ | 53.78 | 1.82e-05 | $< 0.043\,\mathrm{gal}^{-1}\,\mathrm{yr}^{-1}$ | $< 1.26\times 10^5\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ | $< 1.43\times 10^5$ |

## Discussion
Our volumetric limit ($\mathcal{R}_V < 1.55 \times 10^5\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$, 90% CL) is consistent with LVK O3/O4 binary neutron-star merger rates ($10\text{--}1700\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$) and complements both Mo et al. (2023) and the six prior Skydex `kilonovae-in-tess` entries by adding 210 net-new massive HECATE galaxies (1,020 net-new sectors) through TESS Cycle 8 (Sector 111) while independently confirming null detections on 174 overlapping galaxies. Our Silent-NULL audit highlights three operational hazards for archival TESS transient pipelines: off-chip/dark-strip cutouts silently floor noise estimators unless guarded explicitly, 79.9% of filtered HECATE galaxies carry unknown AGN flags (`AGNh='?'`, including Sy1 hosts NGC 3516 and NGC 3783), and sector-start thermal ramps evade single-cutout control-aperture cuts unless cross-checked for same-sector multi-galaxy coincidence. Combining these 1,020 net-new sectors with the existing Skydex null ledger and applying $\ge 0.5$ d sector-start masking provides a clean path toward pushing the community untriggered TESS limit below $2 \times 10^4\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$.
