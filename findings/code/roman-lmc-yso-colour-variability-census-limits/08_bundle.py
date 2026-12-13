import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Concatenate small tables into one tables_bundle.txt with ### headers.
# Fails if bundle would exceed 480 KB (staging per-file limit is 500 KB).
import pandas as pd, numpy as np
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"
parts=[]
def add_text(name,text): parts.append(f"### {name}\n{text.rstrip()}\n")
def add_csv(name,cols=None,fmt="%.5g"):
    try: df=pd.read_csv(f"{W}/{name}")
    except Exception as ex: add_text(name,f"(not available: {ex})"); return
    if cols: df=df[[c for c in df.columns if c in cols]]
    add_text(name,df.to_csv(index=False,float_format=fmt))
add_text("RULES.md (frozen 2026-12-13 plus Amendment A1)",open(f"{W}/RULES.md").read())
add_text("stepzero_audit.txt",open(f"{W}/stepzero_audit.txt").read())
for nm in ["control_counts.csv","recovery_counts.csv","locus_percentiles.csv","saturation_by_m158.csv","saturation_audit_C_by_mag.csv","variability_ensemble_by_mag.csv","ensemble_stats.csv","ext_quantiles.csv","simbad_quantiles_cone060.csv"]:
    add_csv(nm)
add_csv("simbad_matched_cone060.csv",cols=["main_id","otype","sep_as","m_f158","mean1018","sat1","sat2","in_parentS","in_parentU","c062_158","c106_158","c129_158","c158_184","c158_213","c106_213"])
for nm in ["disposition.csv","pixel_checks.csv"]:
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
    except Exception as ex: add_text(nm,f"(not available: {ex})")
try: add_text("skydex_matches.txt",open(f"{W}/skydex_matches.txt").read())
except Exception as ex: add_text("skydex_matches.txt",f"(not available: {ex})")
try: add_text("vsx_note.txt",open(f"{W}/vsx_note.txt").read())
except Exception as ex: add_text("vsx_note.txt",f"(not available: {ex})")
text="\n".join(parts)
print("bundle bytes",len(text.encode()),flush=True)
assert len(text.encode())<480000, "bundle too large"
open(f"{W}/tables_bundle.txt","w").write(text)
print("wrote tables_bundle.txt")
