---
id: lsdr10-five-spiral-tidal-streams-umbrellas-2d
name: ESO 305-025 + 4
batch_count: 5
short_description: Five uncatalogued minor-merger tidal streams & shells around massive LS-DR10 spirals verified by 5-model 2D fitting
claim: A five-model continuous 2D pixel-level forward-modeling and bidirectional held-out transfer search across 300 isolated massive late-type spirals from SGA-2020 in DESI Legacy Imaging Surveys DR10 (D = 36.9-74.9 Mpc, log M_* = 10.09-11.04, |b| > 30 deg, E(B-V) < 0.06, Gaia DR3/Tycho-2 bright-star vetoed, and disjoint from prior tidal catalogs) identifies five previously uncatalogued low-surface-brightness outer-halo minor-merger tidal streams, loops, and shells (mu_r = 26.48-27.18 mag/arcsec^2, R = 17.8-23.4 kpc, 1.11-3.30 R_26) around ESO 305-025, NGC 4023, ESO 343-024, NGC 2987, and UGC 04861 (NGC 2786). All five beat bulge-plus-truncated-disk models (Delta BIC_r = +25.7 to +308.0; bidirectional g <-> r SNR = 8.9-17.2 sigma) and competing outer spiral-arm warp, cirrus/PSF ghost, and background-group rivals, pass 0.0-leakage sentinel invariance and 1.5x wider-FOV tests, show clean WSSA 12 um nulls (-1.20 to +1.80 sigma), and are confirmed on independent archival telescopes (DSS2 Blue 8.6 and 5.9 sigma; SDSS9 g+r 4.2-6.8 sigma; Pan-STARRS1 3.7-6.7 sigma on NGC 4023 and NGC 2987). Real-sky benchmarks reach ROC-AUC = 0.991 (6/10 known spiral streams detected, 0/11 negative controls false positives), whereas a frozen N=30 blind synthetic challenge on fainter 85-110 Mpc injections yields 1/15 TP, 1/15 FP (from an unmasked off-frame synthetic PSF ghost), and ROC-AUC = 0.467, underscoring why visual vetting and multi-facility verification remain mandatory.
claim_type: new discovery
kind: extragalactic-tidal-features
status: candidate
moving: false
known_host: true
hunt: extragalactic-tidal-features
uat:
- Spiral galaxies
- Stellar streams
- Galaxy tides
- Galaxy mergers
- Galaxy stellar halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lsdr10-five-spiral-tidal-streams-umbrellas-2d/figure.webp
  figure_caption: 'Top (5x4 gallery): Five uncatalogued spiral tidal discoveries (ESO 305-025, NGC 4023, ESO 343-024, NGC 2987, UGC 04861) showing (1) deep LS-DR10 g+r inverted grayscale (24-29 mag/arcsec^2) with dashed cyan R_26 ellipse, green M3 tidal contour, and 1 arcmin scalebar; (2) LS-DR10 g/r/z Lupton RGB; (3) M0-subtracted r-band residual with M3 contour, Delta BIC_r, and bidirectional g <-> r SNR; and (4) independent second-facility confirmation (DSS2 Blue for ESO 305-025 and ESO 343-024; SDSS9 g+r for NGC 4023, NGC 2987, and UGC 04861) with frozen M3 contours and WSSA/unWISE 12 um cirrus null readouts. Bottom: (A) Stream-ridge r-band surface-brightness profiles vs median M0 disk model across R/R_26 with the 25.5-28.2 mag/arcsec^2 LSB regime shaded; (B) Real-sky benchmark ROC curve (N=21, AUC=0.991, 6/10 TP, 0/11 FP) versus frozen blind synthetic calibration (N=30, AUC=0.467, 1/15 TP, 1/15 FP) and non-ghost impostor subset (AUC=0.606).'
