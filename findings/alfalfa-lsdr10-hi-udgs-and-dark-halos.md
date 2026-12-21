---
id: alfalfa-lsdr10-hi-udgs-and-dark-halos
name: AGC 337077 + 4 Isolated ALFALFA HI-Bearing UDGs & 5 Starless Dark-Halo Candidates
batch_count: 5
short_description: Five newly resolved ALFALFA HI ultra-diffuse galaxies and five vetted starless HI dark-halo candidates in LS-DR10
claim: Five-hypothesis continuous 2D image and 6-catalog 3D isolation modelling of 322 ALFALFA alpha.100 clouds in Legacy Surveys DR10 (plus Subaru HSC-DR3) uncovers 5 isolated HI-bearing ultra-diffuse galaxies (led by HSC-confirmed AGC 337077 and Tractor-shredded AGC 198437; bidirectional g<->r SNR 18.8-53.9, 5/5 perturbation-invariant, 0.0 leakage) and narrows 96 Kwon+25 Q=0 DECam clouds to 5 radio-quiet starless dark-halo candidates (mu_g,3sig = 27.69-27.91, M_HI/L_g > 123-464).
claim_type: new discovery
status: candidate
kind: hi-dark-galaxy-and-udg-census
topic: extragalactic
moving: false
hunt: hi-dark-galaxies
uat:
- Low surface brightness galaxies
- H I line emission
- Neutral hydrogen clouds
- Galaxy dark matter halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-18'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/alfalfa-lsdr10-hi-udgs-and-dark-halos/figure.webp
  figure_caption: 'Top: LS-DR10 RGB cutouts (71") with 1 r_eff green Sersic ellipses, cyan HI centers, and Subaru HSC-DR3 g-band inset for AGC 337077 across all 5 newly resolved HI-bearing UDGs. Middle: 178" smoothed LS-DR10 g-band fields with 85" HI beam circles for the 5 strictly isolated starless dark-halo candidates. Bottom: bidirectional g<->r held-out SNR separation (A), M_HI/L_g vs surface brightness and 3-sigma dark-halo lower limits (B), and g-only concealed r/z flux predictions with benchmark summaries (C).'
coords:
  ra_deg: 352.18056
  dec_deg: 3.78635
identifiers:
- AGC 337077
- AGC 198437
- AGC 102911
- AGC 198560
- AGC 114124
- AGC 198513
- AGC 208312
- AGC 219134
- AGC 228065
- AGC 219809
summary_rows:
- label: novel udgs
  value: 5 isolated HI-bearing UDGs (r_eff = 2.22-4.78 kpc, mu_0,g = 24.46-25.68, 5/5 invariant)
- label: lead hsc
  value: AGC 337077 (Subaru HSC-DR3 g r_eff = 9.23" vs 8.70" LS-DR10, SNR = 67.4)
- label: starless halos
  value: 5 vetted Kwon+25 Q=0 starless halos (mu_g,3sig = 27.69-27.91, M_HI/L_g > 123-464)
- label: blind benchmarks
  value: 5/5 synth recovery mu_0<=25.9 (0/9 blank, 0/4 cirrus FP); 6/8 real pos, 10/10 tidal veto
- label: leakage check
  value: 0.0 bit-exact max parameter delta across 36 corrupt-hidden-data tests
reproduce:
  command: python3 findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/reproduce.py
  files:
  - path: findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/reproduce.py
    label: Pure-stdlib offline verification checking bidirectional OOS thresholds, 5/5 perturbation invariance, 0.0 leakage delta, concealment residuals, HSC-DR3 agreement, and frozen blind-challenge SHA-256.
  - path: findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/catalog.csv
    label: Complete 12-object catalog (5 newly uncovered isolated HI-bearing UDGs, 5 vetted Kwon+25 Q=0 starless dark-halo candidates, and 2 blind dual-facility controls).
  - path: findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/benchmarks.json
    label: Search funnel, 26-object real-sky benchmark, 34-field blinded synthetic challenge results, HSC-DR3 cross-facility fits, and concealed r/z flux predictions.
  - path: findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/blind_predictions_frozen.json
    label: Frozen pre-unblinding predictions for the 34-field independent-generator synthetic challenge.
  data_inputs: ALFALFA alpha.100 catalog, Durbala+2020 table 1, Kwon+2025 Q=0..6 catalog, LS-DR10 g,r,z + invvar FITS cutouts, Subaru HSC-DR3 g,r,i cutouts, NOIRLab DataLab (ls_dr10.tractor, ls_dr10.photo_z, desi_dr1.zpix, sdss_dr17.specobj), VizieR (HECATE, 2MRS, GLADE+, NVSS, FIRST, VLASS, SMUDGes V, Greco+18, Tanoglidis+21).
