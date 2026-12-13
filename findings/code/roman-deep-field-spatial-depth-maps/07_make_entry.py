import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import shutil
import numpy as np, pandas as pd
ID="roman-deep-field-spatial-depth-maps"
U=pd.read_csv("work/muse_depthmaps/uniformity.csv",dtype={"prog":str})
CF=pd.read_csv("work/muse_depthmaps/crosscheck_faintcounts_summary.csv",dtype={"prog":str})
CB=pd.read_csv("work/muse_depthmaps/crosscheck_faintcounts_bybin.csv",dtype={"prog":str})
L3=pd.read_csv("work/muse_depthmaps/l3_sample_v2.csv",dtype={"prog":str})
IK=pd.read_csv("work/muse_depthmaps/inventory_keys.csv",dtype={"prog":str})
T=pd.read_csv("work/muse_depthmaps/depth_table_scope.csv",dtype={"prog":str})
n_scope=len(T); n_valid=int(T.mag5_psf.notna().sum()); n_inv=n_scope-n_valid
def urow(prog,filt):
    return U[(U.prog==prog)&(U.filt==filt)].iloc[0]
uni_md="| Program | Filter | Cells valid/scope | Median mag5 | IQR | p10-p90 | Min-max (valid) | Within 0.5 mag of median |\n|---|---|---|---|---|---|---|---|\n"
for r in U.itertuples():
    uni_md+=f"| {r.prog} | {r.filt.upper()} | {int(r.n_valid)}/{int(r.n_scope)} | {r.median:.2f} | {r.iqr:.2f} | {r.p10:.2f}-{r.p90:.2f} | {r.min:.2f}-{r.max:.2f} | {r.frac_within_05:.3f} |\n"
cf_md="| Program | Faintcounts C=0.5 mag | C=0.3 mag | Cell mag5 median (F158 psf) | Median minus C0.5 | Median minus C0.3 |\n|---|---|---|---|---|---|\n"
for r in CF.itertuples():
    cf_md+=f"| {r.prog} | {r.faintcounts_mag_at_C05:.2f} | {r.faintcounts_mag_at_C03:.2f} | {r.cell_mag5_median:.2f} | {r.offset_median_minus_C05:+.2f} | {r.offset_median_minus_C03:+.2f} |\n"
l3_md="| Program | Role | Cell | Catalogue visit mag5 | Pixel err median (L3) | Pixel MAD sigma | Good-pixel fraction (meta) |\n|---|---|---|---|---|---|---|\n"
for r in L3.itertuples():
    gf=""
    if "statistics" in L3.columns:
        s=str(getattr(r,"statistics"))
        if "good_pixel_fraction" in s:
            try: gf=s.split("good_pixel_fraction")[1].split(",")[0].strip(" :}'\"")
            except Exception: gf="?"
    l3_md+=f"| {r.prog} | {r.role} | {r.cell} | {r.cat_mag5_visit:.2f} | {r.err_median:.4g} | {r.data_mad_sigma:.4g} | {gf} |\n"
