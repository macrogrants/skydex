---
id: roman-program-1054-bulge-extreme-agb-colour-census-limits
name: "Roman program 1054 bulge field: extreme dust-enshrouded AGB very-red colour census and its limits"
short_description: "1054 bulge extreme-AGB red census: no excess in frozen boxes; LPV recovery + saturation limits"
claim: "A catalogue-colour census for extreme dust-enshrouded AGB candidates in the Roman bulge field (program 1054, on-disk subfields only: Oct-12 F106/F129/F158 trio SC, F062/F184 pairs SA, F087/F213 pairs SB) finds no subfield passing the frozen excess rule: SC: loose 259603, parent 93992, real 82876, shifts -0.30/-0.15/+0.15/+0.30 = 92075/87728/78097/73808, blue-mirror 93566, bright-diag rows 50913; SA: loose 10921916, parent 3058294, real 3038787, shifts -0.30/-0.15/+0.15/+0.30 = 3048208/3044673/3028885/3013203, blue-mirror 3058294, bright-diag rows 5466364; SB: loose 18828022, parent 7006804, real 4934266, shifts -0.30/-0.15/+0.15/+0.30 = 5985515/5492328/4344962/3775217, blue-mirror 4678105, bright-diag rows 8974426. Known-LPV positive controls staged through the identical frozen very-red boxes: SC: OGLE_OCVS_LPV pass 0/0 loose-matched (0/63518 in sample), bright-diag loose 0 | SIMBAD_MiSR_C pass 1/34 loose-matched (1/6410 in sample), bright-diag loose 29 | VIVACE_LPV pass 80/654 loose-matched (80/26810 in sample), bright-diag loose 434 | VSX_MSR pass 0/3 loose-matched (0/33381 in sample), bright-diag loose 3; SA: OGLE_OCVS_LPV pass 2/247 loose-matched (2/63518 in sample), bright-diag loose 244 | SIMBAD_MiSR_C pass 31/575 loose-matched (31/6410 in sample), bright-diag loose 488 | VIVACE_LPV pass 395/2093 loose-matched (395/26810 in sample), bright-diag loose 996 | VSX_MSR pass 4/209 loose-matched (4/33381 in sample), bright-diag loose 182; SB: OGLE_OCVS_LPV pass 159/14690 loose-matched (159/63518 in sample), bright-diag loose 14410 | SIMBAD_MiSR_C pass 10/623 loose-matched (10/6410 in sample), bright-diag loose 589 | VIVACE_LPV pass 129/1154 loose-matched (129/26810 in sample), bright-diag loose 640 | VSX_MSR pass 143/12112 loose-matched (143/33381 in sample), bright-diag loose 11877. Pixel verification 20/48 pass (frozen cap 48); latent check combined 29/48 (catalogue part A 48/48; pixel-predecessor part B 29/48, confounded where the predecessor is the same source in a co-pointed filter exposure, Amendment A2 in attached rules). Disposition sample (36053 deduped top-signature passers, Amendment A1; full box_rows in tables): SIMBAD Mi* (catalogue only; pixel not checked, cap 48) 14; artefact (pixel fail) 28; known LPV LPV:VIVACE (catalogue only; pixel not checked, cap 48) 160; known LPV SR:VSX (catalogue only; pixel not checked, cap 48) 33; known LPV SRS:VSX (catalogue only; pixel not checked, cap 48) 20; known LPV lpv:OGLE (catalogue only; pixel not checked, cap 48) 1; known LPV o3lpv:OGLE (catalogue only; pixel not checked, cap 48) 91; unmatched (catalogue only; pixel not checked) 35686; unmatched pixel-pass (not promoted) 20. Bulge extinction shifts ordinary stars into every red box (model grid in tables: a 6000 K star at Av=6-10 reaches F062-F184=+3.0 to +5.3, F087-F213=+1.0 to +2.2), so broad-band redness cannot separate circumstellar dust from interstellar reddening, and the bright (m_ref<17.5) tier where true bulge AGB-tip stars are expected is saturation-suspect and counted diagnostically only. No new extreme-AGB candidate is claimed; the deliverable is the measured census, controls, recovery rates and saturation limits."
claim_type: null-result
status: candidate
kind: bulge-extreme-agb-colour-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/colour_mag.webp
    label: "Attached figure colour_mag.webp"
  - src: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/recovery_staged.webp
    label: "Attached figure recovery_staged.webp"
  - src: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 reference-filter cutouts for top pixel-checked passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/funnel_controls.webp
  figure_caption: "Frozen very-red box counts per subfield: real passers against shifted-box, blue-mirror and shuffle controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Searched (loose / parent rows)
  value: "30,009,541 / 10,159,090"
  dim: "On-disk co-pointed subfields SC Oct-12 trio (7 det pointings), SA F062/F184 (954 pairs), SB F087/F213 (756 pairs); other Oct-12 exposures not on disk and excluded"
