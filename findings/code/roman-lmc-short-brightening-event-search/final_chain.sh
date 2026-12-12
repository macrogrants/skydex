#!/bin/sh
# Everything after the 36 search sets are done, up to the verdicts (sections 3, 5 and 6 of run_all.sh in one go,
# stopping at the first failure).  Started once through gated_queue.py; logs in work/lmcshort/results/chain_*.log.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python -W ignore"; R=work/lmcshort/results; V=work/lmcshort/vet
n=$(ls work/lmcshort/search | grep -c '\.done'); [ "$n" -eq 36 ] || { echo "only $n of 36 search sets are done"; exit 1; }
step() { echo "$(date -u +%H:%M:%S) $1"; }
step select;      $PY code/lmcshort/04_select.py > $R/chain_04_select.log 2>&1
step efficiency;  $PY code/lmcshort/05_efficiency.py > $R/chain_05_efficiency.log 2>&1
step lists;       $PY code/lmcshort/10_candidates.py lists > $R/chain_10_lists.log 2>&1
( cd work/lmcshort/search_logs && for f in *.log; do echo "$f: $(grep -h 'finished' $f | tail -n 1)"; done ) > $R/search_sets.txt
step "vet survivors"; $PY code/lmcshort/07_vet.py --list $R/vetlist_E.csv --label E --threads 5 > $V/07_vet_E.log 2>&1
step "V6 check";  $PY code/lmcshort/07c_v6_check.py --label E --list $R/vetlist_E.csv > $R/chain_07c_E.log 2>&1
step latent;      $PY code/lmcshort/latent.py --list $R/latent_input.csv --label E > $R/chain_latent_E.log 2>&1
step "Skydex index"; .venv/bin/python code/skydex/build_index.py > $R/chain_skydex_index.log 2>&1 || echo "index rebuild failed; the index of the last successful build is used"
step crossmatch;  $PY code/lmcshort/08_crossmatch.py --list $R/xmatch_input.csv --out $R/xmatch > $R/chain_08_crossmatch.log 2>&1
step "event lists"; $PY code/lmcshort/08b_event_lists.py --list $R/xmatch_input.csv > $R/chain_08b_event_lists.log 2>&1
step "TNS mirror"; { echo "control (must return AT 2026amvp):"; .venv/bin/python code/skydex/tns_mirror.py cone 263.03981 73.05540 10; echo; echo "survivor positions, 5 arcsec:"; .venv/bin/python code/skydex/tns_mirror.py csv $R/xmatch_input.csv ra dec name 5; } > $R/tns_mirror_check.txt 2>&1
grep -q "2026amvp" $R/tns_mirror_check.txt || { echo "TNS mirror control failed"; exit 1; }
step "verdict (first pass)"; $PY code/lmcshort/10_candidates.py verdict > $R/chain_10_verdict.log 2>&1
step "vet inverted sample"; $PY code/lmcshort/07_vet.py --list $R/vetlist_inv_sample.csv --label inv --sign -1 --threads 5 > $V/07_vet_inv.log 2>&1
$PY code/lmcshort/07c_v6_check.py --label inv --sign -1 --list $R/vetlist_inv_sample.csv > $R/chain_07c_inv.log 2>&1
step "chain finished"
