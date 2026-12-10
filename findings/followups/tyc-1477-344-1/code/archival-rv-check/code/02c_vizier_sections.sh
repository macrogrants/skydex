#!/bin/bash
# VizieR (IDIA mirror) cone 3 arcsec, section by section: III (spectroscopic), V (combined), B (external/living catalogues: SB9, WDS, observatory logs)
# plus a short list of journal RV tables.  Journal ("J/") tables are NOT searched exhaustively.
OUT="$(dirname "$0")/../out/vizier_sec"; mkdir -p "$OUT"
q() { # name ra dec tag source
  f="$OUT/$1__$4.tsv"; [ -s "$f" ] && return
  curl -s -m 900 -A "archival-rv-check/1.0" -G "https://vizier.idia.ac.za/viz-bin/asu-tsv" --data-urlencode "-c=$2 $3" --data-urlencode "-c.rs=3" --data-urlencode "-out.max=50" --data-urlencode "-out.add=_r" --data-urlencode "-out.all" --data-urlencode "-source=$5" -o "$f" -w "$1 $4 %{http_code} %{size_download} %{time_total}\n"
  sleep 2
}
while read name ra dec; do
  q $name $ra $dec III "III/*"
  q $name $ra $dec V "V/*"
  q $name $ra $dec B "B/*"
  q $name $ra $dec Jsel "J/A+A/616/A7 J/ApJS/258/26 J/ApJS/245/34 J/AJ/160/120 J/A+A/552/A64 J/AJ/156/18 J/A+A/659/A95 J/MNRAS/506/150 J/ApJS/251/15 J/A+A/674/A34"
done <<LIST
gaia-bh1-control 262.17120 -0.58109
gaia-bh-4041396 265.862 -34.6132
gaia-dr4-5805568321200905728 249.0200447 -73.6468471
desi-2305843022006328308 180.1961692 78.7947139
hd-241325 77.9225486 31.6452033
tyc-1477-344-1 219.12307 15.95801
tyc-5538-1204-1 192.19809 -11.49642
LIST
echo ALLDONE
