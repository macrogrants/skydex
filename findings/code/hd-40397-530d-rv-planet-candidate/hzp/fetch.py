"""Download public RV catalogues from VizieR (CfA mirror; CDS was unreachable 11 Dec 2026) into ~/data/hz-planets/raw.

Each table is saved as TSV with all columns. Re-running skips files that exist.
"""
import sys, time, urllib.parse, urllib.request
from pathlib import Path

from .data import RAW
MIRRORS = ["https://vizier.cfa.harvard.edu/viz-bin", "https://vizier.cds.unistra.fr/viz-bin"]
TABLES = {
    "rvbank2_stars": "J/A+A/683/A125/table1",   # Perdelwitz+2024 HARPS RVBank v2: targets
    "rvbank2_rv": "J/A+A/683/A125/table4",      # per-spectrum RVs + CRX, dLW, Halpha, FWHM, BIS, RHK
    "rvbank1_list": "J/A+A/636/A74/list",       # Trifonov+2020
    "cls_stars": "J/ApJS/255/8/table2",         # California Legacy Survey (Rosenthal+2021)
    "cls_rv": "J/ApJS/255/8/table6",
    "cls_planets": "J/ApJS/255/8/planets",
    "cls_fp": "J/ApJS/255/8/table7",            # signals attributed to activity / FP
    "hires_talor_stars": "J/MNRAS/484/L8/stars",
    "hires_talor_rv": "J/MNRAS/484/L8/table1",  # Butler+2017 HIRES corrected by Tal-Or+2019
    "hires_butler_signals": "J/AJ/153/208/table2",
    "carmenes_dr1_stars": "J/A+A/670/A139/table1",
}


def fetch(name, src):
    out = RAW / f"{name}.tsv"
    if out.exists() and out.stat().st_size > 1000:
        return out
    q = urllib.parse.urlencode({"-source": src, "-out.max": "unlimited", "-out.all": "1", "-out.form": "|"})
    for m in MIRRORS:
        try:
            with urllib.request.urlopen(f"{m}/asu-tsv?{q}", timeout=1200) as r:
                data = r.read()
            if len(data) > 1000:
                out.write_bytes(data)
                return out
        except Exception as e:  # try the next mirror
            print(f"{name}: {m} failed: {e}", file=sys.stderr)
    raise RuntimeError(f"could not fetch {src}")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for n, s in TABLES.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]:
            continue
        t = time.time()
        p = fetch(n, s)
        print(f"{n}: {p.stat().st_size/1e6:.1f} MB in {time.time()-t:.0f}s", flush=True)
