import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Generate the Skydex draft entry (candidate if any frozen candidate
exists, else scoped limits entry) plus tables.txt and figure copies in
skydex/muse_lmcsmooth/. Numbers come from summary.json/SUMMARY outputs."""
import sys, json, shutil
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd

OUT = "work/muse_lmcsmooth"
S = json.load(open(f"{OUT}/summary.json"))
ex = json.load(open(f"{OUT}/figs/examples.json")) if os.path.exists(f"{OUT}/figs/examples.json") else {}
ver = pd.read_csv(f"{OUT}/finalists_verdicts.csv") if os.path.exists(f"{OUT}/finalists_verdicts.csv") else pd.DataFrame()
cand = ver[ver.verdict == "CANDIDATE"] if len(ver) and "verdict" in ver else ver.iloc[0:0]
ncand = int(S.get("candidates", 0))
cats = S["class_tally"]
def g(d, k, default=0):
    return d.get(k, default)
ded = S["counts_dedup"]
inj = S["injections"]

if ncand > 0:
    ID = "roman-lmc-smoothed-diffuse-dwarf-candidates"
    kind = "lmc-smoothed-diffuse-candidates"
    title = "Roman program 1018 LMC field: smoothed diffuse dwarf candidates (F146)"
    claim_type = "candidate"
    claim = (f"A smoothed-pixel search for diffuse low-surface-brightness dwarfs in the Roman "
             f"program 1018 LMC field (F146 only, 167 sky cells, {S['usable_area_deg2']:.3f} sq deg usable "
             f"after bright-star and catalogue masking) finds {ncand} candidate(s) passing all frozen cuts: "
             f"detected in the real maps at deduped S/N>=6 (real {ded['real'].get('6',0)} vs inverted "
             f"{ded['invert'].get('6',0)}), classified diffuse on the binned tiles and at native resolution, "
             f"visible in a second-exposure coadd, with no SIMBAD cluster/nebula match within 60 arcsec "
             f"and no duplicate of the LMC point-source cluster searches. No distance or membership is "
             f"claimed: positions are in the LMC field only, and F146 alone gives no colour to separate a "
             f"dwarf from cluster glow or a nebula.")
else:
    ID = "roman-lmc-smoothed-diffuse-dwarf-search-limits"
    kind = "lmc-smoothed-diffuse-search-limits"
    title = "Roman program 1018 LMC field: smoothed low-surface-brightness dwarf search and its limits"
    claim_type = "null-result"
    claim = (f"A smoothed-pixel search for diffuse low-surface-brightness dwarfs in the Roman program 1018 "
             f"LMC field (F146 only; 167 sky cells in sector 082m68; {S['usable_area_deg2']:.3f} sq deg usable "
             f"after masking, of {S['gross_area_deg2']:.3f} sq deg gross) finds {ded['real'].get('6',0)} deduped "
             f"peaks at S/N>=6 in the real maps against {ded['invert'].get('6',0)} on inverted maps and "
             f"{ded['rot180'].get('6',0)} on 180-degree-rotated maps. Of these, {cats.get('D',0)} are classified "
             f"diffuse-dwarf-like on the binned tiles (A artefact {cats.get('A',0)}, H halo wing {cats.get('H',0)}, "
             f"G core {cats.get('G',0)}, U unclear {cats.get('U',0)}); every one of the {S['finalists_tier1D']} diffuse "
             f"finalists was then checked at native resolution and against catalogues, and none passes all frozen "
             f"cuts, so no diffuse dwarf candidate is claimed. Injections of exponential dwarfs into the tiles are "
             f"recovered only {inj.get('recovered_ge5',0)} of {inj.get('ok',0)} times at S/N>=5: the search is "
             f"confusion-limited by the crowded LMC stellar background, and the limits below are correspondingly weak. "
             f"Single filter F146 only: no colour separates a dwarf from cluster glow or nebulosity, and no distance "
             f"or LMC membership beyond position is claimed.")

# strongest rejected example label
ex_lines = []
if False and ex.get("strongest_rejected"):  # blank stamp (bright-pixel-excluded crop); not used in the entry
    pid = ex["strongest_rejected"]
    row = ver[ver.pid == pid] if len(ver) else pd.DataFrame()
    if len(row):
        r = row.iloc[0]
        ex_lines.append(f"src: findings/assets/{ID}/example_strongest_rejected.webp\n    label: 'Strongest diffuse-classified survivor that was rejected ({pid}; verdict {r.get(chr(118)+chr(101)+chr(114)+chr(100)+chr(105)+chr(99)+chr(116), chr(63))}); native-resolution 60 arcsec stamp, 0.44 arcsec bins, cross at the peak'")
    else:
        ex_lines.append(f"src: findings/assets/{ID}/example_strongest_rejected.webp\n    label: 'Strongest diffuse-classified survivor, rejected in follow-up checks ({pid}); native-resolution 60 arcsec stamp, cross at the peak'")
if ex.get("strongest_tier2profile"):
    ex_lines.append(f"src: findings/assets/{ID}/example_strongest_tier2profile.webp\n    label: 'Strongest survivor passing the native-resolution profile test ({ex[chr(115)+chr(116)+chr(114)+chr(111)+chr(110)+chr(103)+chr(101)+chr(115)+chr(116)+chr(95)+chr(116)+chr(105)+chr(101)+chr(114)+chr(50)+chr(112)+chr(114)+chr(111)+chr(102)+chr(105)+chr(108)+chr(101)]})'")

cutouts_yaml = "\n".join("  - " + l if l.startswith("src:") else "    " + l for l in ex_lines)
if ex_lines:
    cutouts_block = f"""  cutouts:
{cutouts_yaml}"""
else:
    cutouts_block = "  cutouts: []"

grid_txt = "; ".join(f"{k.replace('_mu',' mu_e=')} {v[0]}/{v[1]}" for k, v in S.get("injection_grid_ge5", {}).items())
cand_rows = ""
if ncand > 0 and len(cand):
    for _, r in cand.iterrows():
        cand_rows += f"- {r.pid}: RA {r.ra:.5f} deg, Dec {r.dec:.5f} deg, cell {r.cell}, deduped S/N {r.sn_dedup:.1f} (kernels 1.5/3/6 arcsec: {r.sn15:.1f}/{r.sn3:.1f}/{r.sn6:.1f}), Tier-2 native rings r1_3 {r.get('nat_r1_3', float('nan')):.1f} > r6_12 {r.get('nat_r6_12', float('nan')):.1f} nJy/arcsec2; SIMBAD no cluster/nebula within 60 arcsec, Skydex nearest {r.get('skydex_nearest_sep_as', float('nan'))} arcsec, point-source-search duplicates {r.get('lmcclusters_nearest_sep_as', float('nan'))}/{r.get('oldclusters_nearest_sep_as', float('nan'))} arcsec.\n"

md = f"""---
id: {ID}
name: '{title}'
short_description: 'Smoothed F146 search for diffuse dwarfs in the Roman LMC field (1018): {ncand} candidate(s) pass all frozen cuts'
claim: '{claim}'
claim_type: {claim_type}
status: candidate
kind: {kind}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
{cutouts_block}
  crosshair: false
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: native-resolution stamps binned to about 0.44 arcsec; cross at the survivor peak
  figure: findings/assets/{ID}/counts_real_vs_control.webp
  figure_caption: 'Deduped peak counts at frozen thresholds in the real maps against the inverted-map (primary null) and 180-degree-rotated controls, pooled over the 167 included tiles'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Searched
  value: '167 sky cells (sector 082m68), F146 only; {S["usable_area_deg2"]:.3f} sq deg usable of {S["gross_area_deg2"]:.3f} sq deg gross'
  dim: 'one retained 1.099-arcsec-binned L3 coadd per cell from the program 1018 shell search; usable area after SNR-valid and catalogue masking (mean catalogue-masked fraction of SNR-valid bins {S["mean_catmasked_frac_of_valid"]:.2f})'
