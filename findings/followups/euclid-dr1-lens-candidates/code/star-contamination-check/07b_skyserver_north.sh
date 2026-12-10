#!/bin/bash
# SDSS DR19 SpecObjAll within 5" of the 7 northern pairs (the 15 southern pairs, Dec < -23, are outside SDSS),
# plus Q0957+561 as a positive control. SkyServer was intermittent on 2026-12-10 UT: up to 4 tries each.
OUT="$(dirname "$0")/../out/skyserver_dr19_north.txt"; : > "$OUT"
while read name ra dec; do
  Q="SELECT s.specObjID,s.ra,s.dec,s.z,s.class,s.zWarning,s.survey,s.plate,s.mjd,s.fiberID FROM dbo.fGetNearbySpecObjAllEq($ra,$dec,0.0833) n JOIN SpecObjAll s ON s.specObjID=n.specObjID"
  st=LOOKUP_FAILED
  for i in 1 2 3 4; do
    r=$(curl -sL -m 25 -A "Mozilla/5.0 (generic-archive-client)" -G "https://skyserver.sdss.org/dr19/SkyServerWS/SearchTools/SqlSearch" --data-urlencode "cmd=$Q" --data-urlencode "format=csv")
    if echo "$r" | grep -q "specObjID"; then n=$(echo "$r" | grep -c "^[0-9]"); st="OK rows=$n"; break; fi
    sleep 2
  done
  echo "$name $ra $dec $st" >> "$OUT"; echo "$r" | grep "^[0-9]" | sed "s/^/   $name /" >> "$OUT"
done <<LIST
VAL_Q0957+561 150.3368 55.8971
P564 274.212588 77.303542
P386 145.084229 66.42523
P566 274.446048 74.429952
P591 277.771619 56.643402
P462 200.327714 67.726685
P545 272.151668 76.131652
P540 270.488339 74.329246
LIST