- label: Real box rows vs controls
  value: "SC 82876 / SA 3038787 / SB 4934266"
  dim: "Per-subfield real, shifted, blue-mirror and shuffle counts in tables; frozen claim rule in attached dated rules"
- label: Known-LPV recovery (positive control)
  value: "see claim"
  dim: "SIMBAD Mira/SR/C* box sample plus on-disk OGLE-OCVS/VSX/VIVACE LPV tables staged loose->parent->box per subfield, with bright-tier fractions"
- label: Saturation handling
  value: "bright tier diagnostic only"
  dim: "Parent is unsaturated 17.5-25 mag; m_ref<17.5 rows counted diagnostically, no candidate claimed there; pixel saturation flag (>=60000 ADU central 7x7) recorded"
- label: Pixel verification
  value: "20/48"
  dim: "L2 cal cutouts in all subfield filters (cap 48 deduped, round-robin); latent catalogue+pixel predecessor check 29/48"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time-series field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP) and on-disk OGLE/VSX/VIVACE tables."
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release
notes: |
  Attached: dated frozen rules (2026-12-13), step-zero audit of on-disk 1054 completeness, AGB/dust model-colour grid, control and staged-recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts and figures. Distinct from muse_lmcmira (LMC 1018 Mira long trends), muse_lmcrgb (LMC CMD census), muse_carbonstars (deep-field carbon stars), muse_miradeep (PFAC 1084 variability) and muse_bulgepn (bulge PN blue boxes, opposite colour tail, same on-disk subfields).
reproduce:
  command: sh findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/tables_bundle.txt
    label: "Concatenated tables: frozen rules, step-zero audit, control counts, staged known-LPV recovery, disposition and pixel checks"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/run_all.sh
    label: "Gated chain (1 worker, load<27): step-zero, SIMBAD query, build, frozen selection, pixel/latent, disposition, figures, entry, bundle"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/00_stepzero.py
    label: "On-disk inventory and AGB/dust model-colour grid (no box counts)"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/01_simbad.py
    label: "SIMBAD TAP box query for Mira/SR/C* with o Ceti must-return control"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/02_build.py
    label: "Matched loose subfield samples from on-disk 1054 catalogues"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/03_select.py
    label: "Frozen very-red boxes, shifted/blue-mirror/shuffle controls, bright-tier diagnostic, staged known-LPV recovery, dedupe"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/04_pixel.py
    label: "L2 pixel verification (cap 48) with catalogue and pixel-predecessor latent checks and saturation flag"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/05_disposition.py
    label: "Per-passer SIMBAD/LPV disposition, shifted controls, Skydex index check"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/06_figures.py
    label: "Figures: colour-magnitude census, control funnel, staged recovery"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/07_make_entry.py
    label: "This entry generator"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/08_bundle.py
    label: "Tables bundle builder (fails over 480KB)"
  - path: findings/code/roman-program-1054-bulge-extreme-agb-colour-census-limits/RULES.md
    label: "Dated frozen rules (2026-12-13) written before any box count"
  - path: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/colour_mag.webp
    label: "Parent colour-magnitude plane per subfield with frozen threshold and gold known-LPV points"
  - path: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/funnel_controls.webp
    label: "Real vs shifted/blue-mirror/shuffle control counts per subfield"
  - path: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/recovery_staged.webp
    label: "Known-LPV pass counts through identical frozen boxes"
  - path: findings/assets/roman-program-1054-bulge-extreme-agb-colour-census-limits/pixel_montage.webp
    label: "L2 reference-filter cutouts for pixel-checked passers (red cross = catalogue position)"
  data_inputs: "Program 1054 on-disk per-detector catalogues (read-only), SIMBAD Harvard TAP box query 2026-12-13, on-disk OGLE-OCVS/VSX/VIVACE matched tables (read-only), ranged L2 cal cutouts for pixel-checked passers only"
