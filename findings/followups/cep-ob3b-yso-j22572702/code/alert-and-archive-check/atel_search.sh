#!/bin/bash
# ATel keyword search (form at https://www.astronomerstelegram.org/?reconfigure), all telegrams 1997-2026.
# Usage: atel_search.sh <outdir> <Boolean Any|All> <keywords...>
out="$1"; bool="$2"; shift 2; kw="$*"
fn="$out/q_$(echo "$kw" | tr -c 'A-Za-z0-9+.' '_').html"
code=$(curl -sS -m 90 -A "Mozilla/5.0 (archive-check script)" -o "$fn" -w "%{http_code}" \
  --data-urlencode "ListCriteria=Archive" --data-urlencode "StartMonth=Jan" --data-urlencode "StartYear=1997" \
  --data-urlencode "EndMonth=Dec" --data-urlencode "EndYear=2026" --data-urlencode "KeySearch=Yes" \
  --data-urlencode "Boolean=$bool" --data-urlencode "Keywords=$kw" "https://www.astronomerstelegram.org")
# main result rows are <TD class="num">NNNN</TD>; the sidebar of recent telegrams uses class="rnum" and is ignored
ids=$(grep -o 'class="num" *>[0-9]*' "$fn" | grep -o '[0-9]*$' | sort -un | tr '\n' ' ')
n=$(echo $ids | wc -w | tr -d ' ')
echo "$(date -u +%FT%TZ) | http=$code | bytes=$(wc -c <"$fn" | tr -d ' ') | bool=$bool | kw=[$kw] | n_atel=$n | $ids"
