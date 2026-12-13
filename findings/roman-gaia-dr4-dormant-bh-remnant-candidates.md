---
id: roman-gaia-dr4-dormant-bh-remnant-candidates
name: "All-53-Program Roman x Gaia DR4 Dormant Black Hole and Dark Remnant Search: 0.055\"/px Space-Imaging Vetting of Gaia-BHOI-043 and Novel Class III Candidates"
short_description: "Roman x Gaia DR4 all-53-program search: 0.055\"/px vetting of Gaia-BHOI-043 and 6 novel Class III dark binaries"
claim: "An exhaustive four-channel search across all 53 public Nancy Grace Roman Space Telescope commissioning programs (14,446 non-dark sky exposures across 50 sky-pointing programs plus 3 dark calibration programs, covering 216.85 deg^2 union sky area inside exact 18-detector WFI polygons) cross-matched against ESA Gaia DR4 (bh_two_body_orbit, nss_two_body_orbit + _supp LEFT JOIN nss_masses + _supp, nss_acceleration_astro, and flux-corrected vari_compact_companion) and calibrated against 4x Galactic-latitude-matched displaced control footprints (867.4 deg^2), 1,584-trial per-band synthetic companion injections, raw CDN77 EpochAstrometryGoldenSample + RvsEpochParametersSingle transit audits, UV-to-mid-IR SEDs, and 57 public archives recovers 2/2 blind Skydex positive controls and yields: (1) the first 3-band native 0.055\"/px Roman space-imaging blend clearance (5-sigma contrast 7.6-8.5 mag at 1.0\", 8.8-9.7 mag at 1.5-2.0\") plus independent 42-epoch RVS Ca II confirmation (K1 = 8.90 +/- 0.55 km/s, Delta chi^2 = 270.2) of official dormant black hole candidate Gaia-BHOI-043 (Gaia DR4 2018257256114218752 in P1053, M2 = 8.64 [7.66, 9.82] M_sun, 3-sigma >= 6.12 M_sun); (2) six novel strict Gate V1-V4 dark compact-remnant binary candidates led by Gaia DR4 5334842826186293888 in 3-band unsaturated 0.055\"/px Roman P1019 (hidden with nss_masses = NULL; P = 555.30 d, blind 92-transit refit 553.87 d, rchi^2 = 0.690, M2 = 2.56 [2.16, 3.03] M_sun, 3-sigma >= 1.53 M_sun, L3 FWHM = 0.152\", 17-band SED rejecting luminous MS by Delta chi^2 = +1,454 and twin MS+MS triple by +70) and KOI-5468 (Gaia DR4 2079560806101681536 in P1087; outer P = 1,007.80 d, 1.39 [1.30, 1.47] M_sun Chandrasekhar/NS dark companion orbiting a Kepler 81.7 d super-Earth candidate host); and (3) raw RVS and asteroseismic falsifications of photocenter-diluted luminous binaries, period aliases, and compact hierarchical triples."
claim_type: new discovery
status: candidate
kind: compact-object-binary-candidate
batch_count: 7
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: "findings/assets/roman-gaia-dr4-dormant-bh-remnant-candidates/hero_figure.webp"
  figure_caption: "All-53-program Roman x Gaia DR4 dormant black hole and dark-remnant search (216.85 deg^2): (A) Shahaf (2019) AMRF vs primary mass M1 across 21,029 Roman Cut-B2 astrometric orbits showing Class I/II ceilings, 2/2 blind positive controls, novel Gate V1-V4 discoveries, and RVS-falsified impostors; (B) 92 raw Gaia DR4 FOV transits and blind 12-parameter Thiele-Innes fit (P = 553.87 d, rchi^2 = 0.690) for novel Tier-1-BH candidate Gaia DR4 5334842826186293888 (M2 = 2.56 [2.16, 3.03] M_sun, hidden with nss_masses = NULL); (C) 42 raw RvsEpochParametersSingle Ca II radial velocities confirming barycentric reflex motion (K1 = 8.90 +/- 0.55 km/s, Delta chi^2 = 270.2) of official BH candidate Gaia-BHOI-043 in Roman P1053; (D) 17-band UV-to-mid-IR SED of Gaia DR4 5334842826186293888 including 3-band Roman P1019 PSF photometry rejecting luminous MS and twin-MS inner binaries."
  cutouts:
    - src: "findings/assets/roman-gaia-dr4-dormant-bh-remnant-candidates/roman_cutouts_mosaic.webp"
      label: "Diffraction-limited Roman Space Telescope cutouts (native 0.055\"/px L3 skycells and 0.11\"/px L2 calibrated exposures; dashed circle r = 0.55\", dotted r = 1.00\") for novel Tier-1-BH candidate Gaia DR4 5334842826186293888 (P1019 F106, F158, F184 + 3-band composite, FWHM = 0.152\"), official BH candidate Gaia-BHOI-043 (P1053 F062, F129, F184 + L2 F062 1-PSF wing-subtracted residual reaching 8.5 mag 5-sigma contrast at 1.0\"), KOI-5468 (P1087 F146), Gaia DR4 2136131607059465856, unsaturated M0V host Gaia DR4 2104775798879083392, and blind positive control P1062 F106."
    - src: "findings/assets/roman-gaia-dr4-dormant-bh-remnant-candidates/controls_and_falsifications.webp"
      label: "Empirical control and falsification diagnostics: (A) REAL Roman footprint yields vs 4x Galactic-latitude-matched displaced control footprints (CTRL_1..4) across Channels A, B, C, and D; (B) raw Gaia DR4 RvsEpochParametersSingle K1 vs astrometric dark-photocenter prediction K1_pred separating genuine dark companions (fluxratio ~ 0) from photocenter-diluted luminous secondaries and variability artifacts; (C) UV-to-mid-IR SED twin-MS triple rejection Delta chi^2 vs primary radius R1 showing clean triple exclusion for dwarf/turnoff hosts (R1 < 4 R_sun) and automatic rejection of known red-giant compact hierarchical triple KOI-6938."