md=f"""---
id: {ID}
name: "Roman commissioning deep-field spatial depth maps: per-sky-cell 5-sigma point-source depth in programs 1049, 1062 and 1084, with uniformity statistics"
short_description: "Per-cell psf depth maps for 5,513 deep-field sky cells: medians, IQRs, worst cells, faintcounts and L3 checks"
claim: "For every release-inventory sky cell/filter in the three Roman deep fields (5,513 cell-filters: 1049 COSMOS, 1062 EDFS, 1084 PFAC), a point-source 5-sigma limiting magnitude is measured from the L4 sky-cell catalogue errors (per-visit median psf_flux_err of SNR 5-10 sources, median over visits; 5,251 valid). Cell depth is non-uniform within fields: IQRs 0.11-0.38 mag in most field/filters but 1.11 mag in 1084 F106, with shallow edge/block cells 0.5-2 mag above (shallower than) field medians. F158 cell medians sit 0.34-0.68 mag deeper than the faintcounts (PR862) galaxy-completeness C=0.5 magnitudes, as expected for a point-source noise depth versus an extended-galaxy morphology completeness; a 9-cell L3 pixel-noise sample confirms the shallow/median/deep ordering in all three fields."
claim_type: measurement
status: candidate
kind: depth-map-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  cutout: null
  figure: findings/assets/roman-deep-field-spatial-depth-maps/depth_maps.webp
  figure_caption: "Spatial depth maps. Colour scales differ by field (stated on each colour bar) so within-field structure is visible; compare medians in the table, not colours across fields."
  cutouts:
  - src: findings/assets/{ID}/depth_maps.webp
    label: "Per-cell mag5 maps (one panel per field/filter). Colour is the cell psf 5-sigma depth, clipped per field at p2-p98; red x marks scope cells with no valid depth."
    crosshair: false
    fov_arcsec: 600
    scale_label: "Each point is one sky cell at its catalogue median RA/Dec"
    figure: findings/assets/{ID}/depth_maps.webp
    figure_caption: "Spatial depth maps. Colour scales differ by field (stated on each colour bar) so within-field structure is visible; compare medians in the table, not colours across fields."
  - src: findings/assets/{ID}/uniformity.webp
    label: "Uniformity strips per field/filter: every valid cell as a point, red median, thick bar IQR, thin line p10-p90."
    crosshair: false
    fov_arcsec: 600
    scale_label: "AB mag5, psf point source"
    figure: findings/assets/{ID}/uniformity.webp
    figure_caption: "Uniformity of cell depth within each field/filter. The single 1084 F158 point at 22.91 is the flagged recipe-failure outlier cell discussed in the text."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI commissioning programs 1049, 1062, 1084
summary_rows:
- label: "Scope"
  value: "5,513 cell-filters in release inventory (1049: 398x2; 1062: 351x6; 1084: 222+463+486+918+522); 5,251 valid depths, 262 invalid"
  dim: "17 scope cells have zero catalogue rows for that filter in the cached cell file; 31 extra cached 1084 F106 cells are outside the keys inventory and excluded (see text)"
- label: "Median cell depth (psf mag5)"
  value: "1049 F158 25.04, F062 25.59; 1062 F062-F184 27.44-26.60; 1084 F087 27.80, F158 26.93"
  dim: "Full per-filter table below and in attached tables.txt"
- label: "Uniformity"
  value: "IQR 0.11-0.38 mag for most field/filters; 1084 F106 IQR 1.11 mag (bimodal block structure)"
  dim: "Worst (shallowest) valid cells listed per field/filter in tables.txt"
- label: "Cross-checks"
  value: "F158 cell medians 0.34-0.68 mag deeper than faintcounts C=0.5 mags; L3 9-cell pixel-noise ordering matches catalogue ordering in 3/3 fields"
  dim: "Definitional difference (point-source psf vs galaxy morphology/kron) stated, not tuned"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, first public commissioning release (programs 1049, 1062, 1084); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, L4 sky-cell catalogues (cached cell parquets) plus 9 sampled L3 coadds
  release: First public commissioning release (2026-12-09)
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild the depth table, inventory reconciliation, statistics, cross-checks and figures from the cached catalogues, the key listing and the faintcounts counts table."
  files:
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/tables.txt
    label: attached file tables.txt
---

## What this is (and is not)

This is a spatial depth measurement, not an astrophysical search and not a duplicate of three neighbouring entries: the faint-galaxy-counts entry (PR862) averages completeness over a whole field, the release coverage audit (PR893) counts files, and the LMC crowding entry (PR898) measures recovery versus source density in program 1018. Here every release-inventory sky cell in the three deep fields gets its own depth, so depth can be mapped and its uniformity inside a field measured. No object is claimed; no area is claimed (cell positions are catalogue medians, used only for plotting).

## Scope (exact, from the release key inventory)

Distinct (cell, filter) sets from the release listing, verified identical between L3 coadds and L4 sky-cell catalogues: 1049 COSMOS 398 cells in each of F062/F158 (796); 1062 EDFS 351 cells in each of F062/F087/F106/F129/F158/F184 (2,106); 1084 PFAC F087 222, F106 463, F129 486, F158 918, F184 522 (2,611). Total 5,513 cell-filters over 1,689 cells. PRISM in 1084 has no L3 cell products and is excluded. Depths are computed for cached cells: 5,496 of the scope cell-filters have catalogue rows in the cached cell file and 17 have zero rows for that filter (cell file present, filter absent; listed in tables.txt). The cache also contains 31 extra 1084 F106 cells that are not in the release key inventory; they are excluded from every headline statistic here (their median depth, 25.87 over 26 valid, is recorded in tables.txt) and the discrepancy is reported, not resolved by assumption.

## Depth estimator (frozen before mapping; RULES.md attached)

Primary, point-source: for each (cell, filter, visit) group in the L4 sky-cell catalogue, sigma0 is the median psf_flux_err of sources with 5 <= psf_flux/psf_flux_err < 10 (at least 30 such rows required), and mag5 = 31.4 - 2.5 log10(5 sigma0). The cell depth is the median of mag5 over its visits. A calibration diagnostic written before any map shows catalogue errors falling to a faint plateau in every field/filter, with the SNR 5-10 recipe on that plateau within a visit; pooled multi-visit fits were rejected because mixing visits of different depth smears the plateau. This is an operational noise depth from catalogue errors as given: no detection pipeline was rerun and no pixel injections were made, so it is not a detection completeness. Secondary columns (per-visit faintest-quartile recipe, pooled-rows recipe, kron recipe) are in the script outputs and summarised in tables.txt: the faintest-quartile recipe is deeper by a median 0.02-0.19 mag depending on field/filter, and the kron 5-sigma depth is shallower than psf by a median 0.47-0.86 mag.

Invalid cells: {n_inv} of {n_scope} scope cell-filters have no valid depth ({n_valid} valid). Of the invalid, 17 are the zero-row cells above; the rest have catalogue rows but fewer than 30 SNR 5-10 rows in every visit (median 47 rows, median 12 pooled SNR 5-10 rows), i.e. mostly sparse edge cells. They are plotted as red x where a position exists and counted in every denominator.

## Uniformity: depth varies inside every field

{uni_md}
Most field/filters are uniform at the few-tenths level (IQR 0.11-0.38 mag; 92-100% of valid cells within 0.5 mag of their field/filter median in 1049 and 1062). The exceptions are measured structure, not scatter to be averaged away:

- 1084 F106 is strongly non-uniform (IQR 1.11 mag, only 48% within 0.5 mag of the median): the map shows a contiguous shallow block near the field centre (cells around 261p72x65-67y63-64 at mag5 25.44-25.50, the five shallowest) against deep single-visit cells at 27.6-27.8. Median depth by visit count inverts the naive expectation here (1 visit: 27.07; 2-3: 26.98; >=4: 25.90), so the block is a visit-composition/coverage feature of the cached catalogues; no cause is asserted.
- 1084 F129 and F184 are moderately non-uniform (IQR 0.49 and 0.57 mag) with deep nv>=4 cells (medians 27.72 and 26.99) versus shallower single-visit cells (27.10 and 26.43).
- 1049 shows opposite spatial gradients by filter in the maps (F062 deepest near the centre, F158 shallower toward the edges; shallowest F158 cell 149p03x48y71 at 24.15, 0.89 mag above the median).
- 1062 is the most uniform field (IQR 0.11-0.22 mag in all six filters), with a shallow patch in the north-east of the F158/F184 maps shared with the worst-cell lists (e.g. 057m50x56y67, 057m50x54y62 in several filters).

Worst (shallowest) and deepest five cells per field/filter, with visit counts and row counts, are in tables.txt.

### One flagged recipe failure (kept in all statistics)

1084 F158 cell 270p72x60y34 has primary mag5 22.91, 3.25 mag shallower than the next-worst F158 cell (26.16) and 4.02 mag above the field median. Its single visit has only 93 SNR 5-10 rows, which are a high-error bright subset (median error 497 nJy) rather than faint-plateau sources; its faintest-quartile depth is 26.15 and the L3 cross-check below gives a pixel noise only 1.4x the median-cell sample. The frozen recipe was not changed after seeing this (RULES Amendment A2); the cell is flagged wherever worst cells are listed, and headline medians/IQRs at n=900 are unaffected by it. Only 20 of 5,209 cells with both recipes differ by >0.5 mag between the primary and faintest-quartile recipes, so this failure mode is rare.

## Cross-check 1: faintcounts completeness (F158)

{cf_md}
The ordering agrees (1049 shallowest, then 1084/1062 deeper) and the scale agrees to a few tenths of a magnitude at C=0.3 (offsets +0.18 to +0.28). At C=0.5 the cell point-source medians are deeper by 0.34 (1084), 0.64 (1049) and 0.68 mag (1062). This is the expected definitional gap, stated in advance: faintcounts completeness is for extended galaxies passing morphology cuts on kron magnitudes, this depth is a point-source (psf) noise limit, so galaxies drop out well before the point-source limit. Tables.txt gives, per 0.5-mag bin, faintcounts C_gal beside the fraction of cells whose mag5 is at least the bin centre: at magnitudes where faintcounts C_gal is already 0.30-0.49 those fractions are 0.80 (1049 at 24.75, C=0.30), 1.00 (1062 at 26.25, C=0.49) and 0.73 (1084 at 26.75, C=0.44), i.e. most cells are nominally deep enough at magnitudes where half of injected galaxies already fail the morphology/SNR cuts. No tuning was done to force agreement.

## Cross-check 2: sampled L3 pixel noise (9 cells, F158 only)

Selection rule frozen in advance: shallowest, median and deepest valid F158 cell per field (for 1084 the shallowest is the flagged outlier above, retained deliberately). One coadd per cell (first catalogue visit) was downloaded, measured and deleted; frames were never retained. Pixel err median is the median of sqrt(var_poisson+var_rnoise) over the 5000x5000 coadd, MAD sigma is the robust scatter of the data array (it reproduces each file metadata image_rms).

{l3_md}
Within every field the pixel-noise ordering matches the catalogue ordering (shallowest > median > deepest in both pixel err and MAD sigma, 3/3 fields), and the contrasts are comparable: catalogue visit-mag5 shallow-to-deep spans 1.25 mag (1049), 0.28 mag (1062) and, median-to-deep in 1084, 0.84 mag, against pixel-err-equivalent spans of 0.92, 0.19 and 0.75 mag (2.5 log10 of the err ratio). Metadata support the edge interpretation for two catalogue-shallow cells: 1049 shallowest has good-pixel fraction 0.092 and mean exposure 60 s (vs 181-201 s for the other two), and 1062 shallowest has good-pixel fraction 0.015. For the 1084 outlier cell the pixel err (0.0337) is only 1.4x the median sample (0.0245) while its catalogue primary depth is 4 mag off, independent confirmation that the catalogue recipe, not the sky, is at fault there; its data MAD (0.094) is however ~9x the median sample, so that coadd does show excess pixel scatter not captured in its variance array. No AB magnitude is derived from pixels; units/exposure metadata were not used to convert, only ordering and ratios.

## Limitations and failures

- Catalogue errors are taken as given. No pixel-level injection or re-detection was done, so these depths do not measure detection completeness against the sky, only the noise scale the catalogues themselves report, per cell/visit as cached. Visit coadds are used as cached (not restacked by us); a cell depth is the median over whichever visits cover it.
- The SNR 5-10 median error can be lifted by source Poisson noise and, rarely (one cell documented above), by selection of a high-error bright subset instead of plateau sources. The faintest-quartile secondary recipe bounds this at a median 0.02-0.19 mag.
- 262 scope cells have no valid depth under the frozen >=30-rows rule (mostly sparse edges); field medians condition on valid cells and denominators are stated everywhere.
- 31 cached 1084 F106 cells and the cause of the 1084 F106 shallow block are not explained here; both are reported as observed inventory/catalogue discrepancies.
- L3 cross-check covers 9 cells in F158 only (first visit each). Pixel MAD for the 1084 outlier coadd agrees with its metadata rms but not with its variance array; both numbers are reported.
- First L3 parse attempt (05_l3sample.py) missed the nested datamodel arrays and produced no pixel numbers; it was replaced by 05b_l3sample.py (corrected access, same frozen selection). No selection was changed.
- Latent-image test: not applicable. No source is claimed from any single date or exposure; this is a catalogue-noise measurement over all visits.
- Not checked: depth in PRISM (no L3 cells), depth from a restacked coadd of all visits, detector-internal depth structure within a sky cell, and any use of these maps for completeness of a specific science sample (that needs the morphology/detection step of that sample, cf. PR862).

## Reproduce

Attached scripts in order (run_all.sh): inventory from the key listing, calibration diagnostic, depth build, statistics with an independent recount, faintcounts and L3 cross-checks, figures, and this entry. Heavy steps are single-worker, nice/ionice, thread-limited and load-gated (<27 to start); L3 frames are deleted after measurement. The full per-cell table (5,513 rows) is rebuilt by 02_build_depths.py and is not attached row-by-row; attached tables.txt carries the per-field/filter statistics, worst/deepest cells, inventory reconciliation, both cross-check tables and the calibration summary.
"""
os.makedirs(f"skydex/muse_depthmaps/{ID}",exist_ok=True)
with open(f"skydex/muse_depthmaps/{ID}/{ID}.md","w") as fh: fh.write(md)
for f in ["depth_maps.webp","uniformity.webp"]:
    shutil.copy(f"work/muse_depthmaps/{f}",f"skydex/muse_depthmaps/{ID}/{f}")
