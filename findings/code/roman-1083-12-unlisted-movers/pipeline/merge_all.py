#!/usr/bin/env python3
"""Phase 2: merge all 18 detectors, per-chip null-calibrated confidence, cross-detector merging, known/Pinho cross-match.
Inputs: products/tracklets_wfiNN.csv, tracklet_detections_wfiNN.csv, tracklets_wfiNN_scr{1,2,3}.csv, sbident_field_{start,mid,end}.csv,
        products/horizons_uncertain3.csv (optional), ref/pinho_hf/*.parquet, L4 metadata for detector footprints.
Confidence per chip: THR_chip = max(NCONF_MIN, 1 + max n_det of any null (scrambled) tracklet on that chip, over 3 scrambles).
 A merged object is 'confident' if its n_det >= THR of its main chip and it is not within HOT_R arcsec of any null tracklet
 (unless n_det >= 2*THR). Merge rule: B joins A if A's fit predicts B's detections within MERGE_TOL (median) and the joint
 quadratic fit rms < MERGE_RMS."""
import glob, json, re, numpy as np, pandas as pd, pyarrow.parquet as pq
P='/workspace/roman-s3/products'; NCONF_MIN=15; HOT_R=20.; MERGE_TOL=1.5; MERGE_RMS=0.2
dets=[f'wfi{i:02d}' for i in range(1,19)]
T=[];D=[];thr={};nulls=[]
for d in dets:
    try: t=pd.read_csv(f'{P}/tracklets_{d}.csv'); dd=pd.read_csv(f'{P}/tracklet_detections_{d}.csv')
    except (FileNotFoundError,pd.errors.EmptyDataError): print('missing',d); continue
    T.append(t); dd['det']=d; D.append(dd)
    mx=0; nn=0
    for s in (1,2,3):
        try: n=pd.read_csv(f'{P}/tracklets_{d}_scr{s}.csv')
        except (FileNotFoundError,pd.errors.EmptyDataError): continue
        nn+=len(n); mx=max(mx,n.n_det.max() if len(n) else 0); n['det']=d; nulls.append(n)
    thr[d]=dict(thr=max(NCONF_MIN,int(mx)+1),null_tracks_3runs=nn,null_max_ndet=int(mx),real_tracklets=len(t))
T=pd.concat(T,ignore_index=True); D=pd.concat(D,ignore_index=True); N=pd.concat(nulls,ignore_index=True) if nulls else pd.DataFrame()
json.dump(thr,open(f'{P}/null_thresholds.json','w'),indent=1)
mjd0=D.mjd_utc_mid.min(); ra0,dec0=np.deg2rad(303.12),np.deg2rad(-19.93)
def tp(ra,de):
    ra,de=np.deg2rad(ra),np.deg2rad(de); c=np.sin(dec0)*np.sin(de)+np.cos(dec0)*np.cos(de)*np.cos(ra-ra0)
    return np.rad2deg(np.cos(de)*np.sin(ra-ra0)/c)*3600, np.rad2deg((np.cos(dec0)*np.sin(de)-np.sin(dec0)*np.cos(de)*np.cos(ra-ra0))/c)*3600
def rd(x,y):
    x=np.deg2rad(np.asarray(x,float)/3600); y=np.deg2rad(np.asarray(y,float)/3600); rho=np.hypot(x,y); c=np.arctan(rho)
    dec=np.arcsin(np.cos(c)*np.sin(dec0)+np.where(rho>0,y*np.sin(c)*np.cos(dec0)/np.where(rho>0,rho,1),0))
    ra=ra0+np.arctan2(x*np.sin(c),rho*np.cos(dec0)*np.cos(c)-y*np.sin(dec0)*np.sin(c)); return np.rad2deg(ra)%360,np.rad2deg(dec)
