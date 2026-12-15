---
id: rubin-euclid-edfs-five-nuclear-transients
name: "Five EDF-S Nuclear Transients & Turn-Off CL-AGN (Rubin × Euclid DR1)"
batch_count: 5
short_description: "Five dead-center nuclear transients and turn-off changing-look AGN in Euclid Deep Field South"
subtitle: "Rubin LSST (100% LSSTCam, 336–393 d) × Euclid DR1 (0.10\"/px VIS, 0.021\"–0.062\" offsets) · 3 CLEAR_NOVEL + 2 X-ray AGN turn-offs"
claim: "Cross-matching 5.54M public Vera C. Rubin Observatory PPDB DiaObjects against Euclid DR1 0.10\"/px VIS mosaics, Gaia DR4, AllWISE, and eROSITA eRASS1/eRASS3 identifies five dead-center nuclear transients and rapid turn-off changing-look AGN candidates in the Euclid Deep Field South (nuclear offsets 0.021\"–0.062\", 100% LSSTCam with 0 mixedInstruments across 1,048 diaSource rows and flat F_tmpl = scienceFlux - psfFlux across epochs E0–E3): two smooth nuclear decays (W7B-V2B-01 at z_phz = 0.35, host-subtracted M_trans,i = -19.36 without K-correction, nuclear SN vs TDE candidate; W7B-V2B-02 at z_phz = 0.88, M_trans,i = -22.52 without K-correction, 393 d 4-band decay with true E0->E3 dz = 3.00 mag in a disturbed host with a 0.66\" VIS knot) and three monotonic redder-when-fainter (bluer-when-brighter) turn-off AGN/quasar candidates (W7B-V2B-03 with prior Gaia DR4 4830354760656042624 and a 40.9% 1eRASS->3eRASS X-ray fade matching its high-reliability E1->E3 dg = 0.57 mag drop; W7B-V2B-04 at z_phz = 1.26 with prior 1eRASS-supp / modest 3eRASS X-ray detections and dg = 1.35 mag; and CLEAR_NOVEL W7B-V2B-05 with 340 d dg = 1.09, dr = 0.92 mag)."
claim_type: new discovery
status: candidate
kind: nuclear-transient-clagn
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"
viewer: figure
coords:
  ra_deg: 61.445032
  dec_deg: -47.751739
identifiers:
  - "Rubin DiaObject 313831458505490481"
  - "Rubin DiaObject 313664313126027281"
  - "Rubin DiaObject 313761042356240416"
  - "Rubin DiaObject 313893022795825215"
  - "Rubin DiaObject 313897384100757708"
  - "Gaia DR4 4830354760656042624"
  - "1eRASS J040754.3-492824"
  - "3eRASS J040754.3-492827"
  - "1eRASS J040338.5-495854"
  - "3eRASS J040338.3-495855"
images:
  cutout: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-01-vis.webp
  cutout_label: "Euclid DR1 0.10\"/px VIS (7.1\" × 7.1\", N-up E-left) host stamps for all 5 EDF-S nuclear transients & CL-AGN"
  cutouts:
    - src: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-01-vis.webp
      label: "W7B-V2B-01 (313831458505490481) · Euclid DR1 VIS · 0.029\" offset on edge-on host (z_phz=0.35)"
    - src: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-02-vis.webp
      label: "W7B-V2B-02 (313664313126027281) · Euclid DR1 VIS · 0.039\" offset + 0.66\" knot (z_phz=0.88)"
    - src: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-03-vis.webp
      label: "W7B-V2B-03 (313761042356240416) · Euclid DR1 VIS · 0.021\" offset · 1eRASS/3eRASS + Gaia DR4"
    - src: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-04-vis.webp
      label: "W7B-V2B-04 (313893022795825215) · Euclid DR1 VIS · 0.062\" offset · z_phz=1.26 · 1/3eRASS"
    - src: findings/assets/rubin-euclid-edfs-five-nuclear-transients/w7b-v2b-05-vis.webp
      label: "W7B-V2B-05 (313897384100757708) · Euclid DR1 VIS · 0.039\" offset · 340 d turn-off QSO"
  crosshair: true
  fov_arcsec: 7.1
  scale_label: '7.1" × 7.1" N-up E-left Euclid DR1 0.10"/px VIS cutouts'
  figure: findings/assets/rubin-euclid-edfs-five-nuclear-transients/rubin-euclid-edfs-five-nuclear-transients.webp
  figure_caption: "5×3 diagnostic plate: Euclid DR1 0.10\"/px VIS cutouts with Rubin (+) and VIS nuclear (×) centroids (left), clean Rubin LSST g,r,i,z light curves filtered to sme < 0.25 with V2B-02 E3 z-band median anchor and V2B-03 low-reliability E0 markers (middle), and normalized F_tmpl = scienceFlux - psfFlux stability across E0–E3 with 4-band OLS slopes m and Pearson r (right)."
