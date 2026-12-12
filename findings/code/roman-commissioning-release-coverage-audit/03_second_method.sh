#!/bin/sh
# Independent second method: shell grep -c per program vs python counts (RULES 5c: 1018,1049,1062,1084)
set -e
LOAD=$(cut -d" " -f1 /proc/loadavg)
echo "load1=$LOAD"
awk -v l="$LOAD" "BEGIN{exit !(l<27)}" || { echo "LOAD GATE FAIL >=27, abort"; exit 1; }
cd the project root
OUT=work/muse_coverage/second_method.csv
echo "program,method,metric,count" > $OUT
for P in 1018 1049 1062 1084; do
  echo "prog $P"
  C1=$(nice -n 19 ionice -c3 grep "/$P/L2/" data/index/keys.tsv | nice -n 19 ionice -c3 grep -c "_cal\.asdf")
  C2=$(nice -n 19 ionice -c3 grep "/$P/L4/" data/index/keys.tsv | nice -n 19 ionice -c3 grep -c -E "_wfi[0-9]+_[a-z0-9]+_cat\.parquet")
  C3=$(nice -n 19 ionice -c3 grep "/$P/L3/" data/index/keys.tsv | nice -n 19 ionice -c3 grep -c "_coadd\.asdf")
  C4=$(nice -n 19 ionice -c3 grep "/$P/L3/" data/index/keys.tsv | nice -n 19 ionice -c3 grep -c "_asn\.json")
  C5=$(nice -n 19 ionice -c3 grep "/$P/L4/" data/index/keys.tsv | nice -n 19 ionice -c3 grep -c -E "_p_v[0-9]+_[0-9]+[mp][0-9]+x[0-9]+y[0-9]+_[a-z0-9]+_cat\.parquet")
  echo "$P,grep,L2_cal_files,$C1" >> $OUT
  echo "$P,grep,L4_cat_detexp_files,$C2" >> $OUT
  echo "$P,grep,L3_coadd_files,$C3" >> $OUT
  echo "$P,grep,L3_asn_files,$C4" >> $OUT
  echo "$P,grep,L4_cell_cat_files,$C5" >> $OUT
done
cat $OUT
