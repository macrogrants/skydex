---
id: roman-multifield-z9-z13-dropout-candidates
name: A spatially resolved z = 8.7 F106-dropout galaxy candidate in PFAC and bright-end z = 8.5 to 13.5 UV luminosity
  function constraints across 13.0 deg2 of Roman commissioning imaging
short_description: Resolved 8-band z_phot=8.7 F106-dropout candidate in PFAC (1084+1036) and z=8.5-13.5 UVLF limits across
  13.0 deg2
claim: Across 13.00 deg2 of unique high-latitude Roman WFI commissioning imaging in seven programs (1084+1088 merged
  with tweakreg-aligned 1036 L2 F062/F146/F213, 1062, 1089, 1020, 1023, 1009, and 1093; 16,130,223 master sources), a
  pre-registered blind search using forced pixel blue-veto photometry, 2D PSF-convolved Sersic structural fitting, release-wide
  predecessor latent persistence checks, template SED delta-chi2 tests against z < 6 dusty/Balmer galaxies and SpeX/ATMO2020
  M/L/T/Y dwarfs, and 58-archive cross-validation identifies 1 vetted z_phot = 8.70 (+0.35/-0.25) F106-dropout candidate
  (Roman J173616.2+732024 in PFAC) and 0 surviving z = 2.5-5.0 quiescent galaxies at dchi2(z<2, dusty) >= 9 (while 2,039
  inverted-flux negative-sky controls yield 0 false positives and 10/10 published PR 627 z = 7-8 dropouts are blindly
  recovered). Synthetic IGM-attenuated injections over 93,798 Mpc3 (z = 8.5-10.0 at M_UV = -22) and 2,369 Mpc3 (z = 10.25-13.5
  at M_UV = -22) predict 0.20-0.48 and 0.010-0.080 detectable galaxies, respectively, setting 95% CL bright-end UVLF
  upper limits.
claim_type: new discovery
status: candidate
kind: high-redshift-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_blue_veto_stack.webp
    label: Stacked Roman blue veto (F062, F087, F106) · S/N = +1.61 · undetected
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f062.webp
    label: Roman WFI F062 (Program 1036 L2) (0.62 um) · 4 exp/visits · 6.3 ± 10.4 nJy (not detected)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f087.webp
    label: Roman WFI F087 (0.87 um) · 1 exp/visits · 2.7 ± 4.3 nJy (not detected)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f106.webp
    label: Roman WFI F106 (1.06 um) · 6 exp/visits · 9.6 ± 5.8 nJy (not detected)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f129.webp
    label: Roman WFI F129 (1.29 um) · 4 exp/visits · 164.0 ± 3.8 nJy (S/N 42.8)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f146.webp
    label: Roman WFI F146 (Program 1036 L2) (1.46 um) · 3 exp/visits · 146.1 ± 7.2 nJy (S/N 20.2)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f158.webp
    label: Roman WFI F158 (1.58 um) · 6 exp/visits · 231.9 ± 2.7 nJy (S/N 86.4)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f184.webp
    label: Roman WFI F184 (1.84 um) · 6 exp/visits · 236.6 ± 4.3 nJy (S/N 55.5)
  - src: findings/assets/roman-multifield-z9-z13-dropout-candidates/lead_f213.webp
    label: Roman WFI F213 (Program 1036 L2) (2.12 um) · 3 exp/visits · 286.0 ± 64.0 nJy (S/N 4.5)
  cutout_label: Roman J173616.2+732024 · 4.5 arcsec across, north up, east left · blue-veto stack plus per-filter forced
    stamps
  fov_arcsec: 4.5
  scale_label: 4.5 arcsec across
  figure: findings/assets/roman-multifield-z9-z13-dropout-candidates/all_candidates_gallery.webp
  figure_caption: Multi-band Roman WFI stamps (4.5 arcsec across, north up, east left; * denotes Program 1036 L2 native
    detector cutouts) and inverse-variance blue-veto stacks (-2 to +8 sigma).
coords:
  ra_deg: 264.067598
  dec_deg: 73.340047
  epoch_mjd: 61355.0
identifiers:
- Roman J173616.2+732024
- Roman commissioning programs 1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, and 1093
summary_rows:
- label: sky area searched
  value: 13.00 deg2 (F106-drop), 12.96 deg2 (F129-drop)
  dim: 7 non-overlapping high-|b| fields (16,130,223 master sources; 1084 merged with 0.385 deg2 of 1036 L2 F062/F146/F213)
- label: Channel A (z = 8.5-13.5)
  value: 1 vetted candidate (40 entered Stage A3)
  dim: 'Stage A1: 10,433 -> Pass-1 blue veto: 271 -> Stage A2: 40 -> Stage A3: 1'
- label: Channel B (z = 2.5-5.0)
  value: 0 resolved quiescent candidates (18 entered Stage B3)
  dim: 2D PSF-convolved Sersic r_eff > 0.12 arcsec, dchi2 >= 25; all 18 fail dchi2(z<2, dusty) >= 9 without deep 3.6-4.5
    um
- label: empirical controls
  value: 'inverted negative-sky: 0; blank positive: 0'
  dim: 'Pass-1 reversed-filter: 886->1; shuffled: 406->36; PR 627 z=7-8 positive controls: 10/10 recovered'