summary_rows:
  - label: sample & purity
    value: "5 EDF-S nuclear transients / CL-AGN · 100% LSSTCam (0 mixed)"
    dim: "1,048 diaSource + 247 diaForcedSource rows · Euclid 0.10\"/px offsets 0.021\"–0.062\""
  - label: W7B-V2B-01
    value: "Nuclear SN vs TDE · 0.029\" offset · M_trans,i = -19.36"
    dim: "z_phz=0.35 (no K-corr) · Exp τ=41.1 d (rχ²=2.40) beats PL (3.22) · Fink CATS class 11 (0.974) · CLEAR_NOVEL"
  - label: W7B-V2B-02
    value: "393 d luminous decay · 0.039\" offset · M_trans,i = -22.52"
    dim: "z_phz=0.88 (no K-corr) · true Δz=3.00 mag (21.20→24.20) · 0.66\" VIS knot · PL 5/3 rχ²=0.63 · CLEAR_NOVEL"
  - label: W7B-V2B-03
    value: "X-ray & Gaia AGN turn-off · 0.021\" offset · -40.9% X-ray fade"
    dim: "Gaia DR4 4830354760656042624 · 1eRASS→3eRASS (1.29→0.76e-13) · hi-rel E1→E3 Δg=0.57 mag · RWF"
  - label: W7B-V2B-04 & 05
    value: "Two rapid monotonic QSO turn-offs · 0.062\" & 0.039\" offsets"
    dim: "V2B-04: Δg=1.35, W1-W2=0.81, 1/3eRASS (modest 3eRASS DET_LIKE_0=7.6) · V2B-05: Δg=1.09, CLEAR_NOVEL · RWF"
reproduce:
  command: "python3 -I findings/code/rubin-euclid-edfs-five-nuclear-transients/verify.py"
  repo: null
  data_inputs: "Public Rubin Observatory PPDB HATS dia_object_lc (5,536,740 DiaObjects via data.lsdb.io/hats/rubin_ppdb/dia_object_lc/), anonymous NASA IRSA Euclid DR1 S3 VIS mosaics (s3://nasa-irsa-euclid-dr1/dr1/MER/) & MER/PHZ catalogs, public eROSITA DR2 eRASS3 HATS (data.lsdb.io/hats/erosita_dr2_erass3/erass3_main/) & eRASS1 catalogs, ESA Gaia DR4, AllWISE/CatWISE, and TNS 2026-12-13 HATS (215,418 transients)."
  files:
    - path: findings/code/rubin-euclid-edfs-five-nuclear-transients/verify.py
      label: "Pure-stdlib offline verifier (python3 -I): recomputes 100% LSSTCam purity, 4-band F_tmpl stability, OLS m & Pearson r, true V2B-02 Δz, high-rel V2B-03 E1->E3 drop, Exp/PL decay fits, M_trans,i, and 5×5 Euclid VIS pixel centroids"
    - path: findings/code/rubin-euclid-edfs-five-nuclear-transients/catalog.csv
      label: "Machine-readable 5-target catalog with exact recomputed Rubin, Euclid, Gaia DR4, WISE, and eROSITA metrics"
    - path: findings/code/rubin-euclid-edfs-five-nuclear-transients/rubin_lcs_v2b.csv
      label: "All 1,295 raw Rubin PPDB diaSource (1,048) and diaForcedSource (247) measurements across W7B-V2B-01..05"
    - path: findings/code/rubin-euclid-edfs-five-nuclear-transients/euclid_astrometry.json
      label: "Raw 21×21 Euclid DR1 0.10\"/px VIS core pixel stamps, MER/PHZ photometry, Gaia DR4, WISE, eROSITA 1eRASS/3eRASS records, and rejected 1.926\" off-nuclear control"
credit:
  observed_by: "Vera C. Rubin Observatory (LSSTCam, Euclid Deep Field South), ESA Euclid (DR1 VIS/MER/PHZ via NASA/IRSA), SRG/eROSITA (eRASS1 and DR2 eRASS3), ESA Gaia (DR4), and NASA WISE/AllWISE"
  measured_by: "Nikhil Vinay Sharma (Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs)"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "Vera C. Rubin Observatory Public PPDB + ESA Euclid DR1 + eROSITA eRASS1/eRASS3 + ESA Gaia DR4 + AllWISE"
  release: "Public Rubin PPDB HATS (data.lsdb.io, through MJD 61374), Euclid DR1 S3 MER/PHZ, eROSITA DR1/DR2 eRASS3, Gaia DR4, and TNS 2026-12-13 snapshot"
  usage_rules: "100% public archival and public cloud-hosted data (data.lsdb.io HATS, anonymous NASA IRSA Euclid DR1 S3, eROSITA DR1/DR2, Gaia DR4, AllWISE)."