coords:
  ra_deg: 177.377564
  dec_deg: -61.936224
  epoch_mjd: 61328.0
identifiers:
  - "Gaia DR4 5334842826186293888"
  - "Gaia DR4 2018257256114218752"
  - "Gaia-BHOI-043"
  - "Gaia DR4 2079560806101681536"
  - "KOI-5468"
  - "Gaia DR4 2136131607059465856"
  - "Gaia DR4 2078065642087845120"
  - "Gaia DR4 2100950602227376768"
  - "Gaia DR4 4057128813359241856"
  - "Gaia DR4 2104775798879083392"
known_check:
  date: "2026-12-12"
  sources:
    - "Skydex live 560-finding index (0 primary matches on all 50 non-control survivors; 2/2 blind controls recovered)"
    - "SIMBAD TAP, NED TAP, OpenAlex & arXiv full-phrase literature audit (citing arXiv:2612.09953 on Gaia-BHOI-043 RVs, figshare.35263477, zenodo.24991629)"
    - "57-archive cross-validator including Chandra CSC2, HEASARC/XMM/Swift/eROSITA, VLASS/FIRST/LoTSS/CASDA, GALEX, PS1, SkyMapper DR4, 2MASS, AllWISE/CatWISE/NEOWISE, AAVSO VSX, NASA Exoplanet Archive, LAMOST DR7, APOGEE DR17, DESI DR1, and live SCiMMA Hopskotch streams"
summary_rows:
  - label: survey footprint
    value: "All 53 Roman programs (216.85 deg^2 union)"
    dim: "14,446 sky exposures (50 sky + 3 dark programs) vs 4x Gal-lat displaced controls (867.4 deg^2)"
  - label: 4-channel yields
    value: "Ch A: 1 | Ch B (>=1.35 M_sun): 34 | SB1: 9 | Ch C, D: 0"
    dim: "4x control means: Ch A 0.25+-0.50, Ch B 28.0+-2.2, SB1 8.0+-3.5, Ch C 0.0, Ch D 0.25+-0.50; 2/2 blind controls recovered"
  - label: official BH vetted
    value: "Gaia-BHOI-043 (M2 = 8.64 [7.66, 9.82] M_sun)"
    dim: "P1053 F062/F129/F184 0.055\"/px (5sig 8.5m @ 1.0\") + 42 RVS epochs K1 = 8.90+-0.55 km/s (dchi^2 = 270.2)"
  - label: flagship novel BH
    value: "Gaia DR4 5334842826186293888 (2.56 [2.16, 3.03] M_sun)"
    dim: "Hidden with nss_masses=NULL · P=555.3d (92 transits, rchi^2=0.69) · P1019 3-band FWHM=0.152\" · 17-band SED dchi^2_tr=+70"
  - label: KOI-5468 system
    value: "Gaia DR4 2079560806101681536 (1.39 [1.30, 1.47] M_sun)"
    dim: "Outer P=1,007.8d (79 transits, CV=54.9x) Class III dark remnant around Kepler 81.7d super-Earth candidate host in P1087"
  - label: 4 novel NS/Chandra
    value: "4057128813... (1.81), 2136131607... (1.38), 2100950602... & 2078065642... (1.31 M_sun)"
    dim: "All pass strict Gate V1 raw-transit audit, Roman diffraction-limited blend clearance, and UV-MIR SED triple exclusion"
  - label: RVS & seismic audit
    value: "6 luminous/variability impostors & 1 seismic giant caught"
    dim: "5334837289... falsified by RVS (16.0 vs 59.5 km/s); KOI-6938 caught by SED Gate V3; KIC 9946213 revised to 1.11 M_sun"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument (all 53 public commissioning programs, L2/L3/L4 products served by STScI/MAST); ESA Gaia Data Release 4 (TAP + CDN77 EpochAstrometryGoldenSample, EpochPhotometry, RvsEpochParametersSingle); SkyMapper DR4, Pan-STARRS1 DR2, 2MASS, AllWISE/CatWISE2020, NASA Kepler/Exoplanet Archive, SIMBAD, and 57 public archives."
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
data:
  survey: "Nancy Grace Roman Space Telescope WFI public commissioning release (all 53 programs) x ESA Gaia DR4"
  release: "Roman public S3 release (2026-12) and ESA Gaia Data Release 4 (2026-12)"
reproduce:
  command: "bash findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/run_all.sh --offline-verify (deterministic <0.5 s offline verification of all bundled tables and mass/cut-flow equations), or bash findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/run_all.sh for full anonymous public-archive reproduction."
  data_inputs: "Anonymous read-only public Roman S3 bucket (L4 catalogs, L2/L3 HTTP-Range cutouts with zero bulk disk retention), ESA Gaia DR4 TAP & CDN77 raw epoch astrometry/photometry/RVS parquets, and 57 public astronomical archives."
  files:
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/run_all.sh"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/verify_offline.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/RULES.md"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/bh_lib.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/00_inspect_schemas.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/01_build_footprints.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/02_gaia_dr4_crossmatch.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/02b_vet_channel_d_ellipsoidal.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/03_audit_gaia_orbits.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/04_roman_pixel_contrast.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/04b_polish_top_candidates.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/05_multiarchive_sed_crossval.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/06_synthesize_and_figures.py"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/roman_53prog_summary.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/cut_flow_real_vs_ctrl.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/master_52_survivors_scorecard.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/headline_candidates_summary.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/transits_5334842826186293888.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/transits_2018257256114218752.csv"
    - "findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/rvs_epochs_2018257256114218752.csv"