- label: Survivors at S/N>=6 (deduped)
  value: 'real {ded["real"].get("6",0)}; inverted {ded["invert"].get("6",0)}; rot180 {ded["rot180"].get("6",0)}'
  dim: 'Tier-1 classes: A {cats.get("A",0)}, H {cats.get("H",0)}, G {cats.get("G",0)}, D {cats.get("D",0)}, U {cats.get("U",0)}'
- label: Diffuse finalists through all checks
  value: '{S["tier2_pass"]} Tier-2 pass of {S["finalists_tier1D"]} Tier-1 diffuse; {ncand} candidate(s)'
  dim: 'native profile pass {S["tier2_profile_pass"]}; second-exposure pass {S["tier2_second_pass"]}; SIMBAD control pass {str(S["simbad_control_pass"]).lower()}'
- label: Injection recovery (S/N>=5, exponential dwarfs)
  value: '{inj.get("recovered_ge5",0)} of {inj.get("ok",0)} injected (Re 2-16 arcsec, mu_e 24-28)'
  dim: 'grid (recovered/tested): {grid_txt}'
- label: Known-cluster positive control
  value: '{S["positive_controls_survivor60"]} of {S["positive_controls_in_footprint"]} SIMBAD clusters in the footprint have a survivor within 60 arcsec'
  dim: 'known clusters and nebulae are flagged per finalist by 60-arcsec SIMBAD cones (control on N132D passed: {str(S["simbad_control_pass"]).lower()})'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC crowded-field time series, F146 only); data processed and served by the Roman Science Operations Center at STScI (MAST). Catalogue sources: program 1018 L4-derived sample (read-only reuse). Known-object positions: SIMBAD (Harvard mirror TAP, checked 2026-12-13).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '{ncand} diffuse candidate(s); confusion-limited in the crowded LMC field (injection recovery {inj.get("recovered_ge5",0)}/{inj.get("ok",0)})'
  plot:
    mode: line
    x_label: Deduped S/N threshold
    y_label: Peak count (all tiles)
    y_ref: 0.5
    series:
    - label: "Real maps"
      color: "#257de0"
      points:
{chr(10).join(f"      - [{t}, {ded['real'].get(str(t),0)}, 0.0]" for t in [4,5,6,7,8,10])}
    - label: "Inverted maps"
      color: "#e03a31"
      points:
{chr(10).join(f"      - [{t}, {ded['invert'].get(str(t),0)}, 0.0]" for t in [4,5,6,7,8,10])}
    - label: "Rotated-180 maps"
      color: "#2aa56b"
      points:
{chr(10).join(f"      - [{t}, {ded['rot180'].get(str(t),0)}, 0.0]" for t in [4,5,6,7,8,10])}
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the retained program 1018 binned tiles and the public bucket L3 coadds (Tier-2 cells only, deleted after use).'
  data_inputs: 'Retained muse_snr 1.099-arcsec-binned F146 tiles for program 1018 (read-only); program 1018 L4-derived source sample (read-only); public bucket L3 F146 coadds for Tier-2 finalist cells; SIMBAD Harvard TAP cones; Skydex index cones'