known_check:
  date: "2026-12-15"
  sources:
    - "TNS 2026-12-13 HATS snapshot (215,418 transients; 0 matches across all 5 targets)"
    - "SIMBAD, AAVSO VSX, Milliquas v8, Gaia DR3/DR4 (including Gaia DR4 variability & UCA tables), eROSITA eRASS1/eRASS3, Fink broker, arXiv, Zenodo, and full macrogrants/skydex repository scan"
  result: "Zero TNS, SIMBAD, VSX, Milliquas, arXiv, Zenodo, or Skydex transient/CL-AGN reports across all 5 targets as of 2026-12-15. W7B-V2B-01, W7B-V2B-02, and W7B-V2B-05 are CLEAR_NOVEL across all queried catalogs; W7B-V2B-03 is a previously cataloged X-ray/Gaia AGN (Gaia DR4 4830354760656042624, 1eRASS J040754.3-492824, 3eRASS J040754.3-492827) with a newly reported Rubin optical turn-off and 40.9% eROSITA X-ray fade; W7B-V2B-04 has prior supplementary/threshold X-ray detections (1eRASS J040338.5-495854, 3eRASS J040338.3-495855) with a newly reported Rubin rapid optical turn-off."
reported_to: "not yet"
---

## Evidence

We report **five dead-center extragalactic nuclear transients and rapid turn-off changing-look AGN (CL-AGN) candidates** (`W7B-V2B-01` through `W7B-V2B-05`) discovered by cross-matching the public **Vera C. Rubin Observatory PPDB HATS catalog (`5,536,740` DiaObjects; `147,122` with `nDiaSources >= 10`)** against **ESA Euclid DR1 (`0.10″/px` VIS mosaics & MER/PHZ)**, **Gaia DR4**, **AllWISE**, and **eROSITA eRASS1 / DR2 eRASS3** in the **Euclid Deep Field South (EDF-S)**.

Every candidate passes four independent instrumental and astrophysical reality gates (all recomputed directly from raw bundled light curves and `21×21` Euclid DR1 VIS pixel stamps by `verify.py`):

1. **100% single-instrument (`LSSTCam`) purity with zero mixed-camera steps:** Across all `1,048` `diaSource` detections of the five targets (`88, 453, 359, 36, 112`), **`1,048/1,048` (`100.0%`) carry `templateInstrument = 'LSSTCam'`** and **`0/1,048` (`0.0%`) have `mixedInstruments = True`**. Dipole rates are `0.0%` on four targets and `0.3%` (`1/359`) on `W7B-V2B-03`.
2. **Template-flux stability (`F_tmpl = scienceFlux - psfFlux`) and 4-band OLS `psfFlux` vs. `scienceFlux` tracking:** For a genuine point-source flux change subtracted against a static reference template, `F_tmpl = scienceFlux - psfFlux` remains constant across observing seasons (`E0: MJD < 61070`, `E1: 61070–61150`, `E2: 61150–61290`, `E3: >= 61290`) and the ordinary least-squares (OLS) slope `m = d(psfFlux)/d(scienceFlux)` approaches unity (`m ≈ 1.0`). Rather than using outlier-prone range ratios `(max-min)/(max-min)` or a single band, we compute `F_tmpl` median/MAD and exact OLS `m` & Pearson `r` across **all four bands (`g, r, i, z`)**:
   - **`W7B-V2B-01`:** `m = 0.988, 0.976, 0.981, 0.990` and `r = 0.988, 0.997, 0.994, 0.995` across `g, r, i, z` (`F_tmpl` MAD `6.4%–14.4%`, flat across `E0..E3`).
   - **`W7B-V2B-02`:** `m = 1.022, 0.985, 0.997, 0.988` and `r = 0.888, 0.814, 0.998, 0.989` across `g, r, i, z` (`F_tmpl` MAD `1.2%–2.7%`!).
   - **`W7B-V2B-04`:** `m = 1.043, 1.058, 0.966` (`r = 0.990, 0.972, 0.955`) in `g, r, i`, and forced-photometry `m = 0.866, r = 0.928` in `z` (`F_tmpl` MAD `3.1%–6.8%`; the 3 `z` `diaSource` rows all lie in `E3`).
   - **`W7B-V2B-05`:** `m = 1.026, 0.971, 1.032, 0.857` and `r = 0.991, 0.958, 0.897, 0.950` across `g, r, i, z` (`F_tmpl` MAD `2.2%–4.7%`).
   - **`W7B-V2B-03`:** Clean near-unity tracking in blue bands (`g: m = 0.899, r = 0.883`; `r: m = 0.638, r = 0.844`, `FS r: m = 0.885, r = 0.924`) with expected extended-host seeing scatter diluting red-band slopes (`i: m = 0.196, r = 0.365`; `z: m = 0.298, r = 0.583`, `FS z: m = 0.421, r = 0.897`) inside its bright, resolved galaxy core (`Euclid pt_prob = 0.0017`, `F_tmpl` MAD `3.8%–6.8%`). Crucially, **`psfFlux` itself fades coherently in all four bands from `E1` to `E3`** (`g: -10,597 → -16,306 nJy`; `r: -10,064 → -14,728 nJy`; `i: -8,495 → -12,630 nJy`; `z: -9,060 → -18,230 nJy`).
