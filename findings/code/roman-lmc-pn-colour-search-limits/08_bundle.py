import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Concatenate the small tables (plus frozen RULES and step-zero audit) into one
# tables_bundle.txt for staging, with a ### header per original file. Full
# passer/pixel/disposition rows are rounded for compactness; the scripts
# rebuild full-precision versions. Fails if the bundle would exceed 480 KB.
import pandas as pd, numpy as np, os.path
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"
parts=[]
def add_text(name,text):
    parts.append(f"### {name}\n{text.rstrip()}\n")
def add_csv(name,cols=None,fmt="%.5g"):
    try:
        df=pd.read_csv(f"{W}/{name}")
    except Exception as ex:
        add_text(name,f"(not available: {ex})"); return
    if cols: df=df[[c for c in cols if c in df.columns]]
    add_text(name,df.to_csv(index=False,float_format=fmt))
add_text("RULES.md (frozen 2026-12-12)",open(f"{W}/RULES.md").read())
add_text("stepzero_audit.txt",open(f"{W}/stepzero_audit.txt").read())
add_csv("control_counts.csv"); add_csv("recovery_counts.csv"); add_csv("locus_percentiles.csv"); add_csv("known_checks.csv")
add_csv("simbad_matched_staged.csv",cols=["main_id","otype","sep_as","in1018","in_parent","m_f158","c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","sharp_f146","ext_f146","r50_f146","nn_as","pass_colour","pass_full"])
# disposition + pixel with ra/dec at full precision, other floats compact
for nm in ("disposition.csv","pixel_checks.csv"):
    try:
        df=pd.read_csv(f"{W}/{nm}")
        lines=[",".join(df.columns)]
        for _,r in df.iterrows():
            cells=[]
            for c in df.columns:
                v=r[c]
                if c in ("ra","dec"): cells.append(f"{float(v):.6f}" if pd.notna(v) else "")
                elif isinstance(v,(float,np.floating)): cells.append(f"{v:.4g}")
                else: cells.append(str(v))
            lines.append(",".join(cells))
        add_text(nm,"\n".join(lines))
    except Exception as ex:
        add_text(nm,f"(not available: {ex})")
try:
    sky=open(f"{W}/skydex_matches.txt").read().splitlines()
    add_text("skydex_matches.txt (first 200 lines)", "\n".join(sky[:200]))
except Exception as ex:
    add_text("skydex_matches.txt",f"(not available: {ex})")
text="\n".join(parts)
print("bundle bytes",len(text.encode()),flush=True)
assert len(text.encode())<480000, "bundle too large for staging per-file limit"
open(f"{W}/tables_bundle.txt","w").write(text)
print("wrote tables_bundle.txt")
