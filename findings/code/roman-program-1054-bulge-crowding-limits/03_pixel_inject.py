import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy import ndimage
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
FIELD=int(sys.argv[1]); DET=sys.argv[2]; NB=int(sys.argv[3]) if len(sys.argv)>3 else 12
OUT="work/muse_crowdbulge"; os.makedirs(OUT+"/tmpdir",exist_ok=True)
meta=json.load(open(OUT+"/crowding_meta.json")); EXP=meta["pixel_exposures"][str(FIELD)]
edges=np.array(meta["N30_edges_sourceweighted"][1:-1]); scale=meta["scale_median"]
print(f"field f{FIELD} det {DET} exp {EXP} edges {edges} scale {scale}",flush=True)
B="https://stpubdata.s3.amazonaws.com/roman/public/1054/"
H={"User-Agent":"sky-search-agent (public research)"}
def get(key,dest):
    with requests.get(B+key,headers=H,timeout=900,stream=True) as r:
        r.raise_for_status()
        with open(dest,"wb") as fh:
            for ch in r.iter_content(1<<20): fh.write(ch)
    return dest
catd=OUT+f"/tmpdir/{EXP}_{DET}_cat.parquet"; get("L4/"+EXP+"_"+DET+"_f146_cat.parquet",catd)
cat=pd.read_parquet(catd,columns=["x_psf","y_psf","psf_flux","psf_flux_err","sharpness"]); os.remove(catd)
ok=np.isfinite(cat.x_psf.values)&np.isfinite(cat.y_psf.values)&np.isfinite(cat.psf_flux.values)
cat=cat[ok].reset_index(drop=True)
mag=31.4-2.5*np.log10(np.clip(cat.psf_flux.values,1e-9,None)); cat["mag"]=mag
snr=cat.psf_flux.values/np.where(cat.psf_flux_err.values>0,cat.psf_flux_err.values,np.nan)
cutm=(snr>=10)&(mag<=22.5)&(cat.sharpness.values>=0.35)&(cat.sharpness.values<=1.10)&np.isfinite(snr)
print("L4 sources",len(cat),"cut",int(cutm.sum()),"mag med",float(np.median(mag)),flush=True)
imgd=OUT+f"/tmpdir/{EXP}_{DET}_cal.asdf"; get("L2/"+EXP+"_"+DET+"_f146_cal.asdf",imgd)
import asdf
with asdf.open(imgd) as af:
    ro=af["roman"]; data=np.asarray(ro["data"],dtype=np.float64); err=np.asarray(ro["err"],dtype=np.float64); dq=np.asarray(ro["dq"])
os.remove(imgd); ny,nx=data.shape
print("image",data.shape,"median",float(np.nanmedian(data)),flush=True)
tree=cKDTree(np.c_[cat.x_psf.values,cat.y_psf.values])
cand=np.where((mag>=18)&(mag<=20.5))[0]
dd,_=tree.query(np.c_[cat.x_psf.values[cand],cat.y_psf.values[cand]],k=2,workers=1); cand=cand[dd[:,1]>15]
print("PSF candidates",len(cand),flush=True)
rng=np.random.default_rng(7); cand=rng.choice(cand,size=min(120,len(cand)),replace=False)
yy,xx=np.mgrid[-7:8,-7:8]; rr=np.hypot(xx,yy); ann=(rr>5.5)&(rr<=7)
stamps=[]; ratios=[]
for j in cand:
    cx,cy=int(round(cat.x_psf.values[j])),int(round(cat.y_psf.values[j]))
    if cx<8 or cy<8 or cx>nx-9 or cy>ny-9: continue
    s=data[cy-7:cy+8,cx-7:cx+8].copy()
    if not np.isfinite(s).all(): continue
    s=s-np.median(s[ann]); tot=s[rr<=6].sum()
    if tot<=0: continue
    stamps.append(s/tot); ratios.append(tot/cat.psf_flux.values[j])
if len(stamps)<20:
    print("FAIL fewer than 20 PSF stamps",len(stamps),flush=True); sys.exit(2)
psf=np.median(np.array(stamps),axis=0); psf[rr>7]=0; conv=float(np.median(ratios)); psf=psf/psf.sum()
print("PSF stamps",len(stamps),"conv",conv,"peak",float(psf.max()),flush=True)
def n30_grid(mask):
    cell=30.0/scale/10.0
    gw=int(nx/cell)+1; gh=int(ny/cell)+1
    grid=np.zeros((gh,gw),dtype=np.float32)
    gx=np.clip((cat.x_psf.values[mask]/cell).astype(int),0,gw-1); gy=np.clip((cat.y_psf.values[mask]/cell).astype(int),0,gh-1)
    np.add.at(grid,(gy,gx),1.0)
    rad=10; ky,kx=np.mgrid[-rad:rad+1,-rad:rad+1]; kern=((kx**2+ky**2)<=rad**2).astype(np.float32)
    dens=fftconvolve(grid,kern,mode="same")
    return dens,cell,gw,gh
dens_cut,cell,gw,gh=n30_grid(cutm)
dens_all,_,_,_=n30_grid(np.ones(len(cat),bool))
def at(dens,x,y):
    ix=np.clip((x/cell).astype(int),0,gw-1); iy=np.clip((y/cell).astype(int),0,gh-1); return dens[iy,ix]
# nn to nearest cut source (for catalogue donors and positions)
cut_xy=np.c_[cat.x_psf.values[cutm],cat.y_psf.values[cutm]]; cuttree=cKDTree(cut_xy)
def nncut(x,y):
    d,_=cuttree.query(np.c_[np.atleast_1d(x),np.atleast_1d(y)],k=1,workers=1); return d