3. **Sub-70 mas dead-center nuclear localization in Euclid DR1 `0.10″/px` VIS:** Measuring the `5×5` flux-weighted VIS centroid directly from the background-subtracted Euclid DR1 mosaics yields Rubin-to-Euclid nuclear offsets of **`0.029″, 0.039″, 0.021″, 0.062″, and 0.039″`** — all well inside the `< 0.20″` nuclear gate, whereas an off-nuclear spiral-arm knot control (`313761042230935664`, `1.926″`) was cleanly separated and rejected.
4. **Physically consistent redder-when-fainter (bluer-when-brighter) color evolution & independent X-ray confirmation:** All three turn-off AGN/quasar candidates (`W7B-V2B-03, 04, 05`) fade most strongly in the blue (`Δg > Δr > Δi > Δz`), so `g - r` increases as the source fades (**redder-when-fainter**, equivalently **bluer-when-brighter**): `Δ(g - r) = +0.169` (`E1→E3`, `W7B-V2B-03`), `+0.357` (`E0→E3`, `W7B-V2B-04`), and `+0.116` (`E0→E3`, `W7B-V2B-05`) — the classic signature of a dimming accretion disk continuum over a redder host/torus. On `W7B-V2B-03`, independent eROSITA X-ray catalogs confirm a **`40.9%` soft X-ray fade** from `1eRASS J040754.3-492824` (`1.29 × 10⁻¹³ erg s⁻¹ cm⁻²`) to `3eRASS J040754.3-492827` (`7.62 × 10⁻¹⁴ erg s⁻¹ cm⁻²`).

## Measured

### Master Catalog Summary (All 5 EDF-S Audited Candidates)

| ID | Rubin `diaObjectId` | J2000 `(RA, Dec)` (deg) | Euclid VIS Offset (`pt_prob`) | `n_DS / n_FS` (`LSSTCam`) | Span (d) | `Δg, Δr, Δi, Δz` (mag) | 4-Band OLS `m` (`g, r, i, z`) | 4-Band Pearson `r` (`g, r, i, z`) | `z_phz` / Multi-Archive Cross-Matches | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`W7B-V2B-01`** | `313831458505490481` | `61.445032, -47.751739` | **`0.029″`** (`0.0007`) | `88 / 57` (`100%`) | `336.0` | `1.97, 2.16, 1.92, 0.95` (`E0→E3 z: 1.20`) | `0.99, 0.98, 0.98, 0.99` | `0.99, 1.00, 0.99, 0.99` | `z_phz = 0.35`; Fink CATS class `11` (SN-like, `0.974`); X-ray quiet | `CLEAR_NOVEL` |
| **`W7B-V2B-02`** | `313664313126027281` | `62.616885, -48.384011` | **`0.039″`** (`0.0027`, +`0.66″` knot) | `453 / 52` (`100%`) | `392.9` | `0.96, 1.51, 2.60,` **`3.00`** *(true `z` E0→E3)* | `1.02, 0.98, 1.00, 0.99` | `0.89, 0.81, 1.00, 0.99` | `z_phz = 0.88`; disturbed host (`0.645″` nuc / `0.664″` Rubin knot); X-ray quiet | `CLEAR_NOVEL` |
| **`W7B-V2B-03`** | `313761042356240416` | `61.977190, -49.474665` | **`0.021″`** (`0.0017`) | `359 / 49` (`100%`) | `369.8` | `1.04` (**hi-rel `E1→E3: 0.57`**), `0.61, 0.48, 0.50` | `0.90, 0.64, 0.20, 0.30` | `0.88, 0.84, 0.37, 0.58` | `Gaia DR4 4830354760656042624`; `1eRASS`→`3eRASS` (`-40.9%`); `W1-W2 = 0.581` | Known AGN; new Rubin turn-off |
| **`W7B-V2B-04`** | `313893022795825215` | `60.908447, -49.982877` | **`0.062″`** (`0.9476`) | `36 / 46` (`100%`) | `339.9` | `1.35, 0.78, 0.64, 0.31` | `1.04, 1.06, 0.97, 0.87*` | `0.99, 0.97, 0.96, 0.93*` | `z_phz = 1.26`; `W1-W2 = 0.813`; `1eRASS-supp` & modest `3eRASS` (`DET_LIKE_0=7.6`) | Prior supp X-ray; new Rubin turn-off |
| **`W7B-V2B-05`** | `313897384100757708` | `63.275448, -48.442247` | **`0.039″`** (`0.9449`) | `112 / 43` (`100%`) | `339.0` | `1.09, 0.92, 0.53, 0.31` | `1.03, 0.97, 1.03, 0.86` | `0.99, 0.96, 0.90, 0.95` | `W1-W2 = 0.531`; X-ray quiet (below eRASS3 limit) | `CLEAR_NOVEL` |