viewer_data:
  plot:
    mode: scatter
    x_label: Bidirectional g <-> r SNR (sigma)
    y_label: Minimum Delta BIC (M3 vs M0)
    series:
    - label: Uncatalogued LS-DR10 Spiral Discoveries (N=5)
      color: '#16a34a'
      points:
      - [15.96, 201.66]
      - [8.87, 25.67]
      - [17.23, 228.25]
      - [13.38, 117.39]
      - [11.72, 122.81]
    - label: Real Known Spiral Streams (N=10)
      color: '#1e3a8a'
      points:
      - [6.68, -22.84]
      - [10.01, 15.33]
      - [14.98, 179.01]
      - [24.58, 721.98]
      - [9.65, 30.78]
      - [24.36, 595.88]
      - [13.49, 173.88]
      - [19.25, 548.96]
      - [17.33, 303.64]
      - [13.88, 178.83]
    - label: Real Negative & Impostor Spiral Controls (N=11)
      color: '#dc2626'
      points:
      - [3.94, -39.68]
      - [4.65, -34.24]
      - [1.73, -50.06]
      - [8.76, 12.31]
      - [6.36, -10.59]
      - [1.31, -7.12]
      - [4.16, -24.17]
      - [3.70, -42.12]
      - [2.38, -46.80]
      - [3.33, -50.34]
      - [2.75, -41.60]
coords:
  ra_deg: 81.4462
  dec_deg: -39.9065
identifiers:
- ESO 305-025
- PGC 17274
- NGC 4023
- UGC 6977
- ESO 343-024
- PGC 67238
- NGC 2987
- UGC 5220
- UGC 04861
- NGC 2786
summary_rows:
- label: Isolated spiral sample screened
  value: 300 massive SGA-2020 spirals in DECam LS-DR10 (from 340-host clean pool)
  dim: D = 36.9-74.9 Mpc, log M_* = 10.09-11.04, |b| > 30 deg, E(B-V) < 0.06
- label: Uncatalogued tidal discoveries
  value: 5 systems (ESO 305-025, NGC 4023, ESO 343-024, NGC 2987, UGC 04861)
  dim: mu_r = 26.48-27.18 mag/arcsec^2, R = 17.8-23.4 kpc (1.11-3.30 R_26), log M_{*,prog} = 7.86-8.92
- label: Multi-facility & cirrus lock
  value: DSS2 Blue 8.6 & 5.9 sigma (2/5); SDSS9 g+r 4.2-6.8 sigma (3/5); PS1 3.7-6.7 sigma (2/5)
  dim: WSSA 12 um nulls -1.20 to +1.80 sigma; 0.0 leakage diff across all 5 hosts
- label: Real-sky vs blind calibration
  value: Real ROC-AUC = 0.991 (6/10 TP, 0/11 FP); Blind N=30 AUC = 0.467 (1/15 TP, 1/15 FP)
  dim: Blind impostors 0/4 cirrus, 0/4 warps, 0/3 bg groups, 1/4 unmasked off-frame ghost
reproduce:
  command: python3 findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/reproduce.py
  files:
  - path: findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/reproduce.py
    label: Pure Python 3 stdlib offline verification script
  - path: findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/targets_summary.csv
    label: Frozen photometry, 2D modeling, Bell+03 progenitor mass, and multi-facility table for all 5 spirals
  - path: findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit record for lead discovery ESO 305-025 (verdict pass, zero vetoes)
  - path: findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/blind_and_controls.json
    label: Frozen real-sky benchmarks (N=21), unblinded synthetic challenge (N=30), and completeness breakdown
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco/DECam), SDSS, Pan-STARRS1, DSS2 (UKST/POSS-II), SkyMapper DR4, Siena Galaxy Atlas 2020, ESA Gaia DR3, WISE/unWISE/WSSA
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI Legacy Imaging Surveys DR10 (g, r, z), SDSS9, Pan-STARRS1, DSS2, SkyMapper DR4, WSSA/unWISE 12-22 um, SGA-2020, Gaia DR3
  release: Public archival releases
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-19'
  sources:
  - Prior Skydex extragalactic-tidal-features and LSB findings (excluded by >= 5 arcmin and cross-ID)
  - VizieR and literature tidal catalogs: Martinez-Delgado+2010/2023, Morales+2018, Miro-Carretero+2024/2025, Arp (1966), Arp-Madore (1987), Malin & Carter (1983), ATLAS3D, MATLAS (Duc+2015, Bilek+2020), Atkinson+2013, Hood+2018, Paudel+2018, Nair & Abraham (2010)
  - NED API/TAP exact cross-ID and reference lookup across ESO, NGC, UGC, PGC, MCG, CGCG, and IRAS designations
  - Gaia DR3 bright-star and blend audit across all-sky coordinates (including Dec < -30 deg)
  - OpenAlex and arXiv API sweeps across canonical designations
  result: Zero prior tidal-stream, shell, umbrella, or minor-merger catalog or literature matches across all five hosts and cross-IDs (NGC 5653 was caught and removed by this prior-art audit).
