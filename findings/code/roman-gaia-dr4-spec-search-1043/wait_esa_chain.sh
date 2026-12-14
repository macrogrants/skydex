#!/bin/sh
# Frozen-waiter path: single probe every 10 min (up to 24), then the gated chain.
# Probe = must-return control query on ESA sync, failing which Gaia@AIP async.
# Runs ON kurn. Log: work/muse_gaiadr41043spec/chain_wait.log
cd ~/sky || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
LOG=work/muse_gaiadr41043spec/chain_wait.log
echo "wait_tap start $(date -u +%FT%TZ)" >> $LOG
ok=0
for att in $(seq 1 24); do
  res=$(nice -n 19 ionice -c3 .venv/bin/python -c "
import sys; sys.path.insert(0,'code/muse_gaiadr41043spec')
import taplib
txt = taplib.tap(\"SELECT TOP 1 source_id FROM gaiadr4.gaia_source WHERE source_id=3836258810193119360\", tries=1)
print('OK' if txt and '3836258810193119360' in txt else 'BAD')
" 2>/dev/null)
  echo "probe $att $(date -u +%FT%TZ) $res" >> $LOG
  if [ "$res" = "OK" ]; then ok=1; break; fi
  sleep 600
done
if [ $ok -ne 1 ]; then echo "TAP_STILL_DOWN after probes (NOT CHECKED path stands)" >> $LOG; exit 4; fi
echo "TAP_UP $(date -u +%FT%TZ) running chain" >> $LOG
sh code/muse_gaiadr41043spec/run_all.sh >> $LOG 2>&1
echo "CHAIN rc=$? $(date -u +%FT%TZ)" >> $LOG
