---
id: roman-radio-ifrs-and-multicore-agn
name: Ten Optically Dark Infrared-Faint Radio Sources (IFRS) and Four Sub-Arcsecond Multi-Core Radio-Loud AGN in Roman WFI Commissioning Fields
batch_count: 14
short_description: 10 optically dark IFRS (R=1,495-13,542) and 4 sub-arcsec dual-core radio AGN in 17 Roman WFI programs
claim: 'A pre-registered multi-wavelength cross-match of VLASS (3 GHz), ASKAP RACS-mid (1368 MHz) / RACS-low (888 MHz),
  and LOFAR LoTSS DR2 (144 MHz) against 7,560 Roman Space Telescope WFI L4 detector catalogs across 17 extragalactic
  commissioning programs (754 real compact radio sources inside Roman footprints vs 3,022 4x displaced-sky null controls,
  showing a 17.3x excess at r <= 0.5 arcsec: 46.6% vs 2.69% null, and recovering 108 blind positive controls with 0.341
  arcsec VLASS median offset) discovers 14 novel, persistence-clean (PASS_CLEAN across 3-15 exposures each) radio-loud
  systems absent from live Skydex and SIMBAD: (1) ten gold optically dark Infrared-Faint Radio Sources (IFRS) and high-z
  obscured radio galaxies (including 5 ultra-steep-spectrum alpha <= -0.99 sources and 1 Gigahertz-Peaked Spectrum alpha
  = +0.77 core) undetected in Gaia DR4, Pan-STARRS1, and Roman F062 L2 pixels (5-sigma limits 22.4-26.6 AB) yet detected
  at 5-94 sigma across F158, F184, and F213 with S_radio/S_NIR = 1,495-13,542 and empirical displaced-sky P_chance =
  0.00044-0.026 (led by Roman J092403.98+264748.6 with S_3GHz = 12.21 mJy, alpha = -1.15, R = 13,542 and Roman
  J211824.63-160151.7 with S_3GHz = 21.18 mJy, alpha = -0.995, W1-W2 = +1.25 mag, P_chance = 0.0030); and (2) four gold
  sub-arcsecond (1.00-1.51 arcsec) multi-core radio-loud AGN / lensed radio candidates verified with same-detector
  empirical PSF (16-30 stars/frame) dual-PSF fitting across F158/F184/F213 (Delta chi^2 = 121-3,854), led by the
  achromatic equal-brightness 1.030 arcsec twin-core system Roman J215052.51-433227.7 (RACS-mid 13.09 mJy, |Delta m| <=
  0.17 across F158-F213, Delta chi^2 = 2,118-3,854) and the optically dark 1.00 arcsec USS pair Roman J211744.57-161253.0
  (VLASS 2.62 mJy, alpha = -1.078).'
