#!/bin/sh
# muse_icl pipeline. Run from project root. Launch each worker only while
# 1-min load < 26 (checked by coordinator between stages); max 2 workers.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
nice -n 19 ionice -c3 $P code/muse_icl/01_setup2.py
for prog in 1061 1084 1062 1049; do
  nice -n 19 ionice -c3 $P code/muse_icl/02_mosaic.py $prog f158
  nice -n 19 ionice -c3 $P code/muse_icl/04_profiles.py $prog f158
  nice -n 19 ionice -c3 $P code/muse_icl/03_inject.py $prog
done
# Second filter (Abell + F158-positive clusters from cluster_prelim_*.csv):
nice -n 19 ionice -c3 $P code/muse_icl/02_mosaic.py 1061 second "Abell3128"
nice -n 19 ionice -c3 $P code/muse_icl/04_profiles.py 1061 second
nice -n 19 ionice -c3 $P code/muse_icl/02_mosaic.py 1062 second "1062_NAME_RRB2014_RM_J035250.8-492809.2"
nice -n 19 ionice -c3 $P code/muse_icl/04_profiles.py 1062 second
nice -n 19 ionice -c3 $P code/muse_icl/02_mosaic.py 1084 second "1084_NSC_J173609+723758,1084_NSC_J174442+734146"
nice -n 19 ionice -c3 $P code/muse_icl/04_profiles.py 1084 second
nice -n 19 ionice -c3 $P code/muse_icl/02_mosaic.py 1049 second "1049_AK3_J095940.32+023112,1049_HIROCS_J100103.2+024546,1049_XMMXCS_J100012.3+021246.7,1049_[FGH2007]_84,1049_[KLI2012]_1340,1049_[KLI2012]_176,1049_[KLI2012]_490,1049_[KLI2012]_631,1049_[KLI2012]_9,1049_[KLI2012]_935"
nice -n 19 ionice -c3 $P code/muse_icl/04_profiles.py 1049 second
nice -n 19 ionice -c3 $P code/muse_icl/06_final.py
nice -n 19 ionice -c3 $P code/muse_icl/08_tables.py
nice -n 19 ionice -c3 $P code/muse_icl/07_make_entry.py