---

## Overview & Why Roman Space Imaging Is Decisive for Gaia DR4 Dark Remnants

ESA Gaia Data Release 4 (`gaiadr4`) expands non-single-star (`NSS`) orbital solutions to `5.94 million` two-body binaries and `126` catalogued black hole (`BH`) candidates, but Gaia's `~0.2"–0.6"` effective along-scan line-spread function and 1D scan geometry leave purely astrometric dark-remnant claims vulnerable to three severe false-positive modes: (i) **unresolved visual blends** within `0.1"–1.5"` perturbing along-scan centroids, (ii) **close main-sequence hierarchical triples** (`MS + [MS+MS]`) mimicking dark-companion mass functions when the inner binary is fainter than the primary, and (iii) **photocenter dilution or scan-angle/period aliases** when per-transit epoch data lack spectroscopic verification.

The **Nancy Grace Roman Space Telescope** Wide Field Instrument (`WFI`, native drizzled `L3` scale **`0.055"/px`**, calibrated `L2` scale **`0.110"/px`**, `F062`–`F213` spanning `0.62–2.13 μm`) directly breaks the first two degeneracies: its diffraction-limited space PSF (`FWHM ≈ 0.14"–0.20"`) resolves close visual contaminants down to `~0.11"–0.28"` and anchors high-precision near-infrared SEDs that expose cool twin-dwarf inner binaries. We executed a pre-registered (`RULES.md`), all-release search across **all 53 public Roman commissioning programs** (`15,307` total exposures; `14,446` non-dark sky exposures across `50` sky-pointing programs plus `3` dark-only calibration programs `1025, 1039, 1051`), covering **`216.85 deg²`** of union sky area inside exact 18-detector WFI polygons (verified against standalone `_wcs.asdf` headers to `0.623"` worst-corner accuracy).

---

## 1. Four-Channel Cut-Flow: Real Roman Footprints vs. 4× Displaced Controls

To measure the exact background population expectation at matched Galactic stellar density and Gaia scanning cadence without tune-to-signal bias, every cut in `RULES.md` was executed identically on the real Roman 18-detector polygons (`REAL`, `216.85 deg²`) and on **four Galactic-latitude-matched displaced control footprints** (`CTRL_1..4`, shifted by `Δl ∈ {+20°, -20°, +35°, -35°}` at fixed Galactic latitude `b`, covering `867.4 deg²` with `>1.2°` buffer from all real Roman pointings). Crucially, in Channel B we performed a `LEFT JOIN` of `gaiadr4.nss_two_body_orbit` (+ `_supp`) onto `gaiadr4.nss_masses` (+ `_supp`), ensuring high-mass dark-companion orbits omitted from `nss_masses` (`1.58M` rows all-sky) were not lost.

| Channel & Gaia DR4 Table | Cut ID | Pre-Registered Selection Criterion | `REAL` (`216.85 deg²`) | `CTRL` Mean ± SD (`per 216.85 deg²`) | `CTRL_1..4` Individual Counts |
|---|---|---|---:|---:|---|
| **A (`bh_two_body_orbit`)** | `F0 / A1` | Inside active WFI detector polygon, unrefuted (`confidence_level ≥ 1`) | **1** | `0.25 ± 0.50` | `0, 0, 1, 0` (`Σ = 1`) |
| **B (`nss_two_body_orbit` + `_supp`)** | `F0 / B1` | Astrometric orbit (`a_0 > 0`), not in `nss_vim_fl` | **42,444** | `34,449.5 ± 8,504.4` | `31051, 43849, 24411, 38487` |
| **B (`nss_two_body_orbit` + `_supp`)** | `B2` | `ϖ > 0.2`, `ϖ/σ ≥ 5`, `a_0/σ ≥ 5`, `sig ≥ 10`, `gof < 5`, `tuwe < 2`, `P ≤ 2000 d`, IPD clean | **21,029** | `17,219.5 ± 4,458.4` | `15129, 22292, 12187, 19270` |
| **B (Shahaf Class III all)** | `B4_ALL_C3` | `AMRF_ZP > AMRF_Class_II(M_1)`, `P(Class III) ≥ 0.68`, `M_2,ZP ≥ 0.90 M_sun` | **73** | `54.75 ± 12.76` | `53, 70, 39, 57` |
| **B (NS / Mass-Gap / BH)** | `B4_NS_BH` | Shahaf Class III with zero-point-corrected dark `M_2,ZP ≥ 1.35 M_sun` | **34** | `28.00 ± 2.16` | `29, 28, 25, 30` |
| **B (Stellar-Mass BH)** | `B4_BH` | Shahaf Class III with zero-point-corrected dark `M_2,ZP ≥ 2.50 M_sun` | **3** | `1.50 ± 0.58` | `2, 1, 1, 2` |
| **B-SB1 (`SB1 / AstroSpectroSB1`)** | `SB1` | `n_RV ≥ 15`, `K_1/σ ≥ 8`, `e < 0.9`, `P ≤ 2000 d`, spectroscopic `f(M) ≥ 0.50 M_sun` | **9** | `8.00 ± 3.46` | `7, 7, 5, 13` |
| **C (`nss_acceleration_astro`)** | `F0 -> C2` | Inside WFI (`32,335`) -> `d ≤ 1 kpc`, `tuwe < 1.8` (`14,390`) -> accel `SNR ≥ 10` | **7,390** | `7,143.0 ± 744.7` | `6702, 7881, 6331, 7658` |
| **C (`nss_acceleration_astro`)** | `C3` | Conservative `P ≥ 5.16 yr` Keplerian `M_2,min ≥ 1.35 M_sun` at `d ≤ 1 kpc` | **0** | `0.00 ± 0.00` | `0, 0, 0, 0` |
| **D (`vari_compact_companion`)** | `F0 -> D2` | Inside WFI (`77`) -> Gomel+2021 flux-corrected `q_min ≥ 1.20`, `q_min,-1σ > 1.0` | **19** | `2.75 ± 2.06` | `3, 5, 0, 3` |
| **D (`vari_compact_companion`)** | `D3` | Contact/Roche-overflow (`R_1/R_L1 ≤ 1.05`), `P ≥ 0.35 d`, odd-harmonic & Gaia/VSX EB veto | **0** | `0.25 ± 0.50` | `1, 0, 0, 0` |

