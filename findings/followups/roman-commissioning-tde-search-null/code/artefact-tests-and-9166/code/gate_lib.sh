# Sourced by every launcher of code/tde.  gate [margin]: returns when the 1-minute load is below LOADMAX and fewer than MAXW - margin of my
# python workers (any python process of code/tde) are running.  LOADMAX and MAXW are read from work/tde/gate.txt at every check, so a new
# machine ceiling needs one edit and no restart.  (2026-12-12 04:45 UTC ceiling: start only below load 27; nothing at 32 or above.)
gate() {
  local margin=${1:-0}
  while :; do
    . work/tde/gate.txt
    local l=$(cut -d' ' -f1 /proc/loadavg) n=$(pgrep -u $(id -u) -f "^[^ ]*python code/tde/" | wc -l)
    [ "$n" -lt $((MAXW - margin)) ] && awk "BEGIN{exit !($l < $LOADMAX)}" && break
    sleep 20
  done
}
