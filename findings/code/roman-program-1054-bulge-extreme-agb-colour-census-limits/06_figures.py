import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"; ID="roman-program-1054-bulge-extreme-agb-colour-census-limits"; S=f"{ROOT}/skydex/muse_bulgeagb/{ID}"
os.makedirs(S,exist_ok=True); rng=np.random.default_rng(20261213)
ST=pd.read_csv(f"{W}/known_matched_staged.csv")
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
specs=[("SC","loose_sc.parquet","c106_158",0.80,"F106-F158"),("SA","loose_sa.parquet","c_062_184",2.00,"F062-F184"),("SB","loose_sb.parquet","c_087_213",1.00,"F087-F213")]
for ax,(sub,fn,cn,thr,lab) in zip(axes,specs):
    P=pd.read_parquet(f"{W}/{fn}")
    if sub=="SC":
        mref=31.4-2.5*np.log10(P.f158.to_numpy(float)); c=(31.4-2.5*np.log10(P.f106.to_numpy(float)))-mref
        par=((P.f158/P.e158>=10)&(P.f106/P.e106>=10)&(P.f129/P.e129>=8)&P.sharp158.between(0.2,1.6)&pd.Series(mref,index=P.index).between(17.5,25)&(P.nn158>=0.8)).to_numpy()
    else:
        mref=31.4-2.5*np.log10(P.f_ref.to_numpy(float)); c=(31.4-2.5*np.log10(P.f_blue.to_numpy(float)))-mref
        par=((P.f_ref/P.e_ref>=10)&(P.f_blue/P.e_blue>=10)&P.sharp_ref.between(0.2,1.6)&pd.Series(mref,index=P.index).between(17.5,25)&(P.nn_ref>=0.8)).to_numpy()
    idx=np.nonzero(par)[0]
    if len(idx)>25000: idx=rng.choice(idx,25000,replace=False)
    ax.scatter(mref[idx],c[idx],s=1,alpha=0.3,label="parent subsample")
    q=ST[(ST.subfield==sub)&ST.matched_loose]
    if len(q): ax.scatter(q.m_ref,q.c_primary,marker="*",s=110,color="gold",edgecolors="k",linewidths=0.4,label=f"known LPV matched (n={len(q)})")
    ax.axhline(thr,color="r",lw=1.3); ax.set_xlabel("m_ref (mag)"); ax.set_ylabel(lab+" (mag)"); ax.set_title(f"{sub}: frozen threshold >= {thr}",fontsize=9)
    lo,hi=np.nanpercentile(c[idx],[0.5,99.5]); ax.set_ylim(lo-0.3,hi+0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{W}/colour_mag.png",dpi=130); plt.close(fig)
C=pd.read_csv(f"{W}/control_counts.csv"); fig,ax=plt.subplots(figsize=(9,4.8)); labs=[]; vals=[]; cols=[]
for sub in ("SC","SA","SB"):
    d=C[C.subfield==sub].set_index("control").n
    for k,lab in [("real",f"{sub} real"),("shift_-0.30",f"{sub} -0.30"),("shift_-0.15",f"{sub} -0.15"),("shift_+0.15",f"{sub} +0.15"),("shift_+0.30",f"{sub} +0.30"),("blue_mirror_primary_n",f"{sub} blue-mirror"),("shuffle_mean",f"{sub} shuffle")]:
        if k in d.index: labs.append(lab); vals.append(max(float(d[k]),0.5)); cols.append("darkred" if k=="real" else "steelblue")
ax.bar(range(len(vals)),vals,color=cols); ax.set_yscale("log"); ax.set_ylabel("passers (rows, log)"); ax.set_title("Frozen very-red boxes: real vs shifted / blue-mirror / shuffle controls")
ax.set_xticks(range(len(labs))); plt.setp(ax.get_xticklabels(),rotation=40,ha="right",fontsize=7)
for i,v in enumerate(vals): ax.text(i,v*1.4,f"{v:.0f}",ha="center",fontsize=7)
fig.tight_layout(); fig.savefig(f"{W}/funnel_controls.png",dpi=130); plt.close(fig)
R=pd.read_csv(f"{W}/recovery_counts.csv"); fig,ax=plt.subplots(figsize=(9,4.8))
srcs=sorted(R.source.unique()); x=np.arange(len(srcs)); w=0.25
for j,sub in enumerate(("SC","SA","SB")):
    vals=[]
    for src in srcs:
        r=R[(R.subfield==sub)&(R.source==src)]; vals.append(float(r.n_pass_box.iloc[0]) if len(r) else 0)
    ax.bar(x+(j-1)*w,[max(v,0.4) for v in vals],width=w,label=sub)
ax.set_xticks(x); ax.set_xticklabels(srcs,fontsize=8); ax.set_ylabel("known LPV passing frozen box (log-ish)"); ax.set_yscale("log"); ax.set_title("Staged known-LPV pass counts through identical frozen boxes"); ax.legend()
fig.tight_layout(); fig.savefig(f"{W}/recovery_staged.png",dpi=130); plt.close(fig)
def tow(png,name):
    im=Image.open(png).convert("RGB")
    if im.width>1100: im=im.resize((1100,int(im.height*1100/im.width)))
    im.save(f"{S}/{name}",quality=78,method=6); print(name,os.path.getsize(f"{S}/{name}"),flush=True)
tow(f"{W}/colour_mag.png","colour_mag.webp"); tow(f"{W}/funnel_controls.png","funnel_controls.webp"); tow(f"{W}/recovery_staged.png","recovery_staged.webp")
if os.path.exists(f"{W}/pixel_montage.png"): tow(f"{W}/pixel_montage.png","pixel_montage.webp")
print("done figures",flush=True)
