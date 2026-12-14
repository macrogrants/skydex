import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, subprocess, sys, json
import pandas as pd
OUT="work/muse_gaiadr41007spec"; os.makedirs(OUT+"/raw",exist_ok=True)
lines=[]
lines.append("AUDIT muse_gaiadr41007spec (dedup on disk, sizing only; no spec count seen)")
for pat in ["code/muse_gaiadr41007spec","work/muse_gaiadr41007spec","skydex/muse_gaiadr41007spec","code/muse_gaia4spec","code/muse_gaiadr41007xp","PLAN_BACKGROUND.md","progress-muse.md","AGENTS_COMMON.md"]:
    lines.append(f"exists {pat}: {os.path.exists(pat)}")
lines.append("glob *1007spec*: "+str(glob.glob("code/*1007spec*")+glob.glob("work/*1007spec*")+glob.glob("skydex/*1007spec*")))
lines.append("glob PLAN/progress-muse: "+str(glob.glob("**/PLAN_BACKGROUND.md",recursive=True)[:3])+" "+str(glob.glob("**/progress-muse.md",recursive=True)[:3]))
# Roman parent schemas (read-only, sizing)
try:
    s=pd.read_parquet("work/muse_1007orphan/sample_1007.parquet")
    lines.append(f"R-orphan n={len(s)} cols={list(s.columns)} ra[{s.ra.min():.4f},{s.ra.max():.4f}] dec[{s.dec.min():.4f},{s.dec.max():.4f}] mag[{s.mag.min():.2f},{s.mag.max():.2f}]")
except Exception as e: lines.append(f"R-orphan FAILED {e!r} -> NOT CHECKED")
try:
    r=pd.read_parquet("work/muse_1007nss/roman_all.parquet",columns=["ra_psf","dec_psf","filt","is_extended"])
    lines.append(f"R-all n={len(r)} cols subset ok filts={sorted(r.filt.astype(str).unique())} ext_frac={float(r.is_extended.mean()):.4f}")
except Exception as e: lines.append(f"R-all FAILED {e!r} -> NOT CHECKED")
# Skydex program check (local index; failure recorded)
try:
    p=subprocess.run([sys.executable,"code/skydex/match.py","--program","1007"],capture_output=True,text=True,timeout=300)
    txt=(p.stdout or "")+(p.stderr or "")
    lines.append(f"Skydex --program 1007 rc={p.returncode} n_lines={len(txt.splitlines())}")
    lines.append("SKYDEX_PROGRAM_1007_BEGIN"); lines.append(txt[:4000]); lines.append("SKYDEX_PROGRAM_1007_END")
except Exception as e: lines.append(f"Skydex --program 1007 FAILED {e!r} -> NOT CHECKED")
open(OUT+"/audit.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines[:30]))
print("AUDIT_DONE")
