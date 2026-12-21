---
id: tyche-2026-galah-gaia-dr4-southern-halo-streams-null
name: "GALAH DR4 × ESA Gaia DR4 Southern Inner-Halo Stellar Stream Census & Calibrated Null (7,161 Stars)"
short_description: "GALAH DR4 x Gaia DR4 Southern inner-halo stream null (7,161 stars): GD-1 +11.6σ control, 240 inj N_95 < 3.00–3.74"
claim: "A strictly zero-overlap Southern-Hemisphere inner-to-mid halo (Dec < -15 deg, |b| > 15 deg, 1.0 <= d <= 7.0 kpc, [Fe/H] <= -0.8) 6D + withheld high-resolution chemistry stellar-stream search combining 7,161 unmasked GALAH DR4 stars (R = 28,000; 7,732 clean after quality cuts minus 571 stars in 17 Vasiliev & Baumgardt 2021 globular-cluster cores) with official 66-month ESA Gaia DR4 astrometry blindly recovers live positive controls (GD-1 in live ESA Gaia DR4 at Z_OOS = +11.62 sigma with ON = 126 vs OFF = 76; 47 Tuc outer halo in GALAH DR4 at S = 4.48, Z_RV = 5.28 sigma, IQR([Fe/H]) = 0.043) and finds zero surviving novel cold streams above 20 Galactic-latitude-stratified velocity+PM-scrambled null skies (S_null_mean = 4.063, S_null_p95 = 4.545, S_null_max = 4.784; all 25 novel peaks sit at S <= 3.93). Independent untruncated empirical-alpha ESA Gaia DR4 out-of-sample vetting (G = 14.5-16.8) refutes the top novel peaks (Z_OOS_emp = -0.70 to +0.23 sigma across all 5 untruncated leads, falsifying initial TOP-50000 truncation and 4.38x latitude-gradient thick-disk artifacts), and independent referee triage rejects 6/6 top novel peaks unanimously. Across 240 real-sky synthetic cold-stream injections (sigma_v = 5 km/s, sigma_pm = 0.30 mas/yr, d = 2.5-6.0 kpc) at S > 4.784, recovery reaches 80-100% for N_GALAH >= 12-16 (sigma_w = 0.5 deg), bounding undiscovered cold Southern inner-halo streams at 95% CL to N_95 < 3.00-3.74 in the GALAH Southern footprint (< 10.9-13.6 all-sky, f_sky = 0.275)."
claim_type: null-result
status: candidate
kind: southern-inner-halo-stream-calibrated-null
uat:
  - "Stellar streams"
  - "Milky Way stellar halo"
  - "Halo stars"
  - "Stellar kinematics"
  - "Proper motions"
moving: false
hunt: new-stellar-streams

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/figure.webp"
  figure_caption: "A: 20-sky velocity+PM-scrambled null maximum distribution (mean 4.06, max 4.78) vs top 25 blind novel GALAH DR4 peaks (max 3.93) and the 47 Tuc outer-halo control (S = 4.48, Z_RV = 5.28). B: Live untruncated 66-month ESA Gaia DR4 OOS significance contrasting the GD-1 positive control (+11.62 sigma) against the untruncated top novel GALAH peaks (-0.70 to +0.23 sigma). C: 240 real-sky synthetic cold-stream injection completeness curves across d = 2.5-6.0 kpc and sigma_w = 0.5-1.0 deg at S > 4.78. D: Calibrated 95% CL upper limits N_95 in the Southern GALAH inner-halo footprint."

identifiers:
  - "GALAH DR4 Southern Inner-Halo Catalog (7,161 unmasked stars, Dec<-15 deg, 1-7 kpc)"
  - "ESA Gaia DR4 Southern Inner-Halo OOS Sample (G=14.5-16.8)"
  - "NOVEL_GALAH_S01 (refuted peak RA=243.524 Dec=-25.767)"
  - "NOVEL_GALAH_S06 (refuted 4.38x gradient peak RA=287.481 Dec=-55.448)"

summary_rows:
  - label: Southern 6D sample
    value: "7,161 unmasked stars"
    dim: "GALAH DR4 R=28,000 (Dec<-15°, |b|>15°, 1-7 kpc, [Fe/H]<=-0.8; 17 GC cores masked)"
  - label: Live controls
    value: "GD-1 +11.62σ · 47 Tuc 5.28σ"
    dim: "Untruncated ESA Gaia DR4 ON=126/OFF=76; GALAH 47 Tuc IQR([Fe/H])=0.043"
  - label: Nulls & Gaia OOS
    value: "0/6 novel survive"
    dim: "Max S=3.93 < 20-sky null max 4.78; untruncated DR4 OOS Z <= +0.23σ; 6/6 rejected"
  - label: 95% CL limit
    value: "N_95 < 3.00–3.74 (South)"
    dim: "240 real-sky inj (80-100% C at N_GALAH>=12-16, σ_w=0.5°; <10.9-13.6 all-sky)"

