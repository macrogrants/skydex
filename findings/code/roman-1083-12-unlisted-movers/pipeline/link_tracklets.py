#!/usr/bin/env python3
"""Blind moving-object linker on Roman WFI L4 detector catalogs (one detector at a time).
Method (all thresholds are CLI args, defaults logged in NOTES.md):
 1. load every pass-01 *_cat.parquet for the detector; time = exposure mid (start+end)/2, UTC->TDB later
 2. project ra_psf/dec_psf to a tangent plane (arcsec) about the detector centre
 3. static mask: a detection is 'static' if more than N_STATIC detections (any epoch, incl. itself) lie within
    R_STATIC arcsec; a mover at v "/hr only stays inside 2*R_STATIC for 2R/v hours (~5 epochs at 0.6"/hr)
 4. seed triplets (epochs k, k+s, k+2s in one filter block, s in STEPS): pair speed in [VMIN,VMAX] "/hr and a
    3rd orphan within TOL of the linear prediction; score each by # epochs (of all 120) with an orphan within 2*TOL
 5. grow each hypothesis (best score first): nearest unused orphan per epoch within tol of the prediction,
    windows +-2h, +-5h, all; least-squares fit (linear, + quadratic terms if arc > QUAD_SPAN h);
    tolerance TOL_FIT + 0.004*speed; accept if n_det >= NMIN, span >= MIN_SPAN_H, rms < RMS_MAX + RMS_SLOPE*speed
 6. remove accepted detections, continue. Optional --scramble permutes epoch times (null test).
"""
import argparse, glob, json, sys, numpy as np, pandas as pd, pyarrow.parquet as pq
from astropy.time import Time
from scipy.spatial import cKDTree
p=argparse.ArgumentParser()
p.add_argument('--det',default='wfi01'); p.add_argument('--l4',default='/var/tmp/roman-s3-big/data/L4')
p.add_argument('--out',default='/workspace/roman-s3/products')
p.add_argument('--r_static',type=float,default=0.15); p.add_argument('--n_static',type=int,default=8)
p.add_argument('--span_static',type=float,default=1.0)
p.add_argument('--dtmin',type=float,default=0.25); p.add_argument('--dtmax',type=float,default=1.2)
p.add_argument('--vmin',type=float,default=0.3); p.add_argument('--vmax',type=float,default=40.)
p.add_argument('--tol',type=float,default=0.35); p.add_argument('--tol_fit',type=float,default=0.25)
p.add_argument('--nmin',type=int,default=10); p.add_argument('--rms_max',type=float,default=0.06)
p.add_argument('--rms_slope',type=float,default=0.005); p.add_argument('--quad_span',type=float,default=3.0)
p.add_argument('--min_span_h',type=float,default=1.0)
p.add_argument('--steps',type=int,nargs='+',default=[2,4,8]); p.add_argument('--scramble',type=int,default=0); p.add_argument('--tag',default='')
a=p.parse_args()
fs=sorted(glob.glob(f'{a.l4}/r010830100[123]001001001_*_{a.det}_*_cat.parquet'))
cols=['ra_psf','dec_psf','ra','dec','x_psf','y_psf','psf_flux','psf_flux_err','kron_abmag','fwhm','sharpness','ellipticity','is_extended','psf_flags','warning_flags','image_flags','det_significance','segment_area']
D=[]; E=[]
for k,f in enumerate(fs):
    md=pq.read_schema(f).metadata
    t0=Time(md[b'roman.meta.exposure.start_time'].decode(),scale='utc').mjd; t1=Time(md[b'roman.meta.exposure.end_time'].decode(),scale='utc').mjd
    zp=float(md[b'roman.meta.photometry.conversion_megajanskys']); pa=float(md[b'roman.meta.photometry.pixel_area'])
    df=pq.read_table(f,columns=[c for c in cols if c in pq.read_schema(f).names]).to_pandas()
    for c in df.columns:
        if df[c].dtype==np.float64 and c not in ('ra_psf','dec_psf','ra','dec'): df[c]=df[c].astype(np.float32)
    df['epoch']=k; df['file']=f.split('/')[-1]; D.append(df)
    E.append(dict(epoch=k,file=f.split('/')[-1],mjd_utc_mid=(t0+t1)/2,filter=md[b'roman.meta.instrument.optical_element'].decode()))
E=pd.DataFrame(E); D=pd.concat(D,ignore_index=True)
# fill psf positions with centroid when psf fit failed
for c,c2 in (('ra_psf','ra'),('dec_psf','dec')):
    D[c]=D[c].where(np.isfinite(D[c]),D[c2])
D=D[np.isfinite(D.ra_psf)&np.isfinite(D.dec_psf)].reset_index(drop=True)
t=E.mjd_utc_mid.values.copy()
if a.scramble:
    rng=np.random.default_rng(a.scramble); t=rng.permutation(t)
