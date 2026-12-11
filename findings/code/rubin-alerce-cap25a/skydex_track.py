"""Independent-data test: pull every alert detection (any object, any source class) in narrow boxes along each fitted track,
+-45 d around the fitted arc, and look for detections on the ephemeris that the linker did not use."""
import sys,io,json,warnings; sys.path.insert(0,'code'); warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,orbfit,tap
P=pd.read_pickle('data/skydex_prep.pkl'); out={}
for name,(d,el) in P.items():
    f=orbfit.fit(d.utc.values,d.ra.values,d.dec.values,np.array(['X05']*len(d)),sig=0.1)
    fr=[]; step=3.0
    for a in np.arange(d.mjd.min()-45,d.mjd.max()+45,step):
        tt=np.linspace(a,a+step,13); ra,dec,_,_=orbfit.ephem(f,tt,np.array(['X05']*13)); pad=0.03
        q=f"select oid,sid,measurement_id,mjd,ra,dec,band from alerce_tap.detection where mjd>={a:.3f} and mjd<{a+step:.3f} and ra between {ra.min()-pad:.5f} and {ra.max()+pad:.5f} and dec between {dec.min()-pad:.5f} and {dec.max()+pad:.5f}"
        A=pd.read_csv(io.BytesIO(tap.run(q,verbose=False,wait=1500))); assert len(A)<1000000
        fr.append(A); print(name,round(a,1),len(A),flush=True)
    A=pd.concat([x for x in fr if len(x)],ignore_index=True)
    era,edec,_,_=orbfit.ephem(f,A.mjd.values-37/86400.,np.array(['X05']*len(A)))
    A['sep']=np.hypot((A.ra-era)*np.cos(np.radians(edec)),A.dec-edec)*3600; A['night']=np.floor(A.mjd-0.6).astype(int)
    used=set(zip(d.oid,np.round(d.mjd,6))); A['used']=[(o,round(m,6)) in used for o,m in zip(A.oid,A.mjd)]
    A.to_pickle(f'data/skydex_track_{name}.pkl')
    A=A[A.sid!=0]                                   # Rubin only (sid 0 is ZTF)
    cov=sorted(A[A.sep<100].night.unique())         # nights with any Rubin DIA source within 100" of the predicted position
    h=A[(A.sep<1.0)&~A.used]; ann=A[(A.sep>5)&(A.sep<60)&~A.used]
    out[name]=dict(nights_fit=sorted(int(x) for x in d.night.unique()),nights_imaged_within_100as=[int(x) for x in cov],used_found=int(A.used.sum()),
        unused_within_1as=len(h),unused_by_night={int(k):int(v) for k,v in h.groupby('night').size().items()},unused_sid={int(k):int(v) for k,v in h.sid.value_counts().items()},
        unused_median_sep=round(float(h.sep.median()),3) if len(h) else None,chance_expected_within_1as=round(len(ann)/(60**2-5**2),3))
    print(json.dumps(out[name]),flush=True)
json.dump(out,open('data/skydex_track.json','w'),indent=1); print('DONE')
