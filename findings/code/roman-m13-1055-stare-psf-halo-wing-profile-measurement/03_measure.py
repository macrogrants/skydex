import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen L2 measurement (RULES muse_m13halo). One worker; gate (<40, never >=48) checked before each image.
import sys, time, json
sys.path.insert(0,"code/muse_m13halo")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from calio import read_cal
from profilelib import profile_stamp, EDGES_PIX, HALF, NB
OUT="work/muse_m13halo"; SEED=20261214
BADQ=1|2; SATQ=2
def gate():
    while True:
        L=float(open("/proc/loadavg").read().split()[0])
        if L<40.0: return L
        print(f"[gate] load {L:.2f} >=40, waiting (never start >=48)",flush=True); time.sleep(20)
def load_cat(exp,filt,det):
    f=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{filt.lower()}.parquet"
    t=pd.read_parquet(f); return t
def neighbour_mask(shape, cx, cy, src_xy, self_xy, self_idx):
    mask=np.zeros(shape,bool)
    if len(src_xy)==0: return mask
    lo=np.array([cx-HALF,cy-HALF]); hi=np.array([cx+HALF,cy+HALF])
    sel=np.where((src_xy[:,0]>=lo[0]-8)&(src_xy[:,0]<=hi[0]+8)&(src_xy[:,1]>=lo[1]-8)&(src_xy[:,1]<=hi[1]+8))[0]
    for j in sel:
        if j==self_idx: continue
        sx,sy=src_xy[j]; ix,iy=int(round(sx-cx))+HALF,int(round(sy-cy))+HALF
        y0,y1=max(0,iy-8),min(shape[0],iy+9); x0,x1=max(0,ix-8),min(shape[1],ix+9)
        if y1<=y0 or x1<=x0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]
        mask[y0:y1,x0:x1] |= (xx-ix)**2+(yy-iy)**2<=64
    return mask
def measure_one(data_njy, dq, cx, cy, src_xy, self_idx, tree, theta):
    ix,iy=int(round(cx)),int(round(cy))
    if ix-HALF<0 or iy-HALF<0 or ix+HALF>=data_njy.shape[1] or iy+HALF>=data_njy.shape[0]:
        return None
    stamp=data_njy[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1].copy()
    dstamp=dq[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1]
    sat_core=bool((((dstamp[HALF-18:HALF+19,HALF-18:HALF+19].astype(np.uint32)&SATQ)!=0)).any())
    nmask=neighbour_mask(stamp.shape,ix,iy,src_xy,None,self_idx)
    valid=np.isfinite(stamp)&(~nmask)&(((dstamp.astype(np.uint32)&BADQ)==0))
    prof=profile_stamp(stamp,valid,theta_rot=theta)
    return sat_core,prof,stamp
