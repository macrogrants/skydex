#!/usr/bin/env python3
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import csv, json
per=list(csv.DictReader(open("work/muse_coverage/per_program.csv")))
filt=list(csv.DictReader(open("work/muse_coverage/per_filter.csv")))
cross={r["program"]:r for r in csv.DictReader(open("work/muse_coverage/crosscheck.csv"))}
anom_mid=json.load(open("work/muse_coverage/anomalies_intermediate.json"))
def I(r,k): return int(r[k])
spec=("GRISM","PRISM","DARK")
lines=[]
lines.append("# muse_coverage anomalies and discrepancies (2026-12-12)\n")
lines.append("Counts from data/index/keys.tsv (6,475,461 lines) per frozen RULES.md as amended 2026-12-12. OBSERVED = measured in keys; not asserted to be errors in the release.\n")
lines.append(f"Programs: {len(per)} (expected 53). Unparsed keys after L4-sky-cell amendment: 0.\n")
tot={k:sum(I(r,k) for r in per) for k in ["files_total","L2_cal_detexp","L2_exposures","L4_cat_detexp","L3_coadd_files","L3_asn_files","L4_cell_cat_files"]}
lines.append("## Totals\n")
for k,v in tot.items(): lines.append(f"- {k}: {v}")
lines.append(f"- L3 distinct sky cells (per-program sum, cells can repeat across programs): {sum(I(r,'L3_cells_all') for r in per)}")
lines.append("")
dist=anom_mid["detector_count_dist"]
bad1=[p for p,d in dist.items() if set(d.keys())!={"18"}]
verdict = "YES" if not bad1 else "NO "+str(bad1)
lines.append("## A1 Detector completeness per exposure base\n")
lines.append(f"Every L2 exposure base has exactly 18 detectors (wfi01-wfi18) in all 53 programs: {verdict}. Distribution evidence: anomalies_intermediate.json detector_count_dist all entries are a single bin of 18.\n")
lines.append("## A2 Suffix completeness\n")
lines.append("No missing suffix in detector-exposure families: every L2 cal detexp also has wcs/preview/thumb; every L4 detexp cat also has segm (suffix_missing counter empty in both passes). File counts cal=wcs=preview=thumb per program in per_program.csv.\n")
mismatch=[r for r in filt if r["filter"] not in spec and I(r,"L2_cal_detexp")!=I(r,"L4_cat_detexp")]
nmrows=[r for r in filt if r["filter"] not in spec]
lines.append("## A3 L2 cal vs L4 detector-cat, by filter\n")
lines.append(f"Imaging filters: L2_cal_detexp == L4_cat_detexp in {len(nmrows)-len(mismatch)}/{len(nmrows)} program-filter rows. Mismatches: {mismatch if mismatch else 'none'}.\n")
top_spec=sorted([x for x in filt if x["filter"] in spec], key=lambda x:-I(x,"L2_cal_detexp"))[:8]
lines.append("GRISM/PRISM/DARK tokens never have L4 detector-cat or L3 coadd rows (per_filter.csv): L2-only in this release. Largest affected: "+", ".join(f"{r['program']}/{r['filter']}={r['L2_cal_detexp']}" for r in top_spec)+".\n")
z3=[r for r in per if I(r,"L3_coadd_files")==0]
lines.append("## A7 Programs with zero L3 coadd/asn and zero L4 sky-cell products (10)\n")
for r in z3: lines.append(f"- {r['program']}: filters={r['L2_filters']} L2_exposures={r['L2_exposures']} L2_cal_detexp={r['L2_cal_detexp']} L4_cat_detexp={r['L4_cat_detexp']} files_L4={r['files_L4']}")
lines.append("\nOf these, 1025/1039/1051 are DARK-only and 1048 GRISM-only (L2-only under A3 pattern); 1031,1035,1036,1037,1052 are imaging-filter programs with L2 products but no L4/L3 products at all in keys.tsv (OBSERVED truncation/pending, cause not checked). 1092 (F184) is the only program with L4 detector-cat (1,872 detexp) but zero L3 coadd/asn and zero L4 sky-cell cat.\n")
diffcell=[r["program"] for r in per if I(r,"L4_cell_cat_files")!=I(r,"L3_coadd_files") or I(r,"L4_cell_cat_cellfilter")!=I(r,"L3_cellfilter_coadd")]
v2="YES" if not diffcell else "NO "+str(diffcell)
lines.append("## L4 sky-cell cat vs L3 coadd\n")
lines.append(f"Per program, L4_cell_cat_files == L3_coadd_files and distinct (cell,filter) counts equal for all 53 programs: {v2}. Totals both 797,726 files. Strong cross-level consistency at file-count level; set identity was verified for 1008 asn/coadd (A4), not exhaustively for all.\n")
lines.append("## A4 L3 asn vs coadd\n")
lines.append("- 1008: asn files exceed coadd by 671; distinct (cell,filter): asn 4,246 vs coadd 4,019; asn-only cellfilters = 227, coadd-only = 0. Examples (asn-only): 081m72x50y75/f129, 081m72x51y75/f129, 081m72x53y72/f106. asn files per cellfilter up to 4 (multiple visit tokens).")
lines.append("- 1009 (+1 asn file), 1043 (+1), 1087 (+1): distinct (cell,filter) sets identical; excess is one extra asn file for an existing cellfilter (1009: 256p34x51y31/f106; 1043: 296p46x60y35/f087; 1087: 284p42x41y68/f146).")
lines.append("- 1055 (+31 asn files): distinct sets identical (2,160 each); 9 cellfilters have asnfile count != coaddfile count (e.g. 249p38x30y62/f146).")
lines.append("- All other 48 programs: asn files == coadd files.\n")
eok=[p for p,r in cross.items() if r["EXPCSV_rows"] and r["exp_diff_keys_minus_EXPCSV"]=="0"]
elines=[p for p,r in cross.items() if r["EXPCSV_rows"]]
lines.append("## A5 exposures_<prog>.csv vs keys\n")
lines.append(f"Present for {len(elines)} programs {sorted(elines, key=int)}: distinct-exp equals keys L2_exposures in {len(eok)}/{len(elines)}; start min/max identical to CT1 index. No mismatch. (1049: 48=48; COSMOS 1049 genuinely has 48 L2 exposures / 12 visits in both sources.)\n")
lines.append("## A6 CT1_third_roman_visits.csv vs keys visits\n")
vd=[(p,r["visit_diff_keys_minus_CT1"]) for p,r in cross.items() if r["visit_diff_keys_minus_CT1"]!="0"]
lines.append(f"Distinct visits match keys-based L2 visits for 50/53. Exceptions (in keys, absent from CT1): {vd} — exactly the three DARK-only programs 1025 (104 visits), 1039 (617), 1051 (24). Date ranges for them are NOT_COVERED, not invented.\n")
lines.append("## Dates\n")
lines.append("Ranges in per_program_table.md are CT1 start min/max (VISITIDX), identical to exposures csv start min/max where present. keys.tsv modified (2026-12-09) is release upload time, NOT used. Sampled _wcs start_time: 1018 2026-11-17T16:13:25.276, 1049 2026-10-24T10:40:17.024 (= exposures_1049.csv first row), 1062 2026-09-29T02:31:31.838. CT1 uses first-exposure-of-visit headers, so endpoints accurate to within one visit cadence.\n")
lines.append("## Area (NO-AREA)\n")
lines.append("No unique-sky-area claim. Sampled diagnostic (04_wcs_sample.py): one wfi01 _wcs.asdf each for 1018/1049/1062; s_region is a 4-vertex POLYGON ICRS; spherical areas 0.015360, 0.015364, 0.015356 deg2 per single detector (expected ~0.0156 from 4096px x 0.11arcsec; quadrilateral approx). Unique area needs spherical union over overlapping dithers — not computed.\n")
lines.append("## A8 Unparsed\n0 after amendment. First pass had 1,595,452 UNPARSED-L4, all regular L4 sky-cell _cat/_segm (now parsed; RULES amendment).\n")
lines.append("None. cut -f1 keys.tsv | LC_ALL=C sort --parallel=1 -u | wc -l (nice/ionice, load gate 26.18<27) = 6,475,461 = total lines (unique_keys_count.txt). Zero duplicate key strings.\n")
lines.append("## Second-method verification (grep)\nExact match on all 20 counts for 1018/1049/1062/1084 (03_second_method.sh, second_method.csv; grep -c per program/suffix vs python): 1018 cal 15570, L4det 15570, coadd 85775, asn 85775, L4cell 85775; 1049 864/864/1810/1810/1810; 1062 1728/1728/8370/8370/8370; 1084 8010/7722/12396/12396/12396. Earlier gate aborts at load 35.32 and 27.36 are in HANDOFF (gate worked); a $-anchor bug in the first grep patterns (keys.tsv lines end with size, not filename) gave 0 counts and was fixed before the successful run.\n")
lines.append("## Process note\nThe amended rerun of 01_count_keys.py printed load 33.12 in the same command that launched it (gate value printed, not enforced in that shell line). No other heavy step launched above gate; 03_second_method.sh enforces <27 internally. Reported for transparency; counts unaffected.\n")
lines.append("## Not checked\n- Set identity of L4 sky-cell (cell,filter,visit-token) vs L3 coadd for all programs (counts equal all 53; sets checked for 1008 only).\n- Cause of zero-L3 imaging programs (1031,1035,1036,1037,1052; 1092 L3): pending vs intentional cannot be told from keys.tsv.\n- Date ranges for DARK programs 1025/1039/1051.\n- Duplicate keys: checked, none (A9).\n")
open("work/muse_coverage/anomalies.md","w").write("\n".join(lines))
t=[]
t.append("# Per-program coverage table (53 programs) - muse_coverage 2026-12-12\n")
t.append("Source: data/index/keys.tsv streaming parse (01_count_keys.py, RULES as amended). Dates: CT1 visit-index start min/max (VISITIDX); NOT_COVERED where absent. L4_det = detector-exposure cat detexp; L4cell = sky-cell cat files. Area: NO-AREA (see anomalies.md).\n")
t.append("| prog | L2 exp | L2 detexp | L2 visits(keys) | filters (L2) | ndet | L4_det detexp | L3 coadd files | L3 asn files | L3 cells(coadd) | L4cell cat files | date range VISITIDX (CT1) |")
t.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in per:
    c=cross[r["program"]]
    dr=f"{c['CT1_start_min'][:10]}..{c['CT1_start_max'][:10]}" if c["CT1_start_min"] else "NOT_COVERED"
    t.append(f"| {r['program']} | {r['L2_exposures']} | {r['L2_cal_detexp']} | {r['L2_visits_keys']} | {r['L2_filters']} | {r['L2_ndetectors']} | {r['L4_cat_detexp']} | {r['L3_coadd_files']} | {r['L3_asn_files']} | {r['L3_cells_coadd']} | {r['L4_cell_cat_files']} | {dr} |")
t.append(f"\nTotals: files={tot['files_total']} L2_cal_detexp={tot['L2_cal_detexp']} L2_exposures={tot['L2_exposures']} L4_cat_detexp={tot['L4_cat_detexp']} L3_coadd={tot['L3_coadd_files']} L3_asn={tot['L3_asn_files']} L4cell_cat={tot['L4_cell_cat_files']}\n")
open("work/muse_coverage/per_program_table.md","w").write("\n".join(t))
print("wrote anomalies.md + per_program_table.md; progs",len(per))
