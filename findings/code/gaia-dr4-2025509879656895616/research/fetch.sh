#!/bin/bash
# Retry Gaia DR4 data-server epoch downloads for Gaia DR4 2025509879656895616.
# Usage: fetch.sh <cache-dir> [minutes, default 90]
# Writes <cache>/<RETRIEVAL_TYPE>_2025509879656895616.zip and a log; keeps the cache outside Git.
OUT=$1
MIN=${2:-90}
SID=2025509879656895616
mkdir -p "$OUT"
LOG=$OUT/fetch.log
deadline=$(( $(date +%s) + MIN * 60 ))
pause=30
while :; do
  pending=0
  for rt in ${RTYPES:-EPOCH_PARAMETERS_RVS_SINGLE EPOCH_ASTROMETRY EPOCH_PHOTOMETRY}; do
    f=$OUT/${rt}_${SID}.zip
    [ -s "$f" ] && continue
    pending=1
    code=$(curl -sS -m 180 -o "$f.part" -w '%{http_code}' -X POST https://gea.esac.esa.int/data-server/data \
      --data-urlencode "RETRIEVAL_TYPE=$rt" --data-urlencode "ID=$SID" --data-urlencode "RELEASE=Gaia DR4" \
      --data-urlencode "DATA_STRUCTURE=DATAMODEL_GAIA" --data-urlencode "FORMAT=csv" \
      --data-urlencode "USE_ZIP_ALWAYS=true" --data-urlencode "VALID_DATA=false" 2>>"$LOG")
    sz=$(stat -c %s "$f.part" 2>/dev/null || echo 0)
    if [ "$code" = 200 ] && [ "$sz" -gt 0 ] && python3 -I -c "import sys,zipfile; sys.exit(zipfile.ZipFile(sys.argv[1]).testzip() is not None)" "$f.part" 2>/dev/null; then
      mv "$f.part" "$f"; echo "$(date -u +%FT%TZ) OK $rt $sz bytes $(sha256sum "$f" | cut -c1-64)" >>"$LOG"
    else
      rm -f "$f.part"; echo "$(date -u +%FT%TZ) FAIL $rt http=$code size=$sz" >>"$LOG"
    fi
  done
  [ $pending = 0 ] && { echo "$(date -u +%FT%TZ) ALL DONE" >>"$LOG"; exit 0; }
  [ "$(date +%s)" -gt $deadline ] && { echo "$(date -u +%FT%TZ) GAVE UP after $MIN min" >>"$LOG"; exit 1; }
  sleep $pause; pause=$(( pause < 180 ? pause * 3 / 2 : 180 ))
done