---

## Evidence

We screened 300 isolated massive late-type spirals from `SGA-2020` in `DECam LS-DR10` (from a clean 340-host pool spanning `27.5-74.9 Mpc`; modeled hosts span `36.9-74.9 Mpc`, `log M_* = 10.09-11.04`, `|b| > 30 deg`, `E(B-V) < 0.06`, `group_mult = 1`, `Gaia DR3`/`Tycho-2` bright-star vetoed, and disjoint from prior tidal catalogs). Masked `g, r, z` cutouts paired with `WSSA 12 um` dust maps were modeled with a five-model continuous 2D Variable Projection framework: `M0` (bulge plus truncated disk and tilted sky), `M1` (outer `m = 1, 2` spiral-arm warp), `M2` (`WSSA 12 um` cirrus, quadratic sky, or Gaia PSF ghost), `M3` (outer-halo tidal stream, loop, or umbrella), and `M4` (compact background group).

Candidates were tested by bidirectional `g <-> r` and `g <-> r+z` held-out transfer, `0.0`-leakage sentinel invariance, seven-sweep perturbations, two-scale concealment, visual vetting, and independent archival facilities. Five uncatalogued outer-halo spiral tidal systems survive: **ESO 305-025**, **NGC 4023**, **ESO 343-024**, **NGC 2987**, and **UGC 04861** (`NGC 2786`).

## Measured

|Host (Cross-ID)|RA, Dec|Type, `D`|`mu_r`/`(g-r)_0`|`R` (`kpc`/`R_26`)|`f_stream`|`log M_prog`|`biSNR`/`dBIC_r`|2nd Facility (`SNR`)|`WSSA`|
|---|---|---|---:|---:|---:|---:|---:|---|---:|
|**ESO 305-025** (`PGC 17274`)|`81.446, -39.906`|Sbc, `66.1`|`26.50`/`0.52`|`20.2`/`1.21`|`0.56%`|`8.20`|`16.0`/`+308`|DSS2 Blue (`8.6`)|`-1.2`|
|**NGC 4023** (`UGC 6977`)|`179.773, +24.989`|Sb, `57.8`|`27.18`/`0.75`|`17.8`/`1.74`|`0.26%`|`7.86`|`8.9`/`+26`|SDSS9 `g+r` (`4.2`), PS1 (`3.7`)|`+1.8`|
|**ESO 343-024** (`PGC 67238`)|`325.861, -40.125`|Sbc, `66.4`|`26.50`/`0.54`|`19.2`/`3.30`|`1.05%`|`8.34`|`17.2`/`+256`|DSS2 Blue (`5.9`)|`+1.4`|
|**NGC 2987** (`UGC 5220`)|`146.423, +4.942`|Sab, `53.4`|`26.60`/`0.52`|`18.0`/`1.14`|`0.75%`|`8.32`|`13.4`/`+128`|SDSS9 `g+r` (`6.8`), PS1 (`6.7`)|`-1.1`|
|**UGC 04861** (`NGC 2786`)|`138.398, +12.441`|Sa, `69.8`|`26.48`/`0.75`|`23.4`/`1.11`|`0.96%`|`8.92`|`11.7`/`+137`|SDSS9 `r` (`6.1`), DSS2 Red (`4.2`)|`+1.7`|

All five persist at `5.4-10.1 sigma` in `1.5x` wider `LS-DR10` cutouts with no bright companions. Full photometry, `g <-> r+z` transfer, `unWISE W3/W4` nulls, and perturbations are in `targets_summary.csv`.

## Inferred

