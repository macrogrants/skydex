import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# 1028 geometry refit (amendment 4, pre-search): PFAC hiermodel surfaces for WFI01-03 as fixed priors
# (same detectors/instrument; wave-1 PR726), per-exposure offsets + per-detector dk fitted from 1028
# profiles. Per star: a,b,sig,scat from 44_geom centroid fit (reliable); profile extracted along that
# trace; t_ref scanned with k = k_surf(x0,y0)+dk and SED slope alpha free. dk chosen per det-exp by
# median wrms over pool stars. Output refit_<exp>.csv; LOO validation in 46c_loo.py.
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_grism_lmc"); import speclib as L
from scipy.ndimage import median_filter
def design(u,v,kind):
    if kind=="const": return np.ones_like(u)[:,None]
    if kind=="x": return np.c_[np.ones_like(u),u]
    if kind=="lin": return np.c_[np.ones_like(u),u,v]
    return np.c_[np.ones_like(u),u,v,u*u,u*v,v*v]
def evalk(mod,x0,y0):
    u=(np.atleast_1d(np.asarray(x0,float))-2044)/2044; v=(np.atleast_1d(np.asarray(y0,float))-2044)/2044
    return (design(u,v,mod["kind"])@np.array(mod["coef"]))[0]
FM=json.load(open("work/muse_grism/spec/hiermodel.json"))  # wave-1 PFAC surfaces, read-only
def profile(d,x0,y0,a,b):
    H,Wd=d.shape; xi=int(round(x0)); ys=np.arange(max(int(round(y0))-650,4),min(int(round(y0))+750,H-4)); xs=np.arange(xi-65,xi+66)
    if xs[0]<4 or xs[-1]>Wd-5 or len(ys)<300: return None,None
    s=d[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].astype(np.float64); dx=xs-x0; t=ys-y0
    s=s-np.nanmedian(np.where(np.abs(dx-a)[None,:]>25,s,np.nan),axis=1)[:,None]
    xc=a+b*t; one=np.array([np.nansum(s[i][np.abs(dx-xc[i])<=4.5]) for i in range(len(t))])
    return one,t
def fit_star(one,t,mag146,sca,ksurf,dk,tr_grid,alphas):
    y=median_filter(np.nan_to_num(one),5); ok=np.isfinite(one); yo=y[ok][::3]; to=t[ok][::3]
    if len(yo)<50: return None
    lg=np.arange(700.,2000.1,1.0); w,ae=L.aeff(sca,"GRISM"); R0=L.PHOT*L.fnu_njy(dict(m_f146=mag146),lg)*np.interp(lg,w,ae,left=0,right=0)/lg
    k=ksurf+dk; best=(np.inf,np.nan,np.nan,np.nan)
    for alpha in alphas:
        R=R0*(lg/1468.)**alpha
        for tr in tr_grid:
            lam=1000.+k*(to-tr); m=np.nan_to_num(np.interp(lam,lg,R,left=0,right=0)*k); den=(m*m).sum()
            if den<=0: continue
            K=(m*yo).sum()/den; c=((yo-K*m)**2).sum()
            if c<best[0]: best=(c,tr,K,alpha)
    c,tr,K,alpha=best
    return dict(t_ref=float(tr),K=float(K),alpha=float(alpha),wrms=float(np.sqrt(c/len(yo))/max(np.percentile(y[ok],90),1e-9)))
def run(exp):
    det=int(exp.split("_wfi")[1][:2]); mod=FM["GRISM_1088_%02d"%det]
    G=pd.read_csv("work/muse_grism_lmc/spec/geom/%s.csv"%exp)
    pool=G[(G.scat<0.7)&(G.m_f158<20.5)].copy()
    d,meta=L.load_frame(exp); d=d-L.background(d)
    rows=[]
    for r in pool.itertuples():
        one,t=profile(d,r.x0,r.y0,r.a,r.b)
        if one is None: continue
        ksurf=float(evalk(mod["k"],r.x0,r.y0))
        rows.append(dict(ra=r.ra,dec=r.dec,x0=r.x0,y0=r.y0,m_f158=r.m_f158,a=r.a,b=r.b,scat=r.scat,sig=r.sig,isolated=r.isolated,ksurf=ksurf,one=one,t=t,mag146=r.m_f146 if hasattr(r,"m_f146") else r.m_f158))
    print(exp,"pool stars with profiles:",len(rows),flush=True)
    # dk scan by median wrms
    best=None
    for dk in np.arange(-0.08,0.0801,0.02):
        ws=[]
        for s in rows:
            f=fit_star(s["one"],s["t"],s["mag146"],det,s["ksurf"],dk,np.arange(-620,-259,4.0),np.arange(-2.5,1.51,0.5))
            if f: ws.append(f["wrms"])
        med=np.median(ws) if ws else np.inf
        print(" dk %+.2f median wrms %.3f (n %d)"%(dk,med,len(ws)),flush=True)
        if best is None or med<best[1]: best=(dk,med)
    dk0=best[0]
    for dk in np.arange(dk0-0.015,dk0+0.0151,0.005):
        ws=[]
        for s in rows:
            f=fit_star(s["one"],s["t"],s["mag146"],det,s["ksurf"],dk,np.arange(-620,-259,4.0),np.arange(-2.5,1.51,0.5))
            if f: ws.append(f["wrms"])
        med=np.median(ws) if ws else np.inf
        if med<best[1]: best=(dk,med)
    dk=best[0]; print(exp,"best dk %.3f median wrms %.3f"%(dk,best[1]),flush=True)
    out=[]
    for s in rows:
        f=fit_star(s["one"],s["t"],s["mag146"],det,s["ksurf"],dk,np.arange(-620,-259,2.0),np.arange(-2.5,1.51,0.25))
        if not f: continue
        f2=fit_star(s["one"],s["t"],s["mag146"],det,s["ksurf"],dk,np.arange(f["t_ref"]-3,f["t_ref"]+3.01,0.5),np.arange(f["alpha"]-0.25,f["alpha"]+0.251,0.125))
        if f2 and f2["wrms"]<f["wrms"]: f=f2
        out.append(dict(exposure=exp,det=det,ra=s["ra"],dec=s["dec"],x0=s["x0"],y0=s["y0"],m_f158=s["m_f158"],a=s["a"],b=s["b"],scat=s["scat"],sig=s["sig"],isolated=s["isolated"],
                        a_surf=float(evalk(mod["a"],s["x0"],s["y0"])),t_surf=float(evalk(mod["t_ref"],s["x0"],s["y0"])),k_surf=s["ksurf"],dk=float(dk),**f))
    R=pd.DataFrame(out); R.to_csv("work/muse_grism_lmc/spec/refit/%s.csv"%exp,index=False)
    tight=R[(R.wrms<0.20)&(R.scat<0.5)]
    for nm,col,surf in [("a","a","a_surf"),("t_ref","t_ref","t_surf")]:
        res=tight[col]-tight[surf]; print(" %s tight n=%d resid med %.2f MAD %.2f"%(nm,len(tight),res.median(),1.4826*(res-res.median()).abs().median()),flush=True)
    print(exp,"done tight",len(tight),flush=True)
if __name__=="__main__":
    import os as _o; _o.makedirs("work/muse_grism_lmc/spec/refit",exist_ok=True)
    for exp in sys.argv[1:]: run(exp)
