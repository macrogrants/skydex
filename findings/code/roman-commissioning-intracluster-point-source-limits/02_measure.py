import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
from scipy.spatial import cKDTree
warnings.simplefilter("ignore"); def xy(ra,dec,ra0,dec0):
    return (np.asarray(ra,float)-ra0)*np.cos(np.radians(dec0))*3600,(np.asarray(dec,float)-dec0)*3600
def excl_radius(m): return np.where(m<20,10.0,np.where(m<22,6.0,np.where(m<24,4.0,2.5)))
def inside_zone(px,py,mx,my,mr,ox,oy,orad,R):
    ok=np.hypot(px,py)<=R
    for cx,cy,rr in [(mx,my,mr),(ox,oy,orad)]:
        if len(cx)==0: continue
        bad=np.zeros(len(px),bool)
        for s in range(0,len(px),4000):
            dx=px[s:s+4000,None]-np.asarray(cx)[None,:]; dy=py[s:s+4000,None]-np.asarray(cy)[None,:]
            bad[s:s+4000]=np.any(dx*dx+dy*dy < np.asarray(rr)[None,:]**2,axis=1)
        ok &= ~bad
    return ok
def estimator(Nr,Ar,ctrl):
    if Ar<=0 or len(ctrl)==0 or Nr is None: return dict(E=np.nan,sig=np.nan,b=np.nan,nctrl=0)
    Ns=np.array([c[0] for c in ctrl],float); As=np.array([c[1] for c in ctrl],float)
    d=Ns/As; b=float(np.mean(d)); nc=len(ctrl)
    varb=max((np.var(d,ddof=1)/nc if nc>1 else 0.0), float(np.sum(Ns/As**2)/nc**2))
    E=Nr-b*Ar; sig=float(np.sqrt(max(Nr,1.0)+Ar**2*varb))
    return dict(E=float(E),sig=sig,b=b,nctrl=nc)
cf=pd.read_csv("work/muse_intrastars/results/clusters_frozen.csv")
def rout_of(cid): return 600.0 if cid=="Abell3128" else 180.0
progdata={}
for prog in [1049,1061,1062,1084]:
    if prog==1061: cat=pd.read_parquet("work/muse_intrastars/results/sources_1061_f158.parquet")
    else: cat=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=["ra","dec","m158","sn158","pf158","r50158","fwhm158","ext158"])
    s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","m158","C1"])
    progdata[prog]=(cat,s2); print("prog",prog,len(cat),len(s2),flush=True)
# A2 scale diagnostic: bright-star median fwhm per program catalogue
scale_diag={}
for prog,(cat,s2) in progdata.items():
    if "ext158" in cat:
        sel=(cat.m158.values>=19)&(cat.m158.values<21)&(cat.ext158.values<0.5)
    else:
        sel=(cat.m158.values>=19)&(cat.m158.values<21)&(cat.r50158.values<0.15)
    med=float(np.nanmedian(cat.fwhm158.values[sel])) if sel.sum()>20 else np.nan
    scale_diag[prog]=med
    print("SCALE prog",prog,"bright median fwhm",med,"n",int(sel.sum()),"eligible",bool(med<=0.25),flush=True)
bins={"primary":(20.0,24.5),"b2022":(20.0,22.0),"b22245":(22.0,24.5),"b245265":(24.5,26.5)}
def binmask(mag,k):
    lo,hi=bins[k]; return (mag>=lo)&(mag<=hi) if k=="primary" else (mag>=lo)&(mag<hi)
