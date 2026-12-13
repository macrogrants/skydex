import os, shutil
EID = "roman-cosmos-kepler-late-ty-pm-search-limits"
D = f"skydex/muse_ydwarfpm/{EID}"
os.makedirs(D, exist_ok=True)
for f in ("kepler_plane.png", "cosmos_plane.png"):
    shutil.copyfile(f"work/muse_ydwarfpm/figs/{f}", f"{D}/{f}")
shutil.copyfile("work/muse_ydwarfpm/results/tables.txt", f"{D}/tables.txt")

entry = """---
id: roman-cosmos-kepler-late-ty-pm-search-limits
name: 'Roman commissioning images: late-T/Y dwarf candidate search in the COSMOS and Kepler proper-motion bulk catalogues, and its limits'
short_description: 'No new late-T/Y candidate in COSMOS/Kepler PM bulks under a frozen box (0 new in both); published overlap stated'
claim: 'A dated frozen colour+proper-motion box for late-T/Y dwarfs was applied to the full COSMOS (program 1049, 3,812-row ACS-to-Roman bulk) and Kepler (program 1087, 8,812-row PS1-to-Roman confirmed bulk) proper-motion catalogues of the paused pm search, reused read-only. Kepler box: mu >= 25 mas/yr, PS1 z-y >= 1.30 (SpeX template locus: L dwarfs 0.82-0.94, T4-T9 1.40-1.85 in the HSC proxy bands), i-F146 >= 2.50 (Roman F146 is the only Roman band in 1087), F146 >= 19.0, valid PS1 i/z/y detections with errors < 0.30 mag. COSMOS Tier A: pm >= 20 mas/yr with S >= 10, Roman F158 >= 21.0 at S/N >= 10, Roman F062-F158 >= 5.50 (ATMO200-1300 K locus median 8.7), F814W-F158 >= 2.80, point-like master row. Result: zero new candidates in either bulk. Kepler: only 2 bulk rows have a valid PS1 z-y >= 1.30 at all; one is in the published 804-object list (and lacks a PS1 i detection), the other (idx 10995045, mu 28.0 mas/yr, F146 20.03, z-y 1.39) fails i-F146 (1.21 < 2.50). The shifted control box (0.70 <= z-y < 1.00) gives 2 rows, 1 published and 1 unpublished ultracool-class row below the published-list floor. COSMOS: no bulk row with a finite master F062-F158 reaches 5.50 (maximum finite colour is below the box; 32 rows lie in the shifted 3.50-5.50 control band before other cuts, 0 after); all 8 pm ultracool-class rows have F062 undetected in the master catalogue (Tier B) and all 8 are already in the published 47-object COSMOS list. The known T5 control CFBDS J100113+022622 likewise is F062-undetected (F814W-F158 = 3.64). No spectral type is claimed for any row; rows are described only by the stated template-consistent colours. Movers in the published pm lists are flagged known and never re-claimed.'
claim_type: null-result
status: candidate
kind: late-ty-dwarf-pm-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-cosmos-kepler-late-ty-pm-search-limits/kepler_plane.png
    label: 'Kepler bulk plane: PS1 z-y versus proper motion for rows with valid PS1 colours. The frozen late-T/Y box corner (z-y >= 1.30, mu >= 25) contains no valid row that also passes i-F146 >= 2.50; open red circles are the published 804-object list.'
  - src: findings/assets/roman-cosmos-kepler-late-ty-pm-search-limits/cosmos_plane.png
    label: 'COSMOS bulk plane: Roman master F062-F158 versus proper motion where F062 is detected. The Tier-A corner (>= 5.50, pm >= 20) is empty; the 8 pm ultracool-class rows (blue crosses, plotted at 5.6) all have F062 undetected and are already published.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049 (COSMOS) and program 1087 (Kepler field), commissioning proper-motion bulk catalogues reused read-only from the pm search in this repository
summary_rows:
- label: Bulk samples searched
  value: 'COSMOS 3,812 rows; Kepler 8,812 confirmed rows'
  dim: 'Read-only reuse of work/pm bulk tables; motions not re-derived; ACS/PS1 first-epoch detection blindness inherited and stated'
- label: New late-T/Y candidates (frozen box)
  value: '0 in COSMOS; 0 in Kepler'
  dim: 'Kepler primary 0/8,812; COSMOS Tier A 0/3,812; COSMOS Tier B (F062 undetected) 2 rows, both already published'
- label: Shifted-box controls
  value: 'Kepler 2 rows (1 published, 1 new control row); COSMOS 0 after full base cuts'
  dim: 'Kepler 0.70 <= z-y < 1.00; COSMOS 3.50 <= F062-F158 < 5.50; PM scrambles (1,000) median 0 in both bulks for the primary colour sets'
- label: Published-list overlap (flagged, not re-claimed)
  value: 'Kepler 177 of 804 published are ultracool-class (620 in bulk); COSMOS 8 of 47 published are UCD-class'
  dim: 'All Tier-B COSMOS rows and the Kepler near-threshold published row match the pm published lists at <=0.02 arcsec in the Skydex index'
- label: Pixel and latent checks
  value: 'Not run: no claimed subset exists'
  dim: 'Both bulks are multi-epoch pm products already vetted by the pm search; no candidate rests on a single Roman visit (see Evidence)'
- label: Gaia tiers
  value: 'No finalists; bulk DR3 columns give G-none for every listed near-pass row'
  dim: 'Gaia DR4 not queried (finalists-only rule; none); recorded as not checked'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 (COSMOS) and 1087 (Kepler field); data processed and served by the Roman Science Operations Center at STScI (MAST). Proper-motion bulk catalogues reused read-only from the pm search in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1087 (proper-motion bulks)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No new late-T/Y dwarf candidate in the COSMOS/Kepler proper-motion bulks under the frozen box; sensitivity limited by PS1 z-y transfer and F062 detection'
  plot:
    mode: scatter
    x_label: "Proper motion (mas/yr)"
    y_label: "Kepler PS1 z-y (mag)"
    x_min: 0
    x_max: 300
    y_min: 0
    y_max: 1.6
    x_ref: 25
    y_ref: 1.3
    legend_pos: top right
    series:
    - label: "Kepler bulk ultracool class (valid colours, schematic medians)"
      color: "#2266cc"
      style: points
      points:
      - [30.9, 0.776]
      - [58.1, 0.947]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the selection, controls, scrambles, dedupe and tables from the read-only pm bulk tables.'
  data_inputs: 'Read-only pm proper-motion bulk tables in this repository (work/pm COSMOS and Kepler products); pre-existing wave-1 synthetic template colours (work/ucd/synth) for the box loci; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file (work/muse_ydwarfpm/RULES.md, 2026-12-13 16:00 UTC) before any bulk row selection. The disclosed pre-freeze stage inspected only the novelty gate (Skydex match.py control cone returns the PFAC T6 at 0.00 arcsec; program 1049/1087 finding lists contain no late-T/Y bulk search; the wave-1 ucd fields table has no 1049 or 1087 field and its preregistered rules explicitly excluded COSMOS), the template loci from the pre-existing work/ucd/synth/template_mags.csv, and bulk file schemas, row counts and pm class definitions. Bulk provenance: COSMOS cosmos_pm_stars.csv (3,812 rows, ACS first epoch to Roman 2026, master F062/F158 joined by rid) and Kepler kepler_confirmed_all.csv (8,812 third-epoch-confirmed rows >= 20 mas/yr, joined by idx to obj.parquet PS1 photometry and to the published 804-object list). The COSMOS wide channel is excluded from the bulk because its pairings were already vetted into the published 47-object list; its known T5 object is the positive control.

Kepler counts: published-list overlap is 804/8,812 bulk rows; the ultracool class is 620 in bulk and 177 in the published list. Among rows with valid PS1 i/z/y (sentinel -999 values excluded), the ultracool-class z-y median is 0.78, 99th percentile 1.14, maximum 1.32. Only two bulk rows reach valid z-y >= 1.30: idx 15904671 (297.90276, +49.95080; mu 60.3 mas/yr, F146 19.47, z-y 1.32; published ultracool; PS1 i missing) and idx 10995045 (284.66614, +45.13035; mu 28.0 mas/yr, F146 20.03, z-y 1.39, i-F146 1.21; not in the 804; pm class halo subdwarf candidate). Neither passes the frozen primary box. The shifted control box (0.70 <= z-y < 1.00, all other cuts identical) gives 2 rows: the published idx 16197581 and one unpublished ultracool-class row idx 1683049 (287.17927, +38.75764; mu 35.7 mas/yr, F146 19.39, z-y 0.74, i-F146 2.52, Gaia DR3 tier G-none in the bulk join). It is a control row below the published-list proper-motion floor, not a candidate. PM-scramble control: permuting mu over the bulk (1,000 permutations, seed 20261213) gives median 0 primary-box counts because the primary colour set itself is empty at valid colours.

COSMOS counts: the base cuts (pm >= 20, S >= 10, master S/N(F158) >= 10, F158 >= 21.0, F814W-F158 >= 2.80, ext <= 0.5) pass 2 rows. Both are Tier B (F062 undetected in the master catalogue, so no measured F062-F158 colour exists): J100114.43+024127.0 (pm 30.4 mas/yr, F158 22.37, F814W-F158 3.25) and J100010.66+020636.9 (pm 42.1 mas/yr, F158 21.40, F814W-F158 4.08). Both are pm UCD-class and already in the published 47-object list (Skydex index matches at 0.01-0.02 arcsec). All 8 pm UCD-class bulk rows have F062 undetected; none reaches Tier A. No bulk row with a finite master F062-F158 reaches 5.50. The shifted band (3.50 <= F062-F158 < 5.50) contains 32 finite-colour rows before the PM/faintness/point-like base cuts and 0 after them. Positive control: CFBDS J100113+022622 (known T5, COSMOS wide channel) has F158 20.75, F814W-F158 3.64 and F062 undetected in the master catalogue — Tier B by the frozen definitions, exactly as all 8 UCD-class rows behave. Gaia DR3 tier for every listed row is G-none from the bulk join columns; see Left out for DR4.

Pixel and latent statement: no claimed subset exists, so no L2 pixel check was run and none is needed for a claim. Both bulks are multi-epoch products (Kepler: PS1 2012 plus Gaia/UHS third epoch plus Roman 2026 on two dates, with the pm search latent test removing 0 objects; COSMOS: HST/ACS first epoch plus Roman 2026 in 3 epochs / 48 exposures, verified channel). No row in the per-object table rests on a single Roman visit set as a new claim; the two Tier-B rows are published pm objects flagged known.

## Measured

Per-object table (near-pass, control and Tier-B rows only; there are no primary passers). Kepler (F146 is the Roman magnitude; PS1 colours from obj.parquet):
- idx 10995045 (284.66614, +45.13035): mu 28.0 mas/yr (-14.9, -23.6), F146 20.03, z-y 1.39, i-F146 1.21, not in the published 804, pm class halo subdwarf candidate, Gaia tier G-none. Fails i-F146 >= 2.50.
- idx 15904671 (297.90276, +49.95080): mu 60.3 mas/yr (-22.8, -55.8), F146 19.47, z-y 1.32, PS1 i missing, published ultracool in the 804, Gaia tier G-none. Fails the i clauses; published, flagged known.
- idx 1683049 (287.17927, +38.75764): mu 35.7 mas/yr (+2.8, +35.6), F146 19.39, z-y 0.74, i-F146 2.52, not in the 804, ultracool class in bulk, Gaia tier G-none. Shifted-control row only (z-y in the L-like shoulder), not a candidate.

COSMOS (F158 is the Roman magnitude; F062 from the master catalogue):
- J100114.43+024127.0 (150.31011, +2.69082): pm 30.4 mas/yr, F158 22.37, F062 undetected, F814W-F158 3.25, published UCD (47-object list, Skydex match 0.02 arcsec), Gaia tier G-none.
- J100010.66+020636.9 (150.04441, +2.11024): pm 42.1 mas/yr, F158 21.40, F062 undetected, F814W-F158 4.08, published UCD (Skydex match 0.01 arcsec), Gaia tier G-none.
- CFBDS J100113+022622 (positive control, wide channel): F158 20.75, F062 undetected, F814W-F158 3.64; published known T5; Skydex matches its published table rows at 0.00 arcsec.

Dedupe was done by bulk keys (Kepler idx against the 804; COSMOS rid/name against the 47) and by Skydex index cones (5 arcsec, 2026-12-13, index commit 732db32) for every row above: the only hits are the published pm entries themselves. The ucd 146-object and PFAC 26-object T-dwarf tables are in the same index; no listed row matches them (fields are disjoint).

## Inferred

The null result is a statement about these two bulks under the frozen box, not about late-T/Y dwarfs in programs 1049/1087 generally. Two transfer limits dominate, both measured above: (1) the Kepler threshold z-y >= 1.30 was transferred from HSC-proxy template medians (T4+ at 1.40-1.85 vs L at <= 0.94), but the PS1 z-y values actually present in the Kepler bulk top out at 1.32 for the ultracool class, so the frozen box is nearly empty by construction in PS1 bandpasses; a PS1-native late-T locus would be a different, post-hoc box and is not adopted here. (2) In COSMOS the master-catalogue F062 colour exists only for F062-detected rows, and every genuinely red row (all 8 UCD-class rows plus the T5 control) is F062-undetected, so Tier A is empty while Tier B is exactly the published UCD set. A forced-F062-photometry search of Tier-B rows could measure lower-limit colours, but every Tier-B row here is already published, so it could not produce a new candidate in this bulk. Proper-motion scrambles (1,000 permutations per bulk) give median 0 for the primary colour sets, consistent with the colour corners being empty rather than PM-selected.

## Confidence

High confidence in the scoped statement: zero new passers under the frozen box in both bulks, with clause-by-clause counts, shifted-box controls, PM scrambles, a known-T5 positive control behaving as predicted (Tier B), and key/position dedupe against both published pm lists and the Skydex index. Low confidence in any broader astrophysical reading: the box transfer (HSC-proxy z-y to PS1; ATMO F062-F158 to master-catalogue detections) is the limiting assumption and is stated as such, and the bulks inherit first-epoch detection blindness (ACS F814W for COSMOS, PS1 for Kepler) that removes the reddest objects before any colour cut.

## Left out

- Late-T/Y dwarfs absent from the first-epoch catalogues (no ACS F814W detection in COSMOS; no PS1 detection in Kepler), single-exposure or two-epoch-only pm rows, rejected pm rows, and the COSMOS wide channel as a bulk (vetted into the published 47; used here only for the T5 control).
- A PS1-native z-y threshold, forced F062 photometry for Tier-B rows, and any box loosening after seeing the counts: none adopted; the frozen box and its measured transfer limits are the result.
- Gaia DR4: not checked. No finalist exists to trigger the finalists-only Gaia check under the frozen rules; DR3 tiers above come from bulk join columns only (every listed row G-none). SIMBAD/VSX: not checked for any row (no passer triggered a live check; bulk SIMBAD columns carry no entry for the listed rows). Nothing has been sent to any index.
- Pixel verification: not run, because no subset is claimed. The latent-image predecessor test is likewise not run for any row; the bulk-level statement is in Evidence.
- Spectral types and distances: none inferred beyond the stated template-consistent colour descriptions. The two published Tier-B UCD rows and the T5 control retain their pm published classifications, flagged known.
"""
open(f"{D}/{EID}.md", "w").write(entry)
print("short_description chars:", len("No new late-T/Y candidate in COSMOS/Kepler PM bulks under a frozen box (0 new in both); published overlap stated"))
print("wrote", f"{D}/{EID}.md")