parts=[]
def add(name,df):
    parts.append(f"### {name}\n"); parts.append(df.to_csv(index=False))
add("uniformity.csv (per field/filter; worst5/deepest5 cells named)",U)
add("crosscheck_faintcounts_summary.csv",CF)
add("crosscheck_faintcounts_bybin.csv",CB)
add("inventory_keys.csv (keys vs cache per prog/filt)",IK)
add("l3_sample_v2.csv (9 sampled F158 coadds, meta text columns omitted here)",L3.drop(columns=[c for c in L3.columns if c in ("coadd_info","statistics")],errors="ignore"))
add("inventory_reconciliation.csv (expected from coverage inventory vs cache)",pd.read_csv("work/muse_depthmaps/inventory_reconciliation.csv",dtype={"prog":str}))
extra=pd.read_csv("work/muse_depthmaps/cache_extra_rows.csv",dtype={"prog":str})
parts.append("### cache_extra_rows.csv summary (31 cached 1084 F106 cells outside keys inventory, excluded from scope)\n")
parts.append(extra.groupby(["prog","filt"]).agg(n=("cell","size"),n_valid=("mag5_psf",lambda s:int(s.notna().sum())),median_mag5=("mag5_psf","median")).to_csv())
parts.append("### calib_summary.txt\n"); parts.append(open("work/muse_depthmaps/calib_summary.txt").read()+"\n")
parts.append("### depth_table_scope.csv summary\n")
parts.append(T.groupby(["prog","filt"]).agg(n_scope=("cell","size"),n_cache=("cache_present","sum"),n_valid=("mag5_psf",lambda s:int(s.notna().sum()))).to_csv())
with open(f"skydex/muse_depthmaps/{ID}/tables.txt","w") as fh: fh.write("\n".join(parts))
print("entry bytes",len(md),"tables bytes",os.path.getsize(f"skydex/muse_depthmaps/{ID}/tables.txt"),flush=True)
print("done",flush=True)
