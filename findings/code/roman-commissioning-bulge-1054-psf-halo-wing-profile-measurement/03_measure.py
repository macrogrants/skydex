import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen L2 measurement (RULES.md; bulge adaptation of muse_psfhalo PR1061
# method, identical estimator/bins/masks/saturation rule). Isolation is
# enforced at selection (01_select.py). One worker; gate checked before
# each image: wait while 1-min load >=40, never start at >=48.
import sys, time, json
sys.path.insert(0,"code/muse_bulgehalo")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from calio import read_cal
from profilelib import profile_stamp, grids, EDGES_PIX, HALF, NB
OUT="work/muse_bulgehalo"; SEED=20261214
BADQ=1|2; SATQ=2
def gate():
    while True:
        L=float(open("/proc/loadavg").read().split()[0])
        if L<40.0: return L
        print(f"[gate] load {L:.2f} >=40 (never>=48), waiting",flush=True); time.sleep(20)
def load_cat(exp,filt,det):
    f=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{filt.lower()}.parquet"
    return pd.read_parquet(f)
from scipy.ndimage import binary_dilation
def _disk(r):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    return (xx**2+yy**2)<=r*r
_DISK3=_disk(3); _DISK8=_disk(8)
def neighbour_mask(shape, cx, cy, src_xy, src_mag, self_idx, target_mag):
    # Amendment A1 (RULES.md): 3-pix discs for neighbours with mag>=target,
    # 8-pix discs for brighter neighbours; implemented by dilation of centre
    # pixels on an 8-pix padded canvas. Self source excluded.
    mask=np.zeros(shape,bool)
    if len(src_xy)==0: return mask
    lo=np.array([cx-HALF,cy-HALF]); hi=np.array([cx+HALF,cy+HALF])
    sel=np.where((src_xy[:,0]>=lo[0]-8)&(src_xy[:,0]<=hi[0]+8)&(src_xy[:,1]>=lo[1]-8)&(src_xy[:,1]<=hi[1]+8))[0]
    if len(sel)==0: return mask
    sel=np.array([j for j in sel if j!=self_idx],dtype=int)
    if len(sel)==0: return mask
    ix=np.round(src_xy[sel,0]-cx).astype(int)+HALF+8
    iy=np.round(src_xy[sel,1]-cy).astype(int)+HALF+8
    padshape=(shape[0]+16,shape[1]+16)
    bright=src_mag[sel]<target_mag
    for sub,st in ((~bright,_DISK3),(bright,_DISK8)):
        if not sub.any(): continue
        can=np.zeros(padshape,bool)
        yy=np.clip(iy[sub],0,padshape[0]-1); xx=np.clip(ix[sub],0,padshape[1]-1)
        can[yy,xx]=True
        mask |= binary_dilation(can,structure=st)[8:-8,8:-8]
    return mask
def measure_one(data_njy, dq, cx, cy, src_xy, self_idx, theta, src_mag=None, target_mag=np.nan):
    ix,iy=int(round(cx)),int(round(cy))
    if ix-HALF<0 or iy-HALF<0 or ix+HALF>=data_njy.shape[1] or iy+HALF>=data_njy.shape[0]:
        return None
    stamp=data_njy[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1].copy()
    dstamp=dq[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1]
    sat_core=bool((((dstamp[HALF-18:HALF+19,HALF-18:HALF+19].astype(np.uint32)&SATQ)!=0)).any())
    if src_mag is None: src_mag=np.full(len(src_xy),np.nan)
    nmask=neighbour_mask(stamp.shape,ix,iy,src_xy,src_mag,self_idx,target_mag if target_mag==target_mag else 99.0)
    valid=np.isfinite(stamp)&(~nmask)&(((dstamp.astype(np.uint32)&BADQ)==0))
    prof=profile_stamp(stamp,valid,theta_rot=theta)
    return sat_core,prof,stamp,nmask
def prof_rows(key, star_id, kind, mag, psf_flux, x, y, prof):
    tot=grids()["counts"][:NB].astype(float)
    rows=[]
    for i in range(NB):
        rows.append(dict(prog="1054",filt=key[2],exp=key[1],det=key[3],star_id=star_id,kind=kind,mag=float(mag),psf_flux=float(psf_flux),x=float(x),y=float(y),bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),mean_njy_pix=float(prof["mean"][i]),median_njy_pix=float(prof["median"][i]),n_good=int(prof["n_good"][i]),masked_frac=float(1.0-prof["n_good"][i]/tot[i]) if tot[i]>0 else np.nan,n_bin_pix=int(tot[i]),quad0=float(prof["quad"][i,0]),quad1=float(prof["quad"][i,1]),quad2=float(prof["quad"][i,2]),quad3=float(prof["quad"][i,3]),quadrot0=float(prof["quad_rot"][i,0]),quadrot1=float(prof["quad_rot"][i,1]),quadrot2=float(prof["quad_rot"][i,2]),quadrot3=float(prof["quad_rot"][i,3])))
    return rows
