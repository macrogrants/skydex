import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# LMC finalist pixel vetting on program-1006 L2 cal cutouts (range reads via
# copied calcut/common in this folder), filters f062/f158/f184/f213, criteria
# as in muse_lmcbe: per filter peak S/N>=5 within central 7x7px, peak <=3px
# from centre, catalogue match <1arcsec. Adapted latent check: the source
# must be catalogued at S/N>=5 in the earliest filter exposure on its
# detector (exposure_times.json of muse_lmcbe, read-only) -- a later-filter
# latent cannot explain a detection already present in the first exposure.
import sys, re, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_romanredorphan")
from common import read_remote_parquet_columns
import calcut
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_romanredorphan"
F=pd.read_csv(f"{W}/finalists.csv",dtype={"fid_str":str})
F["field"]=F["field"].astype(str)
P=F[F.field=="LMC"].copy()
print("LMC finalists",len(P),flush=True)
ch={}
for tok in open("work/muse_lmcbe/chosen_pointing.txt").read().split():
    if "=" in tok:
        k,v=tok.split("=",1); ch[k]=v
VIS,IDX=ch["vis"],ch["idx"]
print("pointing vis,idx",VIS,IDX,flush=True)
catkeys={}; calkeys={}
for line in open("data/index/keys.tsv"):
    if "public/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cat",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            k,_,sz=line.rstrip("\n").split("\t"); catkeys[(m.group(4),m.group(5))]=(k,int(sz))
    if "public/1006/L2/" in line and "_cal.asdf" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cal",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            calkeys[(m.group(4),m.group(5))]=line.rstrip("\n").split("\t")[0]
print("catkeys",len(catkeys),"calkeys",len(calkeys),flush=True)
times=json.load(open("work/muse_lmcbe/exposure_times.json"))
FILTS=["f062","f158","f184","f213"]
srcpos={}
def src_xy(det,filt,ra,dec):
    kk=(det,filt)
    if kk not in srcpos:
        k,sz=catkeys[kk]
        c,_,_=read_remote_parquet_columns(k,sz,["ra","dec","x_psf","y_psf"])
        srcpos[kk]=(c["ra"],c["dec"],c["x_psf"],c["y_psf"])
    ras,decs,xs,ys=srcpos[kk]
    xy=np.c_[(ras-ra)*np.cos(np.radians(dec)),decs-dec]*3600
    i=int(np.argmin(np.hypot(xy[:,0],xy[:,1])))
    return xs[i],ys[i],float(np.hypot(xy[i,0],xy[i,1]))
# parent rows for this finalist set (det + per-filter sn from sample)
PAR=pd.read_parquet("work/muse_romanredorphan/parent_LMC.parquet")
rows=[]; cuts={}
for _,r in P.iterrows():
    # find parent row by position
    d2=((PAR.ra-r.ra)*3600*np.cos(np.radians(r.dec)))**2+((PAR.dec-r.dec)*3600)**2
    j=int(d2.idxmin()); prow=PAR.loc[j]
    det=f"{int(prow.det):02d}"
    row=dict(fid_str=r.fid_str,det=det,ra=float(r.ra),dec=float(r.dec),parent_sep2=float(d2.min()))
    okall=True
    for f in FILTS:
        try:
            xc,yc,sep=src_xy(det,f,float(r.ra),float(r.dec))
            co=calcut.fetch_cutout(None,f"wfi{det}",int(round(xc)),int(round(yc)),half=15,key=calkeys[(det,f)])
            data=co["data"]
            cen=data[12:19,12:19]; yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
            ann=(np.hypot(xx-15,yy-15)>=10)&(np.isfinite(data))
            bg=np.nanmedian(data[ann]); sd=np.nanstd(data[ann])
            peak=np.nanmax(cen); pk=np.unravel_index(np.nanargmax(cen),cen.shape)
            off=np.hypot(pk[1]+12-15,pk[0]+12-15)
            snr=(peak-bg)/sd if sd>0 else np.nan
            row[f"snr_{f}"]=float(snr); row[f"off_{f}"]=float(off); row[f"catsep_{f}"]=float(sep)
            cuts[(r.fid_str,f)]=data
            okall=okall and bool((snr>=5)&(off<=3.0)&(sep<1.0))
            print(r.fid_str,f,f"snr={snr:.1f} off={off:.1f}px sep={sep:.2f}",flush=True)
        except Exception as ex:
            row[f"snr_{f}"]=np.nan; okall=False
            print(r.fid_str,f,"FAIL",repr(ex)[:100],flush=True)
    det_times={f:times.get(f"wfi{det}_{f}","") for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]}
    early=min((v,k) for k,v in det_times.items() if v)
    ef=early[1].replace("wfi"+det+"_","")
    esn=float(prow[f"sn_{ef}"]) if f"sn_{ef}" in prow else np.nan
    row["earliest_filt"]=ef; row["earliest_sn"]=esn; row["latent_adapted_pass"]=bool(esn>=5)
    row["pixel_pass"]=bool(okall)
    rows.append(row)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_lmc_log.csv",index=False)
print(R.to_string(index=False),flush=True)
# per-finalist montage PNGs (f158 panel + others)
os.makedirs(f"{W}/pixel",exist_ok=True)
for _,r in P.iterrows():
    fig,axes=plt.subplots(1,len(FILTS),figsize=(2.6*len(FILTS),2.8))
    for ax,f in zip(axes,FILTS):
        ax.axis("off"); ax.set_title(f,fontsize=9)
        if (r.fid_str,f) in cuts:
            data=cuts[(r.fid_str,f)]
            v=np.nanpercentile(data,[1,99.5]); ax.imshow(data,vmin=v[0],vmax=v[1],cmap="gray_r",origin="lower")
            ax.plot(15,15,"r+",ms=8)
    fig.suptitle(f"LMC {r.fid_str} F158={r.mag_f158:.2f}",fontsize=10)
    fig.savefig(f"{W}/pixel/{str(r.fid_str).replace('/','_')}.png",dpi=100,bbox_inches="tight"); plt.close(fig)
print("PIXELS LMC DONE pass",int(R.pixel_pass.sum()) if len(R) else 0,"of",len(R),flush=True)
