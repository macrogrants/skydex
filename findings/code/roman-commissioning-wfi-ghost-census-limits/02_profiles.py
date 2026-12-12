import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Radial annular profiles on L3 coadd data blocks (range reads), identical pipeline for stars and controls.
Per RULES_2026-12-12.md. Outputs profiles.csv, injections.csv, profile_log.txt. No image files retained.
Usage: 02_profiles.py [--limit-cells N]"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_ghostcensus"); import l3io
OUT="work/muse_ghostcensus"; PIX=0.055
EDGES=np.array([3,5,8,12,18,27,40,60],dtype=float); EDPX=EDGES/PIX
def ab_sb(mjysr):
    mjysr=np.asarray(mjysr,dtype=float)
    return np.where(mjysr>0,-2.5*np.log10(np.maximum(mjysr,1e-30)*1e6/4.254517e10/3631.0),np.nan)
def sb_from_ab(mu):
    # inverse: mu = -2.5log10(S*1e6/4.254517e10/3631) -> S MJy/sr
    return (10**(-0.4*np.asarray(mu)))*(4.254517e10/1e6)*3631.0
def annuli(img,cx,cy):
    R=int(np.ceil(EDPX[-1]))+2
    x1,x2=max(0,int(cx)-R),min(img.shape[1],int(cx)+R+1); y1,y2=max(0,int(cy)-R),min(img.shape[0],int(cy)+R+1)
    crop=img[y1:y2,x1:x2].astype(np.float64)
    yy,xx=np.mgrid[y1:y2,x1:x2]
    rr=np.hypot(xx-cx,yy-cy)
    out=[]
    for i in range(len(EDGES)-1):
        m=(rr>=EDPX[i])&(rr<EDPX[i+1])&np.isfinite(crop)
        v=crop[m]
        out.append((float(np.median(v)) if len(v) else np.nan,float(np.mean(v)) if len(v) else np.nan,int(len(v))))
    return out, (crop,rr)
def main():
    limit=None
    if "--limit-cells" in sys.argv: limit=int(sys.argv[sys.argv.index("--limit-cells")+1])
    sel=pd.read_csv(OUT+"/selected_cells.csv",dtype={"visit":str}); stars=pd.read_csv(OUT+"/bright_stars.csv",dtype={"visit":str}); ctrls=pd.read_csv(OUT+"/controls.csv",dtype={"visit":str})
    if limit: sel=sel.head(limit)
    rows=[]; inj=[]; log=[]
    for _,r in sel.iterrows():
        cid=r.cell_id
        hdr=l3io.header(r.key); img=l3io.read_array(r.key,"data",hdr=hdr)
        log.append(f"{cid} shape={img.shape} dtype={img.dtype} median={float(np.nanmedian(img[::10,::10])):.4g}")
        print(log[-1],flush=True)
        # stars
        ss=stars[stars.cell_id==cid]
        for j,s in enumerate(ss.itertuples()):
            out,_=annuli(img,s.x,s.y)
            for i,(med,mean,n) in enumerate(out): rows.append(dict(cell_id=cid,prog=int(r.prog),filt=r.filt,visit=str(r.visit),cell=r.cell,kind="star",idx=j,x=s.x,y=s.y,ab_psf=s.ab_psf,ra=s.ra,dec=s.dec,bin=i,rlo=EDGES[i],rhi=EDGES[i+1],median=med,mean=mean,n=n,mu=ab_sb(med)))
        cc=ctrls[ctrls.cell_id==cid]
        for j,s in enumerate(cc.itertuples()):
            out,(crop,rr)=annuli(img,s.x,s.y)
            for i,(med,mean,n) in enumerate(out): rows.append(dict(cell_id=cid,prog=int(r.prog),filt=r.filt,visit=str(r.visit),cell=r.cell,kind="control",idx=j,x=s.x,y=s.y,ab_psf=np.nan,ra=np.nan,dec=np.nan,bin=i,rlo=EDGES[i],rhi=EDGES[i+1],median=med,mean=mean,n=n,mu=ab_sb(med)))
            # injections: constant ring 12-27 arcsec at mu 24,25,26 on a copy of the crop
            ring=(rr>=EDPX[3])&(rr<EDPX[5])
            base_med=[o[0] for o in out]
            for mu_in in (24.0,25.0,26.0):
                add=float(sb_from_ab(mu_in)); crop2=crop.copy(); crop2[ring]+=add
                rec=[]
                for i in (3,4):
                    m=(rr>=EDPX[i])&(rr<EDPX[i+1])&np.isfinite(crop2); rec.append(float(np.median(crop2[m]))-base_med[i])
                inj.append(dict(cell_id=cid,ctrl_idx=j,mu_in=mu_in,add_mjysr=add,rec_12_18=rec[0],rec_18_27=rec[1],frac_12_18=rec[0]/add,frac_18_27=rec[1]/add))
        del img
    pd.DataFrame(rows).to_csv(OUT+"/profiles.csv",index=False); pd.DataFrame(inj).to_csv(OUT+"/injections.csv",index=False)
    open(OUT+"/profile_log.txt","w").write("\n".join(log)+"\n"); print("rows",len(rows),"inj",len(inj),flush=True)
if __name__=="__main__": main()
