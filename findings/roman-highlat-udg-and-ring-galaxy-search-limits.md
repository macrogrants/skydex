---
id: roman-highlat-udg-and-ring-galaxy-search-limits
name: 'Roman high-latitude multi-band mosaics: ultra-diffuse and ring-galaxy search and its limits'
short_description: 'Multi-band UDG and ring-galaxy search across 12 Roman fields: 3 known Fornax LSBGs recovered; limits measured'
claim: A blind two-channel morphological search of high-latitude multi-band Roman WFI commissioning L3 sky-cell mosaics for
  (A) uncatalogued ultra-diffuse and low-surface-brightness dwarf galaxies (Re >= 1.5 arcsec, <mu>e,F158 >= 24.0 AB mag/arcsec2,
  b/a > 0.35 across 346 sky cells covering 1.639 deg2 in 11 fields of programs 1009, 1023, 1060, 1062, 1084 and 1093; programs
  1036 and 1052 audited as WFI_WFSC L2-only, with the 1036 NEP pointing covered in L3 by 1084) and (B) resolved collisional,
  polar-ring and Hoag-type ring galaxies (0.8 <= R_ring <= 8.0 arcsec across 370 sky cells and 135,736 extended parent sources
  in 12 fields including 1049 COSMOS) finds no credible new uncatalogued UDG or physical ring galaxy surviving full-resolution
  0.055 arcsec/px unmasked pixel and 58-archive verification. In Channel A, 29 real detections pass all pre-registered multi-band,
  Gaia star/spike, Sérsic and Galactic cirrus cuts against 7 in sign-flipped negative mosaics (0 across 9 non-tidal fields;
  6 in NGC 1316 background-oversubtraction troughs and 1 in EDFS). Three of the 29 blindly recover known Fornax LSBGs/dwarfs
  to 0.2-1.8 arcsec (DES Y3 LSBG 13806, DES Y3 LSBG 13807 and FDS26_DWARF105, alongside 79/129 known Fornax LSB dwarfs detected
  at S/N >= 6). All 26 remaining Channel A detections match archival NOIRLab Source Catalog DR2 / Legacy Surveys DR10 extended
  sources within 0.06-1.93 arcsec and resolve at 0.055 arcsec/px into 20 core-masked higher-SB spirals/ellipticals (unmasked
  2D Sérsic <mu>e,F158 = 20.72-23.63 mag/arcsec2), 3 outer tidal plumes/shells of brighter galaxies, and 3 compact-galaxy
  pair blends. In Channel B, 8 candidates pass Rules B1-B4 against 0/182 star-cluster superposition controls and 2/464 post-calibration
  azimuthal phase-scrambled controls, and all 8 resolve at 0.055 arcsec/px into 7 crowded Fornax inter-star voids and 1 four-galaxy
  background group asterism. Full-resolution 2D synthetic pixel injections (1,082 pre-mask Sérsic UDGs and 364 PSF-convolved
  Ring+Core models) quantify exact surface-brightness and ring-magnitude completeness across all searched fields.