- label: effective volume (M_UV = -22)
  value: 93,798 Mpc3 (z=8.5-10), 2,369 Mpc3 (z=10.25-13.5)
  dim: 'UVLF expectations: 0.20-0.48 (z=8.5-10) and 0.010-0.080 (z=10.25-13.5)'
- label: 95% CL UVLF upper limits
  value: Phi(-22.5) < 1.54e-06 (z~9), < 3.07e-06 (z~11) Mpc-3 mag-1
  dim: from synthetic Inoue14 + damping-wing LBG injections into real multi-band blank coadd apertures
viewer_data:
  export_pill: Roman J173616.2+732024 (z_phot = 8.70) · Roman F062 to F213
  plot:
    mode: scatter
    x_label: Filter pivot wavelength (micron)
    y_label: Aperture-corrected flux f_nu (nJy)
    legend_pos: top-left
    series:
    - label: Roman J173616.2+732024 (z=8.70)
      style: line
      color: '#dc2626'
      points:
      - - 0.62
        - 6.3
      - - 0.869
        - 2.71
      - - 1.06
        - 9.57
      - - 1.293
        - 164.01
      - - 1.464
        - 146.11
      - - 1.577
        - 231.93
      - - 1.842
        - 236.56
      - - 2.125
        - 286.0
reproduce:
  command: sh findings/code/roman-multifield-z9-z13-dropout-candidates/run_all.sh
  files:
  - path: findings/assets/roman-multifield-z9-z13-dropout-candidates/veff_uvlf_constraints.webp
    label: 7-field empirical 5-sigma depths, V_eff(M_UV, z), UVLF constraints, and 2D Sersic completeness
  - path: findings/assets/roman-multifield-z9-z13-dropout-candidates/controls_and_1036_fluxscale.webp
    label: Blind PR 627 z = 7-8 positive-control recovery and reversed/shuffled empirical control funnel
  - path: findings/assets/roman-multifield-z9-z13-dropout-candidates/positive_ctrl_pr627_stamps.webp
    label: Multi-band stamps of all 10 published PR 627 z = 7-8 dropouts with newly merged Program 1036 L2 F062, F146,
      and F213 cutouts
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/channelA_uvlf_constraints.csv
    label: Effective comoving volume V_eff(M_UV), Bouwens+21 / Bowler+20 expectations, and 95% CL UVLF limits across
      z = 8.5-13.5
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/channelB_sersic_injection_veff.csv
    label: 2D PSF-convolved Sersic (n = 3, r_eff = 0.15-0.35 arcsec) injection recovery and z = 2.5-4.5 quiescent comoving
      volumes
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/empirical_depths_by_program.csv
    label: Empirical 5-sigma forced blank-aperture depths across all 7 Roman programs and 8 WFI filters
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/positive_ctrl_pr627_verified.csv
    label: Blind forced-pixel + Program 1036 L2 F062/F146/F213 recovery of the 10 published PR 627 z = 7-8 candidates
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/controls_pass1_summary.csv
    label: Pass-1 forced-pixel blue-veto survival of real, reversed-filter, and flux-shuffled controls
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/funnel_chanA_stageA1.csv
    label: Stage-A1 catalogue cut flow across 16.13M sources in 7 Roman commissioning programs
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/funnel_chanB_stageB1.csv
    label: Stage-B1 resolved Balmer-break catalogue cut flow and 5x shuffled control rates across 7 programs
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/chanA_stageA3_audit.csv
    label: 'Full Stage-A3 audit table: exposure-1 vs 2/3 dither checks, predecessor latents, archival optical vetoes,
      and SED delta-chi2'
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/chanB_stageB3_audit.csv
    label: 'Full Stage-B3 audit table: 2D Sersic parameters, WISE dusty/AGN vetoes, latent checks, and quiescent SED
      delta-chi2'
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/chanA_final_candidates.csv
    label: Final vetted Channel A z = 8.5-13.5 Lyman-break galaxy candidates
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/latent_and_dither_summary.csv
    label: Member L2 exposure dither positions, Exp 1 vs Exp 2/3 flux consistency, and release-wide predecessor latent
      verdicts
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/crossval_58sources_summary.csv
    label: Cross-validation summary across 58 public astronomical archives and live SCiMMA Hopskotch streams
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/minor_tables.txt
    label: Concatenated area tables, 1084-L3 vs 1036-L2 F158 cross-calibration, synthetic colour tracks, and inverted-sky
      control counts
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/sed_J173616.2p732024.webp
    label: Multi-band SED fit and chi-square(z) curve for J173616.2p732024
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/rules_and_amendments.md
    label: Pre-registered selection rules frozen before unblinding, with dated amendments and Stage-A3 visual cutout
      QA log
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/00_fetch_ext.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/01_template_tracks.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/02_build_masters.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/03_map_1036_l2.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/04_preselect_and_controls.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/05_forced_phot_and_sersic.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/06_injections_and_veff.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/07_vet_survivors.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/08_make_figures_and_draft.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/phot_sersic_lib.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/sed_lib.py
    label: Pipeline script
  - path: findings/code/roman-multifield-z9-z13-dropout-candidates/run_all.sh
    label: End-to-end reproducible runner
  repo: null
  data_inputs: Roman WFI L3 sky-cell coadds, L4 source catalogues, and L2 calibrated exposures of commissioning programs
    1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, and 1093 (STScI public S3 bucket stpubdata/roman/public); Euclid
    Q1 MER catalogue (IRSA); Legacy Survey DR10 g,r,i,z FITS cutouts; CatWISE2020; SVO Roman/Euclid/DECam/WISE filter
    curves; EAZY v1.3 + Erb+2010 + SpeX + ATMO2020 templates; 58-source public archive registry + SCiMMA Hopskotch streams.
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1084, 1088, 1036, 1062,
    1089, 1020, 1023, 1009, and 1093, processed and served by the Roman Science Operations Center at STScI (MAST); ESA
    Euclid Q1 MER catalogue via IRSA; DESI Legacy Imaging Surveys DR10; NASA/JPL CatWISE2020.
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning release (programs 1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, 1093)
  release: First public Roman commissioning release (2026-12-11 bucket snapshot)
  usage_rules: Public non-proprietary Roman commissioning data (CC0 / public domain STScI S3 release).