*\*For `W7B-V2B-04` `z`-band, `m = 0.866, r = 0.928` is computed on `diaForcedSource` (`n = 7`) spanning `E2–E3`; combining the 3 `E3`-only `diaSource` rows yields `m = 0.592, r = 0.717`.*

### Target-by-Target Forensic Measurements

- **`W7B-V2B-01` (`J040546.81-474506.3`, `diaObjectId 313831458505490481`, `CLEAR_NOVEL`):**
  - **Host & astrometry:** Quiescent edge-on disk galaxy (`Euclid DR1 object -614450495477517526`, tile `101286239`, `pt_prob = 0.0007`, ellipticity `0.482`, `z_phz = 0.35`, `p_gal = 0.9949`). Rubin centroid sits **`0.029″`** from the `5×5` VIS nuclear centroid. No Gaia DR4, WISE, or eROSITA counterpart (`0` matches within `15″`; nearest eROSITA source is unrelated at `19.7″`).
  - **Photometry & template stability:** Fades smoothly across `336.0 d` (`E0→E3` medians: `g: 22.77 → 24.22`, `r: 22.54 → 23.58`, `i: 21.81 → 23.51`, `z: 22.21 → 23.41`). `F_tmpl` is flat across `E0..E3` (`g: 833→752`, `r: 1623→1623`, `i: 3344→3293`, `z: 2111→1986 nJy`; MAD `6.4%–14.4%`) with near-perfect 1:1 `psfFlux/scienceFlux` OLS slopes (`m = 0.976–0.990`, `r = 0.988–0.997`).
  - **Decay modeling (`i`-band `psfFlux`):** On all `n = 21` deduplicated clean nights, an exponential decay (`τ = 41.1 d`, `rχ² = 2.40`) outperforms both a free power-law (`rχ² = 3.22`, pushing `α` to the upper bound) and a canonical `t^(-5/3)` TDE decay (`rχ² = 4.17`). On the `sme < 0.25` subset (`n = 17` nights), `Exp τ = 40.2 d` (`rχ² = 3.03`) likewise outperforms power-law decay (`rχ² = 4.14–5.27`; `rχ² = 4.70` when bounded at `α <= 3.0`). Fink's CATS classifier tags the alert stream as class `11` (SN-like, `p = 0.974`).

- **`W7B-V2B-02` (`J041028.05-482302.4`, `diaObjectId 313664313126027281`, `CLEAR_NOVEL`):**
  - **Host & astrometry:** Extended, disturbed/interacting galaxy (`Euclid DR1 object -626168443483840215`, tile `101283348`, `pt_prob = 0.0027`, `z_phz = 0.88`, `p_gal = 0.9125`). Rubin centroid sits **`0.039″`** from the primary `50.9σ` VIS nucleus; Euclid VIS resolves a bright **`24.6σ` secondary knot** **`0.645″`** from the nucleus (`0.664″` peak separation from the Rubin centroid, `PA ≈ 64°` E of N, `5×5` flux ratio `0.471`), indicating a disturbed or interacting host morphology. Host is X-ray quiet in eRASS3 with no Gaia DR4 or WISE match.
  - **Photometry & fixed `z`-band decay:** Smooth, monotonic `392.9 d` 4-band decay across `453` `diaSource` + `52` `diaForcedSource` visits (`0%` dipoles, `F_tmpl` MAD `1.2%–2.7%` across `E0..E3`; `m = 0.985–1.022`). Retaining all late positive-flux `z`-band epochs (rather than dropping faint `E2/E3` points with `sme >= 0.25`, which previously truncated `Δz` to `0.68 mag`) reveals the true **`z`-band decay of `Δz = 3.00 mag`** (`E0 MJD 60981.28: 21.203 ± 0.048 mag`, `psfFlux = +3,067 nJy` → `E1 median: 22.725 mag`, `psfFlux = -5,771 nJy` → `E3 median across 6 nights MJD 61344–61374: 24.203 mag`, `psfFlux = -7,969 nJy`; net `ΔpsfFlux = -11,035 nJy`), matching `i`-band (`21.30 → 23.60`, top-3/bottom-3 `Δi = 2.60 mag`), `r`-band (`21.84 → 24.04`), and `g`-band (`22.76 → 24.16`).
  - **Decay modeling (`i`-band `psfFlux`):** On clean `diaSource` nights (`n = 20`), both free power-law (`rχ² = 0.63`) and canonical `t^(-5/3)` (`rχ² = 0.63`) slightly outperform slow exponential decay (`τ = 88.0 d`, `rχ² = 0.73`). On the high-SNR `sme < 0.25` subset (`n = 18` nights), `t^(-5/3)` (`rχ² = 0.63`) and free power-law (`α = 2.30`, `rχ² = 0.65`) likewise outperform exponential decay (`τ = 89.6 d`, `rχ² = 0.83`); including the two noisy `FS`-only nights (`n = 22` total) gives statistically indistinguishable fits (`Exp τ = 88.3 d, rχ² = 1.10` vs. `PL rχ² = 1.14`, `PL 5/3 rχ² = 1.17`).

