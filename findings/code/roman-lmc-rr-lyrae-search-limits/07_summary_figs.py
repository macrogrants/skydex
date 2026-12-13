import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
OUT=os.path.join(R.WORK,"results"); FIG=os.path.join(R.WORK,"figs"); os.makedirs(FIG,exist_ok=True)
def shrink(p):
    im=Image.open(p)
    if os.path.getsize(p)>145000:
        im=im.convert("RGB"); im.save(p,optimize=True)
    if os.path.getsize(p)>145000:
        w,h=im.size; im2=im.resize((int(w*0.7),int(h*0.7))); im2.save(p,optimize=True)
    print(p,os.path.getsize(p))
D=pd.read_parquet(os.path.join(OUT,"pool_scored.parquet"))
og=pd.read_csv(os.path.join(OUT,"ogle_matched.csv"))
# fig1 period-amp
plt.figure(figsize=(7,4.2))
sub=D.sample(n=min(8000,len(D)),random_state=1)
plt.scatter(sub.P_best,sub.A1,s=3,c="#bbbbbb",alpha=0.5,label="HB pool (sampled)")
cp=D[D.cat_pass==True]
plt.scatter(cp.P_ref,cp.A1,s=18,c="#d43d2a",label="catalogue passers")
ok=og[(og.c1==True)]
plt.scatter(ok.period,ok.A1,s=22,facecolors="none",edgecolors="#14407a",label="OGLE RRL on searched")
plt.xlabel("Period (d)"); plt.ylabel("Sinusoid semi-amplitude A1 (fraction)"); plt.title("LMC HB pool: period-amplitude (program 1018 date B)")
plt.xlim(0.15,1.05); plt.ylim(0,0.7); plt.legend(fontsize=8,markerscale=1.2); plt.tight_layout()
p=os.path.join(FIG,"period_amplitude.png"); plt.savefig(p,dpi=110); plt.close(); shrink(p)
# fig2 injections
try:
    inj=pd.read_csv(os.path.join(OUT,"injections.csv"))
    inj["ppbin"]=pd.cut(inj.pp_inj,[0.07,0.15,0.3,0.61],labels=["0.08-0.15","0.15-0.30","0.30-0.60"])
    inj["Pbin"]=pd.cut(inj.P_inj,[0.2,0.35,0.5,0.7,0.9001],labels=["0.20-0.35","0.35-0.50","0.50-0.70","0.70-0.90"])
    g=inj.groupby(["Pbin","ppbin"],observed=True).recovered.mean().unstack()
    plt.figure(figsize=(7,3.8))
    for c in g.columns: plt.plot(g.index.astype(str),g[c].values,marker="o",label="p2p "+str(c))
    plt.ylabel("Recovered fraction"); plt.xlabel("Injected period (d)"); plt.title("RR template injection recovery (post-detrend)"); plt.ylim(-0.02,1.02); plt.legend(fontsize=8); plt.tight_layout()
    p=os.path.join(FIG,"injection_recovery.png"); plt.savefig(p,dpi=110); plt.close(); shrink(p)
except Exception as e: print("inj fig",e)
# fig3 ogle recovery
rec=pd.read_csv(os.path.join(OUT,"ogle_recovery.csv"))
sel=rec[rec["sample"].str.startswith("subtype")].copy()
if len(sel):
    plt.figure(figsize=(7,3.8)); x=np.arange(len(sel)); w=0.25
    plt.bar(x-w,sel.frac_inHB,width=w,label="in HB box")
    plt.bar(x,sel.frac_catpass_overall,width=w,label="catalogue pass")
    plt.bar(x+w,sel.frac_period_overall,width=w,label="period agrees")
    plt.xticks(x,sel["sample"].str.replace("subtype ",""),rotation=20,fontsize=8); plt.ylabel("Fraction of OGLE on searched stars"); plt.title("OGLE RR Lyrae recovery (blind pipeline)"); plt.ylim(0,1.05); plt.legend(fontsize=8); plt.tight_layout()
    p=os.path.join(FIG,"ogle_recovery.png"); plt.savefig(p,dpi=110); plt.close(); shrink(p)
# summary txt
lines=[]
def add(s): lines.append(str(s)); print(s)
add("muse_lmcrrlyr summary 2026-12-12")
try:
    th=json.load(open(os.path.join(OUT,"thresholds.json"))); add(f"Z0={th['Z0']} pool={th['n_pool']} scrambled_pass_at_Z0={th['scr_pass_at_Z0']}")
except Exception as e: add(e)
add(f"pool rows={len(D)} base_pass={int(D.base_pass.sum())} cat_pass={int(D.cat_pass.sum())}")
add("ogle recovery:\n"+rec.round(3).to_string(index=False))
try:
    cf=pd.read_csv(os.path.join(OUT,"cutflow.csv")); add("cutflow:\n"+cf.to_string(index=False))
except Exception as e: add(e)
try:
    pv=pd.read_csv(os.path.join(OUT,"pixel_vet.csv")); add(f"pixel vetted={len(pv)} pass={int(pv.pix_pass.sum()) if 'pix_pass' in pv else '?'}"); add(pv.to_string(index=False))
except Exception as e: add("pixel: "+str(e))
try:
    inj=pd.read_csv(os.path.join(OUT,"injections.csv")); add(f"injections n={len(inj)} recovered={int(inj.recovered.sum())} frac={inj.recovered.mean():.3f}")
except Exception as e: add(e)
open(os.path.join(OUT,"summary.txt"),"w").write("\n".join(lines))
