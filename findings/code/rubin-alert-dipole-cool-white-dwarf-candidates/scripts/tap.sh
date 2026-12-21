#!/bin/bash
# usage: tap.sh URL FMTKEY "QUERY" out [tries]
n=${5:-5}
for k in $(seq 1 $n); do
  curl -s -m 240 "$1" --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode "$2=csv" --data-urlencode "QUERY=$3" > "$4.tmp"
  h=$(head -c 400 "$4.tmp")
  if [ -s "$4.tmp" ] && [[ "$h" != *"<"* ]] && [[ "$h" != *"ERROR"* ]] && [[ "$h" != *"Exception"* ]]; then mv "$4.tmp" "$4"; exit 0; fi
  sleep $((4*k))
done
echo "FAIL $4"; head -c 500 "$4.tmp"; echo; exit 1
