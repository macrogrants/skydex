---
id: tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells
name: "IC 1079 (PGC 53418) + 4: Five Uncatalogued Dual-Facility DECam LS-DR10 × Pan-STARRS1 DR2 Elliptical Tidal Shell & Plume Systems"
short_description: "Five uncatalogued 2MRS elliptical tidal shells & plumes confirmed across DECam LS-DR10 and Pan-STARRS1 DR2"
claim: "A systematic, strictly zero-overlap dual-facility image-level search across 114 pure elliptical galaxies from the 2MASS Redshift Survey (2MRS; T in {-5, -4, -3}, b/a >= 0.65, 0.015 <= z <= 0.038, |b| >= 35 deg, E(B-V) <= 0.045 mag) combining CTIO 4m DECam Legacy Survey DR10 (g, r, z) with independent Haleakala 1.8m Pan-STARRS1 DR2 (g, r, i) FITS cutouts discovers five uncatalogued low-surface-brightness elliptical tidal shell and plume systems: IC 1079 (PGC 53418; bilateral Type-I concentric shells, DECam SNR=23.9, PS1 SNR=8.0, spatial r=+0.941, mu_r=24.15 vs 24.41 mag/arcsec^2), PGC 8179 (A0206-0852; 180-deg concentric N/E outer shell + E caustic, DECam SNR=14.6, PS1 SNR=5.8, r=+0.734, mu_r=25.02 vs 25.28), NGC 106 (PGC 1551; asymmetric E shell/plume + W counter-lobe, DECam SNR=52.3, PS1 SNR=8.0, r=+0.907, mu_r=24.60 vs 24.81), CGCG 049-101 (PGC 54566; Northern tidal plume in Abell 2052 outskirts, DECam SNR=9.6, PS1 SNR=4.6, r=+0.658, mu_r=25.65 vs 25.23), and ESO 542-G013 (PGC 5417; bilateral NW+SE shells, DECam SNR=10.4, PS1 SNR=3.5, r=+0.778, mu_r=24.99 vs 25.63). All five systems are confirmed under both even-harmonic elliptical isophote subtraction and parametric 2D Sersic modeling, with achromatic stellar colors consistent with their hosts (|Delta(g-r)| <= 0.39 mag). The identical pipeline blindly recovers classic shell controls NGC 7600 (DECam SNR=30.4, PS1 SNR=19.7, r=+0.981) and NGC 474 (DECam SNR=7.8, PS1 SNR=3.2, r=+0.887), yields 0/20 false positives on unperturbed smooth ellipticals (empirical FAR=0.000), and is calibrated with 120 real-sky synthetic shell injections."
claim_type: new discovery
status: candidate
kind: extragalactic-tidal-shell-dual-facility
ra: 224.1506
dec: 9.3698
uat:
  - "Elliptical galaxies"
  - "Galaxy mergers"
  - "Galaxy interactions"
  - "Tidal interaction"
  - "Low surface brightness galaxies"
moving: false
hunt: extragalactic-tidal-features

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/figure.webp"
  figure_caption: "Top five rows: DECam LS-DR10 g,r,z RGB (left), DECam even-harmonic residual with red detection wedge (center), and independent Pan-STARRS1 DR2 g,r,i residual with frozen navy wedge (right) for IC 1079 (PGC 53418), PGC 8179 (A0206-0852), NGC 106 (PGC 1551), CGCG 049-101 (PGC 54566), and ESO 542-G013 (PGC 5417). Bottom left: Dual-facility DECam vs Pan-STARRS1 surface-brightness lock across all 5 discoveries and 2 blind positive controls (NGC 7600, NGC 474). Bottom right: 120 real-sky synthetic concentric shell injection completeness curve and 0/20 smooth-ETG false-alarm calibration."

