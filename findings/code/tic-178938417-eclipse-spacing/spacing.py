"""Matched-cycle comparison and injections into displaced raw TESS windows."""
from orbit import *
from scipy.optimize import minimize_scalar
def readraw(s):
    f=Path('input')/f'{tic}-{s}-lc.fits'
    if f.exists():
        with fits.open(f) as h:
            tab=h[1].data
            t,z,q=[tab[k].astype(float) for k in ['TIME','SAP_FLUX','QUALITY']]
    else:
        d=np.load(f'input/{tic}_{s}.npz')
        t,z,q=[d[k].astype(float) for k in ['t','sap','q']]
    w=(q==0)&np.isfinite(t+z)
    return t[w],z[w]
def estimate(t,y,k,tc,synthetic,order=2):
    width,power,dep=(31/2880,1.8,.008) if k=='A' else (145/2880,2.6,.0043)
    j=abs(t-tc)<.18
    x=t[j]-tc
    if len(x)<175 or min(sum(x<-.09),sum(x>.09))<20 or sum(abs(x)<.016)<16:return np.nan
    z=y[j]/np.median(y[j])-1
    def prof(center):return np.exp(-np.log(2)*abs((x-center)/width)**power)
    if synthetic:z-=dep*prof(0)
    X=np.vander(x,order+1)
    # Frisch-Waugh-Lovell projection onto local baseline, free eclipse scale
    Q=np.linalg.qr(X)[0];u=z-Q@(Q.T@z)
    def ss(center):
        v=prof(center);v-=Q@(Q.T@v)
        return -min(v@u,0.)**2/(v@v)
    return tc+minimize_scalar(ss,bounds=(-.026,.026),method='bounded',options={'xatol':1.e-8}).x
def calc():
    raw=pd.read_csv(out/'raw.csv')
    events=pd.read_csv(out/'events.csv')
    p=raw.pivot(index=['sector','cycle'],columns='kind',values='center').dropna()
    base=events[events.kind!='other'].pivot(index=['sector','cycle'],columns='kind',values='center').dropna()
    a=[];inj=[]
    for s in slist:
        t,y=readraw(s)
        for (ss,n),r in p[p.index.get_level_values(0)==s].iterrows():
            b=base.loc[(s,n)]
            def delta(order):
                return estimate(t,y,'A',b.A,False,order)-estimate(t,y,'B',b.B,False,order)
            a.append([s,n,r.A,r.B,r.A-r.B,b.A-b.B,delta(1),delta(2),delta(3)])
            for shift in np.r_[-np.linspace(.45,1.45,21),np.linspace(.45,1.45,21)]:
                tc=r.A+shift
                # Exactly 2.53 days in every control pair, including at earlier epochs.
                x=estimate(t,y,'A',tc,True);z=estimate(t,y,'B',tc-2.53,True)
                if np.isfinite(x+z):inj.append([s,n,shift,1440*(x-z-2.53)])
    m=pd.DataFrame(a,columns='sector cycle t_A t_B free weighted linear quadratic cubic'.split())
    m.to_csv(out/'pairs.csv',index=False,float_format='%.9f')
    u=pd.DataFrame(inj,columns='sector cycle shift error_min'.split())
    u.to_csv(out/'injections.csv',index=False,float_format='%.7f')
    return m,u
def report(m,u):
    print('raw pair counts',m.groupby('sector').size().to_dict())
    f=['free','weighted','linear','quadratic','cubic']
    before=m[m.sector==32];after=m[m.sector>=106]
    print('gaps',m.groupby('sector')[f].median().round(6).to_string())
    print('early vs late',before[f].median().round(7).to_dict(),after[f].median().round(7).to_dict())
    print('change (min)',((after[f].median()-before[f].median())*1440).round(4).to_dict())
    print('nonmissing',before[f].count().to_dict(),after[f].count().to_dict())
    print('range per group',before.free.min(),before.free.max(),after.free.min(),after.free.max())
    diffs=[1440*(after.drop(j).free.median()-before.drop(i).free.median()) for i in before.index for j in after.index]
    print('paired deletions',min(diffs),max(diffs))
    print('injections',len(u),np.quantile(abs(u.error_min),[.5,.9,.95,.99,1]))
    d=u.groupby(['shift',np.where(u.sector==32,'early',np.where(u.sector>=106,'late','other'))]).error_min.agg(['size','median']).unstack()
    h=d[(d['size'].early>=3)&(d['size'].late>=3)]
    print('usable shifts, max abs shift',len(h),abs(h['median'].late-h['median'].early).max())
    # An additive light-time signal has derivative v_rad/c up to an irrelevant constant.
    # For a given K, a fixed phase gap of length L has span <= 2 K L/c across orbits.
    print('conditional bound, s',2*5.4*2.55*86400/299792.458)
if __name__=='__main__':report(*calc())
