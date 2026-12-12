---
id: euclid-dr1-des-j0248-3955-dspl
name: "DES J0248-3955 (EUCL-DR1-L002027): Euclid DR1 [O III] Spectra Supporting z ~ 2.230 for All Four Candidate Outer Counterimages (S2.1-S2.4)"
short_description: "Euclid DR1 1D+2D [O III] verification of z ~ 2.230 across all 4 outer quad images (S2.1-S2.4) of DSPL DES J0248-3955"
subtitle: "Double-source-plane group lens · z_BGG = 0.685, z_S1 = 1.2722 (VLT; Urcelay+2025) · z_S2 ~ 2.230 (Euclid DR1, all 8 exposures)"
claim: "Associates all four predicted outer counterimages (S2.1-S2.4; Urcelay et al. 2025, A&A 694, A35) of the compact galaxy-group double-source-plane strong lens DES J0248-3955 (EUCL-DR1-L002027) with four rank-0 ESA Euclid DR1 SPE [O III] 5008 spectra near z ~ 2.230, and tests photon attribution directly across all 8 public 2D SIR_SCIENCE_FRAME exposures (obs 5767 DET31 and obs 5797 DET34; opposing grisms RGS000 and RGS180) and all 32 1D COMBSPEC dithers. Re-extraction of 1D dithers recovers [O III] 5008 in both visits and both grisms at all four positions with an ensemble 5008/4960 ratio of 3.133 +/- 0.174 (vs 2.98 theory), while disclosing 0/8 usable central 1D bins on S2.1 (E) and reversing NE-E 475 A slitless Hbeta cross-talk. Across all 8 raw 2D frames calibrated independently on R > 45 arcsec field sources (LOO RMS 0.35-3.25 px) with native Euclid VIS-convolved arc templates, local trace continuum/slope terms, objective bright-star 0th-order and 1st-order trace masking, and all 20 competing cataloged field emission lines fitted simultaneously, conditional Leave-One-Out [O III] 5008 signed sqrt(dchi2) spans 17.59-33.46 at strict zero shift (17.57-33.28 with 20 competing lines), 22.75-43.48 under LOIO shifts, and 23.64-44.37 under shared shifts (19.79-44.52 with 20 competing lines; rchi2 = 1.201; throughput ratios RGS000/RGS180 = 0.966 and obs 5767/5797 = 1.019). The resulting Planck 2018 cosmological efficiency ratio eta_GR = 0.6727 (0.6691 for z_L = 0.69) sits within 0.8 sigma of Urcelay et al.'s single-plane SIE estimate (eta_SIE = 0.63 +/- 0.06) and is geometrically consistent with constrained image-plane SIE/EPL fits (RMS = 0.190 arcsec for fixed-eta EPL)."
claim_type: "spectroscopic verification and four-image association of a previously modeled candidate double-source-plane lens"
status: candidate
kind: strong-gravitational-lens-dspl
moving: false
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 42.039780519
  dec_deg: -39.930133327
identifiers:
  - DES J0248-3955
  - EUCL-DR1-L002027
  - EUCL-DR1 J024809.547-395548.47
images:
  crosshair: false
  fov_arcsec: 25.1
  scale_label: "ESA Euclid VIS (0.10\"/px) & NISP SIR 1D/2D opposing-grism spectra (obs 5767 DET31 & obs 5797 DET34)"
  cutout_label: "All-8-exposure 2D SIR [O III] stamps, opposing-grism 1D spectra, and Euclid VIS constrained lens consistency check"
  cutouts:
    - src: findings/assets/euclid-dr1-des-j0248-3955-dspl/des_j0248_3955_2d_sir_stamps_all8.webp
      label: "All 8 Euclid DR1 2D SIR_SCIENCE_FRAME exposures (RGS000 & RGS180 across obs 5767 & 5797): VIS-template conditional LOO [O III] 5008 = 17.6-33.5 (zero shift) / 23.6-44.4 (shared shift)"
    - src: findings/assets/euclid-dr1-des-j0248-3955-dspl/des_j0248_3955_1d_opposing_grism_oiii.webp
      label: "Opposing-grism 1D COMBSPEC spectra at S2.1-S2.4 (ensemble [O III] 5008/4960 = 3.133 +/- 0.174; S2.1 central 0/8 masked gap & NE-E cross-talk zones shaded)"
    - src: findings/assets/euclid-dr1-des-j0248-3955-dspl/des_j0248_3955_lens_consistency.webp
      label: "Euclid VIS north-up constrained image-plane lens consistency check (VLT S1a.1 anchor z=1.2722, Euclid S2 z~2.230, fixed-eta EPL RMS = 0.190\")"
