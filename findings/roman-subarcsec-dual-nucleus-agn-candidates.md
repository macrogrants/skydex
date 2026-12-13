---
id: roman-subarcsec-dual-nucleus-agn-candidates
name: Three sub-arcsecond dual-nucleus AGN candidates and offset/outburst limits in Roman commissioning fields
batch_count: 3
short_description: Three 0.72-1.08 arcsec dual-nucleus AGN candidates across 20,489 active black holes in Roman
  WFI commissioning images
claim: 'A two-channel search across 20,489 multi-wavelength active supermassive black holes (Gaia DR4, LOFAR LoTSS
  DR2, VLASS, FIRST, RACS, Chandra CSC 2.1, 4XMM, eRASS1, DESI/SDSS/Milliquas/WISE R90) and 96,338 multi-epoch galaxy
  nuclei in 4,956 in-focus Roman WFI commissioning exposures (tied locally to Gaia DR4 at 6.9 mas median 2D scatter)
  identifies three novel multi-filter, detector-dithered sub-arcsecond dual-nucleus active galaxy candidates inside
  resolved merger hosts: Roman J161816.00+552146.8 (PGC 2499392, program 1009, z = 0.1856 SDSS broad-line + FIRST/LoTSS
  radio AGN; sep = 0.718 arcsec = 2.23 kpc, with both nuclei separately detected in Gaia DR4), Roman J100047.67+020406.7
  (2MASX J10004765+0204067, program 1049, z = 0.1853 SDSS broad-line + VLA 3 GHz radio AGN; sep = 1.076 arcsec =
  3.34 kpc), and Roman J034342.04-470308.5 (RACS-MID1 J034342.0-470309, program 1089, 23.6 mJy radio AGN; sep =
  0.908 arcsec across 7 WFI bands with secondary brightening to f2/f1 = 0.72 in F213). Both blind positive controls
  (CID-42 at 0.494 arcsec in F062 and 1043_42467 at Delta m = 0.489 mag, 34.2 sigma in P1043) are recovered blind.
  No isolated astrometrically offset (>5 sigma) single-nucleus SMBH survives pixel vetting (0 after refuting 4 neighbor-blend
  pulls; 4/529 real vs 6/34 galaxy controls), and no novel nuclear outburst (|Delta m| >= 0.25 mag, >= 6 sigma)
  survives across the unsearched 30.8-84.6 d baselines of programs 1028, 1043, 1013+1016, and L2-only PFAC 1031+1035+1036+1037.'
claim_type: new discovery
status: candidate
kind: sub-arcsecond-dual-nucleus-agn-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/cand1-j161816p552147.webp
    label: 'Roman J161816.00+552146.8 (AGN_16116 / PGC 2499392, program 1009, z = 0.1856): two compact nuclei 0.718
      arcsec (2.23 kpc) apart across F087, F146, and F158; both detected in Gaia DR4 inside a FIRST/LoTSS broad-line
      AGN host'
  - src: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/cand2-j100047p020407.webp
    label: 'Roman J100047.67+020406.7 (AGN_09795 / 2MASX J10004765+0204067, program 1049, z = 0.1853): two compact
      nuclei 1.076 arcsec (3.34 kpc) apart in F062 and F158 across a 2,286 px detector dither; SDSS broad-line +
      VLA 3 GHz radio AGN'
  - src: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/cand3-j034342m470309.webp
    label: 'Roman J034342.04-470308.5 (AGN_02607 / RACS-MID1 J034342.0-470309, program 1089, z_phot = 0.69): 0.908
      arcsec double nucleus across F087, F158, and F213 in a 23.6 mJy radio-loud AGN host (secondary rises to f2/f1
      = 0.72 at 2.13 um)'
  - src: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/pc-cid42-dual-agn.webp
    label: 'Channel A blind positive control CID-42 (program 1049, z = 0.359): resolved into two 0.494 arcsec cores
      in F062 (f2/f1 = 0.575, dchi2 = 101.2) with 0.315 arcsec F158 AGN-to-host offset'
  - src: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/pc-1043-42467-outburst.webp
    label: 'Channel B blind positive control 1043_42467 (program 1043, F158 quiescent | outburst | difference):
      0.489 mag (34.2 sigma) flare recovered blind at difference S/N = 413.0'
  cutout_label: Roman WFI L2 calibrated 0.055 arcsec/px cutouts (asinh stretch); blue '+' marks Core 1, green 'x'
    marks Core 2, yellow circle marks core-masked outer host centroid
  fov_arcsec: 2.25
  scale_label: 2.25 arcsec (multi-band panels) and 3.58 arcsec (full stamps) at 0.055 arcsec/px
  figure: findings/assets/roman-subarcsec-dual-nucleus-agn-candidates/diagnostics-tie-injections.webp
  figure_caption: (A) Roman-to-Gaia DR4 leave-one-out 2D astrometric tie scatter across 2,372 detector-exposures
    (median 6.9 mas); (B) Channel A1 dual-nucleus and A2 offset-SMBH synthetic pixel-injection recovery; (C) Channel
    B nuclear outburst recovery vs amplitude.