D['xi'],D['eta']=tp(D.ra_psf.values,D.dec_psf.values); D['t']=(D.mjd_utc_mid-mjd0)*24
def pfit(d):
    t=d.t.values; deg=2 if (t.max()-t.min())>3 and len(t)>=8 else 1; tr=t.mean()
    return dict(tr=tr,cx=np.polyfit(t-tr,d.xi.values,deg),cy=np.polyfit(t-tr,d.eta.values,deg),deg=deg)
def pev(F,t): return np.polyval(F['cx'],np.asarray(t)-F['tr']),np.polyval(F['cy'],np.asarray(t)-F['tr'])
groups={tid:g for tid,g in D.groupby('track_id')}
# --- merge loop (fragments within a chip and across chips) ---
def summary(g):
    F=pfit(g); tm=g.t.mean(); vx=np.polyval(np.polyder(F['cx']),tm-F['tr']); vy=np.polyval(np.polyder(F['cy']),tm-F['tr'])
    return F,np.array([vx,vy])
ids=list(groups); S={k:summary(groups[k]) for k in ids}
mid=np.array([groups[k].t.mean() for k in ids]); V=np.array([S[k][1] for k in ids])
XYm=np.array([pev(S[k][0],groups[k].t.mean()) for k in ids])
# candidate pairs (vectorised): similar velocity and A's linear extrapolation reaches B's mid position within 5"
dv=np.hypot(V[:,None,0]-V[None,:,0],V[:,None,1]-V[None,:,1]); sp=np.hypot(V[:,0],V[:,1])
ex=XYm[:,None,0]+V[:,None,0]*(mid[None,:]-mid[:,None])-XYm[None,:,0]; ey=XYm[:,None,1]+V[:,None,1]*(mid[None,:]-mid[:,None])-XYm[None,:,1]
cand=np.argwhere((dv<np.maximum(1.0,0.15*sp[:,None]))&(np.hypot(ex,ey)<5+0.08*np.abs(mid[None,:]-mid[:,None])*sp[:,None])&(np.arange(len(ids))[:,None]<np.arange(len(ids))[None,:]))
print('candidate merge pairs',len(cand))
parent={k:k for k in ids}
def root(k):
    while parent[k]!=k: k=parent[k]
    return k
it=0
for i,j in sorted(cand.tolist(),key=lambda p:-(len(groups[ids[p[0]]])+len(groups[ids[p[1]]]))):
    ra_,rb_=root(ids[i]),root(ids[j])
    if ra_==rb_: continue
    A_,B_=(ra_,rb_) if len(groups[ra_])>=len(groups[rb_]) else (rb_,ra_)
    Fa=pfit(groups[A_]); db=groups[B_]; px,py=pev(Fa,db.t.values)
    gap=max(0.0,max(groups[A_].t.min(),db.t.min())-min(groups[A_].t.max(),db.t.max()))
    spa=np.hypot(*S[A_][1]) if A_ in S else 0.0
    if np.median(np.hypot(db.xi-px,db.eta-py))>MERGE_TOL+0.03*spa*gap: continue   # phase-2b: tolerance grows with speed x gap (fast movers across filter gaps)
    m=pd.concat([groups[A_],db]); Fm=pfit(m); x,y=pev(Fm,m.t.values)
    m=m.assign(_r=np.hypot(m.xi-x,m.eta-y)).sort_values('_r').drop_duplicates(['file']).drop(columns='_r')
    Fm=pfit(m); x,y=pev(Fm,m.t.values); rms=np.sqrt(np.mean((m.xi-x)**2+(m.eta-y)**2))
    if rms<MERGE_RMS:
        groups[A_]=m.sort_values('t'); del groups[B_]; parent[B_]=A_; it+=1
print('merge iterations',it,'objects',len(groups))
# --- known objects: sb_ident at 3 epochs -> quadratic interpolation in time ---
def hms(s,sc=15):
    s=str(s); sg=-1 if s.strip().startswith('-') else 1
    p=[abs(float(v)) for v in s.replace("'",' ').replace('"',' ').replace(':',' ').split()]; return sg*(p[0]+p[1]/60+p[2]/3600)*sc
