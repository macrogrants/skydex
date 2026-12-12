import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of frozen-box passers from L2 cal cutouts (range-read via
# code/lmc/calcut.py) in f062/f146/f158/f184/f213, plus an adapted latent check.
# Contingency (frozen in RULES): if >60 passers, top 60 by min IR-colour significance.
import sys, re, json, numpy as np, pandas as pd
sys.path.insert(0,"code/lmc")
from common import read_remote_parquet_columns
import calcut
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbe"
P=pd.read_csv(f"{W}/passers.csv")
print("passers",len(P),flush=True)
if len(P)>60:
    P["sigmin"]=np.minimum((P.c158_213+0.45)/P.ec158_213,(P.c158_184+0.22)/P.ec158_184)
    P=P.sort_values("sigmin",ascending=False).head(60)
    print("truncated to top60 by IR significance (frozen contingency)",flush=True)
ch={}
for tok in open(f"{W}/chosen_pointing.txt").read().split():
    if "=" in tok:
        k,v=tok.split("=",1); ch[k]=v
VIS,IDX=ch["vis"],ch["idx"]
catkeys={}; calkeys={}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "public/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cat",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            k,_,sz=line.rstrip("\n").split("\t"); catkeys[(m.group(4),m.group(5))]=(k,int(sz))
    if "public/1006/L2/" in line and "_cal.asdf" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cal",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            calkeys[(m.group(4),m.group(5))]=line.rstrip("\n").split("\t")[0]
print("catkeys",len(catkeys),"calkeys",len(calkeys),flush=True)
times=json.load(open(f"{W}/exposure_times.json"))
FILTS=["f062","f146","f158","f184","f213"]
srcpos={}  # (det,filt)->(ra,dec,x,y) arrays, cached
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
rows=[]; cuts={}
for n,r in P.iterrows():
    det=f"{int(r.det):02d}"; row=dict(ra=r.ra,dec=r.dec,det=det,simbad_id=r.simbad_id,simbad_otype=r.simbad_otype)
    okall=True
    for f in FILTS:
        try:
            xc,yc,sep=src_xy(det,f,r.ra,r.dec)
            co=calcut.fetch_cutout(None,f"wfi{det}",int(round(xc)),int(round(yc)),half=15,key=calkeys[(det,f)])
            data=co["data"]; dq=co["dq"]
            cen=data[12:19,12:19]; yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
            ann=(np.hypot(xx-15,yy-15)>=10)&(np.isfinite(data))
            bg=np.nanmedian(data[ann]); sd=np.nanstd(data[ann])
            peak=np.nanmax(cen); pk=np.unravel_index(np.nanargmax(cen),cen.shape)
            off=np.hypot(pk[1]+12-15,pk[0]+12-15)
            snr=(peak-bg)/sd if sd>0 else np.nan
            sat=float(np.nanmax(dq[12:19,12:19])) if dq is not None else np.nan
            row[f"peak_{f}"]=float(peak); row[f"snr_{f}"]=float(snr); row[f"off_{f}"]=float(off); row[f"catsep_{f}"]=sep; row[f"dqmax_{f}"]=sat
            cuts[(n,f)]=(co["x0"],co["y0"],data)
            good=(snr>=5)&(off<=3.0)&(sep<1.0)
            okall=okall and good
            print(f"row{n} {f} snr={snr:.1f} off={off:.1f}px sep={sep:.2f}as",flush=True)
        except Exception as ex:
            row[f"snr_{f}"]=np.nan; okall=False; print(f"row{n} {f} FAIL {type(ex).__name__} {ex}",flush=True)
    # adapted latent: present (catalogue S/N>=5) in the EARLIEST filter exposure on this detector
    det_times={f:times.get(f"wfi{det}_{f}","") for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]}
    early=min((v,k) for k,v in det_times.items() if v)
    row["earliest_filt"]=early[1].replace("wfi"+det+"_",""); row["earliest_time"]=early[0]
    row["pixel_pass"]=bool(okall)
    rows.append(row)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_checks.csv",index=False)
print("pixel pass",int(R.pixel_pass.sum()) if len(R) else 0,"of",len(R),flush=True)
# montage (first 12 passers) as PNG
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig,axes=plt.subplots(3,5,figsize=(10,6))
axes=axes.ravel()
for ax in axes: ax.axis("off")
items=list(P.index[:12])
for j,n in enumerate(items):
    for k,f in enumerate(["f062","f158","f213"]):
        if (n,f) in cuts:
            x0,y0,data=cuts[(n,f)]
            ax=axes[j*1] if False else axes[min(j,14)]
            break
# simpler: one panel per passer showing f158
fig2,axes2=plt.subplots(3,4,figsize=(10,7.5)); axes2=axes2.ravel()
for j,n in enumerate(items):
    ax=axes2[j]; ax.axis("off")
    if (n,"f158") in cuts:
        x0,y0,data=cuts[(n,"f158")]
        v=np.nanpercentile(data,[1,99.5]); ax.imshow(data,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
        ax.plot(15,15,"r+",ms=8)
    r=P.loc[n]; ax.set_title(f"{r.ra:.4f} {r.dec:+.4f}\n{r.simbad_id} {r.simbad_otype}",fontsize=7)
for ax in axes2[len(items):]: ax.axis("off")
fig2.tight_layout(); fig2.savefig(f"{W}/pixel_montage.png",dpi=110)
print("wrote pixel_checks.csv + pixel_montage.png")