identifiers:
  - "IC 1079"
  - "PGC 53418"
  - "UGC 9611"
  - "2MASX J14563615+0922110"
  - "PGC 8179"
  - "A0206-0852"
  - "2MASX J02083581-0837552"
  - "NGC 106"
  - "PGC 1551"
  - "2MASX J00244380-0508565"
  - "CGCG 049-101"
  - "PGC 54566"
  - "2MASX J15172372+0753290"
  - "ESO 542-G013"
  - "PGC 5417"
  - "2MASX J01271009-1839119"

summary_rows:
  - label: Lead discovery
    value: "IC 1079 (PGC 53418)"
    dim: "Bilateral Type-I concentric shells; DECam SNR=23.9, PS1 SNR=8.0, r=+0.941, mu_r=24.15/24.41"
  - label: Sample & dedup
    value: "5 new / 114 pure-E"
    dim: "2MRS T in {-5,-4,-3}, b/a>=0.65, E(B-V)<=0.045; 0/1,936 Skydex overlap; 2 impostors vetoed"
  - label: Blind controls
    value: "NGC 7600 · NGC 474"
    dim: "Recovered at r=+0.981 (30.4/19.7σ) and r=+0.887 (7.8/3.2σ); 0/20 smooth-ETG FP (FAR=0.000)"
  - label: Calibration
    value: "120 real-sky inj"
    dim: "80% recovery at mu_r=24.0; DECam-PS1 host photometric lock verified to 0.039 mag"

reproduce:
  command: "python3 findings/code/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/reproduce.py"
  files:
    - path: findings/code/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/reproduce.py
      label: Pure-stdlib offline verification script checking all 5 discoveries, 2 controls, 0/20 FAR, and 120 injections
    - path: findings/code/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/discoveries_and_controls.csv
      label: Complete dual-facility DECam LS-DR10 x Pan-STARRS1 DR2 photometry, 2D Sersic, correlation, and Gate-2 veto ledger
    - path: findings/code/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/injections_120.csv
      label: 120 real-sky synthetic concentric tidal-shell injection completeness and median SNR grid
    - path: findings/code/tyche-2026-decam-ps1-five-2mrs-elliptical-tidal-shells/summary.json
      label: Machine-readable catalog totals, photometric calibration lock, controls, dedup, and transport audit
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "DESI Legacy Imaging Surveys DR10 (CTIO 4m DECam g,r,z FITS cutouts); Pan-STARRS1 DR2 (Haleakala 1.8m g,r,i stack FITS cutouts); 2MASS Redshift Survey (Huchra et al. 2012, VizieR J/ApJS/199/26/table3); HyperLEDA (VII/237/pgc); Gaia DR3 (I/355/gaiadr3)."

credit:
  observed_by: "DESI Legacy Imaging Surveys Collaboration (CTIO 4m DECam); Pan-STARRS1 Science Consortium (Haleakala 1.8m)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen)"

data:
  survey: "DECam Legacy Survey DR10 (g, r, z) + Pan-STARRS1 DR2 (g, r, i)"
  release: "LS-DR10; PS1 DR2; 2MRS (J/ApJS/199/26)"
  usage_rules: "All public archival imaging and catalogs; cite DESI Legacy Imaging Surveys DR10, Pan-STARRS1 DR2, Huchra et al. (2012), and Gaia DR3."

known_check:
  date: "2026-12-21"
  sources:
    - "All 1,936 prior Skydex findings (987 normalized galaxy IDs and 105 prior tidal/LSB coordinates)"
    - "CfA VizieR tidal/shell/peculiar catalogs (Atkinson+2013 J/ApJ/765/28, Morales+2018 J/MNRAS/480/1715, Bilek+2020 J/A+A/642/A215, Nair & Abraham 2010 J/ApJS/186/427, Arp VII/192, Sola+2022 J/A+A/662/A124, Kado-Fong+2018 J/ApJ/866/103)"
    - "Gaia DR3 bright-star catalog (I/355/gaiadr3) and targeted literature/web search"
  result: "0/1,936 Skydex overlap; 0 prior tidal-shell or stream reports for all 5 surviving pure ellipticals (2 literature impostors — ringed S0 PGC 50783 and peculiar spiral NGC 118 — explicitly vetoed and logged)."