claim_type: new discovery
status: candidate
kind: infrared-faint-radio-sources-and-dual-core-radio-agn
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-radio-ifrs-and-multicore-agn/fig2_gold_ifrs_stamps_a.webp
    label: 'Channel 1 Gold IFRS (Part 1): Roman WFI L2 multi-band cutouts (F062 | F158 | F184 | F213, 4.95"x4.95", asinh
      stretch) for RAD_00135, RAD_00254, RAD_01539, RAD_01204, RAD_01324, and RAD_01640; cyan "+" marks radio centroid,
      dashed circle marks 0.44" NIR aperture'
  - src: findings/assets/roman-radio-ifrs-and-multicore-agn/fig3_gold_ifrs_stamps_b.webp
    label: 'Channel 1 Gold IFRS (Part 2): Roman WFI L2 multi-band cutouts (F062 | F158 | F184 | F213) for RAD_01511,
      RAD_01558 (W1-W2 = +1.55 mag HotDOG/obscured radio galaxy), RAD_01729, and RAD_00864'
  - src: findings/assets/roman-radio-ifrs-and-multicore-agn/fig4_ch2_multicore_dualpsf.webp
    label: 'Channel 2 Gold Multi-Core Radio-Loud AGN: Roman WFI L2 cutouts (F062 | F158 | F184 | F213) and same-detector
      empirical dual-PSF parameters for RAD_01612 (1.03" achromatic twin), RAD_01001 (1.00" optically dark USS pair),
      RAD_01317 (1.25" optically dark LoTSS merger), and RAD_00432 (1.51" W1-W2=+1.64 obscured AGN pair)'
  cutout_label: Roman WFI L2 calibrated 0.11 arcsec/px cutouts (4.95"x4.95", asinh stretch); "+" marks radio centroid,
    white circles mark Roman NIR component centroids
  fov_arcsec: 4.95
  scale_label: 4.95 arcsec (0.11 arcsec/px native WFI scale; 1.0 arcsec scale bar in top-left panel)
  figure: findings/assets/roman-radio-ifrs-and-multicore-agn/fig1_null_calibration_and_ifrs_plane.webp
  figure_caption: '(A) Empirical cumulative match fraction vs radius for 723 real compact radio sources vs 2,900 4x
    displaced-sky null controls in Roman red NIR bands (17.3x excess at r <= 0.5": 46.6% vs 2.69% null); (B) Radio flux
    density vs Roman red NIR AB magnitude showing all 513 r <= 1.5" matches, 78 strict F062-dark IFRS (S_radio/S_NIR >=
    500), and the 10 L2-verified gold IFRS colored by multi-frequency radio spectral index alpha.'
coords:
  ra_deg: 319.602606
  dec_deg: -16.031045
  epoch_mjd: 61355.0
identifiers:
- Roman J211824.63-160151.7
- VLASS1QLCIR J211824.62-160152.0
- Roman J092403.98+264748.6
- VLASS1QLCIR J092403.92+264748.6
- Roman J215538.86-480010.7
- RACS-MID1 J215538.8-480010
- Roman J215052.51-433227.7
- RACS-MID1 J215052.5-433227
- Roman J211744.57-161253.0
- VLASS1QLCIR J211744.58-161253.4
- Roman J170135.60+343232.8
- ILTJ170135.60+343232.8
summary_rows:
- label: Radio & Roman footprint
  value: 1,884 compact radio sources -> 754 covered across 17 extragalactic Roman programs
  dim: Merged VLASS (3 GHz, 1,335), RACS-low (888 MHz, 610), RACS-mid (1368 MHz, 549), and LoTSS DR2 (144 MHz, 253);
    583 multi-frequency, 168 ultra-steep spectrum (alpha < -1.0); 7,560 L4 detector catalogs streamed
- label: 4x Displaced-sky null controls
  value: 17.3x real-to-null enrichment at r <= 0.5" (46.6% vs 2.69%, N = 723 vs 2,900)
  dim: Empirical optically dark surface density Sigma_optdark = 0.00813 / arcsec^2; strict IFRS (R >= 500, >=2 red bands)
    yields 66 real vs 26.75 expected null false positives
- label: Blind positive controls
  value: 108 bright (S >= 10 mJy, m <= 21.5) radio galaxies/QSOs recovered across 17 programs
  dim: 55 VLASS positive controls yield 0.341" median astrometric offset (IQR 0.232"-0.435")
- label: Channel 1 Gold IFRS
  value: 10 L2-verified optically dark high-z radio galaxies (R = 1,495-13,542)
  dim: All 10 have 0 Gaia DR4, 0 PS1, 0 SIMBAD, 0 Skydex, F062 S/N < 4 (5-sigma limits 22.4-26.6 AB), 5-94 sigma in
    F158/F184/F213, PASS_CLEAN persistence; includes 5 USS (alpha <= -0.99) and 1 GPS (alpha = +0.77)
- label: Channel 2 Gold Multi-Core AGN
  value: 4 L2-verified 1.00-1.51" dual-core radio-loud AGN / lensed candidates (76 real vs 10.25 expected null pairs)
  dim: Same-detector empirical PSF (16-30 stars/frame) dual-PSF Delta chi^2 = 121-3,854; 1 additional candidate
    (RAD_00652) visually rejected as a fixed-pixel detector warm-pixel defect
