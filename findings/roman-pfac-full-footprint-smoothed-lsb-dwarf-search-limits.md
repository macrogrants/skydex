---
id: roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits
name: "Roman PFAC full footprint: smoothed low-surface-brightness dwarf search extension and its limits"
short_description: "Full-footprint PFAC smoothed LSB dwarf extension: no new candidate passes frozen checks"
claim: "This is an extension of the wave-6 smoothed low-surface-brightness dwarf search (entry roman-edfs-pfac-smoothed-lsb-dwarf-search-limits, PR 914) from its 4x4 PFAC block to the full usable program-1084 F158 footprint, with the identical frozen masking, background, smoothing and detection statistic. Footprint: one F158 coadd per distinct sky cell (918 cells with a cached catalogue; wave-6 visit v02002001001001 preferred), of which 918 cells (2.526 deg2 usable) were searched in this pipeline including a rerun of the 16 wave-6 block cells; the extension area excluding those blocks is 902 cells (2.478 deg2). Extension deduped detections at S/N>=6: real 50081 against rot180 50081 and sign-inverted 7313; at S/N>=7: real 44714 against 44714 and 6308. Every extension S/N>=6 survivor (49849) was pixel-classified with the wave-6 operational classes (A artefact / H halo-wing / G galaxy / D diffuse dwarf-like / U unclear): {'H': 25303, 'A': 24407, 'G': 68, 'U': 61, 'D': 10}. Provisional diffuse (pre-adjudication D + C1) extension survivors numbered 30; they were adjudicated with the wave-6 Amendment-6 core-dominance test using F106 second-filter coadds, and the six that then passed C1+C5 were finally reclassified out of D under Amendment 3 (native stamps show core/spike/wing domination in every case). The chosen coadds overlap on the sky across visit tessellations: unique covered area is about 1.253 deg2 (per-cell sum 2.4785 deg2 in the extension). Sensitivity is the wave-6 injection grid cited here (exponentials Re 2-16 arcsec, mu_e 24-28, 10 per configuration, superpixel-level disk-max recovery): complete at S/N>=5 for mu_e 24-25 at all Re and mu26 for Re>=4, falling at mu27-28. A small rerun subset on extension cells is tabulated separately (extension subset (5/config, 8 cells): Re8 mu24 1.0, mu26 0.8, mu28 0.6; Re16 mu26 0.8). No NEW extension survivor passes all frozen candidate rules C1-C6 (numerical, size/profile, wing rejection, native class D after Amendment-6 adjudication, F106 second-filter confirmation, catalogue novelty). The result is therefore a scoped limits extension: no new smoothed LSB dwarf passes the frozen checks in the extension area at the cited injected sensitivity. No distance or membership is claimed."
claim_type: null-result
status: candidate
kind: smoothed-lsb-dwarf-search-limits-extension
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits/counts_real_vs_control.webp
    label: "Extension real vs rotated/inverted control counts"
  - src: findings/assets/roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits/recovery_grid.webp
    label: "Wave-6 cited injection recovery grid (S/N>=5)"
  - src: findings/assets/roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits/270p76x70y26__x139_y417_stamp.webp
    label: "Strongest extension survivor stamp (stamp_270p76x70y26__x139_y417)"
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
- Roman WFI program 1084
- extends roman-edfs-pfac-smoothed-lsb-dwarf-search-limits
summary_rows:
- label: Searched (extension)
  value: "902 new F158 sky cells; extension usable area 2.478 deg2 (pooled with rerun wave-6 block: 918 cells, 2.526 deg2)"
  dim: "One F158 coadd per distinct cell (918 cached-catalogue cells; wave-6 visit preferred); finite+usable+edge-trimmed superpixels (0.55 arcsec)"
- label: Real vs control detections, extension (deduped)
  value: "S/N>=6: real 50081, rot180 50081, inverted 7313; S/N>=7: real 44714, rot180 44714, inverted 6308"
  dim: "Counts at S/N>=4,5,6,7,8,10 in tables.txt; pooled counts also tabulated; controls identical pipeline"
