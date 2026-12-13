import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np,pandas as pd
OUT='work/muse_gaiadr4alert'; os.makedirs(OUT,exist_ok=True)
RAD=0.45
def sep(ra1,dc1,ra2,dc2):
    ra1,dc1,ra2,dc2=map(np.deg2rad,[ra1,dc1,ra2,dc2])
    c=np.sin(dc1)*np.sin(dc2)+np.cos(dc1)*np.cos(dc2)*np.cos(ra1-ra2)
    return np.rad2deg(np.arccos(np.clip(c,-1,1)))
rows=[]
for prog in ['1049','1062','1084','1018','1054']:
    f=f'data/index/exposures_{prog}.csv'
    if not os.path.exists(f): print(prog,'no exposures csv'); continue
    d=pd.read_csv(f); d['ra_ref']=(d.ra_ref%360)
    pts=d[['ra_ref','dec_ref']].drop_duplicates().values
    # greedy cover of pointing centres by RAD circles (tile centres at pointings)
    rem=list(range(len(pts))); tiles=[]
    while rem:
        # centre covering most remaining within RAD
        best=None;bestn=-1
        remarr=np.array(rem)
        for i in rem[::max(1,len(rem)//200)][ :200]:
            s=sep(pts[i,0],pts[i,1],pts[remarr,0],pts[remarr,1])
            n=int((s<=RAD).sum())
            if n>bestn: bestn=n;best=i
        tiles.append((pts[best,0],pts[best,1]))
        s=sep(pts[best,0],pts[best,1],pts[remarr,0],pts[remarr,1])
        rem=[r for r,ss in zip(rem,s) if ss>RAD]
    for j,(ra,dc) in enumerate(tiles): rows.append(dict(prog=prog,tile=j,ra=ra,dec=dc,rad_deg=RAD))
    print(prog,'exposures',len(d),'unique_pointings',len(pts),'filt',sorted(d.filt.unique()) if 'filt' in d else '', 'tiles',len(tiles), 'ra_range',pts[:,0].min(),pts[:,0].max(),'dec_range',pts[:,1].min(),pts[:,1].max(), 'mjd', (d.mjd_mid.min(),d.mjd_mid.max()) if 'mjd_mid' in d else '')
pd.DataFrame(rows).to_csv(f'{OUT}/cone_tiles.csv',index=False)
print('total tiles',len(rows))
