#!/bin/sh
set -eu
cd "$(dirname "$0")"
cc -O3 -shared -fPIC gravity.c -o gravity.so -lm
trap 'rm -f gravity.so' EXIT
for candidate in 86a OH-9682 H501461
do
    echo "$candidate"
    python3 verify_orbit.py "$1" "$candidate"
done