summary=[]; ctrlrows=[]; secrows=[]; zonerows=[]
rng=np.random.default_rng(20261213)
for _,cl in cf.iterrows():
    cid=str(cl.cluster_id); prog=int(cl.prog); ra0=float(cl.ra_used); dec0=float(cl.dec_used); C1c=float(cl.C1c)
    R=rout_of(cid); Doff=1200.0 if cid=="Abell3128" else 300.0; subrad=2600.0 if cid=="Abell3128" else 1200.0
    cat0,s20=progdata[prog]
    cx,cy=xy(cat0.ra.values,cat0.dec.values,ra0,dec0); near=np.hypot(cx,cy)<=subrad
    cat=cat0[near].reset_index(drop=True); cx,cy=cx[near],cy[near]
    sx,sy=xy(s20.ra.values,s20.dec.values,ra0,dec0); sn=np.hypot(sx,sy)<=subrad
    s2=s20[sn].reset_index(drop=True); sx,sy=sx[sn],sy[sn]
    mag=cat.m158.values
    q=(cat.sn158.values>=5)&(cat.pf158.values==0)&(mag>=17)&(mag<=27.5)&np.isfinite(mag)
    qtree=cKDTree(np.column_stack([cx[q],cy[q]]))
    pt=q&np.isfinite(cat.r50158.values)&np.isfinite(cat.fwhm158.values)&(cat.r50158.values<0.15)&(cat.fwhm158.values<0.22)
    pt_idx=np.where(pt)[0]; pt_x=cx[pt_idx]; pt_y=cy[pt_idx]; pt_mag=mag[pt_idx]
    def members_in(zx,zy):
        sel=(np.abs(s2.C1.values-C1c)<=0.20)&(np.hypot(sx-zx,sy-zy)<=R)
        return sx[sel],sy[sel],excl_radius(s2.m158.values[sel])
    ox=[];oy=[];orra=[]
    for _,o in cf.iterrows():
        if str(o.cluster_id)==cid: continue
        X,Y=xy(float(o.ra_used),float(o.dec_used),ra0,dec0); ox.append(X);oy.append(Y);orra.append(rout_of(str(o.cluster_id)))
    ox=np.array(ox);oy=np.array(oy);orra=np.array(orra)
    g=np.arange(-R+2.5,R,5.0); gx0,gy0=np.meshgrid(g,g); gx0=gx0.ravel(); gy0=gy0.ravel()
    gd=np.hypot(gx0,gy0)<=R; gx0,gy0=gx0[gd],gy0[gd]
    def eval_zone(zx,zy,mx,my,mr):
        # grid (once)
        inz_oo=inside_zone(gx0,gy0,np.empty(0),np.empty(0),np.empty(0),ox-zx,oy-zy,orra,R)
        inz=inside_zone(gx0,gy0,mx-zx,my-zy,mr,ox-zx,oy-zy,orra,R)
        cov=np.zeros(len(gx0),bool)
        dd,_=qtree.query(np.column_stack([gx0[inz_oo]+zx,gy0[inz_oo]+zy]),k=1); cov[inz_oo]=dd<=30.0
        A=float(np.sum(inz&cov)*25.0); covfrac=float(np.sum(cov)/max(1,np.sum(inz_oo)))
        sin=inside_zone(pt_x-zx,pt_y-zy,mx-zx,my-zy,mr,ox-zx,oy-zy,orra,R)
        out={}
        for bn in bins: out[bn]=(int(np.sum(sin&binmask(pt_mag,bn))),A,covfrac)
        return out,sin
    mx,my,mr=members_in(0.0,0.0)
    real,sin_real=eval_zone(0.0,0.0,mx,my,mr)
    Np,Ap,covp=real["primary"]; measured=bool(covp>=0.80)
    allctrl={}; ctrl_primary=[]; ctrl_rot=[]; ctrl_off=[]
    for ang in [45,90,135,180,225,270,315]:
        a=np.radians(ang); ca,sa=np.cos(a),np.sin(a)
        e,_=eval_zone(0.0,0.0,mx*ca-my*sa,mx*sa+my*ca,mr); allctrl[f"rot{ang}"]=e
        if e["primary"][2]>=0.80:
            ctrl_rot.append((e["primary"][0],e["primary"][1])); ctrl_primary.append((e["primary"][0],e["primary"][1]))
            ctrlrows.append(dict(cluster_id=cid,prog=prog,kind="rot",label=f"rot{ang}",N_primary=e["primary"][0],A_primary=e["primary"][1],cov=e["primary"][2]))
    off_valid=0
    for lab,zx,zy in [("E",Doff,0),("W",-Doff,0),("N",0,Doff),("S",0,-Doff),("NE",Doff,Doff),("NW",-Doff,Doff),("SE",Doff,-Doff),("SW",-Doff,-Doff)]:
        if off_valid>=2 and lab in ("NE","NW","SE","SW"): break
        okc=True
        for _,o in cf.iterrows():
            X,Y=xy(float(o.ra_used),float(o.dec_used),ra0,dec0)
            if np.hypot(zx-X,zy-Y)<=R+60: okc=False; break
        if not okc:
            ctrlrows.append(dict(cluster_id=cid,prog=prog,kind="off_rejected_centre",label=lab,N_primary=np.nan,A_primary=np.nan,cov=np.nan)); continue
        omx,omy,omr=members_in(zx,zy); e,_=eval_zone(zx,zy,omx,omy,omr); allctrl[lab]=e
        kind="off" if e["primary"][2]>=0.80 else "off_invalidcov"
        ctrlrows.append(dict(cluster_id=cid,prog=prog,kind=kind,label=lab,N_primary=e["primary"][0],A_primary=e["primary"][1],cov=e["primary"][2]))
        if kind=="off": off_valid+=1; ctrl_off.append((e["primary"][0],e["primary"][1])); ctrl_primary.append((e["primary"][0],e["primary"][1]))
    est=estimator(Np,Ap,ctrl_primary) if measured else dict(E=np.nan,sig=np.nan,b=np.nan,nctrl=0)
    estr=estimator(Np,Ap,ctrl_rot) if measured else dict(E=np.nan,sig=np.nan,b=np.nan,nctrl=0)
    esto=estimator(Np,Ap,ctrl_off) if measured else dict(E=np.nan,sig=np.nan,b=np.nan,nctrl=0)
    for bn in bins:
        ctrlb=[(allctrl[k][bn][0],allctrl[k][bn][1]) for k in allctrl if allctrl[k][bn][2]>=0.80]
        eb=estimator(real[bn][0],real[bn][1],ctrlb) if measured else dict(E=np.nan,sig=np.nan,b=np.nan,nctrl=0)
        A=real[bn][1]
        secrows.append(dict(cluster_id=cid,prog=prog,bin=bn,N=real[bn][0],A=A,cov=real[bn][2],E=eb["E"],sig=eb["sig"],b=eb["b"],nctrl=eb["nctrl"],
            dens_excess_arcmin2=eb["E"]/A*3600 if measured and A>0 and np.isfinite(eb["E"]) else np.nan,
            sig_density_arcmin2=eb["sig"]/A*3600 if measured and A>0 and np.isfinite(eb["sig"]) else np.nan,
            UL95_density_arcmin2=(max(eb["E"],0)+1.64*eb["sig"])/A*3600 if measured and A>0 and np.isfinite(eb["E"]) else np.nan))
    # zone sources primary
    selpos=np.where(sin_real&binmask(pt_mag,"primary"))[0]
    if len(mx)>0:
        mtree=cKDTree(np.column_stack([mx,my])); dm,_=mtree.query(np.column_stack([pt_x[selpos],pt_y[selpos]]),k=1)
    else: dm=np.full(len(selpos),np.nan)
    for k,pos in enumerate(selpos):
        j=pt_idx[pos]
        zonerows.append(dict(cluster_id=cid,prog=prog,ra=float(cat.ra.values[j]),dec=float(cat.dec.values[j]),m158=float(mag[j]),
            sep_centre_arcsec=float(np.hypot(pt_x[pos],pt_y[pos])),sep_nearest_member_arcsec=float(dm[k]),
            x_arcsec=float(pt_x[pos]),y_arcsec=float(pt_y[pos])))
    # planted
    rec=np.nan; ninj=0
    if measured and np.isfinite(est["b"]) and Ap>0:
        ninj=int(max(10,round(0.5*est["b"]*Ap))); placed=0; tries=0
        while placed<ninj and tries<ninj*60:
            tries+=1; th=rng.uniform(0,2*np.pi); rr=R*np.sqrt(rng.uniform()); X=rr*np.cos(th); Y=rr*np.sin(th)
            dd,_=qtree.query([X,Y],k=1)
            if dd>30: continue
            if not inside_zone(np.array([X]),np.array([Y]),mx,my,mr,ox,oy,orra,R)[0]: continue
            placed+=1
        if placed>0: rec=(estimator(Np+placed,Ap,ctrl_primary)["E"]-est["E"])/placed
    summary.append(dict(cluster_id=cid,prog=prog,name=cl.get("name",""),z=cl.get("z",np.nan),R_out=R,n_members=int(len(mx)),
        measured=measured,headline_eligible=bool(scale_diag[prog]<=0.25),scale_med_fwhm=scale_diag[prog],cov=covp,N_real=Np,A_arcsec2=Ap,A_arcmin2=Ap/3600,n_rot=len(ctrl_rot),n_off=len(ctrl_off),offset_poor=bool(len(ctrl_off)<2),
        b_all=est["b"],E=est["E"],sig=est["sig"],sig_E_over_A=est["sig"]/Ap*3600 if Ap>0 and np.isfinite(est["sig"]) else np.nan,
        dens_excess_arcmin2=est["E"]/Ap*3600 if Ap>0 and np.isfinite(est["E"]) else np.nan,
        E_rot=estr["E"],sig_rot=estr["sig"],E_off=esto["E"],sig_off=esto["sig"],b_rot=estr["b"],b_off=esto["b"],
        UL95_density_arcmin2=(max(est["E"],0)+1.64*est["sig"])/Ap*3600 if measured and np.isfinite(est["E"]) else np.nan,
        planted_ninj=int(ninj),planted_recovery=rec))
    print(cid,"meas",measured,"N",Np,"Amin2",round(Ap/3600,2),"E",est["E"],"sig",est["sig"],"mem",len(mx),flush=True)
