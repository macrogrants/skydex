#!/bin/sh
# Follow-up work of 2026-12-12 on the diffuse-galaxy search: commands in the order they were run (from the project root).
# Rules: work/dwarfgal/RULES_followup_2026-12-12.md. Each worker ran under "nice -n 19 ionice -c3" through runq.py, which starts
# a job only while the 1-minute load is below the project gate (28, then 27) and fewer than 6 (later 4) of these workers run.
# The steps were run one at a time; this file was not executed end to end.
P=".venv/bin/python -W ignore"; D=code/dwarfgal; C="cand 1089 55.70085 -47.53943"
# --- item 1: fluctuation statistic and point sources of Roman J034248.2-473222 (search id N1433_r_0392)
$P $D/s00_fetch.py $C 03032001001001 05033001001001 03032001007001 05033001007001 03032001006001 05033001006001 03032001002001 05033001002001 03032001004001 05033001004001
for v in "f158 03032001001001" "f158 05033001001001" "f129 03032001007001" "f129 05033001007001" "f106 03032001006001" "f106 05033001006001"; do $P $D/s01_sbf.py cand $v 4.27 32 0.87; done
# Fornax dwarfs for calibration: label, position, Re and axis ratio from work/dwarfgal/sbf/calibrators.csv (program 1060, visit 01001001003001), e.g.
$P $D/s00_fetch.py cal0178 1060 50.97278 -36.92316 01001001003001 && $P $D/s01_sbf.py cal0178 f158 01001001003001 3.33 16 0.74
$P $D/s02_sbf_summary.py                       # table, calibration, combined values
$P $D/s05_points.py                            # first point-source count (no smooth-model control; superseded by s06)
$P $D/s06_points_control.py f158 40            # counts with smooth-model and red-giant-model controls, epoch test
$P $D/s06_points_control.py f129 40 ; $P $D/s06_points_control.py f184 40
for g in 2.25,0 0,2.25 2.25,2.25; do $P $D/s06_points_control.py f158 40 $g; done      # further comparison positions
$P $D/s00_fetch.py $C 03032001005001 05033001005001 03032001003001 05033001003001      # F062 and F087 cells
$P $D/s07_points_sed.py                        # colours of the sources
$P $D/s08_sbf_mock.py 16                       # fluctuation statistic of the red-giant model galaxies
# --- item 2: F213
$P $D/s03_f213.py ; $P $D/s04_f213_post.py
env A19_SUFFIX=_f213 $P $D/a19_coadd_vs_exposure.py N1433 1089 03032001004001 f213 N1433_r_0392 N1433_r_0234
env A19_SUFFIX=_f184 $P $D/a19_coadd_vs_exposure.py N1433 1089 03032001002001 f184 N1433_r_0392 N1433_r_0234
$P $D/s10_followup_fig.py ; $P $D/s11_make_followup.py
# --- item 3: further objects (rule O)
$P $D/a08_novelty.py C1061 work/dwarfgal/C1061/novelty_in.csv NGC1433 55.506354 -47.222014 ; $P $D/a08_novelty.py N1433 work/dwarfgal/N1433/novelty_in2.csv NGC1433 55.506354 -47.222014 _1204
for o in C1061_r_0830 C1061_r_0861; do $P $D/a14_candidate.py C1061 1061 $o 01001; done
env A14_HALF=60 $P $D/a14_candidate.py C1061 1061 C1061_r_1484 01001 ; $P $D/a14_candidate.py N1433 1089 N1433_r_1204 03032 05033
$P $D/a16_assets.py C1061_r_0861 work/dwarfgal/C1061/detail skydex/dwarfgal/roman-j033138-522330-lsb-galaxy-candidate 52.907861 -52.391586
$P $D/a21_make_entry_c1061.py
# --- item 4: host list, crowding, diffuse search in further fields (vetting cut signal-to-noise >= 10)
$P $D/a22_crowding.py ; $P $D/a03_known.py N300d N7145 P14125 N3213 P54545
for spec in "1089 03038001001001 N300d" "1089 03038001002001 N300d" "1020 05017001001001 N7145" "1020 05018001001001 N7145" "1062 02002001005002 P14125" "1062 02002001003002 P14125" \
            "1020 03004001005001 P54545" "1020 03004001004001 P54545" "1020 03002001005001 N3213" "1020 03002001004001 N3213"; do set -- $spec; $P $D/a02_process_cells.py $1 $2 $3 0 2; $P $D/a02_process_cells.py $1 $2 $3 1 2; done
sh $D/a23_field_chain.sh N300d 1089 03038001001001 f184 03038001002001 ; sh $D/a23_field_chain.sh N7145 1020 05017001001001 f184 05018001001001
sh $D/a23_field_chain.sh P14125 1062 02002001005002 f129 02002001003002 ; sh $D/a23_field_chain.sh P54545 1020 03004001005001 f129 03004001004001 ; sh $D/a23_field_chain.sh N3213 1020 03002001005001 f129 03002001004001
$P $D/a20_hostlist.py                          # host table with what was searched (status lines in work/dwarfgal/hosts/host_status.txt)
# --- staging (dry runs into a scratch copy of the Skydex repository, then: python3 scripts/check_finding.py --offline there)
# sh skydex/dwarfgal/stage_followup.sh <checkout> ; sh skydex/dwarfgal/stage_c1061.sh <checkout>