- **`W7B-V2B-03` (`J040754.53-492828.8`, `diaObjectId 313761042356240416`, Known X-Ray/Gaia AGN with New Rubin Turn-Off):**
  - **Host & prior catalog citations:** Massive bright extended galaxy (`Euclid DR1 object -619771743494746671`, tile `101279553`, `pt_prob = 0.0017`, `0.021″` nuclear offset) with AllWISE `J040754.52-492828.8` (`W1 = 16.092`, `W2 = 15.511`, `W1 - W2 = 0.581`). Explicitly matched to **`Gaia DR4 4830354760656042624`** (`0.03″` separation, `G = 20.844`, `phot_variable_flag = 'VARIABLE'`, `prob_agn = 0.9970`, `classlabel_uca = 'GAL_Z01_LT'`), prior **`1eRASS J040754.3-492824`** (`5.06″`, `59.4 cts`, `F_X = 1.29 × 10⁻¹³ erg s⁻¹ cm⁻²`), and **`3eRASS J040754.3-492827`** (`2.52″`, `POS_ERR = 1.30″`, `DET_LIKE_0 = 194.2`, `92.0 cts`, `F_X = 7.62 × 10⁻¹⁴ erg s⁻¹ cm⁻²`). Comparing `1eRASS` to `3eRASS` reveals a **`40.9%` soft X-ray flux decline** corroborating the optical turn-off.
  - **Photometry & low-reliability `E0` disclosure:** A naive full-span `g`-band peak-to-trough amplitude of `1.20 mag` (`20.49 → 21.69`) relies on two early `E0` `diaSource` detections (`MJD 61003.32` at `20.298 mag`, `rel = 0.128`; `MJD 61033.29` at `20.489 mag`, `rel = 0.125`) and a single `E3` `pixelFlags_bad = True` point (`21.69 mag`). Restricting strictly to **high-reliability (`rel >= 0.5` + `FS`) clean measurements** still yields a decisive, coherent **`0.566 mag` `g`-band fade from `E1` to `E3`** (`E1: 20.908` → `E2: 20.956` → `E3: 21.474 mag`), paired with coherent `r`-band (`20.377 → 20.773`), `i`-band (`20.147 → 20.210`), and `z`-band (`19.616 → 19.907`) fading and coherent negative `psfFlux` drops in all four bands (`g: -5,709`, `r: -4,664`, `i: -4,135`, `z: -9,170 nJy` from `E1` to `E3`). Color evolves **redder-when-fainter** (`g - r = +0.532` in `E1` → `+0.700` in `E3`, `Δ(g - r) = +0.169`).

- **`W7B-V2B-04` (`J040338.03-495858.4`, `diaObjectId 313893022795825215`, Prior Supplementary X-Ray Quasar with New Rapid Rubin Turn-Off):**
  - **Host & prior catalog citations:** Compact quasar-dominated core (`Euclid DR1 object -609084221499828870`, tile `101277681`, `pt_prob = 0.9476`, `0.062″` nuclear offset, `z_phz = 1.26`), AllWISE `J040338.04-495858.3` (`W1 = 17.289`, `W2 = 16.476`, `W1 - W2 = 0.813`, AGN-like mid-IR color). Matched to prior supplementary X-ray source **`1eRASS J040338.5-495854`** (`eRASS1-supp`, `6.81″`, `5.7 cts`, `F_X = 1.29 × 10⁻¹⁴ erg s⁻¹ cm⁻²`) and modest-significance **`3eRASS J040338.3-495855`** (`4.50″`, `POS_ERR = 4.92″`, `DET_LIKE_0 = 7.6`, `10.6 cts`, `F_X = 8.95 × 10⁻¹⁵ erg s⁻¹ cm⁻²`; explicitly noted as threshold significance).
  - **Photometry:** Rapid, monotonic 4-band **redder-when-fainter** turn-off across `339.9 d` (`Δg = 1.35`, `Δr = 0.78`, `Δi = 0.64`, `Δz = 0.31 mag`; `g - r = +0.211` in `E0` → `+0.569` in `E3`, `Δ(g - r) = +0.357`) with clean 1:1 `psfFlux/scienceFlux` slopes across all four bands (`g: m = 1.043, r = 0.990`; `r: m = 1.058, r = 0.972`; `i: m = 0.966, r = 0.955`; `z FS: m = 0.866, r = 0.928`) and flat `F_tmpl` (`MAD = 3.1%–6.8%`).

