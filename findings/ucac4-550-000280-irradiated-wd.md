---
id: ucac4-550-000280-irradiated-wd
name: UCAC4 550-000280 (TIC 301788905, Gaia DR3 2798132572998105984)
short_description: A nearby white dwarf with known infrared excess brightens and fades smoothly every 107 minutes.
claim: Gaia DR4 (75 G epochs), TESS Sectors 57 and 84 (4,577 binned points), and ZTF zr (plus zi, which peaks at the +1 d⁻¹ alias) photometry establish the first orbital period, P = 0.074574836 ± 0.0000000998 d (1.789796 h, 107.3878 min), with red-rising single-wave modulation (ZTF zg non-detection to zi 0.0114 ± 0.0018 mag error-scaled; TESS 0.0102 ± 0.0006 flux) for the 87.5 ± 0.3 pc DA white-dwarf binary candidate UCAC4 550-000280 (Gaia DR3 2798132572998105984, TIC 301788905), whose infrared-excess companion was previously reported by Rebassa-Mansergas et al. (2019), Xu et al. (2020), Lai et al. (2021), Wang et al. (2023), and Wang et al. (2026).
claim_type: refinement
status: candidate
kind: irradiated-wd-binary-candidate
uat:
- White dwarf stars
- Close binary stars
- Low mass stars
- Infrared excess
moving: false
discoverer: Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)
discovered_date: '2026-12-19'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: ps1
  blink_surveys:
  - ps1
  - dss2
  - unwise
  scale_label: 60" field; no Gaia neighbors within 15"
  figure: null
  figure_caption: null
coords:
  ra_deg: 1.94845
  dec_deg: 19.856733
  epoch_mjd: null
identifiers:
- UCAC4 550-000280
- WDJ000747.61+195124.94
- GaiaJ0007+1951
- Gaia DR3 2798132572998105984
- Gaia DR4 2798132572998105984
- Gaia DR2 2798132572998105984
- TIC 301788905
- LAMOST J000747.61+195124.6
- 2MASS J00074760+1951250
- WISEA J000747.62+195124.4
- GALEX J000747.6+195124
- SDSS J000747.61+195124.5
- PS1 131820019483938723
summary_rows:
- label: Orbital period
  value: 0.074574836 ± 0.0000000998 d (1.789796 h)
  dim: 107.3878 min; 15.25 yr baseline (first published period)
- label: Minimum epoch (T0)
  value: BJD_TDB 2457620.118279
  dim: 'First 2027 min: 2461406.506428 (±7.30 min)'
- label: Gaia DR4 G (75)
  value: P = 0.0745749 d; a1 = 0.0067 ± 0.0006 mag
  dim: Error-scaled; Baluev FAP 3.7e-13, S/N 12.3
- label: TESS S57+S84 (4,577)
  value: a1 = 0.0102 ± 0.0006 flux; Baluev 1.4e-53
  dim: S/N 16.7; isolated (nearest 28.16″, G = 20.35)
- label: ZTF zi / zr / zg
  value: a1 = 0.0114±0.0018 / 0.0050±0.0008 / 0.0021±0.0008 mag
  dim: zr Baluev 2.3e-3; zi +1 d⁻¹ alias 1.7e-4; zg null
- label: Prior companion lit
  value: 5 IR-excess papers + DA spec (87.5 ± 0.3 pc)
  dim: RM2019, Xu+2020, Lai+2021, Wang+2023/2026; JE+2023
