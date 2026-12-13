"""Catalogue checks (RULES sec.8): Skydex match.py for passers + diagnostics;
on-disk VSX bycatch tables (PFAC box coverage); SIMBAD TAP only behind a
must-return control. Failures recorded as not checked. Nothing submitted."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import subprocess, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, "./code/muse_deltasct")
from dslib import OUT

log = []
def say(s): print(s, flush=True); log.append(str(s))

vet = pd.read_csv(f"{OUT}/vet_passers.csv") if os.path.exists(f"{OUT}/vet_passers.csv") else pd.DataFrame()
ls = pd.read_csv(f"{OUT}/ls_shard0.csv")
# PFAC box from sample
samp = ls
ra0, ra1 = samp.ra.min(), samp.ra.max(); dc0, dc1 = samp.dec.min(), samp.dec.max()
say(f"PFAC box from searched sample: ra {ra0:.3f}-{ra1:.3f} dec {dc0:.3f}-{dc1:.3f}")

# --- Skydex via match.py (per passer/diagnostic) ---
rows = []
targets = vet if len(vet) else ls[ls.screen_pass == 1]
for _, r in targets.iterrows():
    ra, dec, rid = float(r.ra), float(r.dec), int(r.rid)
    try:
        cp = subprocess.run([".venv/bin/python", "code/skydex/match.py", f"{ra:.5f}", f"{dec:.5f}", "10"],
                            capture_output=True, text=True, timeout=120, cwd=".")
        out = (cp.stdout + cp.stderr).strip().replace("\n", " | ")[:500]
    except Exception as e:
        out = f"FAILED {e}"
    rows.append(dict(rid=rid, ra=ra, dec=dec, skydex10=out))
    say(f"SKYDEX rid {rid} ({ra:.5f},{dec:.5f}) 10arcsec: {out}")
pd.DataFrame(rows).to_csv(f"{OUT}/skydex_matches.csv", index=False)

# --- on-disk VSX bycatch ---
say("ON-DISK VSX bycatch tables:")
for pat in ["./work/bulge/ext/vsx_*.tsv", "./work/lmcvar/ext/vsx.tsv",
            "./work/m13/ext/*vsx*", "./work/m13/ext/*.tsv"]:
    for fn in sorted(glob.glob(pat)):
        try:
            hdr = open(fn).readline().strip().split("\t")
            say(f" {fn}: header={hdr[:8]}")
        except Exception as e:
            say(f" {fn}: unreadable {e}")
# cone-count in PFAC box for the documented VSX tables if parseable columns exist
import io
for fn in sorted(glob.glob("./work/bulge/ext/vsx_*.tsv") + glob.glob("./work/lmcvar/ext/vsx.tsv")):
    try:
        lines = open(fn, errors="ignore").read().splitlines()
        hidx = next((i for i, L in enumerate(lines) if "RAJ2000" in L and not L.startswith("#")), None)
        if hidx is None:
            say(f" {fn}: no non-comment header line found"); continue
        d = pd.read_csv(io.StringIO("\n".join(lines[hidx:])), sep="\t", low_memory=False)
        cols = {c.lower(): c for c in d.columns}
        rac = next((cols[k] for k in cols if k in ("ra", "raj2000", "_ra", "ra_deg")), None)
        decc = next((cols[k] for k in cols if k in ("dec", "dej2000", "_dec", "dec_deg")), None)
        if rac and decc:
            ra_v = pd.to_numeric(d[rac], errors="coerce"); dec_v = pd.to_numeric(d[decc], errors="coerce")
            nbox = int(((ra_v >= ra0) & (ra_v <= ra1) & (dec_v >= dc0) & (dec_v <= dc1)).sum())
            say(f" {fn}: rows={len(d)} in PFAC box={nbox}")
        else:
            say(f" {fn}: rows={len(d)} no ra/dec columns recognised {list(d.columns)[:10]}")
    except Exception as e:
        say(f" {fn}: parse FAILED {e}")

# --- SIMBAD TAP behind a must-return control (Harvard mirror) ---
say("SIMBAD TAP control query (must return Sirius):")
try:
    import requests
    q = ("SELECT TOP 5 main_id, ra, dec FROM basic WHERE main_id='Sirius'")
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync"
    r = requests.get(url, params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
                     headers={"User-Agent": "sky-search-readonly/1.0"}, timeout=30)
    say(f" control HTTP {r.status_code} body[:300]={r.text[:300]!r}")
    if r.status_code == 200 and "Sirius" in r.text:
        say(" control PASSED; running cones for passers/diagnostics")
        for _, rr in targets.iterrows():
            ra, dec, rid = float(rr.ra), float(rr.dec), int(rr.rid)
            qq = (f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE "
                  f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.0028))")
            r2 = requests.get(url, params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=qq),
                              headers={"User-Agent": "sky-search-readonly/1.0"}, timeout=30)
            say(f" SIMBAD rid {rid}: HTTP {r2.status_code} body[:400]={r2.text[:400]!r}")
    else:
        say(" control FAILED -> SIMBAD NOT CHECKED")
except Exception as e:
    say(f" SIMBAD control FAILED ({e}) -> SIMBAD NOT CHECKED")

with open(f"{OUT}/catalogue_checks.log", "w") as fh: fh.write("\n".join(log) + "\n")
print("DONE05")