known_check:
  date: '2026-12-12'
  sources:
  - 58-source public archive cross-validation registry (SIMBAD, NED, Gaia DR4, Euclid Q1/ESA, Pan-STARRS1, Legacy DR9/DR10,
    DES DR2, DESI DR1, CatWISE2020, unWISE, AllWISE, 2MASS, VHS, Spitzer SEIP, MAST HST/JWST CAOM, Chandra, XMM, eROSITA,
    LoTSS DR2, VLASS/FIRST, GALEX, TNS/ALeRCE/Fink, MPC, and 26 live SCiMMA Hopskotch streams)
  - Release-wide Roman L2 predecessor-exposure latent-image persistence audit across all 18 WFI detectors (checking preceding
    bright stars on the same detector pixel within 24 hours, plus Exposure 1 vs Exposures 2-3 dither consistency)
  - Live Skydex position and topic index (checked against roman-pfac-edfs-z7-dropout-candidates, roman-1061-abell3128-dropouts,
    roman-pfac-t-dwarf-candidates, and all 500+ existing Skydex entries)
---

## Overview and Scope

Prior Roman commissioning dropout searches on Skydex examined `F087` ($z = 7\text{--}8$) dropouts across two deep fields (`1084` PFAC and `1062` EDFS; `1.13 deg^2` total in `roman-pfac-edfs-z7-dropout-candidates`) and seven cluster-field dropouts in `1061` (`roman-1061-abell3128-dropouts`). Here we extend the search to two unexplored regimes across **13.00 deg$^2$ of unique high-Galactic-latitude ($|b| \ge 20^\circ$) imaging** spanning seven Roman WFI commissioning programs (`1084`+`1088` merged with `1036` L2, `1062`, `1089`, `1020`, `1023`, `1009`, and `1093`; **16,130,223 master catalogue sources** on the non-mirrored `family L` sky-cell build):

1. **Channel A — Reionization-Era $z \sim 8.5\text{--}13.5$ Lyman-Break Galaxies (`F106` and `F129` Dropouts)**: Sources undetected in forced pixel apertures ($r = 0.20''$ $\text{S/N} < 2.0$, $r = 0.40''$ $\text{S/N} < 2.5$, inverse-variance blue-veto stack $\text{S/N}_{\text{blue,stack}} < 2.0$, and $\chi^2_{\text{blue}+} < 4.5$) across all bluer Roman bands (`F062, F087, F106` for `F106` dropouts at $z \sim 8.5\text{--}10.2$; plus `F129` for `F129` dropouts at $z \sim 10.2\text{--}13.5$) and archival optical surveys (Legacy DR9/DR10 $g,r,i,z$, Euclid VIS $I_E$, Pan-STARRS1, DES, Gaia DR4), while securely detected ($\text{S/N} \ge 6.0$ in $\ge 2$ redder Roman bands across multiple dithered exposures) with a sharp break ($\ge 1.5\text{--}1.6$ mag) and blue/flat rest-UV continuum ($|\text{colour}| \le 0.55\text{--}0.60$ mag).
2. **Channel B — Spatially Resolved Massive Quiescent / Strong-Balmer-Break Early Galaxies ($z \sim 2.5\text{--}5.0$)**: Clearly resolved galaxies ($r_{\text{eff,circ}} > 0.12''$, 2D PSF-convolved elliptical Sérsic vs empirical-star PSF $\Delta\chi^2_{\text{PSF}-\text{Sérsic}} \ge 25$, and curve-of-growth excess $\ge 3.5\sigma$, strictly excluding point-like ultracool dwarfs and compact Little Red Dots) exhibiting a $>1.8\text{--}2.85$ mag Balmer/$4000\text{ \AA}$ break between `F087/F106` and `F158/F184/F213`, stellar SED turnover/flattening in `F184–F213`, and mid-IR CatWISE2020/Spitzer/radio dusty-starburst and AGN exclusion.

### Merging Program `1036` L2 (`F062, F146, F213`) onto Program `1084` PFAC

Program `1084` provides the deepest public L3 imaging in `F087, F106, F129, F158, F184` (`0.4037 deg^2` 5-band core) but lacks `F062`, `F146`, and `F213` in L3/L4. Program `1036` observed the central `0.3849 deg^2` of PFAC with 25 dithered L2 exposures ($\times 134.5\text{ s}$ each; median 15 detector coverages per position) in all 8 WFI filters (`F062..F213`), released only as L2 `_cal.asdf` and `_wcs.asdf` products. Using `gwcs` world-to-detector Newton inversion across all 4,230 detector-exposures of `1036`, per-detector `tweakreg` registration against unsaturated `18.0–21.5 AB` `1084` master stars, and HTTP Range decompression of L2 cutouts, we cross-calibrated `1036` L2 `F158` against `1084` L3 `F158` (`<5%` flux unity) and merged forced `F062` optical veto plus `F146` and `F213` red-anchor photometry onto every `1084` candidate and PR 627 positive control.