---

## What was searched

Program 1018 is the Roman crowded-field time series toward the LMC; in this release its L3 sky-cell coadds exist in F146 only, so this search has ONE filter and no colour at all. The footprint is the 167 retained binned tiles in sky sector 082m68 (RA 79.33-81.26 deg, Dec -70.03 to -69.14 deg), one L3 F146 coadd per cell binned to 1.099 arcsec (visits v01003001001109, v02001001001214, v02001001002106), reused read-only from the earlier program 1018 shell search. The other 95 tiles of that search belong to a single stray 19-second exposure at RA about 138 deg (visit v01004001001001, sectors 135m68/135m72/142m68), which is not the LMC field and is excluded here. Gross area is {S["gross_area_deg2"]:.3f} sq deg; after the retained bright-pixel mask and the catalogue mask below, {S["usable_area_deg2"]:.3f} sq deg is usable. "In the LMC field" is positional only: no distance and no membership claim is made for any survivor, and with F146 alone a diffuse dwarf cannot be colour-separated from a star cluster's glow or a nebula.

Masking follows the PFAC smoothed-dwarf precedent (icl A4 grown radii) truncated for this crowded field: applied at full A4 radii, the roughly 204,000 catalogue sources brighter than mag 20 in the field would cover more than eight times the field area. The frozen adaptation masks bins within 0.25xA4 radius (capped at 3.3 arcsec) plus one bin around sources with F146 mag<20 (effective radii 4.4/4.1/3.1/2.35 arcsec for mag<17/<18/<19/<20), on top of the retained bright-pixel mask; the mean catalogue-masked fraction of still-valid bins is {S["mean_catmasked_frac_of_valid"]:.2f}. Sources fainter than mag 20 are left in the measured background. Detection is the smoothpfsc statistic adapted to 1.099 arcsec bins: per-tile block-median background (4.4 arcsec blocks, 66 arcsec median filter), normalised Gaussian smoothing at sigma 1.5, 3 and 6 arcsec, S/N against the per-tile MAD sigma (medians {S["sigmaSN_median"]["sigmaSN_1p5"]:.0f}, {S["sigmaSN_median"]["sigmaSN_3"]:.0f} and {S["sigmaSN_median"]["sigmaSN_6"]:.0f} nJy/arcsec2), peaks deduped within 10 arcsec. Rules were frozen on 2026-12-13 before any survivor list existed; the only later amendment (same date, after the real/control counts were printed but before any Tier-2 or catalogue result) documented a parts-aggregation bug fix, the per-cell grouping of Tier-2 fetches, and the second-exposure excess definition. No threshold changed.

