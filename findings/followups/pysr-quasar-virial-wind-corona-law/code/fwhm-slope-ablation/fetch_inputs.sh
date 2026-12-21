#!/bin/sh
# Downloads the six VizieR tables that the finding's fetch_catalogs.py and build_and_benchmark.py expect in data/.
# usage: sh fetch_inputs.sh <finding code folder>/data
set -e; mkdir -p "$1/clean"; B="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
get() { curl -sf --retry 3 -A "Mozilla/5.0" "$B?-source=$1&-out.max=unlimited&-out.all" -o "$2"; echo "$2 $(wc -l < "$2") lines"; }
get "J/A%2BA/642/A150" "$1/lusso2020.tsv"; get "J/A%2BA/655/A109" "$1/bisogni2021.tsv"; get "J/MNRAS/492/719" "$1/timlin2020.tsv"
get "J/ApJ/931/154" "$1/rivera2022.tsv"; get "J/A%2BA/661/A5/table1" "$1/efeds_agn.tsv"; get "J/A%2BA/661/A5/table2" "$1/efeds_t2.tsv"