credit:
  observed_by: ALFALFA alpha.100 (Arecibo 305m), DESI Legacy Imaging Surveys DR10, Subaru HSC-DR3, DESI DR1, SDSS DR17, NVSS/FIRST/VLASS; ALFALFA Collaboration (Haynes et al. 2018), DESI Legacy Surveys Team, Subaru HSC-SSP Team
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ALFALFA alpha.100 (Haynes+18)
  release: ALFALFA alpha.100 (Haynes+18), Durbala+20, LS-DR10, Subaru HSC-DR3, DESI DR1, SDSS DR17, HECATE v1.1, 2MRS, GLADE+, NVSS/FIRST/VLASS
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-18'
  sources: ALFALFA alpha.100 (Haynes+18), Kwon et al. (2025, ApJS 279, 38), Leisman et al. (2017, ApJ 842, 133), Greco et al. (2018, ApJ 857, 104), SMUDGes V (Zaritsky+23), DES LSBG (Tanoglidis+21), HyperLEDA, NED, HECATE v1.1, 2MRS, GLADE+, DESI DR1, SDSS DR17, OpenAlex, arXiv, and all 4 prior Skydex hi-dark-galaxies submissions
  result: 0 overlap with all prior Skydex HI targets; all 5 novel HI-bearing UDGs are absent from Kwon+25, Leisman+17, Greco+18, SMUDGes V, Tanoglidis+21, HyperLEDA, OpenAlex, and arXiv (blind recoveries of FRIDA-2026 UDG AGC 219199 and Greco+18 LSBG-575 / AGC 189086 were explicitly moved to controls). The 5 vetted starless dark-halo candidates are refined from Kwon+25 Q=0 (explicitly credited) via continuous 2D multi-band modelling, 6-catalog 3D isolation, and radio-continuum vetting.
---

## Evidence

Screening `31,502` ALFALFA alpha.100 HI sources (`24,489` `HIcode = 1`, `v_helio >= 450 km/s`, `SNR_HI >= 6.5`; excising all prior Skydex HI targets) across `96` DECam Kwon+25 `Q = 0` clouds and `226` untouched SDSS-shredded sources (`Durbala+2020`), we vetted `322` isolated fields (`ls_dr10.tractor`, `desi_dr1.zpix`, `sdss_dr17.specobj`) and modelled `62` clean `3.49'` LS-DR10 `g, r, z` cubes under five continuous competing hypotheses (`H_starless_dark_halo`, `H_almost_dark_LSB_UDG`, `H_cirrus_psf_wing`, `H_tidal_debris`, `H_rfi_or_noise_hi`).

Each band uses single-band compact-source masking and empirical correlated-sky noise scaling (`48` outer `10"` apertures). All `36` corrupt-hidden-data tests (`+/-1e9` sentinels) yield `0.0` parameter delta. Across `26` real-sky benchmarks, we recover `6/8` known positives (`Coma P`, `AGC 114905`, `AGC 322019` `mu_0,g = 24.60` vs Leisman+17 `24.62`, `AGC 103796`, `AGC 193953`, `Cloud-9`), veto `10/10` tidal clouds, and veto `6/8` dust/bright-star fields. A `34`-field frozen blinded synthetic challenge recovers `5/5` (`100%`) for `mu_0,g <= 25.9` (`7/17` across `25.0-27.7`, median centroid error `1.09"`), with `0/9` blank-beam and `0/4` cirrus FPs.

## Measured

### Five Newly Uncovered Isolated HI-Bearing UDGs (`H_almost_dark_LSB_UDG`, `5/5` Invariant)

| Target | LSB RA, Dec | `D` / `W50` / `log M_HI` | OOS `(g->r, r->g, g->z)` | `dpos` / Off | `r_eff` (`"`, kpc) | `mu_0,g0` / `<mu_e>` | `(g-r)_0` / `M_HI/L_g` | Iso (kpc) & Notes |
|---|---|---|---:|---:|---|---:|---:|---|
| **`AGC 337077`** | `352.1806, +3.7864` | `61.6` / `24` / `8.70` | `53.9, 35.6, 27.7` | `0.35"` / `30.8"` | `8.70"` (`2.60`) | `24.46 / 24.96` | `+0.35` / `3.5` | `545`; **HSC-DR3 `r_eff=9.23"`, `SNR=67.4`** |
| **`AGC 198437`** | `149.3513, +5.6606` | `33.7` / `43` / `8.59` | `21.9, 20.3, 24.5` | `0.57"` / `27.0"` | `13.61"` (`2.22`) | `25.68 / 25.91` | `+0.26` / `10.1` | `666`; SDSS+Tractor shredded (`n=0.40`) |
| **`AGC 102911`** | `5.3744, +28.9127` | `66.0` / `64` / `9.01` | `40.8, 51.4, 12.0` | `0.22"` / `21.0"` | `12.29"` (`3.93`) | `25.19 / 25.42` | `+0.33` / `4.4` | `460`; giant blue UDG (`n=0.40`) |
| **`AGC 198560`** | `136.8363, +29.1761` | `102.8` / `104` / `9.27` | `33.5, 36.7, 19.5` | `0.91"` / `18.0"` | `9.59"` (`4.78`) | `24.82 / 25.23` | `+0.53` / `3.6` | `613`; round (`q=0.94`) UDG, `z_phot=0.041` |
| **`AGC 114124`** | `29.6901, +24.5096` | `66.0` / `33` / `8.62` | `18.8, 26.0, 18.2` | `0.16"` / `19.2"` | `7.68"` (`2.46`) | `24.58 / 25.16` | `+0.28` / `3.7` | `158`; concealed `r/z` `+0.02/-0.01 mag` |