---
# Roman program 1054 bulge field: extreme dust-enshrouded AGB very-red colour census and its limits

## What was searched
A catalogue-colour census for extreme dust-enshrouded AGB candidates in the Roman bulge field (program 1054, on-disk subfields only: Oct-12 F106/F129/F158 trio SC, F062/F184 pairs SA, F087/F213 pairs SB) finds no subfield passing the frozen excess rule: SC: loose 259603, parent 93992, real 82876, shifts -0.30/-0.15/+0.15/+0.30 = 92075/87728/78097/73808, blue-mirror 93566, bright-diag rows 50913; SA: loose 10921916, parent 3058294, real 3038787, shifts -0.30/-0.15/+0.15/+0.30 = 3048208/3044673/3028885/3013203, blue-mirror 3058294, bright-diag rows 5466364; SB: loose 18828022, parent 7006804, real 4934266, shifts -0.30/-0.15/+0.15/+0.30 = 5985515/5492328/4344962/3775217, blue-mirror 4678105, bright-diag rows 8974426. Known-LPV positive controls staged through the identical frozen very-red boxes: SC: OGLE_OCVS_LPV pass 0/0 loose-matched (0/63518 in sample), bright-diag loose 0 | SIMBAD_MiSR_C pass 1/34 loose-matched (1/6410 in sample), bright-diag loose 29 | VIVACE_LPV pass 80/654 loose-matched (80/26810 in sample), bright-diag loose 434 | VSX_MSR pass 0/3 loose-matched (0/33381 in sample), bright-diag loose 3; SA: OGLE_OCVS_LPV pass 2/247 loose-matched (2/63518 in sample), bright-diag loose 244 | SIMBAD_MiSR_C pass 31/575 loose-matched (31/6410 in sample), bright-diag loose 488 | VIVACE_LPV pass 395/2093 loose-matched (395/26810 in sample), bright-diag loose 996 | VSX_MSR pass 4/209 loose-matched (4/33381 in sample), bright-diag loose 182; SB: OGLE_OCVS_LPV pass 159/14690 loose-matched (159/63518 in sample), bright-diag loose 14410 | SIMBAD_MiSR_C pass 10/623 loose-matched (10/6410 in sample), bright-diag loose 589 | VIVACE_LPV pass 129/1154 loose-matched (129/26810 in sample), bright-diag loose 640 | VSX_MSR pass 143/12112 loose-matched (143/33381 in sample), bright-diag loose 11877. Pixel verification 20/48 pass (frozen cap 48); latent check combined 29/48 (catalogue part A 48/48; pixel-predecessor part B 29/48, confounded where the predecessor is the same source in a co-pointed filter exposure, Amendment A2 in attached rules). Disposition sample (36053 deduped top-signature passers, Amendment A1; full box_rows in tables): SIMBAD Mi* (catalogue only; pixel not checked, cap 48) 14; artefact (pixel fail) 28; known LPV LPV:VIVACE (catalogue only; pixel not checked, cap 48) 160; known LPV SR:VSX (catalogue only; pixel not checked, cap 48) 33; known LPV SRS:VSX (catalogue only; pixel not checked, cap 48) 20; known LPV lpv:OGLE (catalogue only; pixel not checked, cap 48) 1; known LPV o3lpv:OGLE (catalogue only; pixel not checked, cap 48) 91; unmatched (catalogue only; pixel not checked) 35686; unmatched pixel-pass (not promoted) 20. Bulge extinction shifts ordinary stars into every red box (model grid in tables: a 6000 K star at Av=6-10 reaches F062-F184=+3.0 to +5.3, F087-F213=+1.0 to +2.2), so broad-band redness cannot separate circumstellar dust from interstellar reddening, and the bright (m_ref<17.5) tier where true bulge AGB-tip stars are expected is saturation-suspect and counted diagnostically only. No new extreme-AGB candidate is claimed; the deliverable is the measured census, controls, recovery rates and saturation limits.