coords:
  ra_deg: 244.566648
  dec_deg: 55.362999
  epoch_mjd: 61341.75
identifiers:
- Roman J161816.00+552146.8
- PGC 2499392
- FIRST J161815.9+552146
- ILTJ161815.99+552146.9
- Roman J100047.67+020406.7
- 2MASX J10004765+0204067
- Roman J034342.04-470308.5
- RACS-MID1 J034342.0-470309
summary_rows:
- label: Active SMBHs & exposures
  value: 20,489 covered AGN parents across 4,956 WFI exposures
  dim: 17,302 in 28 extragalactic Channel A fields (14,114 L4-detected; 9,717 L2-decomposed across 5,193 frames)
    + 96,338 multi-epoch Channel B nuclei
- label: Gaia DR4 astrometric tie
  value: 6.9 mas median leave-one-out 2D scatter
  dim: IQR 5.9-8.0 mas across 2,372 detector-exposures tied to 116,720 PM-propagated (epoch 2026.82) Gaia DR4 stars
- label: Channel A1 dual nuclei
  value: 25 raw -> 3 Grade-A multi-band candidates (0/175 star, 0/33 gal controls)
  dim: 11 single-band P1023 Grade-B hosts; 11 rejected (1 known lens J100201.5+020329, 1 latent, 2 Gaia PM stars,
    2 NGC 1433 field, 5 <0.21" single bulges); 50% injection recovery at 0.29"
- label: Channel A2 offset SMBHs
  value: 0 surviving wandering/recoiling SMBH candidates
  dim: 4/529 real pass raw >5 sigma cut vs 6/34 matched non-AGN galaxy controls; all 4 real passers refuted on L2
    cutouts as 1.15-2.79" neighbor galaxy/star pulls
- label: Channel B 31-85 d outbursts
  value: 0 novel SMBH flares across 96,338 nuclei (97-100% recovery at >=0.26 mag)
  dim: Programs 1028 (84.6 d), 1043 (77.2 d), 1013+1016 (30.8 d), and L2-only PFAC 1031+1035+1036+1037+1084 (84.0
    d, 92 active SMBHs)
- label: Blind positive controls
  value: CID-42 (0.494" F062) and 1043_42467 (0.489 mag, 34.2 sigma) recovered
  dim: CID-42 also shows repeatable 0.315 +- 0.005" F158 AGN-to-host offset; 1043_42467 L2 difference S/N = 413.0
viewer_data:
  export_pill: Three 0.72-1.08 arcsec dual-nucleus AGN candidates + sub-arcsecond offset & 85-day outburst limits
  plot:
    mode: scatter
    x_label: Injected secondary-nucleus separation or AGN-host offset (arcsec)
    y_label: Frozen-cut recovery efficiency on real Roman hosts
    x_log: true
    y_ref: 0.5
    highlight_x:
    - 0.29
    - 0.718
    series:
    - label: Channel A1 dual nucleus (f2/f1 = 0.30-0.85)
      color: '#2563eb'
      style: line+points
      points:
      - - 0.08
        - 0.0
        - 0.0556
      - - 0.12
        - 0.1111
        - 0.0741
      - - 0.17
        - 0.3889
        - 0.1149
      - - 0.24
        - 0.1667
        - 0.0878
      - - 0.35
        - 0.7222
        - 0.1056
      - - 0.5
        - 0.9444
        - 0.0556
      - - 0.75
        - 0.7778
        - 0.098
      - - 1.1
        - 0.9444
        - 0.0556
    - label: Channel A1 dual nucleus (f2/f1 = 0.10-0.30)
      color: '#f97316'
      style: line+points
      points:
      - - 0.08
        - 0.0
        - 0.0556
      - - 0.12
        - 0.0
        - 0.0556
      - - 0.17
        - 0.0
        - 0.0556
      - - 0.24
        - 0.0556
        - 0.0556
      - - 0.35
        - 0.4444
        - 0.1171
      - - 0.5
        - 0.6111
        - 0.1149
      - - 0.75
        - 0.8333
        - 0.0878
      - - 1.1
        - 0.8889
        - 0.0741
    - label: Channel A2 astrometric offset AGN (>5 sigma)
      color: '#059669'
      style: line+points
      points:
      - - 0.06
        - 0.0
        - 0.0556
      - - 0.1
        - 0.0
        - 0.0556
      - - 0.14
        - 0.0
        - 0.0556
      - - 0.2
        - 0.0
        - 0.0556
      - - 0.3
        - 0.0
        - 0.0556
      - - 0.5
        - 0.1111
        - 0.0741
      - - 0.8
        - 0.1667
        - 0.0878
      - - 1.2
        - 0.6667
        - 0.1111
reproduce:
  command: bash findings/code/roman-subarcsec-dual-nucleus-agn-candidates/run_all.sh
  files:
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/run_all.sh
    label: Load-gated single-threaded end-to-end reproduction runner
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/RULES.md
    label: Dated pre-registered selection rules and aggregate-diagnostic amendments A1-A2
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/roman_pixlib.py
    label: HTTP byte-range L2 ASDF reader, Gaia DR4 local affine tie, CRDS ePSF, and 2D Sersic/PSF decomposer
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/webp_plots.py
    label: WebP (<145 KB) multi-band stamp and diagnostic figure renderer
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/01_build_agn_catalogs.py
    label: Exposure inventory, canary verification, and 20,489-parent multi-wavelength AGN catalog builder
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/02_channel_a_search.py
    label: Channel A dual-nucleus (A1) and offset-SMBH (A2) search with single-star and matched-galaxy controls
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/02b_patch_a2_host_err.py
    label: Amendment A2 centrosymmetric outer-host uncertainty re-evaluation
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/03_channel_b_search.py
    label: Channel B long-baseline nuclear outburst search (1028, 1043, 1013+1016, and L2-only PFAC 1031-1037)
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/04_injections_and_vetting.py
    label: Synthetic pixel/light-curve injections, predecessor persistence check, and 58-source cross-validation
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/04b_forensic_vet_channel_a.py
    label: Uncut Gaia DR4, DESI/NSC/SIMBAD, all-exposure latent check, and visual stamp audit
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/05_make_figures_and_skydex.py
    label: Multi-band SED extractor, WebP figure renderer, and Skydex package builder
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/fields_summary.csv
    label: Summary of 32 sky fields (4,956 in-focus WFI exposures across 17 programs)
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/channel_a_cutflow.csv
    label: Channel A1 and A2 frozen cut-flow table (real AGN vs Gaia single-star and non-AGN galaxy controls)
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/channel_a_all29_vetted.csv
    label: Complete measurements and forensic classifications of all 25 raw A1 and 4 raw A2 survivors
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/primary_candidates_multiband_sed.csv
    label: Multi-band Roman WFI (F062-F213) dual-core decompositions for the 3 primary Grade-A candidates
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/channel_b_cutflow.csv
    label: Channel B1-B4 frozen cut-flow table (real vs two epoch-scrambled controls across 96,338 nuclei)
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/channel_b_b6_pixel_audit.csv
    label: Forensic pixel-difference audit of all Channel B6 passers and PFAC 84-day L2 forced-photometry rows
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/injections_all_channels.csv
    label: Synthetic pixel and flare injection recovery efficiencies across Channels A1, A2, and B
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/latent_check_summary.csv
    label: Release-wide predecessor-exposure persistence audit summary
  - path: findings/code/roman-subarcsec-dual-nucleus-agn-candidates/crossval_58sources_summary.csv
    label: 58-archive, SCiMMA Hopskotch, ANTARES, TNS mirror, and Skydex cross-validation matrix
  repo: null
  data_inputs: Public Roman WFI L2 calibrated images (_cal.asdf via HTTP byte-range requests) and L4 source catalogues
    (_cat.parquet) from https://stpubdata.s3.amazonaws.com/roman/public/ (2026-12-09 commissioning release); STScI
    CRDS ePSF reference models; ESA Gaia DR4 TAP, ASTRON LOFAR LoTSS DR2 TAP, CSIRO CASDA RACS TAP, NOIRLab Data
    Lab DESI DR1 & NSC DR2 TAP, SDSS DR18 SkyServer, CDS/Harvard VizieR, NASA IRSA, SIMBAD, NED, ANTARES, Fink TNS
    mirror, SCiMMA Hopskotch streams, and live Skydex index.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1009, 1013, 1016,
    1023, 1028, 1031, 1035, 1036, 1037, 1042, 1043, 1049, 1052, 1061, 1062, 1084, 1089, and 1093 (Roman Science
    Operations Center at STScI / MAST public bucket). Multi-wavelength parent and cross-validation archives: ESA
    Gaia DR4, LOFAR LoTSS DR2, VLASS, VLA FIRST, VLA-COSMOS 3 GHz, ASKAP RACS, SUMSS, Chandra CSC 2.1, XMM-Newton
    4XMM, eROSITA eRASS1, SDSS DR18, DESI DR1, Milliquas v8, WISE/AllWISE, Spitzer SEIP, SIMBAD, and NED.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data (18 extragalactic and time-domain programs)
  release: First public commissioning release (stpubdata bucket listing of 2026-12-09)
  usage_rules: Public non-proprietary Roman WFI commissioning products and public astronomical TAP/REST archives.
known_check:
  date: '2026-12-13'
  sources:
  - 'Skydex live index (skydex_agy.py, 15 arcsec cone on all 29 Channel A raw survivors + Channel B passers): 0
    matches for AGN_16116 and AGN_02607; AGN_09795 lies 5.62 arcsec from a non-AGN control table row of roman-commissioning-close-quasar-pair-search-null;
    AGN_10185 matches graded_1049.csv at 0.02 arcsec and is excluded as known lens SDSS J100201.50+020329.4 (Jaelani
    et al.); 1043_42467 matches roman-wfi-blazar-1043-hendrik at 0.02 arcsec (blind positive control)'
  - 58-source multi-wavelength cross-validation (crossval_registry.py + SCiMMA Hopskotch 26 live streams + ANTARES
    + Fink TNS mirror + SIMBAD + NED + Gaia DR4 + DESI DR1 + SDSS DR18 + LoTSS DR2 + VLASS/FIRST/RACS + Chandra/XMM/eRASS1
    + AllWISE/Spitzer)
  - VizieR literature dual/offset AGN and HST observation catalogues (Stemo et al. 2020 J/ApJ/899/154, Comerford
    et al. 2013/2015, Shen/Liu et al. 2011, Smith et al. 2010, Fu et al. 2012, B/hst/obscore) and arXiv/web coordinate
    searches
  - 'NOT CHECKED: unpublished JWST COSMOS-Web dual/offset AGN candidate tables (Li et al. 2024, arXiv:2405.14980,
    not publicly released as a machine-readable catalogue) for COSMOS source AGN_09795; spatially resolved slit/IFU
    spectroscopy of the individual sub-arcsecond cores'
  result: None of the three Grade-A candidates (Roman J161816.00+552146.8 / PGC 2499392, Roman J100047.67+020406.7
    / 2MASX J10004765+0204067, Roman J034342.04-470308.5 / RACS-MID1 J034342.0-470309) has any prior dual-nucleus,
    dual-AGN, merger, or gravitational-lens report in Skydex, SIMBAD, NED, VizieR dual-AGN tables, or literature
    searches; PGC 2499392 and RACS-MID1 J034342.0-470309 have no prior HST observations.
reported_to: not yet
---

## Overview & Search Design

We conducted a pre-registered two-channel investigation of sub-arcsecond active supermassive black hole (SMBH) structure and multi-epoch nuclear variability across **4,956** in-focus Wide Field Instrument (WFI) exposures from **18** public Roman commissioning programs (`RULES.md`, frozen at `2026-12-12T12:18:00Z` prior to unblinding, with aggregate-diagnostic Amendments A1 and A2 logged prior to inspecting candidate coordinates or cutouts):

1. **Channel A — Sub-Arcsecond Dual Galactic Nuclei ($0.11''\text{--}1.20''$) and Astrometrically Offset Active SMBHs ($0.12''\text{--}1.50''$)**:
   - **Parent compilation**: **20,489** unique WFI-covered active SMBH parents compiled across 32 sky fields (`BF01..BF32`) from **Gaia DR4** (`qso_candidates`, `vari_agn`, `gaia_crf4`: 5,565 sources), **Radio AGN** (LOFAR LoTSS DR2 144 MHz, CIRADA VLASS 3 GHz, VLA FIRST 1.4 GHz, ASKAP RACS-low 888 MHz & RACS-mid 1.37 GHz: 7,937 sources), **X-ray AGN** (Chandra CSC 2.1, XMM-Newton 4XMM, eROSITA eRASS1: 6,012 sources), **spectroscopic QSOs** (DESI DR1, SDSS DR18, Milliquas v8, Quaia, Roma-BZCAT v5: 1,791 sources), and **WISE R90** mid-IR AGN (2,447 sources). Unlike `roman-commissioning-close-quasar-pair-search-null` (which required *both* components to be unobscured blue point-source quasars within $0.5$ mag in colour and rejected galaxy-dominated hosts), this search explicitly decomposes compact nuclei embedded inside **resolved host galaxies** (`0.055"/px` L2 `_cal.asdf` pixels + 4x-oversampled STScI CRDS ePSF + 2D elliptical Sérsic host).
   - **Local Gaia DR4 astrometric registration**: Across **2,372** high-latitude WFI detector-exposures ($N_{\rm tie} \ge 6$ unsaturated Gaia DR4 stars proper-motion propagated to epoch `2026.82` from 116,720 covered reference stars), 6-parameter local affine registration achieves a median leave-one-out 2D scatter of **6.9 mas** (interquartile range **5.9–8.0 mas**).
2. **Channel B — Long-Baseline Multi-Epoch Nuclear Outbursts ($30.8\text{--}84.6\text{ d}$)**:
   - Differential $r = 0.38''$ (`aper04` / 7.0 px) nuclear photometry across **96,338** eligible galaxy nuclei and active SMBHs (from 1,113,271 consolidated sky sources) in four multi-epoch data sets not covered by `roman-commissioning-tde-search-null`: **B1** (`P1028+1042` F129/F146, up to 84.6 d, 48,114 eligible), **B2** (`P1043` 8 filters, 77.2 d, 43,229 eligible, with `1043_42467` held as a blind positive control), **B3** (`P1013+1016` F158, 30.8 d, 4,903 eligible), and **B4** (`P1031+1035+1036+1037+1084` PFAC F158, 84.0 d via byte-range L2 forced photometry on 294 in-focus `IM_135_8` WFSC exposures lacking public L3/L4 products, covering 92 active SMBHs).

---

## Real vs Control Cut-Flows & Synthetic Injection Sensitivity

### Channel A Cut-Flow (`channel_a_cutflow.csv`)

| Sub-channel & Sample | $N_{\rm L2\,meas}$ | A0 / A2.1 Eligible Host | Step 1 (Sep / Offset) | Step 2 ($\Delta\chi^2 \ge 80$ / $S_{\rm off} \ge 5$) | Step 3 (Multi-Exp / Sym) | Step 4 (Raw Pass) | After Pixel + 58-Archive Vetting |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A1 Dual Nucleus — Real AGN** | 9,717 | 3,841 | 96 | 66 | 30 | **25** | **3 Grade-A** (+11 single-band Grade-B) |
| **A1 — Gaia DR4 Single-Star Control** | 240 | 175 | 2 | 2 | 2 | **0** | **0** |
| **A1 — Matched Non-AGN Galaxy Control** | 300 | 33 | 0 | 0 | 0 | **0** | **0** |
| **A2 Offset SMBH — Real AGN** | 9,717 | 529 | 63 | 5 | 5 | **4** | **0** (all 4 neighbor pulls) |
| **A2 — Gaia DR4 Single-Star Control** | 240 | 176 | 7 | 7 | 7 | **7** | L4 blend mismatch tails |
| **A2 — Matched Non-AGN Galaxy Control** | 300 | 34 | 15 | 6 | 6 | **6** | **0** excess in real AGN |

- **Synthetic pixel injections (`injections_all_channels.csv`)**: Injecting CRDS ePSF secondary nuclei into clean resolved Roman NIR galaxy stamps yields frozen-cut A1 recovery of **38.9%** at $0.17''$, **72.2%** at $0.35''$, and **94.4%** at $0.50''\text{--}1.10''$ for flux ratios $0.30\text{--}0.85$ (50% recovery at **$0.29''$**), and **61.1%–88.9%** at $0.50''\text{--}1.10''$ for flux ratios $0.10\text{--}0.30$ (50% recovery at **$0.39''$**). Channel A2 $>5\sigma$ core-masked ($r > 0.35''$) outer-host offset recovery reaches **66.7%** at $1.20''$.
- **Blind positive control CID-42 (`AGN_10949`, RA `150.17980`, Dec `+2.11038`, $z = 0.359$)**: Resolved in `P1049` `F062` into two cores separated by **$0.494''$** ($f_2/f_1 = 0.575$, $\text{S/N}_2 = 9.96$, $\Delta\chi^2 = 101.2$), while in `F158` the single Sérsic host centers on the NW stellar bulge and yields a repeatable AGN-to-host offset of **$0.315'' \pm 0.005''$** across all three visits (`0.3073"`, `0.3160"`, `0.3151"`, $3.7\sigma$ individual, consistent with JWST findings by Li et al. 2023 that only the SE nucleus is an unobscured point-source AGN).

### Channel B Cut-Flow (`channel_b_cutflow.csv`)

| Data Set (Baseline) | Sample | $N_{\rm consol}$ | B1 Eligible | B2 ($|\Delta m| \ge 0.25$) | B3 ($\ge 6\sigma$) | B4 (Multi-Exp/Filt) | B6 (L2 Diff Pass) | Novel Physical Flares |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **B1: P1028+1042 F129/F146** (84.6 d) | Real / Scrambled avg | 855,126 | 48,114 / 53,041 | 4,253 / 4,017 | 3,695 / 2,877 | 9 / 12.0 | 2 / 0 | **0** (both 600s/60s ZP step) |
| **B2: P1043 8-band** (77.2 d) | Real / Scrambled avg | 220,961 | 43,229 / 43,302 | 26,711 / 26,557 | 4,972 / 14,006 | 184 / 701.5 | 2 / 0 | **0 novel** (+1 blind control `1043_42467`) |
| **B3: P1013+1016 F158** (30.8 d) | Real / Gaussian noise | 37,007 | 4,903 / 4,903 | 234 / 61.0 | 79 / 0.0 | 79 / 0.0 | 0 / 0 | **0** (all single-exp bad pixels) |
| **B4: PFAC 1031-1037+1084 L2** (84.0 d) | Real / Scrambled avg | 177 | 92 / 92 | 5 / 5.0 | 5 / 5.0 | 4 / 4.0 | 0 / 0 | **0** (3 bad pixel, 1 saturated) |

- **Synthetic flare injections**: Frozen-cut recovery reaches **97.0%–98.5%** at $\Delta m = 0.26$ mag (**100%** at $\ge 0.32$ mag) for nuclear $\text{AB} = 18.5\text{--}22.0$, and **58.5% / 88.5% / 100%** at $\Delta m = 0.26 / 0.32 / 0.70$ mag for $\text{AB} = 22.0\text{--}23.5$.
- **Blind positive control `1043_42467` (`sid 310633`, `AGN_20461`, RA `294.798146`, Dec `+46.380844`)**: Recovered blind in `P1043` (`VLASS + WISE R90` blazar, $\Delta m_{\rm F158} = 0.489$ mag at **$34.16\sigma$**, simultaneous $\Delta m_{\rm F087} = 0.70$ mag, direct L2 difference-image $\text{S/N} = 413.04$). The remaining three B6 pixel-passers (`sid 153163` in P1043; `sid 844342, 870505` in P1028/1042) are forensically refuted as a rotating diffraction-spike knot $20.81''$ due South of a $G=12.20$ star (`FAIL_LATENT`) and a $0.32\text{--}0.34$ mag reference-star core-saturation zero-point step between 600 s `P1028` and 60 s `P1042` exposures (`channel_b_b6_pixel_audit.csv`).

---

## The Three Primary Sub-Arcsecond Dual-Nucleus AGN Candidates

Every one of the 25 raw A1 survivors and 4 raw A2 survivors was audited across all 58 registered public archives (`crossval_58sources_summary.csv`), uncut Gaia DR4 astrometry, release-wide predecessor-exposure persistence (`latent_check_summary.csv`), and multi-band L2 visual stamp inspection (`channel_a_all29_vetted.csv`). Removing 1 known gravitational lens (`SDSS J100201.50+020329.4`, Jaelani et al.), 1 persistence failure (`AGN_13848`), 2 uncut Gaia DR4 proper-motion foreground star superpositions (`AGN_04515`, `AGN_13696`), 2 crowded NGC 1433 outer-disk stellar blends (`AGN_00275`, `AGN_00453`), 5 sub-$0.21''$ monotonic single-bulge splits (`saddle_ratio > 1.0`), and setting aside 11 single-filter un-dithered `P1023` `F146` double-core hosts as **Grade-B** supplemental candidates leaves **three multi-filter, detector-dithered Grade-A sub-arcsecond dual-nucleus active galaxy candidates**:

1. **Roman J161816.00+552146.8 (`AGN_16116` / `PGC 2499392` / `SDSS J161816.02+552146.3`, Program 1009, $z_{\rm spec} = 0.18558$)**:
   - **Coordinates**: Core 1 (NW) RA `244.566648`, Dec `+55.362999`; Core 2 (SE) RA `244.566790`, Dec `+55.362817` (Gaia DR4 tie RMS `4.8 mas`).
   - **Sub-arcsecond geometry & multi-band SED**: $\Delta\theta = 0.7175'' \pm 0.011''$ (**$2.23\text{ kpc}$** projected separation at $z = 0.18558$), $\text{PA} = 156.2^\circ$, total $F158 = 16.881$ AB mag, resolved across dithered `wfi10` exposures (`16.7 px` shift, all 6 predecessor-exposure pairs `PASS_CLEAN` with zero sources within 25 px) in `F087` ($\Delta\theta = 0.720''$, $\text{AB}_1 = 20.30$, $\text{AB}_2 = 21.14$, $f_2/f_1 = 0.465$, $\Delta\chi^2 = 154.1$), `F146` ($\Delta\theta = 0.739''$, $\text{AB}_1 = 19.88$, $\text{AB}_2 = 20.25$, $f_2/f_1 = 0.714$, $\Delta\chi^2 = 575.4$), and `F158` ($\Delta\theta = 0.718''$, $\text{AB}_1 = 19.69$, $\text{AB}_2 = 19.98$, $f_2/f_1 = 0.768$, $\Delta\chi^2 = 279.1$).
   - **Multi-wavelength active SMBH evidence**: SDSS DR18 spectroscopy (`objID 1237665356165677189`, fiber spanning both cores) confirms a **broad-line AGN** (`GALAXY / AGN BROADLINE`, $z = 0.18558$); VLA FIRST 1.4 GHz (`FIRST J161815.9+552146`, $2.13\text{ mJy}$) and LOFAR LoTSS DR2 144 MHz (`ILTJ161815.99+552146.9`, $5.31\text{ mJy}$, astrometric uncertainty $0.038''$, centered $0.15''$ from Core 1) confirm radio-loud nuclear activity; **both nuclei are independently catalogued in Gaia DR4** without stellar parallax or proper motion (`Gaia DR4 1429444525760518016` at $0.09''$ from Core 1, $G = 20.89$, `galaxy_candidates`; `Gaia DR4 1429444525759327104` at $0.05''$ from Core 2, $G = 21.50$, `qso_candidates` + `gaia_crf4`). No prior HST imaging (`B/hst/obscore`) or dual-AGN classification exists.

2. **Roman J100047.67+020406.7 (`AGN_09795` / `2MASX J10004765+0204067` / `SDSS J100047.65+020406.6`, Program 1049 COSMOS, $z_{\rm spec} = 0.18532$)**:
   - **Coordinates**: Core 1 (ENE) RA `150.198624`, Dec `+2.068528`; Core 2 (WSW) RA `150.198338`, Dec `+2.068440` (Gaia DR4 tie RMS `5.9–7.4 mas`).
   - **Sub-arcsecond geometry**: $\Delta\theta = 1.0763'' \pm 0.008''$ (**$3.34\text{ kpc}$** projected separation at $z = 0.18532$), $\text{PA} = 252.9^\circ$, total $F158 = 16.580$ AB mag, $f_2/f_1 = 0.682\text{--}0.814$ ($\text{AB}_1 = 19.56$, $\text{AB}_2 = 19.78$, $\Delta\chi^2 = 389.7\text{--}436.8$, inter-nuclear saddle ratio $0.412$), confirmed in `F062` and `F158` across a **2,286.5 px** detector dither (`12/12` predecessor-exposure pairs `PASS_CLEAN`).
   - **Multi-wavelength active SMBH evidence**: SDSS DR18 **broad-line AGN** (`spec_z = 0.18532`, `GALAXY BROADLINE`, Véron-Cetty & Véron AGN), `Gaia DR4 3836069011293615872` (`gaia_crf4` / `galaxy_candidates` at $0.02''$ from Core 1), and a resolved **VLA-COSMOS 3 GHz** radio source (`COSMOSVLA3 J100047.62+020406.5`, $70.0 \pm 4.3\,\mu\text{Jy}$, `Res = 1`) plus Spitzer IRAC source (`SSTSL2 J100047.62+020406.5`) located between the two nuclei ($0.70''$ from Core 1, $0.37''$ from Core 2). Listed as a single un-deblended entry (`Seq 502814`) in COSMOS2015, with zero match in Stemo et al. (2020) or Comerford et al. COSMOS dual-AGN tables.

3. **Roman J034342.04-470308.5 (`AGN_02607` / `RACS-MID1 J034342.0-470309`, Program 1089, $z_{\rm phot} = 0.692 \pm 0.116$)**:
   - **Coordinates**: Core 1 (WNW) RA `55.925146`, Dec `-47.052366`; Core 2 (ESE) RA `55.925480`, Dec `-47.052474` (Gaia DR4 tie RMS `4.9–13.8 mas`).
   - **7-band Roman WFI SED & geometry**: $\Delta\theta = 0.908''\text{--}0.970''$ ($\sim 6.5\text{ kpc}$ at $z_{\rm phot} = 0.69$), $\text{PA}$ invariant within $1.1^\circ$ ($293.7^\circ\text{--}294.8^\circ$ from Core 2 to Core 1) across **all seven covering WFI bands** (`F062, F087, F106, F129, F158, F184, F213`) and a **3,048 px** detector shift on `wfi07`, with a deep inter-nuclear saddle ($0.19\text{--}0.39$) inside a common diffuse envelope ($F158 = 18.846$ AB mag). The secondary-to-primary flux ratio rises monotonically with wavelength from $f_2/f_1 = 0.31$ (`F129`) $\rightarrow 0.35$ (`F158`) $\rightarrow 0.43$ (`F184`) $\rightarrow$ **0.72 (`F213`, $2.13\,\mu\text{m}$)**, ruling out an unreddened blue star-forming clump or achromatic lensed images and indicating an obscured or red stellar-bulge companion nucleus.
   - **Multi-wavelength active SMBH evidence**: Hosted by a **$23.6 \pm 1.1\text{ mJy}$** radio-loud AGN detected independently in ASKAP RACS-low (888 MHz), ASKAP RACS-mid (1.37 GHz), and SUMSS (843 MHz, centered $0.61''$ from Core 2 and $0.86''$ from Core 1) plus AllWISE `J034342.05-470308.7` ($0.28''$ between the cores). No prior HST imaging exists.

---

## Caveats & Follow-Up Required

- **Dual-nucleus AGN vs confirmed dual accreting SMBHs**: In all three Grade-A systems, Roman WFI `0.055"/px` multi-band imaging resolves two compact sub-arcsecond ($0.72''\text{--}1.08''$, $2.2\text{--}6.5\text{ kpc}$) nuclei inside a common host envelope powered by an active SMBH (confirmed by broad-line optical spectroscopy and radio/Gaia-CRF4 emission). However, existing single-fiber spectroscopy (`3"` SDSS fiber) and arcsecond-beam radio surveys blend both nuclei; spatially resolved slit/IFU spectroscopy (e.g., JWST NIRSpec IFU, Keck OSIRIS, VLT MUSE-NFM), sub-arcsecond Chandra X-ray imaging, or VLBA/e-MERLIN radio interferometry is required to establish whether *both* nuclei simultaneously accrete (dual AGN) or whether one active SMBH is paired with an inspiralling companion galaxy bulge during a kiloparsec-scale merger.
- **Unpublished COSMOS-Web tables**: While `Roman J100047.67+020406.7` (`AGN_09795`) has zero match in SIMBAD, NED, Skydex, or published VizieR dual-AGN catalogs, it lies within the COSMOS field imaged by HST/ACS and JWST COSMOS-Web, where unpublished visual merger/dual-AGN lists (e.g., Li et al. 2024) could overlap.
- **Single-filter P1023 double-core hosts**: Eleven additional `P1023` `F146` double-core radio/X-ray/WISE AGN hosts (`GRADE_B_SINGLE_FILTER` in `channel_a_all29_vetted.csv`, led by $98.3\text{ mJy}$ radio/MIR AGN `AGN_02134` at $0.856''$ and $755.5\text{ mJy}$ radio AGN `AGN_04181` at $0.443''$) pass all single-band morphological and persistence cuts (`PASS_CLEAN`) but lack a second Roman filter for colour-gradient confirmation.
