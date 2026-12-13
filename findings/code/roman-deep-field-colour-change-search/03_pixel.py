import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, time
sys.path.insert(0,"code/muse_deepcolvar")
import numpy as np, pandas as pd
import calio
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="."; RES=ROOT+"/work/muse_deepcolvar/results"; os.makedirs(RES+"/stamps",exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
def kval(mag):
    k=np.ones_like(mag,dtype=float)
    for lo,hi,v in [(17,18,8.18),(18,20,3.33),(20,22,1.61),(22,24,1.29),(24,26,1.09),(26,28,1.00)]: k[(mag>=lo)&(mag<hi)]=v
    k[mag<17]=8.18; return k
PROGINFO={
 "1049":(ROOT+"/work/pm/cosmos/roman_det.parquet",ROOT+"/work/pm/cosmos/exposures.csv",ROOT+"/work/pm/cosmos/roman_master.parquet"),
 "1062":(ROOT+"/work/ucd/edfs1062/det.parquet",ROOT+"/work/ucd/edfs1062/exposures.csv",ROOT+"/work/ucd/edfs1062/master.parquet"),
 "1084":(ROOT+"/work/ucd/p1084_p00/det.parquet",ROOT+"/work/ucd/p1084_p00/exposures.csv",ROOT+"/work/ucd/p1084_p00/master.parquet")}
try:
    P=pd.read_csv(RES+"/screen_passers.csv")
except Exception as e:
    P=pd.DataFrame(); say("no passers file: "+repr(e))
say("screen passers total "+str(len(P)))
CAP=24
F=P.sort_values("S",ascending=False).head(CAP).copy() if len(P) else P
F.to_csv(RES+"/finalists.csv",index=False)
say("finalists capped "+str(len(F))+" (cap 24)")
def load_det(prog,cols_extra):
    detpath,exppath,mastpath=PROGINFO[prog]
    cols=["lab","ie","det","filt","epoch","x_psf","y_psf","sn","is_extended","psf_flags","edge","nn_distance"]+cols_extra
    D=pd.read_parquet(detpath,columns=cols)
    if prog=="1049": D["magv"]=D["mag"].astype(float); D["fluxv"]=10**((31.4-D["magv"].values)/2.5)
    else:
        fl=D["psf_flux"].astype(float).values; D["magv"]=31.4-2.5*np.log10(np.where(fl>0,fl,np.nan)); D["fluxv"]=fl
    return D
def kept_mask(D):
    return (D.sn.values>=10)&(~D.is_extended.astype(bool).values)&(D.psf_flags.values==0)&(D.edge.values>=20)&np.isfinite(D.magv.values)
def aperture(img,x,y,r):
    xi,yi=int(round(x)),int(round(y))
    stamp=img[max(0,yi-12):yi+13,max(0,xi-12):xi+13].copy()
    # pad if near edge handled by caller (edge>=20, stamp fits)
    border=np.concatenate([stamp[:3].ravel(),stamp[-3:].ravel(),stamp[:,:3].ravel(),stamp[:,-3:].ravel()])
    bg=float(np.nanmedian(border)); sub=stamp-bg
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    cx0=12; cy0=12
    m=(xx-cx0)**2+(yy-cy0)**2<=r*r
    flux=float(np.nansum(sub[m]))
    w=np.clip(np.where(m,sub,0),0,None)
    if w.sum()>0: cenx=float((w*xx).sum()/w.sum()-cx0); ceny=float((w*yy).sum()/w.sum()-cy0)
    else: cenx,ceny=np.nan,np.nan
    return flux,cenx,ceny,bg,stamp
rows=[]; pixrows=[]; latrows=[]
stamps={}
for _,fin in F.iterrows():
    prog=str(fin.prog); lab=int(fin.lab); fA=str(fin.filtA); fB=str(fin.filtB); elo=int(fin.elo_epoch); ehi=int(fin.ehi_epoch)
    detpath,exppath,mastpath=PROGINFO[prog]
    extra=["mag"] if prog=="1049" else ["psf_flux","psf_flux_err"]
    D=load_det(prog,extra)
    exp=pd.read_csv(exppath)
    mast=pd.read_parquet(mastpath,columns=["rid","ra","dec"])
    mrow=mast[mast.rid==lab]
    ra=float(mrow.ra.iloc[0]) if len(mrow) else np.nan; dec=float(mrow.dec.iloc[0]) if len(mrow) else np.nan
    DL=D[D.lab.values==lab].copy(); DL=DL[kept_mask(DL)]
    # split-half catalogue (ie parity) for extreme epochs primary filters
    sh={}
    for half in [0,1]:
        cols={}
        ok=True
        for ep in [elo,ehi]:
            for f in [fA,fB]:
                g=DL[(DL.epoch.values==ep)&(DL.filt.values==f)&((DL.ie.values%2)==half)]
                if len(g)<2: ok=False
                cols[(ep,f)]=float(np.median(g.magv.values)) if len(g) else np.nan
        sh[half]=((cols[(ehi,fA)]-cols[(ehi,fB)])-(cols[(elo,fA)]-cols[(elo,fB)])) if ok else np.nan
    reps={}
    for ep in [elo,ehi]:
        for f in [fA,fB]:
            g=DL[(DL.epoch.values==ep)&(DL.filt.values==f)]
            if not len(g): reps[(ep,f)]=None; continue
            r=g.sort_values("sn",ascending=False).iloc[0]; reps[(ep,f)]=r
    say("FINALIST prog="+prog+" lab="+str(lab)+" ra="+str(round(ra,6))+" dec="+str(round(dec,6))+" Dcat="+str(round(float(fin.D),3))+" S="+str(round(float(fin.S),2))+" elo="+str(elo)+" ehi="+str(ehi)+" splithalfD="+str(sh))
    rec=dict(prog=prog,lab=lab,ra=ra,dec=dec,filtA=fA,filtB=fB,elo=elo,ehi=ehi,Dcat=float(fin.D),Scat=float(fin.S),Cmin=float(fin.Cmin),Cmax=float(fin.Cmax),med_magA=float(fin.med_magA),med_magB=float(fin.med_magB),med_nn=float(fin.med_nn),split_half_D0=sh.get(0,np.nan),split_half_D1=sh.get(1,np.nan),pixel_pass="UNKNOWN",reasons="")
    reasons=[]
    pix={}
    exp_sorted=exp.sort_values("mjd").reset_index(drop=True)
    for ep in [elo,ehi]:
        for f in [fA,fB]:
            r=reps.get((ep,f))
            if r is None: reasons.append("no_rep_"+str(ep)+f); continue
            ie=int(r.ie); det=int(r.det); x=float(r.x_psf); y=float(r.y_psf)
            erow=exp[exp.ie==ie]
            expname=str(erow.exp.iloc[0]) if len(erow) else ""; mjd=float(erow.mjd.iloc[0]) if len(erow) else np.nan
            base=expname.rsplit("_",1)[0] if expname.rsplit("_",1)[-1] in ("f062","f158","f184","f087","f106","f129") else expname
            key="roman/public/"+prog+"/L2/"+base+"_wfi"+format(det,"02d")+"_"+f+"_cal.asdf"
            try:
                arr,meta=calio.read_cal(key,names=("data",),nchunk=4)
                img=arr["data"].astype(float)*meta["njy_per_pix"]
                fl4,cx4,cy4,bg,stamp=aperture(img,x,y,4); fl2,cx2,cy2,_,_=aperture(img,x,y,2)
                stamps[(prog,lab,ep,f)]=stamp
                pix[(ep,f)]=dict(flux4=fl4,flux2=fl2,cx=cx4,cy=cy4,exp=expname,ie=ie,det=det,x=x,y=y,mjd=mjd)
                pixrows.append(dict(prog=prog,lab=lab,epoch=ep,filt=f,exp=expname,ie=ie,det=det,x=x,y=y,mjd=mjd,aper4=fl4,aper2=fl2,cenx=cx4,ceny=cy4,bg=bg))
            except Exception as e:
                reasons.append("pixfail_"+str(ep)+f+":"+type(e).__name__)
                say("  PIXFAIL "+key+" "+repr(e)[:160])
            # neighbour guard per representative exposure (det rows ie+det)
            try:
                G=D[(D.ie.values==ie)&(D.det.values==det)]
                dd=np.hypot(G.x_psf.values-x,G.y_psf.values-y)*0.11
                others=dd[(dd>0.2)]
                nsep=float(np.min(others)) if len(others) else np.nan
                pixrows[-1]["nn_sep_rep_arcsec"]=nsep if pixrows and pixrows[-1].get("exp")==expname else np.nan
                if np.isfinite(nsep) and nsep<1.5: reasons.append("neighbour_"+str(ep)+f+"_"+format(nsep,".2f"))
            except Exception as e: reasons.append("nnfail_"+str(ep)+f)
            # latent predecessors same program, same det, previous 2 exposures by mjd
            try:
                posmask=np.where(exp_sorted.ie.values==ie)[0]
                if len(posmask):
                    k=int(posmask[0]); est=0.0; bf1=np.nan; bf2=np.nan
                    for back in [1,2]:
                        if k-back<0: continue
                        pe=exp_sorted.iloc[k-back]; pie=int(pe.ie)
                        G=D[(D.ie.values==pie)&(D.det.values==det)]
                        if len(G):
                            dd=np.hypot(G.x_psf.values-x,G.y_psf.values-y)
                            sel=dd<6
                            bf=float(np.nanmax(G.fluxv.values[sel])) if sel.any() else np.nan
                        else: bf=np.nan
                        if back==1: bf1=bf
                        else: bf2=bf
                    if np.isfinite(bf1): est+=1.2e-4*bf1
                    if np.isfinite(bf2): est+=0.19*1.2e-4*bf2
                    latrows.append(dict(prog=prog,lab=lab,epoch=ep,filt=f,ie=ie,det=det,bright_back1=bf1,bright_back2=bf2,est_latent=est))
                    rec["latent_est_"+str(ep)+f]=est
                else: latrows.append(dict(prog=prog,lab=lab,epoch=ep,filt=f,ie=ie,det=det,bright_back1=np.nan,bright_back2=np.nan,est_latent=np.nan))
            except Exception as e:
                latrows.append(dict(prog=prog,lab=lab,epoch=ep,filt=f,ie=ie,det=det,bright_back1=np.nan,bright_back2=np.nan,est_latent=np.nan))
    # pixel colour test
    if all((ep,f) in pix for ep in [elo,ehi] for f in [fA,fB]):
        def cm(ep,f1,f2):
            a=pix[(ep,f1)]["flux4"]; b=pix[(ep,f2)]["flux4"]
            return (31.4-2.5*np.log10(a))-(31.4-2.5*np.log10(b)) if a>0 and b>0 else np.nan
        Clo=cm(elo,fA,fB); Chi=cm(ehi,fA,fB); Dpix=Chi-Clo; Dcat_signed=float(fin.Cmax-fin.Cmin)
        rec["Clo_pix"]=Clo; rec["Chi_pix"]=Chi; rec["Dpix_signed"]=Dpix
        if not (np.isfinite(Dpix) and np.sign(Dpix)==np.sign(Dcat_signed)): reasons.append("pix_sign")
        if not (np.isfinite(Dpix) and abs(Dpix)>=0.5*abs(Dcat_signed) and abs(Dpix)>=0.15): reasons.append("pix_amp")
        for f in [fA,fB]:
            off=np.hypot(pix[(ehi,f)]["cx"]-pix[(elo,f)]["cx"],pix[(ehi,f)]["cy"]-pix[(elo,f)]["cy"])*0.11
            rec["cenoff_"+f]=float(off)
            if not (np.isfinite(off) and off<0.33): reasons.append("cenoff_"+f)
        # latent vs aperture deviation per filter
        for f in [fA,fB]:
            dev=abs(pix[(ehi,f)]["flux4"]-pix[(elo,f)]["flux4"])
            for ep in [elo,ehi]:
                est=rec.get("latent_est_"+str(ep)+f,np.nan)
                if np.isfinite(est) and dev>0 and est>=0.20*dev: reasons.append("latent_"+str(ep)+f)
    else:
        reasons.append("incomplete_pix")
    # split-half diagnostic recorded (not a pixel PASS condition per RULES vetting section)
    rec["pixel_pass"]="PASS" if not reasons else "FAIL"; rec["reasons"]=";".join(reasons)
    rows.append(rec); say("  VERDICT "+rec["pixel_pass"]+" reasons="+rec["reasons"]+" Dpix="+str(rec.get("Dpix_signed","nan")))
    np.savez_compressed(RES+"/stamps/stamps_"+prog+"_"+str(lab)+".npz",**{str(k):v for k,v in stamps.items() if k[0]==prog and k[1]==lab})
    del D
out=pd.DataFrame(rows); out.to_csv(RES+"/pixel_vet.csv",index=False)
pd.DataFrame(pixrows).to_csv(RES+"/pixel_reps.csv",index=False)
pd.DataFrame(latrows).to_csv(RES+"/latent.csv",index=False)
# montage all finalists
if len(F):
    n=len(F); fig,axes=plt.subplots(n,4,figsize=(12,2.2*n),squeeze=False)
    for ri,(_,fin) in enumerate(F.iterrows()):
        prog=str(fin.prog); lab=int(fin.lab); elo=int(fin.elo_epoch); ehi=int(fin.ehi_epoch); fA=str(fin.filtA); fB=str(fin.filtB)
        z=np.load(RES+"/stamps/stamps_"+prog+"_"+str(lab)+".npz")
        vr=out[(out.prog==prog)&(out.lab==lab)]
        verdict=str(vr.pixel_pass.iloc[0]) if len(vr) else "?"
        for ci,(ep,f) in enumerate([(elo,fA),(elo,fB),(ehi,fA),(ehi,fB)]):
            ax=axes[ri][ci]; kk=str((prog,lab,ep,f))
            if kk in z:
                s=z[kk]; v=np.nanpercentile(np.abs(s),99)
                ax.imshow(s,cmap="gray",vmin=-v*0.2,vmax=v,origin="lower"); ax.plot([12],[12],"r+",ms=8)
            ax.set_title(prog+" lab"+str(lab)+" e"+str(ep)+" "+f+" "+verdict,fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(RES+"/montage_finalists.png",dpi=110); plt.close(fig)
    say("montage saved n="+str(n))
else:
    fig,ax=plt.subplots(figsize=(8,2)); ax.text(0.5,0.5,"no finalists",ha="center"); ax.axis("off"); fig.savefig(RES+"/montage_finalists.png",dpi=110); plt.close(fig)
open(RES+"/03_log.txt","w").write("\n".join(log)+"\n")
say("DONE pixel rows="+str(len(out))+" PASS="+str(int((out.pixel_pass=="PASS").sum()) if len(out) else 0))