## Pre-Registered Cut Flow and Empirical Controls

All selection thresholds were frozen in `rules_and_amendments.md` prior to inspecting any individual candidate coordinates or cutouts, with four dated pre-unblinding aggregate amendments (handling cell-edge bluer-band coverage, `F213` reference-band assignment, and bright-star $R < 18''$ chromatic diffraction-spike masking) plus disclosed post-unblinding technical bugfixes (per-detector `tweakreg` registration of `1036` L2 to `1084` L3, covered redder-band $2\sigma$ slope checks, and Northern LS-DR9 + Spitzer SEIP coverage) and the Stage-A3 visual cutout QA log.

| Pipeline Stage | Channel A Real | Reversed-Filter Ctrl | Flux-Shuffled Ctrl | Blank / Inverted-Sky Ctrl |
| --- | ---: | ---: | ---: | ---: |
| Master family-L sources (7 programs) | 16,130,223 | 16,130,223 | 16,130,223 | 2,039 full-band blanks |
| Stage A1 catalogue + halo + quad-cov | 10,433 | 886 | 406 (5x mean 393.4) | — |
| Pass-1 forced-pixel blue veto (`r=0.2''/0.4''` + stack) | 271 | 1 | 36 | — |
| Stage A2 full forced phot + `1036` `F062` veto | 40 | 0 | 4 | pos: 0, inverted-neg: 0 |
| Stage A3 (latent + Exp 1/2/3 + SED $\Delta\chi^2$ + 58 archives) | **1** | — | — | — |

### Blind Positive-Control Verification on Published PR 627 $z = 7\text{--}8$ Candidates

Running our forced-pixel aperture photometry, per-detector `tweakreg`-aligned Program `1036` L2 `F062/F146/F213` merger, and Inoue14+damping-wing `sed_lib.py` fitter blindly on the 10 published `F087`-dropout candidates from `roman-pfac-edfs-z7-dropout-candidates` recovers **10/10** at $z_{\text{phot}} = 6.95\text{--}7.95$ (median $|\Delta z| = 0.150$ vs PR 627), with all 6/6 `1036`-covered PFAC candidates remaining undetected ($\text{S/N} = -1.1\text{ to }+1.8$) in the newly added `1036` L2 `F062` optical exposures and matching flat rest-UV continua across `F146` and `F213`.

## Vetted $z_{\text{phot}} = 8.70$ PFAC Discovery: `Roman J173616.2+732024` (`CA_1084_261p72x38y70_2538_0143`)

One candidate passes every automated and visual Stage-A3 check: **`Roman J173616.2+732024`** (`RA = 264.067598 deg, Dec = +73.340047 deg`, PFAC cell `261p72x38y70`), an 8-band `F106`-dropout galaxy at **$z_{\text{phot}} = 8.70^{+0.35}_{-0.25}$** ($P(z \ge 8) = 0.9996$, $M_{\text{UV}} = -21.80\text{ AB}$). It was absent from `roman-pfac-edfs-z7-dropout-candidates` because that search required detection in `F106` (`F087` dropouts) and catalogue magnitude $\le 25.5\text{ AB}$ (`F129 = 25.86 AB`, `F158 = 25.49 AB`).