reproduce:
  command: "python3 findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/reproduce.py"
  files:
    - path: findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/reproduce.py
      label: Pure-stdlib offline verification script checking 20-sky nulls, controls, 0/6 OOS survivors, and 240 injections
    - path: findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/controls_and_vetted_peaks.csv
      label: Full 6D kinematics, withheld chemistry, live Gaia DR4 OOS, and referee triage table for 2 controls and 6 top novel peaks
    - path: findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/null_20skies.csv
      label: Maximum 1,500-pole scores across all 20 Galactic-latitude-stratified velocity+PM-scrambled null skies
    - path: findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/completeness_grid_240.csv
      label: 240 real-sky synthetic cold-stream injection completeness and 95% CL N_95 grid across d = 2.5-6.0 kpc
    - path: findings/code/tyche-2026-galah-gaia-dr4-southern-halo-streams-null/summary.json
      label: Machine-readable catalog totals, exclusion audit, null ceilings, positive controls, and 95% CL upper limits
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "GALAH DR4 (Buder et al. 2025, DataCentral TAP galah_dr4.mainstartable JOIN vacdynamicstable); Official 66-month ESA Gaia DR4 TAP (gaiadr4.gaia_source); Vasiliev & Baumgardt (2021, VizieR J/MNRAS/505/5978, 170 globular clusters); Mateu (2023) galstreams (387 tracks)."

credit:
  observed_by: "GALAH Collaboration (DR4, Anglo-Australian Telescope); ESA Gaia Mission (Data Release 4)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen)"

data:
  survey: "GALAH DR4 + ESA Gaia DR4"
  release: "GALAH DR4 (mainstartable + vacdynamicstable); ESA Gaia DR4 (66-month astrometry)"
  usage_rules: "All public archival data; cite GALAH DR4 (Buder et al. 2025), ESA Gaia DR4, Vasiliev & Baumgardt (2021), and Mateu (2023)."

known_check:
  date: "2026-12-21"
  sources:
    - "All 1,841 prior Skydex findings including all 6 prior new-stellar-streams submissions (Serpens-24, CorBor-Serpens, Gaia DR4 RVS d>=7 kpc null, DESI DR1 Dec>-15 null, Gaia DR4 RRL d=20-85 kpc null, Roman commissioning)"
    - "Vasiliev & Baumgardt (2021, J/MNRAS/505/5978, 170 Milky Way globular clusters)"
    - "Mateu (2023) galstreams catalog (387 tracks)"
  result: "0.0% survey, footprint, and distance-regime overlap with all 6 prior new-stellar-streams submissions; live positive controls recovered (GD-1 +11.62 sigma, 47 Tuc 5.28 sigma); 0/6 novel peaks survive 20-sky null calibration and untruncated ESA Gaia DR4 OOS."

reported_to: "not yet"
---

## Evidence

We execute a strictly zero-overlap Southern-Hemisphere inner-to-mid halo stellar-stream census combining high-resolution optical spectroscopy from **GALAH DR4** (`R = 28,000`, `galah_dr4.mainstartable` JOIN `vacdynamicstable`, Buder et al. 2025) with **official 66-month ESA Gaia DR4** astrometry (`gaiadr4.gaia_source`).

- **Strict 0.0% Overlap Discovery Lane:** All 6 prior `new-stellar-streams` submissions targeted outer-halo distances ($d \ge 7\text{--}85\text{ kpc}$), Northern/DESI skies ($\delta > -15^\circ$), Gaia RVS-only giants ($|b| > 30^\circ, d \ge 7\text{ kpc}, [\text{M/H}] \le -1.25, \log g \le 3.0$), or tiny Roman commissioning fields. By restricting to **$\delta < -15^\circ$, $|b| > 15^\circ$, $1.0 \le d \le 7.0\text{ kpc}$, and $[\text{Fe/H}] \le -0.8$** (`flag_sp < 32`, `flag_fe_h = 0`, `RUWE < 1.4`), we sweep **7,732** clean GALAH DR4 stars (**7,161 unmasked** after removing 571 stars inside 17 Vasiliev & Baumgardt 2021 globular-cluster cores at $\max(0.50^\circ, 3 r_{\rm scale})$) with 0.0% overlap across all 1,841 prior Skydex findings.
- **1,500-Pole Symmetric-OFF Detector & Live Positive Controls:** Scanning 1,500 uniform Fibonacci poles with ON strip $|\phi_2| \le 1.5^\circ$, symmetric OFF bands $2.5^\circ \le |\phi_2| \le 6.5^\circ$, empirical footprint normalization $\alpha_{\rm emp} = N_{\rm all,ON} / N_{\rm all,OFF}$, coherent 4D kinematic+distance clustering ($|\Delta\mu_{\phi_1}| \le 2.0\text{ mas yr}^{-1}$, $|\Delta\mu_{\phi_2}| \le 1.5\text{ mas yr}^{-1}$, $|\Delta v_{\rm rad}| \le 20\text{ km s}^{-1}$, $|\Delta d|/d \le 0.25$, arc length $\ge 6^\circ$), and withheld $[\text{Fe/H}]$ and $[\text{Mg/Fe}]$ chemistry:
  - **Live ESA Gaia DR4 GD-1 Control:** Querying the exact Koposov+2010 great circle at $(\alpha, \delta) = (148.00^\circ, +34.81^\circ)$ ($G = 16.0\text{--}19.8$, $1,085$ rows, untruncated) yields `ON = 126` vs `OFF = 76` (`OFF+ = 31`, `OFF- = 45`, $\alpha = 0.3135$), recovering GD-1 blindly at **$Z_{\rm OOS} = +11.62\sigma$**.
  - **Live GALAH DR4 47 Tuc Control:** Relaxing the GC core mask to $0.20^\circ$ blindly recovers the 47 Tuc outer halo ($d = 4.52\text{ kpc}$, $v_{\rm rad} = -18.97 \pm 6.34\text{ km s}^{-1}$) at $S = 4.48$ ($Z_{\rm RV} = 5.28\sigma$) with withheld $[\text{Fe/H}] = -0.831$ ($\text{IQR} = 0.043$).