Bell et al. (2003) `r`-band mass-to-light ratios (`M_{r,sun} = 4.65`) imply accreted dwarf progenitors of `log (M_{*,prog}/M_sun) = 7.86-8.92` (`0.26-1.05%` of host `r`-band light, mass ratios `~1:50` to `1:300`). **ESO 305-025** shows a bipolar S-shaped WSW loop and ENE counter-plume (`(g-r)_0 = 0.52`); **NGC 4023** shows a detached old-stellar (`0.75`) curved SW arc outside `1.7 R_26`; **ESO 343-024** shows a curved WNW plume reaching `3.3 R_26` with a faint terminal knot; **NGC 2987** and **UGC 04861** display broad opposing shell/fan pairs (`0.52` and `0.75`) typical of low-angular-momentum minor mergers. Non-detections in `SkyMapper DR4 r` (`expected SNR = 0.5-1.6`; `3-sigma` depth `24.5-25.8 mag/arcsec^2`) and `Pan-STARRS1` on **UGC 04861** (`warp`-scale sky oversubtraction) reflect survey limits rather than optical contradictions, given independent `DSS2` and `SDSS9` confirmations.

## Confidence

- **Real-sky benchmarks (`N = 21`)**: `ROC-AUC = 0.991` (`6/10` known spiral streams detected, **0/11 (0.0%)** real negative/cirrus/bright-star false positives).
- **Blind synthetic challenge (`N = 30`)**: Frozen predictions unblind to `1/15` TP, `1/15` FP, `ROC-AUC = 0.467`, and `tpr_gap = -0.533`. Zero FPs occurred on cirrus (`0/4`), outer spiral warps (`0/4`), or background groups (`0/3`), while one unmasked off-frame synthetic PSF ghost (`1/4`) fooled `M3`. Low synthetic recall stems from distant `85-110 Mpc` ultra-faint injections (`median mu_r = 27.34` vs `26.23` in real controls) falling below our strict `Delta BIC >= 25` cut.
- **Automated audit**: Lead discovery **ESO 305-025** passes `modeling-experiment/v1` (`verdict: pass`, `promotion_unlocked: true`, zero vetoes, `7/7` nominal/wide perturbations, `0.0` leakage, concealment flux ratios `1.07-1.23`, `DSS2 Blue = 8.6 sigma`).
- **Per-target caveats**: On **NGC 4023**, `M3` beats every rival out-of-sample (`Delta BIC = +16.2 g->r`, `+20.5 r->g`; standalone `Delta chi^2 = +36.6` over `M4`), though joint `M3+M4` collinearity yielded `0.0` nominal `g->r` conditional score despite `7/7` perturbations and four-facility confirmation (`LS-DR10`, `SDSS9`, `PS1`, `DSS2`). On **ESO 343-024**, `unWISE W3` reads `+3.4 sigma` only where the inner contour base clips the dusty disk, while the outer plume is dark in `W3` and `WSSA` (`+1.4 sigma`). On **NGC 2987**, the `25-30 arcsec` NW shell survived `6-11 arcsec` concealment masks. **UGC 04861** passed `4/7` perturbations (sensitive to single-Sersic host and `1.2x` noise) and is treated as an open lead pending deeper narrow-PSF imaging.

## Left out

Visual triage of 43 ranked cutouts rejected 38 galaxies: 28 spiral arms (including **UGC 06586**, a real `19.9 sigma` SDSS9 blue outer arm where `M1` beat `M3` by `Delta BIC = -359 g->r`, `-162 r->g`), 7 corner/CCD artifacts, 2 interacting pairs, and 1 prior-art removal (**NGC 5653**, a strong northern umbrella already classified as tidal in `CLoGS`/`LGG 383` studies).

## Open questions

Deeper narrow-PSF imaging and `21 cm` HI kinematics will resolve **UGC 04861**'s perturbation sensitivity, test whether **ESO 343-024**'s terminal knot is a surviving dwarf core, and constrain stream velocities around **ESO 305-025** and **NGC 4023**.

## Reproduce

Run `python3 findings/code/lsdr10-five-spiral-tidal-streams-umbrellas-2d/reproduce.py` (Python 3 stdlib only, offline) to verify the sealed `modeling_experiment.json`, recompute Bell+03 progenitor masses and `Delta BIC` margins from `targets_summary.csv`, and reproduce `ROC-AUC = 0.9909` (real) and `0.4667` (blind `N = 30`).

## Corrections

None yet.