D['t_h']=(t[D.epoch.values]-E.mjd_utc_mid.min())*24
D['filter']=E['filter'].values[D.epoch.values]
ra0,dec0=np.deg2rad(np.median(D.ra_psf)),np.deg2rad(np.median(D.dec_psf))
ra,de=np.deg2rad(D.ra_psf.values),np.deg2rad(D.dec_psf.values)
cosc=np.sin(dec0)*np.sin(de)+np.cos(dec0)*np.cos(de)*np.cos(ra-ra0)
D['xi']=np.rad2deg(np.cos(de)*np.sin(ra-ra0)/cosc)*3600; D['eta']=np.rad2deg((np.cos(dec0)*np.sin(de)-np.sin(dec0)*np.cos(de)*np.cos(ra-ra0))/cosc)*3600
XY=D[['xi','eta']].values; tree=cKDTree(XY)
# static mask (memory-lean): count all detections within R_STATIC (any epoch); static if count > N_STATIC
cnt=tree.query_ball_point(XY,a.r_static,return_length=True)
static=cnt>a.n_static
ep=D.epoch.values; th=D.t_h.values
D['static']=static
O=D[~static].reset_index()  # orphans; 'index' -> row in D
print(f'{a.det}: {len(E)} epochs, {len(D)} detections, {static.sum()} static, {len(O)} orphans ({len(O)/len(E):.0f}/epoch)',file=sys.stderr)
Oxy=O[['xi','eta']].values; Ot=O.t_h.values; Oe=O.epoch.values
otree=cKDTree(Oxy); used=np.zeros(len(O),bool)
ep_t=np.array([t[k] for k in range(len(E))]); ep_t=(ep_t-E.mjd_utc_mid.min())*24
byep={k:np.where(Oe==k)[0] for k in range(len(E))}
def gather(x0,y0,vx,vy,tref,tol,ax=0.,ay=0.):
    """for every epoch take the unused orphan nearest the (quadratic) prediction, if within tol"""
    dt=Ot-tref; px=x0+vx*dt+ax*dt**2; py=y0+vy*dt+ay*dt**2
    d=np.hypot(Oxy[:,0]-px,Oxy[:,1]-py); m=np.where((d<tol)&~used)[0]
    if len(m)==0: return m
    o=np.lexsort((d[m],Oe[m])); m=m[o]; first=np.r_[True,Oe[m][1:]!=Oe[m][:-1]]
    return m[first]
def fit(sel):
    """linear fit; quadratic (acceleration) terms added when the arc spans > QUAD_SPAN hours"""
    tt=Ot[sel]; tr=tt.mean(); span=tt.max()-tt.min()
    A=np.vstack([np.ones_like(tt),tt-tr]+([(tt-tr)**2] if span>a.quad_span and len(sel)>=8 else [])).T
    cx,_,_,_=np.linalg.lstsq(A,Oxy[sel,0],rcond=None); cy,_,_,_=np.linalg.lstsq(A,Oxy[sel,1],rcond=None)
    res=np.hypot(Oxy[sel,0]-A@cx,Oxy[sel,1]-A@cy)
    ax=cx[2] if len(cx)>2 else 0.; ay=cy[2] if len(cy)>2 else 0.
    return cx[0],cy[0],cx[1],cy[1],tr,res,ax,ay
# ---- vectorised seeding: triplets k1, k1+s, k1+2s inside one filter block ----
filt_e=E['filter'].values
etrees={k:cKDTree(Oxy[byep[k]]) for k in range(len(E)) if len(byep[k])}
blocks=[np.where(filt_e==fl)[0] for fl in pd.unique(filt_e)]
H=[]  # hypotheses x0,y0,vx,vy,tref,block
for bl in blocks:
    bl=np.sort(bl)
    for s in a.steps:
        for ii in range(len(bl)-2*s):
            k1,k2,k3=bl[ii],bl[ii+s],bl[ii+2*s]
            if k1 not in etrees or k2 not in etrees or k3 not in etrees: continue
            dt=ep_t[k2]-ep_t[k1]
            i1=byep[k1]; i2=byep[k2]; i3=byep[k3]
            nb=etrees[k2].query_ball_point(Oxy[i1],a.vmax*dt)
            P1=np.repeat(np.arange(len(i1)),[len(x) for x in nb]); P2=np.concatenate([np.array(x,int) for x in nb]) if len(P1) else np.array([],int)
            if len(P1)==0: continue
            g1=i1[P1]; g2=i2[P2]
            v=(Oxy[g2]-Oxy[g1])/dt; sp=np.hypot(v[:,0],v[:,1])
            ok=(sp>=a.vmin)&(sp<=a.vmax); g1,g2,v=g1[ok],g2[ok],v[ok]
            pred=Oxy[g1]+v*(ep_t[k3]-ep_t[k1])
            d,j=etrees[k3].query(pred,distance_upper_bound=a.tol)
            ok=np.isfinite(d)
            for a1,vv in zip(g1[ok],v[ok]): H.append((Oxy[a1,0],Oxy[a1,1],vv[0],vv[1],Ot[a1],a1))
