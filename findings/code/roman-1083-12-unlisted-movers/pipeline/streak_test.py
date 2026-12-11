#!/usr/bin/env python3
"""Static-streak test for each merged object (explains the PA~53/233 family).
Finding: the null-test hot zone on wfi01 sits on long, straight, STATIC streaks running along the pixel diagonal
(present at t=0 and t=13.8 h; stray light / ghost-like), and spurious detections along a static line can be linked into
fake 'movers'. Test: count catalog detections (all 120 epochs, static + orphan) within W arcsec of the object's line but
OUTSIDE its own extent (from ext+5" to ext+LEN"), compare to the count expected from the local source density.
Counts are UNIQUE 0.3" sites (a static star counts once). streak_ratio >> 1 means the track lies on a persistent linear feature."""
import glob, numpy as np, pandas as pd, pyarrow.parquet as pq
P='/workspace/roman-s3/products'; W=0.4; LEN=60.
O=pd.read_csv(f'{P}/objects_all.csv'); D=pd.read_csv(f'{P}/object_detections_all.csv')
out=[]
for chip,Oc in O.groupby('main_det'):
    fs=sorted(glob.glob(f'/var/tmp/roman-s3-big/data/L4/r010830100[123]001001001_*_{chip}_*_cat.parquet'))
    C=pd.concat([pq.read_table(f,columns=['ra','dec']).to_pandas() for f in fs]).dropna()
    for _,o in Oc.iterrows():
        g=D[D.obj_id==o.obj_id]; cd=np.cos(np.deg2rad(o.dec_ref))
        ux,uy=np.sin(np.deg2rad(o.pa_deg)),np.cos(np.deg2rad(o.pa_deg))
        gx=(g.ra_psf-o.ra_ref)*cd*3600; gy=(g.dec_psf-o.dec_ref)*3600; ga=gx*ux+gy*uy; lo,hi=ga.min(),ga.max()
        sel=(np.abs(C.ra-o.ra_ref)*cd*3600<abs(lo)+abs(hi)+LEN+5)&(np.abs(C.dec-o.dec_ref)*3600<abs(lo)+abs(hi)+LEN+5)
        cx=(C.ra[sel]-o.ra_ref)*cd*3600; cy=(C.dec[sel]-o.dec_ref)*3600
        al=cx*ux+cy*uy; pe=np.abs(cx*uy-cy*ux)
        outside=((al>hi+5)&(al<hi+LEN))|((al<lo-5)&(al>lo-LEN))
        def sites(m): return len(np.unique(np.c_[np.round(cx[m]/0.3),np.round(cy[m]/0.3)],axis=0))  # unique 0.3" sites (a star = 1 site)
        n_line=sites((pe<W)&outside.values)
        # expected from density in a band W..W+10" (same along-range)
        n_band=sites((pe>=2)&(pe<12)&outside.values); exp=n_band*(2*W)/20.0
        out.append(dict(obj_id=o.obj_id,streak_n=n_line,streak_expected=round(exp,1),streak_ratio=round(n_line/max(exp,1),2)))
    print(chip,len(Oc),flush=True)
S=pd.DataFrame(out); S.to_csv(f'{P}/streak_test_all.csv',index=False)
M=O.merge(S,on='obj_id')
print(M.groupby(M.confidence).streak_ratio.describe())