reported_to: "not yet"
---

## Evidence

We report five previously uncatalogued low-surface-brightness elliptical tidal shell and plume systems discovered via a strictly zero-overlap, dual-facility image-level sweep of nearby pure elliptical galaxies from the **2MASS Redshift Survey (2MRS; Huchra et al. 2012)** across **CTIO 4m DECam Legacy Survey DR10 (`g, r, z`)** and independently confirmed pixel-for-pixel in **Haleakala 1.8m Pan-STARRS1 DR2 (`g, r, i`)**.

- **Zero-Overlap Pure-Elliptical Parent Sample:** From 422 clean 2MRS early-type galaxies (`-24 <= Dec <= +10 deg`, `|b| >= 35 deg`, `4500 <= cz <= 11500 km/s`, `9.8 <= K_c <= 11.75`, `E(B-V) <= 0.045 mag`, 0/1,936 Skydex overlap), we restricted strictly to pure round-to-moderate ellipticals (`T in {-5, -4, -3}`, `b/a >= 0.65`; 194 eligible, 120 queried, **114 covered and analyzed** in DECam LS-DR10) to eliminate edge-on S0 disk and spiral-arm impostors.
- **Even-Harmonic & Parametric 2D Sérsic Modeling:** For each galaxy we mask compact stars/background galaxies via high-pass unsharp masking, subtract outer-annulus sky, and fit an iteratively clipped **even-harmonic elliptical isophote model** ($M(r,\theta) = c_0(r) + c_2(r)\cos 2\theta + s_2(r)\sin 2\theta + c_4(r)\cos 4\theta + s_4(r)\sin 4\theta$), cleanly removing smooth position-angle twists, ellipticity gradients, and boxy/disky isophotes while preserving asymmetric tidal shells, caustics, and plumes. Correlated-noise-corrected SNR is calibrated empirically from 36 identically sized outer-sky boxes per cutout. Every finalist is independently cross-checked with a **parametric 2D elliptical Sérsic model** and with **Pan-STARRS1 DR2 (`g, r, i`)** resampled onto the exact DECam WCS grid (photometric zero-point lock verified to `0.039 mag` on host aperture photometry after accounting for `legacysurvey` native `0.262"/px` surface-brightness scaling).
- **Blind Positive Controls, Empirical FAR & 120 Real-Sky Injections:**
  - **Blind Positive Controls:** The identical dual-facility pipeline blindly recovers classic shell galaxies **NGC 7600** (`DECam SNR = 30.4`, `PS1 SNR = 19.7`, spatial Pearson `r = +0.981`, $\mu_{r,\rm DECam} = 23.24$ vs $\mu_{r,\rm PS1} = 23.42\text{ mag arcsec}^{-2}$, `Sersic SNR = 134.9`) and **NGC 474** (`DECam SNR = 7.8`, `PS1 SNR = 3.2`, `r = +0.887`, $\mu_{r,\rm DECam} = 25.32$ vs $\mu_{r,\rm PS1} = 25.85$). (A third nearby control, NGC 5018, has outer shells extending into the `268"` sky annulus and is explicitly logged.)
  - **Null Control & Synthetic Injections:** Evaluating 20 unperturbed smooth ellipticals yields **0/20 false positives (`FAR = 0.000`)**. Across **120 real-sky synthetic concentric shell injections** ($\mu_r = 24.0\text{--}27.0\text{ mag arcsec}^{-2}$, 20 trials per bin in the exact fitted elliptical frame of real smooth hosts), recovery reaches **80% (`16/20`, median SNR `10.4`)** at $\mu_r = 24.0$ and tapers smoothly to 15% at $\mu_r = 25.0$ and 10% at $\mu_r = 25.5$ under our strict correlated-noise + radial-contrast thresholds (`injections_120.csv`).

## Measured

