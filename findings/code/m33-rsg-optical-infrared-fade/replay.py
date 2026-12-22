"""Reconstruct the optical screen counts and independent measurements offline."""
from phot import *
r=Path('results')
def replay():
    w=pd.concat([pd.read_csv(r/(g+'.csv')) for g in ['M31','M33']])
    yes=(w.low>=.6)&(w.edge>=.35)
    assert len(w)==14906 and yes.sum()==2 and w.sid.is_unique
    assert len(w.dropna(subset=['i','g'],how='all'))==10350
    print('Optical sample',len(w),w[yes].to_string(index=False))
    y=pd.read_csv(r/'epochs.csv');z=pd.read_csv(r/'M33-1675.csv')
    y=y[(y.catflags==0)&(y.magerr>0)&(y.magerr<=.2)&(y.mag>0)&(y.mag<30)].copy()
    y['night']=np.floor(y.hmjd).astype(int)
    n=y.groupby(['oid','night']).mag.median().reset_index().merge(z,on=['oid','night'],validate='one_to_one')
    assert len(n)==len(z) and np.allclose(n.mag_x,n.mag_y,rtol=0,atol=3e-6)
    n['year']=n.date.str[:4].astype(int)
    for oid in [1648211400076161,651303400015892]:
        a=n[n.oid==oid].groupby('year').mag_x.agg(['size','median'])
        a=a[a['size']>=5];base=a.loc[:2020,'median'].median()
        late=a.loc[2023:,'median']-base
        print(oid,'baseline',base,'late changes and flux fractions',late.to_dict(),(10**(-.4*late)).to_dict())
    i=z[z.oid==651303400015892]
    t=(i.night.to_numpy()-58119)/365.25;m=i.mag.to_numpy();early=i.date.str[:4].astype(int).to_numpy()<=2022
    def fit(p):
        x=2*np.pi*t*365.25/p;A=np.stack([np.ones_like(t),np.sin(x),np.cos(x)],axis=1)
        res=m-A@np.linalg.lstsq(A[early],m[early],rcond=None)[0]
        rms=lambda z:np.sqrt(np.mean(z*z))
        return rms(res[early]),p,rms(res[~early]),(res[~early]>0).sum()
    best=min(fit(p) for p in range(200,3500))
    print('train RMS, period, late RMS, late fainter count',best)
    assert best[1]==1366 and best[3]==47
    a=pd.read_csv(r/'blends.csv')
    print('I flux budget',2.5*np.log10(a.ratio_I.sum()))
    other=pd.read_csv(r/'matched.csv')
    print('matched, passes, i support',len(other),other.passed.sum(),other.support_i.sum())
    df=pd.read_csv(r/'clean_m33.csv')
    b=summarize(df);v=delta(b)
    print('joint IR',len(df),len(b),v.round(5).to_dict())
    assert len(df)==283 and len(b)==22 and abs(v.late_W1-.175)<.0001
    for c in ['W1','W2','color']:
        x=b[c].loc[8:13];y=b[c].loc[18:21]
        q=[y.drop(j).median()-x.drop(i).median() for i in x.index for j in y.index]
        print(c,'delete one pass from both periods',min(q),max(q))
    print('1 arcsec colors',delta(summarize(df[df.dist<=1])).late_color)
    for k,g in pd.read_csv(r/'band_controls.csv').groupby('band'):
        d=g.loc[:,'p18':'p21'].median(axis=1)-g.loc[:,'p8':'p13'].median(axis=1)
        assert np.allclose(g.change,d,atol=.00002)
        print(k,'eligible controls, median change and count >= target',len(d)-1,d.iloc[1:].median(),(d.iloc[1:]>=d.iloc[0]).sum())
    h=pd.read_csv(r/'permutations.csv')
    print('reassignments',len(h),(h.passed>=2).sum(),(h.supported>=2).sum())
if __name__=='__main__':replay()
