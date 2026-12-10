#!/bin/bash
# All-catalogue VizieR cone search (IDIA mirror; CDS Strasbourg offline 2026-12). radius 3 arcsec.
# usage: 02_vizier_allcat.sh  -> writes ../out/vizier_all/<name>.tsv
OUT="$(dirname "$0")/../out/vizier_all"; mkdir -p "$OUT"
while read name ra dec; do
  [ -s "$OUT/$name.tsv" ] && continue
  sgn="%2B"; d="$dec"; case "$dec" in -*) sgn="-"; d="${dec#-}";; esac
  curl -s -m 1500 -A "archival-rv-check/1.0" "https://vizier.idia.ac.za/viz-bin/asu-tsv?-c=${ra}%20${sgn}${d}&-c.rs=3&-out.max=50&-out.add=_r&-out.all" -o "$OUT/$name.tsv" -w "$name %{http_code} %{size_download} %{time_total}\n"
  sleep 3
done <<LIST
gaia-bh1-control 262.17120 -0.58109
hd-241325 77.9225486 31.6452033
tyc-1477-344-1 219.12307 15.95801
tyc-5538-1204-1 192.19809 -11.49642
gaia-bh-4041396 265.862 -34.6132
gaia-dr4-5805568321200905728 249.0200447 -73.6468471
desi-2305843022006328308 180.1961692 78.7947139
LIST
