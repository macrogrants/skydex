import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT=f"{ROOT}/work/muse_wdbulge/results"; FIG=f"{ROOT}/work/muse_wdbulge/figs"; os.makedirs(FIG,exist_ok=True)
rng=np.random.default_rng(20261213)
L=[]
def cmdplot(tag,df,mcol,xcol,xlab,ylab,title,lo,hi):
    d=df.copy()
    if len(d)>60000: d=d.iloc[rng.choice(len(d),60000,replace=False)]
    fig,ax=plt.subplots(figsize=(6.2,4.6),dpi=150)
    h,xe,ye,_im=ax.hist2d(d[xcol].values,d[mcol].values,bins=[np.linspace(-3,7,100),np.linspace(17.5,26.5,90)],cmap="viridis",norm=None)
    ax.set_yscale("linear"); ax.invert_yaxis()
    import matplotlib.colors as mc
    for sh,lab,sty in [(0,"frozen box","-"),(0.7,"blue-shifted -0.7","--"),(-0.7,"red-shifted +0.7","--")]:
        blo,bhi=lo-sh,hi-sh
        ax.plot([blo,bhi,bhi,blo,blo],[18,18,23,23,18],color="red" if sh==0 else "white",ls=sty,lw=1.2,label=lab)
    ax.set_xlabel(xlab); ax.set_ylabel(ylab); ax.set_title(title); ax.legend(fontsize=7,loc="upper right")
    ax.set_xlim(-3,7); ax.set_ylim(26.5,17.5)
    p=f"{FIG}/{tag}.png"; fig.tight_layout(); fig.savefig(p); plt.close(fig)
    L.append(f"fig {tag}.png {os.path.getsize(p)} bytes")
p1=pd.read_parquet(f"{OUT}/clean_p1.parquet")
cmdplot("cmd_p1",p1,"m158","C1","F106-F158 (mag)","F158 mag (single exposure)","P1 Oct 12 trio, clean point sources",-1.5,0.10)
q=pd.read_parquet(f"{OUT}/clean_p2.parquet")
loc=pd.read_csv(f"{OUT}/p2_pointing_locus.csv"); keep=set(zip(loc[loc.med<3.60].exp184,loc[loc.med<3.60].det))
qr=q[[(e,d) in keep for e,d in zip(q.exp184,q.det)]].copy()
cmdplot("cmd_p2",qr,"m184","C1","F062-F184 (mag)","F184 mag (single exposure)","P2 F062/F184 low-reddening pointings",-2.6,0.20)
# dedupe gauge: unique 0.3arcsec grid cells in restricted P2 clean
gx=np.round(qr.ra.values*3600/0.3).astype(np.int64); gy=np.round(qr.dec.values*3600/0.3).astype(np.int64)
uniq=qr.assign(gx=gx,gy=gy).drop_duplicates(["gx","gy"])
L.append(f"P2 restricted clean rows={len(qr)} unique 0.3as-grid positions={len(uniq)} (duplication factor {len(qr)/max(len(uniq),1):.2f})")
# passers nn fractions
for tag,cf,nncol in [("P1","passers_p1.parquet","nn158"),("P2","passers_p2.parquet","nn184")]:
    d=pd.read_parquet(f"{OUT}/{cf}")
    L.append(f"{tag} passers A/B={len(d)} nn>=1as frac={float((d[nncol]>=1).mean()):.3f} nn median={float(d[nncol].median()):.2f}as")
# pixel dispositions (frozen sec6 operationalised)
px=pd.read_csv(f"{OUT}/pixel_vetting.csv")
def pv(r):
    if str(r["status"])!="ok": return "FAIL (no pixel read)"
    okc=np.isfinite(r["centroid_off_px"]) and (r["centroid_off_px"]*0.11<0.3)
    gr=r["growth_ratio_to_stars"] if "growth_ratio_to_stars" in px.columns else np.nan
    okg=np.isfinite(r["growth"] ) and np.isfinite(r["growth_stars_median"]) and (0.85 <= (r["growth"]/r["growth_stars_median"]) <= 1.20)
    okl=np.isfinite(r["latent_frac"]) and (r["latent_frac"]<0.20)
    return "PASS" if (okc and okg and okl) else f"FAIL (cent={okc} growth={okg} latent={okl})"
px["verdict"]=[pv(r) for _,r in px.iterrows()]
px.to_csv(f"{OUT}/pixel_vetting.csv",index=False)
for _,r in px.iterrows():
    _sub=r["sub"]; _kind=r["kind"]; _ra=r["ra"]; _dec=r["dec"]; _mr=r["mref"]; _gr=r["growth"]; _gs=r["growth_stars_median"]; _co=r["centroid_off_px"]; _lf=r["latent_frac"]; _vd=r["verdict"]
    L.append(f"pixel {_sub} {_kind} ra={_ra:.5f} dec={_dec:.5f} mref={_mr:.2f} growth={_gr:.3f} stars_med={_gs:.3f} centoff_px={_co:.2f} latent_frac={_lf:.2e} verdict={_vd}")
L.append(f"pixel PASS count={int((px.verdict==chr(80)+chr(65)+chr(83)+chr(83)).sum())}/{len(px)}")
txt="\n".join(L); open(f"{OUT}/summary_extra.txt","w").write(txt+"\n"); print(txt); print("DONE08")
