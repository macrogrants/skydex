#!/bin/sh
# Gated launcher: start only while 1-min load <27 (nothing at >=32).
# Usage: run_gated.sh <logfile> <cmd...>
LOG=$1; shift
L=$(cut -d" " -f1 /proc/loadavg)
echo "gate check load=$L cmd=$*" >> "$LOG"
awk "BEGIN{exit !($L < 27)}" || { echo "GATE_BLOCK load=$L" >> "$LOG"; exit 9; }
nice -n 19 ionice -c3 "$@" >> "$LOG" 2>&1
