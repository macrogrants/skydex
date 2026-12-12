import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_clusterpairs"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_clusterpairs/stamps",exist_ok=True)
G=pd.read_csv("work/muse_clusterpairs/galaxies_env_P21.csv"); tp=G.set_index("sid")
pairs=pd.read_parquet("work/muse_clusterpairs/pairs_dedup_P21.parquet")
prim=pairs[(pairs.primary)&(pairs.env_i=="CORE")&(pairs.env_j=="CORE")].copy()
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(int(a)),find(int(b))
    if ra!=rb: parent[max(ra,rb)]=min(ra,rb)
for a,b in zip(prim.sid_i,prim.sid_j): union(a,b)
systems={}
for s in set(prim.sid_i)|set(prim.sid_j): systems.setdefault(find(int(s)),[]).append(int(s))
syslist=[]
for root,mem in systems.items():
    sub=prim[prim.sid_i.isin(mem)&prim.sid_j.isin(mem)]
    syslist.append(dict(root=root,members=sorted(mem),min_theta=float(sub.theta.min()),n_edges=len(sub),cluster=int(tp.loc[sorted(mem)[0]].cluster_idx)))
syslist=sorted(syslist,key=lambda d:d["min_theta"])
print("core systems",len(syslist))
pd.DataFrame([dict(root=s["root"],members=";".join(map(str,s["members"])),min_theta=s["min_theta"],n_edges=s["n_edges"],cluster=s["cluster"]) for s in syslist]).to_csv("work/muse_clusterpairs/systems_core.csv",index=False)
SEL=syslist  # frozen: ALL core systems (16 <=40)
metafiles=[f for f in glob.glob("work/highz/cat/1084/meta_*.csv") if "1088" not in f]
meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in metafiles],ignore_index=True)
meta["mjd"]=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet").set_index("sid")
def l3key(cell,filt,t0):
    m=meta[(meta.cell==cell)&(meta.filt==filt)]
    if not len(m): return None,None
    i=int(np.argmin(np.abs(m.mjd.values-t0))) if np.isfinite(t0) else int(np.argmax(m.exptime.values))
    row=m.iloc[i]; return row.key.replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf"),row.visit
def ap_snr(stamp,cy,cx):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]; rr=np.hypot(yy-cy,xx-cx); ann=(rr>10)&(rr<=25)
    if ann.sum()<20 or not np.isfinite(stamp[ann]).any(): return np.nan,np.nan
    bg=float(np.nanmedian(stamp[ann])); noise=float(1.4826*np.nanmedian(np.abs(stamp[ann]-bg)))
    apmask=rr<=5; ap=float(np.nansum(stamp[apmask])); snr=(ap-bg*apmask.sum())/(noise*np.sqrt(apmask.sum())) if noise>0 else np.nan
    sub=stamp[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
    if np.isfinite(sub).any():
        iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    else: off=np.nan
    return off,snr
rows=[]; panels=[]
for si,sy in enumerate(SEL):
    mem=sy["members"]; mrows=[tp.loc[s] for s in mem]
    print(si,mem,"minth",sy["min_theta"],flush=True)
    for r in mrows:
        t0=float(P.loc[int(r.name)].t0_f158)
        key,visit=l3key(r.cell,"f158",t0)
        rec=dict(sysidx=si,sid=int(r.name),ra=float(r.ra),dec=float(r.dec),cell=r.cell,x=float(r.x),y=float(r.y),m_f158=float(r.m_f158),z_phot=float(r.z_phot),env="CORE",cluster=int(r.cluster_idx),rcl_as=float(r.rcl_as),l3key=key,visit=visit,ncov_f158=int(r.ncov_f158) if np.isfinite(r.ncov_f158) else np.nan)
        if key:
            try:
                cut,x0,y0=photlib.cutout(key,float(r.x),float(r.y),30); cy,cx=cut.shape[0]//2,cut.shape[1]//2
                off,snr=ap_snr(cut,cy,cx); rec.update(peak_offset_px=off,aperture_snr_r5=snr,stamp_finite_frac=float(np.isfinite(cut).mean()))
            except Exception as e: rec.update(note=f"fetch fail {e}")
        rows.append(rec)
    fig,axes=plt.subplots(1,2,figsize=(8,4))
    for ax,filt in zip(axes,["f158","f106"]):
        r0=mrows[0]; t0=float(P.loc[int(r0.name)].t0_f158); key,visit=l3key(r0.cell,filt,t0)
        if key is None: ax.set_title(f"{filt} no key"); ax.axis("off"); continue
        try:
            same=[r for r in mrows if r.cell==r0.cell]
            xs=np.array([r.x for r in same]); ys=np.array([r.y for r in same])
            half=int(np.clip(max(xs.max()-xs.min(),ys.max()-ys.min())/2+25,45,150)); cxm=float(xs.mean()); cym=float(ys.mean())
            cut,x0,y0=photlib.cutout(key,cxm,cym,half)
            v=np.nanpercentile(cut,[1,99.5]); ax.imshow(cut,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
            for r in same:
                ax.plot([float(r.x)-x0],[float(r.y)-y0],"r+",ms=11); ax.annotate(str(int(r.name)),(float(r.x)-x0,float(r.y)-y0),color="yellow",fontsize=6)
            ax.set_title(f"{filt} cell {r0.cell} half{half}px",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
        except Exception as e: ax.set_title(f"{filt} FAIL {e}"); ax.axis("off")
    clv=sy["cluster"]; mtv=sy["min_theta"]
    fig.suptitle(f"sys{si} cl{clv} sids {mem} minth {mtv:.2f}as",fontsize=8)
    fig.tight_layout(); fn=f"work/muse_clusterpairs/stamps/sys{si:02d}.png"; fig.savefig(fn,dpi=110); plt.close(fig); panels.append(fn)
Q=pd.DataFrame(rows); Q.to_csv("work/muse_clusterpairs/pixel_quant.csv",index=False)
print(Q.to_string(index=False))
fig,axes=plt.subplots(4,4,figsize=(16,14)); axes=axes.ravel()
import matplotlib.image as mpimg
for ax,fn in zip(axes,panels): ax.imshow(mpimg.imread(fn)); ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(panels):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_clusterpairs/pixel_montage16.png",dpi=100); plt.close(fig)
print("montage saved",len(panels))
