"""Sensitivity tests for OGLE-SMC-ECL-04567. Run after profiles.py."""
from profiles import *
def sensitivity():
    t,y,e=phot('04567')
    results={}
    for width,P in [(800,.5708799),(400,.5708799),(800,.5708836)]:
        idx=np.floor((t-2000)/width).astype(int)
        phase=(t-10000.4096)/P
        rows=[]
        for i in np.unique(idx):
            u=idx==i
            if u.sum()<36 or len(np.unique(t[u].astype(int)))<12:continue
            p=phase[u]%1
            z=p-offset(p,y[u])
            b=fit(X(z),y[u])
            cen=contrast(b)
            rows.append([int(2000+i*width),int(u.sum()),*cen])
        r=np.array(rows)
        results[f'{width}_{P}']=rows
    # Independent of ephemeris: the 5th and 95th percentiles of magnitude.
    ranges=[]
    for a,b in [(2000,3600),(3600,5200),(5200,6800),(6800,8400),(8400,10800)]:
        u=(t>=a)&(t<b)
        q=np.percentile(y[u],[5,95])
        ranges.append([a,b,int(u.sum()),*q,q[1]-q[0],np.median(e[u])])
    results['magnitude_ranges']=ranges
    # Night resampling of the block fit, holding ephemeris fixed.
    rng=np.random.default_rng(14122027)
    p=(t-10000.4096)/.5708799%1
    bc=[]
    for i in range(11):
        pick=np.flatnonzero((t>=2000+i*800)&(t<2800+i*800))
        night=np.floor(t[pick])
        parts=[pick[night==v] for v in np.unique(night)]
        def once():
            u=np.concatenate([parts[j] for j in rng.integers(0,len(parts),len(parts))])
            x=p[u]-offset(p[u],y[u])
            return contrast(fit(X(x),y[u]))
        bc.append(np.array([once() for _ in range(500)]))
    results['night_bootstrap95']=np.percentile(np.array(bc),[2.5,97.5],axis=1).tolist()
    for name,a,b in [('early_late',bc[:4],bc[8:]),('within_III',bc[:2],bc[2:4]),('within_IV',bc[4:6],bc[8:])]:
        delta=np.median(b,axis=0)-np.median(a,axis=0)
        results[name]=np.percentile(delta,[2.5,50,97.5],axis=0).tolist()
    # Independent G band. Split by phase using predicted I-band profile only.
    B=json.loads((D/'profiles.json').read_text())['04567']['blocks']
    def gtest(file):
        rows=list(csv.DictReader(io.StringIO((D/'raw'/file).read_text())))
        ga=np.array([(float(r['g_obs_time'])+5197.5,float(r['g_mag'])) for r in rows if r['g_mag'] and int(r['g_n_obs'] or 0)>=6 and float(r['g_flux_over_error'] or 0)>=50])
        tg,g=ga.T
        ph=((tg-10000.4096)/.5708799-np.interp(tg,[b['start']+400 for b in B],[b['phase'] for b in B]))%1
        masks=[np.minimum(ph,1-ph)<=.04,abs(ph-.5)<=.04,abs(ph%.5-.25)<=.07]
        return [[int(m.sum()),float(np.median(g[m])),len(np.unique(np.floor(tg[m])))] for m in masks]
    results['gaia_windows']=gtest('GaiaG.csv')
    (D/'checks.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n',encoding='utf8')
if __name__=='__main__':sensitivity()