summary_rows:
  - label: outer quad redshift
    value: "z ~ 2.230 (S2.1-S2.4)"
    dim: "All 4 Urcelay+2025 counterimages · ESA Euclid DR1 SPE rank-0 + 8/8 2D SIR frames"
  - label: 2d attribution (all 8)
    value: "17.6-33.5 (0-sh) · 23.6-44.4 (sh)"
    dim: "VIS templates + 20 competing field lines free: 19.8-44.5 · rchi2=1.201 · 000/180=0.966"
  - label: 1d opposing grisms
    value: "5008/4960 = 3.133 +/- 0.174"
    dim: "Storey & Zeippen theory = 2.98 · all 4 detected in RGS000, RGS180, obs 5767 & 5797"
  - label: lens consistency
    value: "eta_GR = 0.6727 · EPL RMS = 0.190\""
    dim: "Below Urcelay+2025 SIE bound z_S2 <~ 2.7 (eta=0.63+/-0.06) · alternating (+,-,+,−) parities"
viewer_data:
  export_pill: "DES J0248-3955 (EUCL-DR1-L002027): 8-exposure Euclid DR1 2D VIS-template [O III] 5008 attribution across S2.1-S2.4"
  plot:
    mode: scatter
    title: "DES J0248-3955 (S2.1-S2.4): 8-Exposure 2D Conditional LOO [O III] 5008 Signed sqrt(dchi2)"
    x_label: "Counterimage index (1=S2.1 E, 2=S2.2 S, 3=S2.3 W, 4=S2.4 NE)"
    y_label: "Conditional LOO [O III] 5008 signed sqrt(dchi2)"
    series:
      - label: "VIS template, strict zero shift (pure field registration)"
        color: "#38bdf8"
        style: points
        points: [[1, 29.37], [2, 17.59], [3, 18.78], [4, 33.46]]
      - label: "VIS template, shared shift (primary, rchi2=1.201)"
        color: "#f59e0b"
        style: points
        points: [[1, 42.06], [2, 24.51], [3, 23.64], [4, 44.37]]
      - label: "VIS + all 20 competing field SPE lines free (shared shift)"
        color: "#10b981"
        style: points
        points: [[1, 41.10], [2, 24.60], [3, 19.79], [4, 44.52]]
reproduce:
  command: python3 scripts/reproduce_all_numbers.py
  repo: "https://github.com/Belzedar94/euclid-dr1-des-j0248-3955-dspl"
  data_inputs: "Public ESA Euclid DR1 SPE (IRSA695, IRSA691), SIR 1D COMBSPEC (IRSA680), all 8 2D SIR_SCIENCE_FRAME exposures (obs 5767 DET31 & obs 5797 DET34), MER wide catalog (IRSA673), stacked VIS (IRSA681) and NIR H-band (IRSA682) cutouts."
links:
  - label: "GitHub Verification Repo (v1.0.0, 100% offline recomputable)"
    url: "https://github.com/Belzedar94/euclid-dr1-des-j0248-3955-dspl"
  - label: "Zenodo Permanent Archive (DOI: 10.5281/zenodo.25129239)"
    url: "https://doi.org/10.5281/zenodo.25129239"
  - label: "Prior Lens Baseline (Urcelay et al. 2025, A&A 694, A35)"
    url: "https://arxiv.org/abs/2412.04567"
---

## Summary & Credit

