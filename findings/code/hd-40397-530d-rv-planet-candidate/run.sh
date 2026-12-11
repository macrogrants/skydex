#!/bin/sh
# Rebuild every number in the HD 40397 finding from the nightly-binned public RVs in hd40397_rv_nightly.csv.
# Needs Python >= 3.11 with numpy scipy pandas astropy celerite2 dynesty matplotlib. About 10 minutes on one core.
# Results go to ./work (compare with ./results).
set -e
cd "$(dirname "$0")"
export HZP_ROOT="$PWD/work" OMP_NUM_THREADS=1
SID=3022685626580347392   # Gaia DR3 source_id of HD 40397 A
mkdir -p work/stars work/search work/vet
cp hd40397_rv_nightly.csv work/stars/$SID.csv
python3 -c "from hzp.search import run_one; print(run_one(($SID, False, 0)))"          # blind search -> work/search/
python3 -c "from hzp.vet import vet; print(vet($SID, 1, None)['pass'])"                 # activity, GP, alias, split checks -> work/vet/
python3 -m hzp.dossier $SID 1 HD40397_530d                                              # figure + dynesty -> work/dossier/
python3 -m hzp.robust  $SID 1 HD40397_530d                                              # epoch splits, window, injections -> work/dossier/
# Full pipeline from the public catalogues (all 678 stars within 30 pc; several hours, ~2 GB):
#   python3 -m hzp.fetch; python3 -m hzp.fetch_chunks; python3 -m hzp.fetch_gaps; python3 -m hzp.fetch_carmenes
#   python3 -m hzp.gaia_nearby; python3 -c "from hzp.data import build_sample; build_sample()"
#   python3 -m hzp.search; python3 -m hzp.altcheck   # independent-reduction re-search (HARPS DRS, CLS HIRES)