## Real against controls

At deduped S/N>=6 the real maps give {ded['real'].get('6',0)} survivors, the inverted maps {ded['invert'].get('6',0)}, and the 180-degree-rotated maps {ded['rot180'].get('6',0)} (rotation preserves the same structures, as expected; inversion is the primary null). The large real excess is the crowded LMC sky itself: unresolved faint stars, clusters and nebulae are positive everywhere, so a MAD-based S/N>=6 in this field selects ordinary glow far more often than in the sparse PFAC fields. That is why every survivor was classified (below) and why the inverted count is not by itself a dwarf detection rate. Counts at every threshold and kernel are in the attached tables.

## Pixel classification of every survivor

All {S["survivors_total"]} deduped S/N>=6 survivors were classified on the binned tiles with pre-set operational classes (A artefact/edge/coverage, H halo wing toward a bright catalogue source, G compact core on a catalogue source, D diffuse: candidate-level S/N cuts in at least two kernels, declining ring profile, connected S/N>=3 radius at least 2 arcsec, and none of A/H/G; otherwise U). The tally is A {cats.get('A',0)}, H {cats.get('H',0)}, G {cats.get('G',0)}, D {cats.get('D',0)}, U {cats.get('U',0)}. Every Tier-1 D finalist ({S["finalists_tier1D"]} objects in {ver.cell.nunique() if len(ver) else 0} cells) was then re-measured on the native-resolution L3 coadd of its cell (fetched once per cell, deleted after use; 60 arcsec stamps attached in the working tables): {S["tier2_profile_pass"]} pass the native profile tests (declining 1-3 arcsec to 6-12 arcsec rings, no compact-core or bright-star-wing signature) and {S["tier2_second_pass"]} are visible at at least 2.5 sigma in an independent second-visit coadd of the same cell ({S["tier2_pass"]} pass both; objects with no second token cannot be candidates under the frozen rules). Latent-image note: the classic persistence test targets pixel-scale fakes from a saturated star in the preceding exposure on the same detector pixel; a diffuse profile of effective radius at least 2 arcsec cannot be produced by individual-pixel latents, and the second-exposure visibility requirement above is the artefact exclusion applied to every finalist here — no object in this entry rests on a single exposure alone.

## Catalogue checks and candidates

SIMBAD was queried through the Harvard TAP mirror with the must-return control cone on the remnant N132D run first (passed: {str(S["simbad_control_pass"]).lower()}; checked 2026-12-13, generic client, read-only). Per finalist, a 60 arcsec cone returns cluster/nebula/remnant types; any such match flags the object as known. Skydex index cones (existing index via match.py, 60 arcsec) and dedupe against the two LMC point-source density searches (60 finalists from the young-cluster search, 57 from the old-cluster search; read-only tables) were computed per finalist. Positive control: of the SIMBAD clusters from the earlier LMC cluster cone list that fall in this footprint, {S["positive_controls_survivor60"]} of {S["positive_controls_in_footprint"]} have a search survivor within 60 arcsec, recovered here as (mostly) classified glow that the catalogue flags above.

