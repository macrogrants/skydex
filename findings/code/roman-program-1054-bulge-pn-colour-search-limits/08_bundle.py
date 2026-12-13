import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Concatenate small tables + frozen RULES + step-zero audit into tables_bundle.txt.
# Fails if bundle would exceed 480KB (per-file staging limit 500KB).
import pandas as pd, numpy as np, os.path
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgepn"
parts=[]
def add_text(name,text): parts.append(f"### {name}\n{text.rstrip()}\n")
def add_csv(name,cols=None,fmt="%.5g",maxrows=None):
    try: df=pd.read_csv(f"{W}/{name}")
    except Exception as ex: add_text(name,f"(not available: {ex})"); return
    if cols: df=df[[c for c in cols if c in df.columns]]
    if maxrows and len(df)>maxrows: df=df.head(maxrows)
    add_text(name,df.to_csv(index=False,float_format=fmt))
add_text("RULES.md (frozen 2026-12-13)",open(f"{W}/RULES.md").read())
add_text("stepzero_audit.txt",open(f"{W}/stepzero_audit.txt").read())
for nm in ("control_counts.csv","recovery_counts.csv","locus_percentiles.csv","known_checks.csv","select_summary.json"):
    if nm.endswith("json"): add_text(nm,open(f"{W}/{nm}").read())
    else: add_csv(nm)
try:
    _st=pd.read_csv(f"{W}/simbad_matched_staged.csv"); _st=_st[_st.matched_loose==True]
    add_text("simbad_matched_staged.csv (loose-matched rows only; full 2490-row table rebuildable by 03_select.py)",_st[[c for c in ["subfield","main_id","otype","sep_as","matched_loose","in_parent","pass_box","m_ref","c_primary","c_secondary","sn_blue","nn_as","sharp_ref"] if c in _st.columns]].to_csv(index=False,float_format="%.5g"))
except Exception as ex: add_text("simbad_matched_staged.csv",f"(not available: {ex})")
for nm in ("disposition.csv","pixel_checks.csv"):
    try:
        df=pd.read_csv(f"{W}/{nm}")
        if nm=="disposition.csv": df=df[[c for c in ["subfield","ra","dec","m_ref","c_primary","sig","nn_as","simbad_id","simbad_otype","simbad_sep","pixel_checked","pixel_pass","latent_pass","disposition"] if c in df.columns]]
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
try:
    sky=open(f"{W}/skydex_matches.txt").read().splitlines(); add_text("skydex_matches.txt (first 200 lines)","\n".join(sky[:200]))
except Exception as ex: add_text("skydex_matches.txt",f"(not available: {ex})")
text="\n".join(parts); b=len(text.encode()); print("bundle bytes",b,flush=True)
assert b<480000, "bundle too large"
open(f"{W}/tables_bundle.txt","w").write(text); print("wrote tables_bundle.txt")
