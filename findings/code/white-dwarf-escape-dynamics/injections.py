"""End-to-end synthetic checks on the actual 175 cluster phase points.
Treat clusters and launched stars as test particles. No measurement noise here.
"""
from orbit_audit import *
from conservation import test

opts=dict(ro=RO,vo=VO,zo=.0208,solarmotion='schoenrich')
def endpoint(y,t):
    o=Orbit(y,**opts)
    o.integrate(np.array([0,t])*u.Myr,MWPotential2014,method='dop853_c',progressbar=False,numcores=1)
    return o.getOrbit()[:,-1,:]

def launch(a,t,rng):
    n=len(a)
    def vec():
        w=rng.normal(size=(n,3))
        return w/np.linalg.norm(w,axis=1)[:,None]
    host=observables(a)[1]
    today=Orbit(host,radec=True,**opts).vxvv
    birth=endpoint(today,-t)
    y=birth.copy()
    speed=rng.uniform(1,4.9,n)
    y[:,[1,2,4]]+=vec()*speed[:,None]/VO
    actual=endpoint(y,t)
    back=endpoint(actual,-t)
    xw,vw=xyz(back)
    xc,vc=xyz(birth)
    err=np.linalg.norm(xw-xc,axis=1)*RO*1000
    err_v=abs(np.linalg.norm(vw-vc,axis=1)*VO-speed)
    assert err.max()<.01 and err_v.max()<.001,(err.max(),err_v.max())
    # Rotate the present-day relative velocity, preserving position and speed.
    x,v=xyz(actual)
    _,vh=xyz(today)
    sham=actual.copy()
    vctrl=vh+vec()*np.linalg.norm(v-vh,axis=1)[:,None]
    ca,sa=np.cos(actual[:,-1]),np.sin(actual[:,-1])
    sham[:,1]=ca*vctrl[:,0]+sa*vctrl[:,1]
    sham[:,2]=ca*vctrl[:,1]-sa*vctrl[:,0]
    sham[:,4]=vctrl[:,2]
    res=[]
    for name,z in [('injection',actual),('rotation',sham)]:
        obs=Orbit(z,**opts)
        b=a.copy()
        b['ra'],b['dec'],b['parallax']=obs.ra(),obs.dec(),1/obs.dist()
        b['pmra'],b['pmdec']=obs.pmra(),obs.pmdec()
        rv=obs.vlos()
        b=linear(b)
        assert np.isfinite(b.rv).all()
        # Time to the true synthetic launch or the full cluster age, whichever
        # is longer. All clusters selected here are at least t Myr old.
        true=b.copy()
        true['rv']=rv
        true['vlin']=np.linalg.norm(v-vh,axis=1)*VO
        assert np.max(abs(Orbit(observables(true)[0],radec=True,**opts).vxvv[:,0]-z[:,0]))<1.e-6
        proof=test(b)
        failures=proof.mw_margin.to_numpy()>1e-5
        if name=="injection": assert not failures.any(),proof[failures]

        good=integrate(b[b.linear],'mw') if b.linear.any() else pd.DataFrame()
        if name=='rotation':
            ctrl=integrate(true,'mw')
            truth=int(ctrl.mw_pass.sum())
            assert not (ctrl.mw_pass.reindex(b.index).to_numpy()&failures).any()
        else:truth=int(((err<15)&(speed+err_v<5)).sum())
        label={'set':name,'excluded':int(failures.sum()),'lookback':t,'clusters':n//8,'total':n,'trueRV_pass':truth,
               'linear_pass':int(b.linear.sum()),'inferred_both':int(good.mw_pass.sum()) if len(good) else 0,
               'max_endpoint_pc':err.max() if name=='injection' else np.nan,
               'max_endpoint_kms':err_v.max() if name=='injection' else np.nan}
        res.append(label)
        print(label,flush=True)
    return res

if __name__=='__main__':
    import sys
    a=linear(data()).drop_duplicates('host').sort_values('host')
    rng=np.random.default_rng(31122026)
    results=[]
    for t in [10,25,50,100,200,350]:
        g=a.loc[a.age>=t]
        results.extend(launch(g.loc[g.index.repeat(8)].reset_index(drop=True),t,rng))
    pd.DataFrame(results).to_csv(sys.argv[1] if len(sys.argv)>1 else 'simulation.csv',index=False)