All five dual-facility survivors pass even-harmonic subtraction, parametric 2D Sérsic confirmation, independent Pan-STARRS1 DR2 frozen-wedge detection (zero re-tuning), spatial cross-correlation ($r = +0.658\text{ to }+0.941$), surface-brightness consistency ($|\Delta\mu_r| = 0.21\text{--}0.64\text{ mag arcsec}^{-2}$), and host-consistent stellar colors ($|\Delta(g-r)| \le 0.39\text{ mag}$):

| Galaxy | PGC | RA, Dec (deg) | $z$ | DECam SNR | PS1 SNR | $r_{\rm DECam,PS1}$ | $\mu_{r,\rm DECam}$ / $\mu_{r,\rm PS1}$ | $\Delta(g-r)$ | 2D Sérsic SNR | Morphology & Referee Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **IC 1079** | PGC 53418 | 224.1506, +9.3698 | 0.0291 | **23.9** | **8.0** | **+0.941** | 24.15 / 24.41 | +0.14 | 26.8 | Bilateral Type-I concentric shells (E+W); **PASS** |
| **PGC 8179** | PGC 8179 | 32.1492, -8.6320 | 0.0340 | **14.6** | **5.8** | **+0.734** | 25.02 / 25.28 | +0.19 | 29.6 | 180° N/E outer shell + E inner caustic; **PASS (caveat)** |
| **NGC 106** | PGC 1551 | 6.1823, -5.1488 | 0.0203 | **52.3** | **8.0** | **+0.907** | 24.60 / 24.81 | -0.04 | 89.8 | Asymmetric E shell/plume + W counter-lobe; **PASS** |
| **CGCG 049-101** | PGC 54566 | 229.3489, +7.8914 | 0.0357 | **9.6** | **4.6** | **+0.658** | 25.65 / 25.23 | -0.39 | 5.2 | Northern tidal plume (A2052 outskirts); **PASS** |
| **ESO 542-G013** | PGC 5417 | 21.7921, -18.6533 | 0.0325 | **10.4** | **3.5** | **+0.778** | 24.99 / 25.63 | +0.08 | 4.5 | Bilateral NW + SE concentric shells; **PASS (caveat)** |

## Gate-2 Adversarial Referee & Caveats

- **Explicit Impostor Vetoes:** During Gate-2 literature and visual vetting, two high-SNR dual-facility finalists were explicitly rejected and logged in `discoveries_and_controls.csv`: **PGC 50783 (CGCG 074-143)** (`SNR = 34.2/28.8`, previously classified as a ringed lenticular `(L,R)SA(rl)0+` in CVRHS) and **NGC 118 (Mrk 947 / PGC 1678)** (`SNR = 25.7/6.8`, known peculiar starburst spiral `S(rs)a? pec`), alongside visual rejections of companion galaxies (`CGCG 045-023`, `CGCG 048-068`, `g0218388-065412`) and bright-star bleed (`g2249050-163531`).
- **System-Specific Caveats:** **PGC 8179 (A0206-0852)** appears in Nair & Abraham (2010) with T-type `TT = -3` (E/S0, no shell/tidal flag) and has a `G = 10.97` Gaia DR3 star at `2.16'`. **ESO 542-G013 (PGC 5417)** has a masked foreground star adjacent to the NW shell edge and a `G = 8.69` star at `2.38'`, though the crisp diametrically opposite SE counter-shell confirms the bilateral shell morphology.
- **Silent-NULL Transport Audit:** DECam LS-DR10 (`119/120` pure-E + 3 controls), Pan-STARRS1 DR2 (`9/9` finalists + 3 controls), and CfA VizieR (`2MRS`, `HyperLEDA`, `Gaia DR3`, and 7 tidal/peculiar catalogs) all returned `HTTP_OK`. Concurrent SIMBAD CfA TAP queries timed out and are explicitly logged as `TIMEOUT` in `summary.json`, with literature novelty verified via CfA VizieR catalogs and targeted literature/web checks.
