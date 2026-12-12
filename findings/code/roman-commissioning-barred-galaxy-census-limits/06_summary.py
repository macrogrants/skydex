"""Apply visual veto (if present), compute bar fractions with Wilson CIs vs mag/colour/ellipticity, figures, check_input, summary.txt.
usage: 06_summary.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
C=pd.read_csv("work/muse_barfrac/classifications_prov.csv")
veto_path="work/muse_barfrac/visual_veto.csv"
if os.path.exists(veto_path):
    V=pd.read_csv(veto_path); vm=dict(zip(V.code,V.visual_class)); vn=dict(zip(V.code,V.visual_note)) if "visual_note" in V else {}
    C["visual_class"]=C.code.map(vm).fillna("not_viewed")
else:
    C["visual_class"]="not_viewed"; vn={}
C["cls_final2"]=C.cls_final; C["visual_note"]=""
for i,r in C.iterrows():
    if str(r.visual_class)=="artefact_blend":
        C.loc[i,"cls_final2"]="artefact_blend"; C.loc[i,"visual_note"]=vn.get(r.code,"visual_artefact_excluded_from_denominator")
    elif r.cls_final=="bar_clear" and str(r.visual_class) in ("bar_weak","disk_nobar","not_bar"):
        C.loc[i,"cls_final2"]=r.visual_class if r.visual_class in ("artefact_blend","bar_weak") else "bar_weak"
        C.loc[i,"visual_note"]=vn.get(r.code,"visual_downgrade")
C.to_csv("work/muse_barfrac/classifications.csv",index=False)
def wilson(k,n,z=1.959964):
    if n==0: return (0.0,0.0,0.0)
    p=k/n; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; lo=float(max(cen-half,0)); hi=float(min(cen+half,1)); return (float(p),float(min(lo,p)),float(max(hi,p)))
def frac(df):
    d=df[df.cls_final2.isin(["bar_clear","bar_weak","disk_nobar"])]; k=int((d.cls_final2=="bar_clear").sum()); n=len(d); p,lo,hi=wilson(k,n); return k,n,p,lo,hi
lines=[]; summ={}
for prog in ["1049","1062","1084","ALL"]:
    for kind in ["top","control"]:
        df=C if prog=="ALL" else C[C.prog.astype(str)==prog]; df=df[df.kind==kind]; k,n,p,lo,hi=frac(df)
        lines.append(f"{prog} {kind}: bar_clear {k}/{n} = {p:.3f} Wilson95 [{lo:.3f},{hi:.3f}] counts={df.cls_final2.value_counts(dropna=False).to_dict()}")
        summ[f"{prog}_{kind}"]=dict(k=k,n=n,p=p,lo=lo,hi=hi)
# splits within top (headline) pooled and per field mag
top=C[C.kind=="top"].copy()
hascol=top[top.colour.astype(str)!=""].copy()
top["mag_bin"]=np.where(top.m158<=top.m158.median(),"bright","faint")
for nm,sub in top.groupby("mag_bin"):
    k,n,p,lo,hi=frac(sub); lines.append(f"top mag {nm} (median m158={top.m158.median():.2f}): {k}/{n}={p:.3f} [{lo:.3f},{hi:.3f}]")
# per-field colour (different second filters, never pooled)
for prog,df in hascol.groupby(hascol.prog.astype(str)):
    med=df.colour.median(); sf=df.second_filt.iloc[0]
    for nm,sub in [("blue_le_med",df[df.colour<=med]),("red_gt_med",df[df.colour>med])]:
        k,n,p,lo,hi=frac(sub); lines.append(f"top colour {prog} {sf} {nm} median={med:.3f}: {k}/{n}={p:.3f} [{lo:.3f},{hi:.3f}]")
# ellipticity tertiles (inclination completeness diagnostic), top pooled
qs=np.nanquantile(top.ellipticity,[0,1/3,2/3,1.0])
for i in range(3):
    sub=top[(top.ellipticity>=qs[i])&(top.ellipticity<=qs[i+1] if i==2 else top.ellipticity<qs[i+1])]
    k,n,p,lo,hi=frac(sub); lines.append(f"top ellipticity tertile{i+1} [{qs[i]:.2f},{qs[i+1]:.2f}]: {k}/{n}={p:.3f} [{lo:.3f},{hi:.3f}]")
# controls splits pooled
ctl=C[C.kind=="control"]
for nm,sub in [("ctl_bright",ctl[ctl.m158<=ctl.m158.median()]),("ctl_faint",ctl[ctl.m158>ctl.m158.median()])]:
    k,n,p,lo,hi=frac(sub); lines.append(f"{nm}: {k}/{n}={p:.3f} [{lo:.3f},{hi:.3f}]")
lines.append(f"render_failed={int((C.cls_final2=="render_failed").sum())} of {len(C)}; rot_e_err_max={C.rot_e_err.max()}; A_mirror_err_max={C.A_mirror_err.max()}")
lines.append(f"second_contradictions={int(C.second_contradiction.sum()) if "second_contradiction" in C else 0}")
clear=C[C.cls_final2=="bar_clear"].copy(); clear[["code","prog","kind","ra","dec","m158","ellipticity","semimajor","r50","e_in","e_out","pa_diff","colour","second_filt","nvis158"]].to_csv("work/muse_barfrac/clear.csv",index=False)
clear[["code","ra","dec"]].to_csv("work/muse_barfrac/check_input.csv",index=False)
open("work/muse_barfrac/summary.txt","w").write(chr(10).join(lines)+chr(10)); open("work/muse_barfrac/summary.json","w").write(json.dumps(summ,indent=1))
print(chr(10).join(lines))
# figures
os.makedirs("work/muse_barfrac/figs",exist_ok=True)
fig,ax=plt.subplots(figsize=(8,4.2))
labels=[]; vals=[]; los=[]; his=[]
for prog in ["1049","1062","1084","ALL"]:
    for kind in ["top","control"]:
        s=summ[f"{prog}_{kind}"]; labels.append(prog+" "+kind); vals.append(s["p"]); los.append(s["p"]-s["lo"]); his.append(s["hi"]-s["p"])
y=np.arange(len(labels)); ax.errorbar(vals,y,xerr=[los,his],fmt="o",capsize=3); ax.set_yticks(y,labels); ax.set_xlabel("bar_clear fraction (Wilson 95%)"); ax.set_title("Bar fraction: top-30 detectability sample vs random controls"); ax.set_xlim(-0.03,1.02); fig.tight_layout(); fig.savefig("work/muse_barfrac/figs/fig_fraction.png",dpi=130); plt.close(fig)
d=C[C.cls_final2.isin(["bar_clear","bar_weak","disk_nobar"])]
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
for cls,col in [("disk_nobar","tab:gray"),("bar_weak","tab:orange"),("bar_clear","tab:red")]:
    s=d[d.cls_final2==cls]; axes[0].scatter(s.e_out,s.e_in,s=18,c=col,label=cls+" n=%d"%len(s)); axes[1].scatter(s.pa_diff,s.e_in-s.e_out,s=18,c=col,label=cls)
axes[0].set_xlabel("e_out"); axes[0].set_ylabel("e_in"); axes[0].legend(fontsize=8); axes[0].set_title("Inner vs outer ellipticity (F158 moments)")
axes[1].set_xlabel("PA diff inner-outer (deg, folded)"); axes[1].set_ylabel("e_in - e_out"); axes[1].set_title("Bar signature plane (frozen rule: e_in>=0.40, excess>=0.15, dPA>=20 or round outer)")
fig.tight_layout(); fig.savefig("work/muse_barfrac/figs/fig_diag.png",dpi=130); plt.close(fig)
print("clear n=",len(clear)); print(clear.to_string(index=False) if len(clear) else "no clear")
