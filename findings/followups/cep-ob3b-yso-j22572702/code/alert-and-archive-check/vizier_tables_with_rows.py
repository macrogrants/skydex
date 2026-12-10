"""List VizieR tables that returned >=1 data row in an asu-tsv all-catalogue cone dump.
Usage: python3 -I vizier_tables_with_rows.py <dump.tsv>"""
import sys, re
name = title = None; hdr = 0; rows = 0; out = []
def flush():
    if name and rows > 0: out.append((name, rows, title))
for line in open(sys.argv[1], errors="replace"):
    line = line.rstrip("\n")
    if line.startswith("#Name:"):
        flush(); name = line[6:].strip(); title = ""; hdr = 0; rows = 0
    elif line.startswith("#Title:"): title = line[7:].strip()
    elif line.startswith("#") or not line.strip(): continue
    else:
        hdr += 1
        if hdr > 3: rows += 1        # column names, units, dashes, then data
flush()
for n, r, t in out: print(f"{n}\t{r}\t{t[:110]}")
print("tables with rows:", len(out), file=sys.stderr)