K={}
for tag,tut in (('start','2026-09-30 16:25'),('mid','2026-09-30 23:15'),('end','2026-10-01 06:05')):
    k=pd.read_csv(f'{P}/sbident_field_{tag}.csv'); mj=json.load(open(f'{P}/sbident_field_{tag}.json'))['result']['observer']['obs_date']
    tk=float(mj.split('(')[1].split()[0])-2400000.5
    for _,r in k.iterrows():
        K.setdefault(r['Object name'],[]).append((tk,hms(r.iloc[1]),hms(r.iloc[2],1),float(r.iloc[6]) if str(r.iloc[6]) not in ('nan','') else np.nan,float(r.iloc[7]),float(r.iloc[8])))
KTOL={}
try:
    U=pd.read_csv(f'{P}/horizons_uncertain3.csv')
    for nm,gg in U.groupby('name'): K[nm+' [uncertain]']=[(r.mjd_utc,r.ra,r.dec,r.vmag,np.nan,np.nan) for _,r in gg.iterrows()]; KTOL[nm+' [uncertain]']=max(3.0,1.2*float(gg.ra_3sig_as.max()))
except FileNotFoundError: pass
def kpos(lst,mjd):
    lst=sorted(lst); tk=np.array([l[0] for l in lst]); kr=np.array([l[1] for l in lst]); kd=np.array([l[2] for l in lst])
    if len(lst)>=3: cr=np.polyfit(tk-tk.mean(),kr,2); cd=np.polyfit(tk-tk.mean(),kd,2)
    elif len(lst)==2: cr=np.polyfit(tk-tk.mean(),kr,1); cd=np.polyfit(tk-tk.mean(),kd,1)
    else:
        l=lst[0]; return l[1]+l[4]*(mjd-l[0])*24/3600/np.cos(np.deg2rad(l[2])), l[2]+l[5]*(mjd-l[0])*24/3600
    return np.polyval(cr,mjd-tk.mean()),np.polyval(cd,mjd-tk.mean())