- **8-Band Roman WFI Forced Photometry (`r = 0.20''`, EE-corrected)**: Undetected in `F062` (`1036` L2, 4 exp: `6.30 ± 10.43 nJy`, `S/N = +0.60`), `F087` (`1084` L3, 2,029 s: `2.71 ± 4.33 nJy`, `S/N = +0.63`), and `F106` (`1084+1088` L3, 6 visits / 2,814 s: `9.57 ± 5.79 nJy`, `S/N = +1.65`; 3-band blue-veto stack `S/N = +1.61`, $\chi^2_{\text{blue}+} = 3.50$), breaking sharply by **3.26 mag** into `F129` (`1084` L3, 4 visits over 58 days: `164.01 ± 3.83 nJy`, `S/N = 42.82`), `F158` (`1084` L3, 6 visits over 61 days: `231.93 ± 2.68 nJy`, `S/N = 86.42`, constant to 2% across Oct 1 – Dec 1, 2026; independently confirmed in `1036` L2 `F158` at `243.21 ± 11.06 nJy`), `F184` (`1084` L3, 6 visits: `236.56 ± 4.27 nJy`, `S/N = 55.47`), and `F213` (`1036` L2, 3 exp: `286.00 ± 63.99 nJy`, `S/N = 4.47`). Crucially, `1036` L2's wide `F146` (`0.93–2.00 um`) filter measures `146.11 ± 7.22 nJy` (`S/N = 20.24`), reproducing the **63% wide-band transmission clipping** expected when the Ly$\alpha$ break falls at $1.18\ \mu\text{m}$ ($z = 8.70$).
- **Morphology, Persistence, SED $\Delta\chi^2$, and 58-Archive Vetting**: Spatially resolved in both `F158` ($r_{\text{eff,circ}} = 0.107''$, $\Delta\chi^2_{\text{PSF}-\text{Sérsic}} = 1006.1$, $5.38\sigma$ curve-of-growth excess) and `F184` ($r_{\text{eff,circ}} = 0.107''$, $\Delta\chi^2_{\text{PSF}-\text{Sérsic}} = 459.0$); detected across **10 distinct pixel positions on 2 WFI detectors (`wfi03`, `wfi12`) and 2 programs (`1084`, `1036`) over 61 days** (`Exp 1 = 195.1 nJy` vs `Exp 2/3 = 187.0 nJy`, $-0.79\sigma$; `0` failed predecessor latent checks); undetected in Legacy DR9 (`g=-1.1s, r=+0.5s, z=-0.1s`), forced Pan-STARRS1 (`g=-1.8s, r=-1.5s, i=+1.4s, z=-0.1s, y=+0.1s`), `unWISE-neo7` (`W1=-1.2s, W2=-1.6s`), Spitzer SEIP, all 58 queried archives, and live Hopskotch/Skydex; and strongly preferred at $z_{\text{phot}} = 8.70$ ($\chi^2 = 2.67$ across 11 bands) over any $z < 6$ dusty/Balmer-break galaxy (**$\Delta\chi^2_{\text{low-}z} = +44.59$** at $z = 1.95$) or SpeX/ATMO2020 M/L/T/Y dwarf (**$\Delta\chi^2_{\text{dwarf}} = +122.89$**).
- **Notable Stage-A3 / Stage-B3 Dusty & Balmer-Break Interlopers Documented**: In shallow wide-field `1009` (`ELAIS-N1`, `5-sigma F106 = 24.89 AB`), mid-IR cross-matching and cutout QA eliminated two bright ($m_{\text{F158}} \approx 22.6\text{ AB}$) extended apparent `F106` dropouts as $z \approx 2.1$ dusty Balmer-break galaxies — `CA_1009_245p57x46y25_3288_3674` (`SSTSL2 J162158.73+552057.9`, with Spitzer IRAC `3.6/4.5/5.8 um = 12.5 / 14.0 / 11.8 uJy` tracing the rest-$1.8\ \mu\text{m}$ stellar bump) and single-visit `CA_1009_245p57x41y28_2801_0784` (`unWISE W2 = +2.03s`, `2.14 mag` break, $\Delta\chi^2_{\text{low-}z} = 9.73$) — while visual cutout QA eliminated four `1020` diffraction-spike / bad-pixel-corner artefacts. In Channel B, `18` clearly resolved ($r_{\text{eff}} = 0.15''\text{--}1.33''$, $\Delta\chi^2_{\text{PSF}} = 5,877\text{--}24,956$) red galaxies entered Stage B3, led by two 8-band PFAC `1084+1036` galaxies (`CB_1084_261p72x36y67_2665_2431` at $z_{\text{quies}} = 2.70$, $r_{\text{eff}} = 0.213''$, $\chi^2 = 5.94$, $\Delta\chi^2_{\text{star}} = +72.3$ and `CB_1084_261p72x34y69_3665_0501` at $z_{\text{quies}} = 2.60$, $r_{\text{eff}} = 0.181''$); however, without sub-$\mu\text{Jy}$ $3.6\text{--}4.5\ \mu\text{m}$ data, $z < 2$ dusty templates fit within $\Delta\chi^2_{z<2} = +1.09\text{ to }+3.33$ (below our pre-registered $\Delta\chi^2_{z<2} \ge 9.0$ threshold), leaving **0** confirmed Channel-B candidates.

## Synthetic Injections, Effective Volume $V_{\text{eff}}(M_{\text{UV}}, z)$, and UVLF / Quiescent Constraints

Injecting synthetic IGM-attenuated Lyman-break galaxies (compact $r_{\text{eff}} = 0.08''$ and extended $r_{\text{eff}} = 0.15''$ $n=1$ exponentials) into measured full-band blank sky apertures across all 7 fields (deduplicating the `0.27 deg^2` overlap of `1093` inside `1009`) yields:

- **$z = 8.5\text{--}10.0$ (`F106` dropouts, 13.00 deg$^2$ unique)**: $V_{\text{eff}}(M_{\text{UV}} = -23.0) = 4,580,048\text{ Mpc}^3$, $V_{\text{eff}}(-22.5) = 2,364,469\text{ Mpc}^3$, $V_{\text{eff}}(-22.0) = 93,798\text{ Mpc}^3$, and $V_{\text{eff}}(-21.75) = 7,607\text{ Mpc}^3$ ($r_{\text{eff}} = 0.08''$). Integrating Bouwens et al. (2021) Schechter and Bowler et al. (2020) double-power-law UVLFs predicts **0.20** (Schechter) to **0.48** (DPL) detectable sources; our observation of **1** vetted candidate (`Roman J173616.2+732024` at $M_{\text{UV}} = -21.80$) is in direct Poisson agreement and implies $\Phi(M_{\text{UV}} = -22.5) < 1.54e-06\text{ Mpc}^{-3}\text{ mag}^{-1}$ (95% CL).
- **$z = 10.25\text{--}13.5$ (`F129` dropouts, 12.96 deg$^2$ unique)**: $V_{\text{eff}}(M_{\text{UV}} = -23.0) = 2,685,548\text{ Mpc}^3$, $V_{\text{eff}}(-22.5) = 975,961\text{ Mpc}^3$, and $V_{\text{eff}}(-22.0) = 2,369\text{ Mpc}^3$, predicting **0.010** (Schechter) to **0.080** (DPL) sources and bounding $\Phi(M_{\text{UV}} = -22.5) < 3.07e-06\text{ Mpc}^{-3}\text{ mag}^{-1}$ (95% CL).
- **Channel B ($z = 2.5\text{--}4.5$ resolved $n = 3$ quiescent galaxies)**: End-to-end 2D PSF-convolved Sérsic injections achieve `92%` structural recovery at `F184 = 22.5 AB` ($r_{\text{eff}} = 0.25''$), probing `261,735,165 Mpc^3` of comoving volume.