viewer_data:
  export_pill: Phase-folded 107.4 min modulation of UCAC4 550-000280 across Gaia, TESS, and ZTF
  plot:
    mode: phase
    title: 'UCAC4 550-000280: phase-folded Gaia DR4 G, TESS, and ZTF light curves'
    x_label: Orbital phase (P = 0.074574836 d, 0 = Gaia DR4 G minimum)
    y_label: Magnitude (TESS scaled to Gaia G median)
    invert_y: true
    series:
    - label: Gaia DR4 G
      color: '#1d4ed8'
      style: points
      points:
      - - 0.0278
        - 16.2297
        - 0.00105
      - - 0.0833
        - 16.2288
        - 0.00102
      - - 0.1389
        - 16.2271
        - 0.00385
      - - 0.1944
        - 16.22683
        - 0.00208
      - - 0.25
        - 16.22429
        - 0.00272
      - - 0.3056
        - 16.22134
        - 0.00103
      - - 0.3611
        - 16.22453
        - 0.00167
      - - 0.4167
        - 16.21881
        - 0.00126
      - - 0.4722
        - 16.21342
        - 0.00203
      - - 0.5278
        - 16.21663
        - 0.00114
      - - 0.5833
        - 16.21642
        - 0.00122
      - - 0.6389
        - 16.21875
        - 0.0012
      - - 0.6944
        - 16.21692
        - 0.00497
      - - 0.75
        - 16.22436
        - 0.00139
      - - 0.8056
        - 16.22512
        - 0.00143
      - - 0.8611
        - 16.22631
        - 0.00115
      - - 0.9167
        - 16.23064
        - 0.00115
      - - 0.9722
        - 16.22983
        - 0.00136
    - label: TESS PRF (16.22 - 2.5 log10(1+f))
      color: '#0f766e'
      style: points
      points:
      - - 0.0208
        - 16.23301
        - 0.00233
      - - 0.0625
        - 16.235
        - 0.0023
      - - 0.1042
        - 16.23145
        - 0.00229
      - - 0.1458
        - 16.23241
        - 0.00232
      - - 0.1875
        - 16.22763
        - 0.00231
      - - 0.2292
        - 16.2259
        - 0.00227
      - - 0.2708
        - 16.22136
        - 0.00228
      - - 0.3125
        - 16.21855
        - 0.0023
      - - 0.3542
        - 16.21368
        - 0.00226
      - - 0.3958
        - 16.21176
        - 0.00224
      - - 0.4375
        - 16.21606
        - 0.00231
      - - 0.4792
        - 16.21295
        - 0.00225
      - - 0.5208
        - 16.21024
        - 0.00224
      - - 0.5625
        - 16.21425
        - 0.00226
      - - 0.6042
        - 16.21203
        - 0.00229
      - - 0.6458
        - 16.21785
        - 0.00224
      - - 0.6875
        - 16.21617
        - 0.00225
      - - 0.7292
        - 16.22277
        - 0.00231
      - - 0.7708
        - 16.22053
        - 0.00227
      - - 0.8125
        - 16.2226
        - 0.00225
      - - 0.8542
        - 16.22869
        - 0.00231
      - - 0.8958
        - 16.23001
        - 0.00231
      - - 0.9375
        - 16.2312
        - 0.00224
      - - 0.9792
        - 16.23369
        - 0.00232
    - label: ZTF zi
      color: '#c2410c'
      style: points
      points:
      - - 0.0278
        - 16.57652
        - 0.00554
      - - 0.0833
        - 16.56944
        - 0.00404
      - - 0.1389
        - 16.56124
        - 0.00366
      - - 0.1944
        - 16.56623
        - 0.00349
      - - 0.25
        - 16.55207
        - 0.00366
      - - 0.3056
        - 16.55225
        - 0.00448
      - - 0.3611
        - 16.54623
        - 0.0049
      - - 0.4167
        - 16.55281
        - 0.00549
      - - 0.4722
        - 16.54752
        - 0.00447
      - - 0.5278
        - 16.54967
        - 0.00339
      - - 0.5833
        - 16.54609
        - 0.00468
      - - 0.6389
        - 16.55154
        - 0.00431
      - - 0.6944
        - 16.55558
        - 0.00696
      - - 0.75
        - 16.55721
        - 0.00591
      - - 0.8056
        - 16.55587
        - 0.0045
      - - 0.8611
        - 16.56215
        - 0.00357
      - - 0.9167
        - 16.56795
        - 0.00433
      - - 0.9722
        - 16.56484
        - 0.0052
reproduce:
  command: python3 findings/code/ucac4-550-000280-irradiated-wd/verify.py
  files:
  - path: findings/code/ucac4-550-000280-irradiated-wd/verify.py
    label: Lomb-Scargle, permutation, split-baseline, harmonic, and joint-ephemeris verifier
  - path: findings/code/ucac4-550-000280-irradiated-wd/photometry.csv
    label: 6,536 public Gaia DR4, TESS PRF, ZTF, and PS1 photometric epochs (BTJD)
  repo: null
  data_inputs: ESA Gaia DR4 epoch photometry; NASA MAST TESS S57, S84; IRSA ZTF zg/zr/zi; PS1 DR2; 2MASS; AllWISE/CatWISE2020; GALEX AIS; SDSS DR12
credit:
  observed_by: ESA Gaia, NASA TESS, ZTF, Pan-STARRS, LAMOST, 2MASS, WISE, SDSS, GALEX
  measured_by: Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)
  found_by: Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)
data:
  survey: Gaia DR4, TESS, ZTF, Pan-STARRS DR2, 2MASS, AllWISE, CatWISE2020, GALEX, SDSS
  release: Gaia DR4; TESS S57/S84; ZTF DR; PS1 DR2; 2MASS; AllWISE; CatWISE2020; SDSS DR12
  usage_rules: All observations are public archive releases; cite originating surveys.
known_check:
  date: '2026-12-18'
  sources:
  - Rebassa-Mansergas et al. (2019, MNRAS 489, 3990)
  - Xu, Lai & Dennihy (2020, ApJ 902, 127)
  - Lai et al. (2021, ApJ 920, 156)
  - Wang et al. (2023, ApJ 944, 23)
  - Jiménez-Esteban et al. (2023, MNRAS 518, 5106)
  - Wang et al. (2026, ApJ 1001, 81)
  - Gaia DR4 vari_*/NSS TAP, VSX, Chen+2020, Kosakowski+2023, Skydex
  result: 'First published period; IR-excess companion already reported in five papers (RM2019: comp.; Xu+2020: WISE excess; Lai+2021 GaiaJ0007+1951: Gemini/Spitzer, χ_J=8.04 & PS1 y >3σ favoring low-mass star over BD; Wang+2023: L0–L0.9; Wang+2026 obsid 364410149: BD 2250 K, χ²_red=5.4) plus JE+2023 DA (10,919 K, 0.480 Msun). Zero period in DR4 vari_*/NSS, VSX, Chen+2020, or Skydex. Full search log in findings/code/ucac4-550-000280-irradiated-wd/searches.json.'