def main():
    rng=np.random.default_rng(SEED)
    exps=pd.read_csv(f"{OUT}/exposures_candidate.csv",dtype={"prog":str,"exp":str})
    cand=pd.read_csv(f"{OUT}/targets_bright_candidates.csv",dtype={"prog":str,"exp":str})
    faint=pd.read_csv(f"{OUT}/targets_faint.csv",dtype={"prog":str,"exp":str})
    candB=pd.read_csv(f"{OUT}/targets_brightB_candidates.csv",dtype={"prog":str,"exp":str}) if os.path.exists(f"{OUT}/targets_brightB_candidates.csv") else cand.iloc[0:0]
    faintB=pd.read_csv(f"{OUT}/targets_faintB.csv",dtype={"prog":str,"exp":str}) if os.path.exists(f"{OUT}/targets_faintB.csv") else faint.iloc[0:0]
    candC=pd.read_csv(f"{OUT}/targets_brightC_candidates.csv",dtype={"prog":str,"exp":str}) if os.path.exists(f"{OUT}/targets_brightC_candidates.csv") else cand.iloc[0:0]
    done=set()
    if os.path.exists(f"{OUT}/measure_done.txt"):
        for line in open(f"{OUT}/measure_done.txt"):
            p=line.split(); 
            if len(p)>=3: done.add((p[0],int(p[2])))
    prof_path=f"{OUT}/profiles_long.csv"; star_path=f"{OUT}/stars_measured.csv"
    example_done=set()
    # group jobs by image
    jobs={}
    def _add(df,kind):
        for _,r in df.iterrows(): jobs.setdefault((str(r.prog),str(r.exp),str(r.filt),str(r.visit),int(r.det)),{"bright":[],"faint":[],"brightB":[],"faintB":[],"brightC":[]})[kind].append(r)
    _add(cand,"bright"); _add(faint,"faint"); _add(candB,"brightB"); _add(faintB,"faintB"); _add(candC,"brightC")
    keys=sorted([k for k in jobs if (k[1],k[3]) not in done])
    print(f"images todo {len(keys)} of {len(jobs)}",flush=True)
    for ik,key in enumerate(keys):
        prog,exp,filt,visit,det=key
        L=gate(); t0=time.time()
        lkey=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt.lower()}_cal.asdf"
        try:
            arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
        except Exception as e:
            print("READ_FAIL",key,repr(e)[:160],flush=True); continue
        data=np.asarray(arr["data"],dtype=np.float32); dq=np.asarray(arr["dq"]); njy=float(meta["njy_per_pix"])
        cat=load_cat(exp,filt,det)
        src_xy=np.c_[cat.x_psf.values.astype(float),cat.y_psf.values.astype(float)]
        flux=cat.psf_flux.values.astype(float); magv=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
        tree=cKDTree(src_xy[np.isfinite(src_xy).all(axis=1)]) if len(src_xy) else None
        # image background: sampled every 4th pix, good DQ, >8 pix from any catalogue source
        samp=data[::4,::4]; sdq=dq[::4,::4]
        ys,xs=np.mgrid[0:data.shape[0]:4,0:data.shape[1]:4]
        pts=np.c_[xs.ravel(),ys.ravel()]
        good=((sdq.astype(np.uint32)&BADQ)==0).ravel()&np.isfinite(samp).ravel()
        if tree is not None and len(tree.data):
            dd,_=tree.query(pts,k=1); good &= dd>8.0
        bg=float(np.median(samp.ravel()[good])) if good.any() else 0.0
        data_njy=(data.astype(np.float32)-np.float32(bg))*np.float32(njy)
        rows=[]; srows=[]
        kept=0; kept_by={}
        thetas={}
        for KIND in ("bright","brightB","brightC"):
         kept_by[KIND]=0
         for r in sorted(jobs[key][KIND],key=lambda z:int(z.test_rank)):
            cx,cy=int(round(r.x)),int(round(r.y))
            theta=float(rng.uniform(0,2*np.pi)); thetas[r.star_id]=theta
            res=measure_one(data_njy,dq,float(r.x),float(r.y),src_xy,int(r.cat_idx),tree,theta)
            sat=bool(res[0]) if res else True
            srows.append(dict(star_id=r.star_id,kind=KIND,prog=prog,filt=filt,visit=visit,exp=exp,det=det,test_rank=int(r.test_rank),cat_idx=int(r.cat_idx),x=float(r.x),y=float(r.y),ra=float(r.ra),dec=float(r.dec),r_clust_arcmin=float(r.r_clust_arcmin),radial_stratum=str(r.radial_stratum),mag=float(r.mag),psf_flux=float(r.psf_flux),saturated=sat,kept=False))
            if res is None or sat or kept_by[KIND]>=2: continue
            kept_by[KIND]+=1; kept+=1; srows[-1]["kept"]=True
            _,prof,stamp=res
            for i in range(NB):
                rows.append(dict(prog=prog,filt=filt,visit=visit,exp=exp,det=det,star_id=r.star_id,kind=KIND,ra=float(r.ra),dec=float(r.dec),r_clust_arcmin=float(r.r_clust_arcmin),radial_stratum=str(r.radial_stratum),mag=float(r.mag),psf_flux=float(r.psf_flux),x=float(r.x),y=float(r.y),bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),mean_njy_pix=float(prof["mean"][i]),median_njy_pix=float(prof["median"][i]),n_good=int(prof["n_good"][i]),quad0=float(prof["quad"][i,0]),quad1=float(prof["quad"][i,1]),quad2=float(prof["quad"][i,2]),quad3=float(prof["quad"][i,3]),quadrot0=float(prof["quad_rot"][i,0]),quadrot1=float(prof["quad_rot"][i,1]),quadrot2=float(prof["quad_rot"][i,2]),quadrot3=float(prof["quad_rot"][i,3])))
            # example stamp: first kept bright per prog+filt
            gk=(filt,visit)
            if KIND=="bright" and gk not in example_done:
                example_done.add(gk)
                crop=stamp[HALF-500:HALF+501,HALF-500:HALF+501]
                np.savez_compressed(f"{OUT}/example_stamp_{prog}_{filt}_{visit}.npz",stamp=crop,x=float(r.x),y=float(r.y),mag=float(r.mag),exp=exp,det=det)
            # offset control for kept bright
            ox,oy=float(r.x)+350,float(r.y)-350
            off_ok=(1020<=ox<=3068 and 1020<=oy<=3068)
            if off_ok and tree is not None:
                bright20=src_xy[np.isfinite(magv)&(magv<20.0)]
                if len(bright20):
                    dmin=np.min(np.hypot(bright20[:,0]-ox,bright20[:,1]-oy)); off_ok=dmin>=60.0
            if off_ok:
                res2=measure_one(data_njy,dq,ox,oy,src_xy,-999,tree,theta)
                if res2 is not None:
                    _,prof2,_=res2
                    for i in range(NB):
                        rows.append(dict(prog=prog,filt=filt,visit=visit,exp=exp,det=det,star_id=r.star_id+"_off",kind=("offset" if KIND=="bright" else ("offsetB" if KIND=="brightB" else "offsetC")),ra=float(r.ra),dec=float(r.dec),r_clust_arcmin=float(r.r_clust_arcmin),radial_stratum=str(r.radial_stratum),mag=float(r.mag),psf_flux=float(r.psf_flux),x=ox,y=oy,bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),mean_njy_pix=float(prof2["mean"][i]),median_njy_pix=float(prof2["median"][i]),n_good=int(prof2["n_good"][i]),quad0=float(prof2["quad"][i,0]),quad1=float(prof2["quad"][i,1]),quad2=float(prof2["quad"][i,2]),quad3=float(prof2["quad"][i,3]),quadrot0=float(prof2["quad_rot"][i,0]),quadrot1=float(prof2["quad_rot"][i,1]),quadrot2=float(prof2["quad_rot"][i,2]),quadrot3=float(prof2["quad_rot"][i,3])))
            srows[-1]["offset_ok"]=bool(off_ok)
        for FKIND in ("faint","faintB"):
         for r in sorted(jobs[key][FKIND],key=lambda z:int(z.test_rank)):
            theta=float(rng.uniform(0,2*np.pi))
            res=measure_one(data_njy,dq,float(r.x),float(r.y),src_xy,int(r.cat_idx),tree,theta)
            sat=bool(res[0]) if res else True
            srows.append(dict(star_id=r.star_id,kind=FKIND,prog=prog,filt=filt,visit=visit,exp=exp,det=det,test_rank=int(r.test_rank),cat_idx=int(r.cat_idx),x=float(r.x),y=float(r.y),ra=float(r.ra),dec=float(r.dec),r_clust_arcmin=float(r.r_clust_arcmin),radial_stratum=str(r.radial_stratum),mag=float(r.mag),psf_flux=float(r.psf_flux),saturated=sat,kept=bool(res is not None and not sat)))
            if res is None or sat: continue
            _,prof,_=res
            for i in range(NB):
                rows.append(dict(prog=prog,filt=filt,visit=visit,exp=exp,det=det,star_id=r.star_id,kind=FKIND,ra=float(r.ra),dec=float(r.dec),r_clust_arcmin=float(r.r_clust_arcmin),radial_stratum=str(r.radial_stratum),mag=float(r.mag),psf_flux=float(r.psf_flux),x=float(r.x),y=float(r.y),bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),mean_njy_pix=float(prof["mean"][i]),median_njy_pix=float(prof["median"][i]),n_good=int(prof["n_good"][i]),quad0=float(prof["quad"][i,0]),quad1=float(prof["quad"][i,1]),quad2=float(prof["quad"][i,2]),quad3=float(prof["quad"][i,3]),quadrot0=float(prof["quad_rot"][i,0]),quadrot1=float(prof["quad_rot"][i,1]),quadrot2=float(prof["quad_rot"][i,2]),quadrot3=float(prof["quad_rot"][i,3])))
        if rows:
            pd.DataFrame(rows).to_csv(prof_path,mode="a",header=not os.path.exists(prof_path),index=False)
        if srows:
            pd.DataFrame(srows).to_csv(star_path,mode="a",header=not os.path.exists(star_path),index=False)
        with open(f"{OUT}/measure_done.txt","a") as f: f.write(f"{exp} {filt} {det} bg_njy_pix={bg*njy:.3f} kept_bright={kept} secs={time.time()-t0:.1f} load={L:.2f}\n")
        print(f"{ik+1}/{len(keys)} {prog} {filt} {visit} {exp[-4:]} wfi{det:02d} kept={kept} rows={len(rows)} {time.time()-t0:.1f}s load={L:.2f}",flush=True)
        del data,dq,data_njy,arr
    print("DONE")
if __name__=="__main__": main()