## Step-zero finding (scope, stated plainly)
Only part of program 1054 is on disk. F062/F184 pairs are complete (954 detector pointings, index-poly matched <2 arcsec, same detector), F087/F213 pairs are complete (756 pointings), but the Oct-12 F106/F129/F158 trio exists on disk for only 7 detector pointings per filter; the other 77 exposures per filter were not downloaded (recorded limit). F146 catalogues on disk are scattered and not used as a colour filter. Pooled counts over overlapping mosaic pointings are catalogue-row counts; passers are deduped to distinct positions (<1 arcsec) for pixel verification and disposition. Crowding is extreme (median nearest-neighbour 0.74-1.78 arcsec by filter in the earlier bulge work).

## Extinction and saturation degeneracy (stated before counting)
Model colours (Planck 2200-4000 K star + 500-1200 K dust component + Av grid; attached tables): at Av=0 a 2800 K dust-free star has F062-F184=+2.49 and a 2200 K heavy-dust model +5.00/+3.48/+1.33/+0.68 in the four colours, while a 3400 K dust-free star fails every frozen box. But reddening adds ~0.57 mag per unit Av to F062-F184 and ~0.30 to F087-F213: a dust-free 6000 K star reaches +2.99/+1.00 at Av=6 and +5.27/+2.20 at Av=10. Ordinary reddened stars therefore occupy the extreme-AGB boxes; redness alone cannot prove circumstellar dust, and no source is claimed as an extreme AGB star on colours alone. Saturation: the bulge AGB tip at DM~14.5 is expected brighter than the parent lower bound (17.5 mag) in these exposures, where catalogue fluxes are saturation-suspect (the LMC lesson: both-unsaturated fraction ~0 below F146 17.5). The parent is therefore the unsaturated 17.5-25 mag tier, and the bright tier is counted diagnostically (rows and known-LPV fractions in tables), with no candidate claimed from it.

## Frozen selection and controls
Thresholds frozen in the attached dated rules (2026-12-13) after step-zero/models and before any survivor count: SA F062-F184>=+2.00; SB F087-F213>=+1.00; SC F106-F158>=+0.80 and F129-F158>=+0.35. Parent: S/N>=10 in reference and primary filters (SC F129>=8), sharpness_ref [0.2,1.6], 17.5<=m_ref<=25, nearest neighbour >=0.8 arcsec, 0.3 arcsec matching, no image_flags cut. Controls per subfield: boxes shifted by -0.30/-0.15/+0.15/+0.30 mag, blue mirror about the parent median colour, 20 within-magnitude-bin shuffles (seed 20261213; vacuous exactly for single-colour subfields, stated in code/tables), locus percentiles, and the bright-tier diagnostic. Per-subfield numbers: SC: loose 259603, parent 93992, real 82876, shifts -0.30/-0.15/+0.15/+0.30 = 92075/87728/78097/73808, blue-mirror 93566, bright-diag rows 50913; SA: loose 10921916, parent 3058294, real 3038787, shifts -0.30/-0.15/+0.15/+0.30 = 3048208/3044673/3028885/3013203, blue-mirror 3058294, bright-diag rows 5466364; SB: loose 18828022, parent 7006804, real 4934266, shifts -0.30/-0.15/+0.15/+0.30 = 5985515/5492328/4344962/3775217, blue-mirror 4678105, bright-diag rows 8974426. The frozen claim rule (real >= mean-shift + 3 sigma Poisson and ratio >=1.5, plus pixel/latent/known-object vetoes) is evaluated in the entry generator printed output retained with the bundle; claim_subs=[].

