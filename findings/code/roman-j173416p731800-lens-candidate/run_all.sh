#!/bin/bash
# Strong-lens search in Roman L3 sky-cell coadds. Run from the project root. Rules: work/lens/RULES_2026-12-11.md
# Worker cap: 3 processes at first, 6 from 2026-12-12 and only while the 1-minute load (cut -d' ' -f1 /proc/loadavg) is below 50;
# every script sets the single-thread variables itself before importing numpy.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"; N="nice -n 19 ionice -c3"

# 0. inventories (small _asn.json files only)
$N $PY code/lens/01_cells.py 1049 1062 1088 1084 1089 1096 1042
#    1084: work/lens/cells_1084.csv was then replaced by the visit plan (see RULES, "field plan for program 1084");
#    the full inventory is cells_1084_all.csv. 1049: work/lens/cells_1049_use.txt lists the cells searched.

# 1. known lenses in COSMOS (Faure 2008 from the IDIA VizieR mirror, COWLS and lenscat from GitHub, saved in work/lens/known/)
$PY code/lens/05_known.py

# 2. stage A: stack visit coadds, detect targets, save cutouts (data blocks only, HTTP range requests)
$N $PY code/lens/02_extract.py 1049 f158 f158,f062 0 1
LENS_MAGLIM=20.5 LENS_CONCMAX=0.55 LENS_CONCMIN=0.12 $N $PY code/lens/02_extract.py 1084 f158 f158,f129,f106,f087 0 1
#    (several workers: <i> <n> split the cell list; LENS_REVERSE=1 walks it backwards; outputs are skip-if-exists)

# 3. stage B: score (real, Q, R, X modes), merge, cut flow and controls
for P in 1049 1084; do
  for i in 0 1 2; do $N $PY code/lens/03_score.py $P $i 3 & done; wait
done
$PY code/lens/03b_merge.py 1049 work/lens/known/known_cosmos.csv
$PY code/lens/03b_merge.py 1084

# 4. injections (control I); the third argument is the seed, the fourth the number of passing cutouts kept for viewing
$N $PY code/lens/04_inject.py 1049 3000 1 60
$N $PY code/lens/04_inject.py 1084 3000 1 60
$N $PY code/lens/04_inject.py 1084 3000 2 0     # second seed, machine stage only (after the viewing list was built)

# 5. blind viewing list and sheets; grades are written by hand to work/lens/view/<prog>/grades_pass1.csv BEFORE key.csv is read
$PY code/lens/06_viewlist.py 1049 20261211 300
$PY code/lens/06_viewlist.py 1084 20261211 300
#    second pass, still blind: enlarged strips of everything graded C or better in pass 1; grades to grades_pass2.csv
$PY code/lens/07b_pass2.py 1049
$PY code/lens/07b_pass2.py 1084
#    unblinding and tables (only after both grade files exist)
$PY code/lens/10_unblind.py 1049
$PY code/lens/10_unblind.py 1084

# 6. survivors: lens model, catalogue checks
#    code/lens/09_model.py "<x1,y1;x2,y2>" <q> <pa_deg> <zl>
#    code/lens/08_checks.py <csv id,ra,dec> <out_prefix> 10
#    .venv/bin/python code/skydex/build_index.py ; code/skydex/match.py --csv <csv> --radius 10

#    deep-field survivors (unblinded follow-up): enlarged dossiers with segment tables
#    $N $PY code/lens/07_dossier.py 1084 261p72x40y69 13 work/lens/cand/pfac_A1.png 3      (also B1..B4, see the report)
#    $PY code/lens/09_model.py "1.41,0.75;-0.70,-0.69" 0.90 -62.9 0.775
#    $PY code/lens/08_checks.py work/lens/checks/pfac_surv.csv work/lens/checks/pfac_surv 10
#    cutouts and tables of the draft entry, and the check in an independent program (1088, F106) of the same sky cell
$N $PY code/lens/11_assets.py 1084 261p72x40y69 13 skydex/lens/j1734p7318 j1734 "4:arc,2:counter-image"
$N $PY code/lens/12_indep.py 1084 261p72x40y69 13 1088 f106 3 work/lens/cand/pfac_A1_indep1088 "4:arc,2:counter-image"
$PY code/lens/13_draft_tables.py

# 7. positive control in program 1062 (two cells holding a published Skydex candidate and a lenscat lens); scored, not viewed
#    printf "057m50x35y58\n057m50x42y51\n" > work/lens/cells_1062_use.txt
$N $PY code/lens/02_extract.py 1062 f158 f158,f062 0 1
$N $PY code/lens/03_score.py 1062 0 1
$PY code/lens/03b_merge.py 1062

# development (aggregate tables used to design amendment 5; see RULES): code/lens/dev_tables.py 14 4 v3
