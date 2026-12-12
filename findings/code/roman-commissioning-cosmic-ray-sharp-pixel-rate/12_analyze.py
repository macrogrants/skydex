import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd
from scipy import stats
files=sorted(glob.glob("work/muse_cosmicrate/chunks/*.npz"))
print("chunk files",len(files))
seedcnt={d:np.zeros((4088,4088),dtype=np.uint8) for d in range(1,19)}
dnucnt={d:np.zeros((4088,4088),dtype=np.uint8) for d in range(1,19)}
hwa={d:set() for d in range(1,19)}; nexp={d:0 for d in range(1,19)}; data={}
for f in files:
    z=np.load(f); d=int(z["det"]); data[f]=z; nexp[d]+=1
    s=np.zeros((4088,4088),bool); s[z["seed_y"],z["seed_x"]]=True; seedcnt[d]+=s.astype(np.uint8)
    t=np.zeros((4088,4088),bool); t[z["dn_y"],z["dn_x"]]=True; dnucnt[d]+=t.astype(np.uint8)
print("exposures per det",nexp)
persistent={d:(seedcnt[d]>=3) for d in range(1,19)}
staticdnu={d:(dnucnt[d]>=3) for d in range(1,19)}
for f,z in data.items():
    d=int(z["det"]); hwa[d].update(zip(z["hw_y"].tolist(),z["hw_x"].tolist()))
hotunion={}
for d in range(1,19):
    m=persistent[d].copy(); m|=staticdnu[d]
    if hwa[d]:
        yy=np.array([p[0] for p in hwa[d]]); xx=np.array([p[1] for p in hwa[d]]); m[yy,xx]=True
    hotunion[d]=m
    print("det",d,"union",int(m.sum()),"persistent",int(persistent[d].sum()),"staticDNU",int(staticdnu[d].sum()),"hotwarm",len(hwa[d]))
def clean_mask(z,prefix,det):
    hu=hotunion[det]; starts=z[prefix+"_pix_start"]; py=z[prefix+"_pix_y"]; px=z[prefix+"_pix_x"]
    keep=np.ones(len(z[prefix+"_y"]),bool)
    for i in range(len(keep)):
        a,b=int(starts[i]),int(starts[i+1])
        if hu[py[a:b],px[a:b]].any(): keep[i]=False
    return keep
rows=[]
for f,z in data.items():
    d=int(z["det"]); area=int(z["valid_count"]-hotunion[d].sum())
    kr=clean_mask(z,"r",d); ki=clean_mask(z,"i",d)
    jump_any=z["r_dq_any_jump"][kr]; jump_peak=((z["r_dq_peak"][kr].astype(np.uint64)&4)!=0); dnu_peak=((z["r_dq_peak"][kr].astype(np.uint64)&1)!=0)
    rows.append(dict(file=os.path.basename(f),prog=str(z["prog"]),exp=str(z["exp"]),det=d,filt=str(z["filt"]),exptime=float(z["exptime"]),
      area_pix=area,n_real_clean=int(kr.sum()),n_inv_clean=int(ki.sum()),n_real_raw=int(z["n_real"]),n_inv_raw=int(z["n_inv"]),
      jump_any=int(jump_any.sum()),jump_peak=int(jump_peak.sum()),dnu_peak=int(dnu_peak.sum()),
      sig_bins=";".join(str(int(((z["r_sigN"][kr]>=lo)&(z["r_sigN"][kr]<hi)).sum())) for lo,hi in [(12,20),(20,40),(40,100),(100,1e18)]),
      inv_sig_bins=";".join(str(int(((z["i_sigN"][ki]>=lo)&(z["i_sigN"][ki]<hi)).sum())) for lo,hi in [(12,20),(20,40),(40,100),(100,1e18)]),
      npix_dist=";".join(str(int((z["r_npix"][kr]==k).sum())) for k in [1,2,3,4,5,6]),
      fetch_mode=str(z["mode"]) if "mode" in z else "full"))
df=pd.DataFrame(rows); df.to_csv("work/muse_cosmicrate/per_detexp.csv",index=False)
print(df.to_string())
def rate(g,label):
    N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); A=float((g.area_pix*g.exptime).sum()); net=N-I; err=np.sqrt(N+I)
    print(f"{label}: detexp={len(g)} N={N} Inv={I} net={net} net_per1e6pixs={net/A*1e6:.4f} +- {err/A*1e6:.4f} raw_per1e6={N/A*1e6:.4f} (per cm2/s nominal 10um = per1e6pixs value)")
    return net/A*1e6
for prog,g in df.groupby("prog"): rate(g,f"prog{prog}")
rate(df,"ALL")
print("per detector:")
for d,g in df.groupby("det"):
    N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); A=float((g.area_pix*g.exptime).sum())
    print(f" det{d:02d} n={len(g)} N={N} I={I} net={N-I} rate1e6={(N-I)/A*1e6:.3f} +- {np.sqrt(N+I)/A*1e6:.3f} jump_any={g.jump_any.sum()/max(N,1):.3f}")
print("per exposure:")
for (prog,exp),g in df.groupby(["prog","exp"]):
    N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); A=float((g.area_pix*g.exptime).sum())
    print(f" {prog} {exp} ndets={len(g)} N={N} I={I} rate1e6={(N-I)/A*1e6:.3f} +- {np.sqrt(N+I)/A*1e6:.3f}")
print("DQ recovery overall jump_any",int(df.jump_any.sum()),"/",int(df.n_real_clean.sum()),"=",float(df.jump_any.sum()/max(df.n_real_clean.sum(),1)),"jump_peak",float(df.jump_peak.sum()/max(df.n_real_clean.sum(),1)),"dnu_peak",float(df.dnu_peak.sum()/max(df.n_real_clean.sum(),1)))
for prog,g in df.groupby("prog"):
    rows2=[]
    for exp,gg in g.groupby("exp"): rows2.append((int(gg.n_real_clean.sum()),float((gg.area_pix*gg.exptime).sum())))
    N=np.array([r[0] for r in rows2],float); A=np.array([r[1] for r in rows2],float); lam=N.sum()/A.sum()*A
    chi2=float(((N-lam)**2/lam).sum()); dof=len(N)-1
    print(f"constancy {prog}: chi2={chi2:.1f} dof={dof} p={stats.chi2.sf(chi2,dof):.3f}")
