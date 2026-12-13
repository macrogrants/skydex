import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures for muse_lmcwr entry: colour-colour locus+box, funnel controls,
# saturation-by-mag counts, pixel montage. All PNG, checked non-blank + size.
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"; FIG=f"{W}/fig"; os.makedirs(FIG,exist_ok=True)
def check(fn):
    from PIL import Image
    im=np.asarray(Image.open(fn).convert("L"),dtype=float); sz=os.path.getsize(fn)
    print(fn,"size",sz,"std",round(float(im.std()),1),flush=True)
    assert im.std()>1 and sz<150000, f"figure blank/too big {fn}"
    return fn
ctl=pd.read_csv(f"{W}/control_counts.csv"); mag=pd.read_csv(f"{W}/counts_by_mag.csv")
PU=pd.read_csv(f"{W}/passers_U.csv")
# saturation by mag (Tier S)
S=mag[mag.tier=="S"].copy()
fig,ax=plt.subplots(figsize=(8,4.2))
ax.bar(S.lo+0.25,S.n_parent,width=0.45,label="Tier S parent")
ax.plot(S.lo+0.25,S.n_box,"ro-",ms=4,label="in WR box (diagnostic)")
ax.set_yscale("log"); ax.set_xlabel("F158 mag (bin centre)"); ax.set_ylabel("sources (log)")
ax2=ax.twinx(); ax2.plot(S.lo+0.25,S.frac_both_unsat,"g^--",ms=4,label="both-unsat frac")
ax2.set_ylabel("both-unsat fraction"); ax2.set_ylim(-0.05,1.05)
ax.set_title("Saturation audit: Tier S parent, WR-box counts, both-unsat fraction",fontsize=10)
h1,l1=ax.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
ax.legend(h1+h2,l1+l2,fontsize=7,loc="lower left"); fig.tight_layout()
f1=(f"{FIG}/saturation_counts.png"); fig.savefig(f1,dpi=100); plt.close(fig); check(f1)
# funnel controls
fig,ax=plt.subplots(figsize=(8,4.2))
labels=[]; vals=[]; errs=[]; cols=[]
for _,r in ctl.iterrows():
    for lab,v in [("real",r.n_box),("shift+0.30",r.shift_p030),("shift+0.15",r.shift_p015),("shift-0.15",r.shift_m015),("shift-0.30",r.shift_m030),("mirror",r.n_mirror)]:
        labels.append(f"{r.tier} {lab}"); vals.append(max(v,0.5)); cols.append("tab:red" if lab=="real" else "tab:blue")
    labels.append(f"{r.tier} shuffle"); vals.append(max(r.shuffle_mean,0.5)); errs.append(r.shuffle_sd); cols.append("tab:orange")
ax.bar(range(len(vals)),vals,color=cols,yerr=[e if i<999 else 0 for e in errs]+[0]*(len(vals)-len(errs)) if False else None)
ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels,rotation=45,ha="right",fontsize=7)
ax.set_yscale("log"); ax.set_ylabel("sources (log, min 0.5)"); ax.set_title("Real vs frozen controls (per tier)",fontsize=10)
fig.tight_layout(); f2=(f"{FIG}/funnel_controls.png"); fig.savefig(f2,dpi=100); plt.close(fig); check(f2)
# colour-colour: TierU parent sample from matched_all (same qual as 01, reduced cols)
cols_needed=["det","ra","dec","nn","sharp","ext","sat1","sat2","n1","n2","common","m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213","sn_f062","sn_f087","sn_f106","sn_f129","sn_f158","sn_f184","sn_f213"]
M=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet",columns=cols_needed)
for f in ["f062","f087","f106","f129","f158","f184","f213"]:
    pass
M["c062_158"]=M.m_f062-M.m_f158; M["c158_213"]=M.m_f158-M.m_f213
valid=M.common.values&(M.n1.values>=150)&(M.n2.values>=450)
fin=np.isfinite(M[["m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213"]].values).all(axis=1)
qual=(valid&fin&(M.sn_f158.values>=10)&(M.sn_f062.values>=5)&(M.sn_f087.values>=5)&(M.sn_f106.values>=5)&(M.sn_f129.values>=5)&(M.sn_f184.values>=5)&(M.sn_f213.values>=5)&(M.sharp.values>=0.30)&(M.sharp.values<=1.30)&(M.ext.values==False)&(M.nn.values>=1.2)&(M.sat1.values<=0.2)&(M.sat2.values<=0.2)&(M.m_f158.values>=18)&(M.m_f158.values<=23))
T=M[qual]; print("TierU parent for fig",len(T),flush=True)
rng=np.random.default_rng(1); samp=T.iloc[rng.choice(len(T),size=min(120000,len(T)),replace=False)]
fig,ax=plt.subplots(figsize=(8,5))
ax.hist2d(samp.c062_158,samp.c158_213,bins=[np.linspace(-2.5,2.0,90),np.linspace(-1.2,1.2,60)],cmin=1,cmap="viridis")
ax.add_patch(plt.Rectangle((-2.5,-0.40),-0.50+2.5,1.2+0.40,fill=False,edgecolor="red",lw=1.5))
ax.plot(PU.c062_158,PU.c158_213,"r.",ms=7,label=f"TierU passers ({len(PU)})")
try:
    sim=pd.read_csv(f"{W}/simbad_cone045_matched.csv")
    em=sim[sim.otype.isin(["Em*","Be*"])]
    if len(em): ax.plot(em.c062_158 if "c062_158" in em else em.m_f062-em.m_f158,em.c158_213,"kx",ms=6,label="known Be*/Em* matched")
except Exception as ex: print("em plot skipped",ex,flush=True)
ax.set_xlim(-2.5,2.0); ax.set_ylim(-1.2,1.2); ax.set_xlabel("F062-F158"); ax.set_ylabel("F158-F213")
ax.set_title("Tier U parent colour-colour (red box = frozen WR blue+IR cuts in this plane)",fontsize=10)
ax.legend(fontsize=8); fig.tight_layout()
f3=(f"{FIG}/colour_colour.png"); fig.savefig(f3,dpi=100); plt.close(fig); check(f3)
# pixel montage
try:
    Z=np.load(f"{W}/pixel_cutouts.npz")
    keys=sorted(set(int(k.split("_")[0][1:]) for k in Z.files))
    fig,axes=plt.subplots(max(len(keys),1),2,figsize=(8,2.2*max(len(keys),1)))
    axes=np.atleast_2d(axes)
    for j,n in enumerate(keys):
        for k,f in enumerate(["f158","f213"]):
            ax=axes[j,k]; key=f"r{n}_{f}"
            if key in Z.files:
                d=Z[key]; v=np.nanpercentile(d,[1,99.5]); ax.imshow(d,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
                ax.plot(15,15,"r+",ms=8)
            ax.set_title(f"passer {n} {f}",fontsize=8); ax.axis("off")
    fig.tight_layout(); f4=f"{FIG}/pixel_montage.png"; fig.savefig(f4,dpi=100); plt.close(fig); check(f4)
except Exception as ex:
    print("montage failed",type(ex).__name__,ex,flush=True); raise
print("figures done",flush=True)
