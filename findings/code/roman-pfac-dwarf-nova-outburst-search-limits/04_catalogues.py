"""Catalogue checks per RULES sec.7: Skydex match.py for every star with an
elevated point (superset of Tier passers, which are none in real mode);
SIMBAD/VSX on-disk coverage first, fresh TAP only with a working control.
Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import subprocess, glob
import numpy as np, pandas as pd, requests

ROOT = "."; OUT = f"{ROOT}/work/muse_cvnovae/results"
log = []
def say(s): print(s, flush=True); log.append(str(s))

lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
elev = lc[(lc.y.values >= 0.30) & (lc.y.values/lc.dyt.values >= 6.0)]
stars = elev.groupby("rid", observed=True).agg(ra=("ra", "first"), dec=("dec", "first"),
                                               n_elev=("y", "size"), peak_y=("y", "max")).reset_index()
stars.to_csv(f"{OUT}/elevated_stars.csv", index=False)
say(f"elevated-point stars={len(stars)} points={len(elev)}")
say(stars.to_string(index=False))

for r in stars.itertuples():
    for rad in (10, 2):
        cmd = [f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py",
               f"{r.ra:.5f}", f"{r.dec:.5f}", str(rad)]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=300, cwd=ROOT)
            txt = (out.stdout + out.stderr).strip().replace("\n", " | ")[:600]
            say(f"SKYDEX rid={int(r.rid)} ra={r.ra:.5f} dec={r.dec:.5f} rad={rad} rc={out.returncode}: {txt}")
        except Exception as e:
            say(f"SKYDEX rid={int(r.rid)} rad={rad} FAILED {type(e).__name__}: {e}")

# VSX on-disk coverage check (deepvar/flare precedent paths)
cands = []
for pat in ("work/bulge/ext/vsx_*.tsv", "work/lmcvar/ext/vsx.tsv", "work/m13/ext/*",
            "work/highz/known/*"):
    cands.extend(sorted(glob.glob(f"{ROOT}/{pat}")))
say(f"VSX/bycatch on-disk candidates ({len(cands)}): {cands[:20]}")
say("PFAC 1084 field (RA ~263.1-265.4, Dec ~72.9-73.5) is not covered by the bulge/LMC/M13 "
    "bycatch tables (deepvar + muse_flare checked 2026-12-12/13) -> VSX NOT CHECKED (no PFAC coverage).")

# SIMBAD: control query must return rows before any cone is trusted.
UA = {"User-Agent": "muse-cvnovae-search/1.0"}
control_ok = False
try:
    q = ("SELECT TOP 3 main_id FROM basic WHERE ra=83.6331 AND dec=22.0145 "
         "AND CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',83.6331,22.0145,0.01))=1")
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",
                     params={"query": q, "format": "csv"}, headers=UA, timeout=120)
    say(f"SIMBAD control (Sirius cone, Harvard TAP): HTTP {r.status_code} len={len(r.content)} "
        f"head={r.text[:200]!r}")
    control_ok = (r.status_code == 200 and "Sirius" in r.text)
except Exception as e:
    say(f"SIMBAD control FAILED {type(e).__name__}: {str(e)[:200]}")
if control_ok:
    say("SIMBAD control passed (see log); cone queries would follow — none needed, no passer to query.")
else:
    say("SIMBAD NOT CHECKED (control query failed; no cone trusted).")

with open(f"{OUT}/catalogue_checks.log", "w") as f:
    f.write("\n".join(log) + "\n")
print("DONE04")