- **100% Blind Positive-Control Recovery:** Both pre-existing Skydex dark-remnant candidates inside Roman footprints were recovered blindly by Channel B (`B4_ALL_C3`) and excluded from new claims: `Gaia DR4 4829970416919005824` in `P1062` (`P = 144.21 d`, `AMRF_ZP = 0.870 > 0.610`, `M_2,ZP = 1.403 M_sun`, `P(Class III) = 100.0%`, `84` raw transits refit `P = 144.32 d`, `L3 FWHM = 0.196"`, 19-band SED `Δχ²_triple = +1,570`) and `Gaia DR4 4677316352822404864` in `P1024` (`P = 478.46 d`, `AMRF_ZP = 0.721 > 0.678`, `M_2,ZP = 1.054 M_sun`, `72` raw transits refit `P = 478.94 d`, `L3 FWHM = 0.164"`, 15-band SED `Δχ²_triple = +58.9`).
- **Why Channels C and D Yield Zero Clean Dark Remnants:** Within `1 kpc`, no non-blended Gaia DR4 acceleration star reaches a minimum `P ≥ 5.16 yr` companion mass `≥ 1.35 M_sun` inside the `216.85 deg²` Roman sky. In Channel D, converting Gaia's `α_2` harmonic amplitude from magnitudes to relative flux drops `58/77` candidates immediately, and all `19` surviving `Cut-D2` short-period ellipsoidal candidates (`P = 0.13–0.65 d`) fail Roche-lobe overflow (`R_1/R_L1 > 1.05`), grazing-eclipse odd harmonics, or `gaiadr4.vari_eclipsing_binary` / AAVSO VSX contact-binary (`EW/EB`) vetoes — matching the `0.25 ± 0.50` control rate.

---

## 2. Four-Gate Verification Audit Across All 52 Priority Orbital Survivors

We subjected `52` priority `REAL` orbital survivors (`1` Channel A + all `34` Channel B `B4_NS_BH` with `M_2,ZP ≥ 1.35 M_sun` + `9` top `Tier-1-WD/Chandrasekhar` including both blind controls + `8` additional `B-SB1`) to four independent verification gates:

1. **Gate V1 — Raw CDN77 `EpochAstrometryGoldenSample` + `RvsEpochParametersSingle` + `EpochPhotometry` Audit:** Unpacked per-CCD along-scan (`AL`) centroids across `47/52` targets present in CDN77 GoldenSample (`5` fainter `G = 16.4–18.5` stars omitted by CDN77), running a 6,000-frequency blind periodogram (`20–2,000 d`), dual-solver (`Powell` + `Nelder-Mead`) 12-parameter Thiele-Innes refit, 9-parameter scan-angle harmonic (`2ψ, 3ψ`) null, contiguous 5-fold cross-validation (`CV_scan9 ≥ 2.0×`), split-half generalization (`RMS_out/RMS_in ≤ 2.5`), 200-trial cadence-preserving shuffle test (`p ≤ 0.05`), and Keplerian RV orbit fits on all `24` targets with `≥ 6` single-transit `RvsEpochParametersSingle` Ca II radial velocities.
2. **Gate V2 — Roman `0.055"/px` L3 + `0.110"/px` L2 Pixel & 1,584-Trial Synthetic-Injection Audit:** Extracted L4 photometry/neighbours, zero-disk HTTP-Range L3 skycell cutouts (`0.055"/px`) and L2 calibrated cutouts (`0.110"/px`), empirical detector-single 1-PSF vs 2-PSF fits, predecessor-exposure persistence checks (`latent_check_agy.py` across `82` detections/neighbours), and 1,584-trial (`11 radii × 8 PAs × 18 Δm`) synthetic companion injection-recovery 5-sigma contrast curves from `0.11"` to `2.00"`.
3. **Gate V3 — Multi-Band UV-to-Mid-IR (`0.15–4.60 μm`) SED Triple-Exclusion Fit:** Combined GALEX, SkyMapper DR4, Pan-STARRS1, Gaia DR4, Roman WFI L4, 2MASS, and AllWISE photometry to test a single stellar photosphere + dark companion (`L_2 = 0`) against (a) a single luminous MS companion of mass `M_2` (`Δχ²_MS ≥ 100`) and (b) an equal-mass `0.5 M_2 + 0.5 M_2` MS+MS inner binary (`Δχ²_triple ≥ 25`).
4. **Gate V4 — 57-Archive, Spectroscopic, Asteroseismic & Literature Audit:** Cross-matched every survivor against `57` public archives (Chandra CSC2, HEASARC/XMM/Swift/eROSITA, VLASS/FIRST/LoTSS/CASDA, LAMOST DR7, APOGEE DR17, DESI DR1, AAVSO VSX, NASA Exoplanet Archive, live SCiMMA Hopskotch streams, SIMBAD, OpenAlex/arXiv, and Skydex).

### Complete Disposition Breakdown of the 52 Audited Roman × Gaia DR4 Survivors

