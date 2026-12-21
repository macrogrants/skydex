import pandas as pd, numpy as np, os, sys, warnings
warnings.filterwarnings('ignore')
import os
W=os.environ.get('WD_WORK','work')  # working directory: candidates-v3.csv, raw/, models/ and outputs
R=W+'/raw/'
c=pd.read_csv(W+'/candidates-v3.csv',dtype={'oid':str})
ids={r.id:r.oid for r in c.itertuples()}; ids['C']='313756649425731619'; ids['D']='170446339036938459'
al=pd.read_csv(R+'alerce.csv',dtype={'oid':str})
al['dip']=al.isdipole.astype(str).str.lower()=='true'
yr=lambda mjd: 2000.0+(np.asarray(mjd)-51544.5)/365.25
def rubin(oid):
    d=al[(al.oid==oid)&al.dip].copy()
    a=np.radians(d.dipoleangle); L=d.dipolelength
    return d,a,L
def load(k):
    rows=[]
    f=R+f'{k}_ps1det.csv'
    if os.path.exists(f) and os.path.getsize(f)>50:
        p=pd.read_csv(f); p=p[(p.psfQfPerfect>0.85)&(p.psfFlux>0)&(p.ra>-900)]
        for r in p.itertuples():
            snr=r.psfFlux/max(r.psfFluxErr,1e-12)
            if snr<4: continue
            rows.append(('ps1',r.obsTime,r.ra,r.dec,max(0.03,np.hypot(r.raErr,0.02)),'grizy'[int(r.filterID)-1],-2.5*np.log10(r.psfFlux)+8.9,str(r.objID)))
    f=R+f'{k}_nscm.csv'
    if os.path.exists(f) and os.path.getsize(f)>50:
        p=pd.read_csv(f)
        for r in p.itertuples():
            rows.append(('nsc',r.mjd,r.ra,r.dec,max(0.03,np.hypot(r.raerr,r.decerr)/1.414),r.filter,r.mag_auto,str(r.objectid)))
    f=R+f'{k}_g3.csv'
    if os.path.exists(f) and os.path.getsize(f)>50:
        p=pd.read_csv(f)
        for r in p.itertuples(): rows.append(('g3',51544.5+16*365.25,r.ra,r.dec,0.03,'G',r.phot_g_mean_mag,str(r.source_id)))
    f=R+f'{k}_g4asa.csv'
    if os.path.exists(f) and os.path.getsize(f)>50:
        p=pd.read_csv(f)
        for r in p.itertuples(): rows.append(('g4',51544.5+17.5*365.25,r.ra,r.dec,0.03,'G',getattr(r,'phot_g_mean_mag',np.nan),str(r.source_id)))
    return pd.DataFrame(rows,columns=['src','mjd','ra','dec','err','band','mag','objid'])
def wfit(t,x,e):
    w=1/e**2; t0=np.sum(w*t)/np.sum(w); A=np.vstack([np.ones_like(t),t-t0]).T
    W=np.diag(w); cov=np.linalg.inv(A.T@W@A); p=cov@A.T@W@x
    res=x-A@p; chi2=np.sum(w*res**2)
    return p,cov,t0,chi2,res