- label: Survivors pixel-inspected, extension (S/N>=6)
  value: "49849 survivors; final classes {'H': 25303, 'A': 24407, 'G': 68, 'U': 61, 'D': 10}; provisional D+C1 30"
  dim: "Wave-6 operational classes (Amendment 4) then Amendment-6 core-dominance adjudication with F106; only D+C1+C5+novelty could be candidates"
- label: Injection recovery (wave-6 grid cited, S/N>=5)
  value: "Re2 mu24 1.0, mu26 0.7, mu28 0.0; Re8 mu24 1.0, mu26 1.0, mu28 0.0; Re16 mu26 1.0"
  dim: "Wave-6 superpixel-level grid (10/config, pooled 1062+1084); extension subset in tables.txt if run"
- label: Depth
  value: "per-cell robust residual sigma and per-kernel S/N sigma in tables.txt (cells.csv)"
  dim: "Empirical MAD noise per cell/coadd; depths vary by chosen coadd (see cells.csv visit column)"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones for finalists only; Skydex index via match.py.'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "No new smoothed LSB dwarf candidate in the extension passes all frozen checks; sensitivity per cited wave-6 injection grid"
  plot:
    mode: line
    x_label: mu_e (mag/arcsec2, F158)
    y_label: Wave-6 recovery fraction at S/N>=5 (of 10)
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
  command: "sh findings/code/roman-pfac-full-footprint-smoothed-lsb-dwarf-search-limits/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only, nothing retained beyond binned superpixel maps); read-only merged/sample2 1084 catalogues from the clusters search outputs on the project machine; wave-6 binned maps for the 16 block cells copied read-only; SIMBAD/NED TAP (finalists only); Skydex index match.py on the existing index'
---

# Full-footprint smoothed LSB dwarf search in PFAC (program 1084): extension of wave-6

## What was searched
Extension of the wave-6 entry roman-edfs-pfac-smoothed-lsb-dwarf-search-limits (PR 914), which searched one contiguous 4x4-cell block in PFAC (visit v02002001001001, cells 261p72 x34-37, y64-67) plus one EDFS block. This extension searches program 1084 only: one F158 coadd per distinct sky cell for the 918 distinct F158 cells that also have a cached catalogue (from which the read-only sample2/merged 1084 catalogues were built), choosing the wave-6 visit where available and otherwise the earliest visit containing the cell. Rules were frozen 2026-12-13 before any detection for this search (work RULES.md in the code bundle), disclosing that wave-6 block results had been seen; the 16 wave-6 cells were rerun identically and cross-checked, and extension counts exclude them and any survivor within 10 arcsec of a wave-6 PFAC survivor. Excluded: 22 cached cells with no F158 coadd, repeat coadds of already-chosen cells, all non-F158 filters except F106 second-filter checks, and 1062 entirely. Boundaries are as in wave-6: blind field search (not host-targeted as dwarfgal, not catalogue point-source clumps as satclumps, not catalogue sizes as sizeoutliers, not known-cluster centres as clusters/icl).

## Method (identical to wave-6, quoted in RULES.md)
Sample2-plus-bright catalogue mask with icl A4 radii (m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec), native binning to 0.55 arcsec superpixels over unmasked finite pixels, per-cell block-median background (8x8-superpixel blocks, 15x15 median filter), normalised Gaussian smoothing at sigma 1.5/3/6 arcsec, per-cell/kernel MAD noise, peaks deduped within 10 arcsec, survivor set S/N>=6. Controls: identical pipeline on 180-degree-rotated and sign-inverted maps. Pixel classes are the wave-6 Amendment-4 operational definitions (precedence A>H>G>D>U); provisional diffuse survivors were adjudicated by the wave-6 Amendment-6 core-dominance test (native r<0.55 arcsec excess >=1000 nJy/arcsec2 with both adjacent rings <=5% of it -> G if present in the second filter, else A), here with F106 second-filter coadds and the same C5 rule (S/N>=3.5 within 3 arcsec in any kernel). The chosen coadds come from several visit tessellations that overlap on the sky: per-cell area/count sums (2.4785 deg2 extension) double-count overlapping sky, whose unique covered area is about 1.253 deg2 (tangent-plane raster, approximate) with 24784 sky-unique extension survivors within 10 arcsec of 49849 per-cell survivors (Amendment 2, tabulated). Six extension survivors then passed C1+C5 as class D; under a dated Amendment 3 applying the frozen C4 text to their native stamps (core/spike/wing domination in every case, as wave-6 Amendment 6 did for its provisional survivors), all six were reclassified out of D (2 G, 3 H, 1 A; per-object reasons in the tables), leaving no candidate. Execution differed only in merging bin/detect/pixel per tile (one download per cell) with identical formulas; agreement on the 16 wave-6 cells is tabulated in the bundle (crosscheck).

