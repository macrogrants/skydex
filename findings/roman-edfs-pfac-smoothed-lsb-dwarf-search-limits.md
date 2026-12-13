---
id: roman-edfs-pfac-smoothed-lsb-dwarf-search-limits
name: "Roman EDFS and PFAC: smoothed low-surface-brightness dwarf search and its limits"
short_description: "Smoothed-coadd LSB dwarf search in EDFS/PFAC blocks: no candidate passes frozen checks; limits stated"
claim: "A blind search for diffuse low-surface-brightness dwarf galaxies in smoothed Roman L3 coadds was run in contiguous 4x4 sky-cell blocks in Euclid Deep Field South (program 1062, F158) and the PFAC deep field (program 1084, F158), with compact sources masked from quality-selected catalogues, a block-median background subtracted per cell, and normalised Gaussian smoothing at 1.5, 3 and 6 arcsec. Rules were frozen on 2026-12-12 before any detection map was made. The searched (finite, unmasked-usable, edge-trimmed) area is 0.047 deg2 in 1062 and 0.047 deg2 in 1084 over 32 cells. Deduped detections at S/N>=6 number 1252 in the real maps against 1252 (180-degree rotated) and 48 (sign-inverted) controls; at S/N>=7: 925 against 925 and 36. Every S/N>=6 survivor (1252) was inspected at native resolution and classified (operational classes A artefact / H halo-wing / G galaxy / D diffuse dwarf-like / U unclear): {'A': 873, 'H': 359, 'U': 10, 'G': 10}. No survivor passes all frozen candidate rules C1-C6 (numerical, size/profile, wing rejection, native class D, second-filter confirmation, catalogue novelty). Synthetic exponential dwarfs (Re 2-16 arcsec, mean surface brightness 24-28 mag/arcsec2) injected through the same background, smoothing and detection pipeline (10 per configuration) give the stated completeness: recovery at S/N>=5 ranges from complete for large bright systems to zero for mu_e=28 at small Re (grid in the attached tables and figure). The result is therefore a scoped limit: no new smoothed LSB dwarf passes the frozen checks in these blocks at the injected sensitivity stated, and masking/wing leakage in dense deep fields limits diffuse searches exactly as found by the earlier icl work. No distance or membership is claimed for any survivor."
claim_type: null-result
status: candidate
kind: smoothed-lsb-dwarf-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-edfs-pfac-smoothed-lsb-dwarf-search-limits/counts_real_vs_control.webp
    label: "Real vs rotated/inverted control detection counts"
  - src: findings/assets/roman-edfs-pfac-smoothed-lsb-dwarf-search-limits/recovery_grid.webp
    label: "Injection recovery grid (S/N>=5)"
  - src: findings/assets/roman-edfs-pfac-smoothed-lsb-dwarf-search-limits/S043_stamp.webp
    label: "Strongest survivor stamp (stamp_S043)"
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
  value: "32 F158 sky cells (16 per field); usable area 0.047 deg2 (1062) + 0.047 deg2 (1084)"
  dim: "1062 visit v01001001005001 cells 057m50x38-41y49-52; 1084 visit v02002001001001 cells 261p72x34-37y64-67; finite+usable+edge-trimmed superpixel area (0.55 arcsec)"
- label: Real vs control detections (deduped)
  value: "S/N>=6: real 1252, rot180 1252, inverted 48; S/N>=7: real 925, rot180 925, inverted 36"
  dim: "Counts at S/N>=4,5,6,7,8,10 per kernel and deduped in tables.txt; controls identical pipeline on rotated/negated maps"
- label: Survivors pixel-inspected (S/N>=6)
  value: "1252 survivors; classes {'A': 873, 'H': 359, 'U': 10, 'G': 10}; C1 numerical pass 161"
  dim: "Native-resolution stamps classified D/G/H/T/C/A/U operationally (RULES Amendment 4); only D+C1+C5+novelty could be candidates"
- label: Injection recovery (S/N>=5, 10/config)
  value: "Re2 mu24 1.0, mu26 0.7, mu28 0.0; Re8 mu24 1.0, mu26 1.0, mu28 0.0; Re16 mu26 1.0"
  dim: "Exponential n=1 b/a=0.7 injected at superpixel level before background subtraction, same smoothing+detection; grid in tables.txt/figure"
- label: Depth
  value: "per-superpixel robust residual sigma and per-kernel S/N sigma per cell in tables.txt"
  dim: "Empirical (MAD) noise from the coadd maps themselves; no photon-noise-only depth claimed"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 (Euclid Deep Field South) and 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones; Skydex index.'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "No smoothed LSB dwarf candidate passes all frozen checks; sensitivity per injection grid"
  plot:
    mode: line
    x_label: mu_e (mag/arcsec2, F158)
    y_label: Blind recovery fraction at S/N>=5 (of 10)
    y_ref: 0.5
    series:
    - label: "Re 2 arcsec"
      color: "#257de0"
      points:
      - [24.0, 1.0, 0.0]
      - [25.0, 1.0, 0.0]
      - [26.0, 0.7, 0.0]
      - [27.0, 0.2, 0.0]
      - [28.0, 0.0, 0.0]
    - label: "Re 4 arcsec"
      color: "#f47230"
      points:
      - [24.0, 1.0, 0.0]
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.8, 0.0]
      - [28.0, 0.1, 0.0]
    - label: "Re 8 arcsec"
      color: "#3aa655"
      points:
      - [24.0, 1.0, 0.0]
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.8, 0.0]
      - [28.0, 0.0, 0.0]
    - label: "Re 16 arcsec"
      color: "#7d3ac1"
      points:
      - [24.0, 1.0, 0.0]
      - [25.0, 1.0, 0.0]
      - [26.0, 1.0, 0.0]
      - [27.0, 0.7, 0.0]
      - [28.0, 0.6, 0.0]