Kp={n:tp(*kpos(l,mjd0+np.linspace(0,14,57)/24)) for n,l in K.items()}
tgrid=np.linspace(0,14,57)
# --- Pinho ---
C=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/data.parquet'); Ep=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/epoch_detections.parquet')
Ep['xi'],Ep['eta']=tp(Ep.ra_cal.values,Ep.dec_cal.values); Ep['t']=(Ep.mjd_mid-mjd0)*24
PE={k:g for k,g in Ep.groupby('roman_obj_id')}
Nxy=np.c_[tp(N.ra_ref.values,N.dec_ref.values)] if len(N) else np.zeros((2,0))
rows=[];out=[]
for n,(tid,g) in enumerate(sorted(groups.items(),key=lambda kv:(kv[1].t.min(),kv[1].xi.mean()))):
    g=g.sort_values('t'); F=pfit(g); x,y=pev(F,g.t.values); res=np.hypot(g.xi-x,g.eta-y)
    t0,t1=g.t.min(),g.t.max(); tm=(t0+t1)/2; xm,ym=pev(F,tm)
    vx=np.polyval(np.polyder(F['cx']),tm-F['tr']); vy=np.polyval(np.polyder(F['cy']),tm-F['tr']); sp=np.hypot(vx,vy)
    ram,decm=rd(xm,ym); dl=sorted(g.det.unique()); main=g.det.value_counts().index[0]
    # known
    best=('',1e9,0)
    for kn,(kx,ky) in Kp.items():
        qx=np.interp(g.t.values,tgrid,kx); qy=np.interp(g.t.values,tgrid,ky); s=np.median(np.hypot(qx-g.xi,qy-g.eta))
        tol=KTOL.get(kn,3.0)
        if tol>3:  # uncertain orbit: also require rate agreement (1"/hr) since the position window is wide
            kv=np.array([np.gradient(kx,tgrid).mean(),np.gradient(ky,tgrid).mean()])
            if np.hypot(*(kv-np.array([vx,vy])))>1.0: continue
        if s<tol and (best[0]=='' or s/tol<best[1]/best[2]): best=(kn,s,tol)
    best=(best[0],best[1]) if best[0] else ('',1e9)
    pb=('',1e9)
    for pid,e in PE.items():
        if abs(e.t.mean()-tm)>14: continue
        qx,qy=pev(F,e.t.values); s=np.median(np.hypot(qx-e.xi,qy-e.eta))
        if s<pb[1]: pb=(pid,s)
    hot=np.min(np.hypot(Nxy[0]-xm,Nxy[1]-ym)) if Nxy.shape[1] else 1e9
    th=thr[main]['thr']
    conf='confident' if len(g)>=th and (hot>HOT_R or len(g)>=2*th) else 'low'
    oid=f'OL-{n+1:04d}'; fl=g['filter'].value_counts().to_dict(); pa=np.rad2deg(np.arctan2(vx,vy))%360
    rows.append(dict(obj_id=oid,n_det=len(g),n_f146=fl.get('F146',0),n_f106=fl.get('F106',0),n_f158=fl.get('F158',0),n_fragments=g.track_id.nunique(),
        detectors=','.join(dl),main_det=main,span_h=t1-t0,mjd_utc_ref=mjd0+tm/24,ra_ref=ram,dec_ref=decm,
        rate_ra_cosdec_ashr=vx,rate_dec_ashr=vy,speed_ashr=sp,pa_deg=pa,fit_deg=F['deg'],rms_mas=1000*np.sqrt(np.mean(res**2)),
        med_kron_abmag=np.nanmedian(g.kron_abmag),chip_thr=th,nearest_null_as=round(float(hot),1),confidence=conf,
        known_match=best[0],known_sep_as=round(best[1],2),pinho_match=pb[0] if pb[1]<1 else '',pinho_sep_as=round(pb[1],3)))
    gg=g.copy(); gg['obj_id']=oid; gg['resid_mas']=res.values*1000; out.append(gg)
O=pd.DataFrame(rows); O.to_csv(f'{P}/objects_all.csv',index=False); pd.concat(out).drop(columns=['xi','eta']).to_csv(f'{P}/object_detections_all.csv',index=False)
# knowns on the footprint that we did not match
foot={}
for d in dets:
    f=sorted(glob.glob(f'/var/tmp/roman-s3-big/data/L4/r0108301001001001001_0001_{d}_*_cat.parquet'))[0]
    s=pq.read_schema(f).metadata[b'roman.meta.wcsinfo.s_region'].decode(); v=[float(z) for z in s.split()[2:]]
    foot[d]=np.column_stack(tp(np.array(v[0::2]),np.array(v[1::2])))
from matplotlib.path import Path
miss=[]
for kn,(kx,ky) in Kp.items():
    on=[d for d,pg in foot.items() if Path(pg).contains_points(np.c_[kx,ky]).sum()>=8]
    if on and kn not in set(O.known_match): miss.append(dict(name=kn,dets=','.join(on),vmag=np.nanmedian([l[3] for l in K[kn]]),hours_on_chip=max(Path(foot[d]).contains_points(np.c_[kx,ky]).sum() for d in on)*0.25))
pd.DataFrame(miss).to_csv(f'{P}/known_on_footprint_unmatched.csv',index=False)
kn_on=sum(1 for kn,(kx,ky) in Kp.items() if any(Path(pg).contains_points(np.c_[kx,ky]).sum()>=8 for pg in foot.values()))
print('known on footprint (>=2h on a chip):',kn_on,'matched:',(O.known_match!='').sum(),'unmatched on footprint:',len(miss))
print(O.confidence.value_counts().to_dict()); print('pinho matched (any conf):',(O.pinho_match!='').sum(),' confident:',((O.pinho_match!='')&(O.confidence=='confident')).sum())
print(json.dumps(thr))
