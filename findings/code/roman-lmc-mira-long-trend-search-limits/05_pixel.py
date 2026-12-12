import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira")
sys.path.insert(0,os.path.join(ROOT,"code/lmc"))
import calcut as CC
pas=pd.read_csv(os.path.join(OUT,"passers_prepix.csv")).head(60)
def pixpos(infrow,xr,yr):
    X=(infrow.sx+2044)+infrow.axx*(xr-2044)+infrow.axy*(yr-2044)
    Y=(infrow.sy+2044)+infrow.ayx*(xr-2044)+infrow.ayy*(yr-2044)
    return float(X),float(Y)
def apmag(cut):
    d=cut["data"].astype(float); dq=cut["dq"]; h=d.shape[0]//2
    yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]; rr=np.hypot(xx-h,yy-h)
    core=rr<=3.0; ring=(rr>=8)&(rr<=12)
    sky=np.nanmedian(d[ring]); noise=1.4826*np.nanmedian(np.abs(d[ring]-sky))
    flux=np.nansum(d[core]-sky); ferr=noise*np.sqrt(core.sum())
    njy=flux*cut["njy_per_dn"]
    mag=31.4-2.5*np.log10(njy) if njy>0 else np.nan
    sat=int(((dq[core]>>1)&1).any()) if dq is not None else -1
    peak=float(np.nanmax(d[core])) if np.isfinite(d[core]).any() else np.nan
    return mag,float(flux/max(ferr,1e-30)),sat,peak
results=[]
for _,r in pas.iterrows():
    det=str(r.det); sid=int(r.sid)
    rec=dict(det=det,sid=sid,ra=r.ra,dec=r.dec,d21=r.d21,S21=r.S21,tier_prepix=r.tier_prepix)
    try:
        mags={0:[],1:[]}; sats={0:[],1:[]}; snrs={0:[],1:[]}
        refs={}
        for date in [0,1]:
            ref=pd.read_parquet(os.path.join(ROOT,"work/lmc/lc/%s_d%d_ref.parquet"%(det,date)))
            row=ref[ref.sid==sid]
            if len(row)==0: raise ValueError("sid not in ref d%d"%date)
            row=row.iloc[0]; refs[date]=ref
            inf=pd.read_csv(os.path.join(ROOT,"work/lmc/lc/%s_d%d_exposures.csv"%(det,date)))
            for ei in [0,len(inf)//2,len(inf)-1]:
                infrow=inf.iloc[ei]; X,Y=pixpos(infrow,float(row.x_psf),float(row.y_psf))
                cut=CC.fetch_cutout(str(infrow.exp),det,X,Y,half=20,want_dq=True)
                mg,snr,sat,peak=apmag(cut); mags[date].append(mg); snrs[date].append(snr); sats[date].append(sat)
        m0=float(np.nanmedian(mags[0])); m1=float(np.nanmedian(mags[1])); dpix=m1-m0
        rec.update(pixmagE1=m0,pixmagE2=m1,pix_d21=dpix,pixsnrE1=float(np.nanmedian(snrs[0])),pixsnrE2=float(np.nanmedian(snrs[1])),pixsatE1=int(max(sats[0])),pixsatE2=int(max(sats[1])))
        # neighbours in d1 ref within 1.5 arcsec: ref coords in pix (0.11 arcsec/px nominal from ref separation in ra/dec)
        ref=refs[1]; cosd=np.cos(np.radians(r.dec)); dra=(ref.ra.values-r.ra)*cosd*3600; ddec=(ref.dec.values-r.dec)*3600; sep=np.hypot(dra,ddec)
        magref=31.4-2.5*np.log10(np.maximum(ref.psf_flux.values,1e-9))
        nb=np.where((sep>0.01)&(sep<=1.5))[0]
        bright=[int(x) for x in nb if magref[x]<r.mean1018-1.0]
        rec.update(n_neigh_1p5=int(len(nb)),n_bright_neigh=int(len(bright)),bright_neigh_sep=";".join("%.2f"%sep[x] for x in bright[:5]))
        direction_ok=np.isfinite(dpix) and (np.sign(dpix)==np.sign(r.d21)) and abs(dpix)>=0.10
        present=np.isfinite(m0) and np.isfinite(m1) and rec["pixsnrE1"]>5 and rec["pixsnrE2"]>5
        rec["pixpass"]=bool(present and direction_ok and len(bright)==0 and rec["pixsatE1"]==0 and rec["pixsatE2"]==0)
        rec["pix_note"]="present=%s dir_ok=%s brightneigh=%d sat=%d/%d" % (present,bool(direction_ok),len(bright),rec["pixsatE1"],rec["pixsatE2"])
    except Exception as e:
        rec.update(pixpass=False,pix_note="FAILED %r"%(e,))
    results.append(rec); print(rec,flush=True)
    pd.DataFrame(results).to_csv(os.path.join(OUT,"pixel_results.csv"),index=False)
print("DONE pix %d/%d pass" % (sum(x.get("pixpass",False) for x in results),len(results)))