reproduce:
  command: "sh findings/code/roman-edfs-pfac-smoothed-lsb-dwarf-search-limits/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only, nothing retained beyond binned superpixel maps); read-only merged/sample2 catalogues from the clusters search outputs on the project machine; SIMBAD/NED TAP; Skydex index match.py on the existing index'
---

# Smoothed low-surface-brightness dwarf search in EDFS and PFAC blocks

## What was searched
Blind field blocks (not host-targeted, not cluster-centred): program 1062 (Euclid Deep Field South) visitor v01001001005001 F158 sky cells 057m50 x38-41, y49-52, and program 1084 (PFAC) visit v02002001001001 F158 cells 261p72 x34-37, y64-67 — 16 cells each, 5000x5000 native pixels per cell binned to 0.55 arcsec superpixels. Rules (work RULES.md in the code bundle) were frozen 2026-12-12 20:13 UTC before any smoothed map or detection list; amendments 1-3 (mask radii/catalogue, before any detection) and amendment 4 (operational pixel-class thresholds, before pixel inspection) are recorded in that file. Boundaries: distinct from dwarfgal (host-targeted diffuse+resolved search in 1060/1089/1061/1049), satclumps (catalogue point-source overdensities), sizeoutliers (catalogue r50 extremes), and clusters/icl (known-cluster centres); this entry searches diffuse smoothed light in blind 1062/1084 blocks with compact sources masked.

## Method
Catalogue mask (sample2 quality catalogue plus merged m158<17 rows; icl A4 radii, amended before detection after coverage tests showed larger radii mask 70-94% of superpixels in these dense fields), native binning to superpixels over unmasked finite pixels only, per-cell block-median background (8x8-superpixel blocks, 15x15 median filter), normalised Gaussian smoothing at sigma 1.5/3/6 arcsec, per-cell/kernel MAD noise, peaks deduped within 10 arcsec. Controls: identical pipeline on 180-degree-rotated and sign-inverted maps. Injections: exponentials Re=2/4/8/16 arcsec, mu_e=24-28, b/a=0.7, 10 per configuration, added at superpixel level before background subtraction (native masking not re-run; positions required mean coverage >=0.8 in an Re disk).

## Results
Deduped counts (real / rot180 / inverted): S/N>=4: 2357/2357/120; >=5: 1689/1689/69; >=6: 1252/1252/48; >=7: 925/925/36; >=8: 744/744/27. Every S/N>=6 survivor (1252) was inspected with native-resolution stamps and quantitative native diagnostics: classes {'A': 873, 'H': 359, 'U': 10, 'G': 10}. Provisional diffuse (class D + C1) survivors: 0; second-filter (1062 F062 / 1084 F184) confirmations and SIMBAD/NED/Skydex novelty checks are tabulated in the bundle tables. No survivor passes C1-C6 jointly.

## Injections and sensitivity
Recovery at S/N>=5 (10 trials per cell of the Re x mu_e grid): see figure and tables. The 50% completeness surface from this grid is the sensitivity statement of this null result; mu_e=28 systems are largely missed at all sizes, and Re=2 systems are missed beyond mu_e~25-26 (exact fractions in tables.txt).

## Latent-image test
Not applicable: all evidence is L3 multi-exposure coadds and no single-date/single-visit source is claimed (RULES C8).

## Not checked / failed
SIMBAD/NED: no provisional candidate reached the novelty stage; control cones are logged in the work tables (known_log), paths failed = NOT CHECKED.

Native-pixel injection (masking re-run on injected native light): NOT DONE (superpixel-level injection, stated limitation). Diffraction spikes: screened by the native spike-ratio diagnostic only. Distances/memberships: not measured. Second-filter cells were fetched only for provisional diffuse survivors.

## Reproduce
```
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/01_inventory.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1062 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1084 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/03_detect.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/04_inject.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05_pixel.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/06_secondfilter.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05b_adjudicate.py
.venv/bin/python code/muse_smoothdwarfs/07_checks.py
.venv/bin/python code/muse_smoothdwarfs/08_figs.py
.venv/bin/python code/muse_smoothdwarfs/09_make_entry.py
```
The gated launcher starts each worker only below 1-minute load 27 (nothing at >=32), single-threaded, nice/ionice. Read-only inputs: public bucket L3 coadds (range-fetched data blocks), project-machine sample2/merged catalogues, existing Skydex index (no rebuild), SIMBAD/NED TAP.
