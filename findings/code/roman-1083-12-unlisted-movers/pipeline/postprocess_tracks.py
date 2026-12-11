#!/usr/bin/env python3
"""Post-process one detector's tracklets: merge fragments of the same mover, refit, flag, cross-match.
 merge: track B joins A if A's fit (quadratic if long) predicts B's detections within MERGE_TOL (median) and speeds agree
 refit: quadratic in time, per-object RA/Dec at start/mid/end, rates, residual rms
 flags: n_det >= NCONF (from time-scrambled null test), outside 'hot zone' boxes found in the null run
 known: JPL sb_ident (Roman geocentric state from Horizons -211) list propagated linearly from its epoch; match < 3 arcsec
 reference: Pinho HF catalog (median sep < 1 arcsec over his epochs) -- only used as a comparison, never as truth"""
import sys, json, numpy as np, pandas as pd
det=sys.argv[1]; P='/workspace/roman-s3/products'
NCONF=int(sys.argv[2]) if len(sys.argv)>2 else 15; MERGE_TOL=1.5
T=pd.read_csv(f'{P}/tracklets_{det}.csv'); D=pd.read_csv(f'{P}/tracklet_detections_{det}.csv')
mjd0=D.mjd_utc_mid.min()
ra0,dec0=np.deg2rad(D.ra_psf.median()),np.deg2rad(D.dec_psf.median())
def tp(ra,de):
    ra,de=np.deg2rad(ra),np.deg2rad(de); c=np.sin(dec0)*np.sin(de)+np.cos(dec0)*np.cos(de)*np.cos(ra-ra0)
    return np.rad2deg(np.cos(de)*np.sin(ra-ra0)/c)*3600, np.rad2deg((np.cos(dec0)*np.sin(de)-np.sin(dec0)*np.cos(de)*np.cos(ra-ra0))/c)*3600
D['xi'],D['eta']=tp(D.ra_psf.values,D.dec_psf.values); D['t']=(D.mjd_utc_mid-mjd0)*24
def pfit(d):
    t=d.t.values; deg=2 if (t.max()-t.min())>3 and len(t)>=8 else 1; tr=t.mean()
    cx=np.polyfit(t-tr,d.xi.values,deg); cy=np.polyfit(t-tr,d.eta.values,deg)
    return dict(tr=tr,cx=cx,cy=cy,deg=deg)
def pev(F,t): return np.polyval(F['cx'],t-F['tr']),np.polyval(F['cy'],t-F['tr'])
groups={tid:D[D.track_id==tid] for tid in T.track_id}
changed=True
while changed:
    changed=False; ids=sorted(groups,key=lambda k:-len(groups[k]))
    for i,a in enumerate(ids):
        Fa=pfit(groups[a]); va=np.hypot(*[np.polyval(np.polyder(c),0) for c in (Fa['cx'],Fa['cy'])]) if Fa['deg']>0 else 0
        for b in ids[i+1:]:
            db=groups[b]; px,py=pev(Fa,db.t.values); sep=np.median(np.hypot(db.xi-px,db.eta-py))
            if sep<MERGE_TOL:
                m=pd.concat([groups[a],db]).drop_duplicates('epoch')
                Fm=pfit(m); x,y=pev(Fm,m.t.values); rms=np.sqrt(np.mean((m.xi-x)**2+(m.eta-y)**2))
                if rms<0.2:
                    groups[a]=m; del groups[b]; changed=True; break
        if changed: break
def rd(x,y):
    x=np.deg2rad(np.asarray(x)/3600); y=np.deg2rad(np.asarray(y)/3600); rho=np.hypot(x,y); c=np.arctan(rho)
    dec=np.arcsin(np.cos(c)*np.sin(dec0)+np.where(rho>0,y*np.sin(c)*np.cos(dec0)/np.where(rho>0,rho,1),0))
    ra=ra0+np.arctan2(x*np.sin(c),rho*np.cos(dec0)*np.cos(c)-y*np.sin(dec0)*np.sin(c)); return np.rad2deg(ra)%360,np.rad2deg(dec)
# null-test hot zones: positions of false tracks in scrambled runs
hot=[]
import glob
for f in glob.glob(f'{P}/tracklets_{det}_scr*.csv'):
    s=pd.read_csv(f); hot+=list(zip(s.ra_ref,s.dec_ref))
# known objects from sb_ident
K=pd.read_csv(f'{P}/sbident_{det}_mid.csv')
def hms(s,sc=15):
    p=[float(v) for v in s.replace("'",' ').replace('"',' ').replace(':',' ').split()]
    sg=-1 if s.strip().startswith('-') else 1; return sg*(abs(p[0])+p[1]/60+p[2]/3600)*sc