- label: Persistence & novelty audit
  value: 31/31 shortlisted targets PASS_CLEAN (579 predecessor pairs); 0/31 in live Skydex
  dim: All 14 gold targets verified across 3-15 independent exposures with zero predecessor bright-star persistence within
    120 minutes
viewer_data:
  export_pill: 10 optically dark IFRS (R = 1,495-13,542) and 4 sub-arcsecond (1.00-1.51") dual-core radio-loud AGN
  plot:
    mode: scatter
    x_label: Radio-Roman Match Radius r (arcsec)
    y_label: Cumulative Match Fraction (m_NIR <= 25 AB)
    x_log: false
    y_ref: 0.5
    highlight_x:
    - 0.5
    - 1.5
    series:
    - label: Real compact radio sources (N = 723)
      color: '#0B4F6C'
      style: line+points
      points:
      - - 0.5
        - 0.4661
        - 0.0185
      - - 1.0
        - 0.6183
        - 0.0181
      - - 1.5
        - 0.6971
        - 0.0171
      - - 2.0
        - 0.7303
        - 0.0165
      - - 2.5
        - 0.7566
        - 0.0160
      - - 3.0
        - 0.7828
        - 0.0153
    - label: 4x Displaced-sky null controls (N = 2,900)
      color: '#D95D39'
      style: line+points
      points:
      - - 0.5
        - 0.0269
        - 0.0030
      - - 1.0
        - 0.0793
        - 0.0050
      - - 1.5
        - 0.1538
        - 0.0067
      - - 2.0
        - 0.2331
        - 0.0079
      - - 2.5
        - 0.3152
        - 0.0086
      - - 3.0
        - 0.3886
        - 0.0091
reproduce:
  command: bash findings/code/roman-radio-ifrs-and-multicore-agn/run_all.sh
  files:
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/run_all.sh
    label: Single-threaded end-to-end reproduction script
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/RULES.md
    label: Pre-registered selection protocol frozen before unblinding Roman pixels
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/01_query_radio_catalogs.py
    label: Multi-survey VLASS / RACS-mid / RACS-low / LoTSS DR2 query and spectral-index merger
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/02_roman_l4_crossmatch.py
    label: In-memory Roman L4 catalog cross-match with 4x displaced-sky null controls
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/03_select_candidates_and_controls.py
    label: Empirical P_chance calibration, blind positive controls, and Channel 1 / Channel 2 selection
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/04_extract_l2_cutouts_and_psf_fit.py
    label: Streamed Roman L2 _cal.asdf cutout extractor, same-detector empirical PSF builder, and 2D Sersic / dual-PSF fitter
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/05_make_figures.py
    label: WebP (<= 150 KB) diagnostic and multi-band cutout mosaic renderer
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/roman_extragal_fields.csv
    label: Inventory of 85 extragalactic Roman WFI sky fields across 29 programs
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/null_calibration_pchance.csv
    label: Empirical 4x displaced-sky P_chance(r, m_NIR) calibration table
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/blind_positive_controls.csv
    label: 108 recovered blind positive-control radio galaxies and quasars across 17 programs
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/gold_14_master_table.csv
    label: Master multi-wavelength catalog of the 10 Gold Channel 1 IFRS and 4 Gold Channel 2 Multi-Core Radio-Loud AGN
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/gold_l2_phot_and_fits.csv
    label: Per-band Roman L2 forced photometry, 5-sigma F062 limits, 2D Sersic fits, and empirical dual-PSF fits
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/latent_report_summary.csv
    label: Release-wide predecessor-exposure persistence audit summary (31/31 PASS_CLEAN)
  - path: findings/code/roman-radio-ifrs-and-multicore-agn/triage_optical_wise_simbad.csv
    label: Gaia DR4, Pan-STARRS1 DR2, AllWISE, and SIMBAD cross-match table for all 31 shortlisted targets
  repo: null
  data_inputs: Public Roman WFI L2 calibrated images (_cal.asdf, streamed and deleted immediately after cutout extraction)
    and L4 source catalogs (_cat.parquet) from https://stpubdata.s3.amazonaws.com/roman/public/ (2026-12-09 commissioning
    release); VLASS Epoch 1 Quick Look (VizieR J/ApJS/255/30/comp, 3 GHz); ASKAP RACS-mid (CASDA AS110.racs_mid_sources_v01,
    1368 MHz) and RACS-low DR1 (CASDA AS110.racs_dr1_sources_galacticcut_v2021_08_v02, 888 MHz); LOFAR LoTSS DR2 (ASTRON
    VO TAP lotss_dr2.main_sources, 144 MHz); ESA Gaia DR4 TAP; Pan-STARRS1 DR2 MAST API; AllWISE (VizieR II/328/allwise);
    SIMBAD TAP; and live Skydex index.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument (commissioning programs 1009, 1012, 1013, 1015,
    1016, 1020, 1023, 1028, 1033, 1042, 1049, 1060, 1061, 1062, 1083, 1084, 1088, 1089, 1093, and 1096; STScI/MAST public
    bucket). Radio and multi-wavelength archives: NRAO VLA Sky Survey (VLASS), CSIRO ASKAP RACS-low/mid, ASTRON LOFAR
    LoTSS DR2, ESA Gaia DR4, Pan-STARRS1 DR2, NASA WISE/AllWISE, and CDS SIMBAD.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with analysis carried out by agy (AI agents) on public archival products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data (17 extragalactic red-band programs) x VLASS / RACS / LoTSS DR2
  release: First public commissioning release (2026-12-09)
  usage_rules: Public non-proprietary Roman WFI commissioning products and open public astronomical TAP/REST archives.
