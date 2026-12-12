---
id: roman-lmc-pn-colour-search-limits
name: "Roman LMC field 1018: planetary-nebula colour search with program-1006 colours, and its limits"
short_description: "LMC PN colour search via 1006: known-PN recovery 0/12 in frozen box; HII/Be degeneracy, no candidates"
claim: "A catalogue-colour search for planetary-nebula (PN) candidates in the Roman LMC field (program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) finds 125 frozen-box passers from 955,855 parent sources (blue parent 68591), against shifted-box, blue-mirror and colour-shuffled controls (shuffle 2983+/-46; blue mirror 703; shifted +0.30 mag 14, -0.30 mag 14252; locus beyond-IR fraction 2076/68591). Known-PN recovery through the same frozen box (headline): 0/12 full-box (1/12 colour-only, the one colour-passer [RP2006] J052147-694315 at m_F158=17.38 lies below the parent magnitude range) out of 12 in-footprint SIMBAD PN with colours (staged denominators in the attached tables). Contaminant pass rates through the identical box: HII 0/3 colour-only, Be* 0/1, Em* 1/16 colour-only. Pixel verification: 48/125 pass in L2 cutouts (cap 172; all 125 passers checked are within cap). Disposition of all 125 passers: artefact (pixel fail) 77; known emission star (pixel pass) 1; unmatched pixel-pass (not promoted) 47. Program 1018 itself is F146-only, so no colour exists within 1018; Roman WFI has no narrowband filter, so the PN line signatures ([OIII]/H-alpha in F062, HeI/Pa-gamma in F106, Pa-beta in F129) are diluted across broad bands and the same colour signature is produced by HII regions, Be/Em* emission stars, WR stars, compact galaxies and blends. With known-PN full-box recovery at zero and shuffled/mirror controls exceeding the real count, broad-band colours cannot isolate PNe in this field; no new PN candidate is claimed."
claim_type: null-result
status: candidate
kind: lmc-pn-colour-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-pn-colour-search-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-lmc-pn-colour-search-limits/colour_colour.webp
    label: "Attached figure colour_colour.webp"
  - src: findings/assets/roman-lmc-pn-colour-search-limits/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 F158 cutouts for the 12 highest-significance passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-lmc-pn-colour-search-limits/funnel_controls.webp
  figure_caption: "Frozen-box counts: real passers against shifted-box, blue-mirror and shuffled controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: Searched (parent sources)
  value: "955,855"
  dim: "Sources detected in all eight 1006 filters in one pointing inside the 1018 footprint; blue parent 68591"
- label: Frozen-box passers (real / shuffle / mirror)
  value: "125 / 2983+-46 / 703"
  dim: "Very-blue PN proxy box; see attached rules for the dated frozen thresholds"
- label: Known-PN recovery (headline)
  value: "PN full 0/12; colour-only 1/12"
  dim: "SIMBAD PN in footprint with colours; staged denominators in tables. HII colour 0/3, Be* 0/1, Em* 1/16"
- label: Pixel verification
  value: "48/125"
  dim: "L2 cal cutouts in F062/F146/F158/F213 (cap 172); adapted latent check in tables"
- label: Known-object checks
  value: "see tables"
  dim: "SIMBAD cone disposition per passer with +60 arcsec shifted control, Skydex index; failures recorded as not checked"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 (F146 time series) and 1006 (eight-filter LMC mosaic); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release
notes: |
  Attached: dated frozen rules including the step-zero filter audit, control and recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Program 1018 is F146-only (865 exposures, 2026-11-17 and 2026-11-29/30); colours come from program 1006 pointing visit 01001001 idx 047 (2026-11-09), inside the 1018 footprint, because 1018 alone has no colour. This is not a grism search: the program-1028 LMC grism geometry failed its frozen validation on all 18 detectors (PR 759) and no grism result is used here.
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the controls, recovery, pixel verification and tables from the public bucket L4 catalogues (the matched 1006 sample is rebuilt by the muse_lmcbe builder scripts, PR 929)."
  data_inputs: "Program 1006 eight-filter L4 catalogues (pointing visit 01001001 idx 047) restricted to the 1018 footprint, program 1018 F146 for pixel cutouts, SIMBAD Harvard TAP cones (2026-12-12)"
---
# Roman LMC field (1018): planetary-nebula colour search and its limits

## What was searched
A catalogue-colour search for planetary-nebula (PN) candidates in the Roman LMC field (program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) finds 125 frozen-box passers from 955,855 parent sources (blue parent 68591), against shifted-box, blue-mirror and colour-shuffled controls (shuffle 2983+/-46; blue mirror 703; shifted +0.30 mag 14, -0.30 mag 14252; locus beyond-IR fraction 2076/68591). Known-PN recovery through the same frozen box (headline): 0/12 full-box (1/12 colour-only, the one colour-passer [RP2006] J052147-694315 at m_F158=17.38 lies below the parent magnitude range) out of 12 in-footprint SIMBAD PN with colours (staged denominators in the attached tables). Contaminant pass rates through the identical box: HII 0/3 colour-only, Be* 0/1, Em* 1/16 colour-only. Pixel verification: 48/125 pass in L2 cutouts (cap 172; all 125 passers checked are within cap). Disposition of all 125 passers: artefact (pixel fail) 77; known emission star (pixel pass) 1; unmatched pixel-pass (not promoted) 47. Program 1018 itself is F146-only, so no colour exists within 1018; Roman WFI has no narrowband filter, so the PN line signatures ([OIII]/H-alpha in F062, HeI/Pa-gamma in F106, Pa-beta in F129) are diluted across broad bands and the same colour signature is produced by HII regions, Be/Em* emission stars, WR stars, compact galaxies and blends. With known-PN full-box recovery at zero and shuffled/mirror controls exceeding the real count, broad-band colours cannot isolate PNe in this field; no new PN candidate is claimed.