S=pd.DataFrame(summary); S.to_csv("work/muse_intrastars/results/cluster_summary.csv",index=False)
pd.DataFrame(ctrlrows).to_csv("work/muse_intrastars/results/controls.csv",index=False)
pd.DataFrame(secrows).to_csv("work/muse_intrastars/results/secondary_bins.csv",index=False)
pd.DataFrame(zonerows).to_csv("work/muse_intrastars/results/zone_sources.csv",index=False)
M=S[(S.measured==True)&(S.headline_eligible==True)]; rows=[]
for lab,ce,cs in [("all","E","sig"),("rot","E_rot","sig_rot"),("off","E_off","sig_off")]:
    E=float(M[ce].sum()) if len(M) else np.nan; sig=float(np.sqrt(np.nansum(M[cs].values**2))) if len(M) else np.nan; At=float(M.A_arcsec2.sum())
    rows.append(dict(control=lab,E=E,sig=sig,dens=E/At*3600 if At>0 else np.nan,sig_dens=sig/At*3600 if At>0 else np.nan,
        UL95=(max(E,0)+1.64*sig)/At*3600 if At>0 and np.isfinite(E) else np.nan,nsig=float(E/sig) if sig and np.isfinite(sig) else np.nan))
Mall=S[S.measured==True]
for lab,ce,cs in [("all_allprog","E","sig"),("rot_allprog","E_rot","sig_rot"),("off_allprog","E_off","sig_off")]:
    E=float(Mall[ce].sum()) if len(Mall) else np.nan; sig=float(np.sqrt(np.nansum(Mall[cs].values**2))) if len(Mall) else np.nan; At=float(Mall.A_arcsec2.sum())
    rows.append(dict(control=lab,E=E,sig=sig,dens=E/At*3600 if At>0 else np.nan,sig_dens=sig/At*3600 if At>0 else np.nan,
        UL95=(max(E,0)+1.64*sig)/At*3600 if At>0 and np.isfinite(E) else np.nan,nsig=float(E/sig) if sig and np.isfinite(sig) else np.nan))
rows.append(dict(control="totals",E=np.nan,sig=np.nan,dens=float(M.A_arcsec2.sum()/3600),sig_dens=np.nan,UL95=np.nan,nsig=float(len(M))))
pd.DataFrame(rows).to_csv("work/muse_intrastars/results/pooled.csv",index=False)
print(pd.DataFrame(rows).to_string(),flush=True)
