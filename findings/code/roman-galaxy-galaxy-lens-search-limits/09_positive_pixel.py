import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_lensedgal")
import l3io, cellwcs
PX=0.055
def aper(img,x,y,r=5.5):
    xi,yi=int(round(x)),int(round(y)); H=18
    y0,y1=max(0,yi-H),min(img.shape[0],yi+H+1); x0,x1=max(0,xi-H),min(img.shape[1],xi+H+1)
    s=img[y0:y1,x0:x1].astype(float); yy,xx=np.mgrid[y0:y1,x0:x1]
    d2=(xx-x)**2+(yy-y)**2; disk=d2<=r*r; ann=(d2>=100)&(d2<=256)
    bg=np.nanmedian(s[ann]); flux=np.nansum(s[disk])-bg*int(disk.sum())
    mad=np.nanmedian(np.abs(s[ann]-bg))*1.4826; sig=mad*np.sqrt(int(disk.sum()))
    return float(flux),float(sig)
# DESJ0352-4928 system from systems_all (Tier D around the in-sample lens)
sysall=pd.read_csv("work/muse_lensedgal/systems_all.csv",low_memory=False)
cand=sysall[(sysall.control=="real")&(sysall.prog==1062)]
sep=3600*np.hypot((cand.lens_ra-58.20188064614207)*np.cos(np.radians(-49.47055334943514)),cand.lens_dec-(-49.47055334943514))
cand=cand[sep<2]
print("DESJ0352 Tier systems:\n",cand[["tier","lens_ra","lens_dec","feat1_ra","feat1_dec","feat2_ra","feat2_dec","rho1","rho2","angle","C1","C2"]].to_string(index=False),flush=True)
if len(cand)==0:
    print("NO TIER SYSTEM"); sys.exit(0)
r=cand[cand.tier=="D"].iloc[0] if (cand.tier=="D").any() else cand.iloc[0]
prog="1062"; cell=r.lens_cell
keys=[]
with open("data/index/keys.tsv") as fh:
    for line in fh:
        k=line.split("\t")[0]
        if "_coadd.asdf" in k: keys.append(k)
def first_key(filt):
    c=sorted([k for k in keys if f"/{prog}/L3/" in k and cell in k and f"_{filt}_coadd" in k])
    return c[0] if c else None
rows=[]
lx,ly=cellwcs.sky2pix(prog,cell,r.lens_ra,r.lens_dec)
pts=[("lens",r.lens_ra,r.lens_dec),("feat1",r.feat1_ra,r.feat1_dec)]
if np.isfinite(r.feat2_ra): pts.append(("feat2",r.feat2_ra,r.feat2_dec))
arrays={}
for filt in ["f062","f158"]:
    cand=sorted([k for k in keys if f"/{prog}/L3/" in k and cell in k and f"_{filt}_coadd" in k])
    arrays[filt]=None
    for key in cand:
        print("fetch",filt,key,flush=True)
        arr=l3io.read_array(key,"data")
        xi0,yi0=int(round(lx)),int(round(ly))
        patch=arr[max(0,yi0-10):yi0+11,max(0,xi0-10):xi0+11]
        if patch.size and np.isfinite(patch).mean()>0.5:
            arrays[filt]=arr; print(" covered",flush=True); break
        print(" not covered, next",flush=True); del arr
for lab,ra,dec in pts:
    x,y=cellwcs.sky2pix(prog,cell,ra,dec)
    rec=dict(label=lab,ra=float(ra),dec=float(dec),rho_arcsec=float(np.hypot(x-lx,y-ly)*PX))
    for filt,img in arrays.items():
        if img is None: continue
        flux,sig=aper(img,x,y); rec[f"sn_{filt}"]=flux/sig if sig>0 else np.nan
        rec[f"mag_{filt}"]=31.4-2.5*np.log10(flux*71.05) if flux>0 else np.nan
    if np.isfinite(rec.get("mag_f062",np.nan)) and np.isfinite(rec.get("mag_f158",np.nan)):
        rec["Cpix_f062_f158"]=rec["mag_f062"]-rec["mag_f158"]
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv("work/muse_lensedgal/positive_pixel_desj0352.csv",index=False)
print("DONE")
