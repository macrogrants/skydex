import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd, numpy as np
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"; parts=[]
def add_text(name,text): parts.append(f"### {name}\n{text.rstrip()}\n")
def add_csv(name,cols=None,maxrows=None):
    try: df=pd.read_csv(f"{W}/{name}")
    except Exception as ex: add_text(name,f"(not available: {ex})"); return
    if cols: df=df[[c for c in cols if c in df.columns]]
    if maxrows and len(df)>maxrows: df=df.head(maxrows)
    add_text(name,df.to_csv(index=False,float_format="%.5g"))
add_text("RULES.md (frozen 2026-12-13)",open(f"{W}/RULES.md").read())
add_text("stepzero_audit.txt",open(f"{W}/stepzero_audit.txt").read())
for nm in ("control_counts.csv","recovery_counts.csv","locus_percentiles.csv","known_checks.csv"):
    add_csv(nm)
add_text("select_summary.json",open(f"{W}/select_summary.json").read() if os.path.exists(f"{W}/select_summary.json") else "(missing)")
try:
    st=pd.read_csv(f"{W}/known_matched_staged.csv"); st=st[st.in_parent==True]
    add_text(f"known_matched_staged.csv (in-parent rows only, {len(st)}; full staged table rebuildable by 03_select.py)",st.to_csv(index=False,float_format="%.5g"))
except Exception as ex: add_text("known_matched_staged.csv",f"(not available: {ex})")
for nm in ("disposition.csv","pixel_checks.csv"):
    try:
        df=pd.read_csv(f"{W}/{nm}")
        if nm=="disposition.csv":
            df=df[[c for c in ["subfield","ra","dec","m_ref","c_primary","c_secondary","sig","nn_as","sharp_ref","simbad_id","simbad_otype","simbad_sep","lpv_id","lpv_cls","lpv_sep","pixel_checked","pixel_pass","latent_pass","disposition"] if c in df.columns]]
            keep=df[(df.pixel_checked.astype(str).str.lower().eq(chr(116)+chr(114)+chr(117)+chr(101))) | (df.simbad_id.fillna("").astype(str)!="") | (df.lpv_id.fillna("").astype(str)!="")]
            add_text("disposition_counts_note.txt", f"Full disposition.csv has {len(df)} rows (retained in work/, rebuildable by 05_disposition.py). Bundle includes only pixel-checked or known-match rows ({len(keep)} rows below); aggregate counts are in the entry text and known_checks.csv.")
            df=keep
        add_text(nm,df.to_csv(index=False,float_format="%.5g"))
    except Exception as ex: add_text(nm,f"(not available: {ex})")
try:
    sky=open(f"{W}/skydex_matches.txt").read().splitlines(); add_text("skydex_matches.txt (first 200 lines)","\n".join(sky[:200]))
except Exception as ex: add_text("skydex_matches.txt",f"(not available: {ex})")
text="\n".join(parts); b=len(text.encode()); print("bundle bytes",b,flush=True); assert b<480000,"bundle too large"
open(f"{W}/tables_bundle.txt","w").write(text); print("wrote tables_bundle.txt")