| Disposition Category | Count | Physical & Audit Summary |
|---|---:|---|
| **`OFFICIAL_BH_ROMAN_VETTED`** | **1** | **`Gaia-BHOI-043` (`2018257256114218752`)**: official DR4 BH (`8.64 M_sun`), first 3-band Roman `P1053` `0.055"/px` blend clearance + 42-epoch RVS `K_1 = 8.90 ± 0.55 km/s` |
| **`NOVEL_V1_V4_DISCOVERY`** | **6** | Pass **all four gates V1 + V2 + V3 + V4** (`0` prior literature, `0` Skydex): led by **`5334842826186293888`** (`2.56 M_sun` in `P1019`) & **`KOI-5468`** (`1.39 M_sun` in `P1087`) |
| **`NOVEL_NO_CDN77_TRANSITS_ROMAN_SED_PASS`** | **4** | Unsaturated Roman PSF (`0` nbrs `≤1.5"`) + SED rejects triple (`Δχ²_tr = 41–8,108`), `0` literature; raw transits omitted from CDN77 (`G = 16.4–18.5`, led by M0V **`2104775798879083392`**) |
| **`GIANT_HOST_ASTRO_RVS_CANDIDATE`** | **4** | Pass raw-transit + RVS dark-photocenter match (`K_1,RVS / K_1,pred = 0.94–1.05`, `M_2 = 1.87–2.80 M_sun`), but giant glare (`R_1 = 3.1–39.8 R_sun`) leaves twin-dwarf inner binary SED-degenerate (`Δχ²_tr < 25`) |
| **`PRIOR_LITERATURE_ROMAN_VETTED`** | **2** | Prior 2026 preprints (`2132812593772456704` `figshare.35263477`; `5222132267128185472` `zenodo.24991629`): first Roman `P1087`/`P1092` space imaging reported here |
| **`BLIND_POSITIVE_CONTROL`** | **2** | Pre-existing Skydex entries (`4829970416919005824` in `P1062`, `4677316352822404864` in `P1024`) recovered blindly with `100%` parameter consistency |
| **`FALSIFIED_RVS_PHOTOCENTER_ARTIFACT`** | **1** | **`5334837289917463424`** (`P1019`, apparent `M_2 = 3.09 M_sun` at `P = 25.66 d`): falsified by 25 RVS epochs (`K_1 = 15.98` vs dark pred `59.51 km/s`, `0.27×` variability artifact) |
| **`FALSIFIED_RVS_LUMINOUS_DILUTION`** | **5** | Raw RVS `K_1 > 1.45 × K_1,pred` (`4056018027...` `2.01×`, `4258972725...` `1.71×`, `4056386986...` `1.53×`, plus 2 noisy bulge RVS), proving photocentric dilution by luminous companions |
| **`FALSIFIED_PERIOD_ALIAS`** | **2** | Blind 12-param transit refit exposes DR4 period aliases: `2135158161312944000` (`142.5 d -> 300.8 d`) & `2132265346218097408` (`37.5 d -> 194.1 d`) |
| **`KNOWN_TRIPLE_EB_OR_SEISMIC_REVISED`** | **6** | Known triples/EBs/pulsators (`KOI-6938` compact triple vetoed by Gate V3 `Δχ²_tr = 6.7`; `HD 181020` Algol EA; `OGLE BLG-ECL-182426`; 2 VSX `DSCT`; `KIC 9946213` seismic `M_1 = 1.37 -> M_2 = 1.11 M_sun`) |
| **`GIANT_OR_SUBGIANT_TRIPLE_DEGENERATE`** | **5** | Pass Gate V1 raw-transit refit without RVS epochs, but evolved host (`R_1 = 2.8–8.1 R_sun`) fails SED triple exclusion (`Δχ²_tr = 4.4–23.7 < 25`) |
| **`REJECTED_GATE_V1_SPLIT_OR_RCHI2` / `NO_CDN77`** | **14** | Long-period (`P ~ 1,100–1,914 d`) orbits failing strict 2.5-yr split-half generalization (`RMS_out/RMS_in > 2.5`, 13 stars) or crowded bulge without CDN77 transits (1 star) |

---

## 3. Seven Headline Roman-Vetted Dormant Black Hole & Dark-Remnant Candidates

