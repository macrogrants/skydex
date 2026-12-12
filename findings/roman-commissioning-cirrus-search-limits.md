---
id: roman-commissioning-cirrus-search-limits
name: "Roman commissioning deep fields: Galactic cirrus search in smoothed L3 coadds and its limits"
short_description: "Roman cirrus search in EDFS/PFAC smoothed L3 blocks: no filament passes frozen checks; limits stated"
claim: "A blind search for Galactic cirrus was run on smoothed Roman L3 F158 coadds in a contiguous 4x4 sky-cell block in Euclid Deep Field South (program 1062, mean Galactic latitude b=-48.7 deg; searched trimmed area 0.015 deg2) with an identical-pipeline offset field in PFAC (program 1084, b=31.2 deg; 0.015 deg2), 32 cells total. Compact sources were masked with the proven icl/smoothdwarf catalogue mask (sample2 plus bright rows, icl-A4 radii; masking failure is the main false-positive source, per the icl [KLI2012] 490 retraction), a large-scale (~158 arcsec) block-median background was subtracted per cell so filaments are not removed, and normalised Gaussian smoothing at sigma 3/6/12/24 arcsec was applied with per-cell/kernel MAD noise. Rules were frozen on 2026-12-12 before any smoothed map or survivor was inspected. Deduped detections (pooled): S/N>=6 real 354 vs inverted 10, rotated-residual 679, rolled-residual 793; S/N>=7 real 264 vs inverted 10. Per field at S/N>=6: 1062 real 201 vs inverted 5; 1084 real 153 vs inverted 5. Rotated/rolled controls are geometry sanity controls (rigid transforms preserve peak counts except mask coupling) and are not used as nulls; the inverted map is the primary null and 1084 is the astrophysical offset field. Every deduped S/N>=6 survivor (354) was inspected at native resolution (180-arcsec stamps) and classified CIR/GAL/CLU/HALO/ART/UNC with coded diagnostics: {'ART': 343, 'HALO': 11}. Candidate rules additionally required elongation (major axis >=60 arcsec, axis ratio >=1.8, cross-filament decline), wing/density rejection, a neutral second-filter colour (|m2-m1|<=0.75 mag in F062 for 1062 / F184 for 1084 at matched kernel, cirrus being scattered starlight), and catalogue novelty. Synthetic Gaussian-ridge filaments (width sigma 3/8/20 arcsec, length 60/120/240 arcsec, peak mu 25-29 mag/arcsec2, 6 trials per configuration pooled over both fields) injected before background subtraction give the recovery grid in the tables/figure (e.g. w=8 L=120: mu25 1.0, mu27 0.67, mu29 0.5; w=20 L=240: mu27 1.0). Depth (empirical, median cell): sigma=6 arcsec 5-sigma smoothed SB ~49.56 nJy/arcsec2 (mu~27.2 mag/arcsec2, median cell); sigma=12 arcsec 5-sigma smoothed SB ~37.35 nJy/arcsec2 (mu~27.5 mag/arcsec2, median cell); sigma=24 arcsec 5-sigma smoothed SB ~27.37 nJy/arcsec2 (mu~27.8 mag/arcsec2, median cell). No survivor passes all frozen candidate rules C1-C6 jointly. The result is a scoped limit: no cirrus filament at the injected sensitivity above is detected in these two blocks; cirrus below the stated surface-brightness limit, broader than the ~158-arcsec background scale in both dimensions, or outside the searched blocks (including COSMOS 1049, out of scope here) is not excluded. Masking/wing leakage and cluster diffuse light are the dominant false-positive classes, as in the icl work."
claim_type: null-result
status: candidate
kind: cirrus-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-cirrus-search-limits/counts_real_vs_control.webp
    label: "Real vs inverted/rotated/rolled control counts per field"
  - src: findings/assets/roman-commissioning-cirrus-search-limits/recovery_grid.webp
    label: "Filament injection recovery grid (S/N>=5)"
  - src: findings/assets/roman-commissioning-cirrus-search-limits/C015_stamp.webp
    label: "Strongest survivor stamp stamp_C015 (SN6/12/24, residual, native)"
  crosshair: false
  fov_arcsec: 480
  survey: auto
  blink_surveys: []
  scale_label: 480 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched
  value: "32 F158 sky cells (16 per field); trimmed usable area 0.015 deg2 (1062 EDFS, b~-49) + 0.015 deg2 (1084 PFAC, b~31)"
  dim: "1062 visit v01001001005001 cells 057m50x38-41y49-52; 1084 visit v02002001001001 cells 261p72x34-37y64-67; 0.55 arcsec superpixels, >=60 arcsec edge trim"
