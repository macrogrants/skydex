import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import re, numpy as np, pandas as pd
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
D=pd.read_csv(f"{W}/disposition_pre_skydex.csv")
# parse skydex match output: lines "m13213_<i>  <sep>  <finding> ..."
sky={}
for line in open(f"{W}/skydex_matches.txt"):
    m=re.match(r"(m13213_\d+)\s+([\d.]+)\s+(\S+)",line)
    if m: sky[int(m.group(1).split("_")[1])]=dict(sep=float(m.group(2)),finding=m.group(3))
rows=[]
for i,r in D.iterrows():
    s=sky.get(int(i),None)
    r=r.to_dict(); r["skydex_sep_as"]=s["sep"] if s else np.nan
    r["skydex_finding"]=s["finding"] if s else ""
    r["skydex_match2"]=bool(s and s["sep"]<2.0)
    known=bool(r["known_any"] or r["skydex_match2"])
    if known: r["verdict"]="known_catalogued"
    elif bool(r["pixel_pass_v2"]): r["verdict"]="unknown_pixel_pass"
    else: r["verdict"]="artefact_pixel_fail"
    rows.append(r)
F=pd.DataFrame(rows); F.to_csv(f"{W}/disposition.csv",index=False)
print(F.verdict.value_counts().to_dict(),flush=True)
U=F[F.verdict=="unknown_pixel_pass"].copy()
U.to_csv(f"{W}/unknown_objects.csv",index=False)
print(U[["ra","dec","stratum","r_arcmin","m_f213","y","y2","r_resid","y_psf_L4","y_d0","gaia_dr4_sep_as"]].to_string(index=False),flush=True)
print("FINALIZE_DONE",flush=True)
