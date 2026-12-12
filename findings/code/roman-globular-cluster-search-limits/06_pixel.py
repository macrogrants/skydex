import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0,"code/highz"); import cellwcs
sys.path.insert(0,"code/muse_gc"); import l3io
VIS={"NGC1433":("1089","05033001001001"),"NGC3213":("1020","03002001005001"),"NGC7145":("1020","05017001001001"),"PGC028923":("1049","01001001002002")}
PEAK={"NGC1433":21.28,"NGC3213":23.21,"NGC7145":23.36,"PGC028923":23.72}
keys=set()
for l in open("data/index/keys.tsv"):
    k=l.split("\t")[0]
    if "/L3/" in k and k.endswith("_coadd.asdf"): keys.add(k)
rows=[]
os.makedirs("work/muse_gc/pixel",exist_ok=True)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
for name,(prog,visit) in VIS.items():
    C=pd.read_csv(f"work/muse_gc/results/{name}_gcbox_primary.csv")
    C["dmag"]=(C.mag_158-PEAK[name]).abs()
    top=C.sort_values(["dmag","r_kpc"]).head(2)
    cache={}
    for rank,r in enumerate(top.itertuples()):
        cell=r.cell
        key=f"roman/public/{prog}/L3/r0{prog}_p_v{visit}_{cell}_f158_coadd.asdf"
        rec=dict(target=name,rank=rank,ra=r.ra,dec=r.dec,cell=cell,mag158=r.mag_158,col=r.col_062_158,r_kpc=r.r_kpc,key=key)
        if key not in keys:
            rec.update(status="L3 file not in keys index"); rows.append(rec); print(rec); continue
        try:
            if cell not in cache:
                img=l3io.read_array(key,"data"); cache[cell]=img
                print(name,cell,"image",img.shape,flush=True)
            img=cache[cell]
            x,y=cellwcs.sky2pix(prog,cell,r.ra,r.dec); xi,yi=int(round(x)),int(round(y))
            st=img[yi-15:yi+16,xi-15:xi+16]
            if st.shape!=(31,31) or not np.isfinite(st).any():
                rec.update(status=f"stamp bad shape={st.shape} x={x:.1f} y={y:.1f}"); rows.append(rec); continue
            pk=np.unravel_index(np.nanargmax(st),st.shape)
            # background-subtracted moments within r<=7px
            yy,xx=np.mgrid[-15:16,-15:16]; rr=np.hypot(xx,yy)
            bg=np.nanmedian(st[(rr>=12)&(rr<=15)])
            w=np.clip(st-bg,0,None); w[rr>7]=0
            if w.sum()<=0: rec.update(status="no flux in stamp"); rows.append(rec); continue
            cx=(w*xx).sum()/w.sum(); cy=(w*yy).sum()/w.sum()
            exx=(w*(xx-cx)**2).sum()/w.sum(); eyy=(w*(yy-cy)**2).sum()/w.sum(); exy=(w*(xx-cx)*(yy-cy)).sum()/w.sum()
            tr=exx+eyy; det=exx*eyy-exy**2
            disc=np.sqrt(max(tr*tr/4-det,0)); l1=tr/2+disc; l2=max(tr/2-disc,1e-9)
            ell=1-np.sqrt(l2/l1)
            # catalogue r50 as sanity (arcsec)
            rec.update(status="ok",pix_x=round(float(x),1),pix_y=round(float(y),1),
                       peak_dy=int(pk[0]-15),peak_dx=int(pk[1]-15),
                       cen_dx=round(float(cx),2),cen_dy=round(float(cy),2),
                       moment_ell=round(float(ell),3),rmyx=round(float(np.sqrt(tr)),2),
                       cat_r50_158=float(r.fluxfrac_radius_50_158),cat_ell_158=float(r.ellipticity_158))
            pointlike = (abs(pk[0]-15)<=2 and abs(pk[1]-15)<=2 and ell<0.6)
            rec["pixel_pointlike"]=bool(pointlike)
            fig,ax=plt.subplots(figsize=(3.2,3.2))
            lo,hi=np.nanpercentile(st,[5,99.5])
            ax.imshow(st,vmin=lo,vmax=hi,cmap="inferno",origin="lower")
            ax.plot(15,15,"+",color="cyan",ms=10,mew=1.5); ax.set_title(f"{name} rank{rank} mag{r.mag_158:.2f} r{r.r_kpc:.1f}kpc",fontsize=8); ax.axis("off")
            fn=f"work/muse_gc/pixel/{name}_top{rank}.png"; fig.savefig(fn,dpi=110,bbox_inches="tight"); plt.close(fig)
            rec["figure"]=fn
        except Exception as e:
            rec.update(status="FAILED "+repr(e)[:120])
        rows.append(rec); print(rec,flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_gc/results/pixel_top2.csv",index=False)
print(R.to_string(index=False))