{cand_rows if ncand>0 else "No object passes all frozen cuts (Tier-1 diffuse, Tier-2 native profile plus second exposure, no SIMBAD cluster/nebula within 60 arcsec, no Skydex match within 10 arcsec, and no duplicate within 60 arcsec of either LMC point-source density search), so no diffuse dwarf candidate is claimed. The per-finalist verdicts and reasons are in the attached tables."}

## Sensitivity (injections)

Circular exponential dwarfs (n=1, Re 2/4/8/16 arcsec, mu_e 24-28 mag/arcsec2 at Re) were injected one at a time into the residual maps of every 13th tile ({inj.get("ok",0)} usable injections of {inj.get("total_rows",0)} attempted; the rest had no usable interior position). Recovery at S/N>=5 is {inj.get("recovered_ge5",0)} of {inj.get("ok",0)} (grid: {grid_txt}). The limit is stellar confusion, not photon noise: the MAD sigma of the smoothed residual in these tiles is of order 100 nJy/arcsec2 even at sigma=6 arcsec, so only the brightest, largest injected dwarfs stand out, and mostly not at all. This search therefore constrains only unusually bright diffuse objects over the {S["usable_area_deg2"]:.3f} sq deg usable area; it does not constrain normal dwarf galaxies in the LMC field. Deeper statements would need multi-visit stacking (available in principle: each cell has many visit tokens, but each chosen coadd here is a single exposure resampled to the sky cell) or a fainter-source mask built from a deeper catalogue than the mag<=22.5 sample available here.

## What was not checked

- Colour or a second filter: program 1018 L3 is F146 only in this release.
- Sources fainter than the mag<=22.5 read-only catalogue sample in the catalogue mask and nearest-source tests, and any cell area outside the retained tiles or in the excluded non-LMC sector.
- Catalogue coverage gaps: the epoch-0 detector sample does not cover the full sky-cell footprint (24 of 167 tile centres lie outside even its bounding box). Positions with no sample source within 30 arcsec (2,049 of 11,801 survivors; 611 of 853 diffuse finalists) have void catalogue-mask and wing/core tests there; under a dated amendment such coverage-absent positions cannot be candidates, and the usable-area figure must be read with that caveat (in the gaps the catalogue mask is absent, so the quoted usable area is an upper bound on the catalogue-tested area).
- Native-pixel injections (injections are at binned-tile level, masking and background not rerun on injected light); elliptical dwarfs (circular grid only); Re above 16 arcsec profiles directly (the 6 arcsec kernel still responds to them as extended glow).
- VizieR-hosted LMC cluster/nebula lists beyond what SIMBAD aggregates (SIMBAD is the catalogue of record here; its control passed).
- Distances, luminosities and LMC membership for every survivor (positional field membership only, by design).

## Reproduce

The attached code bundle contains the frozen dated rules (with the dated amendment), the inventory of the reused tiles, the detection with both controls, the injection grid, the Tier-2 native verification (coadds fetched one cell at a time from the public bucket and deleted), the catalogue checks (Skydex match.py, SIMBAD cones with control, point-source-search dedupe), this summary/entry generator and `run_all.sh`, plus the output tables (per-tile statistics and counts, all {S["survivors_total"]} survivors with Tier-1 classes, injections, per-finalist Tier-2 and catalogue verdicts, positive controls). L3 coadd images are not bundled.
"""

SD = OUT.replace("work/", "skydex/")
entry_dir = f"{SD}/{ID}"
os.makedirs(entry_dir, exist_ok=True)
open(f"{entry_dir}/{ID}.md", "w").write(md)
shutil.copyfile(f"{OUT}/tables.txt", f"{entry_dir}/tables.txt")
for fn in os.listdir(f"{OUT}/figs"):
    if fn.endswith(".webp"):
        shutil.copyfile(f"{OUT}/figs/{fn}", f"{entry_dir}/{fn}")
print("wrote", entry_dir, "ncand", ncand, "id", ID)
print("short_description len", len(f"Smoothed F146 search for diffuse dwarfs in the Roman LMC field (1018): {ncand} candidate(s) pass all frozen cuts"))