K['ra']=K['Astrometric RA (hh:mm:ss)'].map(hms); K['dec']=K['Astrometric Dec (dd mm\'ss")'].map(lambda s:hms(s,1))
sbj=json.load(open(f'{P}/sbident_{det}_mid.json')); tK=float(sbj['result']['observer']['obs_date'].split('(')[1].split()[0])-2400000.5
C=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/data.parquet'); Ep=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/epoch_detections.parquet')
rows=[]; dets=[]
for n,(tid,g) in enumerate(sorted(groups.items(),key=lambda kv:kv[1].t.min())):
    g=g.sort_values('t'); F=pfit(g); x,y=pev(F,g.t.values); res=np.hypot(g.xi-x,g.eta-y)
    t0,t1=g.t.min(),g.t.max(); tm=(t0+t1)/2
    (xs,ys),(xm,ym),(xe,ye)=pev(F,t0),pev(F,tm),pev(F,t1)
    vx=np.polyval(np.polyder(F['cx']),tm-F['tr']); vy=np.polyval(np.polyder(F['cy']),tm-F['tr'])
    ram,decm=rd(xm,ym); ras,decs=rd(xs,ys); rae,dece=rd(xe,ye)
    oid=f'OL-{det}-{n+1:03d}'
    # known match: propagate sb_ident position linearly to our tm, compare
    tm_mjd=mjd0+tm/24; best=('',1e9)
    for _,k in K.iterrows():
        dth=(tm_mjd-tK)*24; kra=k.ra+float(k['RA rate ("/h)'])*dth/3600/np.cos(np.deg2rad(k.dec)); kde=k.dec+float(k['Dec rate ("/h)'])*dth/3600
        sep=np.hypot((kra-ram)*np.cos(np.deg2rad(decm)),kde-decm)*3600
        if sep<best[1]: best=(k['Object name'],sep)
    # Pinho match
    pb=('',1e9)
    for _,c in C[C.detectors.str.contains(det)].iterrows():
        e=Ep[(Ep.roman_obj_id==c.roman_obj_id)&(Ep.detector==det)]
        px,py=tp(e.ra_cal.values,e.dec_cal.values); qx,qy=pev(F,(e.mjd_mid.values-mjd0)*24)
        sep=np.median(np.hypot(px-qx,py-qy))
        if sep<pb[1]: pb=(c.roman_obj_id,sep,c.catalog_status,c.dyn_class,c.r_est_au,c.r_inner_au,c.r_outer_au)
    hotd=min([np.hypot((h[0]-ram)*np.cos(np.deg2rad(decm)),h[1]-decm)*3600 for h in hot] or [1e9])
    fl=g['filter'].value_counts().to_dict()
    conf='confident' if (len(g)>=NCONF and hotd>20) else 'low (n_det<%d or in null-test hot zone)'%NCONF
    rows.append(dict(obj_id=oid,det=det,n_det=len(g),n_f146=fl.get('F146',0),n_f106=fl.get('F106',0),n_f158=fl.get('F158',0),n_fragments=g.track_id.nunique(),
        arc_h=t1-t0,mjd_start=mjd0+t0/24,mjd_mid=tm_mjd,mjd_end=mjd0+t1/24,ra_start=ras,dec_start=decs,ra_mid=ram,dec_mid=decm,ra_end=rae,dec_end=dece,
        rate_ra_cosdec_ashr=vx,rate_dec_ashr=vy,speed_ashr=np.hypot(vx,vy),pa_deg=np.rad2deg(np.arctan2(vx,vy))%360,fit_deg=F['deg'],rms_mas=1000*np.sqrt(np.mean(res**2)),
        med_kron_abmag=np.nanmedian(g.kron_abmag),med_fwhm_as=np.nanmedian(g.fwhm)*0.11 if g.fwhm.median()>1 else np.nanmedian(g.fwhm),
        known_match=best[0] if best[1]<3 else '',known_sep_as=round(best[1],2),
        pinho_match=pb[0] if pb[1]<1 else '',pinho_sep_as=round(pb[1],3),pinho_status=pb[2] if pb[1]<1 else '',pinho_class=pb[3] if pb[1]<1 else '',
        pinho_r_est_au=pb[4] if pb[1]<1 else np.nan,pinho_r_inner_au=pb[5] if pb[1]<1 else np.nan,pinho_r_outer_au=pb[6] if pb[1]<1 else np.nan,
        nearest_null_track_as=round(hotd,1),confidence=conf,
        status=('known: '+best[0]) if best[1]<3 else 'candidate (no sb_ident match)'))
    gg=g.copy(); gg['obj_id']=oid; gg['resid_mas']=res.values*1000; dets.append(gg)
O=pd.DataFrame(rows); O.to_csv(f'{P}/objects_{det}.csv',index=False); pd.concat(dets).to_csv(f'{P}/object_detections_{det}.csv',index=False)
pd.set_option('display.width',250)
print(O[['obj_id','n_det','n_fragments','arc_h','speed_ashr','pa_deg','rms_mas','med_kron_abmag','known_match','known_sep_as','pinho_match','pinho_class','nearest_null_track_as','confidence']].to_string())
print('known objects in sb_ident box not matched:',sorted(set(K['Object name'])-set(O.known_match)))