claim_type: null-result
status: candidate
kind: galaxy-morphology-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: findings/assets/roman-highlat-udg-and-ring-galaxy-search-limits/fornax_positive_controls.webp
  cutout_label: Blind positive-control recovery of 3 catalogued Fornax LSBGs/dwarfs in Roman WFI program 1060
  cutouts:
  - src: findings/assets/roman-highlat-udg-and-ring-galaxy-search-limits/fornax_positive_controls.webp
    label: 'Blind positive-control recovery in program 1060 (Fornax outskirts): DES Y3 LSBG 13807 (0.2" match), DES Y3 LSBG
      13806 (0.2" match), and FDS26_DWARF105 (1.8" match)'
  - src: findings/assets/roman-highlat-udg-and-ring-galaxy-search-limits/udg_verification_classes.webp
    label: 'Full-resolution 0.055"/px verification of the 26 unmatched Channel A survivors: 20 core-masked bright disks/spirals,
      3 outer tidal plumes, and 3 compact-pair halo blends'
  - src: findings/assets/roman-highlat-udg-and-ring-galaxy-search-limits/ring_verification_examples.webp
    label: 'Channel B 0.055"/px multi-band verification of the 8 algorithmic B1-B4 survivors: 1 compact 4-galaxy group asterism
      (RING_005) and 7 crowded point-source voids'
  - src: findings/assets/roman-highlat-udg-and-ring-galaxy-search-limits/injection_completeness_2d.webp
    label: End-to-end 2D synthetic pixel-injection completeness across (Re, <mu>e,F158) for 515 deep-field UDGs and across
      (R_ring, m_ring,F158) for 364 PSF-convolved Ring+Core models
  crosshair: false
  fov_arcsec: 53.0
  survey: auto
  blink_surveys: []
  scale_label: 53 arcsec (wide) / 18 arcsec (0.055"/px zoom)
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI high-latitude UDG search (11 fields, 1.639 deg2)
- Roman WFI collisional and Hoag ring-galaxy search (12 fields, 370 sky cells)
summary_rows:
- label: Footprint searched
  value: 346 sky cells (1.639 deg2, 11 fields) for UDGs; 370 cells (12 fields, 135,736 galaxies) for rings
  dim: current-scheme (vparity = -1) multi-band L3 coadds in programs 1009, 1023, 1049, 1060, 1062, 1084, 1093 (1036 and 1052
    audited as WFI_WFSC L2-only)
- label: Channel A UDG cutflow
  value: 29 real A1-A6 survivors vs 7 negative-mosaic detections (0 in 9 of 11 fields)
  dim: 3 blindly recover catalogued Fornax LSBGs/dwarfs (0.2-1.8" match; 79/129 known Fornax dwarfs detected at S/N >= 6)
- label: Channel A pixel & archive audit
  value: '26 unmatched: 20 core-masked spirals/disks, 3 tidal plumes, 3 pair blends, 0 new UDGs'
  dim: all 26 match NSC DR2 / Legacy Surveys DR10 extended sources within 0.06-1.93"; PASS_CLEAN on predecessor persistence
    checks
- label: Channel B ring search & controls
  value: 8 B1-B4 survivors vs 0/182 star-cluster and 2/464 post-B-A2 phase-scrambled controls
  dim: visual 0.055"/px multi-band audit resolves 7 crowded Fornax point-source voids and 1 four-galaxy group asterism (0
    physical rings)
- label: 2D pixel-injection completeness
  value: 'UDGs: 46-71% at <mu>e,F158 = 25.5 in deep fields; Rings: 75-94% at m_F158 <= 20.5 (1.0-3.5")'
  dim: 1,082 pre-mask full-res 2D Sersic UDG injections + 364 PSF-convolved 2D Ring+Core injections
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1009, 1023, 1036, 1049, 1052,
    1060, 1062, 1084 and 1093; data processed and served by the Roman Science Operations Center at STScI (MAST). Archival
    comparison images and catalogues: DESI Legacy Imaging Surveys DR10, NOIRLab Source Catalog DR2, CDS/Harvard VizieR (SMUDGes,
    DES Y3 LSBG, Fornax FDS, CSRG, HyperLEDA, 2MASS XSC), ESA Gaia DR4, NASA/IPAC Extragalactic Database (NED), SIMBAD, and
    SCiMMA Hopskotch.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning L3 sky-cell mosaics (programs 1009, 1023, 1049, 1060, 1062, 1084, 1093)
  release: First public commissioning release (December 2026 bucket index)
viewer_data:
  export_pill: 2D pre-mask UDG pixel-injection completeness peaks at <mu>e = 24.75-25.5 in deep mosaics; 0 new uncatalogued
    UDGs or rings survive 0.055"/px checks
  plot:
    mode: line
    x_label: Injected mean F158 surface brightness <mu>e (AB mag / arcsec2)
    y_label: End-to-end Channel A recovery fraction (Rules A1-A6)
    y_ref: 0.5
    series:
    - label: 'Deep mosaics (1060/1062/1084): UDG Re = 7.0"'
      color: '#2563eb'
      points:
      - - 24.0
        - 0.241
        - 0.079
      - - 24.75
        - 0.583
        - 0.101
      - - 25.5
        - 0.714
        - 0.099
      - - 26.25
        - 0.417
        - 0.101
      - - 27.0
        - 0.214
        - 0.078
    - label: 'Deep mosaics (1060/1062/1084): UDG Re = 2.5"'
      color: '#16a34a'
      points:
      - - 24.0
        - 0.091
        - 0.061
      - - 24.75
        - 0.206
        - 0.069
      - - 25.5
        - 0.457
        - 0.084
      - - 26.25
        - 0.071
        - 0.049
      - - 27.0
        - 0.0
        - 0.0
    - label: 'Medium mosaics (1023/1009, 170 s): UDG Re = 4.0"'
      color: '#ea580c'
      points:
      - - 24.0
        - 0.412
        - 0.119
      - - 24.75
        - 0.556
        - 0.117
      - - 25.5
        - 0.235
        - 0.103
      - - 26.25
        - 0.048
        - 0.046
      - - 27.0
        - 0.0
        - 0.0
known_check:
  date: '2026-12-12'
  sources:
  - 'VizieR CfA/CDS positive-control verified queries (15/15 controls OK): SMUDGes III/IV/V (J/ApJS/267/27), DES Y3 LSBGs
    (J/ApJS/252/18), Fornax Deep Survey LSB/dwarfs (J/A+A/623/A1, J/A+A/661/A53), 50 Mpc Galaxy Catalog (J/AJ/167/31), Updated
    Nearby Galaxy Catalog (J/AJ/145/101), ELVES (J/ApJ/933/47), MATLAS (J/MNRAS/506/5494), Catalogue of Southern Ringed Galaxies
    (J/ApJS/96/39), HyperLEDA (VII/237/pgc), 2MASS XSC (VII/233/xsc)'
  - '58-source multi-wavelength registry (crossval_registry.py) on all 34 Channel A + B survivors: NOIRLab Source Catalog
    DR2 (datalab_nsc_dr2), Legacy Surveys DR10 images and photo-z (VII/292), DESI DR1 spectroscopy, SDSS DR18, SkyMapper DR4,
    ESA Gaia DR4, Euclid Q1/DR1 MER, GALEX UV, WISE/Spitzer IRSA, LOFAR/VLASS/FIRST radio, eROSITA/Chandra/XMM X-ray, NED
    TAP, SIMBAD Harvard TAP, Fink TNS mirror, ANTARES, and 26 live SCiMMA Hopskotch streams'
  - 'Skydex live internal position index (81,727 indexed positions): checked at 30 arcsec on all Channel A and Channel B survivors'
  result: Three Channel A survivors in program 1060 blindly recover published Fornax LSBGs/dwarfs (DES Y3 LSBG 13806, DES
    Y3 LSBG 13807, FDS26_DWARF105). All 26 remaining Channel A survivors match NOIRLab Source Catalog DR2 / Legacy Surveys
    DR10 extended sources within 0.06-1.93 arcsec and resolve at 0.055 arcsec/px into core-masked higher-SB galaxies (20),
    outer tidal plumes/shells (3), or compact-galaxy pair blends (3). All 8 Channel B survivors resolve into crowded point-source
    voids (7) or a 4-galaxy background group asterism (1).
reported_to: not yet
reproduce:
  command: sh findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/run_all.sh
  data_inputs: Public STScI Roman commissioning S3 bucket L3 _coadd.asdf sky-cell mosaics, _asn.json associations, L2 _wcs.asdf
    headers, and L4 _cat.parquet predecessor catalogues (anonymous HTTP range/GET requests); Legacy Surveys DR10 cutout API;
    Gaia DR4, NOIRLab Data Lab, VizieR, NED, and SIMBAD TAP.
  files:
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/run_all.sh
    label: End-to-end reproduction shell script in execution order
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/RULES.md
    label: Dated pre-registered detection and morphology rules with all pre-unblinding control amendments
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/program_and_fields_inventory.txt
    label: Program L2/L3/L4 audit (1052 and 1036 WFI_WFSC L2-only) and 12 multi-band field summary
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/channel_a_tables.txt
    label: Channel A 11-field summaries, real/negative/injection cutflows, 2D UDG completeness grids, and Fornax known-LSB
      recovery
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/channel_a_candidates_audit.txt
    label: All 29 Channel A survivors (3 known Fornax LSBGs + 26 unmatched), unmasked 2D Sersic parameters, and 4-to-8-band
      photometry
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/channel_b_tables.txt
    label: Channel B 12-field real vs phase-scrambled/star-cluster cutflows, 2D Ring+Core completeness, and 8 survivor SEDs
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/persistence_and_crossval_audit.txt
    label: Predecessor-exposure latent-image persistence summary (1,267 exposure hits) and 58-archive cross-validation summary
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/l3_stream.py
    label: HTTP range-request L3 ASDF coadd block streamer and TAN WCS utilities
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/01_inventory.py
    label: Program data-level audit and vparity=-1 high-latitude multi-band sky-cell inventory
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/02_fetch_masks_known.py
    label: Gaia DR4 bright-star masks and HyperLEDA/2MASS known-galaxy fetcher
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/02b_supplement_lsb_known.py
    label: Positive-control verified SMUDGes, DES Y3 LSBG, Fornax FDS, CSRG ring, SIMBAD, and NED fetcher
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/03_stream_cells.py
    label: Single-pass L3 streamer with full-res 2D UDG and Ring+Core pixel injections and empirical controls
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/04_channel_a_udg.py
    label: Channel A projection mosaic builder, 3-scale matched filter, 2D Sersic fitter, and completeness analyzer
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/05_channel_b_ring.py
    label: Channel B ring aggregator, outer-boundedness evaluator, and multi-band ring-vs-core SED analyzer
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/06_vet_latent_crossval.py
    label: Full-visit multi-band Roman + Legacy DR10 FITS photometry, wcs_l2 exposure mapper, and 58-archive runner
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/06b_deep_vet_final.py
    label: Unmasked-core 2D Sersic surface-brightness verifier and 3-arcmin host-environment checker
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/06c_latent_and_catalog_audit.py
    label: Verified predecessor-exposure persistence runner and NSC DR2 / Legacy DR10 pixel-class auditor
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/07_package_skydex.py
    label: Publication WebP figure builder and Skydex entry packager
  - path: findings/code/roman-highlat-udg-and-ring-galaxy-search-limits/run_stream_2workers.py
    label: Load-gated 2-worker single-threaded pipeline orchestrator
---

## Scope and Program Audit

Earlier searches of the Roman Space Telescope public commissioning release examined dwarf galaxies only around NGC 1433 (program `1089`) and Abell 3128 (program `1061`) and bright catalogued mergers only in `1049/1062/1084`. Here we carried out a systematic, pre-registered two-channel pixel search across the remaining high-latitude multi-band Roman WFI footprint:

1. **Program data-level audit**: Querying the complete release index (`keys.tsv`) and `visit_index.csv` across all nine target programs (`1009, 1023, 1036, 1049, 1052, 1060, 1062, 1084, 1093`) established that **`1052`** (`RA 171.41°, Dec +25.08°`, `14,400` L2 files) and **`1036`** (`RA 264.45°, Dec +73.08°`, `16,920` L2 files) consist exclusively of Wavefront Sensing & Control (`WFI_WFSC`) L2 exposures with **zero L3 coadds and zero L4 catalogues**. However, program **`1084`** (`WFI_IMAGE` 5-filter `F087..F184` deep mosaic) directly covers the `1036` North Ecliptic Pole pointing `(264.45°, +73.08°)` and was searched there. All L3 sky cells were filtered strictly to the current `vparity = -1` calibration pipeline (`146,898` high-latitude multi-band coadd rows) to prevent duplicate mirrored sky cells from pipeline `1.0.3`.
2. **Channel A — Ultra-Diffuse Galaxies (UDGs) & Low-Surface-Brightness (LSB) Dwarfs**: Searched **346 contiguous multi-band sky cells (`1.6392 deg²` net unmasked sky area)** across **11 high-latitude fields** (`F1060_Fornax` in the Fornax cluster / NGC 1316 outskirts [`0.3710 deg²`, `27.03 mag/arcsec²` $1\sigma$ depth per `0.44"` block], `F1023_207p50` [`0.1600 deg²`, 8 filters], `F1023_220p54` [`0.1245 deg²`, 8 filters], `F1093_255p34` [`0.1150 deg²`], five `F1009` high-latitude 4–8 filter mosaics [`0.5126 deg²` combined], `F1062_EDFS` [`0.1625 deg²`, 6 filters, `26.90 mag/arcsec²`], and `F1084_NEP` [`0.1936 deg²`, 5 filters, `27.78 mag/arcsec²`]).
3. **Channel B — Collisional, Polar-Ring & Hoag-Type Ring Galaxies**: Searched **370 multi-band sky cells (`135,736` extended parent sources)** at full `0.055"/px` resolution across all **12 fields** (the 11 Channel A fields plus `F1049_COSMOS` 24-cell `F062+F158` core) for closed/nearly-closed stellar rings with $0.8'' \le R_{\text{ring}} \le 8.0''$.

All selection thresholds and dated pre-unblinding control/positive-control calibration amendments (`B-A1`, `A-A1`, `A-A2`, `B-A2`) were frozen in `RULES.md` prior to inspecting candidate cutouts.

## Channel A Results: Cutflow, Empirical Controls & Positive-Control Recovery

Each sky cell was compact-source masked (`>3.5\sigma` `7x7` box plus downsampled `>40\sigma` and `>400\sigma` bright halos, jointly applied across detection and confirmation bands), block-averaged `8x8` to `0.44"/px`, assembled into TAN-projection mosaics (verified to `< 0.5"` WCS precision against cell centres), background-subtracted on a `77.4"` scale, and filtered with inverse-variance-normalized (`sqrt(den)`) Gaussian kernels at $\sigma = 1.0'', 2.2'', 4.5''$.

| Sample | $\text{S/N} \ge 6$ triggers | `A1` ($\text{S/N} \ge 7.5$) | `A2` (multi-band) | `A3` ($\text{cov}, \text{edge}$) | `A4` (Gaia star/spike + $D_{25}$) | `A5` (2D Sérsic UDG) | `A6` (cirrus + $2R_e$ colour) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Real mosaics (11 fields)** | 5,872 | 3,747 | 2,622 | 1,274 | 127 | 44 | **29** |
| **Sign-flipped negative control (`neg`)** | 952 | 563 | 396 | 338 | 261 | 9 | **7** |
| **Pre-mask 2D UDG pixel injections (`inj`)** | 6,203 | 4,061 | 2,932 | 1,561 | 383 | 270 | **197** |

- **Negative-image control**: Across **9 of the 11 fields (`1.1057 deg²`)**, sign-flipped mosaics `-(b8 - bg)` yield **0 survivors** at `A6` (`1` in `F1062_EDFS`, and `6` in `F1060_Fornax` produced by `77.4"` background-subtraction troughs beside NGC 1316's extended outer tidal shells).
- **Blind positive-control recovery**: Out of `129` catalogued SMUDGes, DES Y3 LSBG, and Fornax Deep Survey (FDS) LSB/dwarf galaxies inside the searched `F1060_Fornax` footprint (`edge >= 15"`), **`79` (`61.2%`)** are blindly detected at $\text{S/N} \ge 6$, and **3 genuine Fornax LSBGs/dwarfs pass every automatic UDG cut `A1–A6`** (`DES_Y3_LSBG:13807` at `0.2"`, $R_e = 4.31''$, $\langle\mu_e\rangle_{\text{F158}} = 24.62$; `DES_Y3_LSBG:13806` at `0.2"`, $R_e = 3.86''$, $\langle\mu_e\rangle_{\text{F158}} = 24.52$; and `FDS26_DWARF105` at `1.8"`, $R_e = 5.07''$, $\langle\mu_e\rangle_{\text{F158}} = 24.17$; shown in `fornax_positive_controls.webp`).

## Full-Resolution `0.055"/px` Unmasked Verification of All 26 Unmatched Channel A Survivors

For every one of the 26 locally unmatched `A1–A6` survivors, we streamed all 4–8 available Roman filters (stacking up to 4 visits/filter), measured calibrated DECam Legacy Surveys DR10 `g, r, z` FITS photometry, resolved `1,267` constituent L2 WFI detector-exposure hits via `wcs_l2` for predecessor-exposure persistence testing (`latent_check_agy.py`), queried all **58 registered public archives** (`crossval_registry.py` including SCiMMA Hopskotch), and fitted **unmasked-core 2D Sérsic models** directly on the full-resolution `0.055"/px` detection stamps (masking external neighbors only at $r_{\text{ell}} > \max(1.1 R_e, 1.5'')$, never the galaxy core):

1. **Core-masked intermediate/high-SB spirals and ellipticals (`20 / 26`)**: Their central $0.5''$ unmasked surface brightness is $\mu_{0,\text{F158}} = 21.41\text{–}23.88\text{ mag arcsec}^{-2}$ and their unmasked 2D Sérsic mean surface brightness is $\langle\mu_e\rangle_{\text{F158,unmasked}} = 20.72\text{–}23.63\text{ mag arcsec}^{-2}$ ($< 24.0\text{ mag arcsec}^{-2}$). Their bright cores exceeded `3.5\sigma` in Stage 1, leaving only their $\mu \sim 24.2\text{–}25.6$ outer exponential disks unmasked (e.g. two-arm spiral `F1023_220p54_r_0181` in `udg_verification_classes.webp`).
2. **Outer tidal plumes and shells of brighter galaxies (`3 / 26`)**: `F1060_Fornax_r_0694` ($R_e = 21.6''$ NGC 1316 tidal shell), `F1084_NEP_r_0303` ($R_e = 6.2''$ interacting merger plume), and `F1062_EDFS_r_0376` (`RA 58.83255°, Dec -49.24461°`, $\langle\mu_e\rangle_{\text{F158}} = 25.93\text{ mag arcsec}^{-2}$, `PASS_CLEAN` across 72 predecessor pairs and 262 px of detector dither across 2026-09-29 and 2026-10-11, but revealed in stacked `F129+F158+F184` and `0.055"/px` zoom images to be a continuous diffuse tidal plume extending `20.8"` SW from the $z_{\text{phot}} = 0.249 \pm 0.020$ barred spiral `WISEA J035521.53-491428.4`).
3. **Compact-galaxy pair halo blends (`3 / 26`)**: `F1062_EDFS_r_0396`, `F1023_220p54_r_0325`, and `F1084_NEP_r_0542` resolve at `0.055"/px` into close pairs of compact high-SB galaxies whose blended outer halos mimicked a single diffuse profile at `0.44"/px`.
4. **100% archival source match**: All **26 of 26 (`100%`)** match catalogued extended sources (`EXP`, `DEV`, `SER`, `REX`) in NOIRLab Source Catalog DR2 / Legacy Surveys DR10 within `0.06"–1.93"` (`channel_a_candidates_audit.txt`). **Zero credible new uncatalogued UDGs remain.**

## Channel B Collisional / Polar-Ring / Hoag Ring Search & Empirical Controls

Across all 12 fields (`370` sky cells, `135,736` extended parent sources), triggers from low-concentration extended peaks (`B1(1)`) and 6-scale Annulus-minus-Trough matched filters (`B1(2)`, $R \in [0.9'', 5.8'']$) were evaluated on `0.11"/px` 3-band stamps under frozen trough contrast ($C_{\text{ring}} \ge 0.35$, $\text{S/N}_{\text{trough}} \ge 6.5$, net ring $\text{S/N} \ge 14$), 8-sector closure + anti-clumping (`B3`), azimuthal outer-annulus falloff + 2D centroid enclosure + 4-axis cardinal intersection (`Amendment B-A2`, calibrated after Roman double-spider parallel diffraction spikes produced `227` pre-amendment false positives in `F1023_207p50`, reduced to `0`), and multi-filter confirmation (`B4`):

| Sample | Input / Parent count | `B1` clean triggers | `B2` trough + net ring | `B3` closure + outer falloff | `B4` multi-filter survivors |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Real galaxies (12 fields, 370 cells)** | 135,736 | 25,865 | 4,274 | 158 | **8** |
| **Star-cluster superposition control (`3–6` PSFs)** | 182 | 169 | 16 | 0 | **0** |
| **Azimuthal Fourier phase-scrambled control (9 post-`B-A2` fields)** | 464 | 354 | 58 | 6 | **2** |
| **Azimuthal Fourier phase-scrambled control (all 12 fields)** | 740 | 566 | 112 | 26 | **22** |

*(Note: In the first 3 streamed fields prior to `B-A2`, `real` triggers were re-evaluated on saved `cut11` stamps under `B-A2`, whereas `ctrl_phasescram` stamps were not cached on disk; across all 9 fields streamed natively under `B-A2`, `ctrl_phasescram` yields `2 / 464 = 0.43%`, and `0 / 392` outside NEP.)*

Full-resolution `0.055"/px` multi-band cutouts (`ring_verification_examples.webp`) resolve all **8** `B1–B4` survivors in `F1060_Fornax` into **7 inter-source voids** inside a crowded resolved point-source region (`052m38x61y60/61`) and **1 four-galaxy compact background group asterism** (`RING_005` at `RA 50.42451°, Dec -37.56571°`, $R = 2.69''$). **Zero physical collisional, polar-ring, or Hoag-type ring galaxies are present.**

## 2D Synthetic Pixel-Injection Sensitivity & Sky-Density Upper Limits

1. **Channel A UDG completeness (`1,082` usable full-res `0.055"/px` pre-mask 2D Sérsic injections; `injection_completeness_2d.webp`)**: Injecting synthetic UDGs *before* `3.5\sigma` compact-source masking reveals a physical surface-brightness bandpass: in deep `300–600 s` fields (`F1060_Fornax`, `F1062_EDFS`, `F1084_NEP`, $n = 515$), bright $\langle\mu_e\rangle_{\text{F158}} = 24.0$ models suffer central self-masking (`0–24%` recovery), whereas true ultra-diffuse models peak at **`45.7%` ($R_e = 2.5''$) to `71.4%` ($R_e = 7.0''$) at $\langle\mu_e\rangle_{\text{F158}} = 25.50\text{ mag arcsec}^{-2}$**, remain **`30.8%–41.7%` complete at $26.25\text{ mag arcsec}^{-2}$ ($R_e = 4.0''\text{–}7.0''$)**, and reach **`21.4%` at $27.00\text{ mag arcsec}^{-2}$ ($R_e = 7.0''$)**. In medium `160–175 s` fields (`F1023`, `F1009_075m57/239p55`, $n = 321$), recovery peaks at **`45.5%–64.3%` across $\langle\mu_e\rangle_{\text{F158}} = 24.00\text{–}24.75\text{ mag arcsec}^{-2}$**. For isolated uncatalogued UDGs at $\langle\mu_e\rangle_{\text{F158}} = 25.5$, $R_e \in [2.5'', 7.0'']$ across the `0.727 deg²` deep-mosaic subset (mean completeness `0.50`), zero detections imply a 95% Poisson upper limit of **$< 8.2\text{ deg}^{-2}$** beyond existing Legacy DR10 / NSC DR2 detections.
2. **Channel B Ring+Core completeness (`364` PSF-convolved 2D injections across 12 fields)**: End-to-end `B1–B4` recovery across $f_{\text{core}} \in \{0.0, 0.35\}$ is **`76.5%–93.8%` at $m_{\text{ring,F158}} = 18.5$ ($R_{\text{ring}} = 1.0''\text{–}3.5''$)**, **`53.8%–88.9%` at $m_{\text{ring,F158}} = 19.5$**, and **`58.8%–75.0%` at $m_{\text{ring,F158}} = 20.5$ ($R_{\text{ring}} = 1.0''\text{–}2.0''$)** (`53.3%–58.8%` at $R_{\text{ring}} = 6.0''$ for $m \le 19.5$). Across the `~1.75 deg²` 12-field footprint (mean completeness `0.78` for $m_{\text{ring,F158}} \le 20.0$, $1.0'' \le R_{\text{ring}} \le 3.5''$), zero physical rings imply a 95% CL sky-density upper limit of **$< 2.2\text{ deg}^{-2}$**, consistent with the rare local/moderate-$z$ collisional-ring incidence ($\sim 0.2\text{–}0.8\text{ deg}^{-2}$).
