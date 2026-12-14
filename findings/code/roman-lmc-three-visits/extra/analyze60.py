"""Specified challenge on exposures withheld from the Gaps48 search."""
import numpy as np,pandas as pd,itertools
from direct import read_frames,phot,CYCLE
from fitold import fixed,correct
from pathlib import Path
import warnings
import sys
WEST=np.array([-.16665,.005925])
def translate(d,shift):
    if not shift:return d
    u={**d}
    pix=d['jac']@WEST
    for j,key in enumerate(['x','y']):
        u[key]=d[key].copy()
        u[key][:,0]+=pix[:,j]
    steps=np.rint(np.c_[u['x'][:,0],u['y'][:,0]])-np.rint(np.c_[d['x'][:,0],d['y'][:,0]])
    for name in ['dq','data','err']:
        u[name]=d[name].copy()
        for i,(dx,dy) in enumerate(steps.astype(int)):
            value=np.uint32(0xffffffff) if name=='dq' else np.nan
            q=u[name][i,0]
            a=np.pad(q,6,constant_values=value)
            q[:]=a[6+dy:27+dy,6+dx:27+dx]
    return u
def get(ep):
    m=pd.read_csv('selection.csv').query("epoch==@ep").sort_values('i').reset_index(drop=True)
    d=read_frames('results',ep)
    assert np.array_equal(d['i'],m.i) and np.max(np.abs(d['t']-m.t.values))<5/86400
    rate,peak,chip=(6.5725,.5906128468694757,'wfi15') if ep=='A' else (7.1815,.40138255502677217,'wfi05')
    group=pd.factorize(m.det+'-'+m.filters)[0]
    angle=CYCLE*(rate*d['t']-peak)
    primary=m.det.eq(chip).values
    return d,m,group,angle,primary
def fractional(d):
    return np.column_stack([trig(CYCLE*k*d[c][:,0]) for c in ['x','y'] for k in (1,2) for trig in (np.sin,np.cos)])
def scramble(y,g,angle,point):
    # Signed score after an offset for each filter. Reflect residuals in
    # matched pointing groups. Conditional diagnostic, not an exact null law.
    r=np.zeros(len(y))
    for k in np.unique(g):
        ix=(k==g)&np.isfinite(y)
        if ix.sum()<3:continue
        c=np.cos(angle[ix])
        r[ix]=(y[ix]-y[ix].mean())*(c-c.mean())
    h=np.array([r[point==k].sum() for k in np.unique(point)])
    s=np.array(list(itertools.product([-1.,1.],repeat=len(h))))@h
    return int(np.sum(s>=h.sum()-1.e-10)),len(s)
def run(ep):
    d,m,g,a,pr=get(ep)
    rows=[];controls=[];curves=[]
    seq=m.loc[pr].groupby('filters').cumcount().values
    assert len(np.unique(seq))==(9 if ep=='A' else 11)
    for shift in ([True,False] if ep=='A' else [False]):
        label=('west' if shift else 'center')
        h=translate(d,shift)
        for allow in (4100,0):
            with warnings.catch_warnings():
                warnings.filterwarnings('ignore',message='All-NaN slice encountered')
                measures=phot(h,allow)
            for name,flux in zip(['smooth','circle'],measures[:2]):
                y=correct(flux,g)
                base=dict(epoch=ep,location=label,mask=allow,method=name)
                curves.append(pd.DataFrame(dict(**base,i=m.i,det=m.det,band=m.filters,group=g,t=d['t'],angle=a,primary=pr,raw=flux[:,0],corrected=y[:,0],control_n=np.isfinite(y[:,1:]).sum(axis=1))))
                def assess(tag,q,extra=None):
                    res=fixed(y[q,0],g[q],a[q],extra)
                    rows.append(dict(**base,what=tag,**res))
                    return rows[-1]
                row=assess('primary',pr)
                row['ge'],row['nflip']=scramble(y[pr,0],g[pr],a[pr],seq)
                assess('full',np.ones(len(g),dtype=bool))
                assess('pixel',pr,fractional(h)[pr])
                assess('position',pr,np.column_stack([m['dist'].values[pr],seq]))
                for b in sorted(m.filters.unique()):
                    q=m.filters.eq(b).values
                    assess('only_'+b,pr&q)
                    assess('omit_'+b,pr&~q)
                for k in range(1,65):
                    rr=fixed(y[pr,k],g[pr],a[pr])
                    controls.append(dict(**base,id=d['id'][0,k],**rr))
    for fname,rec in [('fit',rows),('controls',controls)]:
        f=pd.DataFrame(rec)
        f['score']=f.signed/f.se
        f.to_csv(ep+'_'+fname+'.csv',index=False)
    pd.concat(curves,ignore_index=True).to_csv(ep+'_curves.csv',index=False)
    for row in rows:
        if row['what']!='primary': continue
        pick=lambda z:all(row[k]==z[k] for k in ['method','mask','location'])
        subs=[z for z in rows if pick(z)]
        cs=[z['signed']/z['se'] for z in controls if pick(z) and z['n']>=48 and z['se']>0]
        per=[z['signed'] for z in subs if z['what'].startswith('only_')]
        leave=[z['signed'] for z in subs if z['what'].startswith('omit_')]
        pix=next(z['signed'] for z in subs if z['what']=='pixel')
        print(ep,row['location'],row['mask'],row['method'],'n',row['n'],'signed,se,phase,score',np.round([row['signed'],row['se'],row['phase'],row['signed']/row['se']],5),'controls',len(cs),np.round(max(cs,default=np.nan),3),'per filter',np.round(per,4),'min leave out, pixel',np.round([np.min(leave),pix],4),'flips',row['ge'],row['nflip'],flush=True)
if __name__=='__main__':
    for ep in 'AB':run(ep)
