"""VSX check via VizieR cone (B/vsx) with a control star taken from the on-disk
bulge VSX table. Read-only, generic UA. Failures -> not checked."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, requests
ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
UA = {"User-Agent": "deepvar-search/1.0 (read-only cone checks)"}
log = []
def say(s): print(s, flush=True); log.append(str(s))
def cone(ra, dec, r_deg):
    u = (f"https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=B/vsx&-c={ra},{dec},{r_deg}"
         f"&-c.unit=deg&-out.max=50&-out.all=1&-of=csv")
    r = requests.get(u, headers=UA, timeout=90); r.raise_for_status()
    return r.text

d = pd.read_csv(f"{ROOT}/work/bulge/ext/vsx_f0.tsv", sep="\t", comment="#", header=None, dtype=str, low_memory=False)
cols = []
for ln in open(f"{ROOT}/work/bulge/ext/vsx_f0.tsv"):
    if ln.startswith("#Column\t"): cols.append(ln.split("\t")[1].strip())
    if cols and not ln.startswith("#"): break
d.columns = cols
ra0 = float(d["RAJ2000"].iloc[100]); dec0 = float(d["DEJ2000"].iloc[100]); nm = d["Name"].iloc[100]
try:
    t = cone(ra0, dec0, 0.01)
    ok = nm.split()[0] in t
    say(f"VSX CONTROL {nm} at {ra0},{dec0}: returned={'PASS' if ok else 'FAILED (control name absent)'}")
    vsx_ok = ok
except Exception as e:
    say(f"VSX CONTROL FAILED {type(e).__name__}: VSX not checked"); vsx_ok = False
if vsx_ok:
    vet = pd.read_csv(f"{OUT}/vet_diagnostics.csv")
    for r in vet.itertuples():
        try:
            t = cone(r.ra, r.dec, 10/3600)
            nlines = len([x for x in t.splitlines() if x.strip() and not x.startswith("#")])
            say(f"VSX rid {int(r.rid)}: cone 10arcsec response lines={nlines} {'(see log file for CSV)' if nlines > 1 else '(no rows)'}")
            if nlines > 1:
                say(t[:600])
        except Exception as e:
            say(f"VSX rid {int(r.rid)}: FAILED {type(e).__name__} (not checked)")
with open(f"{OUT}/vsx_vizier.log", "w") as f: f.write("\n".join(log) + "\n")
print("DONE04c")