reported_to: not yet
---

## Plain-language summary

A DA white dwarf 87.5 ± 0.3 pc away, already known for its infrared-excess companion, brightens and fades smoothly every 107.4 minutes across Gaia, TESS, and ZTF. The steeper red-band swing supplies the first orbital period and points to a heated very-low-mass companion on a tight orbit.

## Introduction

Nearby white-dwarf binaries with cool companions anchor substellar irradiation and post-common-envelope physics. `UCAC4 550-000280` (`WDJ000747.61+195124.94`, `GaiaJ0007+1951`, `Gaia DR3 2798132572998105984`, `TIC 301788905`) has an established infrared-excess companion across five studies — Rebassa-Mansergas et al. (2019, `comp.`), Xu, Lai & Dennihy (2020), Lai et al. (2021, Gemini/Spitzer `χ_J=8.04` and PS1 `y >3σ`, favoring a low-mass star over a brown dwarf), Wang et al. (2023, `L0–L0.9`), and Wang et al. (2026, `ApJ 1001, 81`, `obsid 364410149`: `T_eff,1=14,818 K`, `0.566 M_sun`; VOSA `11,750 K`, BD `2,250 K`, `log L/L_sun=−3.57`, `χ²_red=5.4`) — plus Jiménez-Esteban et al. (2023, `DA 10,919±105 K`, `0.480±0.006 M_sun`), with no prior period.

## Methods

We combined 75 Gaia DR4 `G` epochs, 4,577 binned TESS `PRF` points (`S57`, `S84`; `900 s` bins, `729.7 d` midpoint gap giving `±0.00137 d⁻¹` comb teeth), 1,713 ZTF `zg`/`zr`/`zi` detections, and 53 Pan-STARRS DR2 epochs (`2010-07-23` to `2025-10-21`, `15.25 yr`). We ran Lomb-Scargle periodograms (Baluev FAPs and permutation bounds `p<0.0025/0.0034/0.005`), half-splits, two-harmonic fits with errors scaled by `√(χ²/dof)`, and TESS PSF localization.

## Results

Gaia DR4 `G` (`0.0745749 d`, power `0.6821`, Baluev `3.7e-13`, `S/N=12.3`), TESS (`pw=0.0575` at `P`, Baluev `1.4e-53`, `S/N=16.7`; coarse search jumped two `±0.00137 d⁻¹` comb teeth to `0.0745594 d`), and ZTF `zr` (`0.0745749 d`, `pw=0.0418`, Baluev `2.3e-3`, `S/N=6.1`) establish `P=0.074574836±0.0000000998 d` (`T0=BJD_TDB 2457620.118279`). ZTF `zi` peaks at the `+1 d⁻¹` alias (`0.069386 d`, Baluev `1.7e-4`; `2.8e-3` at `P`), while `zg` is null (`Baluev=0.24`). TESS localizes the wave on the isolated star (`1.41″`, `Δχ²=276.25` vs `28.16″` neighbor `Gaia DR3 2798132572998106240`).

| Band (n) | Mean | a1 (scaled) | a2 (scaled) | χ²/dof |
|---|---|---|---|---|
| Gaia G mag (75) | 16.2234 | 0.0067±0.0006 | 0.0006±0.0005 | 1.62 |
| TESS PRF flux (4577) | 0.0002 | 0.0102±0.0006 | 0.0012±0.0006 | 1.01 |
| ZTF zi mag (231) | 16.5573 | 0.0114±0.0018 | 0.0029±0.0017 | 1.45 |
| ZTF zr mag (867) | 16.3505 | 0.0050±0.0008 | 0.0018±0.0008 | 1.44 |
| ZTF zg mag (615) | 16.1389 | 0.0021±0.0008 | 0.0005±0.0007 | 0.90 |

Amplitude rises redward (`zr/zg=2.38×`, `TESS/G_flux=1.65×`, `G−W1=1.59 mag`), favoring irradiation of the close companion (`ρ_min=33.4 g cm⁻³` at `P=1.79 h`, vs `8.4 g cm⁻³` at `2P=3.58 h`).

## Discussion

Half-splits agree (`0.0067` vs `0.0065 mag`); `900 s` binning smears narrow eclipses, and equal-minima `2P` ellipsoidal variation yields zero subharmonic power. Caveats: an alternate `n=868` ZTF `zr` extraction gave a non-detection (`0.03657 d`, `p=0.51`), `BP/RP` scatter is severe (`χ²/dof=8.20/24.14`), and a `107 min` magnetic spot on a WD with a wide IR companion remains possible without RVs. Phase-resolved 4–8 m optical/near-IR spectroscopy (`R≥5,000`, `12×9 min` over `1.8 h`) measuring `K1` and the companion spectral type will confirm the orbit and mass.
