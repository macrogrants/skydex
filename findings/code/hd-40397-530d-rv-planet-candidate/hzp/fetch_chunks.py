"""Fetch a large VizieR table in recno chunks. The CfA mirror silently truncates big responses, so each
chunk is checked against its expected recno range and missing ranges are re-fetched in smaller pieces."""
import sys, time, urllib.parse, urllib.request
from pathlib import Path
from .data import RAW
M = "https://vizier.cfa.harvard.edu/viz-bin"


def get(src, lo, hi):
    q = urllib.parse.urlencode({"-source": src, "-out.max": "unlimited", "-out.all": "1", "-out.form": "|", "recno": f"{lo}..{hi}"})
    txt = urllib.request.urlopen(f"{M}/asu-tsv?{q}", timeout=1200).read().decode()
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    if len(lines) < 3:
        return None, {}
    h = lines[0]
    rows = {}
    for l in lines[3:]:
        try:
            rows[int(l.split("|")[0])] = l
        except ValueError:
            pass
    return h, rows


def run(name, src, total, step=8000):
    out = RAW / f"{name}.psv"
    header, rows = None, {}
    if out.exists():
        ls = out.read_text().splitlines()
        header = ls[0]
        rows = {int(l.split("|")[0]): l for l in ls[1:] if l.strip()}
    todo = [(lo, min(lo + step - 1, total)) for lo in range(1, total + 1, step)]
    while todo:
        lo, hi = todo.pop(0)
        need = [r for r in range(lo, hi + 1) if r not in rows]
        if not need:
            continue
        lo, hi = need[0], need[-1]
        h, got = get(src, lo, hi)
        if h:
            header = header or h
        rows.update(got)
        miss = [r for r in range(lo, hi + 1) if r not in rows]
        print(f"{lo}..{hi}: got {len(got)}, still missing {len(miss)}", flush=True)
        if miss and len(got) > 0 and hi - lo > 500:
            m0 = miss[0]
            todo.insert(0, (m0, hi))
        elif miss and len(got) == 0 and hi - lo > 500:
            mid = (lo + hi) // 2
            todo[:0] = [(lo, mid), (mid + 1, hi)]
    out.write_text(header + "\n" + "\n".join(rows[k] for k in sorted(rows)) + "\n")
    print(f"{name}: {len(rows)} rows (max recno {max(rows)}) -> {out}")


TABLES = {"rvbank2_rv": ("J/A+A/683/A125/table4", 252615), "teklu_hires_rv": ("J/A+A/702/A68/tablea1", 79000)}

if __name__ == "__main__":
    for n in sys.argv[1:] or TABLES:
        run(n, *TABLES[n])
