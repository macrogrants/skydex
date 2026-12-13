"""Catalogue checks RULES sec.7: Skydex match.py, on-disk VSX coverage
(comment-aware), SIMBAD TAP control (only queried for a claim-ready passer)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import glob, subprocess, datetime
import numpy as np, pandas as pd, requests
ROOT = "."; OUT = f"{ROOT}/work/muse_rrpfsc/results"; log = []
def say(s): print(s, flush=True); log.append(str(s))
say(f"catalogue checks run {datetime.datetime.now(datetime.timezone.utc).isoformat()} muse_rrpfsc RULES sec.7")
real = pd.read_csv(f"{OUT}/screen_real.csv"); passers = real[real.screen_pass == 1]
say(f"screen passers: {len(passers)}")
try:
    vet = pd.read_csv(f"{OUT}/vet.csv"); claim = vet[vet.claim_ready == 1] if len(vet) else vet
except Exception:
    claim = passers.iloc[0:0]
say(f"claim-ready in vet.csv: {len(claim)}")
tot = 0; totin = 0
for fn in sorted(glob.glob(f"{ROOT}/work/bulge/ext/vsx_*.tsv") + glob.glob(f"{ROOT}/work/lmcvar/ext/vsx.tsv")):
    try:
        df = pd.read_csv(fn, sep="\t", comment="#", low_memory=False)
        cols = {c.lower(): c for c in df.columns}
        ra = cols.get("raj2000"); dec = cols.get("dej2000")
        if ra is None:
            say(f"on-disk {fn}: cols={list(df.columns)[:10]} no RAJ2000"); continue
        rav = pd.to_numeric(df[ra], errors='coerce'); decv = pd.to_numeric(df[dec], errors='coerce')
        inb = int(((rav >= 263.0) & (rav <= 265.6) & (decv >= 72.8) & (decv <= 73.6)).sum()); tot += len(df); totin += inb
        say(f"on-disk {fn}: rows={len(df)} cols_ra={ra} cols_dec={dec} in_PFAC_box={inb}")
    except Exception as e:
        say(f"on-disk {fn}: UNREADABLE {type(e).__name__}: {e}")
say(f"TOTAL bulge+LMC VSX on-disk rows={tot} in PFAC box (263.0-265.6,72.8-73.6)={totin}")
say("VSX per-object for PFAC: NOT CHECKED (on-disk tables do not cover PFAC; no rows in box)" if totin == 0 else "VSX rows exist in box; see counts")
UA = {"User-Agent": "rrpfsc-search/1.0"}
def tap(ra, dec, rad):
    q = f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE CONTAINS(CIRCLE('ICRS',{ra},{dec},{rad}))=1"
    return requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync", params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=120)
rows = []
targets = passers if len(passers) else real.sort_values("a", ascending=False, na_position="last").head(5)
note = "passers" if len(passers) else "top-5 a diagnostics (no passer; diagnostic only)"
say(f"Skydex lookups for {note}")
for r in targets.itertuples():
    try:
        p = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py", str(float(r.ra)), str(float(r.dec)), "10"], capture_output=True, text=True, timeout=300, cwd=ROOT)
        txt = (p.stdout+p.stderr)[:1200]
        say(f"Skydex rid {int(r.rid)} ra={float(r.ra):.5f} dec={float(r.dec):.5f} rc={p.returncode}: {txt}")
        rows.append(dict(rid=int(r.rid), ra=float(r.ra), dec=float(r.dec), skydex=txt))
    except Exception as e:
        say(f"Skydex rid {int(r.rid)} FAILED {type(e).__name__}: {e}")
# SIMBAD only if a claim-ready passer exists, with control first (RULES sec.7)
if len(claim):
    control_ok = False
    try:
        r0 = tap(101.287155, -16.716116, 0.01)
        say(f"SIMBAD TAP control Sirius HTTP={r0.status_code} bytes={len(r0.content)} head={r0.text[:200]!r}")
        control_ok = (r0.status_code == 200 and ("Sirius" in r0.text or "SIR" in r0.text.upper()))
    except Exception as e:
        say(f"SIMBAD TAP control FAILED {type(e).__name__}: {e}")
    say(f"SIMBAD control_ok={control_ok}")
    for r in claim.itertuples():
        if control_ok:
            try:
                rr = tap(float(r.ra), float(r.dec), 10/3600)
                say(f"SIMBAD rid {int(r.rid)} HTTP={rr.status_code} bytes={len(rr.content)} head={rr.text[:300]!r}")
            except Exception as e:
                say(f"SIMBAD rid {int(r.rid)} FAILED {type(e).__name__}: {e}")
        else:
            say(f"SIMBAD rid {int(r.rid)} NOT CHECKED control failed")
else:
    say("SIMBAD: NOT CHECKED (no claim-ready passer; per RULES sec.7 no live query made; deepvar TAP control previously HTTP 400)")
open(f"{OUT}/catalogue_checks.log", "w").write("\n".join(log)+"\n")
pd.DataFrame(rows).to_csv(f"{OUT}/catalogue_skydex.csv", index=False)
say("DONE04")
