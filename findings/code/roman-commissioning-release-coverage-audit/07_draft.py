#!/usr/bin/env python3
import os, shutil, csv
os.environ["OMP_NUM_THREADS"]="1"
ID="roman-commissioning-release-coverage-audit"
OUT=f"skydex/muse_coverage/{ID}"
os.makedirs(OUT, exist_ok=True)
shutil.copy("work/muse_coverage/fig_audit.webp", f"{OUT}/fig_audit.webp")
# tables.txt bundle
parts=[]
for name in ["per_program_table.md","anomalies.md","per_filter.csv","crosscheck.csv","second_method.csv","wcs_sample.csv"]:
    parts.append(f"### {name}\n"+open(f"work/muse_coverage/{name}").read())
open(f"{OUT}/tables.txt","w").write("\n".join(parts))
per=list(csv.DictReader(open("work/muse_coverage/per_program.csv")))
tot=lambda k: sum(int(r[k]) for r in per)
short="Audit counts for all 53 Roman commissioning programs from keys.tsv, verified two ways; anomalies listed, no area claim"
assert len(short)<=120, len(short)
entry=f"""---
id: {ID}
name: "Roman commissioning release coverage audit: per-program exposure, filter, detector and sky-cell counts for all 53 programs"
short_description: "{short}"
claim: "A streaming parse of the release key listing (6,475,461 keys, zero duplicates) counts every Roman commissioning program (53): 17,035 L2 exposures (306,630 detector-exposures, all 18 detectors per exposure), 230,940 L4 detector-exposure catalogues and 797,726 L3 sky-cell coadds matched file-for-file by L4 sky-cell catalogues. Imaging filters match between L2 and L4 exactly; GRISM/PRISM/DARK products are L2-only. Ten programs have no L3 products, three DARK programs are absent from the local visit index, and program 1008 has 227 sky cells with an association file but no coadd. No unique sky area is claimed."
claim_type: audit
status: candidate
kind: coverage-audit
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/fig_audit.webp
    label: "Left: L2 exposures per program (53 programs sorted); orange bars are imaging programs with zero L3 coadds, grey are DARK/GRISM-only. Right: L2 vs L4 detector-exposures per program (log-log, dashed = equality); points below the diagonal carry the GRISM/PRISM/DARK L2-only share."
  crosshair: false
  fov_arcsec: 600
  scale_label: "Counts from keys.tsv only; no area is shown or claimed"
  figure: findings/assets/{ID}/fig_audit.webp
  figure_caption: "Per-program L2 exposure counts and the L2-to-L4 detector-exposure comparison. The drop below equality is entirely the GRISM/PRISM/DARK token share (see text)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI commissioning programs 1006-1096 (53 programs in the public release key listing)
summary_rows:
- label: "Release totals (keys.tsv)"
  value: "6,475,461 keys, 0 duplicates; 17,035 L2 exposures; 306,630 L2 detector-exposures"
  dim: "530? no: per-program sum in attached per_program_table.md; every exposure base has exactly 18 detectors"
- label: "L2/L4/L3 product counts"
  value: "L4 detector-cat 230,940 detexp; L3 coadd 797,726 files = L4 sky-cell cat 797,726 files"
  dim: "Imaging filters: L2 cal == L4 cat in every program-filter row; GRISM/PRISM/DARK are L2-only"
- label: "Cross-checks"
  value: "exposures csv matches keys for 15/15 programs present; CT1 visit index matches for 50/53 (3 DARK absent)"
  dim: "Independent grep recount matches Python on all 20 counts for programs 1018, 1049, 1062, 1084"
- label: "Sky area"
  value: "NOT CLAIMED (no-area audit)"
  dim: "Sampled single-detector s_region footprints 0.01536 deg2 (3 programs); unique area needs spherical union, not computed"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, first public commissioning release (programs listed in attached tables); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, public bucket key listing (keys.tsv, 6,475,461 keys)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from data/index/keys.tsv plus the two local cross-check indexes."
  files:
  - path: findings/code/{ID}/01_count_keys.py
    label: attached file 01_count_keys.py
  - path: findings/code/{ID}/02_crosscheck.py
    label: attached file 02_crosscheck.py
  - path: findings/code/{ID}/03_second_method.sh
    label: attached file 03_second_method.sh
  - path: findings/code/{ID}/04_wcs_sample.py
    label: attached file 04_wcs_sample.py
  - path: findings/code/{ID}/05_report.py
    label: attached file 05_report.py
  - path: findings/code/{ID}/06_fig.py
    label: attached file 06_fig.py
  - path: findings/code/{ID}/07_draft.py
    label: attached file 07_draft.py
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/tables.txt
    label: attached file tables.txt
---

## What was counted

This is a measurement audit of the first public Roman commissioning release listing, not an astrophysical search and not a duplicate of earlier position-specific coverage tools (a sky-cell lookup for one position, and an external-archive checker, neither of which counts the release program by program). The frozen definitions are in the attached RULES.md (dated 2026-12-12, before the formal count; one dated amendment covers the second L4 product family found on the first pass). A detector-exposure is one exposure base on one of the 18 WFI detectors; an exposure count ignores detector. L4 has two families in the listing and they are counted separately throughout: per-detector catalogues and per-sky-cell catalogues. L3 sky cells are counted as distinct cell names and as (cell, filter) coadds.

## Headline totals

| Quantity | Count |
|---|---|
| Keys in listing (unique) | 6,475,461 |
| Programs | 53 |
| L2 exposures (distinct bases) | {tot('L2_exposures')} |
| L2 detector-exposures (_cal) | {tot('L2_cal_detexp')} |
| L4 detector-exposure catalogues (_cat) | {tot('L4_cat_detexp')} |
| L3 coadds (_coadd files) | {tot('L3_coadd_files')} |
| L3 association files (_asn.json) | {tot('L3_asn_files')} |
| L4 sky-cell catalogues (_cat files) | {tot('L4_cell_cat_files')} |

Every L2 exposure base has exactly 18 detectors, and every L2 calibrated detector-exposure also has its _wcs, preview and thumbnail companions; every L4 detector catalogue has its segmentation companion. No key is duplicated and none failed to parse under the amended definitions.

## Cross-checks (two independent ways, plus local indexes)

- Independent recount: shell grep counts per program and product match the Python streaming parse exactly on all 20 counts for programs 1018, 1049, 1062 and 1084 (attached second_method table).
- Per-exposure indexes: for the 15 programs with a local exposures csv, its distinct-exposure count equals the keys count in all 15 (including 1049: 48 exposures in both; that program is genuinely small in this release, not truncated in the csv).
- Visit index: distinct visits from the release-wide visit index match the keys-based visit count for 50 of 53 programs. The three exceptions are the DARK-only programs, which are absent from that index (below).
- Cross-level identity: for every program, L4 sky-cell catalogue files equal L3 coadd files, and their distinct (cell, filter) counts are equal (797,726 each in total). Set-level identity was verified for program 1008 only.

Observation date ranges in the attached per-program table come from the visit index (first exposure header of each visit, checked identical to the per-exposure csv ranges where both exist, and spot-checked against sampled _wcs.asdf start times). They are accurate to within one visit cadence at each end. The listing timestamp (2026-12-09) is the release upload time and is not used as an observation date. Date ranges for the three DARK programs are marked NOT_COVERED rather than invented.

## Anomalies (observed in the listing; causes not asserted)

1. L2-only tokens: GRISM, PRISM and DARK detector-exposures never have detector catalogues or sky-cell coadds in this listing. Imaging filters match between L2 and L4 in every program-filter row. The largest L2-only shares are single-detector-exposure counts in the attached per-filter table (for example program 1014 GRISM and program 1017 PRISM, 5,832 each).
2. Ten programs have no L3 coadds at all: 1025, 1039, 1051 (DARK-only) and 1048 (GRISM-only) follow pattern 1, but 1031, 1035, 1036, 1037 and 1052 are imaging programs with L2 products and no L4/L3 products, and 1092 has detector catalogues (1,872) with no L3 or sky-cell products. Whether these are pending processing or intentional cannot be told from the listing.
3. Program 1008 has 227 (cell, filter) combinations with an association file but no coadd (671 more association files than coadds; no coadd-only cells). Programs 1009, 1043 and 1087 each have one extra association file for an existing cell, and 1055 has 31 extra association files over 9 cells, with identical distinct cell sets.
4. The three DARK-only programs (1025: 104 visits, 1039: 617, 1051: 24 in keys) are absent from the local visit index, so their observation ranges are not covered by any local index used here.

## Sky area: deliberately not claimed

Summing exposure footprints would double-count overlaps, and a unique area needs a spherical union over all dithered exposures. As a method diagnostic only, one _wcs.asdf per program was sampled for 1018, 1049 and 1062: each s_region is a four-vertex polygon whose spherical area is 0.01536 square degrees for a single detector, as expected from the detector geometry. That validates the footprint parsing at detector scale; no program or release area is stated anywhere in this entry or its tables.

## Limitations and failures

- Counts are of files in the listing, taken at face value: a listed file is counted whether or not its contents were inspected. Only three _wcs.asdf headers were opened (the area diagnostic above).
- Set identity between L4 sky-cell catalogues and L3 coadds is proven at count level for all programs and at set level for program 1008 only.
- The load gate aborted the grep recount twice (loads 35.32 and 27.36) before it ran cleanly at 24.35; an earlier amended rerun of the main parse was launched in a command that printed load 33.12 without enforcing the gate. Both are recorded in the attached rules/notes; neither affects any count (the recount is the independent check on the parse).
- Latent-image test: not applicable. No source is claimed from any single date or exposure; this is a file-count audit of multi-visit products.
- Not checked: the cause of the zero-L3 imaging programs; DARK-program observation dates (would need per-exposure headers); contents of any _cal, _cat or coadd file.

## Reproducibility

The attached bundle contains the frozen rules with their dated amendment, the seven pipeline scripts, run_all.sh, and the reduced tables (per-program table, per-filter table, cross-check table, grep recount, _wcs sample and the full anomalies list). The scripts rebuild every number from the cached key listing and the two local indexes; no bucket re-listing is needed or performed.
"""
# fix accidental placeholder text
entry=entry.replace("530? no: per-program sum in attached per_program_table.md; every exposure base has exactly 18 detectors","Per-program sum in attached per_program_table.md; every exposure base has exactly 18 detectors")
open(f"{OUT}/{ID}.md","w").write(entry)
print("wrote", f"{OUT}/{ID}.md", len(entry), "short_len", len(short))
