import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, time, glob
sys.path.insert(0,"code/muse_bulgecolvar")
import numpy as np, pandas as pd
import calio
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="."; RES=ROOT+"/work/muse_bulgecolvar/results"; os.makedirs(RES+"/stamps",exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
def epo(m):
    if m<61299.5: return "E1"
    if m<61313.5: return "E2"
    if m<61321.5: return "E3"
    if m<61325.5: return "E4"
    return "E5"
EX=pd.read_csv(ROOT+"/data/index/exposures_1054.csv"); EX["ep"]=EX.mjd_mid.map(epo); EX=EX.sort_values("mjd_mid").reset_index(drop=True)
DETS=["wfi%02d"%i for i in range(1,19)]
def catpath(exp,det,filt):
    stem=f"{exp}_{det}_{filt.lower()}"
    for base in ("work/bulge/cat","work/bulge2/cat"):
        p=ROOT+f"/{base}/{filt.lower()}/{stem}.npz"
        if os.path.exists(p): return p
    return None
try: P=pd.read_csv(RES+"/screen_passers.csv")
except Exception as e: P=pd.DataFrame(); say("no passers "+repr(e))
say("screen passers total "+str(len(P)))
CAP=24
F=P.sort_values("S",ascending=False).head(CAP).copy() if len(P) else P
F.to_csv(RES+"/finalists.csv",index=False)
say("finalists capped "+str(len(F)))
# ---- representative search, one pass per (subfield,filt,epoch) ----
reps={}  # (fin_idx, ep, filt) -> dict(exp,det,x,y,sn,mjd,nn_sep)
finlist=list(F.itertuples()) if len(F) else []
def tangent(ra,dec,ra0,dec0):
    return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
# footprint polygons from bulge2 units table (reading it avoids opening ~1500 catalogue files per filter-epoch)
POLY={}
try:
    _U=pd.read_csv(ROOT+"/work/bulge2/units.csv")
    for _r in _U.itertuples():
        if str(_r.src)!="cat": continue
        _c=[float(v) for v in str(_r.poly).split()]
        if len(_c)>=8: POLY.setdefault((str(_r.filt),str(_r.ep)),[]).append((str(_r.exp),str(_r.det),_c[0::2],_c[1::2]))
    say("footprint units loaded: "+str({k:len(v) for k,v in sorted(POLY.items())}))
except Exception as _e:
    say("footprint units unavailable, falling back to file opens: "+repr(_e)[:120])
for sfname in sorted(set(F.subfield.astype(str))) if len(F) else []:
    sub=F[F.subfield.astype(str)==sfname]
    fA=str(sub.filtA.iloc[0]); fB=str(sub.filtB.iloc[0]); eps=[str(sub.ep0.iloc[0]),str(sub.ep1.iloc[0])]
    targets=[(i,r) for i,r in sub.iterrows()]  # i = index in F (0.. after reset? F index from concat)
    for ep in eps:
        for filt in (fA,fB):
            t0=time.time(); found=0
            if filt!="F146":
                exps=EX[(EX.ep==ep)&(EX.filt==filt)].exp.tolist()
                if ep=="E1": exps=[e for e in exps if str(e).endswith("_0002")]  # rb half = _0002 exposures only (trailed _0001 excluded)
                candset=None
                if (filt,ep) in POLY:
                    candset=set()
                    for (e_,d_,ras_,decs_) in POLY[(filt,ep)]:
                        if ep=="E1" and not e_.endswith("_0002"): continue
                        if any((ti_,ep,filt) not in reps and min(ras_)-0.02<=float(gr.ra)<=max(ras_)+0.02 and min(decs_)-0.02<=float(gr.dec)<=max(decs_)+0.02 for ti_,gr in targets): candset.add((e_,d_))
                    exps=sorted(set(e_ for e_,d_ in candset))
                    say(f" candidate units {filt} {ep}: {len(candset)}")
                for exp in exps:
                    mjd=float(EX[EX.exp==exp].mjd_mid.iloc[0])
                    for det in DETS:
                        if candset is not None and (exp,det) not in candset: continue
                        p=catpath(exp,det,filt)
                        if not p: continue
                        z=np.load(p)
                        if "ra_psf" not in z.files: continue
                        # footprint prefilter via s_region bbox (technical speed fix, pre-run; no gate change)
                        if "s_region" in z.files:
                            try:
                                nums=[float(v) for v in str(z["s_region"]).replace("POLYGON","").replace("ICRS","").split()]
                                if len(nums)>=8:
                                    ras=nums[0::2]; decs=nums[1::2]
                                    if not any((min(ras)-0.02<=float(gr.ra)<=max(ras)+0.02 and min(decs)-0.02<=float(gr.dec)<=max(decs)+0.02) for ti_,gr in targets if (ti_,ep,filt) not in reps):
                                        continue
                            except Exception: pass
                        ra=z["ra_psf"].astype(float); dec=z["dec_psf"].astype(float)
                        for ii,r in targets:
                            if (ii,ep,filt) in reps: continue
                            xi,eta=tangent(ra,dec,float(r.ra),float(r.dec))
                            d=np.hypot(xi,eta); j=np.where(d<0.5)[0]
                            if len(j)==0: continue
                            # choose best sn among matches passing cuts
                            fl=z["psf_flux"][j].astype(float); fle=z["psf_flux_err"][j].astype(float) if "psf_flux_err" in z.files else np.full(len(j),np.nan)
                            sn=np.where(fle>0,fl/fle,np.nan)
                            x=z["x_psf"][j].astype(float); y=z["y_psf"][j].astype(float)
                            imf=z["image_flags"][j].astype(int) if "image_flags" in z.files else np.zeros(len(j),int)
                            psff=z["psf_flags"][j].astype(int) if "psf_flags" in z.files else np.zeros(len(j),int)
                            ok=(fl>0)&np.isfinite(sn)&(sn>=10)&(psff==0)&(x>=30)&(x<=4058)&(y>=30)&(y<=4058)&((imf&2)==0)
                            if not ok.any(): continue
                            k=j[np.where(ok)[0][np.argmax(sn[ok])]]
                            # neighbour sep in this file (all detections, pix*0.11)
                            dd=np.hypot(z["x_psf"].astype(float)-float(z["x_psf"][k]),z["y_psf"].astype(float)-float(z["y_psf"][k]))
                            dd[k]=np.inf; nnsep=float(np.min(dd)*0.11)
                            reps[(ii,ep,filt)]=dict(exp=exp,det=det,x=float(z["x_psf"][k]),y=float(z["y_psf"][k]),sn=float(fl[list(j).index(k)]/fle[list(j).index(k)]) if fle[list(j).index(k)]>0 else np.nan,mjd=mjd,nn_sep=nnsep,src="cat")
                            found+=1
            else:
                night=1 if ep=="E1" else 2
                for field in range(6):
                    for det in DETS:
                        p=ROOT+f"/work/bulge/lc/f{field}_n{night}_{det}.npz"
                        if not os.path.exists(p): continue
                        z=np.load(p); ra=z["ra"].astype(float); dec=z["dec"].astype(float)
                        for ii,r in targets:
                            if (ii,ep,filt) in reps: continue
                            xi,eta=tangent(ra,dec,float(r.ra),float(r.dec)); d=np.hypot(xi,eta)
                            cand=np.where(d<0.5)[0]
                            if len(cand)==0: continue
                            si=int(cand[np.argmin(d[cand])])
                            ap=z["aper04_flux"][si].astype(float); ape=z["aper04_flux_err"][si].astype(float)
                            sn=np.where(ape>0,ap/ape,np.nan)
                            imf=z["image_flags"][si].astype(int) if "image_flags" in z.files else np.zeros(len(ap),int)
                            x0=float(z["x"][si]); y0=float(z["y"][si]); best=None
                            for k in range(len(ap)):
                                if ep=="E1" and not str(z["exp"][k]).endswith("_0002"): continue
                                if not (ap[k]>0 and np.isfinite(sn[k]) and sn[k]>=10 and (imf[k]&2)==0): continue
                                C=z["affine"][k]
                                if not np.all(np.isfinite(C)): continue
                                try: xy=(np.array([x0,y0])-C[0])@np.linalg.inv(C[1:])
                                except Exception: continue
                                x,y=float(xy[0]),float(xy[1])
                                if not (30<=x<=4058 and 30<=y<=4058): continue
                                if best is None or sn[k]>best[0]: best=(float(sn[k]),str(z["exp"][k]),x,y,float(z["mjd"][k]))
                            if best:
                                reps[(ii,ep,filt)]=dict(exp=best[1],det=det,x=best[2],y=best[3],sn=best[0],mjd=best[4],nn_sep=float(z["nn_distance"][si]) if "nn_distance" in z.files else np.nan,src="lc")
                                found+=1
            say(f"rep search {sfname} {filt} {ep} found {found}/{len(targets)} {time.time()-t0:.0f}s")
# ---- latent helper ----
def pred_bright(expname,det,filt,x,y):
    p=catpath(expname,det,filt)
    if p:
        z=np.load(p)
        if "x_psf" not in z.files: return np.nan
        dd=np.hypot(z["x_psf"].astype(float)-x,z["y_psf"].astype(float)-y); m=dd<6
        return float(np.nanmax(z["psf_flux"][m].astype(float))) if m.any() else np.nan
    if filt=="F146":
        # find lc file containing exp
        for field in range(6):
            for night in (1,2):
                pp=ROOT+f"/work/bulge/lc/f{field}_n{night}_{det}.npz"
                if not os.path.exists(pp): continue
                z=np.load(pp); exps=[str(e) for e in z["exp"]]
                if expname not in exps: continue
                k=exps.index(expname); C=z["affine"][k]
                if not np.all(np.isfinite(C)): return np.nan
                # master xy -> exp xy for all stars (vectorised)
                XY=np.column_stack([z["x"].astype(float),z["y"].astype(float)])
                try: E=(XY-C[0])@np.linalg.inv(C[1:])
                except Exception: return np.nan
                dd=np.hypot(E[:,0]-x,E[:,1]-y); m=dd<6
                return float(np.nanmax(z["psf_flux"][m,k].astype(float))) if m.any() else np.nan
        return np.nan
    return np.nan
def aperture(img,x,y,r):
    xi,yi=int(round(x)),int(round(y))
    stamp=img[max(0,yi-12):yi+13,max(0,xi-12):xi+13].copy()
    cx0=xi-max(0,xi-12); cy0=yi-max(0,yi-12)
    border=np.concatenate([stamp[:3].ravel(),stamp[-3:].ravel(),stamp[:,:3].ravel(),stamp[:,-3:].ravel()])
    bg=float(np.nanmedian(border)); sub=stamp-bg
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    m=(xx-cx0)**2+(yy-cy0)**2<=r*r
    flux=float(np.nansum(sub[m])); w=np.clip(np.where(m,sub,0),0,None)
    if w.sum()>0: cenx=float((w*xx).sum()/w.sum()-cx0); ceny=float((w*yy).sum()/w.sum()-cy0)
    else: cenx,ceny=np.nan,np.nan
    return flux,cenx,ceny,bg,stamp,cx0,cy0
# split-half from source parquets
srcmap={}
for sfname in ["SEP","OCT"]:
    pp=RES+f"/source_{sfname}.parquet"
    if os.path.exists(pp):
        DD=pd.read_parquet(pp); srcmap[sfname]=DD.set_index(["tile","row"])
rows=[]; pixrows=[]; latrows=[]
for ii,r in F.iterrows():
    sfname=str(r.subfield); fA=str(r.filtA); fB=str(r.filtB); ep0=str(r.ep0); ep1=str(r.ep1)
    # elo/ehi by C
    if float(r.C0)<=float(r.C1): elo,ehi=ep0,ep1
    else: elo,ehi=ep1,ep0
    rec=dict(subfield=sfname,tile=str(r.tile),row=int(r.row),ra=float(r.ra),dec=float(r.dec),filtA=fA,filtB=fB,elo=elo,ehi=ehi,Dcat=float(r.D),Scat=float(r.S),C0=float(r.C0),C1=float(r.C1),refA=float(r.refA),refB=float(r.refB),nn_d=float(r.nn_d),pixel_pass="UNKNOWN",reasons="")
    # split half diagnostic signed ep0->ep1
    try:
        srow=srcmap[sfname].loc[(str(r.tile),int(r.row))]
        rec["split_half_a"]=float((srow.raA1-srow.rbB1)-(srow.raA0-srow.rbB0)) if False else float((srow.raA1-srow.raB1)-(srow.raA0-srow.raB0))
        rec["split_half_b"]=float((srow.rbA1-srow.rbB1)-(srow.rbA0-srow.rbB0))
    except Exception: rec["split_half_a"]=np.nan; rec["split_half_b"]=np.nan
    reasons=[]; pix={}; stamps={}
    exp_order=list(EX.exp.values)
    for ep in [elo,ehi]:
        for filt in [fA,fB]:
            rep=reps.get((ii,ep,filt))
            if rep is None: reasons.append(f"no_rep_{ep}{filt}"); continue
            expname=rep["exp"]; det=rep["det"]; x=rep["x"]; y=rep["y"]
            if np.isfinite(rep.get("nn_sep",np.nan)) and rep["nn_sep"]<1.5: reasons.append(f"neighbour_{ep}{filt}_{rep['nn_sep']:.2f}")
            key=f"roman/public/1054/L2/{expname}_{det}_{filt.lower()}_cal.asdf"
            try:
                arr,meta=calio.read_cal(key,names=("data",),nchunk=4)
                img=arr["data"].astype(float)*meta["njy_per_pix"]
                fl4,cx4,cy4,bg,stamp,cx0,cy0=aperture(img,x,y,4); fl2,_,_,_,_,_,_=aperture(img,x,y,2)
                stamps[(ep,filt)]=stamp; pix[(ep,filt)]=dict(flux4=fl4,flux2=fl2,cx=cx4,cy=cy4)
                pixrows.append(dict(subfield=sfname,tile=str(r.tile),row=int(r.row),epoch=ep,filt=filt,exp=expname,det=det,x=x,y=y,mjd=rep["mjd"],sn_rep=rep["sn"],nn_sep_rep=rep["nn_sep"],src=rep["src"],aper4=fl4,aper2=fl2,cenx=cx4,ceny=cy4,bg=bg))
            except Exception as e:
                reasons.append(f"pixfail_{ep}{filt}:{type(e).__name__}"); say(" PIXFAIL "+key+" "+repr(e)[:160])
            # latent
            try:
                k=exp_order.index(expname); est=0.0; bf1=np.nan; bf2=np.nan
                for back in (1,2):
                    if k-back<0: continue
                    pe=EX.iloc[k-back]; bf=pred_bright(str(pe.exp),det,str(pe.filt),x,y)
                    if back==1: bf1=bf
                    else: bf2=bf
                if np.isfinite(bf1): est+=1.2e-4*bf1
                if np.isfinite(bf2): est+=0.19*1.2e-4*bf2
                latrows.append(dict(subfield=sfname,tile=str(r.tile),row=int(r.row),epoch=ep,filt=filt,exp=expname,det=det,bright_back1=bf1,bright_back2=bf2,est_latent=est))
                rec[f"latent_est_{ep}_{filt}"]=est
            except Exception as e:
                latrows.append(dict(subfield=sfname,tile=str(r.tile),row=int(r.row),epoch=ep,filt=filt,exp=expname,det=det,bright_back1=np.nan,bright_back2=np.nan,est_latent=np.nan))
    if all((ep,f) in pix for ep in [elo,ehi] for f in [fA,fB]):
        def cm(ep):
            a=pix[(ep,fA)]["flux4"]; b=pix[(ep,fB)]["flux4"]
            return (31.4-2.5*np.log10(a))-(31.4-2.5*np.log10(b)) if a>0 and b>0 else np.nan
        Clo,Chi=cm(elo),cm(ehi); Dpix=Chi-Clo; Dcat_signed=float(r.C1-r.C0) if elo==ep0 else float(r.C0-r.C1)
        # signed catalogue hi-lo: C_hi - C_lo
        Dcat_signed=float((r.C1 if ehi==ep1 else r.C0)-(r.C0 if elo==ep0 else r.C1))
        rec["Clo_pix"]=Clo; rec["Chi_pix"]=Chi; rec["Dpix_signed"]=Dpix
        if not (np.isfinite(Dpix) and np.sign(Dpix)==np.sign(Dcat_signed)): reasons.append("pix_sign")
        if not (np.isfinite(Dpix) and abs(Dpix)>=0.5*abs(Dcat_signed) and abs(Dpix)>=0.15): reasons.append("pix_amp")
        for filt in [fA,fB]:
            off=np.hypot(pix[(ehi,filt)]["cx"]-pix[(elo,filt)]["cx"],pix[(ehi,filt)]["cy"]-pix[(elo,filt)]["cy"])*0.11
            rec[f"cenoff_{filt}"]=float(off)
            if not (np.isfinite(off) and off<0.33): reasons.append(f"cenoff_{filt}")
        for filt in [fA,fB]:
            dev=abs(pix[(ehi,filt)]["flux4"]-pix[(elo,filt)]["flux4"])
            for ep in [elo,ehi]:
                est=rec.get(f"latent_est_{ep}_{filt}",np.nan)
                if np.isfinite(est) and dev>0 and est>=0.20*dev: reasons.append(f"latent_{ep}{filt}")
    else:
        reasons.append("incomplete_pix")
    rec["pixel_pass"]="PASS" if not reasons else "FAIL"; rec["reasons"]=";".join(reasons)
    rows.append(rec); say(f"FINALIST {sfname} {r.tile}_{int(r.row)} ra={float(r.ra):.5f} dec={float(r.dec):.5f} Dcat={float(r.D):.3f} S={float(r.S):.2f} {elo}->{ehi} VERDICT {rec['pixel_pass']} reasons={rec['reasons']} Dpix={rec.get('Dpix_signed',np.nan)}")
    if stamps: np.savez_compressed(RES+f"/stamps/stamps_{sfname}_{r.tile}_{int(r.row)}.npz",**{str(k):v for k,v in stamps.items()})
out=pd.DataFrame(rows); out.to_csv(RES+"/pixel_vet.csv",index=False)
pd.DataFrame(pixrows).to_csv(RES+"/pixel_reps.csv",index=False)
pd.DataFrame(latrows).to_csv(RES+"/latent.csv",index=False)
if len(F):
    n=len(F); fig,axes=plt.subplots(n,4,figsize=(12,2.2*n),squeeze=False)
    for ri,(ii,r) in enumerate(F.iterrows()):
        sfname=str(r.subfield); ep0=str(r.ep0); ep1=str(r.ep1); fA=str(r.filtA); fB=str(r.filtB)
        elo=str(out[out.tile==str(r.tile)].elo.iloc[0]) if len(out[out.tile==str(r.tile)]) else ep0
        ehi=str(out[out.tile==str(r.tile)].ehi.iloc[0]) if len(out[out.tile==str(r.tile)]) else ep1
        verdict=str(out[out.tile==str(r.tile)].pixel_pass.iloc[0]) if len(out[out.tile==str(r.tile)]) else "?"
        try: z=np.load(RES+f"/stamps/stamps_{sfname}_{r.tile}_{int(r.row)}.npz")
        except Exception: z={}
        for ci,(ep,filt) in enumerate([(elo,fA),(elo,fB),(ehi,fA),(ehi,fB)]):
            ax=axes[ri][ci]; kk=str((ep,filt))
            if kk in z:
                s=z[kk]; v=np.nanpercentile(np.abs(s),99); ax.imshow(s,cmap="gray",vmin=-v*0.2,vmax=v,origin="lower"); ax.plot([12],[12],"r+",ms=8)
            ax.set_title(f"{sfname} {r.tile}_{int(r.row)} {ep} {filt} {verdict}",fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(RES+"/montage_finalists.png",dpi=110); plt.close(fig); say("montage saved n="+str(n))
open(RES+"/03_log.txt","w").write("\n".join(log)+"\n")
say("DONE pixel rows="+str(len(out))+" PASS="+str(int((out.pixel_pass=="PASS").sum()) if len(out) else 0))