| Gaia DR4 `source_id` (Alias) | Role / Roman Prog (Bands) | `P_cat` / `P_refit` (d) | `e` | `G` (mag) / `d_ZP` (pc) | `M_1` (`M_sun`) / Host | `M_2,ZP` `[p16, p84]` (`3σ` floor, `M_sun`) | Raw RVS `K_1` vs `K_1,pred` (km/s) | Roman PSF & `5σ` Contrast (`@0.28" / 0.55" / 1.0"`) | SED `Δχ²_MS` / `Δχ²_triple` |
|---|---|---:|---:|---:|---|---|---|---:|---:|
| **`2018257256114218752`** (`Gaia-BHOI-043`) | Official BH (`P1053`: `F062,F129,F184`) | `1149.64` / `1147.55` | `0.320` | `12.73` / `4,214` | `6.44` (evol. B/A, `A_G=4.3`) | **`8.64 [7.66, 9.82]`** (`≥ 6.12`; DPAC-ZP `7.23`) | **`8.90±0.55`** vs `6.79±4.4` (`42` ep, `Δχ²=270`) | `0` real `≤3.3"`; L2 wing `5σ`: `— / — / 8.50m` (`9.66m @ 1.5"`) | RVS+BH cat (`L_1` bright) |
| **`5334842826186293888`** *(Flagship Novel BH)* | Novel V1–V4 (`P1019`: `F106,F158,F184`+disp) | `555.30` / `553.87` | `0.383` | `15.07` / `4,266` | `2.31` (A2IV-V, `8,969 K`, `nss_masses=NULL`) | **`2.56 [2.16, 3.03]`** (`≥ 1.53`; raw `3.05`) | Pred `24.57` (`G=15.1`, no RVS) | L3 `0.055"` `sat=0`, **`FWHM=0.152"`**: `3.99 / 6.16 / 7.36m` (`9.57m @ 2"`) | **`+1,454` / `+69.9`** (`17` bands) |
| **`4057128813359241856`** *(Novel Astro+RVS NS)* | Novel V1–V4 (`P1054`: `6` bands `F062–F213`) | `933.00` / `932.14` | `0.235` | `14.13` / `1,916` | `1.49` (cool evolved/subgiant) | **`1.81 [1.66, 1.96]`** (`≥ 1.40`; raw `1.95`) | **`17.75±1.27`** vs `18.27` (`25` ep, `Δχ²=206`) | L3 `0.055"` **`FWHM=0.196"`**: `— / — / 7.80m` (`9.19m @ 2"`) | **`+9,352` / `+435.0`** (`18` bands) |
| **`2079560806101681536`** (`KOI-5468`) | Novel V1–V4 (`P1087`: `F146`) | `1007.80` / `1006.84` | `0.271` | `14.80` / `1,712` | `1.03` (F9V/G0V, `6,099 K`, `KOI-5468.01` host) | **`1.39 [1.30, 1.47]`** (`≥ 1.15`; raw `1.49`) | Pred `16.42` (`G=14.8`, no RVS) | `0` nbr `≤1.5"`, L2 `FWHM=0.372"`: `— / — / 7.50m` | **`+825` / `+35.1`** (`9` bands) |
| **`2136131607059465856`** *(Novel F8V + NS/WD)* | Novel V1–V4 (`P1087`: `F146`) | `456.28` / `458.61` | `0.423` | `15.85` / `2,264` | `0.92` (F8V dwarf, `6,224 K, R=1.32 R_sun`) | **`1.38 [1.15, 1.65]`** (`≥ 0.80`; raw `1.52`) | Pred `23.61` (`G=15.9`, no RVS) | `0` nbr `≤1.5"`, L3 `sat=0`, `dχ² ≤ singles`: `— / — / 4.43m` | **`+1,857` / `+93.8`** (`9` bands) |
| **`2100950602227376768`** (`TYC 3121-751-1`) | Novel V1–V4 (`P1087`: `F146`) | `594.07` / `593.92` | `0.229` | `11.75` / **`450`** | `1.45` (G0IV-V, `5,813 K, R=1.89 R_sun`) | **`1.312 ± 0.028`** (`≥ 1.23`; raw `1.334`) | **`16.63±0.35`** vs `16.46` (`39` ep, `Δχ²=2,335`) | `0` nbr `≤1.5"` (`brightest ≤3"` is `+7.7m` fainter at `19.45 AB`) | **`+670` / `+25.9`** (`8` bands) |
| **`2078065642087845120`** *(Novel 147 d G0V)* | Novel V1–V4 (`P1087`: `F146`) | `147.07` / `147.17` | `0.140` | `15.14` / `1,746` | `0.92` (G0V dwarf, `5,930 K, R=1.69 R_sun`) | **`1.31 [1.14, 1.50]`** (`≥ 0.84`; raw `1.41`) | Pred `17.32` (`G=15.1`, no RVS) | `0` nbr `≤1.5"` (`1` within `5"` at `3.29"`, `PASS_CLEAN` persistence) | **`+928` / `+40.4`** (`9` bands) |

### Deep-Dive Highlights on Individual Systems

1. **First Space-Imaging Blend Clearance & 42-Epoch RVS Verification of `Gaia-BHOI-043` (`Gaia DR4 2018257256114218752`, Roman `P1053`):**
   - `Gaia-BHOI-043` is the **only** official ESA Gaia DR4 dormant black hole candidate (`gaiadr4.bh_two_body_orbit`, `confidence_level = 2`, unrefuted) inside any of the 53 Roman commissioning programs (`P1053` Galactic-plane field, `F062, F129, F184`, `skycell 294p21x55y54`). Because DPAC published an astrometric-only `Orbital` solution (`semi_amplitude_primary = NULL`, `i = 167.1 ± 8.7°`, nearly face-on), its `M_2 = 8.64 [7.66, 9.82] M_sun` (`+0.025 mas` zero-point; `10.65 M_sun` raw; `7.23 [6.49, 8.08] M_sun` under the `0.050 mas` DPAC bright-star parallax bias, `3σ ≥ 5.30–6.12 M_sun`) required both radial-velocity and high-resolution blend verification.
   - Extracting `123` clean raw `EpochAstrometryGoldenSample` transits (`blended = 0`, blind refit `P = 1147.55 d`, `RMS = 53.3 μas`, `CV_scan9 = 75.3×`, `G_sig = 1.87 mmag`) and **`42` single-transit `RvsEpochParametersSingle` Ca II radial velocities** spanning `4.83 yr` reveals coherent barycentric reflex motion (`K_1 = 8.90 ± 0.55 km/s`, collapsing `χ²` from `280.4` to `10.2`, `Δχ² = 270.2`), matching the dark-photocenter prediction (`6.79 ± 4.4 km/s`) and independently agreeing with the recent RVS reassessment of `arXiv:2612.09953` (`2026-12-06`).
   - Crucially, **3-band Roman `P1053` `0.055"/px` L3 and L2 imaging** provides the first diffraction-limited space blend test of `Gaia-BHOI-043`: in L3 `F062`, only the inner `r ≤ 0.08"` saturates, PSF-wing subtraction in L2 `F062`/`F184` proves all `9` L4 catalog entries within `1.5"` in `F184` are six-fold diffraction-spider shreds (`0` genuine neighbours within `3.32"`), and synthetic injections reach `5σ` contrast `Δm = 7.62–8.50 mag` at `1.00"` and `8.80–9.66 mag` at `1.50"–2.00"`. Chandra CSC2, HEASARC (`Swift/XMM/RASS`), VLASS, and SCiMMA Hopskotch streams show zero X-ray/radio outbursts (`L_X` quiescent).

