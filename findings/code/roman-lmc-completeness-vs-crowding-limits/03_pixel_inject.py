import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy import ndimage
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
EXP="r0101801003001001001_0001"; DET=sys.argv[1]; NB=int(sys.argv[2]) if len(sys.argv)>2 else 15
B="https://stpubdata.s3.amazonaws.com/roman/public/1018/"
H={"User-Agent":"sky-search-agent (public research)"}
OUT="work/muse_crowding"; os.makedirs(OUT+"/tmpdir",exist_ok=True)
edges=np.array(json.load(open(OUT+"/crowding_meta.json"))["N30_edges_sourceweighted"][1:-1]); print("det",DET,"edges",edges,flush=True)
def get(key,dest):
    with requests.get(B+key,headers=H,timeout=900,stream=True) as r:
        r.raise_for_status()
        with open(dest,"wb") as f:
            for ch in r.iter_content(1<<20): f.write(ch)
    return dest
catd=OUT+"/tmpdir/"+EXP+"_"+DET+"_cat.parquet"; get("L4/"+EXP+"_"+DET+"_f146_cat.parquet",catd)
cat=pd.read_parquet(catd,columns=["x_psf","y_psf","psf_flux","psf_flux_err","sharpness"]); os.remove(catd)
ok=np.isfinite(cat.x_psf.values)&np.isfinite(cat.y_psf.values)&np.isfinite(cat.psf_flux.values)
cat=cat[ok].reset_index(drop=True); mag=31.4-2.5*np.log10(np.clip(cat.psf_flux.values,1e-9,None)); cat["mag"]=mag
print("L4 sources",len(cat),"mag med",float(np.median(mag)),flush=True)
imgd=OUT+"/tmpdir/"+EXP+"_"+DET+"_cal.asdf"; get("L2/"+EXP+"_"+DET+"_f146_cal.asdf",imgd)
import asdf
with asdf.open(imgd) as af:
    ro=af["roman"]; data=np.asarray(ro["data"],dtype=np.float64); err=np.asarray(ro["err"],dtype=np.float64); dq=np.asarray(ro["dq"])
os.remove(imgd); print("image",data.shape,"median",float(np.nanmedian(data)),"err med",float(np.nanmedian(err)),flush=True)
ny,nx=data.shape
tree=cKDTree(np.c_[cat.x_psf.values,cat.y_psf.values])
cand=np.where((cat.mag.values>=18)&(cat.mag.values<=20.5))[0]
dd,_=tree.query(np.c_[cat.x_psf.values[cand],cat.y_psf.values[cand]],k=2,workers=1); cand=cand[dd[:,1]>15]
print("PSF star candidates",len(cand),flush=True)
rng=np.random.default_rng(7); cand=rng.choice(cand,size=min(120,len(cand)),replace=False)
yy,xx=np.mgrid[-7:8,-7:8]; rr=np.hypot(xx,yy); ann=(rr>5.5)&(rr<=7)
stamps=[]; ratios=[]
for j in cand:
    cx,cy=int(round(cat.x_psf.values[j])),int(round(cat.y_psf.values[j]))
    if cx<8 or cy<8 or cx>nx-9 or cy>ny-9: continue
    s=data[cy-7:cy+8,cx-7:cx+8].copy()
    if not np.isfinite(s).all(): continue
    bg=np.median(s[ann]); s=s-bg; tot=s[rr<=6].sum()
    if tot<=0: continue
    stamps.append(s/tot); ratios.append(tot/cat.psf_flux.values[j])
psf=np.median(np.array(stamps),axis=0); psf[rr>7]=0
conv=float(np.median(ratios)); psf=psf/psf.sum()
print("PSF stamps",len(stamps),"conv counts/nJy",conv,"psf peak",float(psf.max()),flush=True)
cell=30/0.11/10.0
gx=np.clip((cat.x_psf.values/cell).astype(int),0,int(nx/cell)); gy=np.clip((cat.y_psf.values/cell).astype(int),0,int(ny/cell))
gw=int(nx/cell)+1; gh=int(ny/cell)+1; grid=np.zeros((gh,gw),dtype=np.float32); np.add.at(grid,(gy,gx),1.0)
ky,kx=np.mgrid[-10:11,-10:11]; kern=((kx**2+ky**2)<=100).astype(np.float32)
dens=fftconvolve(grid,kern,mode="same"); del grid
def n30_at(x,y):
    ix=np.clip((x/cell).astype(int),0,gw-1); iy=np.clip((y/cell).astype(int),0,gh-1); return dens[iy,ix]