### Five Vetted Starless Dark-Halo Candidates (`H_starless_dark_halo`, Kwon+25 `Q = 0`)

| Target | HI RA, Dec | `D` / `W50` / `SNR_HI` | `log M_HI` | OOS `(g->r, r->g)` | `mu_g,3sig` | `M_HI/L_g` (`3sigma`) | Iso / NVSS `<5'` / Inv |
|---|---|---|---:|---|---:|---:|---|
| **`AGC 198513`** | `148.9067, +24.7883` | `97.5` / `19` / `7.0` | `8.84` | `1.0, 2.4` | `27.91` | `> 122.7` | `263 kpc` / `0.0 mJy` / `5/5` |
| **`AGC 208312`** | `155.1650, +8.1517` | `78.7` / `32` / `8.1` | `8.83` | `-0.2, -1.0` | `27.80` | `> 165.9` | `2,638 kpc` / `3.7 mJy` / `5/5` |
| **`AGC 219134`** | `174.0554, +20.0008` | `99.5` / `298` / `8.6` | `9.50` | `1.3, 2.7` | `27.75` | `> 463.8` | `917 kpc` / `0.0 mJy` / `4/5` |
| **`AGC 228065`** | `192.0613, +7.3431` | `79.6` / `45` / `8.0` | `8.86` | `0.9, 0.6` | `27.69` | `> 157.2` | `1,510 kpc` / `3.8 mJy` / `4/5` |
| **`AGC 219809`** | `167.3017, +30.2606` | `142.6` / `30` / `9.0` | `9.47` | `3.3, 1.1` | `27.80` | `> 220.0` | `2,124 kpc` / `18.9 mJy` / `5/5` |

## Inferred

SDSS photometric shredding (`cModelMag_i = 24.3-25.2`) concealed five isolated HI-bearing UDGs (`r_eff = 2.22-4.78 kpc`, `mu_0,g0 = 24.46-25.68`, `M_HI/L_g = 3.5-10.1`), including `AGC 198437` (`mu_0,g0 = 25.68`, `M_HI/L_g = 10.1`, also shredded by Tractor). Across 96 DECam Kwon+25 `Q = 0` clouds, 2D competing-model subtraction and 6-catalog isolation retain five optically empty, radio-quiet dark-halo candidates (`M_HI/L_g > 123-464`), led by narrow-line `AGC 198513` (`W_50 = 19 km/s`, `0 mJy` NVSS/FIRST/VLASS).

## Confidence

High confidence in all five HI-bearing UDGs: bidirectional `g <-> r` transfer (`18.8-53.9 sigma`), cirrus/PSF-wing wins in both directions, `0.16"-0.91"` centroid lock, concealed `r`/`z` predictions within `<= 0.08 mag` on `4/5`, and `5/5` perturbation invariance (`AGC 337077` confirmed on HSC-DR3). Moderate confidence on the five starless dark-halo candidates pending interferometric HI synthesis.

## Left out

- **Controls & vetoes:** Blind recoveries `AGC 219199` (FRIDA 2026) and `AGC 189086` (Greco+18) moved to controls; `AGC 198580/219161/208881` (`z_phot = 0.19-0.99`) and `219273/115013/249334` (stars) vetoed.
- **Real-vs-sim gap & bounds:** `AGC 242019/229101` missed via bright-star subtraction; `3/4` synthetic rim PSF wings triggered `M1` (motivating our `G < 13` veto). Nominal `n = 0.40` bound hits (`AGC 198437/102911`) remain `5/5` invariant under `n >= 0.3`.

## Open questions

- **VLA/FAST/MeerKAT HI synthesis** and Rubin/Euclid (`mu_g > 29.5`) imaging on the five starless candidates to distinguish dark halos from `mu_0 > 28` dwarfs or RFI.
- **Resolved HI rotation curves** on `AGC 337077`, `AGC 114124`, and `AGC 198437` to measure inclinations and dark-matter fractions.

## Reproduce

`python3 findings/code/alfalfa-lsdr10-hi-udgs-and-dark-halos/reproduce.py` (offline pure stdlib).

## Corrections

- `2026-12-18`: Initial submission.