2. **Flagship Novel Stellar-Mass BH / Mass-Gap Discovery `Gaia DR4 5334842826186293888` (`Roman P1019`, Hidden with `nss_masses = NULL`):**
   - Because `gaiadr4.nss_masses` omitted `1.58M` `nss_two_body_orbit` rows (including intermediate-mass A-type hosts where standard isochrone priors did not run), any `nss_masses`-only search misses `Gaia DR4 5334842826186293888` (`RA = 177.377564°, Dec = -61.936224°`, `G = 15.07`). Its `M_1 = 2.31 M_sun` A2IV-V primary (`Teff = 8,969 K, log g = 3.82`) executes a **`P = 555.30 d` (`e = 0.383`, `a_0 = 0.2762 mas`)** orbit with `AMRF_ZP = 0.674 > 0.572` (`P(Class III) = 90.0%`), giving a dark companion mass **`M_2,ZP = 2.56 [2.16, 3.03] M_sun`** (`raw 3.05 [2.55, 3.68] M_sun`) with a **`3σ` lower floor of `1.53 M_sun` (strictly above the Chandrasekhar limit at `>3σ`)**.
   - All `92` raw `EpochAstrometryGoldenSample` transits are unblended (`blended = 0, multipeak = 0`); our blind 6,000-frequency periodogram peaks at `558.1 d` and dual-solver 12-parameter Thiele-Innes refits converge identically (`0.0000%` disagreement) to **`P = 553.87 d` (`rχ² = 0.690`, `RMS = 66.9 μas`, `CV_scan9 = 5.12×`, `0/200` shuffles `p = 0.00498`, `G_sig = 3.03 mmag`)**.
   - In **Roman `P1019` (`skycell 180m61x67y36`, `F106, F158, F184`)**, the star is **100% unsaturated (`sat_px = 0`) across all three WFI bands**, displaying a textbook diffraction-limited single PSF (**`L3 FWHM = 0.1520"`, `ell = 0.0323`**, proper-motion match `0.8 mas`) with `5σ` contrast `1.64 mag @ 0.165"`, `3.99 mag @ 0.275"`, `6.16 mag @ 0.55"`, `7.36 mag @ 1.00"`, and `9.57 mag @ 2.00"` (the sole neighbour within `1.5"` is at `1.39"`, `AB = 20.385`, `+5.75 mag` fainter, `<0.5%` flux). Its **17-band UV-to-MIR SED** (`0.35–4.60 μm`) fits a single A-star photosphere (`RMS = 0.195 mag`) and rejects both a single `2.56 M_sun` MS star (`Δχ² = +1,453.5`) and a twin `1.28 + 1.28 M_sun` MS+MS inner binary (`Δχ² = +69.9`).

3. **`KOI-5468` (`Gaia DR4 2079560806101681536`, Roman `P1087`): Outer `1.39 M_sun` Compact Remnant Around a Kepler Super-Earth Candidate Host:**
   - Cross-matching against the NASA Exoplanet Archive reveals that our strict Gate V1–V4 survivor `Gaia DR4 2079560806101681536` (`P = 1,007.80 d`, `79` clean transits refit `P = 1,006.84 d`, `rχ² = 0.918`, `CV_scan9 = 54.9×`, `M_2,ZP = 1.386 [1.304, 1.473] M_sun`, raw `1.489 M_sun`) is **`KOI-5468` (`KIC 8040457`)**, an F9V/G0V dwarf (`Teff = 6,099 K, log g = 4.42`) hosting the `P_in = 81.705 d`, `297 ppm` (`1.65 R_earth`) Kepler transiting super-Earth candidate `KOI-5468.01`. Four years of continuous Kepler photometry rule out eclipsing inner binaries (`G_sig = 1.46 mmag`), Roman `P1087` `F146` confirms `0` neighbours within `1.5"` (`5σ` contrast `7.50 mag @ 1.0"`), the 9-band SED rejects twin-MS triples (`Δχ² = +35.1`), and `KOI-5468.01` (`a_in ≈ 0.37 AU`) lies well inside the Holman & Wiegert (1999) S-type dynamical stability boundary (`a_crit ≈ 0.53 AU`) of the `2.67 AU` (`e = 0.271`) compact-remnant orbit. Zero prior papers in OpenAlex or SIMBAD report its outer compact companion.

4. **Additional High-Value Survivors (Unsaturated M-Dwarf Host & Giant-Host Astro+RVS Candidates):**
   - **Unsaturated `G = 18.48` M0V Dwarf `Gaia DR4 2104775798879083392` (`P1087` `F146`):** `M_1 = 0.434 M_sun` at `d = 814 pc`, `P = 1,571.8 d`, `AMRF = 1.218 >> 0.500`, `M_2,ZP = 1.36 [1.08, 1.75] M_sun`; Roman L2 `sat_px = 0`, `FWHM = 0.248", ell = 0.046`, `5σ` contrast `2.52m @ 0.28"`, `5.34m @ 0.55"`, `7.16m @ 1.0"`, 9-band SED `Δχ²_triple = +8,107.7`. (Kept in `NOVEL_NO_CDN77_TRANSITS_ROMAN_SED_PASS` solely because CDN77 GoldenSample omitted `G > 18` raw transits, alongside `2076518663590220032`, `2080180720201435264`, and `2052186265111140096`).
   - **Giant-Host Astro+RVS Dark-Photocenter Candidates (`Δχ²_triple < 25` Caveat Stated Explicitly):** `Gaia DR4 2076299856476070784` (`NGC 6819 WOCS 1001`, where Gaia DR4 unlocks `i = 109.7 ± 0.9°` on a 23-epoch WIYN cluster SB1, `14` RVS epochs `K_1 = 23.02 ± 0.43` vs pred `21.91 km/s`, `M_2 = 2.80 ± 0.11 M_sun` or `2.27 ± 0.09 M_sun` at the `1.62 M_sun` cluster red-giant mass), `Gaia DR4 5350792582348709376` (`P1059` 8-band, circularized `P = 480.04 d, e = 0.036`, `23` RVS epochs `K_1 = 15.80 ± 0.47` vs pred `15.23 km/s`, `M_2 = 2.28 ± 0.08 M_sun`), and `Gaia DR4 4057010272282626176` (`P1054` 3-band, `P = 801.46 d`, `19` RVS epochs `K_1 = 20.61 ± 0.17` vs pred `20.87 km/s`, `M_2 = 2.21 ± 0.13 M_sun`). In all three, RVS proves the companion contributes `<3%` of the optical light, but the luminous giant primary (`R_1 = 11.5–39.8 R_sun`) prevents optical-MIR SEDs alone from ruling out an inner twin-dwarf pair without UV spectroscopy.

