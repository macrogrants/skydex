import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib, glob, subprocess, json
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("00_audit")
OUT=pathlib.Path("work/muse_gaiadr41043xp"); OUT.mkdir(parents=True,exist_ok=True)
log=[]
def L(s): print(s,flush=True); log.append(s)
for p in ["code/muse_gaiadr41043xp","work/muse_gaiadr41043xp","skydex/muse_gaiadr41043xp"]:
    L(f"own-folder {p}: exists={pathlib.Path(p).exists()} (RULES.md only expected in work/)")
L("xp folders on disk: "+str(sorted(glob.glob("code/*xp*")+glob.glob("code/*gaia4xp*"))))
for pat,label in [("work/muse_gaia4xp/HANDOFF.md","gaia4xp deep fields"),
                  ("work/muse_bulgegaia4xp/HANDOFF.md","bulgegaia4xp 1054")]:
    p=pathlib.Path(pat)
    if p.exists():
        t=p.read_text(errors="ignore")
        L(f"{label}: 1043 mentions={t.count('1043')} ; first lines: "+ " | ".join(t.splitlines()[:2]))
# grep ap_xp in 1043 sibling RULES/code (count of files)
hits=[]
for f in sorted(glob.glob("code/muse_1043*/*.py")+glob.glob("work/muse_1043*/RULES.md")):
    try: t=pathlib.Path(f).read_text(errors="ignore")
    except Exception: continue
    if "ap_xp" in t or "gspphot" in t.lower() or "GSP-Phot" in t:
        hits.append(f)
L(f"1043 sibling files mentioning ap_xp/gspphot: {hits}")
hits2=[]
for f in sorted(glob.glob("code/muse_1043*/*.py")):
    try: t=pathlib.Path(f).read_text(errors="ignore")
    except Exception: continue
    if "xp_class" in t or "WD-like" in t:
        hits2.append(f)
L(f"1043 sibling files mentioning xp_class/WD-like: {hits2}")
# parent / gaia box step-zero aggregates (disclosed in RULES)
try:
    import pandas as pd
    p=pd.read_csv("work/muse_1043deepvar/parent.csv")
    L(f"parent rows={len(p)} ra {p.ra.min():.3f}-{p.ra.max():.3f} dec {p.dec.min():.3f}-{p.dec.max():.3f}")
    L(f"sample pre-count mag_f158[15,19] nn_med>=2: {int(((p.mag_f158>=15)&(p.mag_f158<=19)&(p.nn_med>=2)).sum())}")
    ex=pd.read_csv("work/muse_1043deepvar/exposures.csv")
    L(f"exposures {len(ex)} filters={ex.filt.value_counts().to_dict()} dates {ex.date.min()}..{ex.date.max()} med_mjd={float(ex.mjd_mid.median()):.2f}")
    g=pd.read_csv("work/muse_1043brightflux/gaia_box.csv")
    L(f"sibling gaia_box (G<18) rows={len(g)}")
except Exception as e:
    L(f"step-zero aggregate FAILED {e!r}")
# skydex program 1043
try:
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--program","1043"],capture_output=True,text=True,timeout=300)
    (OUT/"skydex_program1043.txt").write_text((r.stdout or "")+(r.stderr or ""))
    L(f"skydex --program 1043 rc={r.returncode} tail: "+(r.stdout or "")[-800:].replace(chr(10)," | "))
except Exception as e:
    L(f"skydex --program 1043 NOT CHECKED {e!r}")
(OUT/"00_audit.log").write_text("\n".join(log)+"\n")
print("AUDIT_DONE")