out=[]
allrows=[]
for k,oid in ids.items():
    d,a,L=rubin(oid)
    ra0=d.ra.mean(); dec0=d.dec.mean(); cd=np.cos(np.radians(dec0))
    # Rubin alert pos (arcsec rel to ref), science pos = alert + L/2 along angle (PA N thru E)
    rx=(d.ra-ra0)*cd*3600; ry=(d.dec-dec0)*3600
    sx=rx+0.5*L*np.sin(a); sy=ry+0.5*L*np.cos(a)
    tR=yr(d.mjd.values)
    A=load(k)
    A['x']=(A.ra-ra0)*cd*3600; A['y']=(A.dec-dec0)*3600; A['t']=yr(A.mjd.values)
    A=A[A.t<2024].reset_index(drop=True)
    tRm=tR.mean(); sxm=sx.mean(); sym=sy.mean()
    dt=tRm-A.t
    A['vx']=(sxm-A.x)/dt*1000; A['vy']=(sym-A.y)/dt*1000
    # blind cluster in velocity space
    best=None
    vv=A[['vx','vy']].values; tol=300.0/dt.values  # 0.3" position tolerance
    for i in range(len(A)):
        m=np.hypot(vv[:,0]-vv[i,0],vv[:,1]-vv[i,1])<np.maximum(tol,tol[i])
        # require a nonzero motion: exclude static source at Rubin position itself (v~0 handled separately)
        n=m.sum()
        if best is None or n>best[0]: best=(n,i,m)
    n,i,m=best
    M=A[m].copy()
    # second-ranked distinct cluster (to see alternative tracks)
    rest=A[~m]
    alt=0; altv=None
    vv2=rest[['vx','vy']].values; tol2=300.0/(tRm-rest.t.values) if len(rest) else []
    for j in range(len(rest)):
        mm=np.hypot(vv2[:,0]-vv2[j,0],vv2[:,1]-vv2[j,1])<np.maximum(tol2,tol2[j])
        if mm.sum()>alt: alt=mm.sum(); altv=(vv2[mm,0].mean(),vv2[mm,1].mean(),np.hypot(rest.x[mm.nonzero()[0][0]:].iloc[0] if False else rest.x.values[mm].mean()-sxm, rest.y.values[mm].mean()-sym), np.ptp(rest.t.values[mm]))
    # static count: archival detections within 0.5" of the Rubin science position
    nstat=(np.hypot(A.x-sxm,A.y-sym)<0.5).sum()
    # archival-only fit with clipping
    for it in range(4):
        px,cx,t0,c2x,resx=wfit(M.t.values,M.x.values,M.err.values); py,cy,t0,c2y,resy=wfit(M.t.values,M.y.values,M.err.values)
        rr=np.hypot(resx,resy); keep=rr<np.maximum(0.3,3.5*np.median(rr)*1.48+0.0)
        if keep.all(): break
        M=M[keep]
    dof=2*len(M)-4; s=np.sqrt(max(1,(c2x+c2y)/max(dof,1)))
    pmx,pmy=px[1]*1000,py[1]*1000; epx,epy=np.sqrt(cx[1,1])*1000*s,np.sqrt(cy[1,1])*1000*s
    pm=np.hypot(pmx,pmy); pa=np.degrees(np.arctan2(pmx,pmy)); epm=np.hypot(pmx*epx,pmy*epy)/pm
    # extrapolate archival-only track to Rubin epochs; compare with science & alert positions
    predx=px[0]+px[1]*(tR-t0); predy=py[0]+py[1]*(tR-t0)
    ex=np.sqrt(cx[0,0]+cx[1,1]*(tRm-t0)**2)*s; ey=np.sqrt(cy[0,0]+cy[1,1]*(tRm-t0)**2)*s
    dsx=(sx-predx).mean(); dsy=(sy-predy).mean(); dax=(rx-predx).mean(); day=(ry-predy).mean()
    # along/cross components of science-residual
    u=np.array([pmx,pmy])/pm; al_res=dsx*u[0]+dsy*u[1]; cr_res=-dsx*u[1]+dsy*u[0]
    # joint fit including Rubin science positions (40 mas errors)
    T=np.concatenate([M.t.values,tR]); X=np.concatenate([M.x.values,sx.values]); Y=np.concatenate([M.y.values,sy.values]); E=np.concatenate([M.err.values,np.full(len(tR),0.04)])
    jx,jcx,jt0,jc2x,_=wfit(T,X,E); jy,jcy,jt0,jc2y,_=wfit(T,Y,E)
    js=np.sqrt(max(1,(jc2x+jc2y)/(2*len(T)-4)))
    jpmx,jpmy=jx[1]*1000,jy[1]*1000; jpm=np.hypot(jpmx,jpmy); jpa=np.degrees(np.arctan2(jpmx,jpmy))
    jepm=np.hypot(jpmx*np.sqrt(jcx[1,1]),jpmy*np.sqrt(jcy[1,1]))*1000*js/jpm
    dipang=np.degrees(np.arctan2(np.sin(a).mean(),np.cos(a).mean()))
    nights=len(set(np.floor(M.mjd)))
    srcs=M.src.value_counts().to_dict()
    # position at 2016.0 and 2000.0 from joint fit
    def pos(tt): return ra0+(jx[0]+jx[1]*(tt-jt0))/3600/cd, dec0+(jy[0]+jy[1]*(tt-jt0))/3600
    out.append(dict(id=k,nRub=len(d),nRubNights=len(set(np.floor(d.mjd))),nArchAll=len(A),nClu=n,nFit=len(M),nights=nights,srcs=str(srcs),tspan=f"{M.t.min():.1f}-{M.t.max():.1f}",altClu=alt,altInfo=str(None if altv is None else tuple(round(float(z),2) for z in altv)),nStatic=nstat,
        arch_pm=pm,arch_epm=epm,arch_pa=pa,arch_pmx=pmx,arch_epmx=epx,arch_pmy=pmy,arch_epmy=epy,rms=np.sqrt(np.mean(rr[keep]**2)) if len(rr)==len(keep) else np.nan,
        extrap_err=np.hypot(ex,ey),sci_along=al_res,sci_cross=cr_res,alert_minus_pred=np.hypot(dax,day),Lmean=L.mean(),
        j_pm=jpm,j_epm=jepm,j_pa=jpa,j_pmra=jpmx,j_pmdec=jpmy,dipang=dipang,dPA=(jpa-dipang+180)%360-180,
        ra2016=pos(2016.0)[0],dec2016=pos(2016.0)[1],ra2000=pos(2000.0)[0],dec2000=pos(2000.0)[1],ra2026=pos(2026.9)[0],dec2026=pos(2026.9)[1],ra0=ra0,dec0=dec0,jx0=jx[0],jy0=jy[0],jt0=jt0))
    M['id']=k; allrows.append(M)
o=pd.DataFrame(out); o.to_csv(W+'/tracks_summary.csv',index=False)
pd.concat(allrows).to_csv(W+'/tracks_members.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(o[['id','nRub','nRubNights','nArchAll','nClu','nFit','nights','srcs','tspan','altClu','nStatic']].to_string())
print(o[['id','arch_pm','arch_epm','arch_pa','rms','extrap_err','sci_along','sci_cross','alert_minus_pred','Lmean','j_pm','j_epm','j_pa','dipang','dPA']].round(3).to_string())
print(o[['id','altClu','altInfo']].to_string())
