"""Catalogue checks for muse_rcb passers (RULES sec.7): Skydex index via
match.py; VSX on-disk coverage of PFAC box; SIMBAD TAP control-then-cone
(Harvard mirror). Failures recorded NOT CHECKED with reason/date.
Nothing submitted anywhere."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import subprocess, sys
import numpy as np, pandas as pd, requests

ROOT = "."; OUT = f"{ROOT}/work/muse_rcb/results"
vet = pd.read_csv(f"{OUT}/vet.csv")
log = []
def say(s): print(s, flush=True); log.append(str(s))

# --- Skydex index (rebuild if needed is coordinator-side; index on disk used as-is, date recorded) ---
say("Skydex match.py per passer (radius 10 arcsec), 2026-12-12:")
sky_rows = []
for r in vet.itertuples():
    try:
        p = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py",
                            f"{r.ra:.6f}", f"{r.dec:.6f}", "10"],
                           capture_output=True, text=True, timeout=300)
        txt = (p.stdout or "").strip()
        say(f"rid{int(r.rid)} rc={p.returncode}: {txt[:2000] if txt else '(no output)'}")
        if p.stderr.strip(): say(f"  stderr: {p.stderr.strip()[:500]}")
        sky_rows.append(dict(rid=int(r.rid), ra=float(r.ra), dec=float(r.dec), rc=p.returncode, output=txt[:2000]))
    except Exception as e:
        say(f"rid{int(r.rid)} Skydex FAILED {type(e).__name__}: {e}")
        sky_rows.append(dict(rid=int(r.rid), ra=float(r.ra), dec=float(r.dec), rc=-1, output=f"FAILED {e!r}"))
pd.DataFrame(sky_rows).to_csv(f"{OUT}/catalogue_skydex.csv", index=False)

# --- VSX on-disk coverage of PFAC box (ra ~262.5-265.7, dec ~72.8-73.6) ---
say("VSX on-disk bycatch coverage check, 2026-12-12:")
import glob
box = (262.0, 266.0, 72.5, 73.8); tot_rows = 0; in_box = 0; used = []
for fn in sorted(glob.glob(f"{ROOT}/work/bulge/ext/vsx_*.tsv") + [f"{ROOT}/work/lmcvar/ext/vsx.tsv"]):
    try:
        # comment-aware reparse (VizieR #-header files; microlens 04b lesson:
        # a naive parse returns rows=0 and must not be trusted)
        df = pd.read_csv(fn, sep="\t", comment="#", low_memory=False)
        cols = {c.lower(): c for c in df.columns}
        ra_c = cols.get("raj2000"); dec_c = cols.get("dej2000")
        tot_rows += len(df); used.append((fn.split("/")[-1], len(df), [ra_c, dec_c]))
        if ra_c and dec_c:
            ra = pd.to_numeric(df[ra_c], errors="coerce"); dec = pd.to_numeric(df[dec_c], errors="coerce")
            in_box += int(((ra >= box[0]) & (ra <= box[1]) & (dec >= box[2]) & (dec <= box[3])).sum())
    except Exception as e:
        say(f" {fn}: FAILED {type(e).__name__} (not checked via this table)")
say(f"VSX on-disk tables used={used} total_rows={tot_rows} rows_in_PFAC_box={in_box}")
if in_box == 0:
    say("VSX NOT CHECKED per-object for PFAC: no on-disk VSX row in the PFAC box (coverage failure, not a queried-empty result).")

# --- SIMBAD TAP: control first (Sirius must return rows), then cones only if control works ---
UA = {"User-Agent": "muse-rcb-search/1.0 (public-data search)"}
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    r = requests.get(TAP, params={"query": q, "format": "csv", "REQUEST": "doQuery"}, headers=UA, timeout=60)
    r.raise_for_status(); return r.text
try:
    ctrl = tap("SELECT TOP 3 main_id FROM basic WHERE main_id='Sirius'")
    ok = "Sirius" in ctrl or "sirius" in ctrl.lower()
    say(f"SIMBAD TAP control (Sirius): {'OK' if ok else 'CONTROL RETURNED UNEXPECTED'} rows={ctrl.count(chr(10))}")
    if ok:
        for r in vet.itertuples():
            try:
                q = (f"SELECT TOP 5 main_id, ra, dec, otype FROM basic "
                     f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra:.6f}, {r.dec:.6f}, 0.0028))=1")
                res = tap(q)
                n = max(0, res.strip().count("\n") - 1) if res.strip() else 0
                say(f" rid{int(r.rid)} SIMBAD cone(10arcsec): rows={n} {res.strip()[:800]}")
            except Exception as e:
                say(f" rid{int(r.rid)} SIMBAD NOT CHECKED: {type(e).__name__} {e}")
    else:
        say("SIMBAD NOT CHECKED: control failed, cones not trusted (2026-12-12).")
except Exception as e:
    say(f"SIMBAD NOT CHECKED: TAP control FAILED {type(e).__name__}: {e} (2026-12-12; Harvard mirror unreachable/400 as in deepvar/pfaceclipse/microlens waves).")

open(f"{OUT}/catalogue_checks.log", "w").write("\n".join(log) + "\n")
say("DONE catalogue checks (see catalogue_checks.log)")