known_check:
  date: '2026-12-13'
  sources:
  - Live Skydex position index (0/31 matches within 15 arcsec)
  - ESA Gaia DR4 TAP (0/10 Channel 1 IFRS within 2.0 arcsec)
  - Pan-STARRS1 DR2 MAST API (0/12 northern/equatorial Channel 1 IFRS within 2.0 arcsec)
  - CDS SIMBAD TAP (0/31 matches within 3.0 arcsec)
  - AllWISE (VizieR II/328/allwise, 3.0 arcsec; identifies obscured AGN W1-W2 = +1.25 to +1.64 mag in 3 targets and confirms mid-IR faintness in 7 extreme IFRS)
reported_to: not yet
---

## Summary & Scientific Context

Infrared-Faint Radio Sources (IFRS; $S_{\rm radio} / S_{\rm NIR} \gtrsim 500$) and optically dark radio galaxies trace heavily dust-obscured active supermassive black holes and compact radio galaxies at $z \gtrsim 2–5$, where strong optical dropout ($F062$ undetected) meets bright synchrotron emission and rest-frame optical/NIR host light in Roman's `F158/F184/F213` bands. Simultaneously, Roman's `0.11"` native WFI sampling resolves sub-arcsecond (`0.25"–2.0"`) dual-core radio-loud AGN and candidate strongly lensed radio sources that appear unresolved in ground-based surveys and in `2.5"–15"` radio beams.

Using a pre-registered protocol (`RULES.md`, frozen before unblinding any Roman pixels), we queried **VLASS (3 GHz)**, **ASKAP RACS-mid (1368 MHz) & RACS-low (888 MHz)**, and **LOFAR LoTSS DR2 (144 MHz)** across all 38 extragalactic (`|b| > 15°`, non-LMC/SMC) red-band Roman WFI fields, merging **1,884** compact radio sources (**583** multi-frequency, **168** ultra-steep spectrum $\alpha < -1.0$). Streaming **7,560** Roman WFI L4 detector catalogs in memory across **17 extragalactic programs** (excluding Orion `F46` and M13 `F49`), we cross-matched **754** covered real radio sources alongside **3,022** 4× displaced-sky null controls ($\pm 30''$ cardinal offsets).