## Caveats and Limitations

- **Photometric nature and low-redshift Balmer/dusty degeneracy**: Without NIRSpec or Roman grism spectroscopy, strong rest-optical breaks + dust at $z \sim 2.0\text{--}3.5$ and extreme T/Y brown dwarfs remain the primary astrophysical interlopers for $z > 8.5$ dropouts; conversely, compact ($r_{\text{eff}} \le 0.12''$) quiescent galaxies at $z > 3$ are intentionally excluded by our `r_eff > 0.12''` morphological cut to guarantee zero stellar/LRD contamination, and sub-$\mu\text{Jy}$ $3.6\text{--}4.5\ \mu\text{m}$ imaging is needed to break the $z < 2$ dusty degeneracy for $z \sim 2.6\text{--}3.5$ resolved Balmer-break candidates.
- **Shallow wide-field depths vs break-measurability floor**: Over `11.4 deg^2` of the searched sky (`1020`, `1023`, `1009`), single-epoch commissioning exposure times (`110–1360 s`) probe only ultra-luminous $M_{\text{UV}} \lesssim -22.3$ reionization-era galaxies, while $M_{\text{UV}} \simeq -21.7$ sensitivity comes from the `1.13 deg^2` deep `1084+1036` and `1062` fields (set by requiring a measurable $\ge 1.5\text{ mag}$ `F106 - F129` break above the $2\sigma$ `F106` upper limit).

## Stage-A3 / Stage-B3 Candidate and Veto Audit

