"""OGLE I-profile test. Run with Python 3.11+, NumPy and SciPy.
Use cached inputs in raw/ if present. Otherwise download from OGLE and Gaia.
The analysis tests measured profiles only, with no physical orbit fit.
"""
from pathlib import Path
import hashlib, csv, io, json, urllib.request, urllib.parse
import numpy as np
from scipy.optimize import minimize_scalar
D=Path(__file__).resolve().parent
files={}
def get(name,url):
    p=D/'raw'/name
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(url,timeout=60) as r: data=r.read()
        if len(data)<400 or b'<html' in data.lower():raise ValueError(url)
        p.write_bytes(data)
    data=p.read_bytes()
    files[name]=dict(url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
    return io.BytesIO(data)
def phot(n,band='I'):
    chunks=[]
    for ver,where,id_ in [(3,'ogle3/OIII-CVS',n[1:]),(4,'ogle4/OCVS',n)]:
        name=f'OGLE-SMC-ECL-{id_}.dat'
        url=f'https://www.astrouw.edu.pl/ogle/{where}/smc/ecl/phot/{band}/{name}'
        t,m,e=np.loadtxt(get(band+name,url)).T
        if ver==4:t-=2450000
        mask=np.isfinite(t+m+e)&(e>0)&(e<=.10)&(t>=2000)&(t<10800)
        chunks.append(np.c_[t,m,e][mask])
    return np.vstack(chunks).T
def X(p,k=6):
    x=(2*np.pi)*p[:,None]*np.arange(1,k+1)
    return np.column_stack([np.ones(len(p)),np.cos(x),np.sin(x)])
def fit(x,y):
    b=np.linalg.lstsq(x,y,rcond=None)[0]
    for _ in range(4):
        r=y-x@b
        s=max(.007,1.4826*np.median(np.abs(r-np.median(r))))
        w=np.sqrt(np.minimum(1,1.7*s/np.maximum(np.abs(r),1e-9)))
        b=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
    return b
def offset(p,y):
    a=fit(X(p,4),y)
    return np.arctan2(a[6],a[2])/(4*np.pi)
def contrast(b):
    p=np.linspace(-.1,.1,401)
    q=np.r_[np.linspace(.20,.30,101),np.linspace(.70,.80,101)]
    base=np.mean(X(q)@b)
    return np.array([np.max(X(p)@b)-base,np.max(X(p+.5)@b)-base,base])
def synthetic(p,block,e):
    rng=np.random.default_rng(14122026)
    x=p-.04*np.sin(block*.85)
    return 17.15+.06*np.cos(4*np.pi*x)+.018*np.cos(8*np.pi*x)+.008*np.cos(2*np.pi*x)+rng.normal(0,e)
def analyze(n,P,T,simulation=False):
    t,y,e=phot(n)
    p=((t-T)/P)%1
    block=((t-2000)//800).astype(int)
    if simulation:y=synthetic(p,block,e)
    groups=[i for i in np.unique(block) if np.sum(block==i)>=36 and len(np.unique(t[block==i].astype(int)))>=12]
    inds=np.isin(block,groups)
    t,y,e,p,block=[a[inds] for a in (t,y,e,p,block)]
    fold=np.searchsorted(np.unique(np.floor(t)),np.floor(t))%2
    details=[]
    for i in groups:
        u=block==i
        shift=offset(p[u],y[u])
        z=p[u]-shift
        b=fit(X(z),y[u])
        a=fit(X(z,4),y[u])
        details.append(dict(start=int(2000+i*800),n=int(u.sum()),nights=len(np.unique(t[u].astype(int))),phase=shift,
                            semiamp2=np.hypot(a[2],a[6]),**dict(zip(['primary','secondary','quadrature'],contrast(b)))))
    pred=[]
    # Template and local offsets are learned without the test nights.
    for f in [0,1]:
        tr=fold!=f
        shifts={i:offset(p[tr&(block==i)],y[tr&(block==i)]) for i in groups}
        zp=p-np.array([shifts[i] for i in block])
        center=np.array([np.median(y[tr&(block==i)]) for i in block])
        temp=fit(X(zp[tr]),(y-center)[tr])
        temp[0]=0
        for i in groups:
            train=tr&(block==i)
            test=(~tr)&(block==i)
            for varying in (False,True):
                def loss(d,final=False):
                    v=X(p[train]-d)@temp
                    if varying:
                        a,b=fit(np.c_[np.ones(len(v)),v],y[train])
                    else:
                        b=1.
                        a=np.median(y[train]-v)
                    if final:return np.abs(y[test]-(a+b*(X(p[test]-d)@temp)))
                    res=np.abs(y[train]-a-b*v)
                    return np.mean(np.where(res<.03,res**2,.06*res-.0009))
                opt=minimize_scalar(loss,bounds=(shifts[i]-.07,shifts[i]+.07),method='bounded')
                err=loss(opt.x,True)
                pred.append([int(i),f,int(varying),len(err),float(np.mean(err)),float(np.median(err))])
    arr=np.array(pred)
    scores=[arr[arr[:,2]==i,4].reshape((-1,len(groups))).mean(axis=0) for i in [0,1]]
    result=dict(blocks=details,cv_equal_block_mae=list(map(np.mean,scores)),cv_wins=int(np.sum(scores[1]<scores[0])),cv_folds=pred)
    return result
def independent(blocks):
    # Unit-amplitude template derived from I. V and G have their own scale and zero point.
    P=.5708799
    T=10000.4096
    def aligned(t):
        phase=np.interp(t,[b['start']+400 for b in blocks],[b['phase'] for b in blocks])
        return (t-T)/P-phase
    t,y,e=phot('04567')
    temp=fit(X(aligned(t)),y)
    temp[0]=0
    temp/=contrast(temp)[0]
    def check(t,y):
        v=X(aligned(t))@temp
        x=np.c_[np.ones(len(v)),v]
        b=fit(x,y)
        nights,ids=np.unique(np.floor(t),return_inverse=True)
        rng=np.random.default_rng(14122026)
        # Delete-one-night sensitivity and night bootstrap with a fixed template.
        vals=[]
        for k in range(2000):
            count=np.bincount(rng.integers(0,len(nights),len(nights)),minlength=len(nights))
            weights=np.sqrt(count[ids])
            vals.append(np.linalg.lstsq(x*weights[:,None],y*weights,rcond=None)[0][1])
        return dict(n=len(y),nights=len(nights),range=[min(t),max(t)],scale=b[1],ols=np.linalg.lstsq(x,y,rcond=None)[0][1],
                    ols95=list(np.percentile(vals,[2.5,97.5])),omit_range=[float(func([fit(x[ids!=k],y[ids!=k])[1] for k in range(len(nights))])) for func in (min,max)],
                    mae=np.mean(abs(y-x@b)),flat_mae=np.mean(abs(y-np.median(y))))
    tv,yv,ev=phot('04567','V')
    results={key:check(tv[k],yv[k]) for key,k in [('V3',tv<5200),('V4',tv>=5200)]}
    sid='4690580032175017344'
    url='https://gea.esac.esa.int/data-server/data?'+urllib.parse.urlencode(dict(ID='Gaia DR4 '+sid,RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',DATA_STRUCTURE='DATAMODEL_STANDARD',FORMAT='csv',RELEASE='Gaia DR4'))
    rows=list(csv.DictReader(io.TextIOWrapper(get('GaiaG.csv',url))))
    assert {r['source_id'] for r in rows}=={sid}
    tg,yg=np.array([(float(r['g_obs_time'])+5197.5,float(r['g_mag'])) for r in rows if r['g_mag'] and int(r['g_n_obs'] or 0)>=6 and float(r['g_flux_over_error'] or 0)>=50]).T
    results['G']=check(tg,yg)
    return results
if __name__=='__main__':
    out={}
    stars={'04567':(.5708799,10000.4096),'01532':(1.0283882,10000.5358),'01642':(.5783866,10000.0736),'03551':(.5340513,10000.0168),'05066':(.5617583,10000.0193)}
    for n,(p,t0) in stars.items():
        out[n]=analyze(n,p,t0)
    out['timing_only']=analyze('04567',*stars['04567'],True)
    out['additional_bands']=independent(out['04567']['blocks'])
    for n,obj in [('profiles.json',out),('inputs.json',files)]:
        (D/n).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')