## Results
Extension deduped counts (real / rot180 / inverted): S/N>=4: 69396/69396/10610; >=5: 57804/57804/8695; >=6: 50081/50081/7313; >=7: 44714/44714/6308; >=8: 40599/40599/5540. Pooled with the rerun wave-6 block cells: S/N>=6 real 50671 / rot180 50671 / inverted 7328. Every extension S/N>=6 survivor (49849) was pixel-classified: final classes {'H': 25303, 'A': 24407, 'G': 68, 'U': 61, 'D': 10} (pooled {'H': 25478, 'A': 25052, 'G': 70, 'U': 61, 'D': 10}). Provisional D+C1 extension survivors: 30; after F106 Amendment-6 adjudication, final candidates passing C1-C6: 0. No survivor passes C1-C6 jointly in the extension.

## Injections and sensitivity
Headline sensitivity is the wave-6 grid, cited rather than rerun in full: exponentials Re=2/4/8/16 arcsec, mu_e=24-28 mag/arcsec2, b/a=0.7, 10 per configuration pooled, superpixel-level disk-max recovery at S/N>=5 complete for mu24-25 at all Re and mu26 for Re>=4, falling at mu27 (Re2 0.2) and mu28 (mostly 0-0.1 except Re16 0.6). Extension subset rerun: extension subset (5/config, 8 cells): Re8 mu24 1.0, mu26 0.8, mu28 0.6; Re16 mu26 0.8. Native-pixel injection with masking re-run remains NOT DONE (stated limitation, as in wave-6).

## Latent-image test
Not applicable: all evidence is L3 multi-exposure coadds and no single-date/single-visit source is claimed (wave-6 rule C8, retained).

## Not checked / failed
SIMBAD/NED cones were run only for provisional finalists (class D after Amendment-6 adjudication + C1 + C5 + extension; six objects) after Abell 3128 controls on both services (348 and 4034 rows); no other survivor received cone queries. Skydex novelty for extension survivors was checked with match.py (existing index, 60 arcsec) and summarised in the tables; the full match dump is rebuilt by the scripts. Diffraction spikes: native spike-ratio diagnostic only. Distances/memberships: not measured. F106 second-filter cells were fetched only for provisional diffuse survivors; cells with no F106 coadd fail C5 (not checked as a pass).
SIMBAD/NED cone results for the six provisional finalists (before Amendment-3 adjudication) are in tables.txt (known_checks), with Abell 3128 controls OK on both services; failures would be recorded there as NOT CHECKED.

## Reproduce
```
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/01_inventory.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/02_tile.py <start> <end>
.venv/bin/python code/muse_smoothpfsc/03_aggregate.py
.venv/bin/python code/muse_smoothpfsc/04_crosscheck_wave6.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/05_secondfilter.py
.venv/bin/python code/muse_smoothpfsc/05b_adjudicate.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/10_unique.py
.venv/bin/python code/muse_smoothpfsc/06_checks.py
.venv/bin/python code/muse_smoothpfsc/11_adjudicate_final.py
.venv/bin/python code/muse_smoothpfsc/07_figs.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/08_inject_subset.py
.venv/bin/python code/muse_smoothpfsc/09_make_entry.py
```
The gated launcher starts the single worker only below 1-minute load 35 (nothing at >=40), nice/ionice, single-threaded libraries. Tile slices partition footprint.csv in order; rerunning a slice skips cells with completed parts. Read-only inputs: public bucket L3 coadds (range-fetched data blocks), project-machine sample2/merged catalogues and cached-catalogue cell list, wave-6 binned maps/counts/injections (read-only copies cited), existing Skydex index (no rebuild), SIMBAD/NED TAP for finalists with controls.
