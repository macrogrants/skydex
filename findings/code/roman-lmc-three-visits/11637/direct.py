"""Direct, catalog-independent measurements at fixed positions, before any source fitting."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import warnings

FREQ, PEAK, T0 = 7.1815, 0.40138255502677217, 61361.67598699074
CYCLE = 2*np.pi
Y, X = np.mgrid[-10:11,-10:11]
SAMPLES = np.arange(-4,5)/9

def read_frames(root, ep):
    files=sorted(Path(root).glob(ep+'[0-9][0-9][0-9].npz'))
    values={k:[] for k in ('id','x','y','mjd','jac','err','dq','data')}
    for file in files:
        with np.load(file, allow_pickle=False) as z:
            for k in values: values[k].append(z[k])
    d={k:np.stack(v) for k,v in values.items()}
    d['i']=np.array([int(f.stem[1:]) for f in files])
    d['t']=d['mjd']-T0
    assert (d['id']==d['id'][0]).all() and d['id'][0,0]==11637
    assert (np.diff(d['t'])>0).all() and d['data'].shape==(len(files),65,21,21)
    return d

def phot(d,allow=4100):
    # Exclude bad, saturated, persistence, hot and uncorrected pixels.
    # Include fitted jumps and warm pixels only in the permissive analysis.
    x,y=d['x'],d['y']
    u=X-(x-np.rint(x))[...,None,None]
    v=Y-(y-np.rint(y))[...,None,None]
    r2=u*u+v*v
    data=d['data'].astype(float)
    q=d['dq']
    good=(q & np.uint32(0xffffffff ^ allow))==0
    good &= np.isfinite(data)&np.isfinite(d['err'])&(d['err']>0)
    ring=good&(r2>=25)&(r2<=81)
    bg=np.nanmedian(np.where(ring,data,np.nan),axis=(-2,-1))
    ok=(ring.sum(axis=(-2,-1))>=80)&~((~good)&(r2<=2.25)).any(axis=(-2,-1))
    sub=np.where(good,data-bg[...,None,None],0.)
    def measure(w):
        s=(w*sub).sum(axis=(-2,-1))
        lost=(w*~good).sum(axis=(-2,-1))/np.maximum(w.sum(axis=(-2,-1)),1.e-6)
        return np.where(ok&(lost<=.08)&(s>0),s,np.nan)
    smooth=measure(np.exp(-r2/(2*1.15**2))*(r2<=16))
    # Integrate the circular aperture, subdividing each intersected pixel.
    core=(...,slice(7,14),slice(7,14))
    a=np.zeros_like(r2)
    for dx in SAMPLES:
        for dy in SAMPLES:
            a[core]+=((u[core]+dx)**2+(v[core]+dy)**2<=4)
    aperture=measure(a/81)
    return smooth,aperture,bg

def correct(s):
    v=s/np.nanmedian(s,axis=0)-1
    comp=v[:,1:].copy()
    comp[:,np.isfinite(comp).sum(axis=0)<30]=np.nan
    n=np.isfinite(comp).sum(axis=1)
    med=np.nanmedian(comp,axis=1)
    # Leave each measured comparison out of its own correction.
    common=np.empty_like(s)
    common[:,0]=np.where(n>=30,med,np.nan)
    for k in range(1,s.shape[1]):
        common[:,k]=np.where(n-np.isfinite(comp[:,k-1]).astype(int)>=30,
            np.nanmedian(np.delete(comp,k-1,axis=1),axis=1),np.nan)
    u=v-common
    u-=np.nanmedian(u,axis=0)
    limit=5*np.maximum(.003,1.4826*np.nanmedian(np.abs(u),axis=0))
    return np.clip(u,-limit,limit),n,med,u

def model(t,x,y):
    base=[np.ones(len(t)),t-t.mean()]
    for a in [x,y]:
        for h in [1,2]:
            base+=[np.sin(CYCLE*h*a),np.cos(CYCLE*h*a)]
    return np.column_stack(base)

def solve(t,z,x,y,extra=None):
    k=np.isfinite(t+z+x+y)
    if extra is not None:k &= np.isfinite(extra).all(axis=1)
    n=int(k.sum())
    if n<24:return dict(n=n,F=np.nan,phase=np.nan,amp=np.nan,signed=np.nan),np.full(len(t),np.nan)
    b=model(t[k],x[k],y[k])
    if extra is not None:b=np.column_stack([b,extra[k]])
    a=CYCLE*(FREQ*t[k]-PEAK)
    design=np.column_stack([b,np.cos(a),np.sin(a)])
    null,_,r0,_=np.linalg.lstsq(b,z[k],rcond=None)
    alt,_,r1,_=np.linalg.lstsq(design,z[k],rcond=None)
    if r1!=r0+2 or r1>=n:raise ArithmeticError('degenerate wave')
    noise=z[k]-b@null
    err=z[k]-design@alt
    F=(noise@noise/(err@err)-1)*(n-r1)/2
    phase=(PEAK+np.arctan2(alt[-1],alt[-2])/CYCLE)%1
    clean=np.full(len(t),np.nan)
    clean[k]=z[k]-b@alt[:-2]
    return dict(n=n,F=F,phase=phase,amp=np.linalg.norm(alt[-2:]),signed=alt[-2]),clean

def matches(row):
    return bool(row['n']>=120 and row['F']>10 and row['signed']>0 and abs((row['phase']-PEAK+.5)%1-.5)<.12)

def check(d,ep,folder):
    rows=[]
    t,i,x,y=d['t'],d['i'],d['x'],d['y']
    out=pd.DataFrame(dict(i=i,t=t,x=x[:,0],y=y[:,0],phase=(t*FREQ)%1))
    core=(X-(x[:,0]-np.rint(x[:,0]))[:,None,None])**2+(Y-(y[:,0]-np.rint(y[:,0]))[:,None,None])**2<=2.25
    out['core_bits']=np.bitwise_or.reduce(np.where(core,d['dq'][:,0],0),axis=(1,2))
    print(ep,'central 1.5px flags',out.core_bits.value_counts().to_dict())
    for name,mask in [('main',4100),('noWarm',4),('noJump',4096),('zero',0)]:
        smooth,ap,bg=phot(d,mask)
        for method,s in [('smooth',smooth),('circle',ap)]:
            z,n,med,u=correct(s)
            fits=[]
            for j in range(len(d['id'][0]) if name=='main' else 1):
                fit,clean=solve(t,z[:,j],x[:,j],y[:,j])
                fits.append(dict(id=d['id'][0,j],**fit))
                if j==0:
                    out[name+'_'+method]=clean
                    if name=='main':
                        out[method+'_counts']=s[:,0]
                        out[method+'_common']=med
                        out[method+'_controls']=n
                        out[method+'_uncut']=u[:,0]
                        out['sky']=bg[:,0]
            m=fits[0]
            row=dict(epoch=ep,sample=name,method=method,**m)
            if name=='main':
                df=pd.DataFrame(fits)
                df.to_csv(folder/(ep+'_'+method+'_controls.csv'),index=False)
                good=df.iloc[1:].query('n>=120')
                row.update(nctrl=len(good),rank=(good.F>=m['F']).sum()+1,best=good.F.max(),passed=matches(m) and len(good)>=30)
                for label,b in [('early',i<dict(A=108,B=324)[ep]),('late',i>=dict(A=108,B=324)[ep]),('even',i%2==0),('odd',i%2==1),('unclipped',np.ones(len(i),bool))]:
                    a,_=solve(t[b],(u if label=='unclipped' else z)[b,0],x[b,0],y[b,0])
                    rows.append(dict(epoch=ep,sample=label,method=method,**a))
            rows.append(row)
    for lab in ['sky','smooth_common','circle_common']:
        fit,_=solve(t,out[lab].values,x[:,0],y[:,0])
        rows.append(dict(epoch=ep,sample='check',method=lab,**fit))
    out.to_csv(folder/(ep+'_direct.csv'),index=False)
    return pd.DataFrame(rows)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='All-NaN slice encountered')
        df=pd.concat([check(read_frames(args.input,e),e,args.output) for e in 'AB'])
    df.to_csv(args.output/'direct.csv',index=False)
    print(df.round(6).to_string(index=False))
    primary=df.query('sample=="main"')
    print('photometry checks',len(primary)==4 and primary.passed.all())

if __name__=='__main__':main()
