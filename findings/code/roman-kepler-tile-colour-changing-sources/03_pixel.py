import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, sys, time
sys.path.insert(0,"code/muse_kepcolvar")
from calio import read_cal
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.getcwd(); OUT=ROOT+"/work/muse_kepcolvar/results"; os.makedirs(OUT+"/stamps",exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
P=pd.read_csv(OUT+"/screen_passers.csv")
DK=pd.read_parquet(OUT+"/audit_kept.parquet")
sel=pd.read_csv(ROOT+"/work/diff1007/exposures_sel.csv").sort_values("mjd").reset_index(drop=True)
CAP=24; fin=P.head(CAP).copy()
say("finalists "+str(len(fin))+" of passers "+str(len(P)))
def sky_sep(ra1,dec1,ra2,dec2):
    return np.sqrt(((ra1-ra2)*np.cos(np.radians(dec1)))**2+(dec1-dec2)**2)*3600
def aperture(stamp,cx,cy,r):
    ny,nx=stamp.shape; yy,xx=np.mgrid[0:ny,0:nx]
    border=(xx<2)|(xx>=nx-2)|(yy<2)|(yy>=ny-2)
    bg=np.median(stamp[border])
    m=(xx-cx)**2+(yy-cy)**2<=r*r
    return float(np.sum(stamp[m]-bg)),bg
def centroid(stamp,cx,cy,r=4):
    ny,nx=stamp.shape; yy,xx=np.mgrid[0:ny,0:nx]
    border=(xx<2)|(xx>=nx-2)|(yy<2)|(yy>=ny-2); bg=np.median(stamp[border])
    m=(np.abs(xx-cx)<=r)&(np.abs(yy-cy)<=r)
    w=np.where(m,np.clip(stamp-bg,0,None),0)
    if w.sum()<=0: return np.nan,np.nan
    return float(np.sum(xx*w)/w.sum()),float(np.sum(yy*w)/w.sum())
rows=[]; stamps={}
for _,p in fin.iterrows():
    lab=int(p.lab); elo=int(p.elo); ehi=int(p.ehi)
    reps={}; ok=True; neigh=0; pix={}
    fig,axes=plt.subplots(2,2,figsize=(8,8))
    for ri,(ep,fi) in enumerate([(elo,"f062"),(elo,"f158"),(ehi,"f062"),(ehi,"f158")]):
        h=DK[(DK.epoch==ep)&(DK.filt==fi)].copy()
        h["sep"]=sky_sep(h.ra_psf.values,h.dec_psf.values,p.ra,p.dec)
        h=h[h.sep<0.5].sort_values("sn",ascending=False)
        if len(h)==0: ok=False; say("lab "+str(lab)+" no rep E"+str(ep)+" "+fi); continue
        r=h.iloc[0]; reps[(ep,fi)]=r
        same=DK[(DK.exp==r.exp)&(DK.det==r.det)].copy()
        same["sep2"]=sky_sep(same.ra_psf.values,same.dec_psf.values,p.ra,p.dec)
        neigh+=int(((same.sep2>0.3)&(same.sep2<1.5)).sum())
        key="roman/public/1043/L2/"+str(r.exp)+"_"+str(r.det)+"_"+fi+"_cal.asdf"
        try:
            arr,meta=read_cal(key,names=("data",),nchunk=3)
        except Exception as e:
            ok=False; say("lab "+str(lab)+" calio fail "+key+" "+str(e)); continue
        data=arr["data"].astype(float)*float(meta["njy_per_pix"])
        cx,cy=float(r.x_psf),float(r.y_psf); ix,iy=int(round(cx)),int(round(cy))
        stamp=data[iy-12:iy+13,ix-12:ix+13].copy()
        if stamp.shape!=(25,25): ok=False; say("lab "+str(lab)+" stamp shape "+str(stamp.shape)); continue
        f4,bg=aperture(stamp,cx-ix+12,cy-iy+12,4); f2,_=aperture(stamp,cx-ix+12,cy-iy+12,2)
        cenx,ceny=centroid(stamp,cx-ix+12,cy-iy+12,4)
        pix[(ep,fi)]=dict(flux4=f4,flux2=f2,cenx=cenx,ceny=ceny,exp=str(r.exp),det=str(r.det),x=cx,y=cy,sn=float(r.sn))
        stamps[str(lab)+"_E"+str(ep)+"_"+fi]=stamp
        ax=axes[ri//2,ri%2]
        v=np.percentile(stamp[np.isfinite(stamp)],[1,99.5])
        ax.imshow(stamp,origin="lower",vmin=v[0],vmax=v[1],cmap="viridis")
        ax.set_title("lab "+str(lab)+" E"+str(ep)+" "+fi); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(OUT+"/stamps/montage_lab"+str(lab)+".png",dpi=110); plt.close(fig)
    verdict="FAIL"; reasons=[]
    if ok and len(pix)==4:
        def mag(f): return 31.4-2.5*np.log10(f) if f>0 else np.nan
        clo=mag(pix[(elo,"f062")]["flux4"])-mag(pix[(elo,"f158")]["flux4"])
        chi=mag(pix[(ehi,"f062")]["flux4"])-mag(pix[(ehi,"f158")]["flux4"])
        dpix=chi-clo; dcat=float(p.Cmax-p.Cmin) if elo==int(p.elo) else float(p.Cmin-p.Cmax)
        # catalogue delta hi(colour)-lo(colour) by epoch: C_ehi - C_elo
        dcat=float(p["C"+str(ehi)]-p["C"+str(elo)])
        allpos=all(pix[k]["flux4"]>0 for k in pix)
        cenoff={}
        for fi in ["f062","f158"]:
            dx=(pix[(ehi,fi)]["cenx"]-pix[(elo,fi)]["cenx"])*0.11; dy=(pix[(ehi,fi)]["ceny"]-pix[(elo,fi)]["ceny"])*0.11
            cenoff[fi]=float(np.hypot(dx,dy))
        checks=dict(allpos=allpos,signmatch=bool(np.sign(dpix)==np.sign(dcat)),amp=bool(abs(dpix)>=0.5*abs(dcat) and abs(dpix)>=0.15),
                    cen=bool(max(cenoff.values())<0.33),neigh=bool(neigh==0))
        latent_ok=True; latinfo=[]
        order=list(sel.exp.values)
        for (ep,fi),rr in reps.items():
            i0=order.index(rr.exp)
            est=0.0
            for lag,coef in [(1,1.2e-4),(2,0.19*1.2e-4)]:
                if i0-lag<0: continue
                pe=order[i0-lag]
                hh=DK[(DK.exp==pe)&(DK.det==rr.det)]
                if len(hh)==0: continue
                dd=np.hypot(hh.x_psf.values-float(rr.x_psf),hh.y_psf.values-float(rr.y_psf))
                hh=hh[dd<6]
                if len(hh): est+=coef*float(hh.psf_flux.values.max())
            dev=abs(pix[(ehi,fi)]["flux4"]-pix[(elo,fi)]["flux4"])
            latinfo.append((ep,fi,est,dev))
            if dev>0 and est>=0.20*dev: latent_ok=False
        checks["latent"]=latent_ok
        if all(checks.values()): verdict="PASS"
        reasons=[k for k,v in checks.items() if not v]
        rows.append(dict(lab=lab,ra=float(p.ra),dec=float(p.dec),elo=elo,ehi=ehi,Dcat=float(p.D),Scat=float(p.S),
            Cpix_lo=float(clo),Cpix_hi=float(chi),Dpix=float(dpix),neigh=neigh,cen_f062=cenoff["f062"],cen_f158=cenoff["f158"],
            latent_ok=latent_ok,verdict=verdict,fail_reasons=";".join(reasons),
            reps=";".join([k[1]+"E"+str(k[0])+":"+v["exp"]+"/"+v["det"] for k,v in sorted(pix.items())])))
        say("lab "+str(lab)+" "+verdict+" Dpix="+str(round(float(dpix),3))+" fail="+str(reasons))
    else:
        rows.append(dict(lab=lab,ra=float(p.ra),dec=float(p.dec),elo=elo,ehi=ehi,Dcat=float(p.D),Scat=float(p.S),verdict=verdict,fail_reasons="no_rep_or_calio",neigh=neigh))
        say("lab "+str(lab)+" FAIL no_rep")
V=pd.DataFrame(rows); V.to_csv(OUT+"/pixel_vet.csv",index=False)
np.savez_compressed(OUT+"/stamps/stamps.npz",**stamps)
open(OUT+"/03_log.txt","w").write("\n".join(log)+"\n")
say("DONE03 PASS="+str(int((V.verdict=="PASS").sum())) if len(V) else "DONE03 empty")