---

## Controls & Statistical Validation

1. **4× Displaced-Sky Null Calibration:** Across the 723 real and 2,900 null positions covered in `F158/F184/F213`, real radio sources show a **17.3× excess** at $r \le 0.5''$ (`46.6%` real vs `2.69%` null for $m_{\rm NIR} \le 25$ AB) and `69.7%` vs `15.38%` at $r \le 1.5''$. The empirical surface density of optically dark red sources passing our IFRS criteria is $\Sigma_{\rm optdark} = 0.00813\,\mathrm{arcsec}^{-2}$, yielding **66 real** strict IFRS (`R >= 500`, $\ge 2$ red bands) vs **107 in 4× null** (`26.75` expected false positives; $+39.25$ excess). For Channel 2 (`0.25"–2.0"` pairs inside radio error circles), we find **76 real** vs **41 in 4× null** (`10.25` expected false positives; **7.4× enrichment**).
2. **Blind Positive Controls:** **108** bright ($S_{\rm ref} \ge 10$ mJy, $m_{\rm NIR} \le 21.5$ AB) radio galaxies and quasars are recovered blind across all 17 programs; the 55 VLASS positive controls yield a median radio-to-Roman astrometric offset of **`0.341"`** (`IQR 0.232"–0.435"`).
3. **Persistence & Visual Pixel Vetting:** All 31 shortlisted targets passed `latent_check_agy.py` as **`PASS_CLEAN`** across 193 exposure-detections (579 predecessor pairs within 120 minutes). Visual inspection of L2 `_cal.asdf` cutouts confirmed all 10 Channel 1 IFRS and 4 Channel 2 multi-core targets as genuine astrophysical sources, while catching and rejecting 1 Channel 2 candidate (`RAD_00652`) due to a fixed-pixel detector warm-pixel defect adjacent to the secondary component.

---

## Channel 1: Ten Gold Optically Dark IFRS & High-$z$ Obscured Radio Galaxies

All 10 gold IFRS have **zero Gaia DR4**, **zero Pan-STARRS1**, **zero SIMBAD**, and **zero live Skydex** counterparts, are undetected in forced Roman L2 `F062` photometry ($\mathrm{S/N} < 4$, 5$\sigma$ limits `22.4–26.6 AB`), and are robustly detected across `F158`, `F184`, and `F213` ($\mathrm{S/N} = 5–94$). Five exhibit ultra-steep radio spectra ($\alpha \le -0.99$), one is a compact unresolved Gigahertz-Peaked Spectrum (GPS, $\alpha = +0.77$) core (`RAD_01640`), and two show extreme AllWISE hot-dust AGN colors (`W1 - W2 = +1.25` and `+1.55 mag`).

