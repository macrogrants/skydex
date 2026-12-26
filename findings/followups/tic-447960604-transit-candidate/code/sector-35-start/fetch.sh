#!/bin/bash
# Downloads the public TESS cut-outs (61 x 61 pixels, seven sectors, about 3 GB in all) from MAST TESScut into work/sNN/.
# Sector 111 is not used here, and sector 112 was not requested.
mkdir -p work && cd work || exit 1
for s in 8 9 35 36 62 89 110; do
  ls s$s/*.fits >/dev/null 2>&1 && continue
  mkdir -p s$s
  curl -sSL --max-time 1500 -o s$s/c.zip "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=136.07167&dec=-42.97414&y=61&x=61&units=px&sector=$s" && unzip -o -q s$s/c.zip -d s$s && rm s$s/c.zip
  sleep 2
done
