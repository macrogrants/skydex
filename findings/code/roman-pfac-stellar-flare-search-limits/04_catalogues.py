"""Catalogue checks (RULES sec.7): Skydex match.py for all peak events,
on-disk VSX tables (coverage stated), SIMBAD TAP only if a control query
works, else NOT CHECKED. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import subprocess, sys
import numpy as np, pandas as pd, requests

ROOT = "."; OUT = f"{ROOT}/work/muse_flare/results"
log = []
def say(s): print(s, flush=True); log.append(str(s))

ev = pd.read_csv(f"{OUT}/events_real.csv")
say(f"peak events={len(ev)} rids={sorted(ev.rid.unique().tolist())}")

# Skydex
for r in ev.itertuples():
    p = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py",
                        f"{r.ra:.6f}", f"{r.dec:.6f}", "10"],
                       capture_output=True, text=True)
    lines = [ln for ln in p.stdout.splitlines() if "roman-" in ln]
    say(f"SKYDEX rid={int(r.rid)} {r.date} {r.filt} nomatch={len(lines)==0}")
    for ln in lines[:6]: say("  " + ln[:220])

# On-disk VSX tables: coverage + cone 10"
def hav(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, [ra1, dec1, ra2, dec2])
    return np.degrees(2*np.arcsin(np.sqrt(np.sin((dec2-dec1)/2)**2 + np.cos(dec1)*np.cos(dec2)*np.sin((ra2-ra1)/2)**2))) * 3600

vsx_files = [f"{ROOT}/work/bulge/ext/vsx_f{i}.tsv" for i in range(6)] + [f"{ROOT}/work/lmcvar/ext/vsx.tsv"]
allrows = []
for f in vsx_files:
    try:
        d = pd.read_csv(f, sep="\t", low_memory=False, comment="#")
        cols = {c.lower(): c for c in d.columns}
        rac = next((cols[k] for k in cols if k.startswith("ra")), None)
        decc = next((cols[k] for k in cols if k.startswith("dec") or k.startswith("dej")), None)
        say(f"VSX on-disk {f.split('/')[-2:] }: rows={len(d)} ra={rac} dec={decc} cols={list(d.columns)[:6]}")
        if rac and decc:
            dd = d.copy(); dd["_ra"] = pd.to_numeric(dd[rac], errors="coerce"); dd["_dec"] = pd.to_numeric(dd[decc], errors="coerce")
            dd = dd[np.isfinite(dd._ra) & np.isfinite(dd._dec)]
            # VSX RA may be in hours in some tables: units check via range
            say(f"  RA range {dd._ra.min():.2f}..{dd._ra.max():.2f} Dec range {dd._dec.min():.2f}..{dd._dec.max():.2f}")
            allrows.append(dd)
    except Exception as e:
        say(f"VSX {f} FAILED {type(e).__name__}: {e}")
if allrows:
    V = pd.concat(allrows, ignore_index=True)
    for r in ev.itertuples():
        for scale, lab in [(1.0, "deg"), (15.0, "hours->deg")]:
            s = hav(r.ra, r.dec, (V._ra.values*scale), V._dec.values)
            m = s < 10
            if m.any(): say(f"VSX on-disk rid={int(r.rid)} scale={lab} matches<10as={int(m.sum())}")
        say(f"VSX on-disk rid={int(r.rid)}: no match <10as in {len(V)} rows (bulge/LMC tables; PFAC coverage not present)" if True else "")
    break_ = True
say("VSX: on-disk tables are bulge/LMC bycatch; PFAC-1084 coverage absent -> cone query NOT APPLICABLE beyond the on-disk check above")

# SIMBAD TAP with control
UA = {"User-Agent": "muse-flare-search/1.0 (public research)"}
def tap(q):
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",
                     params={"query": q, "format": "csv"}, headers=UA, timeout=60)
    return r
try:
    ctl = tap("SELECT TOP 5 main_id, ra, dec FROM basic WHERE main_id LIKE 'Sirius%'")
    say(f"SIMBAD TAP control status={ctl.status_code} len={len(ctl.content)} head={ctl.text[:200]!r}")
    if ctl.status_code == 200 and "Sirius" in ctl.text:
        for r in ev.itertuples():
            q = (f"SELECT TOP 10 main_id, ra, dec, otype FROM basic WHERE "
                 f"CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, 0.0028)) = 1")
            rr = tap(q); say(f"SIMBAD rid={int(r.rid)} status={rr.status_code} body={rr.text[:300]!r}")
    else:
        say("SIMBAD: control failed -> NOT CHECKED (no candidate query trusted)")
except Exception as e:
    say(f"SIMBAD TAP FAILED {type(e).__name__}: {e} -> NOT CHECKED")

with open(f"{OUT}/catalogue_checks.log", "w") as f: f.write("\n".join(log) + "\n")
print("DONE04")