print("image N30 at cat median",float(np.median(n30_at(cat.x_psf.values[:5000],cat.y_psf.values[:5000]))),flush=True)
mags=[20.5,21.5,22.5,23.5,24.5,25.5]; need={(m,q):NB for m in mags for q in range(5)}
pos=[]; occ_cells={}
rng2=np.random.default_rng(20261212)
def far_enough(x,y):
    kx,ky=int(x//30),int(y//30)
    for a in range(kx-1,kx+2):
        for b in range(ky-1,ky+2):
            for (ox,oy) in occ_cells.get((a,b),[]):
                if (x-ox)**2+(y-oy)**2<900: return False
    return True
attempts=0
while any(v>0 for v in need.values()) and attempts<300000:
    attempts+=500
    xs=rng2.uniform(40,nx-40,size=500); ys=rng2.uniform(40,ny-40,size=500); ns=n30_at(xs,ys); qs=np.clip(np.digitize(ns,edges),0,4)
    for x,y,q in zip(xs,ys,qs):
        ms=[m for m in mags if need[(m,int(q))]>0]
        if not ms: continue
        m=float(rng2.choice(ms))
        if not far_enough(x,y): continue
        need[(m,int(q))]-=1; pos.append((x,y,m,int(q),float(n30_at(np.array([x]),np.array([y]))[0])))
        occ_cells.setdefault((int(x//30),int(y//30)),[]).append((x,y))
print("positions",len(pos),"attempts",attempts,"unfilled",{k:v for k,v in need.items() if v>0},flush=True)
pos=pd.DataFrame(pos,columns=["x","y","mag_true","q","N30"]); pos.to_csv(OUT+"/pixel_positions_"+DET+".csv",index=False)
offs=[-1,-0.5,0,0.5,1.0]; templates=[]
for dy in offs:
    for dx in offs: templates.append(ndimage.shift(psf,shift=(dy,dx),order=3,mode="constant",cval=0.0))
templates=np.array(templates)
def shifted_psf(fx,fy): return ndimage.shift(psf,shift=(fy,fx),order=3,mode="constant",cval=0.0)
def make_image(sign):
    im=data.copy()
    for _,r in pos.iterrows():
        fx=r.x-round(r.x); fy=r.y-round(r.y); cx,cy=int(round(r.x)),int(round(r.y))
        st=shifted_psf(fx,fy); flux_njy=10**((31.4-r.mag_true)/2.5)
        im[cy-7:cy+8,cx-7:cx+8]+=sign*flux_njy*conv*st
    return im
images={"real":make_image(1),"blank":data,"inv":make_image(-1)}
def measure(im,x,y):
    cx,cy=int(round(x)),int(round(y))
    s=im[cy-7:cy+8,cx-7:cx+8]; e=err[cy-7:cy+8,cx-7:cx+8]; dqq=dq[cy-7:cy+8,cx-7:cx+8]
    if s.shape!=(15,15): return np.nan,np.nan,np.nan,np.nan
    w=np.isfinite(s)&np.isfinite(e)&(e>0)&(dqq==0)
    if w.sum()<100: return np.nan,np.nan,np.nan,np.nan
    yv=s[w]; ev=e[w]; best=None
    for ti,tmpl in enumerate(templates):
        X=np.c_[tmpl[w],np.ones(int(w.sum()))]; Xw=X/ev[:,None]; yw=yv/ev
        try:
            beta,_,_,_=np.linalg.lstsq(Xw,yw,rcond=None); cov=np.linalg.inv(Xw.T@Xw)
        except Exception: continue
        chi2=float(np.sum((yw-Xw@beta)**2))
        if best is None or chi2<best[0]: best=(chi2,float(beta[0]),float(np.sqrt(max(cov[0,0],0))),offs[ti//5],offs[ti%5])
    if best is None: return np.nan,np.nan,np.nan,np.nan
    chi2,fl,flerr,dy,dx=best; return fl,(fl/flerr if flerr>0 else np.nan),float(np.hypot(dx,dy)),chi2/max(int(w.sum())-2,1)
rows=[]
for kind,im in images.items():
    for _,r in pos.iterrows():
        fl,snr,off,chi2r=measure(im,r.x,r.y); true_njy=10**((31.4-r.mag_true)/2.5)
        rows.append(dict(det=DET,kind=kind,mag_true=float(r.mag_true),q=int(r.q),N30=float(r.N30),x=float(r.x),y=float(r.y),flux_counts=fl,snr=snr,offset_pix=off,chi2red=chi2r,ratio=((fl/conv)/true_njy if np.isfinite(fl) else np.nan)))
    print("measured",kind,flush=True)
out=pd.DataFrame(rows); out.to_csv(OUT+"/pixel_measurements_"+DET+".csv",index=False)
json.dump(dict(det=DET,exp=EXP,n_psf_stamps=len(stamps),conv_counts_per_njy=conv,n_pos=int(len(pos)),unfilled={str(k):v for k,v in need.items() if v>0}),open(OUT+"/pixel_info_"+DET+".json","w"),indent=1)
print("DONE",DET,len(out),flush=True)