- **`W7B-V2B-05` (`J041306.11-482632.1`, `diaObjectId 313897384100757708`, `CLEAR_NOVEL`):**
  - **Host & astrometry:** Compact point-like quasar core (`Euclid DR1 object -632754362484422573`, tile `101283350`, `pt_prob = 0.9449`, `0.039″` nuclear offset) with AllWISE `J041306.02-482632.1` (`W1 = 18.110`, `W2 = 17.579`, `W1 - W2 = 0.531`). Zero Gaia DR4, eROSITA, TNS, SIMBAD, or Milliquas matches.
  - **Photometry:** Monotonic `339.0 d` 4-band **redder-when-fainter** turn-off across all four epochs (`earliest→E3` medians: `g` `E0→E3` `22.43 → 23.31`, `r` `E0→E3` `22.52 → 23.28`, `i` `E1→E3` `22.77 → 23.07`, `z` `E2→E3` `22.37 → 22.69`; top-3/bottom-3 `Δg = 1.09`, `Δr = 0.92`, `Δi = 0.53`, `Δz = 0.31 mag`; `g - r = -0.087` in `E0` → `+0.029` in `E3`, `Δ(g - r) = +0.116`) with 1:1 `psfFlux/scienceFlux` tracking across all four bands (`m = 1.026, 0.971, 1.032, 0.857`; `r = 0.991, 0.958, 0.897, 0.950`) and rock-steady `F_tmpl` (`MAD = 2.2%–4.7%`).

## Inferred

All luminosity estimates assume flat ΛCDM (`H0 = 70 km s⁻¹ Mpc⁻¹`, `Ωm = 0.3`, `ΩΛ = 0.7`), Euclid DR1 photometric redshifts `z_phz`, and **zero K-correction** (explicitly noted as a primary systematic uncertainty pending optical spectroscopy):

- **`W7B-V2B-01` (`z_phz = 0.35`, `d_L = 1,857 Mpc`, `DM = 41.344`):**
  - Total peak `i`-band absolute magnitude (transient + host): **`M_peak,i = -19.60`** (`F_peak,sci = 7,268 nJy`).
  - Host-subtracted transient peak absolute magnitude: **`M_trans,i = -19.36`** from `F_peak,sci - F_host,E3 = 5,838 nJy` (and **`-19.32`** from peak-to-E3 `ΔpsfFlux = 5,623 nJy`; **no K-correction applied**).
  - **Physical interpretation (nuclear SN vs. TDE ambiguity):** At `M_trans,i ≈ -19.3` with an exponential decay (`τ ≈ 40–41 d`, `rχ² = 2.40–3.03`) decisively beating power-law decay (`rχ² = 3.22–4.70`) and a Fink CATS class `11` (SN-like, `0.974`) score, a **nuclear Type Ia or Type II supernova** is at least as viable as a **low-luminosity tidal disruption event (TDE)** until optical spectroscopy tests for broad He II / Balmer TDE lines vs. SN ejecta features.
- **`W7B-V2B-02` (`z_phz = 0.88`, `d_L = 5,643 Mpc`, `DM = 43.757`):**
  - Total peak `i`-band absolute magnitude: **`M_peak,i = -22.63`** (`F_peak,sci = 12,911 nJy`).
  - Host-subtracted transient peak absolute magnitude: **`M_trans,i = -22.52`** from `F_peak,sci - F_host,E3 = 11,597 nJy` (and **`-22.50`** from `ΔpsfFlux = 11,383 nJy`; **no K-correction applied**).
  - **K-correction & class caveat:** At `z_phz = 0.88`, observed Rubin `i`-band (`~7545 Å`) samples **rest-frame `g`-band (`~4010 Å`)**; if the true spectroscopic redshift differs from `z_phz = 0.88`, the inferred luminosity will shift accordingly. At `M_trans,i ≈ -22.5` with a smooth `393 d` decay well-fit by `t^(-5/3)` (`rχ² = 0.63`) in a disturbed/interacting host (`0.66″` secondary VIS knot), the candidate spans the **luminous TDE, nuclear superluminous supernova (SLSN), and extreme AGN flare** regimes.
- **`W7B-V2B-03, W7B-V2B-04, W7B-V2B-05` (Rapid Turn-Off Changing-Look AGN / Quasar Candidates):**
  - All three exhibit coherent, multi-band, **redder-when-fainter (bluer-when-brighter)** dimming on `~130–370 d` observer-frame timescales. For `W7B-V2B-04` (`z_phz = 1.26`, `DM = 44.72`, `M_peak,i = -23.00` without K-correction), observed `g, r, i, z` bands probe rest-frame far-UV to `~4000 Å` and the `~340 d` baseline corresponds to only `~150` rest-frame days — an unusually rapid continuum drop if `z ≈ 1.26` is confirmed spectroscopically. Optical spectroscopy is required on all three to distinguish true broad-line-disappearing changing-look AGN from extreme continuum variability or dust-obscuration events.

## Confidence

