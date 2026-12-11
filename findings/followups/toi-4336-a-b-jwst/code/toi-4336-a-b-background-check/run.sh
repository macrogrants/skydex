#!/bin/sh
# Rebuild every number in this follow-up from public JWST files.
# Needs: Python 3.12 with numpy, scipy, astropy, batman-package, emcee, setuptools.
# Space: about 12 GB in $SPECTRA_DATA (default ~/data/spectra). Time: several CPU-hours (A1_PROCS workers).
set -e
cd "$(dirname "$0")"
D=${SPECTRA_DATA:-$HOME/data/spectra}; export SPECTRA_DATA=$D
PY=${PY:-python3}; export A1_PROCS=${A1_PROCS:-2}
segs="seg001 seg002 seg003"

# 1. Downloads (public STScI S3 mirror of MAST)
f=""; for s in $segs; do for d in nrs1 nrs2; do for p in x1dints calints; do f="$f jw04711002001_04101_00001-${s}_${d}_${p}.fits"; done; done; done
$PY -I s3get.py "$D/raw/toi4336" $f
f=""; for s in $segs; do for d in nrs1 nrs2; do f="$f jw01366003001_04101_00001-${s}_${d}_x1dints.fits"; done; done
$PY -I s3get.py "$D/raw/w39" $f
f=""; for s in seg001 seg002; do for d in nrs1 nrs2; do f="$f jw02722001001_04102_00001-${s}_${d}_x1dints.fits"; done; done
$PY -I s3get.py "$D/raw/k218" $f
f=""; for s in $segs; do for d in nrs1 nrs2; do f="$f jw02372006001_04102_00001-${s}_${d}_x1dints.fits"; done; done
$PY -I s3get.py "$D/raw/k218-2372o006" $f

# 2. Pre-registered reductions (PREREG.md, A1)
$PY -I a1.py toi4336 x1d                    # reduction A: STScI x1dints        -> a1/toi4336-x1d.json
$PY -I extract.py toi4336 nrs1              # reduction B: own box extraction
$PY -I extract.py toi4336 nrs2
$PY -I a1.py toi4336 own                    #                                    -> a1/toi4336-own.json

# 3. Controls
$PY -I a1.py w39 x1d --quick                # WASP-39 b CO2 known answer         -> a1/w39-x1d-quick.json
$PY -I a1.py k218@k218 x1d                  # K2-18 b CH4, GO 2722               -> a1/k218@k218-x1d.json
$PY -I a1.py k218@k218-2372o006 x1d         # K2-18 b CH4, GO 2372 obs 006
$PY -I a1.py k218co2@k218-2372o006 x1d      # K2-18 b CO2, GO 2372 obs 006

# 4. Post-hoc diagnostics (run after the verdict numbers were frozen). NRS1 re-extracted; NRS2 as in B.
for v in "h2 2 0" "h3 3 0" "h4nob 4 1"; do
  set -- $v
  if [ "$3" = 1 ]; then EX_NOBKG=1 EX_HALF=$2 EX_TAG=-$1 $PY -I extract.py toi4336 nrs1
  else EX_HALF=$2 EX_TAG=-$1 $PY -I extract.py toi4336 nrs1; fi
  cp "$D/reduced/toi4336-own-nrs2.npz" "$D/reduced/toi4336-own-$1-nrs2.npz"
  A1_OWNTAG=-$1 $PY -I a1.py toi4336 own --quick   # -> a1/toi4336-own-$1-quick.json
done
$PY -I optext.py toi4336 nrs1               # reduction C: optimal extraction with a joint background term
$PY -I optext.py toi4336 nrs2
A1_OWNTAG=C $PY -I a1.py toi4336 own        #                                    -> a1/toi4336-ownC.json
echo "done: results in $D/a1"