def main():
    rng=np.random.default_rng(SEED)
    cand=pd.read_csv(f"{OUT}/targets_bright_candidates.csv",dtype={"prog":str,"exp":str})
    faint=pd.read_csv(f"{OUT}/targets_faint.csv",dtype={"prog":str,"exp":str})
    done=set()
    if os.path.exists(f"{OUT}/measure_done.txt"):
        for line in open(f"{OUT}/measure_done.txt"):
            p=line.split()
            if len(p)>=3: done.add((p[0],int(p[2])))
    prof_path=f"{OUT}/profiles_long.csv"; star_path=f"{OUT}/stars_measured.csv"
    example_done=set()
    jobs={}
    for _,r in cand.iterrows(): jobs.setdefault((str(r.prog),str(r.exp),str(r.filt),int(r.det)),{"bright":[],"faint":[]})["bright"].append(r)
    for _,r in faint.iterrows(): jobs.setdefault((str(r.prog),str(r.exp),str(r.filt),int(r.det)),{"bright":[],"faint":[]})["faint"].append(r)
    keys=sorted([k for k in jobs if (k[1],k[3]) not in done])
    print(f"images todo {len(keys)} of {len(jobs)}",flush=True)
    for ik,key in enumerate(keys):
        prog,exp,filt,det=key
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
        fin=np.isfinite(src_xy).all(axis=1)
        tree=cKDTree(src_xy[fin]) if fin.any() else None
        samp=data[::8,::8]; sdq=dq[::8,::8]  # Amendment A1: every 8th pixel
        ys,xs=np.mgrid[0:data.shape[0]:8,0:data.shape[1]:8]
        pts=np.c_[xs.ravel(),ys.ravel()]
        good=((sdq.astype(np.uint32)&BADQ)==0).ravel()&np.isfinite(samp).ravel()
        ngood0=int(good.sum())
        if tree is not None and len(tree.data):
            dd,_=tree.query(pts,k=1); good &= dd>8.0
        bg=float(np.median(samp.ravel()[good])) if good.any() else 0.0
        bg_frac=float(good.sum()/max(ngood0,1))
        data_njy=(data.astype(np.float32)-np.float32(bg))*np.float32(njy)
        rows=[]; srows=[]; kept=0
        for r in sorted(jobs[key]["bright"],key=lambda z:int(z.test_rank)):
            theta=float(rng.uniform(0,2*np.pi))
            res=measure_one(data_njy,dq,float(r.x),float(r.y),src_xy,int(r.cat_idx),theta,src_mag=magv,target_mag=float(r.mag))
            sat=bool(res[0]) if res else True
            iso=dict(iso_nn_as=float(r.iso_nn_as) if "iso_nn_as" in r else np.nan,iso_fluxratio=float(r.iso_fluxratio) if "iso_fluxratio" in r else np.nan,iso_n20_30=float(r.iso_n20_30) if "iso_n20_30" in r else np.nan,iso_fluxratio60=float(r.iso_fluxratio60) if "iso_fluxratio60" in r else np.nan,iso_dist20_as=float(r.iso_dist20_as) if "iso_dist20_as" in r else np.nan)
            srows.append(dict(star_id=r.star_id,kind="bright",prog=prog,filt=filt,exp=exp,det=det,test_rank=int(r.test_rank),cat_idx=int(r.cat_idx),x=float(r.x),y=float(r.y),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn) if "nn" in r else np.nan,saturated=sat,kept=False,offset_ok=False,masked_ok=False,**iso))
            if res is None or sat or kept>=2: continue
            _,prof,stamp,nmask=res
            # frozen masked-fraction gate (crowded-field isolation at pixel level):
            # stack-eligible only if masked_frac<=0.50 in every bin with r_hi<=300 pix
            # (33 arcsec) and <=0.75 in all bins. Failures are recorded, not stacked.
            tot=grids()["counts"][:NB].astype(float)
            mfrac=1.0-prof["n_good"]/np.maximum(tot,1)
            masked_ok=bool(np.all(mfrac[EDGES_PIX[1:]<=300]<=0.50) and np.all(mfrac<=0.75))
            srows[-1]["masked_ok"]=masked_ok
            kept+=1; srows[-1]["kept"]=True
            rows.extend(prof_rows(key,r.star_id,"bright",r.mag,r.psf_flux,r.x,r.y,prof))
            gk=filt
            if gk not in example_done:
                example_done.add(gk)
                crop=stamp[HALF-500:HALF+501,HALF-500:HALF+501]
                np.savez_compressed(f"{OUT}/example_stamp_1054_{filt}.npz",stamp=crop,x=float(r.x),y=float(r.y),mag=float(r.mag),exp=exp,det=det)
            ox,oy=float(r.x)+350,float(r.y)-350
            off_ok=(1020<=ox<=3068 and 1020<=oy<=3068)
            if off_ok:
                b20=fin&(magv<20.0)
                if b20.any():
                    dmin=np.min(np.hypot(src_xy[b20,0]-ox,src_xy[b20,1]-oy)); off_ok=dmin>=60.0
            srows[-1]["offset_ok"]=bool(off_ok)
            if off_ok:
                res2=measure_one(data_njy,dq,ox,oy,src_xy,-999,theta,src_mag=magv,target_mag=float(r.mag))
                if res2 is not None:
                    _,prof2,_,_=res2
                    rows.extend(prof_rows(key,r.star_id+"_off","offset",r.mag,r.psf_flux,ox,oy,prof2))
        for r in jobs[key]["faint"]:
            theta=float(rng.uniform(0,2*np.pi))
            res=measure_one(data_njy,dq,float(r.x),float(r.y),src_xy,int(r.cat_idx),theta,src_mag=magv,target_mag=float(r.mag))
            sat=bool(res[0]) if res else True
            srows.append(dict(star_id=r.star_id,kind="faint",prog=prog,filt=filt,exp=exp,det=det,test_rank=int(r.test_rank),cat_idx=int(r.cat_idx),x=float(r.x),y=float(r.y),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn) if "nn" in r else np.nan,saturated=sat,kept=bool(res is not None and not sat),offset_ok=False,masked_ok=np.nan,iso_nn_as=np.nan,iso_fluxratio=np.nan,iso_n20_30=np.nan,iso_fluxratio60=np.nan,iso_dist20_as=np.nan))
            if res is None or sat: continue
            _,prof,_,_=res
            rows.extend(prof_rows(key,r.star_id,"faint",r.mag,r.psf_flux,r.x,r.y,prof))
        if rows:
            pd.DataFrame(rows).to_csv(prof_path,mode="a",header=not os.path.exists(prof_path),index=False)
        if srows:
            pd.DataFrame(srows).to_csv(star_path,mode="a",header=not os.path.exists(star_path),index=False)
        with open(f"{OUT}/measure_done.txt","a") as f: f.write(f"{exp} {filt} {det} bg_njy_pix={bg*njy:.3f} bg_good_frac={bg_frac:.3f} kept_bright={kept} secs={time.time()-t0:.1f} load={L:.2f}\n")
        print(f"{ik+1}/{len(keys)} {prog} {filt} {exp[-4:]} wfi{det:02d} kept={kept} rows={len(rows)} {time.time()-t0:.1f}s load={L:.2f}",flush=True)
        del data,dq,data_njy,arr
    print("DONE")
if __name__=="__main__": main()
