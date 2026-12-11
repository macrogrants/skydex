#!/usr/bin/env python
# prep_targets.py: build target list (claims only) for pixel verification
import pandas as pd, numpy as np, json, glob, pyarrow.parquet as pq, os
from astropy.time import Time
rng=np.random.default_rng(20261210)
P='/workspace/roman-s3/products/'
d=pd.read_csv(P+'final_objects.csv'); det=pd.read_csv(P+'object_detections_all.csv')
c=d[d.confidence_flag=='confident']
cand=c[c.status.str.startswith('candidate')]
A=cand[cand.pinho_match.isna()]
Bpool=cand[cand.pinho_match.notna()]
Btno=Bpool[Bpool.class_est.str.contains('TNO')]
B=pd.concat([Bpool.sample(12,random_state=7), Btno.sample(4,random_state=3)]).drop_duplicates('obj_id')
K=c[c.status.str.startswith('known') | c.status.str.startswith('probable')]
Ks=pd.concat([K.sample(10,random_state=11), K[K.status.str.startswith('probable')]]).drop_duplicates('obj_id')
groups={}
for g,df in [('A_oursonly',A),('B_pinho_overlap',B),('C_known',Ks)]:
    for o in df.obj_id: groups[o]=g
# exposure times per detector from local L4 catalogs
L4='/var/tmp/roman-s3-big/data/L4/'
def exptimes(dn):
    out=[]
    for f in sorted(glob.glob(L4+'r0108301*_%s_*_cat.parquet'%dn)):
        m=pq.read_metadata(f).metadata
        s=Time(m[b'roman.meta.exposure.start_time'].decode()); e=Time(m[b'roman.meta.exposure.end_time'].decode())
        base=os.path.basename(f).replace('_cat.parquet','')
        out.append(dict(base=base, filt=base.split('_')[-1], mjd=(s.mjd+e.mjd)/2))
    return out
T0=None
targets=[]
for o,g in groups.items():
    row=d[d.obj_id==o].iloc[0]
    dd=det[det.obj_id==o]
    for dn,ddd in dd.groupby('det'):
        ra0,de0=float(ddd.ra_psf.median()),float(ddd.dec_psf.median())
        targets.append(dict(obj_id=o,group=g,det=dn,ra0=ra0,dec0=de0,
            mjd=ddd.mjd_utc_mid.tolist(), ra=ddd.ra_psf.tolist(), dec=ddd.dec_psf.tolist(), epoch=ddd.epoch.astype(int).tolist(),
            filt=ddd['filter'].tolist(), speed=float(row.speed_ashr), cls=row.class_est, status=row.status, n_det_claim=int(row.n_det),
            mag_claim=float(row.med_kron_abmag), vetted=str(row.vetted)))
# decoys: copy two group-A targets per detector shifted by 35" (should FAIL every test)
dec=[]
for dn in sorted(set(t['det'] for t in targets)):
    tt=[t for t in targets if t['det']==dn]
    for k,t in enumerate(tt[:2]):
        for sgn in (+1,-1):
            dx,dy=sgn*35.0,(-1)**k*25.0
            cosd=np.cos(np.radians(t['dec0']))
            u=dict(t); u['obj_id']='DECOY-%s-%s%d'%(t['obj_id'],'p' if sgn>0 else 'm',k); u['group']='Z_decoy'
            u['ra']=[r+dx/3600/cosd for r in t['ra']]; u['dec']=[x+dy/3600 for x in t['dec']]
            u['ra0']=t['ra0']+dx/3600/cosd; u['dec0']=t['dec0']+dy/3600
            dec.append(u)
targets+=dec
dets=sorted(set(t['det'] for t in targets))
exps={dn:exptimes(dn) for dn in dets}
json.dump(dict(targets=targets,exps=exps),open('/workspace/roman-verify/targets.json','w'))
from collections import Counter
print(Counter(t['group'] for t in targets)); print(len(dets),dets)
print(Counter(t['det'] for t in targets if t['group']!='Z_decoy'))
print('B:',' '.join(B.obj_id)); print('C:',' '.join(Ks.obj_id))