## Step-zero finding (why this is a limits result, stated plainly)
Program 1018 has 865 exposures, all in F146, and no other filter in the L4 catalogues, so 1018 by itself provides no colour at all. The eight-filter program-1006 mosaic covers the same field; the search uses the single 1006 pointing nearest the 1018 centre (visit 01001001, idx 047; 2026-11-09), restricted to sources inside the 1018 footprint (convex hull of the 1018 date-B search stars). Roman WFI has no narrowband filter. PN diagnostic lines fall in broad bands - [OIII], H-beta, H-alpha and [NII] in F062 (480-730 nm), HeI 1083 + Pa-gamma in F106, Pa-beta in F129, Br-gamma in F213 - so a cumulative line equivalent width of 50 nm in F062 changes that band by only 0.198 mag, and the 0.05-mag level needs 11.8 nm in F062, 12.5 nm in F106 and 15.3 nm in F129 (attached step-zero audit). Model colours (hot 30-150 kK central star plus nebular lines, free-free continuum and dust) are very blue in F062-F158 (-1.30..-2.20 unreddened) with F158-F213/F158-F184 reaching the frozen infrared thresholds only when free-free and/or dust is present; a dust-free PN stays at the pure-star infrared colours. The identical broad-colour signature is produced by HII regions, Be/Em* emission stars, WR stars, YSOs, compact galaxies and crowded-field blends/mismatches, so the box is a candidate proxy whose known-PN recovery and contaminant pass rates were measured with the same cuts.

## Frozen selection and controls
Thresholds were frozen in a dated rules file (attached) after the step-zero audit and model colours were recorded, and before any survivor was counted: F062-F158<=-0.90, F087-F158<=-0.55, F106-F158<=-0.40, F129-F158<=-0.15, F158-F213>=-0.45 and F158-F184>=-0.22 (each infrared colour at least 3 sigma above threshold), nearest neighbour at least 1.2 arcsec. Controls with the same cuts: infrared thresholds shifted by +/-0.15 and +/-0.30 mag, a blue (sign-reversed) mirror box, and 20 magnitude-matched shuffles of the F184/F213 fluxes within detector and magnitude bin. The stellar-locus contamination rate is the fraction of the blue parent beyond the infrared thresholds (2076/68591).

## Known-object recovery (headline deliverable)
PN full-box 0/12; colour-only 1/12 ([RP2006] J052147-694315, m_F158=17.38, below the parent range 17.5-23). Staged denominators: SIMBAD PN matched 14, in footprint 13, with colours 12, in parent 5. Contaminants through the identical colour box: HII 0/3, Be* 0/1, Em* 1/16. Several matched PN catalogue positions land on red/bright neighbouring sources in this crowded field (colours in the attached tables), which is part of why a catalogue-colour PN census fails here; the recovery numbers above are reported with those matched-source caveats, not hidden.

## Pixel verification and disposition
Pixel verification in L2 cutouts (F062, F146, F158, F213; frozen cap 172, all passers within cap): 48/125 pass. Disposition of all 125 passers: artefact (pixel fail) 77; known emission star (pixel pass) 1; unmatched pixel-pass (not promoted) 47. Per-source rows, pixel measurements and the +60 arcsec shifted-position control are in the attached tables. The latent (persistence) check is adapted to these products and stated per source in the tables: passers are catalogued in the earliest filter exposure on their detector, so a later-exposure latent origin is excluded for those detections; the full same-detector predecessor test on the preceding mosaic exposure was not run and is recorded as not checked.

## Boundaries
Distinct from the failed program-1028 grism search (geometry validation failed on all 18 detectors; no grism data used here), from the PFAC grism emission-line candidates (PR 726, spectroscopic, different field), and from muse_lmcbe (PR 929: Be-star infrared-excess proxy on the same 1006 colours with looser blue cuts and no PN recovery reported). A passer is a candidate, not a confirmed PN; with broad bands alone and zero full-box known-PN recovery, no new PN candidate is claimed from this field.

## Reproduce
The attached code bundle contains the step-zero filter audit and PN model colours, the SIMBAD control script, the parent-sample builder (reusing the muse_lmcbe matched 1006 sample for pointing 01001001/047), the frozen-box selection with shifted/mirror/shuffle controls, staged PN recovery and contaminant rates, L2 pixel verification, per-passer disposition, figures, entry generator and tables bundle. run_all.sh lists the commands in order; every number in the entry is in the attached tables bundle.