- **20-Sky Scrambled Null & Untruncated ESA Gaia DR4 OOS Refutation:** Across 20 Galactic-latitude-stratified velocity+PM+distance-scrambled null skies preserving exact GALAH DR4 tile positions, maximum scores span $3.64\text{--}4.78$ (**mean $4.063$, p95 $4.545$, max $4.784$**). Every blind novel peak in the unmasked catalog sits below even the null mean (**$\max S = 3.93 < 4.063 < 4.784$**). All top 6 novel peaks (`NOVEL_GALAH_S01`–`S06`) exhibit prograde thick-disk kinematics ($L_Z = +344\text{ to }+1254\text{ kpc km s}^{-1}$, $[\text{Fe/H}] = -0.91\text{ to }-1.42$, $[\text{Mg/Fe}] = +0.26\text{ to }+0.37$) and vanish in untruncated empirical-$\alpha$ ESA Gaia DR4 OOS ($G = 14.5\text{--}16.8$): $Z_{\rm OOS,emp} = -0.014\sigma$ (`S01`), $-0.699\sigma$ (`S02`), $+0.025\sigma$ (`S03`), $+0.002\sigma$ (`S04`), and $+0.232\sigma$ (`S06`, $4.38\times$ Galactic-latitude asymmetry), cleanly falsifying initial `TOP 50000` HEALPix truncation artifacts on `S03`/`S06`. Independent adversarial triage unanimously rejected `6/6` novel peaks.

## Measured

Across **240 real-sky synthetic cold-stream injections** ($\sigma_v = 5\text{ km s}^{-1}$, $\sigma_\mu = 0.30\text{ mas yr}^{-1}$, arc length $25^\circ$, 10 random trials per cell on the real 7,161-star GALAH DR4 sky) evaluated at the exact 0-FP ceiling $S > 4.784$ (`completeness_grid_240.csv`):

| $d$ (kpc) | $\sigma_w$ (deg) | $N_{\rm GALAH}$ | Completeness $C$ | Median $S$ | $N_{95}$ (Southern Footprint) | $N_{95}$ (All-Sky, $f_{\rm sky}=0.275$) |
|---:|---:|---:|---:|---:|---:|---:|
| 2.5 | 0.5 | 12 / 16 / 24 | 90% / 90% / **100%** | 5.40 / 6.23 / 7.27 | **3.33 / 3.33 / 3.00** | 12.1 / 12.1 / **10.9** |
| 4.5 | 0.5 | 12 / 16 / 24 | 80% / 90% / **100%** | 5.59 / 6.10 / 7.80 | **3.74 / 3.33 / 3.00** | 13.6 / 12.1 / **10.9** |
| 6.0 | 0.5 | 12 / 16 / 24 | 90% / **100%** / **100%** | 5.51 / 5.72 / 7.26 | **3.33 / 3.00 / 3.00** | 12.1 / **10.9 / 10.9** |

## Caveats & Silent-NULL Audit

- **Footprint & Metallicity Scope:** Upper limits apply to thin ($\sigma_w \le 0.5^\circ$), cold ($\sigma_v \approx 5\text{ km s}^{-1}$) Southern inner-halo streams ($\delta < -15^\circ, |b| > 15^\circ, 1\text{--}7\text{ kpc}$) with $[\text{Fe/H}] \le -0.8$ and $N_{\rm GALAH} \ge 12$ members; wider warm substructures ($\sigma_w > 1.5^\circ$) or fainter streams below the GALAH magnitude limit ($G \gtrsim 14.5$) require deeper southern spectroscopy (4MOST).
- **Silent-NULL Transport Audit:** DataCentral GALAH DR4 TAP, CfA VizieR Vasiliev & Baumgardt (2021), GitHub `galstreams`, live ESA Gaia DR4 GD-1 control, and 5/6 untruncated ESA Gaia DR4 OOS queries returned `HTTP_OK` (`truncated=False`). Low-latitude peak `NOVEL_GALAH_S05` ($S = 3.63 < 4.78$) hit the 50,000-row cap and is explicitly logged as `TRUNCATED` rather than zero; concurrent CDS SIMBAD TAP cone checks encountered transport errors and are explicitly logged as `ERROR` rather than zero-match assertions, with zero novel peaks claimed as discoveries.