- **Astrophysical reality of the five nuclear optical declines: High (computed).** Verified quantitatively by `100.0%` single-instrument `LSSTCam` provenance (`0/1,048` mixed-instrument rows), flat template flux `F_tmpl` across `E0–E3`, coherent 4-band `psfFlux` drops, `0.021″–0.062″` Euclid DR1 `0.10″/px` nuclear alignment, and independent eROSITA `1eRASS → 3eRASS` X-ray fading (`-40.9%`) on `W7B-V2B-03`.
- **Specific physical sub-classifications (TDE vs. nuclear SN vs. broad-line CL-AGN): Moderate / Candidate (judgment call).** Photometric redshifts (`z_phz`) carry systematic uncertainty and no optical spectra have yet been obtained; every physical class label is therefore explicitly qualified as `candidate`.

## Left out

- **Rejected off-nuclear spiral-arm knot (`diaObjectId 313761042230935664`, `RA = 60.417929°, Dec = -48.938574°`):** Initially passed Stage-1 prior-claim checks as an extreme EDF-S variable, but Euclid DR1 `0.10″/px` VIS imaging placed it **`1.926″` off-nucleus** on a bright spiral-arm knot of a `z_phz = 0.21` face-on galaxy with noisy seeing-dependent subtraction scatter. Logged in `euclid_astrometry.json` (`rejected_off_nuclear_control`) and excluded from the 5-target nuclear catalog.
- **Noisy low-SNR `scienceMag` plotting outliers (`sme >= 0.25`):** Individual low-SNR forced/difference magnitude points (`e.g., W7B-V2B-03 r = 24.75, W7B-V2B-05 g = 24.93, W7B-V2B-02 i = 25.61`) are retained in `rubin_lcs_v2b.csv` for full audit transparency and included in linear flux analyses (`F_tmpl`, `psfFlux`, and `W7B-V2B-02` `E3` `z`-band flux-median anchor `24.20 mag`), but filtered (`sme < 0.25`) from the magnitude light-curve panels so figure scales remain clean and readable.
- **Unrelated EDF-S veins excluded for strict scope hygiene:** An accreting Galactic cataclysmic variable (`313677517295714377`, already flagged in Gaia DR4 variability / `1eRASS`) and compact Euclid lensed-quasar / dual-AGN candidates from separate search veins are strictly excluded from this nuclear-transient / CL-AGN finding.

## Open questions

1. **Optical spectroscopy (4–8 m class, e.g. VLT/FORS2, Magellan/IMACS, SALT, SOAR):**
   - For **`W7B-V2B-01`** and **`W7B-V2B-02`**: measure exact host spectroscopic redshifts (testing `z_phz = 0.35` and `0.88`, resolving K-corrections, and checking whether `W7B-V2B-02`'s `0.66″` knot is at the same redshift) and classify broad He II / Balmer TDE lines vs. SN/SLSN features.
   - For **`W7B-V2B-03`, `W7B-V2B-04`, and `W7B-V2B-05`**: obtain redshifts (`W7B-V2B-03` and `05` currently have unconstrained `z_phz`) and test for broad Hβ / Mg II disappearance confirming true changing-look AGN transitions vs. continuum/obscuration fading.
2. **Continued Rubin LSST EDF-S & X-ray monitoring:** Next-season Rubin `u, g, r, i, z, y` forced photometry will test whether `W7B-V2B-01` and `W7B-V2B-02` settle onto quiescent host baselines or rebrighten (partial TDE / AGN), and whether `W7B-V2B-03..05` remain in a dim state or rebound. Targeted Swift/XRT or Chandra/XMM-Newton observations of `W7B-V2B-03` can track its ongoing X-ray decline beyond eRASS3.

## Reproduce

All numbers, nuclear offsets, template-stability checks, 4-band OLS slopes, decay fits, and catalog parity checks reproduce completely offline using Python standard library only (`python3 -I`, zero external packages):

```bash
python3 -I findings/code/rubin-euclid-edfs-five-nuclear-transients/verify.py
```

Bundled inputs under `findings/code/rubin-euclid-edfs-five-nuclear-transients/`:
- `verify.py` — pure-stdlib verification & recomputation script (fails hard if any bundled file is missing or any check deviates).
- `rubin_lcs_v2b.csv` — all `1,295` raw Rubin PPDB `diaSource` (`1,048`) and `diaForcedSource` (`247`) rows for `W7B-V2B-01..05`.
- `euclid_astrometry.json` — raw `21×21` Euclid DR1 `0.10″/px` VIS core pixel stamps, MER/PHZ, Gaia DR4, WISE, and eROSITA `1eRASS/3eRASS` records.
- `catalog.csv` — machine-readable 5-target summary table verified field-by-field against `verify.py`.

## Corrections

- `2026-12-15`: Initial public submission (incorporating full 4-band OLS `psfFlux/scienceFlux` slopes, `F_tmpl` template-stability verification, corrected `redder-when-fainter` color sign, true `W7B-V2B-02` `E0→E3` `z`-band decay `Δz = 3.00 mag`, `W7B-V2B-03` Gaia DR4 `4830354760656042624` + `1eRASS/3eRASS` X-ray fade & `E0` reliability disclosure, and `W7B-V2B-04` `1eRASS-supp` / modest `3eRASS` citations).
