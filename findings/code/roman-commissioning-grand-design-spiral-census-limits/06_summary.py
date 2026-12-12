"""Summary fractions for muse_spiral RULES.md frozen structure.
Reads targets.csv + pixstats.csv + classifications.csv (code,class,gd_confidence,bar_apparent,ring_apparent,notes).
class in {grand_design_2arm,multi_arm,flocculent,smooth,artefact_blend,render_failed};
gd_confidence in {clear,marginal,na}. Headline GD numerator = grand_design_2arm+clear.
usage: 06_summary.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
T=pd.read_csv("work/muse_spiral/targets.csv"); P=pd.read_csv("work/muse_spiral/pixstats.csv")
C=pd.read_csv("work/muse_spiral/classifications.csv")
D=T.merge(P,how="left",on=["code","prog"],suffixes=("","_pix")).merge(C,on="code",how="left")
CLASSES=["grand_design_2arm","multi_arm","flocculent","smooth","artefact_blend","render_failed"]
for c in CLASSES:
    if c not in D["class"].values: pass
D["classified"]=~D["class"].isin(["render_failed"])&D["class"].notna()
D["gd_clear"]=((D["class"]=="grand_design_2arm")&(D["gd_confidence"]=="clear")).astype(int)
D["gd_any"]=((D["class"]=="grand_design_2arm")).astype(int)
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,max(0,cen-half),min(1,cen+half)
rows=[]
def add(label,sub):
    sub=sub[sub["classified"]]
    n=len(sub); k=int(sub["gd_clear"].sum()); km=int(sub["gd_any"].sum())
    p,lo,hi=wilson(k,n); pm,_,_=wilson(km,n)
    counts={c:int((sub["class"]==c).sum()) for c in CLASSES}
    rows.append(dict(group=label,n_classified=n,gd_clear=k,gd_clear_frac=p,gd_lo=lo,gd_hi=hi,gd_any=km,gd_any_frac=pm,**counts))
add("top_all",D[D.kind=="top"]); add("control_all",D[D.kind=="control"]); add("all_inspected",D)
for prog in ["1049","1062","1084"]:
    add(f"top_{prog}",D[(D.kind=="top")&(D.prog.astype(str)==prog)]); add(f"ctl_{prog}",D[(D.kind=="control")&(D.prog.astype(str)==prog)])
# mag tertiles pooled inspected
me=np.percentile(D.m158.values,[33.333,66.667])
D["mag_bin"]=np.where(D.m158<=me[0],"magT1_bright",np.where(D.m158<=me[1],"magT2","magT3_faint"))
for b in ["magT1_bright","magT2","magT3_faint"]: add(b,D[D.mag_bin==b])
# colour within-field tertiles
D["col_bin"]=np.nan
for prog,g in D.groupby("prog"):
    v=g.colour_mag.dropna(); e=np.percentile(v,[33.333,66.667]) if len(v)>=9 else [np.nan,np.nan]
    idx=g.index
    D.loc[idx,"col_bin"]=np.where(g.colour_mag<=e[0],"colT1_blue",np.where(g.colour_mag<=e[1],"colT2","colT3_red"))
    D.loc[idx[~np.isfinite(g.colour_mag.values)],"col_bin"]=np.nan
for b in ["colT1_blue","colT2","colT3_red"]: add(b,D[D.col_bin==b])
add("colour_missing",D[~np.isfinite(D.colour_mag)])
# ellipticity bins (inclination caveat)
D["ell_bin"]=np.where(D.ellipticity<=0.20,"ell_le0.20","ell_0.20-0.40")
add("ell_le0.20",D[D.ell_bin=="ell_le0.20"]); add("ell_0.20-0.40",D[D.ell_bin=="ell_0.20-0.40"])
F=pd.DataFrame(rows); F.to_csv("work/muse_spiral/fractions.csv",index=False)
D.to_csv("work/muse_spiral/verdicts_all.csv",index=False)
edges=dict(mag_tertile_edges=me.tolist(),n_targets=len(T),n_classified=int(D.classified.sum()),
           n_render_failed=int((~D.classified).sum()),
           mirror_max_err=float(P.A_mirror_err.max()) if "A_mirror_err" in P else None,
           colour_edges_by_prog={p:np.percentile(g.colour_mag.dropna(),[33.333,66.667]).tolist() for p,g in D.groupby("prog") if g.colour_mag.notna().sum()>=9})
open("work/muse_spiral/summary_edges.json","w").write(json.dumps(edges,indent=1))
txt=[]
txt.append("muse_spiral summary"); txt.append(json.dumps(edges,indent=1))
txt.append(F.to_string(index=False))
txt.append("\nGD clear cases:"); txt.append(D[D.gd_clear==1][["code","prog","kind","ra","dec","m158","colour_mag","ellipticity","semimajor"]].to_string(index=False) if (D.gd_clear==1).any() else "(none)")
txt.append("\nGD marginal cases:"); mm=D[(D["class"]=="grand_design_2arm")&(D.gd_confidence=="marginal")]
txt.append(mm[["code","prog","kind","ra","dec","m158","colour_mag","ellipticity"]].to_string(index=False) if len(mm) else "(none)")
open("work/muse_spiral/summary.txt","w").write("\n".join(txt))
print("\n".join(txt))