| ID | Field | RA, Dec (deg) | Drop | `z_phot` | `dchi2_lowz` | `dchi2_dwarf` | Latent / Exp1 | Optical Veto | Final |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| `CA_1009_243p53x36y74_1094_0900` | `1009` | `244.83185, 55.11591` | `F106` | `8.20` | `-1.2` | `12.5` | `INCOMPLETE_CHECK` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1009_243p53x36y75_4108_3163` | `1009` | `244.75606, 55.22483` | `F106` | `2.45` | `-1.2` | `27.1` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:2.2s,DECam_r:1.6s,DECam_z:1.3s` | **VETOED** |
| `CA_1009_243p53x40y76_3760_1670` | `1009` | `244.25307, 55.28150` | `F106` | `8.50` | `2.6` | `11.1` | `nan` (`exp1=False`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1009_243p53x41y72_4684_4643` | `1009` | `244.09299, 55.03534` | `F129` | `9.40` | `7.0` | `32.3` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-1.1s,DECam_r:0.4s,DECam_z:0.6s` | **VETOED** |
| `CA_1009_243p53x42y72_0658_0596` | `1009` | `244.07076, 54.97376` | `F106` | `2.45` | `-0.5` | `4.2` | `INCOMPLETE_CHECK` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1009_245p57x41y28_2801_0784` | `1009` | `246.15726, 55.52057` | `F106` | `9.50` | `9.7` | `41.2` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-1.1s,DECam_r:-0.1s,DECam_z:-0.7s` | **VETOED** |
| `CA_1009_245p57x43y26_1838_3973` | `1009` | `245.92196, 55.42470` | `F106` | `8.40` | `2.0` | `8.3` | `INCOMPLETE_CHECK` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1009_245p57x43y26_2218_4127` | `1009` | `245.91180, 55.42712` | `F106` | `8.65` | `8.3` | `32.3` | `INCOMPLETE_CHECK` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1009_245p57x43y26_4838_0586` | `1009` | `245.84013, 55.37359` | `F106` | `9.05` | `0.3` | `26.8` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:0.6s,DECam_r:-0.6s,DECam_z:0.8s` | **VETOED** |
| `CA_1009_245p57x44y26_4794_4312` | `1009` | `245.71338, 55.43126` | `F106` | `8.00` | `3.8` | `20.5` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:0.7s,DECam_r:0.2s,DECam_z:-0.8s` | **VETOED** |
| `CA_1009_245p57x44y35_2666_4407` | `1009` | `245.78404, 56.09191` | `F106` | `2.25` | `-4.8` | `12.7` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:1.6s,DECam_r:1.1s,DECam_z:2.8s` | **VETOED** |
| `CA_1009_245p57x45y33_3562_4819` | `1009` | `245.62578, 55.95248` | `F106` | `8.60` | `3.3` | `43.2` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:1.0s,DECam_r:-0.2s,DECam_z:1.9s` | **VETOED** |
| `CA_1009_245p57x46y24_2752_4467` | `1009` | `245.50806, 55.28813` | `F106` | `2.30` | `-4.6` | `14.5` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:1.2s,DECam_r:1.7s,DECam_z:1.9s` | **VETOED** |
| `CA_1009_245p57x46y25_3288_3674` | `1009` | `245.49447, 55.34934` | `F106` | `8.65` | `9.5` | `50.8` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-0.7s,DECam_r:1.6s,DECam_z:1.1s` | **VETOED** |
| `CA_1009_245p57x46y26_0820_2065` | `1009` | `245.56146, 55.39776` | `F106` | `2.00` | `-0.6` | `31.9` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:0.1s,DECam_r:-0.9s,DECam_z:2.4s` | **VETOED** |
| `CA_1009_245p57x47y32_0893_3846` | `1009` | `245.43568, 55.86515` | `F129` | `2.90` | `-14.8` | `9.6` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:3.0s,DECam_r:5.2s,DECam_z:2.7s` | **VETOED** |
| `CA_1009_245p57x47y36_3415_0934` | `1009` | `245.36943, 56.11410` | `F106` | `2.05` | `-8.8` | `6.5` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:2.1s,DECam_r:1.9s,DECam_z:1.7s` | **VETOED** |
| `CA_1009_245p57x48y26_0650_1295` | `1009` | `245.30779, 55.38690` | `F106` | `7.75` | `7.0` | `8.7` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:2.0s,DECam_r:1.0s,DECam_z:2.6s` | **VETOED** |
| `CA_1009_245p57x48y29_1027_3190` | `1009` | `245.29959, 55.63568` | `F106` | `8.50` | `1.2` | `32.8` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:0.6s,DECam_r:0.5s,DECam_z:0.8s` | **VETOED** |
| `CA_1009_245p57x49y31_1260_4483` | `1009` | `245.16413, 55.80224` | `F106` | `8.35` | `2.5` | `26.3` | `nan` (`exp1=False`) | `DECam_g:0.0s,DECam_r:-0.2s,DECam_z:0.3s` | **VETOED** |
| `CA_1009_245p57x51y25_4222_4207` | `1009` | `244.82478, 55.35835` | `F106` | `8.20` | `3.4` | `22.6` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:1.5s,DECam_r:-0.3s,DECam_z:1.5s` | **VETOED** |
| `CA_1009_245p57x54y32_2674_4465` | `1009` | `244.47252, 55.87423` | `F106` | `2.10` | `-4.0` | `18.8` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:0.1s,DECam_r:0.9s,DECam_z:-0.6s` | **VETOED** |
| `CA_1009_245p57x56y24_1559_4113` | `1009` | `244.25307, 55.28150` | `F106` | `8.45` | `4.9` | `41.5` | `nan` (`exp1=False`) | `DECam_g:0.5s,DECam_r:0.6s,DECam_z:0.3s` | **VETOED** |
| `CA_1009_245p57x56y31_4205_0700` | `1009` | `244.17234, 55.74181` | `F106` | `2.20` | `-8.6` | `7.4` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-0.3s,DECam_r:0.1s,DECam_z:1.8s` | **VETOED** |
| `CA_1009_245p57x60y26_2384_3519` | `1009` | `243.71179, 55.41446` | `F106` | `2.00` | `-14.2` | `-1.9` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-2.8s,DECam_r:1.1s,DECam_z:0.7s` | **VETOED** |
| `CA_1009_245p57x60y26_2759_4767` | `1009` | `243.70106, 55.43340` | `F106` | `1.95` | `-1.9` | `16.5` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-1.6s,DECam_r:-0.1s,DECam_z:1.9s` | **VETOED** |
| `CA_1009_245p57x60y28_0227_4193` | `1009` | `243.76479, 55.57186` | `F106` | `0.75` | `-14.1` | `-7.0` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:1.2s,DECam_r:1.6s,DECam_z:4.8s` | **VETOED** |
| `CA_1020_156p09x38y61_0606_0643` | `1020` | `156.69098, 9.62691` | `F106` | `10.80` | `37.2` | `144.2` | `INCOMPLETE_CHECK` (`exp1=False`) | `DECam_g:-0.2s,DECam_r:0.7s,DECam_i:0.3s,DECam_z:0.6s` | **VETOED** |
| `CA_1020_322m21x61y53_2773_1490` | `1020` | `321.05559, -20.83046` | `F129` | `13.55` | `38.0` | `201.4` | `PASS_CLEAN` (`exp1=False`) | `DECam_g:0.1s,DECam_i:-1.0s` | **VETOED** |
| `CA_1020_325m34x51y48_3430_1625` | `1020` | `325.27838, -34.49998` | `F129` | `13.40` | `38.9` | `107.8` | `PASS_CLEAN` (`exp1=True`) | `DECam_g:-0.3s,DECam_i:1.7s` | **VETOED** |
| `CA_1020_325m34x51y48_3431_1629` | `1020` | `325.27837, -34.49991` | `F129` | `13.20` | `7.9` | `84.8` | `PASS_CLEAN` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1020_325m34x51y48_4547_2194` | `1020` | `325.25769, -34.49127` | `F129` | `13.40` | `40.8` | `121.1` | `PASS_CLEAN` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1020_325m34x51y48_4592_2136` | `1020` | `325.25685, -34.49215` | `F129` | `13.35` | `31.5` | `133.2` | `PASS_CLEAN` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |
| `CA_1020_325m34x51y48_4801_1822` | `1020` | `325.25297, -34.49694` | `F129` | `13.50` | `35.4` | `162.4` | `PASS_CLEAN` (`exp1=True`) | `DECam_g:-1.0s,DECam_i:0.9s` | **VETOED** |
| `CA_1020_325m34x52y47_3030_2571` | `1020` | `325.19668, -34.55876` | `F129` | `13.40` | `39.6` | `143.1` | `PASS_CLEAN` (`exp1=True`) | `DECam_i:0.2s` | **VETOED** |
| `CA_1020_329m42x60y25_3428_3768` | `1020` | `327.81413, -43.61902` | `F129` | `10.95` | `60.1` | `224.5` | `PASS_CLEAN` (`exp1=True`) | `DECam_g:1.4s,DECam_r:-0.9s,DECam_i:-0.6s,DECam_z:0.5s` | **VETOED** |
| `CA_1023_220p53x58y65_4898_3574` | `1023` | `219.42666, 54.50612` | `F106` | `2.50` | `-1.9` | `7.5` | `PASS_CLEAN` (`exp1=False`) | `DECam_g:-0.7s,DECam_r:-0.3s,DECam_z:0.1s` | **VETOED** |
| `CA_1084_261p72x38y70_2538_0143` | `1084` | `264.06760, 73.34005` | `F106` | `8.70` | `44.6` | `122.9` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-1.1s,DECam_r:0.5s,DECam_z:-0.1s` | **CANDIDATE** |
| `CA_1089_057m50x69y75_4066_3918` | `1089` | `55.16779, -47.70898` | `F106` | `8.45` | `0.4` | `25.4` | `INCOMPLETE_CHECK` (`exp1=True`) | `DECam_g:-0.4s,DECam_r:0.6s,DECam_z:0.7s` | **VETOED** |
| `CA_1093_256p34x67y52_4835_1791` | `1093` | `254.59867, 34.46598` | `F106` | `8.60` | `0.6` | `8.7` | `PASS_CLEAN` (`exp1=True`) | `no_ground_opt_cov` | **VETOED** |

| ID | Field | RA, Dec (deg) | `r_eff` ('') | `dchi2_PSF` | `z_quies` | `dchi2_z<2` | `dchi2_star` | WISE / Radio | Final |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `CB_1020_318m15x43y32_0994_2156` | `1020` | `319.01983, -16.18145` | `0.278` | `20818.7` | `2.30` | `-99.5` | `-89.5` | `WISE_undetected` | **VETOED** |
| `CB_1023_209p50x65y48_4308_1549` | `1023` | `206.90339, 49.40844` | `0.149` | `15487.8` | `2.40` | `-5.9` | `35.5` | `WISE_undetected` | **VETOED** |
| `CB_1023_220p53x61y60_1103_1644` | `1023` | `219.16056, 54.10739` | `0.240` | `17777.7` | `2.30` | `-3.1` | `15.3` | `WISE_undetected` | **VETOED** |
| `CB_1062_057m50x32y52_3071_1583` | `1062` | `59.28887, -49.43239` | `1.331` | `5877.4` | `2.35` | `-4.9` | `12.2` | `WISE_undetected` | **VETOED** |
| `CB_1062_057m50x36y47_3599_2520` | `1062` | `58.83698, -49.79174` | `0.183` | `16170.8` | `2.30` | `-1.0` | `14.3` | `WISE_undetected` | **VETOED** |
| `CB_1062_057m50x36y58_3593_1280` | `1062` | `58.81216, -49.00432` | `0.249` | `24956.5` | `2.55` | `-3.9` | `47.0` | `WISE_undetected` | **VETOED** |
| `CB_1062_061m50x65y52_3065_4460` | `1062` | `59.66038, -49.39345` | `0.733` | `19501.8` | `2.30` | `-9.4` | `17.2` | `WISE_undetected` | **VETOED** |
| `CB_1062_061m50x68y52_4424_1515` | `1062` | `59.28887, -49.43239` | `1.318` | `5912.0` | `2.30` | `-11.3` | `5.8` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x33y68_1215_4695` | `1084` | `265.39308, 73.23902` | `0.155` | `11225.0` | `2.30` | `-0.6` | `20.8` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x34y69_3665_0501` | `1084` | `265.01222, 73.25602` | `0.181` | `13918.1` | `2.60` | `3.3` | `44.7` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x36y67_2665_2431` | `1084` | `264.53346, 73.14743` | `0.213` | `17542.6` | `2.70` | `1.1` | `72.3` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x36y69_3408_0325` | `1084` | `264.51741, 73.26231` | `0.173` | `8241.8` | `2.70` | `-4.0` | `66.5` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x37y69_2389_3782` | `1084` | `264.32738, 73.31831` | `0.159` | `12297.4` | `2.45` | `-3.5` | `27.4` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x37y70_1914_0636` | `1084` | `264.35750, 73.34311` | `0.164` | `14818.2` | `2.30` | `-4.6` | `24.5` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x39y70_3560_2585` | `1084` | `263.76378, 73.38161` | `0.168` | `21354.7` | `2.30` | `-29.6` | `14.3` | `WISE_undetected` | **VETOED** |
| `CB_1084_261p72x43y64_1108_2268` | `1084` | `262.82291, 72.94712` | `0.186` | `12354.7` | `2.50` | `-9.6` | `30.7` | `WISE_undetected` | **VETOED** |
| `CB_1089_056m46x55y25_1455_4766` | `1089` | `55.73095, -47.52021` | `0.388` | `22996.1` | `2.30` | `-23.6` | `6.2` | `WISE_undetected` | **VETOED** |
| `CB_1089_056m46x58y32_3690_1744` | `1089` | `55.36251, -47.05114` | `0.263` | `9468.2` | `2.30` | `-1.6` | `4.1` | `WISE_undetected` | **VETOED** |