mags=[20.5,21.5,22.5,23.5,24.5,25.5]
need={(m,q):NB for m in mags for q in range(5)}
pos=[]; occ={}
rng2=np.random.default_rng(20261212+FIELD*100+int(DET[3:]))
def far_enough(x,y):
    kx,ky=int(x//30),int(y//30)
    for a in range(kx-1,kx+2):
        for b in range(ky-1,ky+2):
            for (ox,oy) in occ.get((a,b),[]):
                if (x-ox)**2+(y-oy)**2<900: return False
    return True
attempts=0
while any(v>0 for v in need.values()) and attempts<600000:
    attempts+=500
    xs=rng2.uniform(40,nx-40,size=500); ys=rng2.uniform(40,ny-40,size=500)
    ns=at(dens_cut,xs,ys); qs=np.clip(np.digitize(ns,edges),0,4)
    for x,y,q in zip(xs,ys,qs):
        ms=[m for m in mags if need[(m,int(q))]>0]
        if not ms: continue
        m=float(rng2.choice(ms))
        if not far_enough(x,y): continue
        need[(m,int(q))]-=1
        pos.append((x,y,m,int(q),float(at(dens_cut,np.array([x]),np.array([y]))[0]),float(at(dens_all,np.array([x]),np.array([y]))[0])))
        occ.setdefault((int(x//30),int(y//30)),[]).append((x,y))
print("positions",len(pos),"attempts",attempts,"unfilled",{k:v for k,v in need.items() if v>0},flush=True)
pos=pd.DataFrame(pos,columns=["x","y","mag_true","q_cut","N30_cut","N30_all"]); pos["field"]=FIELD; pos["det"]=DET; pos["exp"]=EXP
pos.to_csv(OUT+f"/pixel_positions_f{FIELD}_{DET}.csv",index=False)
offs=[-1,-0.5,0,0.5,1.0]; templates=[]
for dy in offs:
    for dx in offs: templates.append(ndimage.shift(psf,shift=(dy,dx),order=3,mode="constant",cval=0.0))
templates=np.array(templates)
def shifted(fx,fy): return ndimage.shift(psf,shift=(fy,fx),order=3,mode="constant",cval=0.0)
def make_image(sign):
    im=data.copy()
    for _,r in pos.iterrows():
        fx=r.x-round(r.x); fy=r.y-round(r.y); cx,cy=int(round(r.x)),int(round(r.y))
        im[cy-7:cy+8,cx-7:cx+8]+=sign*(10**((31.4-r.mag_true)/2.5))*conv*shifted(fx,fy)
    return im
images={"real":make_image(1),"blank":data,"inv":make_image(-1)}
def measure(im,x,y):
    cx,cy=int(round(x)),int(round(y)); s=im[cy-7:cy+8,cx-7:cx+8]; e=err[cy-7:cy+8,cx-7:cx+8]; dqq=dq[cy-7:cy+8,cx-7:cx+8]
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
        fl,sn,off,chi2r=measure(im,r.x,r.y); tn=10**((31.4-r.mag_true)/2.5)
        rows.append(dict(field=FIELD,det=DET,kind=kind,mag_true=float(r.mag_true),q_cut=int(r.q_cut),N30_cut=float(r.N30_cut),x=float(r.x),y=float(r.y),nncut_pix=float(nncut(r.x,r.y)[0]),flux_counts=fl,snr=sn,offset_pix=off,chi2red=chi2r,ratio=((fl/conv)/tn if np.isfinite(fl) else np.nan)))
    print("measured",kind,flush=True)
# shuffled positions: blank image, mirrored x
for _,r in pos.iterrows():
    xs=nx-1-r.x
    fl,sn,off,chi2r=measure(data,xs,r.y); tn=10**((31.4-r.mag_true)/2.5)
    rows.append(dict(field=FIELD,det=DET,kind="shuf",mag_true=float(r.mag_true),q_cut=int(r.q_cut),N30_cut=float(r.N30_cut),x=float(xs),y=float(r.y),nncut_pix=float(nncut(xs,r.y)[0]),flux_counts=fl,snr=sn,offset_pix=off,chi2red=chi2r,ratio=((fl/conv)/tn if np.isfinite(fl) else np.nan)))
print("measured shuf",flush=True)
pd.DataFrame(rows).to_csv(OUT+f"/pixel_measurements_f{FIELD}_{DET}.csv",index=False)
# donor sample: random 30000 L4 rows with err>0,flux>0
don=cat[(cat.psf_flux.values>0)&(cat.psf_flux_err.values>0)].copy()
if len(don)>30000: don=don.sample(30000,random_state=FIELD)
don["field"]=FIELD; don["det"]=DET; don["exp"]=EXP
don["N30_cut"]=at(dens_cut,don.x_psf.values,don.y_psf.values)
don["q_cut"]=np.clip(np.digitize(don.N30_cut.values,edges),0,4)
don["nncut_arcsec"]=nncut(don.x_psf.values,don.y_psf.values)*scale
don.to_csv(OUT+f"/donor_sample_f{FIELD}_{DET}.csv",index=False,columns=["x_psf","y_psf","psf_flux","psf_flux_err","sharpness","mag","field","det","exp","N30_cut","q_cut","nncut_arcsec"])
json.dump(dict(field=FIELD,det=DET,exp=EXP,n_psf_stamps=len(stamps),conv=conv,n_pos=int(len(pos)),unfilled={str(k):v for k,v in need.items() if v>0},scale=scale),open(OUT+f"/pixel_info_f{FIELD}_{DET}.json","w"),indent=1)
print("DONE",FIELD,DET,len(rows),flush=True)