## Known-object recovery (positive control)
Staged through loose->parent->box with identical cuts: SIMBAD Mira/SR/C* in the footprint box (o Ceti must-return control passed 2026-12-13) and the on-disk LPV tables (OGLE-OCVS lpv/o3lpv, VSX M/SR/SRS/SRA/SRB, VIVACE LPV). SC: OGLE_OCVS_LPV pass 0/0 loose-matched (0/63518 in sample), bright-diag loose 0 | SIMBAD_MiSR_C pass 1/34 loose-matched (1/6410 in sample), bright-diag loose 29 | VIVACE_LPV pass 80/654 loose-matched (80/26810 in sample), bright-diag loose 434 | VSX_MSR pass 0/3 loose-matched (0/33381 in sample), bright-diag loose 3; SA: OGLE_OCVS_LPV pass 2/247 loose-matched (2/63518 in sample), bright-diag loose 244 | SIMBAD_MiSR_C pass 31/575 loose-matched (31/6410 in sample), bright-diag loose 488 | VIVACE_LPV pass 395/2093 loose-matched (395/26810 in sample), bright-diag loose 996 | VSX_MSR pass 4/209 loose-matched (4/33381 in sample), bright-diag loose 182; SB: OGLE_OCVS_LPV pass 159/14690 loose-matched (159/63518 in sample), bright-diag loose 14410 | SIMBAD_MiSR_C pass 10/623 loose-matched (10/6410 in sample), bright-diag loose 589 | VIVACE_LPV pass 129/1154 loose-matched (129/26810 in sample), bright-diag loose 640 | VSX_MSR pass 143/12112 loose-matched (143/33381 in sample), bright-diag loose 11877. Medians of loose-matched known-LPV colours/magnitudes and bright-tier fractions are in the attached recovery table. A low unsaturated recovery here is a measured sensitivity statement (saturation + extinction + crowding), not evidence that bulge extreme AGB stars are absent.

## Pixel verification, latent check, disposition
Pixel (frozen cap 48 deduped, round-robin by colour significance; L2 cal cutouts in every subfield filter, peak S/N>=5 in central 7x7 within 3 px, ref-filter saturation flag >=60000 ADU): 20/48 pass. Latent (persistence) check in two reported parts: (a) catalogue predecessor brightest source within 6 px on the same detector, 1.2e-4 of its flux <20% of passer flux; (b) pixel predecessor L2 cutout at the same detector pixel in the preceding exposure (ref-filter sequence), central peak <5 sigma or <20% of passer peak. Combined frozen latent pass 29/48; catalogue part A 48/48, pixel-predecessor part B 29/48 (Amendment A2: part B predecessors in the co-pointed sequences are often the same source in the previous filter, so part B is a diagnostic and part A is the persistence estimate). Disposition of the 36053 deduped top-signature sample (Amendment A1; the full frozen boxes contain 8,311,929 catalogue rows, so a full deduped census is not computed): SIMBAD Mi* (catalogue only; pixel not checked, cap 48) 14; artefact (pixel fail) 28; known LPV LPV:VIVACE (catalogue only; pixel not checked, cap 48) 160; known LPV SR:VSX (catalogue only; pixel not checked, cap 48) 33; known LPV SRS:VSX (catalogue only; pixel not checked, cap 48) 20; known LPV lpv:OGLE (catalogue only; pixel not checked, cap 48) 1; known LPV o3lpv:OGLE (catalogue only; pixel not checked, cap 48) 91; unmatched (catalogue only; pixel not checked) 35686; unmatched pixel-pass (not promoted) 20. Skydex index (match.py, 10 arcsec) on the pixel subset and +60 arcsec shifted controls are in the tables. Unmatched pixel-passers are never promoted on colours alone.

## Boundaries and not checked
Distinct from muse_bulgepn (same subfields, PN blue boxes — this is the opposite red tail with LPV positive controls), muse_lmcmira (LMC trends), muse_lmcrgb (LMC CMD), muse_carbonstars (deep fields) and the 1054 variable-recovery census (time series, not colours). Not checked: 77 Oct-12 exposures/filter not on disk; no F146 colour; per-passer Gaia/DESI/NED beyond SIMBAD box + on-disk LPV tables; predecessor timeline beyond back-1 for the pixel latent part; spectroscopy (none exists in this release for these sources). "Unmatched" means unmatched in the stated samples.

## Reproduce
run_all.sh in the attached code bundle lists every step in order. The reproduce files list names every staged file. Loose matched row dumps are rebuildable by 02_build.py from the on-disk catalogues and are not attached (file limits).