**Prior baseline:** Urcelay, Jullo, Barrientos, Huang & Hernandez (2025, *A&A* 694, A35; [arXiv:2412.04567](https://arxiv.org/abs/2412.04567)) modeled the compact galaxy-group strong lens **DES J0248-3955**, measured VLT/X-shooter redshifts for the brightest group galaxy (`z_BGG = 0.685 +/- 0.002`; adopted group prior `z_L = 0.69 +/- 0.04`) and inner arc `S1a.1` (`z_S1 = 1.2722 +/- 0.0005`), identified four outer candidate counterimages (`S2.1-S2.4`) with a single-plane SIE bound `z_S2 <~ 2.7` (`eta_SIE = 0.626 +/- 0.001`; conservative `0.63 +/- 0.06`), and noted that spectroscopy of `S2` was needed to establish its redshift.

**ESA Euclid DR1 SPE prior entries:** Four individual rank-0 entries in the public ESA Euclid DR1 SPE catalogs ([IRSA695](https://doi.org/10.26131/IRSA695), [IRSA691](https://doi.org/10.26131/IRSA691)) sit at the sky positions of `S2.1-S2.4` and report preferred redshifts near `z ~ 2.230` (`2.22990-2.23022`, `PROB = 0.9888-0.9999`, `REL = 0.1224-0.1544`). Note that ESA SPE, 1D `COMBSPEC`, and 2D `SIR_SCIENCE_FRAME` share underlying Euclid NISP photons rather than being independent telescopes.

## What This Verification Adds

1. **Four-image crosswalk & exposure-level 1D checks ([IRSA680](https://doi.org/10.26131/IRSA680)):** Preserving Urcelay et al. (2025) Figs. 2-3 numbering (`S2.1` E `-420432538399304030`, `S2.2` S `-420404586399320181`, `S2.3` W `-420371951399298829`, `S2.4` NE `-420412032399279987`), re-extracting all 8 dithers per image confirms `[O III] 5008` in both visits (`obs 5767` & `obs 5797`) and both opposing grisms (`RGS000` & `RGS180`) at all four positions (`12.3-43.2` combined `+/-42 A` box S/N), with an ensemble 1D `[O III] 5008 / 4960` ratio of **`3.133 +/- 0.174`** (vs Storey & Zeippen 2000 theory `2.98`). On `S2.1` (E), `0/8` central 1D bins pass `MASK == 0` (grisms sample opposite wings, ratios `2.05` and `1.35`), and reversing `NE-E` `475 A` cross-talk sidebands (`S2.4` at `15547 A`: `-3.80 -> +11.35`; `S2.1` at `16650 A`: `-0.08 -> +7.14` from `RGS000` to `RGS180`) motivate excluding eastern `Hbeta` from all line-ratio claims.
2. **All-8-exposure 2D `SIR_SCIENCE_FRAME` physical attribution:** Using a uniform zero-target-field registration (`R > 45"` exclusion on bright H-band and emission-line calibrators, `+/-455 x +/-90 px` target blanking before both FFTs, clip `[-2, 10]`), all 8 of 8 public frames (`25259-25262`, `25379-25382`) lock independently (`LOO RMS = 0.35-3.25 px`, `N_in = 10-24`). Native Euclid VIS (`0.1"/px`, [IRSA681](https://doi.org/10.26131/IRSA681)) arc morphologies are projected onto each exposure's NISP detector WCS, all `2,738` MER sources (`H >= 0.3 uJy` or `NULL`) and `655` field SPE lines within `R <= 180"` are propagated, bright/saturated 0th orders (`H >= 80` or `NULL`) and 1st-order stellar traces (`H >= 500` or `NULL`, isolating the `H = 1237 uJy`/saturated star `-420450270399409276` crossing `S2.3` in `25261`/`25381`) are objectively masked, the unidentified compact contaminant on `25379 E` (`COMBSPEC MASK = 3`) is excluded, and all `20` competing cataloged field SPE emission lines landing within `10 px` of any target window are fitted simultaneously alongside local dispersed-trace backgrounds and slopes:
   - **Strict zero shift (pure field calibration):** `29.37 / 17.59 / 18.78 / 33.46` (`28.58 / 17.57 / 17.59 / 33.28` with 20 competing lines; `5008/4960 = 3.093 +/- 0.196`)
   - **LOIO shift (tested image excluded from shift grid):** `41.84 / 24.40 / 22.75 / 43.48`
   - **Shared shift (primary):** `42.06 / 24.51 / 23.64 / 44.37` (`41.10 / 24.60 / 19.79 / 44.52` with 20 competing lines; `chi2/dof = 1.201`; `4960 = 14.04 / 8.27 / 5.26 / 14.74`; LOEO 8-exposure minima `37.96 / 22.50 / 21.08 / 40.57`)
   - **Throughput & correlated-noise checks:** `RGS000 / RGS180 = 0.966`, `obs 5767 / obs 5797 = 1.019`, lag-1 correlated noise sensitivity factor `1.105-1.121`.
3. **Constrained image-plane lens consistency:** Using `S1a.1` (`z = 1.2722`) and `S2` (`z ~ 2.230`; numerical input `2.2299`), Planck 2018 gives `eta_GR = 0.672677` (`0.669139 +/- 0.0284` illustrative under group prior `z_L = 0.69 +/- 0.04`). Constrained SLSQP fits yield `RMS = 0.2841"` (fixed-`eta` SIE), `0.1932"` (free-`eta` SIE, `eta = 0.62518`), and `0.1902"` (fixed-`eta` EPL, `gamma = 1.8472`) with alternating `[+1, -1, +1, -1]` parities at all four assigned positions per family (reported strictly as a geometric consistency check, not a dark-matter slope or cosmology measurement).

## Reproducibility & Permanent Priority Receipts

- **GitHub Verification Repo (`v1.0.0`, 100% offline recomputable with SHA-256 + zero-false-pass verifier):** https://github.com/Belzedar94/euclid-dr1-des-j0248-3955-dspl
- **Zenodo Permanent Archive (DOI):** https://doi.org/10.5281/zenodo.25129239

> This work has made use of the Data Release (DR1) data from the Euclid mission of the European Space Agency (ESA) ([arXiv:2611.16510](https://arxiv.org/abs/2611.16510)).
>
> This research has made use of the NASA/IPAC Infrared Science Archive, which is funded by the National Aeronautics and Space Administration and operated by the California Institute of Technology (DOIs: [IRSA673](https://doi.org/10.26131/IRSA673), [IRSA681](https://doi.org/10.26131/IRSA681), [IRSA682](https://doi.org/10.26131/IRSA682), [IRSA680](https://doi.org/10.26131/IRSA680), [IRSA691](https://doi.org/10.26131/IRSA691), [IRSA695](https://doi.org/10.26131/IRSA695)).