---

## 4. Crucial Audit Falsifications: RVS Photocenter Dilution, Compact Triples & Asteroseismology

Our multi-modal audit caught **14 specific impostors** among ostensibly high-significance (`sig = 12–340`) Gaia DR4 Class III candidates:

1. **RVS Falsification of Apparent `3.09 M_sun` BH Candidate `Gaia DR4 5334837289917463424` (`P1019`, `P = 25.66 d`):** Despite `82` clean raw astrometric transits (`rχ² = 0.779`, `CV_scan9 = 11.7×`), `25` raw `RvsEpochParametersSingle` epochs measure **`K_1 = 15.98 ± 0.51 km/s` (`Δχ² = 1,008.3`) versus the `59.51 km/s` dark-photocenter prediction (`0.27×`)**, proving `a_0 ≈ 3.7 a_1` (photocenter-amplified variability/blend with `G_sig = 20.5 mmag`; true companion mass `~0.25 M_sun`).
2. **RVS Photocentric-Dilution Falsifications (`K_1,RVS > 1.45 K_1,pred`):** In `4056018027443145728` (`23.85` vs `11.86 km/s`, `2.01×`), `4258972725605781888` (`24.55` vs `14.37 km/s`, `1.71×`), and `4056386986690033536` (`31.93` vs `20.91 km/s`, `1.53×`), a luminous secondary pulls the photocenter toward the barycenter (`a_0 < a_1`), shrinking `K_1,pred` while inflating spectroscopic `f(M)`.
3. **Pre-Registered Gate V3 Catching Known Compact Hierarchical Triple `KOI-6938` (`2126832448810860160`):** Both Gaia astrometry (`86` transits) and `40` RVS epochs (`K_1 = 32.55` vs `29.58 km/s`) mimic a dark `1.62 M_sun` neutron star around a red giant, but our SED Gate V3 (`Δχ²_triple = 6.7 < 25`) automatically flagged it as triple-degenerate — and SIMBAD confirms it is `KIC 7955301`, a compact red-giant + eclipsing-binary hierarchical triple (Gaulme+2022).
4. **Kepler Asteroseismic Mass Revision on `KIC 9946213` (`2127739236664163968`):** Gaia DR4 unlocks the first astrometric inclination (`i = 123.5 ± 1.3°`, `P = 433.12 d, e = 0.061`) on this circularized giant binary, where `nss_masses` assumed `M_1 = 2.66 M_sun` (`-> M_2 = 1.64 M_sun`). Cross-matching Yu+2018 Kepler asteroseismology (`ν_max = 111.1 μHz, Δν = 9.84 μHz`) fixes `M_1,seis = 1.37 ± 0.05 M_sun`, revising `M_2` downward to **`1.11 ± 0.05 M_sun`** (a massive CO/ONe white dwarf or twin-K-dwarf pair rather than a neutron star).

---

## 5. Caveats, Limitations & Falsifiable Follow-Up Predictions

- **Spectroscopic verification of `G = 14.8–15.9` pure-astrometric discoveries:** Four of our six strict Gate V1–V4 novel discoveries (`5334842826186293888`, `KOI-5468`, `2136131607059465856`, `2078065642087845120`) are fainter than Gaia RVS's per-transit single-epoch threshold (`G_RVS > 13.5`) and therefore remain **candidates** until 2–4 medium-resolution optical spectra confirm single-lined (`SB1`) reflex motion at their predicted semi-amplitudes (`K_1 = 24.6, 16.4, 23.6, and 17.3 km/s`, respectively) and rule out exotica such as close double-white-dwarf (`WD+WD`) inner pairs (`L_2 << L_1`, undetectable in optical–MIR SEDs).
- **Saturated L2 inner cores on `G < 14.5` stars in wide-band `P1087` `F146`:** While `5334842826186293888` (`P1019` `F106/F158/F184`) and `2104775798879083392` (`P1087` `F146`) are `100%` unsaturated (`sat_px = 0`) down to `0.11"`, brighter `G = 11.8–14.8` stars saturate their inner `r ≤ 0.25"–0.45"` pixels in deep `F146` L2 exposures, restricting Roman direct-imaging contrast on those brighter hosts to `r ≥ 0.55"–1.00"` (`Δm_5σ ≈ 6.5–8.5 mag`).
- **Reproducibility:** Every script (`00` through `06`), pre-registered `RULES.md`, derived scorecard/cut-flow CSVs, raw transit & RVS epoch CSVs for `5334842826186293888` and `Gaia-BHOI-043`, and deterministic stdlib offline verifier (`verify_offline.py`) are attached under `findings/code/roman-gaia-dr4-dormant-bh-remnant-candidates/`.