- label: Real vs control detections (deduped, pooled)
  value: "S/N>=6: real 354, inverted 10, rot180 679, roll 793; S/N>=7: real 264, inverted 10"
  dim: "Per-field rates and per-kernel counts in tables.txt; rot180/roll are geometry sanity controls, inverted is the primary null, 1084 is the offset field"
- label: Survivors pixel-inspected (S/N>=6)
  value: "354 survivors; classes {'ART': 343, 'HALO': 11}; C1 pass 1, C2 pass 22"
  dim: "Native 180-arcsec stamps, coded diagnostics; only CIR+C1+C2+C3+C5(colour)+C6(novelty) could be candidates"
- label: Injection recovery (S/N>=5, 6/config pooled)
  value: "w8 L120 mu25 1.0, mu27 0.67, mu29 0.5; w20 L240 mu27 1.0"
  dim: "Gaussian-ridge filaments before the 158-arcsec background; full grid (rec5/6/7) in tables.txt/figure"
- label: Depth
  value: "sigma=6 arcsec 5-sigma smoothed SB ~49.56 nJy/arcsec2 (mu~27.2 mag/arcsec2, median cell); sigma=12 arcsec 5-sigma smoothed SB ~37.35 nJy/arcsec2 (mu~27.5 mag/arcsec2, median cell); sigma=24 arcsec 5-sigma smoothed SB ~27.37 nJy/arcsec2 (mu~27.8 mag/arcsec2, median cell)"
  dim: "Empirical MAD noise per cell/kernel from the maps themselves"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 (Euclid Deep Field South) and 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones; Skydex index.'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "No cirrus filament passes frozen checks in EDFS/PFAC blocks; surface-brightness limits stated"
  plot:
    mode: line
    x_label: mu_peak (mag/arcsec2, F158)
    y_label: Filament recovery fraction at S/N>=5 (of 6 pooled)
    y_ref: 0.5
    series:
    - label: "w3 L60"
      color: "#257de0"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 1.0, 0.0]
      - [28.0, 0.333, 0.0]
      - [29.0, 0.333, 0.0]
    - label: "w3 L120"
      color: "#f47230"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.833, 0.0]
      - [28.0, 0.833, 0.0]
      - [29.0, 0.833, 0.0]
    - label: "w3 L240"
      color: "#3aa655"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 1.0, 0.0]
      - [28.0, 0.833, 0.0]
      - [29.0, 0.833, 0.0]
    - label: "w8 L60"
      color: "#7d3ac1"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.833, 0.0]
      - [28.0, 0.167, 0.0]
      - [29.0, 0.5, 0.0]
    - label: "w8 L120"
      color: "#d1495b"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.667, 0.0]
      - [28.0, 0.833, 0.0]
      - [29.0, 0.5, 0.0]
    - label: "w8 L240"
      color: "#eda700"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 1.0, 0.0]
      - [28.0, 1.0, 0.0]
      - [29.0, 0.667, 0.0]
    - label: "w20 L60"
      color: "#00798c"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.667, 0.0]
      - [28.0, 0.5, 0.0]
      - [29.0, 0.167, 0.0]
    - label: "w20 L120"
      color: "#30638e"
      points:
      - [25.0, 0.833, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 1.0, 0.0]
      - [28.0, 0.5, 0.0]
      - [29.0, 0.5, 0.0]
    - label: "w20 L240"
      color: "#5bc0eb"
      points:
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 1.0, 0.0]
      - [28.0, 0.833, 0.0]
      - [29.0, 1.0, 0.0]
reproduce:
  command: "sh findings/code/roman-commissioning-cirrus-search-limits/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only; binned superpixel inputs read-only from the smoothdwarfs search outputs on the project machine for F158, fetched for second-filter candidate cells); read-only merged/sample2 catalogues; SIMBAD/NED TAP; Skydex index match.py on the existing index'
---

# Galactic cirrus search in Roman deep fields (smoothed L3 coadds)