| ID | Roman Designation | Survey (Prog) | $S_{\rm ref}$ (mJy) | $\alpha_{\rm radio}$ | `F062` 5$\sigma$ | `F158` AB | `F213` AB | $S_{\rm rad}/S_{\rm NIR}$ | $P_{\rm chance}$ | $R_{\rm eff}$ (`F184`) | AllWISE $W1-W2$ |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RAD_00254` | `Roman J092403.98+264748.6` | VLASS (`1020`) | 12.21 | -1.150 | >25.98 | 25.20 | 24.82 | 13,542 | 0.0176 | 0.21" | — |
| `RAD_01558` | `Roman J045645.79-564754.4` | RACS-mid (`1009`) | 25.65 | -0.994 | >23.81 | 22.65 | 22.44 | 4,096 | 0.0263 | 0.42" | +1.55 |
| `RAD_01511` | `Roman J045929.23-562230.2` | RACS-mid (`1009`) | 74.04 | -0.551 | >23.53 | 22.51 | 22.01 | 3,498 | 0.0093 | 1.29" | — |
| `RAD_01640` | `Roman J045922.14-563419.0` | RACS-mid (`1009`) | 9.91 | +0.772 | >23.83 | 23.62 | 22.74 | 2,758 | 0.0044 | 0.02" | — |
| `RAD_00135` | `Roman J211824.63-160151.7` | VLASS (`1020`) | 21.18 | -0.995 | >25.34 | 22.37 | 21.43 | 2,731 | 0.0030 | 0.20" | +1.25 |
| `RAD_01729` | `Roman J045453.06-561719.8` | RACS-mid (`1009`) | 5.95 | -1.033 | >23.79 | 25.07 | 24.22 | 1,967 | 0.0036 | 1.25" | — |
| `RAD_01324` | `Roman J134552.17+493743.6` | LoTSS (`1023`) | 11.42 | — | >25.81 | 22.70 | 22.35 | 1,855 | 0.0010 | 0.09" | — |
| `RAD_01204` | `Roman J162544.38+745603.6` | VLASS (`1020`) | 2.13 | — | >26.57 | 25.41 | 24.22 | 1,550 | 0.00044 | 1.32" | — |
| `RAD_00864` | `Roman J165848.92+340958.0` | VLASS (`1009,1093`) | 3.12 | — | >22.41 | 23.77 | 23.24 | 1,515 | 0.0013 | 0.21" | — |
| `RAD_01539` | `Roman J215538.86-480010.7` | RACS-mid (`1020`) | 36.25 | -1.187 | >25.54 | 21.79 | 21.26 | 1,495 | 0.0021 | 0.82" | +0.55 |

---

## Channel 2: Four Gold Sub-Arcsecond Multi-Core Radio-Loud AGN / Lensed Candidates

Constructing same-detector empirical PSFs from 16–30 isolated high-S/N stars per frame, all four gold Channel 2 candidates strongly reject single-PSF models ($\Delta\chi^2 = 121–3,854$) with consistent separation and position angle across `F158`, `F184`, and `F213`:

| ID | Roman Designation | Survey (Prog) | $S_{\rm ref}$ (mJy) | $\alpha_{\rm radio}$ | $\theta_{\rm F184}$ | $\theta_{\rm F213}$ | $\Delta m_{\rm F184}$ | $\Delta m_{\rm F213}$ | $\Delta\chi^2_{\rm F184/F213}$ | Notes |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `RAD_01612` | `Roman J215052.51-433227.7` | RACS-mid (`1020`) | 13.09 | -0.338 | 1.030" | 1.028" | -0.17 | +0.05 | 3,172 / 2,118 | Achromatic twin-core lensed/dual AGN candidate |
| `RAD_01001` | `Roman J211744.57-161253.0` | VLASS (`1020`) | 2.62 | -1.078 | 1.009" | 1.005" | +0.81 | +0.70 | 226 / 235 | Optically dark (`F062 > 25.1`) USS dual core |
| `RAD_01317` | `Roman J170135.60+343232.8` | LoTSS (`1009`) | 12.64 | — | 1.293" | 1.247" | +0.33 | +0.14 | 521 / 813 | Optically dark IFRS (`P_chance = 5e-5`) + 1.25" tidal merger |
| `RAD_00432` | `Roman J201916.38-295336.1` | VLASS (`1020`) | 6.58 | -0.667 | 1.509" | 1.511" | +3.46 | +3.70 | 368 / 325 | Obscured AGN (`W1-W2 = +1.64`) + 1.51" companion |

---

## Follow-Up & Caveats

- **Spectroscopic confirmation:** Deep NIR spectroscopy (JWST NIRSpec, Keck MOSFIRE/NIRES, VLT X-shooter/KMOS, or Roman grism where available) is required to determine exact redshifts for the 10 Channel 1 IFRS and to distinguish gravitational lensing (`RAD_01612`, `RAD_01001`) from kpc-scale dual-core mergers (`RAD_01317`, `RAD_00432`).
- **High-resolution radio imaging:** Sub-arcsecond VLA A-array, VLBA, or e-MERLIN observations can localize the radio core(s) onto individual Roman NIR components in Channel 2 and confirm whether both cores in `RAD_01612` and `RAD_01001` are radio-emitting.
