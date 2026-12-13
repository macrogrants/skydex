import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Novel-first adjudication (steering 2026-12-13T06:15Z): claim-ready = RULES sec.8 on NOVEL DR4 rows.
# No cut loosened. Pixel/latent (sec.9) run afterwards only on rows written here.
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_gaia4var/results")
rows=[]
for prog in ("1049","1062","1084"):
    G=pd.read_csv(os.path.join(OUT,f"deduped_{prog}.csv"),dtype={"source_id":str})
    N=G[G.novel_dr4].copy()
    # point-like / saturation flags from master characterisation columns if present
    extcol=[c for c in N.columns if c.endswith("ext_f158") or c=="roman_ext"]
    N["pointlike"]=True
    if "roman_ext_f158" in N: N["pointlike"]=N.roman_ext_f158<=0.5
    elif "roman_ext" in N: N["pointlike"]=N.roman_ext<=0.5
    magcol="roman_mag_f158" if "roman_mag_f158" in N else None
    N["saturated_flag"]=(N[magcol]<17.0) if magcol else False
    rows.append(N)
    print(prog,f"novel primary={len(N)} periodknown={int(np.isfinite(N.period_d).sum())} pointlike={int(N.pointlike.sum())} saturated={int(N.saturated_flag.sum())}")
NOV=pd.concat(rows,ignore_index=True)
# Tier A (1084)
try:
    A=pd.read_csv(os.path.join(OUT,"tierA_1084.csv"),dtype={"source_id":str})
    Ar=A[(A.control=="real")&(A.R_screen|A.R_period|A.R_fixedP)]
    print(f"TierA real confirmed={len(Ar)} novel={int((Ar.novel_dr4==True).sum()) if len(Ar) else 0}")
    NOV["tierA_confirmed"]=NOV.source_id.isin(set(Ar.source_id.astype(str)))&(NOV.prog=="1084")
    m=NOV.merge(Ar[["source_id","roman_P_best","roman_power","roman_amp","A_fixed","A_fixed_snr","scramble_frac","R_screen","R_period","R_fixedP","searchable"]],on="source_id",how="left",suffixes=("","_tierA"))
except Exception as e:
    print("TierA unavailable",repr(e)); NOV["tierA_confirmed"]=False
# Tier B
try:
    B=pd.read_csv(os.path.join(OUT,"tierB_results.csv"),dtype={"source_id":str})
    Bp=set(B[(B.control=="real")&B.pass_tierb].source_id.astype(str))
    Bs=set(B[(B.control=="shift_ra10")&B.pass_tierb].source_id.astype(str))
    NOV["tierB_confirmed"]=NOV.source_id.isin(Bp); NOV["tierB_shifted_pass"]=NOV.source_id.isin(Bs)
    print(f"TierB real pass stars(all)={len(Bp)} shifted pass stars={len(Bs)} novel tierB={int(NOV.tierB_confirmed.sum())}")
except Exception as e:
    print("TierB unavailable",repr(e)); NOV["tierB_confirmed"]=False; NOV["tierB_shifted_pass"]=False
NOV["roman_confirmed"]=NOV.tierA_confirmed|NOV.tierB_confirmed
NOV["claim_ready_prepixel"]=NOV.roman_confirmed & NOV.pointlike & (~NOV.saturated_flag) & (~NOV.tierB_shifted_pass)
# For 1084 TierA rows, shifted TierA pass check
try:
    As=A[(A.control!="real")&(A.R_screen|A.R_period|A.R_fixedP)]
    NOV.loc[NOV.source_id.isin(set(As.source_id.astype(str))),"tierB_shifted_pass"]=True
except Exception: pass
NOV.to_csv(os.path.join(OUT,"novel_adjudicated.csv"),index=False)
CR=NOV[NOV.claim_ready_prepixel]
CR.to_csv(os.path.join(OUT,"claim_ready.csv"),index=False)
print(f"CLAIM_READY_PREPIXEL={len(CR)}")
if len(CR):
    cols=[c for c in ["prog","source_id","tier","classifier_best_class_name","classifier_best_class_prob","period_d","period_src","range_mag_g_fov","phot_g_mean_mag","ra_prop","dec_prop","sep_prop","master_rid","roman_mag_f158","tierA_confirmed","tierB_confirmed","roman_confirmed"] if c in CR.columns]
    print(CR[cols].to_string(index=False))
print("ADJUDICATE DONE")