## What was searched
Blind blocks, not cluster- or host-centred: program 1062 (EDFS) F158 visit v01001001005001 cells 057m50 x38-41 y49-52 (primary) and program 1084 (PFAC) F158 visit v02002001001001 cells 261p72 x34-37 y64-67 (offset field, identical pipeline). Rules were frozen 2026-12-12 20:32 UTC before any smoothed map or survivor was inspected. COSMOS (1049) is out of scope with the reason stated in the frozen rules (mosaic layout, no pre-binned contiguous block). Boundaries: distinct from muse_smoothdwarfs (compact round dwarfs, sigma<=6 arcsec, 66-arcsec background), muse_icl (cluster-centred radial profiles), and muse_snr (LMC rings); this search targets elongated Galactic filaments at sigma 3-24 arcsec on a ~158-arcsec background.

## Method
Catalogue mask from sample2 plus merged m158<17 rows with icl-A4 radii at native resolution before 10x10 binning to 0.55-arcsec superpixels (unmasked-finite means only; the F158 binned inputs are the read-only smoothdwarfs products built exactly this way). Per-cell large-scale background (32-superpixel blocks, 9x9 median filter, bilinear upsample), normalised Gaussian smoothing at 3/6/12/24 arcsec, MAD noise per cell/kernel, peaks deduped within 15 arcsec. Controls with the identical pipeline: sign-inverted residual (primary null), 180-degree-rotated residual and rolled residual (geometry/mask-registration sanity, expected near-real by construction and not used as nulls), and the PFAC block as offset field. Injections: Gaussian ridges (width 3/8/20 arcsec, length 60/120/240 arcsec, peak mu 25-29 mag/arcsec2) added to binned maps before background subtraction (native masking not re-run, stated limitation), 6 per configuration pooled over both fields.

## Results
Deduped counts pooled (real/inverted/rot180/roll): S/N>=4: 703/33/1131/1267; >=5: 486/17/848/998; >=6: 354/10/679/793; >=7: 264/10/567/670. Every S/N>=6 survivor (354) received a native-resolution 180-arcsec stamp and coded classification {'ART': 343, 'HALO': 11}; the strongest-survivor stamp is attached. Second-filter colour test (frozen): cirrus scattered light is broadly neutral, requiring S/N>=3.5 in F062 (1062) / F184 (1084) at the matched kernel within the kernel radius and |m2-m_F158|<=0.75 mag at the peak; red (old stellar/cluster) or single-filter excesses reject. Per-survivor rows, second-filter results and catalogue checks are in the bundle tables. No survivor passes C1-C6 jointly. No extragalactic diffuse source is claimed from this pipeline at any point.

## Sensitivity and limits
Injection recovery (S/N>=5) and empirical per-kernel depth are in the figures/tables and claim. The 50% recovery surface per (width,length) is the sensitivity statement: filaments fainter than it, wider than both dimensions of the background scale, or outside the two blocks are not excluded. A bounded null is therefore scoped to: EDFS+PFAC blocks above, trimmed area 0.015+0.015 deg2, filament widths sigma<=20 arcsec in the grid, peak surface brightnesses at/above the recovered grid.

## Latent-image test
Not applicable as a point-source test: evidence is L3 multi-exposure coadds of extended (>60 arcsec) structures, no single-date/single-visit source claimed; native stamps were still screened for detector-aligned patterns (ART class).

## Not checked / failed
SIMBAD/NED: no provisional candidate reached the novelty stage; control-cone outcomes are logged in the bundle tables (known_log); failed paths = NOT CHECKED, never a pass.

IRAS/Planck far-infrared cirrus maps were not queried directly (the 300-arcsec SIMBAD region check is the recorded substitute; a candidate without a far-infrared counterpart would remain unconfirmed cirrus in any case). Native-pixel filament injection (masking re-run): NOT DONE (superpixel-level injection, stated limitation). Diffraction spikes are screened, not modelled. COSMOS 1049: not searched (scope above).

## Reproduce
```
sh code/muse_cirrus/gated.sh code/muse_cirrus/01_inventory.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/02_detect.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/03_inject.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/04_pixel.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/05_second.py
.venv/bin/python code/muse_cirrus/06_checks.py
.venv/bin/python code/muse_cirrus/07_figs.py
.venv/bin/python code/muse_cirrus/09_make_entry.py
```
The gated launcher starts each worker only below 1-minute load 27 (nothing at >=32), single-threaded, nice/ionice, 1 worker. Read-only inputs: public bucket L3 coadds by range request (frames deleted after binning/stamping), read-only F158 superpixel inputs from the smoothdwarfs outputs, merged/sample2 catalogues, existing Skydex index (no rebuild), SIMBAD/NED TAP.
