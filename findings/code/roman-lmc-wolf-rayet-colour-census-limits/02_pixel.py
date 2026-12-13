import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of Tier U passers (frozen cap 60; n=10 so all). L2 cal
# cutouts via code/lmc/calcut.py in 1006 pointing 01001001/047, filters
# F062/F146/F158/F184/F213. Adapted latent check: catalogued SN>=5 in the
# earliest filter exposure on the detector. Full predecessor-pixel test NOT run.
import sys, re, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0,"code/lmc")
from common import read_remote_parquet_columns
import calcut
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"
P=pd.read_csv(f"{W}/passers_U.csv")
print("TierU passers",len(P),"(frozen cap 60: all checked)",flush=True)
assert len(P)<=60
ch={}
for tok in open(f"{ROOT}/work/muse_lmcbe/chosen_pointing.txt").read().split():
    if "=" in tok:
        k,v=tok.split("=",1); ch[k]=v
VIS,IDX=ch["vis"],ch["idx"]
print("pointing",VIS,IDX,flush=True)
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
times=json.load(open(f"{ROOT}/work/muse_lmcbe/exposure_times.json"))
FILTS=["f062","f146","f158","f184","f213"]
ALLF=["f062","f087","f106","f129","f146","f158","f184","f213"]
srcpos={}
def src_xy(det,filt,ra,dec):
    kk=(det,filt)
    if kk not in srcpos:
        k,sz=catkeys[kk]
        c,_,_=read_remote_parquet_columns(k,sz,["ra","dec","x_psf","y_psf","psf_flux","psf_flux_err"])
        srcpos[kk]=(c["ra"],c["dec"],c["x_psf"],c["y_psf"],c["psf_flux"],c["psf_flux_err"])
    ras,decs,xs,ys,fl,er=srcpos[kk]
    xy=np.c_[(ras-ra)*np.cos(np.radians(dec)),decs-dec]*3600
    i=int(np.argmin(np.hypot(xy[:,0],xy[:,1])))
    sn=float(fl[i]/er[i]) if er[i] and np.isfinite(er[i]) and er[i]>0 else np.nan
    return xs[i],ys[i],float(np.hypot(xy[i,0],xy[i,1])),sn
# covering 1006 detector by sky position (det numbers differ 1018 vs 1006 pointing)
SAMP=pd.read_parquet(f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet",columns=["det","ra","dec"])
spts=np.c_[SAMP.ra.values*np.cos(np.radians(SAMP.dec.values)),SAMP.dec.values]*3600.0
stree=cKDTree(spts)
rows=[]; cuts={}
for n,r in enumerate(P.itertuples()):
    det1018=str(r.det).replace("wfi","")
    q=np.array([float(r.ra)*np.cos(np.radians(float(r.dec))),float(r.dec)])*3600.0
    ssep,sidx=stree.query(q,k=1); det1006=f"{int(SAMP.det.values[sidx]):02d}"
    row=dict(idx=n,det=det1018,det1006=det1006,sample_sep_as=float(ssep),sid=int(r.sid),ra=float(r.ra),dec=float(r.dec),m_f158=float(r.m_f158),sigmin=float(r.sigmin))
    if ssep>=2.0:
        row["coverage"]="no_1006_047_coverage"
        for f in FILTS: row[f"snr_{f}"]=np.nan
        row["earliest_filt"]=""; row["earliest_time"]=""; row["earliest_sep_as"]=np.nan; row["earliest_catsn"]=np.nan
        row["adapted_latent_pass"]=False; row["pixel_pass"]=False
        rows.append(row); print(f"row{n} NO 1006/047 COVERAGE nearest sample {ssep:.1f}as",flush=True); continue
    row["coverage"]="ok"
    det=det1006
    okall=True
    for f in FILTS:
        try:
            xc,yc,sep,sncat=src_xy(det,f,float(r.ra),float(r.dec))
            co=calcut.fetch_cutout(None,f"wfi{det}",int(round(xc)),int(round(yc)),half=15,key=calkeys[(det,f)])
            data=co["data"]; dq=co["dq"]
            cen=data[12:19,12:19]; yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
            ann=(np.hypot(xx-15,yy-15)>=10)&(np.isfinite(data))
            bg=np.nanmedian(data[ann]); sd=np.nanstd(data[ann])
            peak=np.nanmax(cen); pk=np.unravel_index(np.nanargmax(cen),cen.shape)
            off=np.hypot(pk[1]+12-15,pk[0]+12-15)
            snr=(peak-bg)/sd if sd>0 else np.nan
            row[f"peak_{f}"]=float(peak); row[f"snr_{f}"]=float(snr); row[f"off_{f}"]=float(off); row[f"catsep_{f}"]=sep; row[f"catsn_{f}"]=sncat
            cuts[(n,f)]=data.astype("f4")
            good=(snr>=5)&(off<=3.0)&(sep<1.0)
            okall=okall and good
            print(f"row{n} {f} snr={snr:.1f} off={off:.1f}px sep={sep:.2f}as catsn={sncat:.1f}",flush=True)
        except Exception as ex:
            row[f"snr_{f}"]=np.nan; okall=False; print(f"row{n} {f} FAIL {type(ex).__name__} {ex}",flush=True)
    # adapted latent: earliest filter exposure on this detector
    det_times={f:times.get(f"wfi{det}_{f}","") for f in ALLF}
    early=min((v,k) for k,v in det_times.items() if v)
    ef=early[1].replace("wfi"+det+"_","")
    try:
        _,_,esep,esn=src_xy(det,ef,float(r.ra),float(r.dec))
    except Exception as ex:
        esep,esn=np.nan,np.nan
    row["earliest_filt"]=ef; row["earliest_time"]=early[0]; row["earliest_sep_as"]=esep; row["earliest_catsn"]=esn
    row["adapted_latent_pass"]=bool(np.isfinite(esn) and esn>=5 and esep<1.0)
    row["pixel_pass"]=bool(okall)
    rows.append(row)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_checks.csv",index=False)
print("pixel pass",int(R.pixel_pass.sum()) if len(R) else 0,"of",len(R),flush=True)
print("adapted latent pass",int(R.adapted_latent_pass.sum()) if len(R) else 0,"of",len(R),flush=True)
# save cutouts for montage figure
save={}
for (n,f),d in cuts.items(): save[f"r{n}_{f}"]=d
np.savez_compressed(f"{W}/pixel_cutouts.npz",**save)
print("wrote pixel_checks.csv + pixel_cutouts.npz",flush=True)
