#!/bin/bash
# Fetch the public inputs: MPC observations and orbit of 2025 NM236, JPL DE440s, MPC observatory codes.
set -e
mkdir -p mpc data/ephem data/mpc fits runs
curl -s -X GET https://data.minorplanetcenter.net/api/get-obs -H "Content-Type: application/json" \
  -d '{"desigs":["2025 NM236"],"output_format":["ADES_DF"]}' -o mpc/2025_NM236_obs.json
curl -s -X GET https://data.minorplanetcenter.net/api/get-orb -H "Content-Type: application/json" \
  -d '{"desig":"2025 NM236"}' -o mpc/2025_NM236_orb.json
[ -f data/ephem/de440s.bsp ] || curl -s -o data/ephem/de440s.bsp https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp
[ -f data/mpc/ObsCodes.html ] || curl -s -o data/mpc/ObsCodes.html https://minorplanetcenter.net/iau/lists/ObsCodes.html