H=np.array(H) if H else np.zeros((0,6))
print(f'{len(H)} triplet hypotheses',file=sys.stderr)
# score each hypothesis: number of epochs (all 120) with an orphan within TOL of its prediction
score=np.zeros(len(H),int)
for k in etrees:
    if len(H)==0: break
    pred=np.c_[H[:,0]+H[:,2]*(ep_t[k]-H[:,4]),H[:,1]+H[:,3]*(ep_t[k]-H[:,4])]
    d,_=etrees[k].query(pred,distance_upper_bound=a.tol*2)
    score+=np.isfinite(d)
order=np.argsort(-score)
tracks=[]
for h in order:
    if score[h]<a.nmin: break   # phase 2: prefilter (a track needs >= NMIN epochs anyway)
    x0,y0,vx,vy,tr,seed=H[h]
    if used[int(seed)]: continue
    # grow the arc outward: first within +-2 h of the seed, then +-5 h, then everything
    ax=ay=0.
    sel=gather(x0,y0,vx,vy,tr,a.tol*2); sel=sel[np.abs(Ot[sel]-tr)<2]
    if len(sel)<4: continue
    for win in (2,5,99,99,99):
        x0,y0,vx,vy,tr,res,ax,ay=fit(sel)
        sel=gather(x0,y0,vx,vy,tr,a.tol_fit+0.004*np.hypot(vx,vy),ax,ay)
        sel=sel[np.abs(Ot[sel]-tr)<win] if win<99 else sel
        if len(sel)<4: break
    if len(sel)<a.nmin: continue
    x0,y0,vx,vy,tr,res,ax,ay=fit(sel)
    rms=np.sqrt(np.mean(res**2)); span=Ot[sel].max()-Ot[sel].min(); sp=np.hypot(vx,vy)
    if rms>a.rms_max+a.rms_slope*sp or span<a.min_span_h or sp<a.vmin: continue
    used[sel]=True
    tracks.append(dict(sel=sel,x0=x0,y0=y0,vx=vx,vy=vy,ax=ax,ay=ay,tref=tr,rms=rms,span=span))
print(f'{len(tracks)} tracklets',file=sys.stderr)
rows=[];det=[]
mjd0=E.mjd_utc_mid.min()
def tp2rd(x,y):
    x=np.deg2rad(x/3600); y=np.deg2rad(y/3600)
    rho=np.hypot(x,y); c=np.arctan(rho)
    dec=np.arcsin(np.cos(c)*np.sin(dec0)+np.where(rho>0,y*np.sin(c)*np.cos(dec0)/np.where(rho>0,rho,1),0))
    ra=ra0+np.arctan2(x*np.sin(c),rho*np.cos(dec0)*np.cos(c)-y*np.sin(dec0)*np.sin(c))
    return np.rad2deg(ra)%360,np.rad2deg(dec)
for n,T in enumerate(tracks):
    s=T['sel']; Dr=D.loc[O['index'].values[s]]
    ram,decm=tp2rd(T['x0'],T['y0'])
    fl=Dr['filter'].value_counts().to_dict()
    tid=f"{a.det}-T{n+1:03d}{a.tag}"
    rows.append(dict(track_id=tid,det=a.det,n_det=len(s),n_f146=fl.get('F146',0),n_f106=fl.get('F106',0),n_f158=fl.get('F158',0),span_h=T['span'],
        mjd_utc_ref=mjd0+T['tref']/24,ra_ref=ram,dec_ref=decm,
        dra_cosdec_ashr=T['vx'],ddec_ashr=T['vy'],speed_ashr=np.hypot(T['vx'],T['vy']),pa_deg=np.rad2deg(np.arctan2(T['vx'],T['vy']))%360,
        rms_mas=T['rms']*1000,acc_x_ashr2=T['ax'],acc_y_ashr2=T['ay'],med_kron_abmag=np.nanmedian(Dr.kron_abmag),med_fwhm=np.nanmedian(Dr.fwhm),frac_extended=np.mean(Dr.is_extended)))
    d=Dr[['epoch','file','filter','ra_psf','dec_psf','x_psf','y_psf','psf_flux','psf_flux_err','kron_abmag','fwhm','t_h']].copy()
    d['mjd_utc_mid']=E.mjd_utc_mid.values[d.epoch.values]; d['track_id']=tid; det.append(d)
R=pd.DataFrame(rows)
tag=a.det+(f'_scr{a.scramble}' if a.scramble else '')+a.tag
R.to_csv(f'{a.out}/tracklets_{tag}.csv',index=False)
if det: pd.concat(det).to_csv(f'{a.out}/tracklet_detections_{tag}.csv',index=False)
E.to_csv(f'{a.out}/epochs_{a.det}.csv',index=False)
json.dump(dict(vars(a),n_static_found=int(static.sum()),n_epochs=len(E),n_det=int(len(D)),n_orphan=int(len(O)),n_tracks=len(tracks)),open(f'{a.out}/run_{tag}.json','w'),indent=1)
if len(R): print(R[['track_id','n_det','span_h','speed_ashr','pa_deg','rms_mas','med_kron_abmag','ra_ref','dec_ref']].to_string())
