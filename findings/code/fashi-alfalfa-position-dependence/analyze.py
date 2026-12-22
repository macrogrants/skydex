"""Blind crossmatches. Each release is analyzed separately; do not sum overlapping samples."""
from pathlib import Path
import math, re, os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
C,HI,OH=299792.458,1420.405752,1667.35903
base=Path('input')
dest=Path('results')
dest.mkdir(exist_ok=True)
def radio():
    r=pd.read_csv(base/'fashi2.csv')
    o=pd.read_csv(base/'fashi1.csv',skiprows=[1])
    a=pd.read_csv(base/'alfalfa.csv')
    b=[line.split() for line in (base/'oh.txt').read_text().splitlines() if re.match(r'^\s*2024\d{7}\s+J\d+',line)]
    b=pd.DataFrame([x for x in b if len(x)==10 and re.match('^0[.]',x[5])],columns='id name iras ra dec z cz W50 peak rms'.split())
    assert [len(i) for i in (r,o,a,b)]==[156411,41741,31502,27]
    a['freq']=HI/(1+a.Vhelio/C)
    b['freq']=OH/(1+b.z.astype(float))
    def obj(s,r,id,W,snr,flux):
        return pd.DataFrame(dict(survey=s,id=r[id].astype(str),ra=r.ra.astype(float),dec=r.dec.astype(float),MHz=r.freq.astype(float),W50=r[W].astype(float),snr=snr,flux_Jykms=flux))
    v=pd.concat([obj('FASHI2',r,'fashi_id','W_50',r.snr,r.S_sum/1000),
       obj('FASHI1',o,'ID_FASHI','W_50',o.SNR,o.S_sum/1000),
       obj('ALFALFA',a.rename(columns={'RAdeg_HI':'ra','DECdeg_HI':'dec'}),'AGCNr','W50',a.SNR,a.HIflux),
       obj('knownOH',b,'iras','W50',np.nan,np.nan)],ignore_index=True)
    v['zOH']=OH/v.MHz-1;v['zHI']=HI/v.MHz-1
    assert np.isfinite(v[['ra','dec','MHz']]).all().all()
    return v
def point(ra,dec):
    a=np.radians(ra);d=np.radians(dec);co=np.cos(d)
    return np.column_stack((np.cos(a)*co,np.sin(a)*co,np.sin(d)))
def pairs(x,y,limit=90,ytree=None,xyz=None):
    p=point(x.ra,x.dec) if xyz is None else xyz
    if ytree is None:ytree=cKDTree(point(y.ra,y.dec))
    m=cKDTree(p).sparse_distance_matrix(ytree,2*np.sin(np.radians(limit/3600)/2),output_type='ndarray')
    return m['i'],m['j'],np.degrees(2*np.arcsin(m['v']/2))*3600
def shifts(x,n=16):
    p=point(x.ra,x.dec)
    east=point(x.ra+90,x.dec*0)
    north=np.cross(p,east)
    yield p
    for theta in np.arange(n)*2*np.pi/n:
        t=np.radians(0.25)
        yield p*np.cos(t)+(east*np.sin(theta)+north*np.cos(theta))*np.sin(t)
def spec(mode):
    if mode.startswith('SDSS'):
        pref='sdss_'+mode[-2:]+'_'
        d=pd.read_csv(base/(pref+'data.csv'),comment='#')
        assert len(d)==int(pd.read_csv(base/(pref+'n.csv'),comment='#').n[0])
    elif mode=='DESI_OH':
        take=[]
        for a in [.17,.195,.22,.245]:
            path='desi_'+str(a)+'.csv'
            t=pd.read_csv(base/path)
            assert len(t)==int(pd.read_csv(base/('n_'+path)).iloc[0,0])
            take.append(t)
        d=pd.concat(take,ignore_index=True).rename(columns={'mean_fiber_ra':'ra','mean_fiber_dec':'dec'})
    elif mode=='WISE':
        d=pd.read_csv(base/'wise.csv')
        assert len(d)<1000000
    elif mode=='IRAS':
        d=pd.read_csv(base/'iras.csv')
        assert len(d)==int(pd.read_csv(base/'n_iras.csv').n[0])
    return d
def run(mode):
    x=radio()
    print(x.groupby('survey')[['zOH','zHI','dec']].agg(['min','max']),flush=True)
    y=spec(mode);zt='z'+mode[-2:]
    print(mode,len(y),flush=True)
    tree=cKDTree(point(y.ra,y.dec))
    s=x.survey.to_numpy()
    sv,code=np.unique(s,return_inverse=True)
    rng=np.random.default_rng(811205)
    rows=[]
    def record(kind,k,i,sep):
        for lim in [45,90]:
            idx=np.unique(i[sep<=lim])
            ns=np.bincount(code[idx],minlength=len(sv))
            rows.extend(dict(test=kind,trial=k,radius=lim,survey=m,count=c) for m,c in zip(sv,ns))
    red=zt in x
    if red: z=x[zt].to_numpy()
    for k,p in enumerate(shifts(x)):
        i,j,sep=pairs(x,y,ytree=tree,xyz=p)
        if red:
            zy=y.z.to_numpy()[j]
            if k==0:
                groups=[np.where(code==u)[0] for u in range(len(sv))]
                for t in range(256):
                    zp=z.copy()
                    for idx in groups: zp[idx]=rng.permutation(z[idx])
                    v=np.abs(C*(zy-zp[i])/(1+zp[i]))<300
                    record('permute',t,i[v],sep[v])
            dv=C*(zy-z[i])/(1+z[i]); keep=np.abs(dv)<300
            i=i[keep];j=j[keep];sep=sep[keep];dv=dv[keep]
        record('real' if not k else 'offset',k,i,sep)
        if not k:
            out=pd.concat([x.iloc[i].reset_index(drop=True),y.iloc[j].add_prefix('other_').reset_index(drop=True)],axis=1)
            out['sep']=sep
            if red:out['dv']=dv
            out.sort_values(['survey','id','sep'],inplace=True)
            out.to_csv(dest/(mode+'_matches.csv'),index=False,float_format='%.10g')
    f=pd.DataFrame(rows)
    f.to_csv(dest/(mode+'_controls.csv'),index=False)
    r=f.groupby(['survey','radius','test'])['count'].agg(['mean','std','min','max'])
    print(r.round(3).to_string(),flush=True)
if __name__=='__main__':
    for m in sys.argv[1:]: run(m)
